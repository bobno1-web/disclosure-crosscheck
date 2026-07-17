"""cells/bonds — 사채명세표(개별 사채 나열) 셀 수확. LLM 0. 계정명·제목 문자열 0(ACODE 토큰만).

수평 completeness(D38)용 소스: roll-forward(수직)와 달리 '개별 항목 나열 == 총계'를 완독 증명으로 쓴다.
앵커는 개념코드(ACODE) 토큰(RULES 선언): DisclosureOfDetailedInformationAboutBonds/ConvertibleBonds,
NotionalAmountBonds, IssueDateOf…Bonds 등. 제목/이미지 파싱 없음.

각 개별 사채행(<TR>)에서:
  - 발행일: IssueDate* 셀의 날짜(YYYY-MM-DD). 당기 발행 = 문자열이 base_year 로 시작.
  - 금액셀: parse_amount 성공 셀(액면 NotionalAmount·유동/비유동 장부 등). 개념코드별로 보존.
  - 이름: 태깅 안 된 서술 텍스트(원문 인용용, 판정엔 안 씀).
발행일도 금액도 태깅 안 된 명세표(이미지·병합셀)는 line 이 안 잡힌다 → 상위(판정)가 unreadable→판정 유보.
"""
from __future__ import annotations

import bisect
import re
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from typing import Optional

from src.fetch._opendart.da_notes import detect_unit
from src.fetch._opendart.financials import parse_amount

_TITLE_RE = re.compile(r"<TITLE\b[^>]*>(.*?)</TITLE>", re.S | re.I)
_TABLE_RE = re.compile(r"<TABLE\b[^>]*>(.*?)</TABLE>", re.S | re.I)   # 물리 표 경계(구조, 계정명 아님). 루프6 스코핑.
_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_NUM_RE = re.compile(r"\d")
_DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
# 발행일 값 파싱(루프7 D44): 계정명이 아니라 값으로 발행일을 확정. 표기변형 -, ., 년 + 순수 연도.
# 금액(1,709,999)은 매칭 안 함(구분자 없는 4자리 연도만 별도). 구조상수(날짜형식)이지 계정명 아님.
_DATE_FULL = re.compile(r"(?:19|20)\d{2}\s*[-./년]\s*\d{1,2}(?:\s*[-./월]\s*\d{1,2})?")
_YEAR_ONLY = re.compile(r"^\s*((?:19|20)\d{2})\s*년?\s*$")


def _match_ci(code: str, tokens) -> bool:
    """대소문자 무관 substring 매칭(D44: DateOfIssue·YearOfIssue·소문자 변형 흡수). 앵커는 여전히 대소문자 구분."""
    if not code:
        return False
    lc = code.lower()
    return any(tok.lower() in lc for tok in tokens)


def _parse_issue_date(t: str):
    """셀 값 → (year:int|None, date_str). 날짜형(2019-02-26·2014.04.07·2025년 3월) 또는 순수 연도(2025)."""
    if not t:
        return None, None
    m = _YEAR_ONLY.match(t)
    if m:
        return int(m.group(1)), m.group(1)
    m = _DATE_FULL.search(t)
    if m:
        s = m.group(0)
        return int(s[:4]), s
    return None, None


def _period_class(ctx: str, base_year: int) -> str:
    """ACONTEXT → 기간(구조상수 PFY/CFY, 계정명 아님). 당기말=CFY{y}, 전기=PFY. 루프6 기간 스코핑."""
    if not ctx:
        return "other"
    if "PFY" in ctx:
        return "prior"
    if f"CFY{base_year}" in ctx or "CFY" in ctx:
        return "current"
    return "other"


def _text(inner: str) -> str:
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", inner)).strip()


def _attr(attrs: str, key: str) -> str:
    m = re.search(rf'{key}\s*=\s*"([^"]*)"', attrs, re.I)
    return m.group(1) if m else ""


def _local(code: str) -> str:
    return code.split("_", 1)[1] if "_" in code else code


@dataclass
class BondLine:
    table_token: str            # 매칭된 앵커 토큰(어느 명세표인지)
    name: str                   # 태깅 안 된 서술(예: '제4회 무담보사채') — 인용용
    issue_date: Optional[str]   # YYYY-MM-DD (IssueDate* 셀)
    issue_year: Optional[int]
    is_current_issue: bool      # 발행일이 base_year
    amounts: dict               # {concept_local: value_won}  (첫 셀 우선 — 하위호환)
    contexts: dict              # {concept_local: ACONTEXT}
    unit: Optional[str]
    unit_mult: Optional[int]
    raw_text: str
    tr_span: tuple
    # 루프6 추가(기본값 → 이전 loop 그래더의 BondLine 생성 하위호환).
    table_group: int = -1       # 물리 <TABLE> 인덱스(스코핑 — 표 간 혼재 오염 차단). -1=표 밖.
    cells: list = field(default_factory=list)  # [{code,context,value_won,period}] 전 숫자셀(전치·중복 보존)

    def as_dict(self):
        d = asdict(self)
        d["tr_span"] = list(self.tr_span)
        return d


def _segments(notes_raw: str):
    titles = [(m.start(), _text(m.group(1))) for m in _TITLE_RE.finditer(notes_raw)]
    segs = []
    for i, (s, lab) in enumerate(titles):
        e = titles[i + 1][0] if i + 1 < len(titles) else len(notes_raw)
        ustr, umult = detect_unit(notes_raw[s:e])
        segs.append((s, e, ustr, umult))
    return segs


def _unit_at(segs, pos):
    cur = (None, None)
    for s, e, ustr, umult in segs:
        if s <= pos < e:
            return ustr, umult
        if s <= pos:
            cur = (ustr, umult)
    return cur


def harvest_bond_lines(notes_raw: str, base_year: int, anchor_tokens: list, issue_date_tokens: list):
    """연결주석 raw → (lines: list[BondLine], audit: dict).

    anchor_tokens: 명세표 셀을 식별하는 ACODE 부분문자열(RULES 선언). 이 토큰을 가진 셀이 있는 <TR> 만 수확.
    issue_date_tokens: 발행일 셀을 식별하는 ACODE 부분문자열(예: 'IssueDate').
    """
    segs = _segments(notes_raw)
    table_starts = [tm.start() for tm in _TABLE_RE.finditer(notes_raw)]   # 물리 표 경계(루프6 스코핑)
    lines: list[BondLine] = []
    tr_with_anchor = 0
    anchor_tgs: set = set()          # 앵커를 가진 물리표(루프7 전치표 발행일 2차수확 스코프)
    tg_unit: dict = {}               # table_group → (ustr, umult) — 합성 발행일 라인이 같은 그룹에 붙도록
    for trm in _TR_RE.finditer(notes_raw):
        inner = trm.group(1)
        cells = list(_CELL_RE.finditer(inner))
        acodes = [_attr(c.group(2), "ACODE") for c in cells]
        if not any(tok in ac for ac in acodes if ac for tok in anchor_tokens):
            continue
        tr_with_anchor += 1
        ustr, umult = _unit_at(segs, trm.start())
        table_group = bisect.bisect_right(table_starts, trm.start()) - 1   # 이 TR 이 속한 물리 표
        anchor_tgs.add(table_group)
        tg_unit.setdefault(table_group, (ustr, umult))
        name_bits, issue_date = [], None
        amounts, contexts, cell_list = {}, {}, []
        matched_token = next((tok for ac in acodes if ac for tok in anchor_tokens if tok in ac), "")
        for c in cells:
            ac = _attr(c.group(2), "ACODE")
            ctx = _attr(c.group(2), "ACONTEXT")
            t = _text(c.group(3))
            if not t:
                continue
            if _match_ci(ac, issue_date_tokens):        # 발행일 계열(대소문자 무관, D44)
                yr, ds = _parse_issue_date(t)
                if yr is not None:                       # 값이 날짜/연도로 파싱될 때만 발행일로 취급(값 게이트)
                    if issue_date is None or yr == base_year:
                        issue_date = ds                  # BondLine 대표값(당기 우선)
                    cell_list.append({"code": _local(ac), "context": ctx, "value_won": None,
                                      "period": _period_class(ctx, base_year),
                                      "is_issue_date": True, "issue_year": yr, "issue_date": ds})
                    continue
                # 값이 날짜 아님(발행'액' 등) → 금액 파싱으로 폴백(셀 드롭 방지, [[codes-from-observation]])
            v = parse_amount(t)
            if v is not None and _NUM_RE.search(t) and not _DATE_FULL.search(t):
                if umult is not None:
                    key = _local(ac) if ac else f"_td{len(amounts)}"
                    amounts.setdefault(key, int(v * umult))       # 첫 셀 우선(하위호환)
                    contexts.setdefault(key, ctx)
                    cell_list.append({"code": _local(ac) if ac else "", "context": ctx,
                                      "value_won": int(v * umult),
                                      "period": _period_class(ctx, base_year)})  # 전 셀 보존(전치·중복)
            elif not ac:
                name_bits.append(t)                     # 태깅 안 된 서술
        iy = int(issue_date[:4]) if issue_date else None
        lines.append(BondLine(
            table_token=matched_token, table_group=table_group, name=" ".join(name_bits)[:80],
            issue_date=issue_date, issue_year=iy,
            is_current_issue=(iy == base_year),
            amounts=amounts, contexts=contexts, cells=cell_list, unit=ustr, unit_mult=umult,
            raw_text=_text(inner)[:200], tr_span=trm.span()))

    # ── 2차 수확(루프7 D44): 전치표 대응. 앵커를 가진 물리표 안의 '발행일 전용 행'(앵커 토큰이 없는 TR)에 있는
    #    발행일 셀도 그 물리표에 귀속시킨다. is_issue_date 셀만 추가 → 금액 완독(recon/perbond)엔 영향 0(값 게이트).
    #    앵커 물리표로만 스코프하므로 타 표 오염 없음. 같은 (table_group,unit) 그룹에 붙도록 앵커 unit 을 재사용. ──
    extra: dict = defaultdict(list)
    for trm in _TR_RE.finditer(notes_raw):
        tg = bisect.bisect_right(table_starts, trm.start()) - 1
        if tg not in anchor_tgs:
            continue
        cells = list(_CELL_RE.finditer(trm.group(1)))
        acodes = [_attr(c.group(2), "ACODE") for c in cells]
        if any(tok in ac for ac in acodes if ac for tok in anchor_tokens):
            continue                    # 앵커 TR — 발행일은 1차에서 이미 수확
        for c in cells:
            ac = _attr(c.group(2), "ACODE")
            if not _match_ci(ac, issue_date_tokens):
                continue
            yr, ds = _parse_issue_date(_text(c.group(3)))
            if yr is None:
                continue
            ctx = _attr(c.group(2), "ACONTEXT")
            extra[tg].append({"code": _local(ac), "context": ctx, "value_won": None,
                              "period": _period_class(ctx, base_year),
                              "is_issue_date": True, "issue_year": yr, "issue_date": ds})
    for tg, dcells in extra.items():
        ustr, umult = tg_unit.get(tg, (None, None))
        cur = next((d for d in dcells if d["issue_year"] == base_year), None)
        iy = cur["issue_year"] if cur else None
        lines.append(BondLine(
            table_token="", table_group=tg, name="",
            issue_date=(cur or dcells[0])["issue_date"], issue_year=iy,
            is_current_issue=(iy == base_year),
            amounts={}, contexts={}, cells=dcells, unit=ustr, unit_mult=umult,
            raw_text="", tr_span=(0, 0)))

    audit = {
        "tr_with_anchor": tr_with_anchor,
        "lines": len(lines),
        "lines_with_issue_date": sum(1 for ln in lines if ln.issue_date),
        "lines_current_issue": sum(1 for ln in lines if ln.is_current_issue),
        "lines_with_amount": sum(1 for ln in lines if ln.amounts),
    }
    return lines, audit
