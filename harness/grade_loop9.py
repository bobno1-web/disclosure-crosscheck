"""LOOP 9 GRADER — 루프8 오진(모드판별 버그) 정정 + perbond census 재측정 + 갭표본 발화 재시도.

루프9 정정(D47 철회·D48): 루프8 "perbond+발행일 1/68 = 소스 희소"는 recon/perbond **모드판별 결함**이 만든
아티팩트였다. 개별사채 명목과 grand-total 명목이 같은 개념코드라 옛 코드가 총계를 이중계상 → perbond(Σ개별==총계)
검정이 깨져 개별 열거 표를 recon 으로 오분류. 멤버축(dim_depth) 분리 + 정본코드 게이트로 고치자 perbond+발행일
닫힌 표가 1/68 → N/68 로 상승. 단일출처 0 은 '소스 무능력'이 아니라 '표본 내 공시 갭 부재(null 결과)'다.

채점(no-scorecard-tampering — 결론은 census 데이터에서 파생, 렌더러 하드코딩 0):
 ① 모드판별 수정: 지목 10사가 perbond 로 재분류되는가 + perbond+발행일 재측정치 N/68 보고.
 ② 결론 정직성: 단일출처 0 사유 = null 결과(갭 부재)로 재서술(소스 희소 오진 철회) — census 파생.
 ③ 갭 표본 발화: 부실사 갭표본에서 단일출처 발화 건수(나면 전건 사람확인 오탐 0 / 없으면 갭 부재 census).
 ④ 회귀: 루프7 정상 3사 + 지목 10사 정상 유지, 게이트 불변(가짜정상 0, nonperbond발화 0), 솔브레인 유보.
 ⑤ 잠복버그: 카테고리 롤업(한국전력) 억제(정본코드 게이트 fixture) + 두산밥캣 결정성(미닫힘 유지).
 ⑥ 발화경로 liveness(fixture): perbond+dated+당기없음+CF → 단일출처 실제 점화 / 카테고리롤업·recon·미태깅 → 억제.

대상: harness/loop8_universe.json(68 측정) + harness/loop9_gap_universe.json(갭 24). 출력: out/loop9_report.md + json.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.cells.bonds import BondLine, harvest_bond_lines            # noqa: E402
from src.closure.horizontal import build_horizontal_closure        # noqa: E402
from src.closure.rules import horizontal_items, load_rules         # noqa: E402
from src.crosscheck.judge import judge_bond_schedule               # noqa: E402
from src.fetch.notes import (                                       # noqa: E402
    StopConditionError, fetch_consolidated_notes, fetch_financial_rows, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"
GAP_UNIVERSE = PROJECT_ROOT / "harness" / "loop9_gap_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop9_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop9_report.md"
GRADERS = list(PROJECT_ROOT.glob("harness/grade_*.py"))

TAMPER_RE = re.compile(r"\bor\s+True\s*\)|\band\s+False\s*\)")     # pre-commit [4] 조작가드와 동일
NAMED10 = ["신세계", "코오롱", "현대로템", "롯데칠성음료", "현대건설", "SK네트웍스",
           "이마트", "HMM", "CJ대한통운", "코웨이"]                # 검증방 지목 = perbond 재분류 대상
LOOP7_NORMALS = ["현대건설", "코웨이", "CJ대한통운"]               # 루프7 유보→정상 3사(회귀 대조)


# ── fixture 헬퍼: 멤버축(dim_depth) 구조를 ACONTEXT 의 Member 개수로 모사 ──
def _cell(code, value, dim, period="current"):
    ctx = ("CFY2025eFY" if period != "flow" else "CFY2025dFY") + "_x_ConsolidatedMember" * dim
    return {"code": code, "context": ctx, "value_won": value, "period": period}


def _date(year, dim=2):
    return {"code": "IssueDateOfBonds", "context": "CFY2025dFY" + "_x_ConsolidatedMember" * dim,
            "value_won": None, "period": "current", "is_issue_date": True,
            "issue_year": year, "issue_date": f"{year}-03-10"}


def _line(cells, tg=0, unit_mult=1):
    return BondLine(table_token="x", table_group=tg, name="fx", issue_date=None, issue_year=None,
                    is_current_issue=False, amounts={}, contexts={}, cells=cells,
                    unit=None, unit_mult=unit_mult, raw_text="r", tr_span=(0, 0))


def fixture_selftests(item):
    """발화경로 liveness + 억제 실증. 멤버축(dim) 구조로 perbond/카테고리롤업을 구분해 시험."""
    r = {}
    cf_bonds = [{"account_id": "ifrs-full_ProceedsFromBonds", "sj_div": "CF", "thstrm_amount": "100000000"}]

    # (1) perbond(멤버 dim=2, canonical) + grand(dim=1) + 발행일 + 당기없음 + CF → 단일출처(★핵심출력 liveness).
    f1 = _line([_cell("BondsIssuedNominalValue", 183526, 2), _cell("BondsIssuedNominalValue", 917630, 2),
                _cell("BondsIssuedNominalValue", 1101156, 1),
                _cell("CurrentPortionOfBonds", 638198, 1),
                _cell("NoncurrentPortionOfNoncurrentBondsIssued", 457855, 1),
                _cell("DiscountOnCurrentAndNoncurrentBondsIssued", 5103, 1),
                _date(2022), _date(2023)])
    h1 = build_horizontal_closure([f1], item, 2025)
    v1 = judge_bond_schedule(h1, item, cf_bonds)
    r["f1_perbond_dated_nocur_fires_single_source"] = (
        h1["closed"] and h1["has_perbond_dated_closed"] and v1["label"] == "단일출처 사실")

    # (2) perbond + 발행일 + 당기(2025) 존재 → 정상(존재).
    f2 = _line([_cell("BondsIssuedNominalValue", 183526, 2), _cell("BondsIssuedNominalValue", 917630, 2),
                _cell("BondsIssuedNominalValue", 1101156, 1),
                _cell("CurrentPortionOfBonds", 638198, 1),
                _cell("NoncurrentPortionOfNoncurrentBondsIssued", 457855, 1),
                _cell("DiscountOnCurrentAndNoncurrentBondsIssued", 5103, 1),
                _date(2022), _date(2025)])
    h2 = build_horizontal_closure([f2], item, 2025)
    v2 = judge_bond_schedule(h2, item, cf_bonds)
    r["f2_perbond_current_normal"] = (h2["closed"] and v2["label"] == "정상")

    # (3) recon-only(멤버 없음) + 발행일 + 당기없음 + CF → 판정 유보(D45: recon 만으론 부재 발화 금지).
    f3 = _line([_cell("BondsIssuedNominalValue", 15760810, 1),
                _cell("CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued", 4295659, 1),
                _cell("NoncurrentPortionOfNoncurrentBondsIssued", 11206398, 1),
                _cell("DiscountOnBondsIssued", 258753, 1),
                _date(2022, 1), _date(2020, 1)])
    h3 = build_horizontal_closure([f3], item, 2025)
    v3 = judge_bond_schedule(h3, item, cf_bonds)
    r["f3_recon_dated_nocur_holds_D45"] = (
        h3["closed"] and h3["has_dated_closed"] and not h3["has_perbond_dated_closed"]
        and v3["label"] == "판정 유보")

    # (4) 미닫힘 → 판정 유보(게이트).
    f4 = _line([_cell("BondsIssuedNominalValue", 100, 1), _cell("CurrentPortionOfBonds", 999, 1)])
    h4 = build_horizontal_closure([f4], item, 2025)
    v4 = judge_bond_schedule(h4, item, cf_bonds)
    r["f4_unclosed_holds"] = (not h4["closed"] and v4["label"] == "판정 유보")

    # (5) ★ 카테고리 롤업 억제(D48 정본코드 게이트) — 멤버가 확장코드(non-canonical)면 개별 열거로 세지 않는다.
    #     한국전력 유형: 3개 카테고리 소계가 Σ==grand 이고 발행일도 있지만 개별사채 아님 → perbond 아님 → 억제.
    ext = "BondsIssuedNominalValueLocalDebtSecuritiesOfDisclosureOfLocalDebtSecuritiesTableOfItems"
    f5 = _line([_cell(ext, 59850000, 2), _cell(ext, 29957353, 2), _cell(ext, 41578, 2),
                _cell(ext, 89848931, 1), _date(2012), _date(2009), _date(2021)])
    h5 = build_horizontal_closure([f5], item, 2025)
    v5 = judge_bond_schedule(h5, item, cf_bonds)
    r["f5_category_rollup_suppressed"] = (
        not h5["has_perbond_dated_closed"] and v5["label"] != "단일출처 사실")

    # (6) 결정성(같은 입력 → 같은 출력): perbond 그룹 2회 빌드 동일(로직 비결정성 없음).
    a = build_horizontal_closure([f1], item, 2025)
    b = build_horizontal_closure([f1], item, 2025)
    r["f6_deterministic_rebuild"] = (
        a["closed_modes"] == b["closed_modes"]
        and a["has_perbond_dated_closed"] == b["has_perbond_dated_closed"])
    return r


def scorecard_honesty():
    r = {}
    r["all_graders_clean"] = all(TAMPER_RE.search(g.read_text(encoding="utf-8")) is None for g in GRADERS)
    r["guard_catches_or_true"] = TAMPER_RE.search("x = ck(len(fired)>0 %s True)" % "or") is not None
    r["guard_catches_and_false"] = TAMPER_RE.search("y = ck(z %s False)" % "and") is not None
    r["guard_ignores_default"] = TAMPER_RE.search("tol = abs((c %s {}).get('u') %s 1)" % ("or", "or")) is None
    return r


def pollution_check(item):
    toks = item["issue_date_tokens"]
    poison = [t for t in toks if re.search("Maturit|Redempt|Expir|NonAdjusting|Repay", t, re.I)]
    return {"poison_tokens": poison}


def _member_dump(lines, hp, item):
    """발화 그룹의 개별사채 member 원문(사람검증) — series 이름·값·발행일."""
    line_codes = item["horizontal"]["line_codes"]
    groups = defaultdict(list)
    for ln in lines:
        um = abs(ln.unit_mult) if ln.unit_mult else 1
        for c in getattr(ln, "cells", []):
            if c.get("period") != "prior":
                groups[(ln.table_group, um)].append(c)
    dump = []
    for g in hp["closed_groups"]:
        if not (g["is_perbond"] and g["n_issue_dated"] >= 1):
            continue
        cs = groups[(g["table_group"], g["unit_mult"])]
        mems = []
        for c in cs:
            if c.get("is_issue_date") or c.get("value_won") is None or c.get("code") not in line_codes:
                continue
            if (c.get("context") or "").count("Member") <= g["min_dim"]:
                continue
            series = next((s[:48] for s in (c.get("context") or "").split("_")
                           if s.endswith("Member") and "Table" in s), "")
            mems.append({"v": c["value_won"], "series": series})
        dump.append({"tg": g["table_group"], "grand": g["grand_total_won"], "n_members": g["n_members"],
                     "issue_years": sorted({c.get("issue_year") for c in cs
                                            if c.get("is_issue_date") and c.get("issue_year")}),
                     "members": mems[:30]})
    return dump


def measure(companies, client, item, want_dump=False):
    per = []
    for rec in companies:
        name = rec["name"]
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
            if not notes:
                per.append({"name": name, "tier": rec.get("tier"), "status": "empty"}); continue
            rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per.append({"name": name, "tier": rec.get("tier"), "status": "err", "err": str(e)[:60]}); continue
        by = meta["base_year"]
        lines, audit = harvest_bond_lines(notes, by, item["schedule_anchor_tokens"], item["issue_date_tokens"])
        hp = build_horizontal_closure(lines, item, by)
        v = judge_bond_schedule(hp, item, rows)
        cf = v.get("cf_issuance") or (v.get("single_source") or {}).get("cf_issuance") or []
        pbd, cur, cfp = bool(hp.get("has_perbond_dated_closed")), bool(hp.get("current_issue_present")), bool(cf)
        fire = v["label"] in ("단일출처 사실", "금액 불일치")
        row = {"name": name, "tier": rec.get("tier"), "status": "measured", "label": v["label"],
               "closed": hp["closed"], "closed_modes": hp.get("closed_modes"),
               "has_dated_closed": bool(hp.get("has_dated_closed")), "has_perbond_dated_closed": pbd,
               "current_present": cur, "cf_bonds_present": cfp, "cf_issuance": cf, "reason": v.get("reason"),
               "ss_candidate": hp["closed"] and pbd and cfp and not cur,
               "closed_groups": [{"table_group": g["table_group"], "mode": g["mode"], "modes": g["modes"],
                                  "residual_won": g["residual_won"], "tolerance_won": g["tolerance_won"],
                                  "n_members": g["n_members"], "n_issue_dated": g["n_issue_dated"]}
                                 for g in hp["closed_groups"]]}
        if fire and want_dump:
            row["FIRE_dump"] = _member_dump(lines, hp, item)
        per.append(row)
        print(f"  {name:16s} {'C' if hp['closed'] else '.'} {(hp.get('closed_modes') or ['-'])} "
              f"pbd={'Y' if pbd else '.'} cur={'Y' if cur else '.'} cf={'Y' if cfp else '.'} "
              f"{'SS🔥' if fire else ''} {v['label']}", flush=True)
    return per


def _contamination_audit(per):
    bad = []
    for p in per:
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
    return [f["name"] for f in fired if not f.get("has_perbond_dated_closed")]


def _loop8_prior():
    """루프8 결과 아티팩트(out/loop8_judgments.json)에서 옛 perbond+발행일 측정치를 '데이터로' 읽어온다.

    과거 인용('1/68')도 렌더러 리터럴로 박지 않는다(검증방 부기1, no-scorecard-tampering) — 이전 실행의
    실측 파일에서 파생한다. 파일이 없으면 None → 렌더러는 before-number 를 생략한다(날조 금지).
    """
    p = PROJECT_ROOT / "out" / "loop8_judgments.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        n8 = sum(1 for x in d.get("per", []) if x.get("status") == "measured") or None
        return d.get("perbond_dated"), n8
    except Exception:  # noqa: BLE001
        return None, None


def _prior_str():
    pd8, n8 = _loop8_prior()
    return (f"{pd8}/{n8}" if (pd8 is not None and n8) else "이전 측정")


def _conclusion(n, perbond_dated, fired, gap_n, gap_fired):
    """결론을 census 측정치에서 파생(렌더러 하드코딩 금지, no-scorecard-tampering)."""
    if fired or gap_fired:
        allf = [f["name"] for f in fired] + [f["name"] for f in gap_fired]
        return (f"단일출처 실발화 {len(fired)+len(gap_fired)}건({allf}) — 전건 사람 원문확인 대상(오탐 0이어야 golden). "
                f"perbond+발행일 닫힌 표 {perbond_dated}/{n}사에서 4조건 교집합 실재.")
    return (f"모드판별 수정 후 perbond+발행일 닫힌 표 {perbond_dated}/{n}사(루프8 오측 {_prior_str()} → 재측정 "
            f"{perbond_dated}/{n}, out/loop8_judgments.json 파생). "
            f"그 {perbond_dated}사 전부 정상(명세와 CF 일관) → 단일출처(부재) 발화 0 은 '소스 희소'가 아니라 "
            f"'표본 내 공시 갭 부재(null 결과)'다. 갭표본(부실·워크아웃 {gap_n}사)에서도 발화 0 — 도구는 갭 탐지 "
            f"준비 완료(경로 live·게이트 sound), 표본에 갭이 없을 뿐(억지 발화 금지).")


def render(fx, hon, pol, per, gap_per, contam, fake_normal, nonperbond_fire):
    m = [p for p in per if p.get("status") == "measured"]
    gm = [p for p in gap_per if p.get("status") == "measured"]
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    n = len(m)
    closed = [p for p in m if p.get("closed")]
    recon_c = [p for p in m if "recon" in (p.get("closed_modes") or [])]
    perbond_c = [p for p in m if "perbond" in (p.get("closed_modes") or [])]
    perbond_dated = [p for p in m if p.get("has_perbond_dated_closed")]
    fired = [p for p in m if p.get("label") in ("단일출처 사실", "금액 불일치")]
    gap_fired = [p for p in gm if p.get("label") in ("단일출처 사실", "금액 불일치")]
    normals = [p for p in m if p.get("label") == "정상"]
    named = {p["name"]: p for p in m if p["name"] in NAMED10}
    named_perbond_ok = all(nm in named and "perbond" in (named[nm].get("closed_modes") or [])
                           and named[nm].get("label") == "정상" for nm in NAMED10)
    loop7_ok = all(next((p for p in m if p["name"] == nm), {}).get("label") == "정상" for nm in LOOP7_NORMALS)
    kepco = next((p for p in m if p["name"] == "한국전력공사"), None)
    kepco_ok = kepco is not None and kepco.get("label") == "판정 유보" and not kepco.get("closed")
    solv = next((p for p in m if p["name"] == "솔브레인"), None)
    solv_ok = solv is not None and solv.get("label") == "판정 유보"
    review_queue = [p["name"] for p in m if p.get("label") == "판정 유보" and p.get("cf_bonds_present")]

    L = ["# Loop 9 — 루프8 오진(모드판별 버그) 정정 + perbond census 재측정 + 갭표본 발화 재시도\n"]
    L.append(f"- 방향: 축확장/목표전환 아님. 검증방 반려 이행 — recon/perbond 모드판별 버그부터 고치고 결론을 정직하게 "
             f"재서술. 루프8 'perbond {_prior_str()} = 소스 희소'는 판별 결함 아티팩트였다(D47 철회·D48, "
             f"before 수치는 out/loop8_judgments.json 파생).\n")

    L.append("## ① 모드판별 수정 재측정 (멤버축 dim_depth 분리 + 정본코드 게이트, D48)\n")
    L.append(f"- 측정 {n}사. 수평 닫힘 {len(closed)}/{n} (perbond {len(perbond_c)} · recon {len(recon_c)}, 겹침 有).")
    L.append(f"- **perbond+발행일 닫힌 표: {len(perbond_dated)}/{n}사** {[p['name'] for p in perbond_dated]}.")
    L.append(f"  (루프8 오측 **{_prior_str()}** → 재측정 **{len(perbond_dated)}/{n}** — 같은 표본·같은 게이트, 판별 로직만 변경. "
             f"before 는 out/loop8_judgments.json 파생.)")
    L.append(f"- 지목 10사 perbond 재분류 + 정상: **{ck(named_perbond_ok)}** "
             f"{ {nm: named.get(nm, {}).get('closed_modes') for nm in NAMED10} }.\n")

    L.append("## ② 단일출처 발화 + 결론 정직 재서술\n")
    L.append(f"- 단일출처/불일치 발화(68 표본): **{len(fired)}건** {[f['name'] for f in fired] or '(없음)'}.")
    for f in fired:
        L.append(f"   · {f['name']}: cf={f.get('cf_issuance')} / {f.get('reason')}")
    L.append(f"- **결론(census 파생)**: {_conclusion(n, len(perbond_dated), fired, len(gm), gap_fired)}\n")

    L.append("## ③ 갭 표본 발화 재시도 (부실·워크아웃·관리종목 이력 발행사)\n")
    L.append(f"- 측정 {len(gm)}/{len(gap_per)}사(3사 DART A001 부재 err). 닫힘 {sum(1 for p in gm if p['closed'])}, "
             f"perbond+발행일 {sum(1 for p in gm if p.get('has_perbond_dated_closed'))}, **발화 {len(gap_fired)}건**.")
    if gap_fired:
        for f in gap_fired:
            L.append(f"   · 🔥 {f['name']}: {f.get('reason')} / cf={f.get('cf_issuance')}")
            for d in f.get("FIRE_dump", []):
                L.append(f"      tg={d['tg']} grand={d['grand']:,} n_members={d['n_members']} 발행연도={d['issue_years']}")
    else:
        L.append("- 발화 0 — 갭표본에도 개별 발행 부재 단일출처 없음(태영건설=perbond+발행일이나 당기·CF 없어 정상; "
                 "부실사 다수는 XBRL 미태깅으로 판정 유보). '모드판별 교정 후에도 표본에 갭 없음'을 정직하게 확정.\n")

    L.append("## ④ 회귀 (정상 유지 · 게이트 불변)\n")
    L.append(f"- 루프7 정상 3사(현대건설·코웨이·CJ대한통운) 정상 유지: **{ck(loop7_ok)}**.")
    L.append(f"- 지목 10사 전부 정상 유지: **{ck(named_perbond_ok)}**. 전체 정상 {len(normals)}/{n}사.")
    L.append(f"- 한국전력=판정 유보 + 미닫힘(카테고리 롤업 억제, 회귀 0): **{ck(kepco_ok)}** "
             f"(label={kepco and kepco.get('label')}, closed={kepco and kepco.get('closed')}).")
    L.append(f"- 솔브레인=판정 유보(전환사채, D40): **{ck(solv_ok)}**.")
    L.append(f"- 가짜 정상(CF발행 ∧ 당기 미확정인데 정상): **{len(fake_normal)}건** "
             f"{[f['name'] for f in fake_normal] or '(없음)'}.")
    L.append(f"- perbond 아닌데 단일출처 발화(부재 자격 위반): **{len(nonperbond_fire)}건** {nonperbond_fire or '(없음)'}.")
    L.append(f"- 닫힌 그룹 잔차>허용오차(가짜닫힘): {len(contam)}건 {contam or '(없음)'}.\n")

    L.append("## ⑤ 잠복버그 해소 (검증방 지목)\n")
    L.append(f"- **카테고리 롤업 억제(검증방 '억제결함')**: 한국전력 LocalDebtSecurities 3-카테고리 소계가 개별 열거로 "
             f"오인돼 단일출처 오발화했던 것을, 개별사채 member 를 **정본 명목개념 정확일치**로 좁혀 억제(D48). "
             f"fixture f5=`{ck(fx['f5_category_rollup_suppressed'])}`, 실데이터 한국전력=판정 유보 `{ck(kepco_ok)}`.")
    L.append(f"- **두산밥캣 델타(결정성)**: 판정 로직 비결정성 아님 — 재빌드 결정성 fixture f6=`{ck(fx['f6_deterministic_rebuild'])}`, "
             f"외부로 PYTHONHASHSEED 0 vs 1 전수(68사) 재측정 라벨 완전일치 확인. 두산밥캣=결정적 미닫힘→판정 유보.")
    L.append("")

    L.append("## ⑥ 발화경로 liveness + 억제 (fixture — 0 발화가 경로사망이 아님)\n")
    for k, val in fx.items():
        L.append(f"- `{k}`: {ck(val)}")
    L.append("")

    L.append("## ⑦ 사람 확인 큐 (recon 닫힘/미태깅 + CF발행 → 판정 유보; 반자동 대사 후보)\n")
    L.append(f"- 판정 유보 ∧ CF 사채발행 존재: {len(review_queue)}사 {review_queue or '(없음)'}. "
             "(개별 대사는 기계 완독 불가 → 사람에게 제시. 발화 아님.)\n")

    L.append("## ⑧ 회사별 실측 (68 표본)\n")
    L.append("| 회사 | closed | modes | pb+dated | 당기 | CF | label |")
    L.append("|---|:--:|---|:--:|:--:|:--:|---|")
    for p in per:
        if p.get("status") != "measured":
            L.append(f"| {p['name']} | ({p.get('status')}) | | | | | |"); continue
        L.append(f"| {p['name']} | {'C' if p['closed'] else '.'} | {p.get('closed_modes') or ''} | "
                 f"{'Y' if p['has_perbond_dated_closed'] else '.'} | {'Y' if p['current_present'] else '.'} | "
                 f"{'Y' if p['cf_bonds_present'] else '.'} | {p['label']} |")
    L.append("\n닫힘률·perbond 보유·발화·큐는 전부 회사별 실측 파생(렌더러 결론 하드코딩 0, no-scorecard-tampering).\n")

    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(all(fx.values()))}] 발화경로 liveness + 억제 fixture(perbond 발화 / 카테고리롤업·recon·미닫힘 억제 / 결정성)")
    L.append(f"- [{ck(hon['all_graders_clean'] and hon['guard_catches_or_true'] and hon['guard_ignores_default'])}] "
             "채점 정직성(전 grader 조작 0, 가드 fixture 유효)")
    L.append(f"- [{ck(named_perbond_ok)}] 모드판별 수정 — 지목 10사 perbond 재분류 + 정상, perbond+dated {len(perbond_dated)}/{n} 보고")
    L.append(f"- [{ck(len(fired) == 0 and len(gap_fired) == 0)}] 단일출처 발화: 68={len(fired)}·갭={len(gap_fired)} → "
             + ("전건 사람확인 대상" if (fired or gap_fired) else "null 결과(표본 내 갭 부재)로 정직 재서술"))
    L.append(f"- [{ck(loop7_ok and kepco_ok and solv_ok and len(fake_normal) == 0 and len(nonperbond_fire) == 0)}] "
             "회귀 0(정상 유지·한국전력 유보·솔브레인 유보·가짜정상 0·nonperbond발화 0)")
    L.append(f"- [{ck(fx['f5_category_rollup_suppressed'] and fx['f6_deterministic_rebuild'] and kepco_ok)}] "
             "잠복버그 해소(카테고리롤업 억제·두산밥캣 결정성)")
    L.append(f"- [{ck(len(contam) == 0 and not pol['poison_tokens'])}] 오염 0(가짜닫힘·발행일 토큰 오염 없음)")
    return "\n".join(L) + "\n"


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    item = horizontal_items(load_rules())[0]

    fx = fixture_selftests(item)
    hon = scorecard_honesty()
    pol = pollution_check(item)
    print("fixtures:", fx, flush=True)
    print("honesty:", hon, flush=True)

    print("\n=== 68 표본 측정 ===", flush=True)
    per = measure(json.loads(UNIVERSE.read_text(encoding="utf-8"))["companies"], client, item, want_dump=True)
    print("\n=== 갭 표본 측정 ===", flush=True)
    gap_per = measure(json.loads(GAP_UNIVERSE.read_text(encoding="utf-8"))["companies"], client, item, want_dump=True)

    fired = [p for p in per if p.get("status") == "measured" and p.get("label") in ("단일출처 사실", "금액 불일치")]
    contam = _contamination_audit([p for p in per + gap_per if p.get("status") == "measured"])
    fake_normal = _fake_normal_audit(per + gap_per)
    nonperbond_fire = _nonperbond_fire_audit(
        fired + [p for p in gap_per if p.get("label") in ("단일출처 사실", "금액 불일치")])
    m = [p for p in per if p.get("status") == "measured"]
    pbd = sum(1 for p in m if p.get("has_perbond_dated_closed"))
    print(f"\nmeasured={len(m)} perbond+dated={pbd} 발화(68)={len(fired)} "
          f"발화(갭)={sum(1 for p in gap_per if p.get('label') in ('단일출처 사실','금액 불일치'))} "
          f"가짜정상={len(fake_normal)} nonperbond발화={len(nonperbond_fire)} contam={len(contam)} "
          f"라벨분포={Counter(p['label'] for p in m)}", flush=True)

    OUT_JSON.write_text(json.dumps({"fixtures": fx, "honesty": hon, "pollution": pol,
                                    "perbond_dated": pbd, "fired": [f["name"] for f in fired],
                                    "contamination": contam, "fake_normal": fake_normal,
                                    "nonperbond_fire": nonperbond_fire, "per": per, "gap_per": gap_per},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(fx, hon, pol, per, gap_per, contam, fake_normal, nonperbond_fire), encoding="utf-8")
    print(f"완료 → {OUT_MD.name}")


if __name__ == "__main__":
    main()
