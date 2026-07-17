"""closure — roll-forward 등식 엔진. LLM 금지 구역(pre-commit 강제). 계정명 문자열 금지(ACODE 로만).

등식: opening + Σincreases − Σdecreases + Σadjustments = closing.
  - 합계행 선택: 같은 코드·기간 셀 중 ACONTEXT 멤버축이 가장 적은 셀(min dim-depth), 동률이면 |값| 최대.
  - 부호: increases=+|값|, decreases=-|값|, signed:true 는 원문 부호 그대로(순증감 코드).
  - closed=True 는 opening·closing 을 읽었고 residual==0 일 때만(closure-before-absence).
    지금은 adjustments 가 비어 대부분 안 닫힌다 — 정상. 목표는 잔차·unmatched 를 정직히 드러내기.

출력 = ClosureProof(dict). 부재 주장(단일출처)은 루프2 crosscheck 가 이 proof 를 인자로 받아 판정한다.
"""
from __future__ import annotations

from collections import Counter

from src.scope.scope import apply_scope


def _cellinfo(cell):
    if cell is None:
        return None
    return {"code": cell.concept_code, "value_won": cell.value_won,
            "unit": cell.unit, "unit_mult": cell.unit_mult,
            "raw_text": cell.raw_text, "context": cell.context,
            "dim_depth": cell.dim_depth, "period": cell.period,
            "tr_span": list(cell.tr_span), "note_title": cell.note_title}


def _select_total(pool, codes, role):
    """대상 주석 pool 에서 codes∩role 의 '합계행' 셀. min dim-depth, 동률 |값| 최대. 없으면 None."""
    cands = [f for f in pool if f.concept_code in codes and f.period_role == role]
    if not cands:
        return None
    return min(cands, key=lambda f: (f.dim_depth, -abs(f.value_won)))


def build_closure(facts, item: dict, base_year: int, use_scope: bool = True) -> dict:
    """facts + RULES item → ClosureProof. facts 는 cells.harvest_facts 의 Fact 리스트.

    순서(D29): 대상 주석 선택 → **하위 스코핑** → flows/adjustments 가산. 스코핑을 끄면(use_scope=False)
    루프1 동등(대상 노트 전체). 조정항목은 스코프 pool 에서만 매칭되므로 타 축 셀 유입이 구조적으로 불가능.
    """
    if "closure" not in item:   # 수평 completeness item(bond_schedule)은 수직 엔진 대상 아님(D38)
        return _proof(item.get("id"), note=None, unit=None, base_year=base_year, closed=False,
                      residual=None, opening=None, closing=None, flows=[], unmatched=[],
                      reason="수평 completeness item — build_horizontal_closure 대상(수직 엔진 아님).", scope_info=None)
    closure = item["closure"]
    item_id = item["id"]
    opening_codes = set(closure.get("opening", []))
    closing_codes = set(closure.get("closing", []))
    bal_codes = opening_codes | closing_codes

    usable = [f for f in facts if f.value_won is not None]
    note_counts = Counter(f.note_title for f in usable if f.concept_code in bal_codes)
    if not note_counts:
        return _proof(item_id, note=None, unit=None, base_year=base_year, closed=False,
                      residual=None, opening=None, closing=None, flows=[], unmatched=[],
                      reason="잔액(기초·기말) 개념코드 미검출 → 대상 주석 없음. 판정 유보.", scope_info=None)
    note = note_counts.most_common(1)[0][0]
    note_pool = [f for f in usable if f.note_title == note]
    if use_scope:
        pool, scope_info = apply_scope(note_pool, item)
    else:
        pool, scope_info = note_pool, {"scoped": False, "reason": "use_scope=False(루프1 동등)"}

    opening = _select_total(pool, opening_codes, "opening")
    closing = _select_total(pool, closing_codes, "closing")
    unit = next((c.unit for c in (opening, closing) if c is not None), None)

    flows, consumed = [], set()
    total_contrib = 0

    def _add(entries, kind):
        nonlocal total_contrib
        for e in entries:
            codes = set(e.get("codes", []))
            role_name = e.get("role", "")
            signed = bool(e.get("signed", False))
            consumed.update(codes)
            cell = _select_total(pool, codes, "flow")
            if cell is None:
                flows.append({"kind": kind, "role": role_name, "codes": sorted(codes),
                              "matched": False, "value_won": None, "contribution": 0,
                              "raw_text": None, "context": None})
                continue
            v = cell.value_won
            if signed:
                contrib = v
            elif kind == "increase":
                contrib = abs(v)
            elif kind == "decrease":
                contrib = -abs(v)
            else:                      # adjustment 기본 signed
                contrib = v
            total_contrib += contrib
            flows.append({"kind": kind, "role": role_name, "code": cell.concept_code,
                          "matched": True, "value_won": v, "contribution": contrib,
                          "signed": signed, "raw_text": cell.raw_text, "context": cell.context,
                          "dim_depth": cell.dim_depth})

    _add(closure.get("increases", []), "increase")
    _add(closure.get("decreases", []), "decrease")
    _add(closure.get("adjustments", []), "adjustment")

    if opening is None or closing is None:
        residual, closed = None, False
        miss = []
        if opening is None:
            miss.append("기초")
        if closing is None:
            miss.append("기말")
        reason = f"{'·'.join(miss)} 합계셀 미검출 → 완독 실패(판정 유보)."
    else:
        residual = opening.value_won + total_contrib - closing.value_won
        closed = residual == 0
        reason = None if closed else f"잔차 {residual} (조정항목 미편입 등). 회사 아닌 우리 시스템을 채점."

    # unmatched: 대상 주석의 당기 플로우 셀 중 등식에 안 쓰인 개념코드의 합계행 — 잔차 설명 후보(루프2 입력)
    agg = {}
    for f in pool:
        if f.period_role == "flow" and f.concept_code not in consumed and f.concept_code not in bal_codes:
            prev = agg.get(f.concept_code)
            if prev is None or (f.dim_depth, -abs(f.value_won)) < (prev.dim_depth, -abs(prev.value_won)):
                agg[f.concept_code] = f
    unmatched = [{"code": c, "value_won": f.value_won, "raw_text": f.raw_text,
                  "context": f.context, "dim_depth": f.dim_depth}
                 for c, f in sorted(agg.items(), key=lambda kv: -abs(kv[1].value_won))]

    return _proof(item_id, note=note, unit=unit, base_year=base_year, closed=closed,
                  residual=residual, opening=_cellinfo(opening), closing=_cellinfo(closing),
                  flows=flows, unmatched=unmatched, reason=reason, scope_info=scope_info)


def _proof(item_id, note, unit, base_year, closed, residual, opening, closing, flows,
           unmatched, reason, scope_info):
    matched_flows = sum(1 for f in flows if f.get("matched"))
    return {
        "item_id": item_id, "note_title": note, "unit": unit, "base_year": base_year,
        "closed": closed, "residual_won": residual,
        "residual_pct_of_closing": (
            round(abs(residual) / closing["value_won"] * 100, 4)
            if (residual is not None and closing and closing["value_won"]) else None),
        "opening": opening, "closing": closing,
        "flows": flows, "flows_matched": matched_flows, "flows_total": len(flows),
        "unmatched_cells": unmatched, "unmatched_count": len(unmatched),
        "scope": scope_info, "reason": reason,
    }
