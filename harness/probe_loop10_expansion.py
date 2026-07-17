"""LOOP 10 CENSUS PROBE — 확장 3종(무형·충당·투자부동산) 개념코드 전수 관측. 판정 0·엔진 0·LLM 0.

루프5~7·8→9 가 비싸게 배운 것(codes-from-observation): 새 축의 코드/앵커를 **단일 가설**로 박으면 틀린다.
그래서 이 프로브는 RULES 선언 **전에**, 다양 표본(loop8 68 + gap 24 합집합)에서 각 항목족의 ACODE 를
역할(기초·기말·플로우)별로 **전수 덤프**만 한다. 어느 코드가 balance 이고 어느 코드가 flow 인지, 회사수와
함께 관측한다. 등식 닫힘률은 여기서 재지 않는다(그건 RULES 선언 후 grade_loop10 이 엔진으로 잰다) —
이 프로브의 산출은 '태깅률 + 앵커/플로우 코드 실측'이다(태깅 관측 ≠ 산술 완독).

가족(family)은 개념코드 substring 으로 잡는다(IFRS 는 자산명을 flow 코드에 박는다: Amortisation**Intangible
Assets**OtherThanGoodwill). 계정명·주석제목 매칭 아님 — ACODE 구조만(no-keyword-heuristics). 넓게 관측하고
편입은 grade_loop10/RULES 에서 좁힌다([[precision-over-recall]]·[[codes-from-observation]]).

출력: out/loop10_expansion_census.md(사람용 표) + out/loop10_expansion_census.json(원자료).
키: 환경변수 OPENDART_API_KEY(`.env source` 주입).
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.cells.harvest import harvest_facts                          # noqa: E402
from src.fetch.notes import (                                        # noqa: E402
    StopConditionError, fetch_consolidated_notes, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"
GAP_UNIVERSE = PROJECT_ROOT / "harness" / "loop9_gap_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop10_expansion_census.json"
OUT_MD = PROJECT_ROOT / "out" / "loop10_expansion_census.md"

# 가족 토큰(개념코드 substring, 계정명 아님). 넓게 — flow 코드가 자산명을 포함하므로 balance·flow 를 함께 잡는다.
FAMILIES = {
    "intangible": ["IntangibleAssets", "Goodwill"],
    "provisions": ["Provision"],              # Provision/Provisions/OtherProvisions/ProvisionUsed… 넓게
    "investment_property": ["InvestmentProperty"],
}
# balance(잔액=기초·기말) 후보로 볼 대표 코드 힌트(관측 검증용, 편입 근거 아님 — 실제 채택은 태깅 실측으로).
BALANCE_HINT = {
    "intangible": ["IntangibleAssetsAndGoodwill", "IntangibleAssetsOtherThanGoodwill", "Goodwill"],
    "provisions": ["Provisions", "OtherProvisions"],
    "investment_property": ["InvestmentProperty"],
}


def _load_universe():
    """loop8 + gap 합집합(중복 corp_code 제거). 89사 census 표본."""
    seen, out = set(), []
    for path in (UNIVERSE, GAP_UNIVERSE):
        for rec in json.loads(path.read_text(encoding="utf-8"))["companies"]:
            cc = rec["corp_code"]
            if cc in seen:
                continue
            seen.add(cc)
            out.append(rec)
    return out


def measure_company(rec, client):
    out = {"name": rec["name"], "tier": rec.get("tier"), "corp_code": rec["corp_code"]}
    try:
        meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
        if not notes:
            out["status"] = "empty"; return out
        facts, audit = harvest_facts(notes, meta["base_year"])
    except (StopConditionError, Exception) as e:  # noqa: BLE001
        out["status"] = "err"; out["err"] = f"{type(e).__name__}: {str(e)[:70]}"; return out
    if not facts:
        out["status"] = "empty"; return out
    out["status"] = "measured"
    out["base_year"] = meta["base_year"]
    out["n_facts"] = len(facts)

    fams = {}
    for fam, tokens in FAMILIES.items():
        # 이 가족에 속하는 셀(값 있는 것). 역할별 코드 관측.
        fam_facts = [f for f in facts
                     if f.value_won is not None and any(tok in f.concept_code for tok in tokens)]
        by_code_role = defaultdict(set)      # code -> {roles}
        code_note = defaultdict(Counter)     # code -> Counter(note_title)
        code_sample = {}                     # code -> (role, value, raw_text, context)
        for f in fam_facts:
            by_code_role[f.concept_code].add(f.period_role)
            code_note[f.concept_code][f.note_title] += 1
            code_sample.setdefault(f.concept_code, (f.period_role, f.value_won, f.raw_text[:24], f.context))
        # balance codes = opening 또는 closing 역할로 관측된 가족 코드. roll-forward 후보 = both.
        opening = {c for c, r in by_code_role.items() if "opening" in r}
        closing = {c for c, r in by_code_role.items() if "closing" in r}
        flow = {c for c, r in by_code_role.items() if "flow" in r}
        both = opening & closing
        # anchor note = 가족 balance 셀이 가장 많이 모인 note_title
        note_counter = Counter()
        for c in (opening | closing):
            note_counter.update(code_note[c])
        anchor_note = note_counter.most_common(1)[0][0] if note_counter else None
        fams[fam] = {
            "has_family": bool(fam_facts),
            "has_balance_both": bool(both),        # 같은 코드가 기초·기말 둘 다 태깅(roll-forward 잔액)
            "opening_codes": sorted(opening),
            "closing_codes": sorted(closing),
            "both_codes": sorted(both),
            "flow_codes": sorted(flow),
            "anchor_note": (anchor_note or "")[:70],
            "code_roles": {c: sorted(r) for c, r in by_code_role.items()},
            "code_sample": {c: {"role": s[0], "value_won": s[1], "raw": s[2], "context": s[3]}
                            for c, s in code_sample.items()},
        }
    out["families"] = fams
    print(f"  {rec['name']:16s} " + " ".join(
        f"{fam[:4]}={'B' if fams[fam]['has_balance_both'] else ('f' if fams[fam]['has_family'] else '.')}"
        for fam in FAMILIES), flush=True)
    return out


def _agg(measured, fam):
    """가족 fam 에 대해 코드별 (역할, 회사수) 집계 + 태깅률."""
    bal_both = Counter()     # code -> #companies where opening&closing
    opening_c = Counter()
    closing_c = Counter()
    flow_c = Counter()
    sample = {}
    for r in measured:
        f = r["families"][fam]
        for c in f["both_codes"]:
            bal_both[c] += 1
        for c in f["opening_codes"]:
            opening_c[c] += 1
        for c in f["closing_codes"]:
            closing_c[c] += 1
        for c in f["flow_codes"]:
            flow_c[c] += 1
        for c, s in f["code_sample"].items():
            sample.setdefault(c, s)
    return {"bal_both": bal_both, "opening": opening_c, "closing": closing_c,
            "flow": flow_c, "sample": sample}


def render(measured, empty, fail, universe_n):
    L = ["# Loop 10 확장 census — 무형·충당·투자부동산 개념코드 전수 관측 (판정 0·엔진 0·LLM 0)\n"]
    L.append(f"- 표본: {universe_n}사(loop8 68 + gap 합집합, 중복 corp_code 제거) → "
             f"**측정 {len(measured)} / 빈주석 {len(empty)} / 실패 {len(fail)}**.")
    L.append("- 관측만. 태깅률 = 그 항목족의 기초·기말·플로우 코드가 연결주석에 XBRL 로 붙어 있는 비율. "
             "**등식 닫힘률은 여기서 재지 않는다**(RULES 선언 후 grade_loop10 이 엔진으로 측정 — 태깅≠산술완독).")
    L.append("- 가족은 ACODE substring 으로만 잡는다(계정명·제목 0). 넓게 관측하고 편입은 RULES 에서 좁힌다.\n")

    # ── 요약: 항목별 태깅률 ──
    L.append("## ① 항목별 태깅률 요약\n")
    L.append("| 항목 | 가족셀 보유 | 기초·기말 잔액 태깅(roll-forward 후보) | 플로우코드 보유 |")
    L.append("|---|--:|--:|--:|")
    n = len(measured)
    fam_agg = {}
    for fam in FAMILIES:
        has_fam = sum(1 for r in measured if r["families"][fam]["has_family"])
        has_both = sum(1 for r in measured if r["families"][fam]["has_balance_both"])
        has_flow = sum(1 for r in measured if r["families"][fam]["flow_codes"])
        fam_agg[fam] = _agg(measured, fam)
        L.append(f"| {fam} | {has_fam}/{n} ({has_fam/n*100:.0f}%) | "
                 f"**{has_both}/{n} ({has_both/n*100:.0f}%)** | {has_flow}/{n} ({has_flow/n*100:.0f}%) |")
    L.append("\n- '기초·기말 잔액 태깅'이 roll-forward 완독의 전제(opening·closing 코드가 실재해야 등식이 선다). "
             "충당부채는 서술 비중이 커 이 비율이 낮을 것으로 예상 — 낮으면 낮은 대로 정직 보고.\n")

    # ── 항목별 상세 코드 덤프 ──
    for fam in FAMILIES:
        ag = fam_agg[fam]
        L.append(f"## ② {fam} — 코드 실측 덤프 (회사수)\n")
        L.append(f"balance 힌트: `{BALANCE_HINT[fam]}` (관측 검증용). 아래는 실측 회사수 기준 정렬.\n")
        L.append("### 잔액 코드 (기초 opening / 기말 closing / 둘 다 both)\n")
        L.append("| ACODE | opening | closing | both | 샘플값 |")
        L.append("|---|--:|--:|--:|--:|")
        bal_codes = sorted(set(ag["opening"]) | set(ag["closing"]) | set(ag["bal_both"]),
                           key=lambda c: -ag["bal_both"].get(c, 0) - ag["closing"].get(c, 0))
        for c in bal_codes[:20]:
            s = ag["sample"].get(c, {})
            L.append(f"| `{c.replace('ifrs-full_','if:')}` | {ag['opening'].get(c,0)} | "
                     f"{ag['closing'].get(c,0)} | **{ag['bal_both'].get(c,0)}** | {s.get('value_won','—')} |")
        L.append("\n### 플로우 코드 (period_role=flow, 회사수 상위 30)\n")
        L.append("| ACODE | 회사수 | 샘플값 |")
        L.append("|---|--:|--:|")
        for c, cnt in ag["flow"].most_common(30):
            s = ag["sample"].get(c, {})
            L.append(f"| `{c.replace('ifrs-full_','if:')}` | {cnt} | {s.get('value_won','—')} |")
        L.append("")

    # ── 회사별 표 ──
    L.append("## ③ 회사별 태깅 (B=기초·기말 잔액 / f=가족셀만 / .=없음)\n")
    L.append("| 회사 | tier | " + " | ".join(FAMILIES) + " | anchor note(무형) |")
    L.append("|---|---|" + "|".join(":--:" for _ in FAMILIES) + "|---|")
    for r in measured:
        cells = []
        for fam in FAMILIES:
            f = r["families"][fam]
            cells.append("B" if f["has_balance_both"] else ("f" if f["has_family"] else "."))
        anc = r["families"]["intangible"]["anchor_note"]
        L.append(f"| {r['name']} | {r.get('tier','')} | " + " | ".join(cells) + f" | {anc} |")

    # ── 빈주석·실패 ──
    L.append("\n## ④ 빈주석 · 실패 (조용히 빠지지 않는다)\n")
    for r in empty:
        L.append(f"- 빈주석: **{r['name']}** — 연결주석 스텁/셀 0 → census 대상 아님.")
    for r in fail:
        L.append(f"- 실패: **{r['name']}** — {r.get('err')}")
    if not empty and not fail:
        L.append("_없음._")

    L.append("\n## ⑤ RULES 편입 지침 (관측 → 선언)\n")
    L.append("- 위 '잔액 코드 both' 최다 코드 = opening/closing. '플로우 코드' 회사수 상위에서 역할 분류: "
             "Additions·Acquisitions→increases, Amortisation·Depreciation·Disposals·Impairment·Used→decreases, "
             "Transfers·OtherChanges·ExchangeDifferences·Reversal→adjustments(signed).")
    L.append("- 코드는 전부 이 실측 회사수를 근거로만 편입한다(가설 0). grade_loop10 이 엔진으로 실제 닫힘률을 잰다.")
    return "\n".join(L) + "\n"


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    universe = _load_universe()
    print(f"census 표본 {len(universe)}사 (loop8+gap 합집합)", flush=True)
    results = []
    for i, rec in enumerate(universe, 1):
        print(f"[{i:2d}/{len(universe)}] {rec['name']}", flush=True)
        results.append(measure_company(rec, client))
    measured = [r for r in results if r.get("status") == "measured"]
    empty = [r for r in results if r.get("status") == "empty"]
    fail = [r for r in results if r.get("status") == "err"]
    OUT_JSON.write_text(json.dumps({"n_universe": len(universe), "results": results},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(measured, empty, fail, len(universe)), encoding="utf-8")
    print(f"\n측정 {len(measured)} / 빈 {len(empty)} / 실패 {len(fail)} → {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
