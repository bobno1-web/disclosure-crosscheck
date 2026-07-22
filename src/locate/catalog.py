"""locate/catalog — 물리 <TABLE> 카탈로그 + 잔차를 닫는 동축 후보 셀 추출. **LLM 0**(결정론·계정명 0).

두 역할(둘 다 코드만):
  1) physical_tables/enclosing_table/table_context_text : 연결주석을 물리 <TABLE> 로 쪼개 메타데이터화하고, LLM 에
     보낼 **표 한 장** 텍스트를 만든다(문서 전체 금지 — efficient-resources). 개념코드·tr좌표는 안 보낸다(사람언어 표).
  2) residual_candidates : 판정 유보(잔차_미완독) 케이스에서, **스코프 내 미선언 동축 셀**(single/pair)이 잔차를
     원단위로 정확히 닫는 후보를 arithmetic 으로 찾는다. 이건 코드가 '후보를 준비'하는 것 — 채택은 fallback 이
     LLM 확인 + 등식 재계산으로 한다. 축 판정은 audit.code_on_axis(구조상수, D34) 로만(계정명 문자열 0).
"""
from __future__ import annotations

import re
from itertools import combinations

from src.closure.audit import code_on_axis, axis_family
from src.closure.engine import build_closure
from src.fetch._opendart.da_notes import detect_unit
from src.fetch._opendart.financials import parse_amount
from src.scope.scope import apply_scope, anchor_set

# 물리 <TABLE>…</TABLE> (<TABLE-GROUP> 은 제외 — 여는 태그 뒤 공백/> 만 허용).
_TABLE_RE = re.compile(r"<TABLE(?=[\s>])[^>]*>.*?</TABLE>", re.S | re.I)
_TITLE_RE = re.compile(r"<TITLE\b[^>]*>(.*?)</TITLE>", re.S | re.I)
_TR_RE = re.compile(r"<TR\b[^>]*>(.*?)</TR>", re.S | re.I)
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_NUM_RE = re.compile(r"\d")


def _text(inner: str) -> str:
    return _WS_RE.sub(" ", _TAG_RE.sub(" ", inner)).strip()


def _attr(attrs: str, key: str) -> str:
    m = re.search(rf'{key}\s*=\s*"([^"]*)"', attrs, re.I)
    return m.group(1) if m else ""


# ── 물리 표 카탈로그 (LLM 0) ─────────────────────────────────────────────────────
def physical_tables(notes_raw: str) -> list:
    """연결주석 raw → 물리 <TABLE> 리스트(메타데이터). LLM 에 넣기 위한 '표 목록' 준비.

    각 표: {table_id, char_span, title(직전 <TITLE>), n_rows, n_numeric, n_tagged, unit, unit_mult}.
    title 은 표 시작 이전의 가장 가까운 <TITLE>(제목은 사람에게 보여줄 표 라벨 — 판정 구동 아님).
    """
    titles = [(m.start(), _text(m.group(1))) for m in _TITLE_RE.finditer(notes_raw)]
    tables = []
    for i, m in enumerate(_TABLE_RE.finditer(notes_raw)):
        s, e = m.span()
        body = m.group(0)
        title = ""
        for ts, lab in titles:              # 표 시작 직전의 가장 가까운 제목
            if ts <= s and lab:
                title = lab
            elif ts > s:
                break
        n_rows = n_num = n_tag = 0
        for trm in _TR_RE.finditer(body):
            for cm in _CELL_RE.finditer(trm.group(1)):
                tag, attrs, inner = cm.group(1).upper(), cm.group(2), cm.group(3)
                txt = _text(inner)
                if parse_amount(txt) is not None and _NUM_RE.search(txt):
                    n_num += 1
                    if tag == "TE" and _attr(attrs, "ACODE"):
                        n_tag += 1
            n_rows += 1
        ustr, umult = detect_unit(body)
        tables.append({"table_id": i, "char_span": (s, e), "title": title,
                       "n_rows": n_rows, "n_numeric": n_num, "n_tagged": n_tag,
                       "unit": ustr, "unit_mult": umult})
    return tables


def enclosing_table(tables: list, tr_span) -> dict | None:
    """tr_span(원문 위치)을 감싸는 물리 표. 셀 → 표 매핑(원문보기·표 단위 컨텍스트용)."""
    if not tr_span:
        return None
    s = tr_span[0]
    for t in tables:
        cs, ce = t["char_span"]
        if cs <= s < ce:
            return t
    return None


def table_context_text(notes_raw: str, table: dict, max_rows: int = 40, max_chars: int = 6000) -> str:
    """물리 표 → LLM 에 보낼 **사람언어 표 텍스트**(표 한 장, 개념코드·tr좌표 제외).

    행별로 셀 텍스트를 ' | ' 로 이어 재구성한다. 길면 잘라 max_chars 이내(문서 전체 금지 — efficient-resources).
    """
    s, e = table["char_span"]
    body = notes_raw[s:e]
    lines = []
    if table.get("title"):
        lines.append(f"[표 제목] {table['title']}")
    if table.get("unit"):
        lines.append(f"[표시단위] {table['unit']}")
    for trm in _TR_RE.finditer(body):
        cells = [_text(cm.group(3)) for cm in _CELL_RE.finditer(trm.group(1))]
        row = " | ".join(c for c in cells if c != "")
        if row.strip():
            lines.append(row)
        if len(lines) >= max_rows:
            lines.append("… (이하 생략)")
            break
    out = "\n".join(lines)
    return out[:max_chars]


def row_text(notes_raw: str, tr_span) -> str:
    """후보 셀이 속한 <TR> 행 전체를 사람언어로 재구성(' | '). LLM 이 행 라벨을 보고 판단하게 한다."""
    if not tr_span:
        return ""
    s, e = tr_span
    seg = notes_raw[s:e]
    cells = [_text(cm.group(3)) for cm in _CELL_RE.finditer(seg)]
    return " | ".join(c for c in cells if c != "")


def verify_raw_text(notes_raw: str, tr_span, raw_text: str) -> bool:
    """후보 셀의 raw_text 가 원문(tr_span 위치)에 실제로 있는지 재대조(LLM 지어내기 차단, D60 게이트 ①).

    tr_span 구간의 텍스트를 정리해 raw_text 가 그 안에 나타나면 통과. 위치/값이 원문과 어긋나면 폐기.
    """
    if not tr_span or raw_text is None:
        return False
    s, e = tr_span
    seg = _text(notes_raw[s:e])
    return raw_text in seg


# ── 잔차를 닫는 동축 후보 셀 (LLM 0 — arithmetic 후보 준비) ────────────────────────
def _reselect_pool(facts, item):
    """엔진(build_closure)과 동일하게 대상 주석 선택 + 하위 스코핑 → 스코프 pool(Fact 리스트).

    엔진 소스를 재구현하지 않고 그 규약을 그대로 따른다(잔액 개념코드 최다 주석 → apply_scope).
    """
    closure = item.get("closure", {})
    bal = set(closure.get("opening", [])) | set(closure.get("closing", []))
    usable = [f for f in facts if f.value_won is not None]
    from collections import Counter
    note_counts = Counter(f.note_title for f in usable if f.concept_code in bal)
    if not note_counts:
        return [], None
    note = note_counts.most_common(1)[0][0]
    note_pool = [f for f in usable if f.note_title == note]
    pool, _info = apply_scope(note_pool, item)
    return pool, note


def _declared_codes(item):
    c = item.get("closure", {})
    codes = set(c.get("opening", [])) | set(c.get("closing", []))
    for grp in ("increases", "decreases", "adjustments"):
        for e in c.get(grp, []):
            codes |= set(e.get("codes", []))
    return codes


def residual_candidates(facts, item, proof, tables=None, notes_raw=None) -> list:
    """잔차_미완독 케이스에서 잔차를 정확히 닫는 **스코프 내 미선언 동축** 후보 셀(single/pair).

    반환 후보 dict: {kind, facts:[Fact], contributions:[int], codes, on_axis, table_id, table_title, sig}.
      - contributions = 각 셀을 넣을 때의 기여(부호 포함). Σcontributions == −residual (넣으면 등식 0 닫힘).
      - on_axis = 모든 셀이 axis_family(D34 구조 감사) 축인가. 코드 게이트 ③ 의 사전신호(최종 확인은 fallback).
    LLM 이 아니라 코드가 준비하는 '후보'다 — 채택은 fallback 이 LLM 확인 + 등식 재계산으로 한다.
    """
    residual = proof.get("residual_won")
    if residual in (None, 0) or not proof.get("opening") or not proof.get("closing"):
        return []
    pool, _note = _reselect_pool(facts, item)
    declared = _declared_codes(item)
    bal = set(item.get("closure", {}).get("opening", [])) | set(item.get("closure", {}).get("closing", []))
    fams = axis_family(item)
    # 후보 = 스코프 내 당기(flow) 셀 중 미선언·비잔액 개념코드. 같은 개념코드는 min-dim·|값| 최대 1개(합계행 규약).
    agg = {}
    for f in pool:
        if f.period_role != "flow":
            continue
        if f.concept_code in declared or f.concept_code in bal:
            continue
        if not f.value_won:
            continue
        prev = agg.get(f.concept_code)
        if prev is None or (f.dim_depth, -abs(f.value_won)) < (prev.dim_depth, -abs(prev.value_won)):
            agg[f.concept_code] = f
    cands_facts = list(agg.values())
    need = -residual                         # 넣어야 할 총 기여(등식 0)
    out = []

    def _contrib_for(f):
        """|값|==|need 성분| 일 때 부호를 need 방향으로 맞춘 기여(magnitude 는 셀 값)."""
        return f.value_won

    # single: |값| == |residual| 이면 부호를 need 로 맞춰 넣는다(contribution = need).
    for f in cands_facts:
        if abs(f.value_won) == abs(need) and need != 0:
            out.append(_pack("single", [f], [need], fams, tables))
    # pair: 두 셀의 부호조합 합이 need.
    for f1, f2 in combinations(cands_facts, 2):
        for s1 in (1, -1):
            for s2 in (1, -1):
                if s1 * f1.value_won + s2 * f2.value_won == need:
                    out.append(_pack("pair", [f1, f2], [s1 * f1.value_won, s2 * f2.value_won], fams, tables))
                    break
            else:
                continue
            break
    # 랭킹: single 먼저, on_axis 먼저(정밀). 중복 sig 제거.
    seen, ranked = set(), []
    for c in sorted(out, key=lambda c: (c["kind"] != "single", not c["on_axis"])):
        if c["sig"] in seen:
            continue
        seen.add(c["sig"])
        ranked.append(c)
    return ranked


def _pack(kind, facts_, contribs, fams, tables):
    codes = [f.concept_code for f in facts_]
    on_axis = all(code_on_axis(c, fams) for c in codes) if fams else False
    tid = None
    ttl = None
    if tables:
        t = enclosing_table(tables, facts_[0].tr_span)
        if t:
            tid, ttl = t["table_id"], t["title"]
    return {"kind": kind, "facts": facts_, "contributions": contribs, "codes": codes,
            "on_axis": on_axis, "table_id": tid, "table_title": ttl,
            "sig": "|".join(sorted(codes)) + f"@{tuple(facts_[0].tr_span)}"}
