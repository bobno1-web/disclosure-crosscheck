"""cells — 연결주석 raw 에서 <TE ACODE ACONTEXT> 셀을 Fact 로 수확. LLM 0. 계정명 문자열 0.

원칙(no-keyword-heuristics / D9·D10·D24):
  - 대상 셀은 개념코드(ACODE)로만 찾는다. 주석 제목·계정명 매칭 없음.
  - 단위 미검출 셀은 value_won 을 만들지 않는다(폐기, 추정 금지). detect_unit 재사용.
  - 모든 Fact 는 raw_text 와 tr_span 을 반드시 갖는다.
  - 수확 스코핑: <TR> 행 범위 안에서만 수확한다. <TR> 밖 naive <TE> 카운트와 대조해 누락·은닉 감시(D24).

단위·금액 파서는 편입 배관(src/fetch/_opendart: detect_unit / parse_amount). 표 셀 정규식(TE+TD)만 이 모듈이 소유한다.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Optional

from src.fetch._opendart.da_notes import detect_unit          # (단위 재사용)
from src.fetch._opendart.financials import parse_amount       # (금액 재사용)

_TITLE_RE = re.compile(r"<TITLE\b[^>]*>(.*?)</TITLE>", re.S | re.I)
_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)   # 데이터셀: TE(태깅)·TD(비태깅)
_TE_FLAT_RE = re.compile(r"<TE\b([^>]*)>(.*?)</TE>", re.S | re.I)     # naive(구조 무시) 대조용
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_NUM_RE = re.compile(r"\d")
# 기간토큰: (B?)(C|P)FY{연도}(e|d)FY — 기초=PFYeFY / 기말=CFYeFY / 플로우=CFYdFY (loop0 측정3 확정)
_CTX_RE = re.compile(r"^(B?)([CP])FY(\d{4})([ed])FY$")


def _text(inner: str) -> str:
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", inner)).strip()


def _attr(attrs: str, key: str) -> str:
    m = re.search(rf'{key}\s*=\s*"([^"]*)"', attrs, re.I)
    return m.group(1) if m else ""


def _classify_period(context: str, base_year: int):
    """context → (period_role, period_label). role∈{opening,closing,flow,prior_flow,other}."""
    tok = context.split("_", 1)[0] if context else ""
    m = _CTX_RE.match(tok)
    if not m:
        return "other", "기타"
    b, cp, _yr, ed = m.groups()
    if b:
        return "other", "기타"
    if cp == "C" and ed == "e":
        return "closing", "당기"        # 당기말 잔액
    if cp == "P" and ed == "e":
        return "opening", "전기"        # 전기말 = 당기 기초
    if cp == "C" and ed == "d":
        return "flow", "플로우"         # 당기 증감
    if cp == "P" and ed == "d":
        return "prior_flow", "전기플로우"
    return "other", "기타"


@dataclass
class Fact:
    concept_code: str
    context: str
    period_token: str
    period: str            # 당기/전기/플로우/전기플로우/기타 (D-스키마 필드)
    period_role: str       # opening/closing/flow/prior_flow/other (엔진용)
    dim_depth: int         # ACONTEXT 멤버축(_...Member) 개수 — 합계행 선택용(min dim-depth)
    value_raw: str         # parse_amount 원값(단위 미적용), 문자열로 보존
    value_won: Optional[int]   # 원 단위 정수. 단위 미검출이면 None(폐기, 추정 안 함)
    unit: Optional[str]
    unit_mult: Optional[int]
    note_title: str
    raw_text: str          # 원문 셀 텍스트 (citations-mandatory)
    tr_span: tuple         # (start,end) 원문 위치
    tag: str = "TE"

    def as_dict(self):
        d = asdict(self)
        d["tr_span"] = list(self.tr_span)
        return d


def _segments(notes_raw: str):
    """(start, end, title, unit_str, unit_mult) 리스트. 단위는 섹션 헤더에서 1회 검출해 그 섹션 전체에 적용."""
    titles = [(m.start(), _text(m.group(1))) for m in _TITLE_RE.finditer(notes_raw)]
    segs = []
    for i, (s, lab) in enumerate(titles):
        e = titles[i + 1][0] if i + 1 < len(titles) else len(notes_raw)
        ustr, umult = detect_unit(notes_raw[s:e])
        segs.append((s, e, lab, ustr, umult))
    return segs


def _seg_of(segs, pos: int):
    cur = (0, len(segs) and segs[-1][1] or 0, "", None, None)
    for s, e, lab, ustr, umult in segs:
        if s <= pos < e:
            return lab, ustr, umult
        if s <= pos:
            cur = (s, e, lab, ustr, umult)
    return cur[2], cur[3], cur[4]


def harvest_facts(notes_raw: str, base_year: int):
    """연결주석 raw → (facts: list[Fact], audit: dict).

    Fact 는 ACODE 를 가진 숫자 <TE> 셀. 단위 없으면 value_won=None(폐기). 라벨 매칭 없음.
    audit: 수확률 분모(<TR>내 숫자셀)·naive 대조·단위폐기 수.
    """
    segs = _segments(notes_raw)
    facts: list[Fact] = []
    tr_numeric = 0          # <TR> 내 parse_amount 성공 셀(TE+TD) = 수확률 분모 (D24)
    scoped_te_numeric = 0   # <TR> 내 숫자 TE
    discarded_no_unit = 0

    for trm in _TR_RE.finditer(notes_raw):
        span = trm.span()
        note_title, ustr, umult = _seg_of(segs, trm.start())
        for cm in _CELL_RE.finditer(trm.group(1)):
            tag, attrs, inner = cm.group(1).upper(), cm.group(2), cm.group(3)
            txt = _text(inner)
            val = parse_amount(txt)
            is_num = (val is not None) and bool(_NUM_RE.search(txt))
            if not is_num:
                continue
            tr_numeric += 1
            if tag != "TE":
                continue
            scoped_te_numeric += 1
            acode = _attr(attrs, "ACODE")
            if not acode:
                continue
            context = _attr(attrs, "ACONTEXT")
            role, plabel = _classify_period(context, base_year)
            value_won = int(val * umult) if (umult is not None) else None
            if value_won is None:
                discarded_no_unit += 1
            facts.append(Fact(
                concept_code=acode, context=context,
                period_token=(context.split("_", 1)[0] if context else ""),
                period=plabel, period_role=role,
                dim_depth=context.count("Member"),
                value_raw=str(val), value_won=value_won,
                unit=ustr, unit_mult=umult,
                note_title=note_title, raw_text=txt, tr_span=span, tag="TE",
            ))

    naive_te_numeric = sum(
        1 for m in _TE_FLAT_RE.finditer(notes_raw)
        if (lambda v: v is not None and _NUM_RE.search(_text(m.group(2))))(parse_amount(_text(m.group(2))))
    )
    audit = {
        "tr_numeric_cells": tr_numeric,               # 수확률 분모
        "facts_harvested": len(facts),                # 수확률 분자
        "harvest_rate": round(len(facts) / tr_numeric, 4) if tr_numeric else None,
        "scoped_te_numeric": scoped_te_numeric,
        "naive_te_numeric": naive_te_numeric,
        "naive_mismatch": scoped_te_numeric != naive_te_numeric,   # 경고 플래그(D24)
        "discarded_no_unit": discarded_no_unit,
    }
    return facts, audit
