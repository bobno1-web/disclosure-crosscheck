"""audit — 가짜닫힘 감사(D34). RULES 선언과 '독립'된 축 판정. LLM 0. 계정명 문자열 0(ACODE 접미만).

동어반복 해소(D34):
  루프2 감사는 `matched_codes ⊆ item_codes(RULES 선언)` 였다 — 엔진이 선언 코드만 매칭하므로 항상 참.
  아무 위조도 못 잡는다. 여기서는 각 item 의 `axis_family`(그 roll-forward 축을 대표하는 ACODE 접미 패턴)를
  기준으로, 닫힌 케이스의 매칭 코드가 전부 그 축에 속하는지 '독립' 판정한다.
  RULES adjustments 에 타 축 코드를 잘못 선언하면(예: ppe 에 리스 코드) 이 감사가 그것으로 닫힌 등식을 잡는다.

자기검증(하네스):
  일부러 타 축 코드를 심은 fixture 를 이 감사가 '실제로 잡는가'로 진짜인지 확인한다. 동어반복이면 못 잡는다.
  `audit_tautological_legacy` 는 옛 감사를 재현해 '심은 코드를 못 잡음'을 대조로 보인다(교체 실증).
"""
from __future__ import annotations


def axis_family(item: dict) -> list:
    """item 의 roll-forward 축을 대표하는 ACODE 접미 패턴 목록(RULES 선언). 없으면 빈 목록."""
    return list(item.get("axis_family", []))


def _local(code: str) -> str:
    return code.split("_", 1)[1] if "_" in code else code


def code_on_axis(code: str, families: list) -> bool:
    """code 의 지역명(ifrs-full_/dart_ 접두 제거)이 axis_family 접미 중 하나를 포함하면 그 축이다."""
    local = _local(code)
    return any(fam in local for fam in families)


def audit_closure_axis(proof: dict, item: dict) -> dict:
    """닫힌 케이스의 매칭 flow(조정 포함) 코드가 전부 axis_family 축인가 — RULES 선언과 독립.

    off_axis_codes 가 있는데 closed 면 '가짜 닫힘'(타 축 셀로 잔차를 덮음, D29 위반) 의심.
    axis_family 미선언이면 판정 불가(checked=False) — 감사를 우회하지 못하도록 명시.
    """
    families = axis_family(item)
    matched = [f["code"] for f in proof.get("flows", []) if f.get("matched")]
    if not families:
        return {"checked": False, "reason": "axis_family 미선언 → 감사 불가",
                "matched_codes": matched, "off_axis_codes": [], "fake_closure": None}
    off_axis = [c for c in matched if not code_on_axis(c, families)]
    return {
        "checked": True, "axis_family": families,
        "matched_codes": matched, "off_axis_codes": off_axis,
        "fake_closure": bool(proof.get("closed") and off_axis),
    }


def audit_tautological_legacy(proof: dict, item: dict) -> dict:
    """옛(동어반복) 감사 재현 — 대조용. matched ⊆ 선언코드는 엔진 구조상 항상 참이라 심은 코드도 통과시킨다.

    grade_loop3 이 '옛 감사=놓침 / 새 감사=잡음'을 나란히 보여 D34 교체를 실증하는 데만 쓴다.
    """
    declared = set()
    c = item.get("closure", {})
    declared |= set(c.get("opening", [])) | set(c.get("closing", []))
    for grp in ("increases", "decreases", "adjustments"):
        for e in c.get(grp, []):
            declared |= set(e.get("codes", []))
    matched = [f["code"] for f in proof.get("flows", []) if f.get("matched")]
    not_declared = [x for x in matched if x not in declared]
    # 엔진은 declared 코드만 매칭하므로 not_declared 는 항상 [] → 동어반복(아무것도 못 잡음)
    return {"legacy_flag": bool(not_declared), "not_declared_codes": not_declared}
