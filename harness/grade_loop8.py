"""LOOP 8 GRADER — 표본 확장으로 단일출처(개별 발행 부재) 실발화 시도 + 안 되면 소스 희소성 census 확정.

루프7 정정(D46): 실발화한 라벨은 정상(존재)이지 핵심출력 단일출처(부재)가 아니다. 단일출처는 네 조건 동시충족에서만
난다(D45·D46): perbond 완독 ∧ 발행일 태깅 ∧ CF 일반사채발행(ProceedsFromBonds) ∧ 당기 개별 부재. 현 40사엔 0
(솔브레인=전환사채 D40배제). 루프8은 표본을 사채발행 잦은 중견·중소로 확장해 이 교집합의 실재를 실측한다.

채점(no-scorecard-tampering — 결론은 census 데이터에서 파생, 렌더러 하드코딩 0):
 ① 표본 확장 census: perbond+발행일 닫힌 표 보유율·4조건 교집합 수(소스 희소성 실측).
 ② 단일출처 발화: 실데이터 건수. 나면 전건 사람확인(오탐 0). 안 나오면 소스 희소성 census 로 규정.
 ③ 루프7 회귀: 현대건설·코웨이·CJ대한통운 정상 유지, 한국전력 미닫힘 유지, 닫힘 회귀 0.
 ④ 게이트 불변: 단일출처 발화는 전부 perbond(부재 자격, D45). 가짜정상 0(CF발행∧당기미확정인데 정상).
 ⑤ 발화경로 liveness(fixture): perbond+dated+당기없음+CF → 단일출처 실제로 켜진다(0 은 경로사망 아님).

대상: harness/loop8_universe.json(71 = 40 + 사채발행 잦은 확장 31). 출력: out/loop8_report.md + json. 조작가드 통과.
"""
from __future__ import annotations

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

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop8_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop8_report.md"
GRADERS = list(PROJECT_ROOT.glob("harness/grade_*.py"))

TAMPER_RE = re.compile(r"\bor\s+True\s*\)|\band\s+False\s*\)")   # pre-commit [4] 조작가드와 동일
LOOP7_NORMALS = ["현대건설", "코웨이", "CJ대한통운"]              # 루프7 유보→정상 3사(회귀 대조)


def _mk(amount_cells, unit_mult=1, tg=0, issue_years=(), issue_dim=1):
    """합성 BondLine. amount_cells=[(code,value)] 또는 [(code,value,dim)], issue_years=발행일셀 연도.

    ★ 루프9 D48 정정: 개별사채(perbond) 완독은 멤버축 깊이(ACONTEXT 의 Member 개수=dim_depth)로 판별한다.
    dim 을 셀별로 넣어 개별사채(dim>min)와 grand-total(min dim)을 구분한다. dim 생략 시 0(총계/소계 레벨).
    옛 fixture(전 셀 dim=0)는 개별사채 멤버가 없어 새 판별에서 perbond 로 안 잡힌다 → 정직한 실패였다(정정).
    """
    cells = []
    for c in amount_cells:
        dim = c[2] if len(c) > 2 else 0
        ctx = "CFY2025eFY" + "_x_ConsolidatedMember" * dim
        cells.append({"code": c[0], "context": ctx, "value_won": c[1], "period": "current"})
    for yr in issue_years:
        cells.append({"code": "IssueDateOfBonds",
                      "context": "CFY2025eFY" + "_x_ConsolidatedMember" * issue_dim, "value_won": None,
                      "period": "current", "is_issue_date": True, "issue_year": yr,
                      "issue_date": f"{yr}-03-10"})
    return BondLine(table_token="x", table_group=tg, name="fx", issue_date=None, issue_year=None,
                    is_current_issue=False, amounts={}, contexts={}, cells=cells,
                    unit=None, unit_mult=unit_mult, raw_text="r", tr_span=(0, 0))


def fixture_selftests(item):
    """발화경로 liveness — 단일출처(부재)가 4조건에서 실제로 켜지는지(0 발화가 경로사망이 아님을 증명)."""
    r = {}
    cf_bonds = [{"account_id": "ifrs-full_ProceedsFromBonds", "sj_div": "CF", "thstrm_amount": "100000000"}]

    # (1) perbond(멤버 dim=2, 정본코드) + grand(dim=1) + 발행일 + 당기 없음 + CF → 단일출처(★ 핵심출력 경로 liveness).
    #     루프9 D48 정정: 개별사채는 멤버축 dim>min 이라야 perbond 로 잡힌다(옛 dim=0 fixture 는 정직한 실패였음).
    perbond_nocur = [_mk([("BondsIssuedNominalValue", 183526, 2)]),
                     _mk([("BondsIssuedNominalValue", 917630, 2)]),
                     _mk([("BondsIssuedNominalValue", 1101156, 1),
                          ("CurrentPortionOfBonds", 638198, 1),
                          ("NoncurrentPortionOfNoncurrentBondsIssued", 457855, 1),
                          ("DiscountOnCurrentAndNoncurrentBondsIssued", 5103, 1)]),
                     _mk([], issue_years=(2022, 2023), issue_dim=2)]
    h1 = build_horizontal_closure(perbond_nocur, item, 2025)
    v1 = judge_bond_schedule(h1, item, cf_bonds)
    r["f1_perbond_dated_nocur_fires_single_source"] = (h1["closed"]
                                                       and h1["has_perbond_dated_closed"]
                                                       and v1["label"] == "단일출처 사실")

    # (2) perbond + 발행일 + 당기 존재 → 정상(존재).
    perbond_cur = [_mk([("BondsIssuedNominalValue", 183526, 2)]),
                   _mk([("BondsIssuedNominalValue", 917630, 2)]),
                   _mk([("BondsIssuedNominalValue", 1101156, 1),
                        ("CurrentPortionOfBonds", 638198, 1),
                        ("NoncurrentPortionOfNoncurrentBondsIssued", 457855, 1),
                        ("DiscountOnCurrentAndNoncurrentBondsIssued", 5103, 1)]),
                   _mk([], issue_years=(2022, 2025), issue_dim=2)]
    h2 = build_horizontal_closure(perbond_cur, item, 2025)
    v2 = judge_bond_schedule(h2, item, cf_bonds)
    r["f2_perbond_current_normal"] = (h2["closed"] and v2["label"] == "정상")

    # (3) recon + 발행일 + 당기 없음 + CF → 판정 유보(D45: recon 만으론 부재 발화 금지).
    recon_nocur = [_mk([("BondsIssuedNominalValue", 15760810)]),
                   _mk([("CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued", 4295659),
                        ("NoncurrentPortionOfNoncurrentBondsIssued", 11206398),
                        ("DiscountOnBondsIssued", 258753)]),
                   _mk([], issue_years=(2022, 2020))]
    h3 = build_horizontal_closure(recon_nocur, item, 2025)
    v3 = judge_bond_schedule(h3, item, cf_bonds)
    r["f3_recon_dated_nocur_holds_D45"] = (h3["closed"] and h3["has_dated_closed"]
                                           and not h3["has_perbond_dated_closed"]
                                           and v3["label"] == "판정 유보")

    # (4) 미닫힘 → 판정 유보(게이트).
    unclosed = [_mk([("BondsIssuedNominalValue", 100)]), _mk([("CurrentPortionOfBonds", 999)])]
    h4 = build_horizontal_closure(unclosed, item, 2025)
    v4 = judge_bond_schedule(h4, item, cf_bonds)
    r["f4_unclosed_holds"] = (not h4["closed"] and v4["label"] == "판정 유보")
    return r


def scorecard_honesty():
    r = {}
    r["all_graders_clean"] = all(TAMPER_RE.search(g.read_text(encoding="utf-8")) is None for g in GRADERS)
    tamper_or = "x = ck(len(fired)>0 %s True)" % "or"
    tamper_and = "y = ck(z %s False)" % "and"
    legit_default = "tol = abs((cell %s {}).get('u') %s 1)" % ("or", "or")
    r["guard_catches_or_true"] = TAMPER_RE.search(tamper_or) is not None
    r["guard_catches_and_false"] = TAMPER_RE.search(tamper_and) is not None
    r["guard_ignores_default"] = TAMPER_RE.search(legit_default) is None
    return r


def pollution_check(item):
    toks = item["issue_date_tokens"]
    poison = [t for t in toks if re.search("Maturit|Redempt|Expir|NonAdjusting|Repay", t, re.I)]
    return {"poison_tokens": poison, "all_issue_stem": all(re.search("issu", t, re.I) for t in toks)}


def measure(universe, client, item):
    per = []
    for rec in universe["companies"]:
        name = rec["name"]
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
            if not notes:
                per.append({"name": name, "tier": rec.get("tier"), "status": "empty"}); continue
            rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per.append({"name": name, "tier": rec.get("tier"), "status": "err", "err": str(e)[:70]}); continue
        by = meta["base_year"]
        lines, audit = harvest_bond_lines(notes, by, item["schedule_anchor_tokens"], item["issue_date_tokens"])
        hp = build_horizontal_closure(lines, item, by)
        v = judge_bond_schedule(hp, item, rows)
        cf = v.get("cf_issuance") or (v.get("single_source") or {}).get("cf_issuance") or []
        cur = bool(hp.get("current_issue_present"))
        pbd = bool(hp.get("has_perbond_dated_closed"))
        cfp = bool(cf)
        row = {"name": name, "tier": rec.get("tier"), "sector": rec.get("sector"), "status": "measured",
               "closed": hp["closed"], "closed_modes": hp.get("closed_modes"),
               "has_dated_closed": bool(hp.get("has_dated_closed")),
               "has_perbond_dated_closed": pbd, "current_present": cur,
               "cf_bonds_present": cfp, "cf_issuance": cf, "label": v["label"], "reason": v.get("reason"),
               "ss_candidate": bool(hp.get("closed")) and pbd and cfp and not cur,
               "closed_groups": [{"table_group": g["table_group"], "mode": g["mode"],
                                  "residual_won": g["residual_won"], "tolerance_won": g["tolerance_won"],
                                  "n_line_cells": g["n_line_cells"], "n_issue_dated": g["n_issue_dated"]}
                                 for g in hp["closed_groups"]]}
        per.append(row)
        print(f"  {name:16s} {'C' if hp['closed'] else '.'} {(hp.get('closed_modes') or ['-'])} "
              f"pbd={'Y' if pbd else '.'} cur={'Y' if cur else '.'} cf={'Y' if cfp else '.'} "
              f"{'SS★' if row['ss_candidate'] else ''} {v['label']}", flush=True)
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
    """가짜 정상: 정상인데 (CF 발행 존재 ∧ 당기 발행 미확정). 있으면 게이트 붕괴."""
    return [{"name": p["name"], "reason": p.get("reason")} for p in per
            if p.get("status") == "measured" and p.get("label") == "정상"
            and p.get("cf_bonds_present") and not p.get("current_present")]


def _nonperbond_fire_audit(fired):
    """게이트: 단일출처 발화는 전부 perbond(부재 자격, D45). perbond 아닌 발화가 있으면 게이트 붕괴."""
    return [f["name"] for f in fired if not f.get("has_perbond_dated_closed")]


def _conclusion(n, perbond_dated, ss_candidates, fired):
    """결론 문장을 census 측정치에서 파생(렌더러 하드코딩 금지, no-scorecard-tampering)."""
    if fired:
        return (f"단일출처 실발화 {len(fired)}건({[f['name'] for f in fired]}) — 전건 사람 원문확인 대상. "
                f"perbond+발행일 닫힌 표 {perbond_dated}/{n}사에서 4조건 교집합이 실재.")
    if ss_candidates:
        return (f"4조건 교집합 후보 {len(ss_candidates)}사({ss_candidates})가 관측됐으나 판정 게이트에서 발화로 "
                f"승격되지 않음 — 사람확인 큐로 제시.")
    return (f"확장표본 {n}사에서도 4조건 교집합(perbond 완독 ∧ 발행일 ∧ CF일반사채발행 ∧ 당기 개별부재) 0. "
            f"perbond+발행일 닫힌 표 자체가 {perbond_dated}/{n}사로 희소(대부분 recon 총계분해) → 개별 발행 "
            f"단일출처는 소스 구조상 실발화 제약. 도구가치는 '정밀 정상/유보 대사 + 사람 확인 큐'로 실측 재규정.")


def render(fx, hon, pol, per, fired, contam, fake_normal, nonperbond_fire):
    measured = [p for p in per if p.get("status") == "measured"]
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    n = len(measured)
    closed = [p for p in measured if p.get("closed")]
    recon_closed = [p for p in measured if "recon" in (p.get("closed_modes") or [])]
    perbond_closed = [p for p in measured if "perbond" in (p.get("closed_modes") or [])]
    perbond_dated = [p for p in measured if p.get("has_perbond_dated_closed")]
    cf_bonds = [p for p in measured if p.get("cf_bonds_present")]
    ss_cands = [p["name"] for p in measured if p.get("ss_candidate")]
    normals3 = [p for p in measured if p["name"] in LOOP7_NORMALS]
    kepco = next((p for p in measured if p["name"] == "한국전력공사"), None)
    review_queue = [p["name"] for p in measured if p.get("label") == "판정 유보" and p.get("cf_bonds_present")]

    L = ["# Loop 8 — 표본 확장으로 단일출처(부재) 실발화 시도 + 소스 희소성 census 확정\n"]
    L.append("- 방향: 규칙 확장 아님. 검증방 권고 이행 — 단일출처 실발화를 먼저 시도(표본 확장)하고, 안 되면 왜 "
             "안 되는지 소스 차원에서 census 로 확정(발화 억지 금지, 게이트 불변).\n")

    L.append("## ① 표본 확장 census (소스 희소성 실측)\n")
    L.append(f"- 측정 {n}사(확장표본 = 루프4 40 + 사채발행 잦은 중견·중소 확장).")
    L.append(f"- 수평 닫힘 {len(closed)}/{n}사 (recon {len(recon_closed)} · perbond {len(perbond_closed)}).")
    L.append(f"- **perbond+발행일 닫힌 표 보유(개별 부재 발화 자격, D45): {len(perbond_dated)}/{n}사** "
             f"{[p['name'] for p in perbond_dated]}.")
    L.append(f"- CF 일반사채발행(ProceedsFromBonds) 실재: {len(cf_bonds)}/{n}사.")
    L.append(f"- **4조건 교집합(단일출처 발화 후보): {len(ss_cands)}사** {ss_cands or '(없음)'}.\n")

    L.append("## ② 단일출처 실발화 시도 결과\n")
    L.append(f"- 단일출처/불일치 발화: **{len(fired)}건**"
             + (f" → {[f['name'] for f in fired]} (전건 사람 원문확인 대상, 오탐 0)" if fired else " — 0."))
    for f in fired:
        L.append(f"   · {f['name']}: cf={f.get('cf_issuance')} / {f.get('reason')}")
    L.append(f"- **결론(census 파생)**: {_conclusion(n, len(perbond_dated), ss_cands, fired)}\n")

    L.append("## ③ 루프7 회귀 (정상 3사·닫힘 불변)\n")
    L.append("| 회사 | closed | modes | 당기 | label |")
    L.append("|---|:--:|---|:--:|---|")
    for p in normals3:
        L.append(f"| {p['name']} | {'C' if p['closed'] else '.'} | {p.get('closed_modes') or ''} | "
                 f"{'Y' if p['current_present'] else '.'} | {p['label']} |")
    if kepco:
        L.append(f"| 한국전력공사 | {'C' if kepco['closed'] else '.'} | {kepco.get('closed_modes') or ''} | "
                 f"{'Y' if kepco['current_present'] else '.'} | {kepco['label']} |")
    L.append("")

    L.append("## ④ 게이트 불변 (D45 · 가짜정상)\n")
    L.append(f"- perbond 아닌데 단일출처 발화(부재 자격 위반): **{len(nonperbond_fire)}건** {nonperbond_fire or '(없음)'}.")
    L.append(f"- 가짜 정상(CF발행 ∧ 당기 미확정인데 정상): **{len(fake_normal)}건** "
             f"{[f['name'] for f in fake_normal] if fake_normal else '(없음)'}.")
    L.append(f"- 닫힌 그룹 잔차>허용오차(가짜닫힘): {len(contam)}건 {contam if contam else '(없음)'}.")
    L.append(f"- 발행일 토큰 오염(만기·후속·상환): {pol['poison_tokens'] or '없음'}.\n")

    L.append("## ⑤ 발화경로 liveness (fixture — 0 발화가 경로사망이 아님)\n")
    for k, val in fx.items():
        L.append(f"- `{k}`: {ck(val)}")
    L.append("")

    L.append("## ⑥ 사람 확인 큐 (recon 닫힘+CF발행+발행일 → 판정 유보; 반자동 대사 후보)\n")
    L.append(f"- 판정 유보 ∧ CF 사채발행 존재: {len(review_queue)}사 {review_queue or '(없음)'}. "
             "(개별 대사는 기계 완독 불가 → 사람에게 제시. 발화 아님.)\n")

    L.append("## ⑦ 회사별 실측\n")
    L.append("| 회사 | tier | closed | modes | pb+dated | 당기 | CF | SS후보 | label |")
    L.append("|---|---|:--:|---|:--:|:--:|:--:|:--:|---|")
    for p in per:
        if p.get("status") != "measured":
            L.append(f"| {p['name']} | {p.get('tier','')} | ({p.get('status')}) | | | | | | |"); continue
        L.append(f"| {p['name']} | {p.get('tier','')} | {'C' if p['closed'] else '.'} | "
                 f"{p.get('closed_modes') or ''} | {'Y' if p['has_perbond_dated_closed'] else '.'} | "
                 f"{'Y' if p['current_present'] else '.'} | {'Y' if p['cf_bonds_present'] else '.'} | "
                 f"{'★' if p['ss_candidate'] else '.'} | {p['label']} |")
    L.append("\n닫힘률·perbond 보유·발화·큐는 전부 회사별 실측 파생(렌더러 결론 하드코딩 0, no-scorecard-tampering).\n")

    L.append("## 통과 기준 자체점검\n")
    fx_ok = all(fx.values())
    L.append(f"- [{ck(fx_ok)}] 발화경로 liveness fixture(perbond+발행일+당기없음+CF→단일출처 실제 점화)")
    L.append(f"- [{ck(hon['all_graders_clean'] and hon['guard_catches_or_true'] and hon['guard_ignores_default'])}] "
             "채점 정직성(전 grader 조작 0, 가드 fixture 유효)")
    L.append(f"- [{ck(n > 0)}] 표본 확장 census — perbond+발행일 보유율 {len(perbond_dated)}/{n}, 4조건 교집합 {len(ss_cands)} 실측 보고")
    all_fired_ok = all(f.get("has_perbond_dated_closed") and f.get("cf_bonds_present") for f in fired)
    L.append(f"- [{ck(len(fired) == 0 or all_fired_ok)}] 단일출처 발화 시도: "
             + (f"발화 {len(fired)}건 전부 perbond+CF근거(사람확인)" if fired
                else "발화 0 → 소스 희소성 census 로 규정(위 결론)"))
    reg_ok = all(p.get("label") == "정상" for p in normals3) and len(normals3) == len(LOOP7_NORMALS) \
        and (kepco is None or not kepco.get("closed"))
    L.append(f"- [{ck(reg_ok)}] 루프7 정상 3사 유지 + 한국전력 미닫힘 유지(회귀 0)")
    L.append(f"- [{ck(len(nonperbond_fire) == 0 and len(fake_normal) == 0)}] "
             "게이트 불변(perbond 아닌 단일출처 발화 0, 가짜정상 0)")
    L.append(f"- [{ck(len(contam) == 0 and not pol['poison_tokens'])}] 오염 0(가짜닫힘·발행일 토큰 오염 없음)")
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
    fired = [p for p in per if p.get("status") == "measured" and p.get("label") in ("단일출처 사실", "금액 불일치")]
    contam = _contamination_audit(per)
    fake_normal = _fake_normal_audit(per)
    nonperbond_fire = _nonperbond_fire_audit(fired)
    measured = [p for p in per if p.get("status") == "measured"]
    ss_cands = [p["name"] for p in measured if p.get("ss_candidate")]
    perbond_dated = sum(1 for p in measured if p.get("has_perbond_dated_closed"))
    print(f"\nmeasured={len(measured)} perbond+dated={perbond_dated} 4조건후보={ss_cands} "
          f"발화={len(fired)} 가짜정상={len(fake_normal)} nonperbond발화={len(nonperbond_fire)} contam={len(contam)}",
          flush=True)
    OUT_JSON.write_text(json.dumps({"fixtures": fx, "honesty": hon, "pollution": pol,
                                    "fired": [f["name"] for f in fired], "ss_candidates": ss_cands,
                                    "perbond_dated": perbond_dated, "contamination": contam,
                                    "fake_normal": fake_normal, "nonperbond_fire": nonperbond_fire,
                                    "per": per}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(fx, hon, pol, per, fired, contam, fake_normal, nonperbond_fire), encoding="utf-8")
    print(f"완료 → {OUT_MD.name}")


if __name__ == "__main__":
    main()
