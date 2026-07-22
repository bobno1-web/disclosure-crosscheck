"""locate/fallback — 오케스트레이터. 판정 유보(못 찾아서) → LLM 후보 → **코드 확정**(원문대조·등식·축).

발동 조건(D60): '못 찾아서 유보'인 케이스만.
  · 잔차_미완독(수직): 등식은 읽혔으나(기초·기말 확보) 잔차≠0 — 스코프 내 미선언 동축 셀이 잔차를 닫을 수 있다.
    → 코드가 후보 준비(catalog.residual_candidates) → LLM 이 '이 행이 이 항목 이동인가' 확인 → 코드가 등식 재계산.

확정 게이트(3중, 전부 코드 — D60):
  ① 원문대조: 후보 셀 raw_text 가 원문(tr_span)에 실재(verify_raw_text). LLM 이 지어낸 값 폐기.
  ② 등식 닫힘: 후보를 넣으면 roll-forward 잔차가 **정확히 0**. 안 닫히면 폐기(closure-before-absence).
  ③ 동축: 후보 셀이 axis_family 축(D34 구조 감사, 계정명 0). 타 축이면 폐기(가짜 닫힘 차단).
그리고 LLM 이 movement=true 로 확인했을 때만. **LLM 답이 틀려도** 위 코드 게이트가 막아 오탐을 못 만든다
(잘못된 답의 결과는 '승격 실패=유보 유지'뿐 — 안전). 승격 후 판정은 검증된 judge 가 닫힌 등식 위에서 낸다.
"""
from __future__ import annotations

import copy

from src.crosscheck.judge import judge
from .catalog import (
    physical_tables, residual_candidates, table_context_text, verify_raw_text, row_text,
)


def _augment_proof(proof, cand):
    """원 proof + 확인된 후보 셀 → 닫힌 augmented proof(닫힘 증명·인용 보존). LLM 0."""
    aug = copy.deepcopy(proof)
    contribs = cand["contributions"]
    added = []
    for f, contrib in zip(cand["facts"], contribs):
        added.append({
            "kind": "adjustment", "role": "기타증감(LLM탐색·코드확정)", "code": f.concept_code,
            "matched": True, "value_won": f.value_won, "contribution": contrib,
            "signed": True, "raw_text": f.raw_text, "context": f.context,
            "dim_depth": f.dim_depth, "tr_span": list(f.tr_span), "note_title": f.note_title,
            "located_by": "llm_fallback",
        })
    aug["flows"] = list(aug.get("flows", [])) + added
    aug["flows_matched"] = sum(1 for x in aug["flows"] if x.get("matched"))
    new_residual = (proof.get("residual_won") or 0) + sum(contribs)
    aug["residual_won"] = new_residual
    aug["closed"] = (new_residual == 0)
    aug["residual_pct_of_closing"] = 0.0 if new_residual == 0 else aug.get("residual_pct_of_closing")
    aug["located_flows"] = added
    return aug


def resolve_reserved(view, item, proof, facts, notes_raw, rows, classifier, all_note_codes=None,
                     tables=None) -> dict:
    """판정 유보(잔차_미완독) 1건 → 폴백 시도 결과.

    반환 dict:
      {"attempted": bool, "trigger": str|None, "promoted": bool, "new_label": str|None,
       "evidence": {...}, "candidates_tried": int, "reason": str}
    promoted=True 면 evidence 에 (LLM 답 + 원문대조 + 닫힘 증명 + judge 새 판정)이 전부 들어간다(사람확인 가능).
    """
    out = {"attempted": False, "trigger": None, "promoted": False, "new_label": None,
           "evidence": None, "candidates_tried": 0, "reason": ""}
    if view.get("label") != "판정 유보":
        out["reason"] = "판정 유보 아님 — 폴백 미발동(코드가 이미 판정)"
        return out
    # 발동 조건: 잔차_미완독(등식 읽혔고 잔차≠0)
    if view.get("kind") != "vertical" or not view.get("bal_both") or view.get("residual_won") in (None, 0):
        out["reason"] = "잔차_미완독 아님(이동표 미검출·축 미검출은 별도 경로)"
        return out
    out["attempted"] = True
    out["trigger"] = "잔차_미완독"

    if tables is None:
        tables = physical_tables(notes_raw)
    cands = residual_candidates(facts, item, proof, tables=tables, notes_raw=notes_raw)
    out["candidates_tried"] = len(cands)
    if not cands:
        out["reason"] = "스코프 내 잔차를 닫는 미선언 동축 후보 셀 없음 → 유보 유지(태깅갭/스코프밖, D39)"
        return out

    corp = view.get("corp_code") or (facts[0].note_title if facts else "?")
    for cand in cands:
        # 게이트 ③ 사전: 동축 아니면 스킵(타 축 셀로 잔차 덮기 금지)
        if not cand["on_axis"]:
            continue
        # 게이트 ①: 원문대조(모든 셀)
        if not all(verify_raw_text(notes_raw, f.tr_span, f.raw_text) for f in cand["facts"]):
            continue
        # LLM 분류(표 한 장) — 확인 실패면 이 후보 폐기(다음 후보)
        t = next((x for x in tables if x["table_id"] == cand["table_id"]), None)
        table_text = table_context_text(notes_raw, t) if t else _rows_as_text(cand)
        desc = " ; ".join(f"행 「{row_text(notes_raw, f.tr_span)}」 (해당 셀 원문 '{f.raw_text}')"
                          for f in cand["facts"])
        ans = classifier.classify(corp, item["id"], cand["table_id"], table_text, desc, cand["sig"])
        if not ans.get("movement"):
            continue
        # 게이트 ②: 등식 재계산 닫힘
        aug = _augment_proof(proof, cand)
        if not aug["closed"]:
            continue
        # 승격 판정 = 검증된 judge(닫힌 등식 위에서). 새 판정이 여전히 유보면 승격 아님.
        v = judge(aug, item, rows, all_note_codes)
        if v["label"] == "판정 유보":
            continue
        out["promoted"] = True
        out["new_label"] = v["label"]
        out["evidence"] = {
            "candidate_kind": cand["kind"], "codes": cand["codes"], "on_axis": cand["on_axis"],
            "table_id": cand["table_id"], "table_title": cand["table_title"],
            "llm": {"movement": ans.get("movement"), "direction": ans.get("direction"),
                    "why": ans.get("why"), "source": ans.get("source"), "model": getattr(classifier, "model", None)},
            "located_flows": [{"code": f.concept_code, "raw_text": f.raw_text, "value_won": f.value_won,
                               "contribution": c, "context": f.context, "tr_span": list(f.tr_span)}
                              for f, c in zip(cand["facts"], cand["contributions"])],
            "raw_text_verified": True,
            "residual_before": proof.get("residual_won"), "residual_after": aug["residual_won"],
            "closed_after": aug["closed"], "new_verdict": v["label"], "new_reason": v.get("reason"),
        }
        out["reason"] = f"승격: 원문대조✓ + 등식 0 닫힘✓ + 동축✓ + LLM 확인✓ → {v['label']}"
        return out
    out["reason"] = "후보는 있으나 (동축 ∨ 원문대조 ∨ LLM 확인 ∨ 닫힘) 중 하나 이상 실패 → 유보 유지(안전)"
    return out


def _rows_as_text(cand) -> str:
    return "\n".join(f"{f.raw_text}" for f in cand["facts"])
