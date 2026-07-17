"""da_notes — 주석 셀·단위·기간 파싱 배관 (편입, 판단 0).

원천 배관에서 **파싱만** 남겼다. 이 도구가 쓰는 것:
  - detect_unit: '(단위 : 백만원)' → (표시문자열, 곱수).
  - _consolidated_notes_slice: 사업보고서 본문 → (연결)주석 섹션 텍스트(구조 앵커로만).
  - _TE_RE/_TR_RE/_ATTR/_text: 주석 셀(<TE ACODE ACONTEXT>) 정규식·텍스트 정리.
  - _period_current: ACONTEXT 기간토큰(CFY{연도})으로 당기 판별.
  - _titles_pos/_note_of: 셀이 속한 상위 주석 제목 매핑(인용 근거용).
가져오지 않음(판단 로직): 원천의 D&A 판정 함수(extract_da·find_nature_note 등) 전부.
셀의 '의미'는 판별하지 않는다 — 개념코드로 뭘 계산할지는 src/cells·src/closure 가 한다([[no-keyword-heuristics]]).
"""
from __future__ import annotations

import re

from .notes_body import _ANCHORS, _TITLE_RE, _is_anchor, _sibling_prefix, _titles

_TE_RE = re.compile(r"<TE\b([^>]*)>(.*?)</TE>", re.S | re.I)
_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_ATTR = lambda a, k: (re.search(rf'{k}="([^"]*)"', a, re.I) or _NONE).group(1)  # noqa: E731


class _N:
    def group(self, *_):
        return ""


_NONE = _N()

_UNIT_MULT = {"원": 1, "천원": 1_000, "백만원": 1_000_000, "억원": 100_000_000,
              "십억원": 1_000_000_000, "조원": 1_000_000_000_000}


def _text(inner: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", inner)).strip()


def detect_unit(segment: str):
    """'(단위 : 백만원)' -> (표시문자열, 곱수). 못 찾으면 (None, None)."""
    m = re.search(r"\(단위\s*[:：]?\s*([가-힣]+)\s*\)", segment)
    if not m:
        return None, None
    raw = m.group(1).strip()
    return raw, _UNIT_MULT.get(raw)


def _consolidated_notes_slice(body: str, which: str = "consolidated") -> str:
    spec = _ANCHORS[which]
    titles = _titles(body)
    atoc = [t for t in titles if t["atoc"] == "Y"]
    anchor = next((t for t in atoc if _is_anchor(t, spec)), None)
    if anchor is None:
        return ""
    parent = _sibling_prefix(anchor["assoc"])
    bnd = len(body)
    if parent:
        sib = re.compile(r"^" + re.escape(parent) + r"-\d+-0$")
        for t in atoc:
            if t["start"] > anchor["start"] and sib.match(t["assoc"]):
                bnd = t["start"]
                break
    return body[anchor["start"]:bnd]


def _period_current(acontext: str, base_year: int) -> bool:
    tok = acontext.split("_", 1)[0] if acontext else ""
    return tok.startswith(f"CFY{base_year}")


def _titles_pos(notes_raw: str):
    return [(m.start(), _text(m.group(2))) for m in _TITLE_RE.finditer(notes_raw)]


def _note_of(titles, pos: int) -> str:
    """문서 위치 pos 를 감싸는 최근 상위 주석 제목."""
    cur = ""
    for s, lab in titles:
        if s <= pos and lab:
            cur = lab
        elif s > pos:
            break
    return cur
