"""PROBE (관측 전용) — 발행일(issue-date) 코드 '전수' 덤프 + 닫힌 표 안/밖 판별. 판정 아님(codes-from-observation).

루프6 D43 은 recon 닫힘+CF발행 회사를 '판정 유보'로 보내며 그 사유를 "발행일 태깅이 거의 없다"로 규정했다.
검증방 반증: 발행일은 실재하나 issue_date_tokens=["IssueDate"] 단일 가설이 회사별 변형코드(YearOfIssue·
DateOfIssue·BorrowingsIssue, 점표기 값)를 못 잡았다. 루프7은 발행일 계열 코드를 **가설 없이 전수 관측**한다(LLM 0).

관측 네트(넓게): ACODE local 에 'issu'(Issue/Issued/Issuance) 포함 ∧ 값이 날짜/연도로 파싱 ∧ maturity/후속사건 아님.
계정명이 애매하면 **값이 날짜인지**로 축을 확정(codes-from-observation). 각 셀의 물리 table_group 을 기록해,
그 셀이 '닫힌 표(closure 의 closed_group)' 안에 있는지 실측한다 — D43 은 발행일이 닫힌 표 안에 있어야 발화 자격.

★ 이것이 루프7의 크럭스: 발행일이 닫힌 표 '밖'(별도 미닫힘 표)에 있으면 토큰을 넓혀도 여전히 판정 유보다.
   현대건설·코웨이·CJ대한통운이 유보→정상으로 정정되는지는 이 실측이 답한다(선언 아님).

harness 관측 예외 — 판정 엔진(src/closure, src/crosscheck)에 반입 금지.
출력: out/loop7_issuedate_codes.md (+ .json + 콘솔).
"""
from __future__ import annotations

import bisect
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

from src.cells.bonds import harvest_bond_lines                         # noqa: E402
from src.closure.horizontal import build_horizontal_closure           # noqa: E402
from src.closure.rules import horizontal_items, load_rules            # noqa: E402
from src.fetch.notes import (                                         # noqa: E402
    StopConditionError, fetch_consolidated_notes, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop4_universe.json"
OUT_MD = PROJECT_ROOT / "out" / "loop7_issuedate_codes.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop7_issuedate_codes.json"

# 검증방이 지목한 유보→정상 후보(대조용). 관측이 이들의 발행일을 닫힌 표 안에서 잡는지 통과기준.
VERIF_TARGETS = ["현대건설", "코웨이", "CJ대한통운", "HMM", "SK네트웍스"]

_TABLE_RE = re.compile(r"<TABLE\b[^>]*>(.*?)</TABLE>", re.S | re.I)
_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")

# 발행일 계열 네트: 'issu'(Issue/Issued/Issuance) — 관측 넓게. maturity(만기)·후속사건은 발행일 아님 → 제외.
_ISSUE_STEM = re.compile(r"issu", re.I)
_MATURITY = re.compile(r"maturit|redempt|expir", re.I)
_SUBSEQ = re.compile(r"nonadjusting|afterreportingperiod|subsequent", re.I)

# 값이 날짜/연도로 파싱되는가(계정명 아니라 값으로 축 확정). 표기 변형: -, ., 년. 금액(20250000)은 매칭 안 함.
_DATE_FULL = re.compile(r"(19|20)\d{2}\s*[-./년]\s*\d{1,2}")
_YEAR_ONLY = re.compile(r"^\s*((?:19|20)\d{2})\s*년?\s*$")


def _parse_year(t: str):
    """값에서 연도 추출. 날짜형(2019-02-26·2014.04.07·2025년 3월) 또는 순수 연도(2025). 아니면 None."""
    if not t:
        return None
    m = _YEAR_ONLY.match(t)
    if m:
        return int(m.group(1))
    m = _DATE_FULL.search(t)
    if m:
        return int(m.group(0)[:4])
    return None


def _text(inner: str) -> str:
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", inner)).strip()


def _attr(attrs: str, key: str) -> str:
    m = re.search(rf'{key}\s*=\s*"([^"]*)"', attrs, re.I)
    return m.group(1) if m else ""


def _local(code: str) -> str:
    return code.split("_", 1)[1] if "_" in code else code


def _closed_table_groups(notes_raw, base_year, item):
    """widened anchor 로 harvest→closure. 닫힌 (table_group) 집합·모드 반환(closure 는 발행일 토큰과 무관)."""
    lines, _ = harvest_bond_lines(notes_raw, base_year,
                                  item["schedule_anchor_tokens"], item["issue_date_tokens"])
    hp = build_horizontal_closure(lines, item, base_year)
    groups = {g["table_group"]: {"mode": g["mode"], "parts_won": g["parts_won"],
                                 "unit_mult": g["unit_mult"], "n_issue_dated_old": g["n_issue_dated"]}
              for g in hp["closed_groups"]}
    return groups, hp


def scan_company(notes_raw, base_year, item):
    """연결주석 전체에서 발행일 계열 셀 관측 + 닫힌 표 안/밖 판별."""
    closed_tgs, hp = _closed_table_groups(notes_raw, base_year, item)
    table_starts = [tm.start() for tm in _TABLE_RE.finditer(notes_raw)]

    per_code = defaultdict(lambda: {"cells": 0, "in_closed": 0, "years": Counter(), "samples": []})
    date_cells = []             # 발행일 후보 셀(값이 날짜/연도 ∧ code 에 issu ∧ 만기/후속 아님)
    for trm in _TR_RE.finditer(notes_raw):
        tg = bisect.bisect_right(table_starts, trm.start()) - 1
        in_closed = tg in closed_tgs
        for c in _CELL_RE.finditer(trm.group(1)):
            ac = _attr(c.group(2), "ACODE")
            if not ac:
                continue
            local = _local(ac)
            if not _ISSUE_STEM.search(local) or _MATURITY.search(local) or _SUBSEQ.search(local):
                continue
            t = _text(c.group(3))
            yr = _parse_year(t)
            if yr is None:            # 값이 날짜/연도로 안 파싱 → 발행'액' 등(발행일 아님)
                continue
            rec = per_code[local]
            rec["cells"] += 1
            rec["years"][yr] += 1
            if in_closed:
                rec["in_closed"] += 1
            if len(rec["samples"]) < 3:
                rec["samples"].append(t[:24])
            date_cells.append({"code": local, "tg": tg, "in_closed": in_closed,
                               "value": t[:24], "year": yr,
                               "period": ("current" if yr == base_year else
                                          ("prior" if yr < base_year else "future")),
                               "ctx": _attr(c.group(2), "ACONTEXT")})

    in_closed_cells = [d for d in date_cells if d["in_closed"]]
    # 닫힌 표 안 발행일 셀의 연도 분포(당기/전기/미래) → 유보→정상/단일출처 forecast 근거.
    closed_years = Counter(d["period"] for d in in_closed_cells)
    old_dated = sum(v["n_issue_dated_old"] for v in closed_tgs.values())
    return {
        "closed": hp["closed"],
        "closed_table_groups": sorted(closed_tgs.keys()),
        "closed_modes": hp.get("closed_modes"),
        "n_closed_groups": len(closed_tgs),
        "issue_date_cells_total": len(date_cells),
        "issue_date_cells_in_closed": len(in_closed_cells),
        "old_token_dated_in_closed": old_dated,       # 좁은 토큰[IssueDate]이 닫힌 표에서 잡던 수(대조)
        "closed_year_periods": dict(closed_years),
        # forecast(관측): 넓힌 토큰으로 발행일이 닫힌 표 안에 있으면 has_dated_closed 가 True 가 된다.
        "forecast_has_dated_closed": len(in_closed_cells) > 0,
        "forecast_current_in_closed": closed_years.get("current", 0) > 0,
        "codes": {k: {"cells": v["cells"], "in_closed": v["in_closed"],
                      "years": dict(v["years"]), "samples": v["samples"]}
                  for k, v in per_code.items()},
        "closed_group_detail": [
            {"tg": tg, **info,
             "issue_date_cells_here": [d for d in in_closed_cells if d["tg"] == tg][:6]}
            for tg, info in closed_tgs.items()],
    }


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    client = make_client(key)
    item = horizontal_items(load_rules())[0]

    per_company = []
    code_companies = Counter()
    code_cells = Counter()
    code_in_closed = Counter()
    code_samples = defaultdict(list)
    code_yearfmt = defaultdict(set)

    for rec in universe["companies"]:
        name = rec["name"]
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per_company.append({"name": name, "status": "err", "err": str(e)[:80]})
            print(f"  skip {name}: {type(e).__name__}", flush=True)
            continue
        if not notes:
            per_company.append({"name": name, "status": "empty"})
            continue
        sc = scan_company(notes, meta["base_year"], item)
        per_company.append({"name": name, "status": "measured", **sc})
        for local, cd in sc["codes"].items():
            code_companies[local] += 1
            code_cells[local] += cd["cells"]
            code_in_closed[local] += cd["in_closed"]
            for s in cd["samples"]:
                if len(code_samples[local]) < 5:
                    code_samples[local].append(f"{name}:{s}")
        print(f"  {name:14s} closed={'Y' if sc['closed'] else '.'} "
              f"발행일셀={sc['issue_date_cells_total']:3d}(닫힘안={sc['issue_date_cells_in_closed']:2d}) "
              f"forecast_dated={'Y' if sc['forecast_has_dated_closed'] else '.'} "
              f"cur={'Y' if sc['forecast_current_in_closed'] else '.'}", flush=True)

    measured = [p for p in per_company if p["status"] == "measured"]
    result = {
        "measured": len(measured),
        "old_issue_date_tokens": item["issue_date_tokens"],
        "all_codes": [{"code": c, "companies": code_companies[c], "cells": code_cells[c],
                       "in_closed_cells": code_in_closed[c], "samples": code_samples[c]}
                      for c, _ in code_cells.most_common()],
        "verif_targets": {name: next((p for p in measured if p["name"] == name), None)
                          for name in VERIF_TARGETS},
        "per_company": per_company,
        "note": "관측 전용(codes-from-observation). issue_date_tokens 광역화 근거. 판정에 직접 안 씀.",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(result), encoding="utf-8")
    n_flip = sum(1 for p in measured if p.get("closed") and p.get("forecast_has_dated_closed")
                 and not p.get("old_token_dated_in_closed"))
    print(f"\nmeasured={len(measured)}  발행일코드={len(result['all_codes'])}  "
          f"닫힘∧넓힌토큰으로새로발행일읽힘(forecast)={n_flip}  → {OUT_MD.name}")


def render(r) -> str:
    L = ["# Loop 7 — 발행일(issue-date) 코드 전수 관측 + 닫힌 표 안/밖 실측\n"]
    L.append("가설 없는 관측(codes-from-observation). 네트: ACODE local `issu` ∧ 값이 날짜/연도 ∧ 만기·후속 아님. "
             f"좁은 토큰(루프6) `{r['old_issue_date_tokens']}` 대조.\n")

    L.append("## ① 검증방 지목 회사 — 발행일이 '닫힌 표 안'에 실재하는가 (유보→정정 판별의 크럭스)\n")
    L.append("| 회사 | closed | 모드 | 발행일셀(전체) | 그중 닫힘표안 | 닫힘표안 기간분포 | 좁은토큰 | forecast |")
    L.append("|---|:--:|---|--:|--:|---|--:|---|")
    for name, p in r["verif_targets"].items():
        if not p:
            L.append(f"| {name} | (미측정) | | | | | | |"); continue
        fc = ("정상(당기존재)" if p["forecast_current_in_closed"] else
              ("단일출처후보(발행일읽힘·당기없음)" if p["forecast_has_dated_closed"] else "유보(닫힘표밖)"))
        L.append(f"| {name} | {'Y' if p['closed'] else '.'} | {p['closed_modes']} | "
                 f"{p['issue_date_cells_total']} | {p['issue_date_cells_in_closed']} | "
                 f"{p['closed_year_periods']} | {p['old_token_dated_in_closed']} | {fc} |")
    L.append("\n★ '닫힘표안' 발행일셀이 0이면 토큰을 넓혀도 여전히 판정 유보(D43: 발행일은 닫힌 표 안에 있어야 발화). "
             "발행일이 별도 미닫힘 표에 있는 경우와 구분한다.\n")

    L.append("## ② 발행일 계열 코드 빈도 (닫힘표안 셀 포함) — issue_date_tokens 광역화 후보\n")
    L.append("| code | 회사수 | 셀수 | 닫힘표안셀 | 샘플값 |")
    L.append("|---|--:|--:|--:|---|")
    for c in r["all_codes"]:
        smp = "; ".join(c["samples"][:3])
        L.append(f"| {c['code'][:52]} | {c['companies']} | {c['cells']} | {c['in_closed_cells']} | {smp} |")
    L.append("\n닫힘표안셀 > 0 인 코드가 발화 자격에 실제 기여한다. 좁은 토큰 `IssueDate` 가 놓친 변형(`DateOfIssue`·"
             "`YearOfIssue`·`BorrowingsIssue`)이 여기 드러난다.\n")

    L.append("## ③ 닫힌 회사별 — 닫힌 표 안 발행일 상세\n")
    for p in r["per_company"]:
        if p["status"] != "measured" or not p.get("closed"):
            continue
        L.append(f"### {p['name']} (closed, modes={p['closed_modes']}, "
                 f"발행일셀 닫힘표안={p['issue_date_cells_in_closed']})")
        for gd in p["closed_group_detail"]:
            here = gd.get("issue_date_cells_here", [])
            L.append(f"- tg={gd['tg']} mode={gd['mode']} parts={gd['parts_won']:,} "
                     f"→ 발행일셀 {len(here)}건" + (":" if here else " (없음)"))
            for d in here:
                L.append(f"    · {d['code'][:40]} = {d['value']} ({d['period']})")
        L.append("")

    L.append("## ④ 회사별 요약\n")
    L.append("| 회사 | closed | 발행일셀 | 닫힘표안 | forecast_dated | forecast_current |")
    L.append("|---|:--:|--:|--:|:--:|:--:|")
    for p in r["per_company"]:
        if p["status"] != "measured":
            L.append(f"| {p['name']} | ({p['status']}) | | | | |"); continue
        L.append(f"| {p['name']} | {'Y' if p['closed'] else '.'} | {p['issue_date_cells_total']} | "
                 f"{p['issue_date_cells_in_closed']} | {'Y' if p['forecast_has_dated_closed'] else '.'} | "
                 f"{'Y' if p['forecast_current_in_closed'] else '.'} |")
    L.append(f"\n측정 {r['measured']}사. 관측 전용 — 판정 엔진에 반입 안 함(codes-from-observation).\n")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
