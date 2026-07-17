"""rules — rules/RULES.yaml 을 데이터로 읽는다. 코드에 개념코드·계정명 박지 않는다.

엔진은 이 파일이 준 dict 만 보고 등식을 조립한다. LLM 없음.
"""
from __future__ import annotations

from pathlib import Path

import yaml

RULES_PATH = Path(__file__).resolve().parents[2] / "rules" / "RULES.yaml"


def load_rules(path: Path | str | None = None) -> dict:
    p = Path(path) if path else RULES_PATH
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def closure_items(rules: dict | None = None) -> list[dict]:
    """MVP item 들만(loop0_observations 등 비-item 키 제외)."""
    r = rules or load_rules()
    return list(r.get("items", []))


def vertical_items(rules: dict | None = None) -> list[dict]:
    """수직(roll-forward) item — 기존 ppe·borrowings·lease. build_closure 대상."""
    return [it for it in closure_items(rules) if it.get("completeness_axis") != "horizontal"]


def horizontal_items(rules: dict | None = None) -> list[dict]:
    """수평(Σ개별==총계) item — 루프4 bond_schedule. build_horizontal_closure 대상(D38)."""
    return [it for it in closure_items(rules) if it.get("completeness_axis") == "horizontal"]
