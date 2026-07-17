"""PROBE (관측 전용) — 개별사채 face/total 코드 '진짜 전수' 덤프. 판정 아님, RULES 앵커 근거용(codes-from-observation).

루프5 결함(순환덤프): 관측을 '앵커 매칭 TR 내부'로만 돌려, 앵커에 안 걸리는 회사(현대건설·한국전력 등)의
사채 셀을 아예 못 봤다. 루프6은 **앵커에 걸리든 안 걸리든 연결주석 전체**를 스캔한다(LLM 0).

관측 대상(가설 아니라 넓게 관측): ACODE local 에 'bond'|'debenture' 를 포함하는 모든 셀. 회사별로:
  - Bonds 축 셀 총수(검증방 카운트 46·42·28·12 와 대조).
  - 현 앵커(schedule_anchor_tokens)에 걸리는 TR 안의 셀 vs 밖의 셀 → '앵커 미포착' 갭 실측.
  - 코드별 회사수·셀수·숫자여부·원문 샘플. 앵커 후보(현 앵커 아님 ∧ 숫자 라인/총계)를 뽑아준다.

이 파일은 harness(관측) 예외 — 판정 엔진(src/closure, src/crosscheck)에 반입 금지.
출력: out/loop6_face_codes.md (+ out/loop6_face_codes.json, + 콘솔 요약).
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

from src.fetch._opendart.financials import parse_amount              # noqa: E402
from src.closure.rules import horizontal_items, load_rules           # noqa: E402
from src.fetch.notes import (                                        # noqa: E402
    StopConditionError, fetch_consolidated_notes, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop4_universe.json"
OUT_MD = PROJECT_ROOT / "out" / "loop6_face_codes.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop6_face_codes.json"

# 검증방이 지목한 사채-셀 풍부 회사(대조용 카운트). 관측이 이들을 실제로 포함하는지 통과기준①.
VERIF_COUNTS = {"현대건설": 46, "한국전력공사": 42, "고려아연": 28, "롯데지주": 12}

_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_NUM_RE = re.compile(r"\d")

# Bonds 축 관측 네트(가설 아님, 넓게). 사채/사채류만 — 파생상품 notional 오염 배제 위해 'bond|debenture' 로 한정.
_BONDS_AXIS = re.compile(r"bond|debenture", re.I)
# 역할 추정(사람 읽기용 태그 — 판정 아님). line=개별/범위 액면, total=총계/유동/할인, meta=발행일·이자율·만기.
_ROLE_TOTAL = re.compile(r"current|noncurrent|portion|discount|total|carrying|book", re.I)
_ROLE_META = re.compile(r"issuedate|interestrate|maturity|rate|date|name|number|guarantee", re.I)
_ROLE_LINE = re.compile(r"notional|nominal|facevalue|parvalue|principal|amount", re.I)


def _text(inner: str) -> str:
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", inner)).strip()


def _attr(attrs: str, key: str) -> str:
    m = re.search(rf'{key}\s*=\s*"([^"]*)"', attrs, re.I)
    return m.group(1) if m else ""


def _local(code: str) -> str:
    return code.split("_", 1)[1] if "_" in code else code


def _role_guess(local: str) -> str:
    if _ROLE_META.search(local):
        return "meta"
    if _ROLE_TOTAL.search(local):
        return "total"
    if _ROLE_LINE.search(local):
        return "line"
    return "other"


def scan_company(notes_raw: str, base_year: int, anchor_tokens: list):
    """연결주석 전체 스캔 → bonds 축 셀 관측. 앵커 안/밖 구분."""
    per_code = defaultdict(lambda: {"cells": 0, "numeric": 0, "in_anchor_tr": 0,
                                    "role": None, "samples": [], "contexts": Counter()})
    total_cells = numeric_cells = in_anchor_cells = 0
    anchor_tr_bonds = 0        # 현 앵커 TR 안에 있던 bonds 셀 수
    for trm in _TR_RE.finditer(notes_raw):
        inner = trm.group(1)
        cells = list(_CELL_RE.finditer(inner))
        acodes = [_attr(c.group(2), "ACODE") for c in cells]
        tr_has_anchor = any(tok in ac for ac in acodes if ac for tok in anchor_tokens)
        for c in cells:
            ac = _attr(c.group(2), "ACODE")
            if not ac or not _BONDS_AXIS.search(ac):
                continue
            local = _local(ac)
            t = _text(c.group(3))
            v = parse_amount(t)
            is_num = v is not None and bool(_NUM_RE.search(t))
            total_cells += 1
            rec = per_code[local]
            rec["cells"] += 1
            rec["role"] = _role_guess(local)
            rec["contexts"][_attr(c.group(2), "ACONTEXT")] += 1
            if is_num:
                numeric_cells += 1
                rec["numeric"] += 1
            if tr_has_anchor:
                in_anchor_cells += 1
                rec["in_anchor_tr"] += 1
                anchor_tr_bonds += 1
            if len(rec["samples"]) < 3 and t:
                rec["samples"].append(t[:40])
    return {
        "bonds_cells_total": total_cells,
        "bonds_cells_numeric": numeric_cells,
        "bonds_cells_in_anchor_tr": in_anchor_cells,
        "bonds_cells_outside_anchor_tr": total_cells - in_anchor_cells,
        "per_code": {k: {kk: (dict(vv) if isinstance(vv, Counter) else vv)
                         for kk, vv in v.items()} for k, v in per_code.items()},
    }


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    client = make_client(key)
    item = horizontal_items(load_rules())[0]
    cur_anchors = item["schedule_anchor_tokens"]

    per_company = []
    code_companies = Counter()      # code → 회사수
    code_cells = Counter()          # code → 총 셀수
    code_role = {}
    code_samples = defaultdict(list)
    code_anchor_missed = Counter()  # code → 앵커 밖에서 나온 셀수(광역화 후보 신호)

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
        sc = scan_company(notes, meta["base_year"], cur_anchors)
        per_company.append({"name": name, "status": "measured",
                            "notes_len": meta["notes_char_len"], **{k: sc[k] for k in
                            ("bonds_cells_total", "bonds_cells_numeric",
                             "bonds_cells_in_anchor_tr", "bonds_cells_outside_anchor_tr")}})
        for local, cd in sc["per_code"].items():
            code_companies[local] += 1
            code_cells[local] += cd["cells"]
            code_role[local] = cd["role"]
            code_anchor_missed[local] += (cd["cells"] - cd["in_anchor_tr"])
            for s in cd["samples"]:
                if len(code_samples[local]) < 4:
                    code_samples[local].append(f"{name}:{s}")
        print(f"  {name:14s} bonds셀={sc['bonds_cells_total']:3d} "
              f"(앵커밖={sc['bonds_cells_outside_anchor_tr']:3d}) 코드={len(sc['per_code'])}", flush=True)

    measured = [p for p in per_company if p["status"] == "measured"]
    # 앵커 후보: 현 앵커 토큰이 아니면서, 앵커 밖에서 나온 숫자 라인/총계 코드(광역화 대상).
    anchor_cands = []
    for local, ncell in code_cells.most_common():
        if any(tok in local for tok in cur_anchors):     # 이미 앵커에 걸림
            continue
        role = code_role.get(local)
        if role not in ("line", "total"):                # 숫자 라인/총계만 앵커 후보
            continue
        anchor_cands.append({"code": local, "companies": code_companies[local], "cells": ncell,
                             "role": role, "anchor_missed_cells": code_anchor_missed[local],
                             "samples": code_samples[local]})

    result = {
        "measured": len(measured),
        "current_anchor_tokens": cur_anchors,
        "verif_targets": {k: {"expected": v,
                              "observed_bonds_cells": next(
                                  (p["bonds_cells_total"] for p in measured if p["name"] == k), None),
                              "outside_anchor": next(
                                  (p["bonds_cells_outside_anchor_tr"] for p in measured if p["name"] == k), None)}
                          for k, v in VERIF_COUNTS.items()},
        "anchor_candidates": anchor_cands,
        "all_codes": [{"code": c, "companies": code_companies[c], "cells": code_cells[c],
                       "role": code_role[c], "samples": code_samples[c]}
                      for c, _ in code_cells.most_common()],
        "per_company": per_company,
        "note": "관측 전용(codes-from-observation). RULES schedule_anchor_tokens 광역화 근거. 판정에 직접 안 씀.",
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_MD.write_text(render(result), encoding="utf-8")
    print(f"\nmeasured={len(measured)}  앵커후보 코드={len(anchor_cands)}  → {OUT_MD.name}")


def render(r) -> str:
    L = ["# Loop 6 — 개별사채 face/total 코드 진짜 전수 덤프 (연결주석 전체 스캔, 앵커 무관)\n"]
    L.append("가설 없는 관측(codes-from-observation). 네트: ACODE local 에 `bond|debenture`. 앵커에 안 걸리는 셀도 관측.\n")

    L.append("## ① 검증방 지목 회사 대조 (관측이 이들을 포함하는가)\n")
    L.append("| 회사 | 검증방 카운트 | 관측 bonds셀 | 그중 현앵커 밖 |")
    L.append("|---|--:|--:|--:|")
    for k, v in r["verif_targets"].items():
        L.append(f"| {k} | {v['expected']} | {v['observed_bonds_cells']} | {v['outside_anchor']} |")
    L.append("\n앵커 밖 셀이 크면 = 현 앵커가 그 회사 사채 셀을 못 잡고 있었다는 실측(루프5 결함의 증거).\n")

    L.append("## ② 앵커 광역화 후보 (현 앵커 아님 ∧ 숫자 라인/총계 ∧ 앵커 밖 실재)\n")
    L.append(f"현 앵커: `{r['current_anchor_tokens']}`\n")
    L.append("| code | 역할 | 회사수 | 셀수 | 앵커밖셀 | 샘플 |")
    L.append("|---|---|--:|--:|--:|---|")
    for c in r["anchor_candidates"]:
        smp = "; ".join(c["samples"][:2])
        L.append(f"| {c['code']} | {c['role']} | {c['companies']} | {c['cells']} | "
                 f"{c['anchor_missed_cells']} | {smp} |")
    L.append("")

    L.append("## ③ 전체 bonds 축 코드 빈도(회사수·셀수)\n")
    L.append("| code | 역할 | 회사수 | 셀수 |")
    L.append("|---|---|--:|--:|")
    for c in r["all_codes"]:
        L.append(f"| {c['code']} | {c['role']} | {c['companies']} | {c['cells']} |")
    L.append("")

    L.append("## ④ 회사별 bonds 셀 관측\n")
    L.append("| 회사 | bonds셀 | 숫자셀 | 현앵커TR안 | 현앵커밖 |")
    L.append("|---|--:|--:|--:|--:|")
    for p in r["per_company"]:
        if p["status"] != "measured":
            L.append(f"| {p['name']} | ({p['status']}) | | | |")
            continue
        L.append(f"| {p['name']} | {p['bonds_cells_total']} | {p['bonds_cells_numeric']} | "
                 f"{p['bonds_cells_in_anchor_tr']} | {p['bonds_cells_outside_anchor_tr']} |")
    L.append(f"\n측정 {r['measured']}사. 관측 전용 — 판정 엔진에 반입 안 함.\n")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
