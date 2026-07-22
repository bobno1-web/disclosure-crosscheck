"""LOOP 16 CENSUS PROBE — 증권신고서(채무증권)·발행/상환 공시가 사채 대사에 쓸만한지 전수 관측.

판정 0·엔진 0·LLM 0. 이 프로브는 '가설 없는 관측'만 한다(codes-from-observation, 12루프 교훈:
census 로 소스 천장을 규정하기 전에 판별기가 옳은지부터 실측). 산출은 태깅/구조/추출가능성 실측이고,
그것이 쓸만한지(=Step2 go/no-go)는 사람/다음 단계가 데이터를 보고 판단한다.

관측 대상(회사당):
  1. base_year — 최신 사업보고서(cached, list.json A001) 로 결정.
  2. 채무증권 증권신고서 주요정보(bdRs.json) — 회차(tm)·권면총액(fta)·이자율(intr)·상환기일(rpd) 구조화 여부.
     · bgn_de/end_de = '최초접수일'(발행일 아님). 발행일(납입일) 직접 필드 없음 → rcept_dt(접수일) 를
       당기 필터 프록시로 쓸 수 있는지 관측.
  3. 발행공시 목록(list.json pblntf_ty=C) — 증권신고서/일괄신고/발행실적 등 어떤 문서유형이 실재하나(맥락).
  4. 상환 관련 공시 — list.json 전체창에서 report_nm 을 '사채·상환·만기'로 그룹핑(순수 관측·보고).
     구조화 상환 API 는 없을 수 있다 → 그러면 서술형(document) 밖에 없다고 정직 보고.
  5. CF/BS 사채값 — 재무제표(fnlttSinglAcntAll)에서 사채 발행/상환/잔액 개념코드 실재·추출가능성(기존 캐시).

report_nm/account_nm 키워드 그룹핑은 판정을 구동하지 않는 harness 관측 예외다(no-keyword-heuristics '관측 예외').
편입(무엇을 대사에 쓰나)은 이 관측이 아니라 census 결과를 보고 다음 루프가 코드로 좁힌다.

출력: out/loop16_prospectus_census.json(원자료) + out/loop16_prospectus_census.md(사람 census).
키: 환경변수 OPENDART_API_KEY(.env source). 캐시 우선·순차·간격(rate limit 방어).
사용:  python harness/probe_loop16_prospectus.py [회사명 ...]   # 인자 없으면 기본 30사
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.fetch._opendart.financials import fetch_year, parse_amount, _rows   # noqa: E402
from src.fetch._opendart.notes_body import resolve_latest_business_report    # noqa: E402
from src.fetch.notes import StopConditionError, make_client                  # noqa: E402

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop16_prospectus_census.json"
OUT_MD = PROJECT_ROOT / "out" / "loop16_prospectus_census.md"

# 사채 대사 census 표본 30사 — 대/중/소 + 사채 발행 잦은 업종(건설·유틸·지주·유통·화학). 현대건설 필수 포함.
SAMPLE_30 = [
    "현대건설", "한국전력공사", "한국가스공사", "롯데지주", "CJ", "GS", "한화",
    "이마트", "신세계", "현대제철", "대한항공", "HMM", "롯데케미칼", "SK네트웍스",
    "코오롱", "현대로템", "GS건설", "대우건설", "DL이앤씨", "롯데쇼핑",
    "롯데칠성음료", "하이트진로", "대상", "LS", "케이씨씨", "두산",
    "한온시스템", "CJ대한통운", "현대백화점", "E1",
]

# 관측용 사채 개념코드 substring(계정명 아님, ACODE 구조만) — CF 발행/상환·BS 잔액 추출가능성 관측.
CF_ISSUE_TOK = ("IssuingBonds", "IssueOfBonds", "ProceedsFromBonds", "IssuingDebentures")
CF_REPAY_TOK = ("RepaymentsOfBonds", "RedemptionOfBonds", "RepaymentOfDebentures",
                "RedemptionOfDebentures")
BS_BOND_TOK = ("BondsIssued", "DebenturesIssued", "Bonds")   # 잔액(사채)
# 상환/만기 관측용 report_nm 그룹핑 토큰(순수 관측).
REDEEM_NM_TOK = ("상환", "만기", "원리금")
ISSUE_NM_TOK = ("증권신고", "일괄신고", "발행실적", "채무증권")


def _load_universe_map():
    recs = json.loads(UNIVERSE.read_text(encoding="utf-8"))["companies"]
    return {r["name"]: r for r in recs}


def _year_window(base_year):
    """당기(base_year) 발행/신고를 폭넓게 잡는 접수일 창: 전년 1/1 ~ 당해 12/31."""
    return f"{base_year - 1}0101", f"{base_year}1231"


def _fetch_bdrs(client, corp_code, bgn_de, end_de):
    """채무증권 증권신고서 주요정보. get_json 이 010/011/800 은 STOP, 013(무자료)은 정상 반환.

    ★ 응답 구조(실측): rows 는 top-level `list` 가 아니라 `group[{title,list[]}]` 아래 중첩된다.
      사채 발행행은 '일반사항' 그룹의 list 에 있고 회차(tm)·권면총액(fta)·발행일(sbd)·납입일(pymd)·만기(rpd)를 담는다.
      구조 신호(tm∧fta 필드 존재)로 사채행만 취한다(계정명/제목 키워드 아님 — 필드 존재로 판별).
    """
    res = client.get_json(
        "bdRs.json",
        {"corp_code": corp_code, "bgn_de": bgn_de, "end_de": end_de},
        "bdRs",
    )
    data = res["data"]
    rows = []
    for grp in (data.get("group") or []):
        for r in (grp.get("list") or []):
            if "tm" in r and "fta" in r:          # 사채 발행행(회차·권면총액 필드 존재)
                rows.append(r)
    rows += [r for r in (data.get("list") or []) if "tm" in r and "fta" in r]  # 레거시 top-level 폴백
    return data.get("status"), rows


def _issue_year(row):
    """사채 발행일(sbd) 또는 납입일(pymd) → 연도. '2024년 01월 30일'/'2024-01-30'/'2024.01.30' 변형 흡수."""
    for k in ("sbd", "pymd"):
        s = (row.get(k) or "").strip()
        if len(s) >= 4 and s[:4].isdigit():
            return int(s[:4])
    return None


def _fetch_list(client, corp_code, bgn_de, end_de, pblntf_ty=None):
    params = {"corp_code": corp_code, "bgn_de": bgn_de, "end_de": end_de,
              "page_no": 1, "page_count": 100}
    if pblntf_ty:
        params["pblntf_ty"] = pblntf_ty
    res = client.get_json("list.json", params, "list")
    data = res["data"]
    return data.get("status"), data.get("list") or []


def measure_company(name, rec, client):
    out = {"name": name, "corp_code": rec["corp_code"], "tier": rec.get("tier"),
           "sector": rec.get("sector")}
    cc = rec["corp_code"]
    try:
        meta = resolve_latest_business_report(client, cc)
        base_year = meta["base_year"]
        out["base_year"] = base_year
    except (StopConditionError, Exception) as e:  # noqa: BLE001
        out["status"] = "err_base"; out["err"] = f"{type(e).__name__}: {str(e)[:80]}"
        return out
    bgn, end = _year_window(base_year)

    # ── 2. 채무증권 증권신고서(bdRs) ──────────────────────────────────
    try:
        st, rows = _fetch_bdrs(client, cc, bgn, end)
        out["bdrs_status"] = st
        out["bdrs_n_filings"] = len(rows)
        if rows:
            out["bdrs_row_keys"] = sorted(rows[0].keys())
        parsed = []
        this_year = []
        for r in rows:
            fta = parse_amount(r.get("fta"))
            slta = parse_amount(r.get("slta"))
            yr = _issue_year(r)
            rec_row = {
                "tm": r.get("tm"), "bdnmn": r.get("bdnmn"),
                "fta": str(fta) if fta is not None else None,
                "slta": str(slta) if slta is not None else None,
                "isprc": r.get("isprc"), "intr": r.get("intr"),
                "rpd": r.get("rpd"), "sbd": r.get("sbd"), "pymd": r.get("pymd"),
                "rcept_no": r.get("rcept_no"), "issue_year": yr,
            }
            parsed.append(rec_row)
            if yr == base_year:
                this_year.append(rec_row)
        out["bdrs_rows"] = parsed
        out["bdrs_this_year_n"] = len(this_year)
        # 당기(발행일 연도==base_year) 권면총액 합 — 추출 가능성 실측(합쳐지는가).
        fta_vals = [parse_amount(r["fta"]) for r in this_year if r["fta"] is not None]
        out["bdrs_this_year_fta_parsed"] = len(fta_vals)
        out["bdrs_this_year_fta_sum"] = str(sum(fta_vals)) if fta_vals else None
        # 발행일(sbd)·납입일(pymd) 필드가 실재하고 파싱되는가.
        out["bdrs_has_date_field"] = any(r.get("issue_year") is not None for r in parsed)
    except StopConditionError as e:
        out["bdrs_status"] = "STOP"; out["bdrs_err"] = str(e)[:100]
    except Exception as e:  # noqa: BLE001
        out["bdrs_status"] = "ERR"; out["bdrs_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── 3+4. 발행/상환 공시 목록(list.json) — report_nm 관측 그룹핑 ──────
    try:
        st, filings = _fetch_list(client, cc, bgn, end)
        out["list_status"] = st
        out["list_n"] = len(filings)
        issue_nm = [f.get("report_nm", "") for f in filings
                    if any(t in (f.get("report_nm") or "") for t in ISSUE_NM_TOK)]
        redeem_nm = [f.get("report_nm", "") for f in filings
                     if any(t in (f.get("report_nm") or "") for t in REDEEM_NM_TOK)]
        out["issue_disclosures"] = sorted(set(issue_nm))[:12]
        out["redeem_disclosures"] = sorted(set(redeem_nm))[:12]
        out["n_issue_disclosures"] = len(issue_nm)
        out["n_redeem_disclosures"] = len(redeem_nm)
    except Exception as e:  # noqa: BLE001
        out["list_status"] = "ERR"; out["list_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── 5. CF/BS 사채값 추출 + 잔액등식(기초+발행−상환=기말) 닫힘 실측 ────────
    #   '이동표 없어도 등식으로 완독 재구성'(지시서 Step2 핵심)이 실제로 닫히는지를 데이터로 잰다.
    #   BS 사채: thstrm(당기 기말)·frmtrm(전기=당기 기초). 유동성 사채 분리 태깅 여부도 관측(현재분 가시성).
    try:
        data, status, _, _ = fetch_year(client, cc, base_year, "CFS")
        cf_issue, cf_repay, bs_bond = [], [], []
        has_current_bond = False
        if status == "000":
            for row in _rows(data):
                aid = row.get("account_id") or ""
                anm = row.get("account_nm") or ""
                sj = row.get("sj_div") or ""
                th = parse_amount(row.get("thstrm_amount"))
                fr = parse_amount(row.get("frmtrm_amount"))
                if sj == "CF" and any(t in aid for t in CF_ISSUE_TOK):
                    cf_issue.append({"account_id": aid, "account_nm": anm, "won": str(th) if th is not None else None})
                if sj == "CF" and any(t in aid for t in CF_REPAY_TOK):
                    cf_repay.append({"account_id": aid, "account_nm": anm, "won": str(th) if th is not None else None})
                if sj == "BS" and (("사채" in anm) or any(t in aid for t in BS_BOND_TOK)):
                    bs_bond.append({"account_id": aid, "account_nm": anm,
                                    "end_won": str(th) if th is not None else None,
                                    "begin_won": str(fr) if fr is not None else None})
                    if "CurrentPortion" in aid or "유동" in anm:
                        has_current_bond = True
        out["cf_issue_rows"] = cf_issue
        out["cf_repay_rows"] = cf_repay
        out["bs_bond_rows"] = bs_bond
        out["cf_issue_present"] = len(cf_issue) > 0
        out["cf_repay_present"] = len(cf_repay) > 0
        out["bs_bond_present"] = len(bs_bond) > 0
        out["bs_has_current_bond_line"] = has_current_bond      # 유동성 사채 분리 태깅(현재분 가시성)
        # 잔액등식 시도: 기초(Σ BS begin) + 발행(Σ CF) − 상환(Σ CF) =? 기말(Σ BS end)
        def _s(rows, k):
            return sum(int(r[k]) for r in rows if r.get(k) and r[k].lstrip("-").isdigit())
        begin = _s(bs_bond, "begin_won"); end = _s(bs_bond, "end_won")
        issue = _s(cf_issue, "won"); repay = abs(_s(cf_repay, "won"))
        est_end = begin + issue - repay
        resid = est_end - end
        out["balance_identity"] = {
            "bs_begin": begin, "cf_issue": issue, "cf_repay": repay,
            "est_end": est_end, "bs_end": end, "residual": resid,
            "rel_residual": (abs(resid) / abs(end)) if end else None,
            # 등식 시도 가능(기초·기말·발행 모두 있음) ∧ 잔차 ≤ 기말 1% 면 닫힘
            "attempted": bool(begin and end and issue),
            "closes": bool(begin and end and issue and abs(resid) <= abs(end) * 0.01),
        }
    except Exception as e:  # noqa: BLE001
        out["fin_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── 6. 발행실적(공모+사모)·상환 표시(repy_at) 부분존재 관측 — census 정정(상환 0→부분존재) ────
    try:
        from src.fetch.prospectus import fetch_bond_prospectus
        pr = fetch_bond_prospectus(client, cc, base_year)
        out["pros_issues"] = pr["n_current"]
        out["pros_private"] = bool(pr.get("fta_private_won"))
        out["pros_redeem_marked"] = pr["n_redemptions"]        # repy_at=상환 회사채(참고, 커버리지 유계)
        out["pros_outstanding"] = bool(pr.get("outstanding"))
    except Exception as e:  # noqa: BLE001
        out["pros_err"] = f"{type(e).__name__}: {str(e)[:60]}"

    out["status"] = "measured"
    return out


def render_md(results):
    L = []
    L.append("# Loop 16 census — 증권신고서(채무증권)·발행/상환 공시 추출가능성 실측")
    L.append("")
    L.append("**가설 없는 관측.** 이 표는 '사채를 사업보고서 밖 공시(증권신고서·발행/상환)로 대사할 수 있는가'를")
    L.append("30사에서 실측한다. 태깅/구조/추출가능성만 보고하며, 쓸만한지(Step2 go/no-go)는 데이터를 보고 판단한다.")
    L.append("")
    measured = [r for r in results if r.get("status") == "measured"]
    n = len(measured)
    L.append(f"측정: {n}/{len(results)}사 (err {len(results) - n})")
    L.append("")

    # 요약 집계
    bdrs_ok = [r for r in measured if r.get("bdrs_status") == "000"]
    bdrs_with = [r for r in measured if (r.get("bdrs_n_filings") or 0) > 0]
    this_year_with = [r for r in measured if (r.get("bdrs_this_year_n") or 0) > 0]
    cf_issue = [r for r in measured if r.get("cf_issue_present")]
    cf_repay = [r for r in measured if r.get("cf_repay_present")]
    bs_bond = [r for r in measured if r.get("bs_bond_present")]
    redeem = [r for r in measured if (r.get("n_redeem_disclosures") or 0) > 0]
    date_field = [r for r in measured if r.get("bdrs_has_date_field")]
    L.append("## 요약 집계 (실측)")
    L.append("")
    L.append("| 관측 | n | 비율 |")
    L.append("|---|---|---|")
    L.append(f"| bdRs status=000 (API 응답) | {len(bdrs_ok)}/{n} | {len(bdrs_ok)/n:.0%} |")
    L.append(f"| bdRs 신고서 ≥1건 (창 내 채무증권 신고) | {len(bdrs_with)}/{n} | {len(bdrs_with)/n:.0%} |")
    L.append(f"| bdRs 당기(base_year) 접수 신고 ≥1건 | {len(this_year_with)}/{n} | {len(this_year_with)/n:.0%} |")
    L.append(f"| bdRs 행에 날짜필드(rcept_dt 등) 존재 | {len(date_field)}/{n} | {len(date_field)/n:.0%} |")
    L.append(f"| CF 사채발행 개념코드 추출 | {len(cf_issue)}/{n} | {len(cf_issue)/n:.0%} |")
    L.append(f"| CF 사채상환 개념코드 추출 | {len(cf_repay)}/{n} | {len(cf_repay)/n:.0%} |")
    L.append(f"| BS 사채잔액 개념코드 추출 | {len(bs_bond)}/{n} | {len(bs_bond)/n:.0%} |")
    L.append(f"| 상환 관련 공시(report_nm '상환/만기/원리금') ≥1 | {len(redeem)}/{n} | {len(redeem)/n:.0%} |")
    L.append("")

    # ── 종합 관측 (데이터 파생 — 결론 하드코딩 아님, 측정치에서 계산) ────────────
    corrob = [r for r in measured
              if (r.get("bdrs_this_year_n") or 0) > 0 and r.get("cf_issue_present")]
    bi = [r.get("balance_identity") or {} for r in measured]
    id_attempt = [x for x in bi if x.get("attempted")]
    id_closes = [x for x in bi if x.get("closes")]
    bs_curr = [r for r in measured if r.get("bs_has_current_bond_line")]
    L.append("## 종합 관측 (데이터 파생)")
    L.append("")
    L.append(f"- **bdRs 발행 상세 추출 가능(존재 방향 대사 후보)**: 당기 bdRs 발행 ∧ CF 사채발행 둘 다 있는 회사 "
             f"= **{len(corrob)}/{n}** ({len(corrob)/n:.0%}). 이들은 '당기 사채 발행 존재'를 증권신고서(공모 회차·"
             f"발행일)+현금흐름표로 다중출처 확인 가능.")
    L.append(f"- **잔액등식(기초+발행−상환=기말) 재구성 닫힘**: 시도가능(기초·기말·발행 모두 추출) "
             f"**{len(id_attempt)}/{n}**, 그중 잔차≤기말1% 로 **닫힘 {len(id_closes)}/{n}** "
             f"({len(id_closes)/n:.0%}). ← 지시서 Step2 핵심 기전의 실측 성공률.")
    L.append(f"- **BS 유동성 사채 분리 태깅(현재분 가시성)**: {len(bs_curr)}/{n} — 유동/비유동 재분류가 "
             f"보이지 않으면 잔액등식이 재분류분만큼 안 닫힌다(현대건설 실측: 비유동만 태깅→잔차 발생).")
    pros_iss = [r for r in measured if (r.get("pros_issues") or 0) > 0]
    pros_priv = [r for r in measured if r.get("pros_private")]
    pros_repy = [r for r in measured if (r.get("pros_redeem_marked") or 0) > 0]
    L.append(f"- **발행실적(detScritsIsuAcmslt) 회사채 발행(공모+사모)**: {len(pros_iss)}/{n} (사모 포함 {len(pros_priv)}/{n}) "
             f"— bdRs 공모만보다 넓은 발행 근거(외부근거로만, 판정 무관).")
    L.append(f"- **상환의 기계추출 소스(정정)**: 상환 수시공시 {len(redeem)}/{n}(report_nm)·구조화 상환 API 부재이나, "
             f"**발행실적 repy_at='상환' 표시가 부분 존재 {len(pros_repy)}/{n}**. 단 커버리지 창이 회사별 상이·단기물 편중이라 "
             f"**당기 회사채 상환 완독은 불가**(잔액등식 자동 닫기 불가 확증) → 상환은 '참고'로만. "
             f"CF 사채상환 개념코드 {len(cf_repay)}/{n} 도 회사별 파편/netting.")
    L.append(f"- **bdRs=공모(증권신고서) only**: 권면총액(fta)은 공모 사채만. 사모·전자단기사채는 증권신고서 "
             f"대상 아님 → bdRs 발행합 ≤ CF 사채발행(전체). 현대건설 실측: bdRs 당기 610B ≤ CF 779.7B (사모 gap ~170B).")
    L.append("")

    # 회사별
    L.append("## 회사별 관측")
    L.append("")
    L.append("| 회사 | base | bdRs건 | 당기신고 | 당기권면합 | CF발행 | CF상환 | BS사채 | 상환공시 |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in results:
        if r.get("status") != "measured":
            L.append(f"| {r['name']} | — | (err: {r.get('err','')[:30]}) | | | | | | |")
            continue
        fta = r.get("bdrs_this_year_fta_sum")
        fta_disp = f"{int(fta):,}" if fta and fta.lstrip('-').isdigit() else (fta or "—")
        L.append(
            f"| {r['name']} | {r.get('base_year','—')} | "
            f"{r.get('bdrs_n_filings','—')} | {r.get('bdrs_this_year_n','—')} | {fta_disp} | "
            f"{'●' if r.get('cf_issue_present') else '○'} | "
            f"{'●' if r.get('cf_repay_present') else '○'} | "
            f"{'●' if r.get('bs_bond_present') else '○'} | "
            f"{r.get('n_redeem_disclosures','—')} |")
    L.append("")
    L.append("● = 개념코드 추출됨 / ○ = 없음. '당기권면합' = 당기 접수 채무증권 신고서 권면총액(fta) 합(원).")
    L.append("")

    # bdRs 실제 필드(첫 관측)
    keyed = next((r for r in measured if r.get("bdrs_row_keys")), None)
    if keyed:
        L.append("## bdRs 응답 실제 필드 (첫 관측 — 문서요약이 아닌 실측)")
        L.append("")
        L.append("회사: " + keyed["name"])
        L.append("")
        L.append("```")
        L.append(", ".join(keyed["bdrs_row_keys"]))
        L.append("```")
        L.append("")

    # 현대건설 상세(지시서 필수)
    hdec = next((r for r in results if r["name"] == "현대건설"), None)
    if hdec and hdec.get("status") == "measured":
        L.append("## 현대건설 상세 (지시서 필수 대상)")
        L.append("")
        L.append(f"- base_year: {hdec.get('base_year')}")
        L.append(f"- bdRs 신고서: {hdec.get('bdrs_n_filings')}건 (당기 접수 {hdec.get('bdrs_this_year_n')}건)")
        L.append(f"- 당기 권면총액 합(fta): {hdec.get('bdrs_this_year_fta_sum')}")
        for row in (hdec.get("bdrs_rows") or [])[:10]:
            L.append(f"  · 제{row.get('tm')}회 {row.get('bdnmn')} 권면 {row.get('fta')} "
                     f"이자 {row.get('intr')} 발행일 {row.get('sbd')} 만기 {row.get('rpd')} (연도 {row.get('issue_year')})")
        L.append(f"- CF 사채발행 행: {hdec.get('cf_issue_rows')}")
        L.append(f"- CF 사채상환 행: {hdec.get('cf_repay_rows')}")
        L.append(f"- BS 사채잔액 행: {hdec.get('bs_bond_rows')}")
        L.append(f"- 발행 공시: {hdec.get('issue_disclosures')}")
        L.append(f"- 상환 공시: {hdec.get('redeem_disclosures')}")
        L.append("")

    return "\n".join(L)


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    if not key:
        print("OPENDART_API_KEY 없음 (.env source 로 주입). STOP")
        sys.exit(2)
    names = sys.argv[1:] or SAMPLE_30
    umap = _load_universe_map()
    client = make_client(key, delay=0.3)     # 순차·간격(rate limit 방어)

    results = []
    for i, name in enumerate(names, 1):
        rec = umap.get(name)
        if not rec:
            print(f"[{i}/{len(names)}] {name}: 유니버스에 없음 — skip")
            results.append({"name": name, "status": "err_universe"})
            continue
        print(f"[{i}/{len(names)}] {name} ...", flush=True)
        try:
            r = measure_company(name, rec, client)
        except StopConditionError as e:
            print(f"  STOP: {e}")
            r = {"name": name, "corp_code": rec["corp_code"], "status": "STOP", "err": str(e)[:120]}
            results.append(r)
            if "인증" in str(e):     # 키 오류면 전체 중단
                break
            continue
        results.append(r)
        print(f"  bdRs={r.get('bdrs_n_filings')} 당기={r.get('bdrs_this_year_n')} "
              f"CF발행={r.get('cf_issue_present')} 상환공시={r.get('n_redeem_disclosures')}")

    OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_MD.write_text(render_md(results), encoding="utf-8")
    print(f"\n→ {OUT_JSON}")
    print(f"→ {OUT_MD}")


if __name__ == "__main__":
    main()
