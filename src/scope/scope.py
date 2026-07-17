"""scope — 개념코드군 <TR> 하위 스코핑. 계정명·주석제목 문자열 금지(ACODE 로만). LLM 없음.

문제: <TITLE> 섹션이 여러 표를 공유한다(현금흐름 주석 = 영업활동 조정 + IAS 7.44A 재무부채변동;
리스 주석 = 사용권자산 이동표 + 리스부채 + 리스비용).
해법(TR-membership): item 의 개념코드군이 '실제로 들어있는 <TR>' 만 셀 풀로 삼는다.
  - roll-forward 표의 각 행은 그 축의 이동코드를 담는다 → anchor 코드가 있는 <TR> = 그 표의 행.
  - 무관한 표(영업활동 조정·리스부채·리스비용)의 행은 anchor 코드가 없어 자연히 빠진다.
  - 루프2 실측: '연속구간(char-range)' 방식은 인접 표(리스부채)를 물어와 타 축 셀이 남았으나,
    TR-membership 은 잔차·닫힘 동일하면서 타 축 unmatched 를 0으로 만든다(29사 검증).
  - 트레이드오프: '자기만의 <TR> 을 가진 완전 신규 코드'는 unmatched 에서 안 보인다(발견성 일부 손실).
    이미 루프1에서 후보 발견은 끝났고, 남는 잔차 자체가 '설명 못한 gap'을 알린다 → 루프2에선 정밀도 우선.

D29(순서 불변식): 스코핑은 flows/adjustments 가산보다 먼저다. 엔진은 스코프로 좁힌 pool 에서만 셀을 집으므로
스코프 밖·타 축 셀이 조정항목에 매칭될 구조적 여지가 없다(가짜 닫힘 원천 차단).
"""
from __future__ import annotations


def item_codes(item: dict) -> set:
    """item 의 closure 에 선언된 모든 개념코드(opening∪closing∪increases∪decreases∪adjustments)."""
    c = item.get("closure", {})
    codes = set(c.get("opening", [])) | set(c.get("closing", []))
    for grp in ("increases", "decreases", "adjustments"):
        for e in c.get(grp, []):
            codes |= set(e.get("codes", []))
    return codes


def anchor_set(item: dict) -> set:
    """스코프 anchor = 선언 anchor_codes ∪ item 의 모든 closure 코드."""
    scope = item.get("scope") or {}
    return set(scope.get("anchor_codes", [])) | item_codes(item)


def apply_scope(note_pool: list, item: dict):
    """대상 주석 pool(note_pool) → anchor 코드가 '들어있는 <TR>' 의 셀만(TR-membership).

    반환: (pool, info). scope 선언이 없거나 anchor 셀이 없으면 note_pool 그대로(info.scoped=False).
    """
    scope = item.get("scope")
    if not scope:
        return note_pool, {"scoped": False, "reason": "scope 미선언(대상 노트 전체 사용)"}
    anchors = anchor_set(item)
    anchor_spans = {tuple(f.tr_span) for f in note_pool if f.concept_code in anchors}
    if not anchor_spans:
        return note_pool, {"scoped": False, "reason": "anchor 코드 셀 없음(대상 노트 전체 사용)"}
    pool = [f for f in note_pool if tuple(f.tr_span) in anchor_spans]
    return pool, {
        "scoped": True, "boundary": "TR-membership",
        "anchor_trs": len(anchor_spans), "anchor_codes": sorted(anchors),
        "facts_in_note": len(note_pool), "facts_in_scope": len(pool),
        "dropped": len(note_pool) - len(pool),
    }
