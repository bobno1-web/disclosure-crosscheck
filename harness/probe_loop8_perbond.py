"""PROBE (관측 전용) — 단일출처(개별 발행 부재) 발화의 4조건 교집합을 확장표본에서 census. 판정 아님.

루프7 정정(D46): 실데이터에서 발화한 건 정상(존재)이지 핵심출력 단일출처(부재)가 아니다. 단일출처는
네 조건의 **동시 충족**에서만 난다(D45·D46):
  (i)  perbond 완독      — 그 사채표가 Σ개별 명목 == 총계로 닫힘(개별 열거 완전; recon 총계분해론 불가)
  (ii) 발행일 태깅 읽힘  — 그 닫힌 표에 발행일(D44 광역토큰)이 실재
  (iii)CF 일반사채발행   — ifrs-full_ProceedsFromBonds 유입 실재
  (iv) 당기 개별 부재    — 그 표에 base_year 발행일 개별사채가 없음

이 probe 는 확장표본(loop8_universe, 71사)에서 각 회사가 위 조건 어디까지 도달하는지 **관측만** 한다
(codes-from-observation; 판정 엔진 src/closure·src/crosscheck 에 반입 금지). 목적: perbond+발행일 명세표가
DART 에 얼마나 희소한지, 4조건 교집합이 실재하는 회사가 있는지를 census 숫자로 드러낸다. 발화·정답지 생성 안 함.

출력: out/loop8_perbond_codes.md (+ .json + 콘솔). LLM 0.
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

from src.cells.bonds import harvest_bond_lines                         # noqa: E402
from src.closure.horizontal import build_horizontal_closure           # noqa: E402
from src.closure.rules import horizontal_items, load_rules            # noqa: E402
from src.crosscheck.judge import judge_bond_schedule                  # noqa: E402
from src.fetch.notes import (                                         # noqa: E402
    StopConditionError, fetch_consolidated_notes, fetch_financial_rows, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"
OUT_MD = PROJECT_ROOT / "out" / "loop8_perbond_codes.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop8_perbond_codes.json"


def _perbond_lines(hp):
    """닫힌 perbond 그룹의 개별 명목 line 수(개별 열거 규모)·발행일 상세 — 사람이 완독을 눈으로 확인."""
    out = []
    for g in hp.get("closed_groups", []):
        if g.get("mode") != "perbond":
            continue
        out.append({"table_group": g["table_group"], "n_line_cells": g["n_line_cells"],
                    "parts_won": g["parts_won"], "n_issue_dated": g["n_issue_dated"],
                    "current_issue_here": g["current_issue_here"],
                    "issue_cites": [{"issue_date": c.get("issue_date"), "code": (c.get("code") or "")[:40]}
                                    for c in g.get("current_issue_lines", [])][:6]})
    return out


def scan(notes, rows, base_year, item):
    lines, audit = harvest_bond_lines(notes, base_year,
                                      item["schedule_anchor_tokens"], item["issue_date_tokens"])
    hp = build_horizontal_closure(lines, item, base_year)
    v = judge_bond_schedule(hp, item, rows)
    cf = v.get("cf_issuance") or (v.get("single_source") or {}).get("cf_issuance") or []
    perbond_dated = bool(hp.get("has_perbond_dated_closed"))
    cur = bool(hp.get("current_issue_present"))
    cf_present = bool(cf)
    # 4조건 교집합(단일출처 발화 후보): perbond 완독 ∧ 발행일 ∧ CF일반사채발행 ∧ 당기 개별부재.
    ss_candidate = bool(hp.get("closed")) and perbond_dated and cf_present and not cur
    return {
        "closed": hp["closed"], "closed_modes": hp.get("closed_modes"),
        "has_dated_closed": bool(hp.get("has_dated_closed")),
        "has_perbond_dated_closed": perbond_dated,
        "current_issue_present": cur,
        "cf_bonds_present": cf_present, "cf_issuance": cf,
        "label": v["label"],
        "n_lines": audit["lines"], "lines_with_issue_date": audit["lines_with_issue_date"],
        "perbond_groups": _perbond_lines(hp),
        "ss_candidate": ss_candidate,
    }


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    client = make_client(key)
    item = horizontal_items(load_rules())[0]

    per = []
    for rec in universe["companies"]:
        name = rec["name"]
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
            if not notes:
                per.append({"name": name, "tier": rec.get("tier"), "status": "empty"}); continue
            rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per.append({"name": name, "tier": rec.get("tier"), "status": "err", "err": str(e)[:70]})
            print(f"  skip {name}: {type(e).__name__}", flush=True); continue
        sc = scan(notes, rows, meta["base_year"], item)
        per.append({"name": name, "tier": rec.get("tier"), "sector": rec.get("sector"),
                    "status": "measured", **sc})
        print(f"  {name:16s} closed={'C' if sc['closed'] else '.'} modes={sc['closed_modes'] or '-'} "
              f"perbond+dated={'Y' if sc['has_perbond_dated_closed'] else '.'} "
              f"cur={'Y' if sc['current_issue_present'] else '.'} cf={'Y' if sc['cf_bonds_present'] else '.'} "
              f"SS후보={'★' if sc['ss_candidate'] else '.'} {sc['label']}", flush=True)

    measured = [p for p in per if p.get("status") == "measured"]
    result = {
        "measured": len(measured), "total": len(per),
        "closed": sum(1 for p in measured if p.get("closed")),
        "recon_closed": sum(1 for p in measured if "recon" in (p.get("closed_modes") or [])),
        "perbond_closed": sum(1 for p in measured if "perbond" in (p.get("closed_modes") or [])),
        "perbond_dated": sum(1 for p in measured if p.get("has_perbond_dated_closed")),
        "cf_bonds": sum(1 for p in measured if p.get("cf_bonds_present")),
        "ss_candidates": [p["name"] for p in measured if p.get("ss_candidate")],
        "per_company": per,
        "note": "관측 전용(codes-from-observation). 4조건 교집합 census. 판정·정답지 생성 안 함.",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(result), encoding="utf-8")
    print(f"\nmeasured={result['measured']} closed={result['closed']} "
          f"perbond+dated={result['perbond_dated']} SS후보={len(result['ss_candidates'])} "
          f"{result['ss_candidates']} → {OUT_MD.name}")


def render(r) -> str:
    m = [p for p in r["per_company"] if p.get("status") == "measured"]
    L = ["# Loop 8 — 단일출처(개별 발행 부재) 4조건 교집합 census (확장표본, 관측 전용)\n"]
    L.append("codes-from-observation. 판정 아님 — 각 회사가 4조건(perbond 완독 ∧ 발행일 ∧ CF일반사채발행 ∧ "
             "당기 개별부재) 어디까지 도달하는지 실측. 판정 엔진에 반입 안 함.\n")

    L.append("## ① census 요약 (확장표본 실측)\n")
    L.append(f"- 측정 {r['measured']}사 / 전체 {r['total']}사.")
    L.append(f"- 수평 닫힘 {r['closed']}사 (recon {r['recon_closed']} · perbond {r['perbond_closed']}).")
    L.append(f"- **perbond+발행일 닫힌 표 보유: {r['perbond_dated']}사** (개별 부재를 말할 완독 자격, D45).")
    L.append(f"- CF 일반사채발행(ProceedsFromBonds) 실재: {r['cf_bonds']}사.")
    L.append(f"- **4조건 교집합(단일출처 발화 후보): {len(r['ss_candidates'])}사** {r['ss_candidates'] or '(없음)'}.")
    L.append("\n★ perbond+발행일 닫힌 표가 희소하면(대부분 recon 총계분해), 개별 부재 단일출처는 소스 구조상 발화가"
             " 드물다 — 그 희소성을 이 census 숫자가 규정한다(가정 아님).\n")

    L.append("## ② perbond 완독 회사 상세 (개별 열거 규모·발행일)\n")
    pb = [p for p in m if p.get("perbond_groups")]
    if not pb:
        L.append("- (없음) — 이 표본에서 perbond(개별합) 완독 그룹이 관측되지 않음.")
    for p in pb:
        L.append(f"### {p['name']} ({p.get('tier')}·{p.get('sector')}, label={p['label']})")
        for g in p["perbond_groups"]:
            cites = "; ".join(f"{c['issue_date']}" for c in g["issue_cites"]) or "(발행일 없음)"
            L.append(f"- tg={g['table_group']} 개별명목 {g['n_line_cells']}행 parts={g['parts_won']:,} "
                     f"발행일{g['n_issue_dated']}건 당기={'Y' if g['current_issue_here'] else '.'} → {cites}")
    L.append("")

    L.append("## ③ 회사별 census\n")
    L.append("| 회사 | tier | closed | modes | perbond+dated | 당기 | CF발행 | SS후보 | label |")
    L.append("|---|---|:--:|---|:--:|:--:|:--:|:--:|---|")
    for p in r["per_company"]:
        if p.get("status") != "measured":
            L.append(f"| {p['name']} | {p.get('tier','')} | ({p.get('status')}) | | | | | | |"); continue
        L.append(f"| {p['name']} | {p.get('tier','')} | {'C' if p['closed'] else '.'} | "
                 f"{p.get('closed_modes') or ''} | {'Y' if p['has_perbond_dated_closed'] else '.'} | "
                 f"{'Y' if p['current_issue_present'] else '.'} | {'Y' if p['cf_bonds_present'] else '.'} | "
                 f"{'★' if p['ss_candidate'] else '.'} | {p['label']} |")
    L.append(f"\n측정 {r['measured']}사. 관측 전용 — 판정·정답지 생성 안 함(codes-from-observation).\n")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
