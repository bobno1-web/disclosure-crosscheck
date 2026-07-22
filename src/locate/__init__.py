"""locate — LLM 탐색(후보 제시) 계층. **확정은 항상 코드**(등식 닫힘·원문대조)가 한다(D60).

이 패키지는 판정 엔진이 아니다. 코드(XBRL 태깅)가 못 찾아 '판정 유보'된 케이스에 한해, 표 한 장 단위로 LLM 에게
"이 표/행이 ○○ 이동을 담는가"를 묻고(분류·국소화만), 그 후보 셀을 코드가 원문대조·등식으로 재확인해 승격한다.

계층 경계(불변):
  - catalog.py  : 물리 <TABLE> 카탈로그 + 후보 셀(잔차를 닫는 동축 셀) 추출 — **LLM 0**(결정론).
  - classify.py : LLM 분류기(Anthropic Haiku 급 · 표 단위 · 캐시 · 호출 로그). LLM 호출이 여기에만 산다.
  - fallback.py : 오케스트레이터 — 후보 준비 → classify → **코드가** 등식 재계산·원문대조 → 닫히면 승격.

pre-commit [1] 은 src/closure·crosscheck·report·app·templates 를 LLM 금지로 봉인한다. src/locate 는 봉인 밖(탐색
계층)이지만, 판정(정상/유보/불일치/단일출처)은 여기서 안 낸다 — 승격 후 판정은 검증된 judge 가 닫힌 등식 위에서 낸다.
"""
from __future__ import annotations

from .catalog import (
    physical_tables, enclosing_table, table_context_text, residual_candidates, verify_raw_text,
)
from .classify import (
    LocateClassifier, RecordedClassifier, FixtureClassifier, cache_key,
)
from .fallback import resolve_reserved

__all__ = [
    "physical_tables", "enclosing_table", "table_context_text", "residual_candidates",
    "verify_raw_text", "LocateClassifier", "RecordedClassifier", "FixtureClassifier",
    "cache_key", "resolve_reserved",
]
