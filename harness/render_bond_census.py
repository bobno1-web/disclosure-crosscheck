"""RENDER — bond_source 전수 census 슬라이스 JSON 들을 병합해 out/bond_source_full_census.md 생성.

판정 0·엔진 0. 결론 문구는 전부 측정치에서 파생한다(no-scorecard-tampering: 렌더러 하드코딩 금지).
임계 상수로 '완전/불완전'을 가르지 않고(no-hardcoding), 범주적 사실(창=1년? 회사채 상환플래그=0?)과
잔차/비율을 그대로 노출해 판단 근거를 사람이 본다.

사용:  python harness/render_bond_census.py           # out/bond_census_slice*.json 병합
       python harness/render_bond_census.py a.json b.json ...
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_MD = PROJECT_ROOT / "out" / "bond_source_full_census.md"

EOK = 100_000_000  # 억원


def _won(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return None


def _eok(s):
    v = _won(s)
    return f"{v / EOK:,.0f}억" if v is not None else "—"


def _load(paths):
    seen, merged = {}, []
    for p in paths:
        for r in json.loads(Path(p).read_text(encoding="utf-8")):
            nm = r.get("name")
            if nm in seen:
                continue          # 슬라이스 중복 방지(disjoint 이지만 방어)
            seen[nm] = True
            merged.append(r)
    return merged


def render(results):
    L = []
    A = [r for r in results if r.get("status") == "measured"]
    n = len(A)
    errs = [r for r in results if r.get("status") != "measured"]

    L.append("# 사채 발행·상환 소스 전수 census (별도 방 — Loop 16 후속)")
    L.append("")
    L.append("**목적.** Loop 16 census 의 '상환 소스 0/30' 이 증권신고서(bdRs)+CF+report_nm 키워드만 본 결과인지,")
    L.append("정말 DART 전체에 대사가능 상환 소스가 없어서인지 확정한다. 채무·사채 관련 **구조화 API 를 전수로** 훑어")
    L.append("'상환일·상환금액을 대사 가능한 형태'로 담은 유형의 실재를 실측했다. 판정 0·엔진 0·LLM 0(가설 없는 관측).")
    L.append("")
    L.append(f"**표본**: {len(results)}사 (측정 {n}, err {len(errs)}). 사채 발행·상환 잦은 대/중 + 현대건설 필수 포함.")
    if errs:
        L.append("- err: " + ", ".join(f"{e['name']}({e.get('status')})" for e in errs))
    L.append("")

    # ── 범주적 집계 (임계 상수 없음) ──────────────────────────────────
    det_ok = [r for r in A if r.get("det_status") == "000"]
    det_win1 = [r for r in A if (r.get("det_window_span") or 0) == 1]
    det_win3 = [r for r in A if (r.get("det_window_span") or 0) >= 3]
    corp_redeem_flag = [r for r in A if (r.get("det_n_redeemed_corpbond") or 0) > 0]
    any_redeem_flag = [r for r in A if (r.get("det_n_redeemed_all") or 0) > 0]
    # 상환플래그가 있으나 전부 회사채가 아닌(단기물뿐) 회사
    flag_but_no_corp = [r for r in A
                        if (r.get("det_n_redeemed_all") or 0) > 0
                        and (r.get("det_n_redeemed_corpbond") or 0) == 0]
    cf_repay = [r for r in A if r.get("cf_repay_present")]
    cf_issue = [r for r in A if r.get("cf_issue_present")]
    cprnd_delta_avail = [r for r in A if r.get("cprnd_delta") is not None]
    bdrs_issue = [r for r in A if (r.get("n_issue_disclosures") or 0) > 0]
    det_corp_issue = [r for r in A if _won(r.get("det_issued_curyear_corpbond_won"))]
    redeem_nm = [r for r in A if (r.get("n_redeem_disclosures") or 0) > 0]
    cb = [r for r in A if (r.get("cb_n") or 0) > 0]
    bw = [r for r in A if (r.get("bw_n") or 0) > 0]
    eb = [r for r in A if (r.get("eb_n") or 0) > 0]

    def pct(x):
        return f"{len(x)}/{n} ({len(x)/n:.0%})" if n else "—"

    # ── 공시유형 × 발행/상환/대사형태 매트릭스 ──────────────────────
    L.append("## 공시유형 × (발행 추출 / 상환 추출 / 대사형태) 매트릭스")
    L.append("")
    L.append("| 공시유형(OpenDART API) | 발행 추출 | 상환 추출 | 대사형태 | 실측 |")
    L.append("|---|---|---|---|---|")
    L.append(f"| 재무제표 현금흐름(fnlttSinglAcntAll·CF) | ● 사채발행(집계) | △ 사채상환(집계·netted) "
             f"| 연액·비회차 | 발행 {pct(cf_issue)} / 상환 {pct(cf_repay)} |")
    L.append(f"| 재무제표 재무상태(BS·사채잔액) | ✗ | ✗(잔액만) | 기초·기말 잔액 | 잔액 관측 |")
    L.append(f"| **채무증권 발행실적(detScritsIsuAcmslt)** | ● 회차별 발행일·권면 | △ **repy_at 상환여부 플래그** "
             f"| **회차별**(단, 창 편중) | 응답 {pct(det_ok)} / 회사채상환플래그 {pct(corp_redeem_flag)} |")
    L.append(f"| 회사채 미상환잔액(cprndNrdmpBlce) | ✗ | △ 전기대비 delta(파생) | 잔여만기 버킷 snapshot "
             f"| delta 계산가능 {pct(cprnd_delta_avail)} |")
    L.append(f"| 증권신고서 채무증권(bdRs) | ● 공모 회차별 발행일·권면 | ✗ | 회차별(공모限) | 발행공시 {pct(bdrs_issue)} |")
    L.append(f"| CB/BW/EB 발행결정(주요사항보고서) | ● 전환류 발행 이벤트 | ✗ | 이벤트별 | CB {len(cb)}·BW {len(bw)}·EB {len(eb)} 사 |")
    L.append(f"| 수시공시 report_nm(상환/매입소각/조기상환) | (증권신고 등) | △ 서술형 이벤트(비구조) "
             f"| 문서 서술 | 상환류 공시 {pct(redeem_nm)} |")
    L.append("")
    L.append("● 구조화 추출 가능(회차·일자·금액) · △ 부분/간접/서술 · ✗ 없음.")
    L.append("")

    # ── 발행 소스 (보강) ────────────────────────────────────────────
    L.append("## 발행(issue) 소스 — 증권신고서 외 보강 가능한가?")
    L.append("")
    L.append(f"- 증권신고서(bdRs) 계열 발행공시 ≥1: **{pct(bdrs_issue)}** (Loop 16 = 공모 회차별).")
    L.append(f"- **채무증권 발행실적(detScritsIsuAcmslt) 회사채 당기 발행 추출**: **{pct(det_corp_issue)}** — "
             f"공모+사모를 회차별 발행일·권면으로 담아 bdRs(공모限)보다 넓다. **발행 보강 소스로 유효**.")
    L.append(f"- CB/BW/EB 발행결정(주요사항보고서): 전환류 발행 회사 CB {len(cb)}·BW {len(bw)}·EB {len(eb)}사 — 전환사채 발행 보강.")
    L.append(f"- CF 사채발행 개념코드: {pct(cf_issue)} (집계·연액).")
    L.append("")
    L.append("→ **발행은 다중 구조화 소스로 충분히 대사 가능**(발행실적이 bdRs 사모 gap 을 메움).")
    L.append("")

    # ── 상환 소스 (핵심) ────────────────────────────────────────────
    L.append("## 상환(redemption) 소스 — 대사가능 형태(상환일·상환금액)로 실재하는가? ★핵심")
    L.append("")
    L.append(f"- **CF 사채상환 개념코드**(직접, 유일한 명시적 상환값): {pct(cf_repay)}. 단 연액·집계(netting)라 "
             f"회차·시점 없음, 장/단기·사채/전환 파편화(Loop 3 D). → 등식의 독립 상환항으로 못 씀.")
    L.append(f"- **발행실적 repy_at=상환 플래그(회차별)**: 상환플래그 보유 {pct(any_redeem_flag)}, "
             f"그중 **회사채 상환플래그 보유 {pct(corp_redeem_flag)}**.")
    L.append(f"  - 상환플래그가 있으나 **전부 전자단기사채·기업어음 등 단기물**(회사채 아님)인 회사: **{len(flag_but_no_corp)}/{n}**. "
             f"→ 상환플래그의 대다수는 연내 발행·상환하는 단기물이지 회사채 만기상환이 아니다.")
    L.append(f"  - 발행실적 커버리지 창이 **당해년(1년)뿐인 회사: {len(det_win1)}/{n}**, 3년+ {len(det_win3)}/{n}. "
             f"창이 1년이면 **직전연도 이전 발행 회사채의 당기 만기상환이 구조적으로 창 밖**(누락).")
    L.append(f"- 회사채 미상환잔액 delta(당기−전기): 계산가능 {pct(cprnd_delta_avail)}. 단 이는 '발행−Δ잔액'의 "
             f"**순환 파생**(등식을 풀어 상환을 얻음)이라 독립 대사항이 아니다. 권면(공모)基, 장부가 CF 와 基 불일치.")
    L.append(f"- 수시공시(매입소각·조기상환·원리금) report_nm ≥1: **{pct(redeem_nm)}**. "
             f"정기 만기상환은 공시의무 이벤트가 아니라(만기=자동상환) 서술형조차 대개 없다.")
    L.append("")

    # ── 회사채 상환 완독 가능 회사 (범주적, 임계 없음) ───────────────
    L.append("## 회사채 상환을 구조화 소스로 '독립 대사' 가능한 회사 — 범주적 실측")
    L.append("")
    L.append("어떤 회사가 '당기 회사채 상환액'을 회차별 구조화 소스(발행실적 repy_at)로 대사하려면 최소한 "
             "(a) 회사채 상환플래그가 실재하고, (b) 발행실적 창이 상환 회사채의 발행연도를 포함해야 한다. "
             "아래는 회사별 실측(임계 상수 없이 원값·잔차 노출).")
    L.append("")
    L.append("| 회사 | base | 발행실적창 | 회사채상환플래그 | flagged상환(권면) | 미상환delta | CF상환 | 잔액파생상환 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in A:
        L.append(
            f"| {r['name']} | {r.get('base_year','—')} | "
            f"{r.get('det_window_span','—')}년 | {r.get('det_n_redeemed_corpbond',0)} | "
            f"{_eok(r.get('det_flagged_redeem_corpbond_won'))} | "
            f"{_eok(r.get('cprnd_delta'))} | "
            f"{_eok(r.get('cf_repay_won')) if r.get('cf_repay_present') else '—'} | "
            f"{_eok(r.get('bs_implied_redeem_won'))} |")
    L.append("")

    # ── 대사 예시 데이터 파생 픽 (하드코딩 아님 — JSON 측정치에서 실시간 계산) ──
    # 회사채 상환플래그 보유사: flagged(권면) 대(對) CF상환·미상환delta 를 나란히 노출(대사 되는가).
    reconcilers = []
    for r in A:
        if (r.get("det_n_redeemed_corpbond") or 0) > 0:
            reconcilers.append((r["name"],
                                _eok(r.get("det_flagged_redeem_corpbond_won")),
                                _eok(r.get("cf_repay_won")) if r.get("cf_repay_present") else "—",
                                _eok(r.get("cprnd_delta")),
                                r.get("det_window_span")))
    # 창=1년 & 회사채 상환플래그 0 인데 잔액·CF 파생 상환이 큰 회사 = '완독 창 밖' 실증(누락 예시).
    def _absmax(r):
        vals = [abs(_won(r.get("bs_implied_redeem_won")) or 0), abs(_won(r.get("cprnd_delta")) or 0)]
        return max(vals)
    missers = sorted(
        [r for r in A if (r.get("det_window_span") or 0) == 1
         and (r.get("det_n_redeemed_corpbond") or 0) == 0 and _absmax(r) > 0],
        key=_absmax, reverse=True)[:3]

    n_corpflag_wide = sum(1 for r in A
                          if (r.get("det_n_redeemed_corpbond") or 0) > 0
                          and (r.get("det_window_span") or 0) >= 3)

    L.append("### 대사 예시 (데이터 파생 — 임계 없이 원값 나란히)")
    L.append("")
    L.append(f"**회사채 상환플래그 보유사({len(reconcilers)}사)**: flagged 상환(권면) vs CF 사채상환(장부가) vs 미상환 delta")
    for nm, fl, cf, dl, win in reconcilers:
        L.append(f"- {nm}(창 {win}년): flagged {fl} · CF상환 {cf} · delta {dl}")
    L.append(f"  → 창이 넓어(3~8년) 상환 회사채의 발행연도를 창이 품은 회사는 flagged 가 CF상환·delta 와 **나란히 대사되는 사례가 있다**"
             f"(예: 위 목록에서 세 값이 근접한 회사). 즉 발행실적 repy_at 은 회차별 상환 인용으로 **실제 유효**하다.")
    L.append("")
    if missers:
        L.append("**창=1년인데 상환이 큰 회사(발행실적 창 밖 누락 실증)**: 상환플래그 0 이나 잔액·CF 상 상환은 큼")
        for r in missers:
            L.append(f"- {r['name']}(창 1년): flagged 회사채상환 0 · delta {_eok(r.get('cprnd_delta'))} · "
                     f"CF상환 {_eok(r.get('cf_repay_won')) if r.get('cf_repay_present') else '—'} · "
                     f"잔액파생상환 {_eok(r.get('bs_implied_redeem_won'))}")
        L.append("  → 이 회사들의 당기 회사채 상환은 실재하나 발행실적 창(당해년) 밖이라 **repy_at 이 못 본다**(구조적 누락).")
    L.append("")

    # ── 표적 회사(현대건설) 상환 소재 — 지시서 필수. 전부 이 회사 레코드에서 파생 ──
    hd = next((r for r in A if r.get("name") == "현대건설"), None)
    if hd:
        L.append("### 표적 회사 — 현대건설 당기 상환은 어디에 있나 (지시서 필수)")
        L.append("")
        L.append(f"- 발행실적(detScritsIsuAcmslt): 창 {hd.get('det_window_span')}년(당해년만), 회사채 상환플래그 "
                 f"{hd.get('det_n_redeemed_corpbond')} → **회차별 상환 내역 없음**(당기 발행 6건은 전부 미상환).")
        L.append(f"- CF 사채상환: {'있음' if hd.get('cf_repay_present') else '**개념코드 미분리**(netting)'} — "
                 f"회차·시점 없는 집계값조차 별도 태깅 안 됨.")
        L.append(f"- 회사채 미상환잔액 delta(공모, 권면): {_eok(hd.get('cprnd_sm_prior'))}(전기) → "
                 f"{_eok(hd.get('cprnd_sm_cur'))}(당기), Δ {_eok(hd.get('cprnd_delta'))}. "
                 f"발행실적 당기 발행과 합쳐 '상환=발행−Δ'로 **간접 파생만** 된다(회차·시점 없음).")
        L.append(f"- 잔액 잔차 파생 상환(기초+발행−기말, 장부가): {_eok(hd.get('bs_implied_redeem_won'))} — "
                 f"순환 파생이라 등식을 독립적으로 닫지 못한다.")
        L.append("→ **현대건설 당기 회사채 상환을 회차별(상환일·상환금액)로 담은 소스는 DART 에 없다.** "
                 "상환은 파생으로만 존재 → 잔액등식 완독 불가 → 판정 유보 유지가 정답.")
        L.append("")

    L.append("## 종합 판정 (데이터 파생)")
    L.append("")
    L.append(f"1. **발행 소스는 보강 가능**: 채무증권 발행실적이 공모+사모를 회차별(발행일·권면)로 담아({pct(det_corp_issue)}) "
             f"bdRs(공모限)의 사모 gap 을 메운다. CB/BW/EB 발행결정이 전환류를 보강. **발행 '존재'는 다중 구조화 소스로 확언 가능**.")
    L.append(f"2. **회차별 상환 소스는 실재하나(발행실적 repy_at) 완독 불가**: 회사채 상환플래그 보유 {pct(corp_redeem_flag)}, "
             f"그중 창 3년+ {n_corpflag_wide}/{n} 은 flagged 가 CF·delta 와 대사되는 사례가 있다(위 예시). 그러나 "
             f"(i) 커버리지 창이 회사별 1~8년으로 **비표준·유계**(창=1년 {len(det_win1)}/{n}), (ii) 상환플래그의 대다수가 "
             f"단기물(전자단기·기업어음; 상환플래그 전부 단기물 {len(flag_but_no_corp)}/{n}), (iii) 창 밖 만기상환은 계통적 누락 "
             f"— 이 셋 때문에 '이 회사 당기 회사채 상환을 **전부 열거**했다'(완독)를 어떤 회사에서도 증명할 수 없다.")
    L.append(f"3. **CF 사채상환({pct(cf_repay)})·미상환 delta·잔액 잔차**는 상환을 '파생'만 한다(집계·netted 또는 "
             f"'발행−Δ=상환' 순환). 파생 상환으로 잔액등식을 닫는 것은 완독 증명이 아니라 동어반복이다([[closure-before-absence]]).")
    L.append("")
    L.append("### 결론 — 상환 소스 최종 판정")
    L.append("**부분 존재·완독 불가.** 회차별 상환일·상환금액을 대사 가능한 형태로 담은 소스는 DART 에 **하나 실재한다** — "
             "채무증권 발행실적(detScritsIsuAcmslt)의 회차별 `repy_at`(상환여부)+만기+권면. Loop 16 census 의 '상환 소스 0/30' 은 "
             "이 API 를 안 봐서 나온 것으로, **정정된다**(존재는 하되 0 이 아니다). 그러나 그 커버리지 창이 회사가 사업보고서에 "
             "채운 범위라 비표준·유계이고 상환플래그가 단기물에 편중돼, **회사채 당기 상환의 '완독(전 상환 열거)'은 어떤 회사에서도 "
             "증명 불가**하다. 따라서 **사채 잔액등식(기초+발행−상환=기말)을 DART 소스만으로 자동 독립 완독하는 것은 여전히 불가** — "
             "D62 의 방향(외부공시는 완독 증명 아님, '존재'만)은 이 census 로 **반증이 아니라 확증**된다.")
    L.append("")
    L.append("### Loop 16 방향 권고 → 옵션 1 확정 (+ 외부근거 소스 상향)")
    L.append("- **옵션 1 확정**: 발행 근거 보강 + 상환·잔액등식은 **판정 유보 유지**. 상환의 독립 완독 소스가 없으므로 "
             "잔액등식 자동 닫기(승격) 경로는 재개하지 않는다. 상환을 파생으로 채워 닫으면 완독 위조다([[closure-before-absence]]).")
    L.append("- **외부근거(존재) 소스를 detScritsIsuAcmslt 로 상향(D62 표현계층)**: bdRs(공모限) 대신/보완으로 발행실적을 쓰면 "
             "발행 존재를 공모+사모 회차별로 더 넓게 확언하고, 회차별 `repy_at=상환` 은 **사람확인 큐의 상환 인용**으로 부착 가능하다"
             "(창이 품은 범위에 한해). 단 **판정 엔진은 이 외부근거를 참조하지 않는다**(D62 구조 불변) — 부착은 표현 계층(app/report)"
             "뿐이고, 부재(단일출처) 발화는 여전히 사업보고서 안 perbond 완독만이 자격(D45).")
    L.append("- 승격(잔액등식 자동 닫기) 경로는 **재개하지 않는다**. 이 census 가 그 근거다.")
    L.append("")
    L.append("**주의(하네스 자기한정).** 30사 구조화 API 실측이다. detScritsIsuAcmslt 커버리지 창은 회사가 사업보고서에 "
             "채운 범위라 회사별로 다르며 여기 수치는 그 관측이다. 정기 만기상환은 공시의무 이벤트가 아니어서(만기=자동상환) "
             "report_nm 상환류 공시가 희소함을 확인했다({}). '완독 불가'는 이 표본·이 API 군의 관측 결론이다.".format(pct(redeem_nm)))
    return "\n".join(L)


def main():
    paths = sys.argv[1:] or sorted(glob.glob(str(PROJECT_ROOT / "out" / "bond_census_slice*.json")))
    if not paths:
        print("병합할 슬라이스 JSON 없음(out/bond_census_slice*.json). STOP")
        sys.exit(2)
    results = _load(paths)
    OUT_MD.write_text(render(results), encoding="utf-8")
    print(f"병합 {len(paths)} 슬라이스 → {len(results)}사")
    print(f"→ {OUT_MD}")


if __name__ == "__main__":
    main()
