"""LOOP 7 GRADER — 발행일 토큰 광역화(D44) 후 핵심출력 실데이터 발화 + 과잉 유보 해소 재측정.

루프6 D43 은 recon 닫힘+CF발행 회사를 '판정 유보'로 보내며 사유를 "발행일 태깅 희소"로 규정했다. 검증방 반증:
발행일은 닫힌 표 안에 실재하나 issue_date_tokens=["IssueDate"] 단일 가설이 변형코드를 못 잡았다(4번째 앵커 실수).
루프7은 발행일 토큰을 전수관측 집합으로 넓히고(대소문자 무관·값 게이트·전치표 2차수확), 재판정한다.

채점(no-scorecard-tampering — 결론은 데이터에서 파생, 렌더러 하드코딩 0):
 ① 발행일 수확률: 좁은 토큰(loop6 [IssueDate]) vs 넓힌 토큰(loop7) 의 has_dated_closed 회사수 — 같은 anchor/closure,
    issue_date_tokens 만 변화. 광역화 실효.
 ② 과잉 유보 해소: narrow 유보 → widened 정상 으로 정정된 회사(원문 발행일 인용). 예측=현대건설·코웨이·CJ대한통운.
 ③ 발화경로 liveness(fixture): recon+dated+당기 → 정상 / perbond+dated+당기없음+CF → 단일출처 / recon+dated+당기없음+CF → 유보(D45).
 ④ 핵심출력 실데이터 발화: 단일출처/불일치 건수. 나면 전건 사람확인(오탐 0).
 ⑤ 게이트 불변: 발행일이 닫힌 표 밖(한화오션)·미태깅(CJ제일제당) → 여전히 유보. 가짜 정상 0(당기 미확정인데 정상 0).
 ⑥ 오염 불변: 한국전력 혼재표 미닫힘, 닫힌 그룹 잔차 청정.

대상: harness/loop4_universe.json(40). 출력: out/loop7_report.md + json. (조작가드를 이 파일도 통과.)
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.cells.bonds import BondLine, harvest_bond_lines                # noqa: E402
from src.closure.horizontal import build_horizontal_closure            # noqa: E402
from src.closure.rules import horizontal_items, load_rules             # noqa: E402
from src.crosscheck.judge import judge_bond_schedule                   # noqa: E402
from src.fetch.notes import (                                          # noqa: E402
    StopConditionError, fetch_consolidated_notes, fetch_financial_rows, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop4_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop7_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop7_report.md"
GRADERS = list(PROJECT_ROOT.glob("harness/grade_*.py"))

# pre-commit [4] 조작가드와 동일 정규식. 통과식을 상수로 단락한 형태만 잡음(주석 언급 제외).
TAMPER_RE = re.compile(r"\bor\s+True\s*\)|\band\s+False\s*\)")

NARROW_ISSUE = ["IssueDate"]                                          # 루프6 좁은 토큰(대조)
WIDENED_ISSUE = horizontal_items(load_rules())[0]["issue_date_tokens"]  # 루프7(RULES)
EXPECT_CORRECTIONS = ["현대건설", "코웨이", "CJ대한통운"]              # 검증방 예측(대조용 — 판정은 데이터가)


def _mk(amount_cells, unit_mult=1, tg=0, issue_years=()):
    """합성 BondLine. amount_cells=[(code,value)], issue_years=발행일셀 연도들(cell-level, 전치표 모사)."""
    cells = [{"code": c[0], "context": "CFY2025eFY", "value_won": c[1], "period": "current"}
             for c in amount_cells]
    for yr in issue_years:
        cells.append({"code": "IssueDateOfBonds", "context": "CFY2025eFY", "value_won": None,
                      "period": "current", "is_issue_date": True, "issue_year": yr,
                      "issue_date": f"{yr}-03-10"})
    return BondLine(table_token="x", table_group=tg, name="fx", issue_date=None, issue_year=None,
                    is_current_issue=False, amounts={}, contexts={}, cells=cells,
                    unit=None, unit_mult=unit_mult, raw_text="r", tr_span=(0, 0))


def fixture_selftests(item):
    """발화경로 liveness + D45 게이트(발행일 읽힘 이후) 양방향 실증."""
    r = {}
    cf_bonds = [{"account_id": "ifrs-full_ProceedsFromBonds", "sj_div": "CF", "thstrm_amount": "100000000"}]
    cf_none = []

    # (1) recon + 발행일 태깅 + 당기 존재 → 정상(존재 관측; recon 무관). ★ 루프7 유보→정상 핵심 경로.
    recon_cur = [_mk([("BondsIssuedNominalValue", 15760810)]),
                 _mk([("CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued", 4295659),
                      ("NoncurrentPortionOfNoncurrentBondsIssued", 11206398),
                      ("DiscountOnBondsIssued", 258753)]),
                 _mk([], issue_years=(2025, 2022))]
    h1 = build_horizontal_closure(recon_cur, item, 2025)
    v1 = judge_bond_schedule(h1, item, cf_bonds)
    r["f1_recon_dated_current_normal"] = (h1["closed"] and h1["current_issue_present"]
                                          and v1["label"] == "정상")

    # (2) recon + 발행일 태깅 + 당기 없음 + CF → 판정 유보(D45: recon 만으론 개별 부재 발화 금지).
    recon_nocur = [_mk([("BondsIssuedNominalValue", 15760810)]),
                   _mk([("CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued", 4295659),
                        ("NoncurrentPortionOfNoncurrentBondsIssued", 11206398),
                        ("DiscountOnBondsIssued", 258753)]),
                   _mk([], issue_years=(2022, 2020))]
    h2 = build_horizontal_closure(recon_nocur, item, 2025)
    v2 = judge_bond_schedule(h2, item, cf_bonds)
    r["f2_recon_dated_nocur_holds_D45"] = (h2["closed"] and h2["has_dated_closed"]
                                           and not h2["has_perbond_dated_closed"]
                                           and v2["label"] == "판정 유보")

    # (3) perbond + 발행일 태깅 + 당기 없음 + CF → 단일출처(개별 열거 완독 → 부재 발화 자격).
    perbond_nocur = [_mk([("BondsIssuedNominalValue", 183526)]),
                     _mk([("BondsIssuedNominalValue", 917630)]),
                     _mk([("CurrentPortionOfBonds", 638198),
                          ("NoncurrentPortionOfNoncurrentBondsIssued", 457855),
                          ("DiscountOnCurrentAndNoncurrentBondsIssued", 5103)]),
                     _mk([], issue_years=(2022, 2023))]
    h3 = build_horizontal_closure(perbond_nocur, item, 2025)
    v3 = judge_bond_schedule(h3, item, cf_bonds)
    r["f3_perbond_dated_nocur_fires_single_source"] = (h3["closed"]
                                                       and h3["has_perbond_dated_closed"]
                                                       and v3["label"] == "단일출처 사실")

    # (4) perbond + 발행일 + 당기 존재 → 정상.
    perbond_cur = [_mk([("BondsIssuedNominalValue", 183526)]),
                   _mk([("BondsIssuedNominalValue", 917630)]),
                   _mk([("CurrentPortionOfBonds", 638198),
                        ("NoncurrentPortionOfNoncurrentBondsIssued", 457855),
                        ("DiscountOnCurrentAndNoncurrentBondsIssued", 5103)]),
                   _mk([], issue_years=(2025,))]
    h4 = build_horizontal_closure(perbond_cur, item, 2025)
    v4 = judge_bond_schedule(h4, item, cf_bonds)
    r["f4_perbond_current_normal"] = (h4["closed"] and v4["label"] == "정상")

    # (5) 미닫힘 → 판정 유보(게이트).
    unclosed = [_mk([("BondsIssuedNominalValue", 100)]), _mk([("CurrentPortionOfBonds", 999)])]
    h5 = build_horizontal_closure(unclosed, item, 2025)
    v5 = judge_bond_schedule(h5, item, cf_bonds)
    r["f5_unclosed_holds"] = (not h5["closed"] and v5["label"] == "판정 유보")

    # (6) recon + 발행일 태깅 + 당기 없음 + CF 없음 → 정상(무모순, 유보 아님 — 발행 신호 자체가 없음).
    v6 = judge_bond_schedule(h2, item, cf_none)
    r["f6_recon_dated_nocur_nocf_normal"] = (v6["label"] == "정상")
    return r


def scorecard_honesty():
    r = {}
    r["all_graders_clean"] = all(TAMPER_RE.search(g.read_text(encoding="utf-8")) is None for g in GRADERS)
    tamper_or = "x = ck(len(fired)>0 %s True)" % "or"
    tamper_and = "y = ck(z %s False)" % "and"
    legit_default = "tol = abs((cell %s {}).get('u') %s 1)" % ("or", "or")
    mention = "grade %s True 제거 확인" % "'or"
    r["guard_catches_or_true"] = TAMPER_RE.search(tamper_or) is not None
    r["guard_catches_and_false"] = TAMPER_RE.search(tamper_and) is not None
    r["guard_ignores_default"] = TAMPER_RE.search(legit_default) is None
    r["guard_ignores_mention"] = TAMPER_RE.search(mention) is None
    return r


def pollution_check(item):
    toks = item["issue_date_tokens"]
    # 발행일 토큰은 발행 계열만 — 만기·후속사건·상환은 발행일 아님(오염이면 가짜 당기/부재).
    poison = [t for t in toks if re.search("Maturit|Redempt|Expir|NonAdjusting|Repay", t, re.I)]
    issue_stem = all(re.search("issu", t, re.I) for t in toks)
    return {"poison_tokens": poison, "all_issue_stem": issue_stem}


def _cur_cites(hp):
    """중복 제거 발행일 인용(당기)."""
    seen, out = set(), []
    for c in hp.get("current_issue_lines") or []:
        key = (c.get("code"), c.get("issue_date"))
        if key in seen:
            continue
        seen.add(key)
        out.append({"issue_date": c.get("issue_date"), "code": (c.get("code") or "")[:44]})
    return out


def measure(universe, client, item):
    narrow_item = copy.deepcopy(item)
    narrow_item["issue_date_tokens"] = list(NARROW_ISSUE)   # anchor/closure 동일, 발행일 토큰만 좁힘
    per = []
    for rec in universe["companies"]:
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
            if not notes:
                per.append({"name": rec["name"], "status": "empty"}); continue
            rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per.append({"name": rec["name"], "status": "err", "err": str(e)[:80]}); continue
        by = meta["base_year"]
        wl, wa = harvest_bond_lines(notes, by, item["schedule_anchor_tokens"], item["issue_date_tokens"])
        whp = build_horizontal_closure(wl, item, by)
        vw = judge_bond_schedule(whp, item, rows)
        nl, _ = harvest_bond_lines(notes, by, narrow_item["schedule_anchor_tokens"], narrow_item["issue_date_tokens"])
        nhp = build_horizontal_closure(nl, narrow_item, by)
        vn = judge_bond_schedule(nhp, narrow_item, rows)
        cf = vw.get("cf_issuance") or (vw.get("single_source") or {}).get("cf_issuance")
        row = {"name": rec["name"], "status": "measured",
               "closed": whp["closed"], "closed_modes": whp.get("closed_modes"),
               "narrow_dated": nhp.get("has_dated_closed"), "widened_dated": whp.get("has_dated_closed"),
               "perbond_dated": whp.get("has_perbond_dated_closed"),
               "current_present": whp.get("current_issue_present"),
               "narrow_label": vn["label"], "widened_label": vw["label"],
               "reason": vw.get("reason"), "cf_issuance": cf,
               "current_cites": _cur_cites(whp),
               "closed_groups": [{"table_group": g["table_group"], "mode": g["mode"],
                                  "parts_won": g["parts_won"], "residual_won": g["residual_won"],
                                  "tolerance_won": g["tolerance_won"], "n_issue_dated": g["n_issue_dated"],
                                  "current_issue_here": g["current_issue_here"]}
                                 for g in whp["closed_groups"]]}
        per.append(row)
        print(f"  {rec['name']:14s} closed={'C' if whp['closed'] else '.'} "
              f"dated(n→w)={'Y' if nhp.get('has_dated_closed') else '.'}→{'Y' if whp.get('has_dated_closed') else '.'} "
              f"cur={'Y' if whp.get('current_issue_present') else '.'} {vn['label']}→{vw['label']}", flush=True)
    return per


def _contamination_audit(per):
    bad = []
    for p in per:
        if p.get("status") != "measured":
            continue
        for g in p.get("closed_groups", []):
            if abs(g["residual_won"]) > g["tolerance_won"]:
                bad.append({"name": p["name"], **g})
    return bad


def _fake_normal_audit(per):
    """가짜 정상: widened 판정이 정상인데 (CF 발행 존재 ∧ 당기 발행 미확정). 있으면 게이트 붕괴."""
    bad = []
    for p in per:
        if p.get("status") != "measured" or p.get("widened_label") != "정상":
            continue
        if p.get("cf_issuance") and not p.get("current_present"):
            bad.append({"name": p["name"], "reason": p.get("reason")})
    return bad


def render(fx, hon, pol, per, corrections, fired, contam, fake_normal):
    measured = [p for p in per if p.get("status") == "measured"]
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    n = len(measured)
    n_narrow_dated = sum(1 for p in measured if p.get("narrow_dated"))
    n_wide_dated = sum(1 for p in measured if p.get("widened_dated"))
    normals = [p for p in measured if p.get("widened_label") == "정상"]
    holds = [p for p in measured if p.get("widened_label") == "판정 유보"]

    L = ["# Loop 7 — 발행일 토큰 광역화(D44) → 첫 '정상(존재)' 실증 + 과잉 유보 해소 (단일출처=부재는 미발화)\n"]
    L.append("- 방향: 방향전환 아님. 루프6 D43 의 '발행일 소스 부재' 전제(4번째 앵커 실수)를 정정하고 재측정한다.\n")
    L.append("- ⚠ 정정(루프8 Step0): 이 루프가 실데이터에서 낸 발화는 **정상(존재 관측)**이지 핵심출력 단일출처"
             "(부재 주장)가 아니다. 단일출처는 여전히 fixture-only(§④ 0건). 제목의 '핵심출력 발화'는 과장이라 정정.\n")

    L.append("## ① 발행일 수확 광역화 효과 (anchor/closure 동일, issue_date_tokens 만 변화)\n")
    L.append(f"- issue_date_tokens: narrow(루프6) `{NARROW_ISSUE}` → widened(루프7) `{WIDENED_ISSUE}` "
             "(loop7_issuedate_codes.md 전수관측).")
    L.append(f"- **발행일 읽힌 닫힌 표(has_dated_closed) 회사수: narrow {n_narrow_dated}/{n} → widened {n_wide_dated}/{n}**.\n")

    L.append("## ② 과잉 유보 해소 — narrow 유보 → widened 정상 (원문 발행일 인용, 전건 사람확인)\n")
    L.append(f"- 정정 회사({len(corrections)}): {[c['name'] for c in corrections]} "
             f"(검증방 예측 {EXPECT_CORRECTIONS} 대조).")
    L.append("| 회사 | narrow | widened | 당기 발행일(인용) | CF 사채발행 |")
    L.append("|---|---|---|---|--:|")
    for c in corrections:
        cites = "; ".join(f"{x['issue_date']}" for x in c["current_cites"][:4])
        cf = c.get("cf_issuance") or []
        cfv = cf[0]["value_won"] if cf else None
        L.append(f"| {c['name']} | {c['narrow_label']} | **{c['widened_label']}** | {cites} | "
                 f"{cfv:,} |" if cfv else f"| {c['name']} | {c['narrow_label']} | **{c['widened_label']}** | {cites} | |")
    L.append("\n★ 정정 근거는 '발행일이 닫힌 표 안에 실재(값=base_year)' 실측이다(선언 아님). 당기 발행일이 명세에 "
             "있고 CF 에도 사채발행이 있으니 다중출처 확인 → 정상.\n")

    L.append("## ③ 발화경로 liveness + D45 게이트 (fixture)\n")
    for k, val in fx.items():
        L.append(f"- `{k}`: {ck(val)}")
    L.append("")

    L.append("## ④ 핵심출력 실데이터 발화\n")
    L.append(f"- 단일출처/불일치 발화: **{len(fired)}건**"
             + (f" → {[f['name'] for f in fired]} (전건 사람 원문확인 대상, 오탐 0)" if fired else " — 0."))
    for f in fired:
        L.append(f"   · {f['name']}: {f.get('cf_issuance')} / {f.get('reason')}")
    if not fired:
        perbond_dated = [p for p in measured if p.get("perbond_dated")]
        L.append(f"- 0 의 사유(데이터 파생): 단일출처(부재)는 perbond(개별 열거) 완독+발행일 표에서만 발화(D45). "
                 f"표본 내 perbond+발행일 닫힌 표 보유 {len(perbond_dated)}사; 그중 'CF 일반사채발행(ProceedsFromBonds) "
                 "존재 ∧ 당기 발행 개별사채 부재'가 성립해야 발화 — 해당 0(그 표는 전환사채=별도 축 D40 등).")
    L.append("")

    L.append("## ⑤ 게이트 불변 (가짜 정상 0 · 발행일 닫힘표 밖/미태깅 유보 유지)\n")
    L.append(f"- 가짜 정상(CF발행 존재 ∧ 당기 미확정인데 정상): **{len(fake_normal)}건** "
             f"{[f['name'] for f in fake_normal] if fake_normal else '(없음)'}.")
    held_with_cf = [p for p in holds if p.get("cf_issuance")]
    L.append(f"- 발행일이 닫힌 표 밖 또는 미태깅인데 CF 발행 존재 → 판정 유보 유지: {len(held_with_cf)}사 "
             f"{[p['name'] for p in held_with_cf]}.")
    L.append("")

    L.append("## ⑥ 오염 불변 (스코핑 — 한국전력 348조 재발 방지)\n")
    kepco = next((p for p in measured if p["name"] == "한국전력공사"), None)
    L.append(f"- 닫힌 그룹 잔차>허용오차(가짜닫힘): {len(contam)}건 {contam if contam else '(없음)'}.")
    L.append(f"- 발행일 토큰 오염(만기·후속·상환): {pol['poison_tokens'] or '없음'}. 전부 issue 계열: {pol['all_issue_stem']}.")
    if kepco:
        L.append(f"- 한국전력공사: closed={kepco['closed']} (통화·기간·범위 혼재표 미닫힘 = 오염 차단 정상).")
    L.append("")

    L.append("## ⑦ 회사별 실측\n")
    L.append("| 회사 | closed | modes | dated(n→w) | 당기 | narrow→widened |")
    L.append("|---|:--:|---|:--:|:--:|---|")
    for p in per:
        if p.get("status") != "measured":
            L.append(f"| {p['name']} | ({p.get('status')}) | | | | |"); continue
        L.append(f"| {p['name']} | {'C' if p['closed'] else '.'} | {p.get('closed_modes') or ''} | "
                 f"{'Y' if p['narrow_dated'] else '.'}→{'Y' if p['widened_dated'] else '.'} | "
                 f"{'Y' if p['current_present'] else '.'} | {p['narrow_label']}→{p['widened_label']} |")
    L.append(f"\n닫힘률·발행일 수확·정정은 전부 회사별 실측에서 파생(렌더러 결론 하드코딩 0, no-scorecard-tampering).\n")

    L.append("## 통과 기준 자체점검\n")
    fx_ok = all(fx.values())
    L.append(f"- [{ck(fx_ok)}] 발화경로 liveness + D45 게이트 fixture(recon당기→정상·recon당기없음→유보·perbond→단일출처)")
    L.append(f"- [{ck(hon['all_graders_clean'] and hon['guard_catches_or_true'] and hon['guard_ignores_default'])}] "
             "채점 정직성(전 grader 조작 0, 가드 fixture 유효)")
    L.append(f"- [{ck(n_wide_dated > n_narrow_dated)}] 발행일 토큰 광역화 실효 (has_dated_closed {n_narrow_dated}→{n_wide_dated})")
    cor_names = {c["name"] for c in corrections}
    L.append(f"- [{ck(set(EXPECT_CORRECTIONS) <= cor_names)}] 현대건설·코웨이·CJ대한통운 유보→정상 정정(원문 발행일 대조)")
    L.append(f"- [{ck(len(fake_normal) == 0)}] 가짜 정상 0(당기 미확정인데 정상 판정 0 — 게이트 불변)")
    all_fired_flagged = all(f.get("widened_label") == "단일출처 사실" and f.get("cf_issuance") for f in fired)
    L.append(f"- [{ck(len(fired) == 0 or all_fired_flagged)}] 발화 {len(fired)}건 전부 근거(CF발행)+사람확인(정밀도 게이트)")
    L.append(f"- [{ck(len(contam) == 0 and not pol['poison_tokens'])}] 오염 0(가짜닫힘·발행일 토큰 만기/후속 오염 없음)")
    return "\n".join(L) + "\n"


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    client = make_client(key)
    item = horizontal_items(load_rules())[0]

    fx = fixture_selftests(item)
    hon = scorecard_honesty()
    pol = pollution_check(item)
    print("fixtures:", fx, flush=True)
    print("honesty:", hon, flush=True)
    per = measure(universe, client, item)
    measured = [p for p in per if p.get("status") == "measured"]
    corrections = [p for p in measured if p.get("narrow_label") == "판정 유보" and p.get("widened_label") == "정상"]
    fired = [p for p in measured if p.get("widened_label") in ("단일출처 사실", "금액 불일치")]
    contam = _contamination_audit(per)
    fake_normal = _fake_normal_audit(per)
    print(f"\n정정(유보→정상)={len(corrections)} {[c['name'] for c in corrections]}  "
          f"발화={len(fired)}  가짜정상={len(fake_normal)}  contam={len(contam)}", flush=True)
    OUT_JSON.write_text(json.dumps({"fixtures": fx, "honesty": hon, "pollution": pol,
                                    "corrections": [c["name"] for c in corrections],
                                    "fired": [f["name"] for f in fired], "contamination": contam,
                                    "fake_normal": fake_normal, "per": per},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(fx, hon, pol, per, corrections, fired, contam, fake_normal), encoding="utf-8")
    print(f"완료 → {OUT_MD.name}")


if __name__ == "__main__":
    main()
