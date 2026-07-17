"""closure/horizontal — 수평 completeness(D38): 사채 잔액 분해가 총액과 닫히는가. LLM 0. 계정명 문자열 0(ACODE 로만).

roll-forward(수직)와 짝이 되는 완독 증명. 명세표 사채 총액(명목=whole)이 그 분해 성분(유동·비유동·할인=parts)의
합과 맞으면 '이 사채 표를 다 읽었다'가 서고, 그때만 '현금흐름엔 있는 당기 발행이 명세엔 없다'를 발화할 수 있다.

정밀도 우선(D39·D42: 명세표 태깅은 희소·전치·혼재·통화기간 섞임):
  - **물리 <TABLE> · 당기 · 단위** 스코프 안에서만 닫힘을 본다(루프6 D42). 표·기간·통화가 섞이면 Σ가 오염돼
    가짜 닫힘이 난다 — 한국전력 348조 유형. 그래서 (table_group, unit) 로 나누고 전기(PFY) 셀은 버린다.
  - 성분(part)이 2개 미만이거나 whole 이 없으면 완독으로 안 본다(사소한 항등식 배제).
  - 어느 스코프도 안 닫히면 unreadable(완독 실패) → 상위 판정은 판정 유보만.
  - 당기 발행 = 그 '닫힌 스코프' 안에 발행일이 base_year 로 시작하는 line 이 있는가(발행일 태깅 필요, 희소).

★ 총계셀 분리(루프9 D48 — 루프8 오진 정정): 명세표에서 개별사채의 명목과 grand-total 명목은 **같은 개념코드**
  (BondsIssuedNominalValue 등)로 태깅된다. 그래서 명목 셀을 dim 무관 한 리스트로 합치면 Σ가 총계를 이중계상해
  perbond(개별합 완독) 검정이 깨지고 개별 열거 표가 recon 으로 오분류된다(루프8 census '1/68' 아티팩트).
  정본 분리 신호는 **멤버축 깊이**(ACONTEXT 의 `...Member` 개수 = dim_depth): 개별사채는 사채축 멤버를 달고
  깊고(dim>min), grand-total·소계는 min dim 에 있다(엔진 `_select_total` 의 min-dim 합계행 규약과 동일).
  → perbond = members(dim>min, ≠0)의 합 == grand(max at min-dim), members≥2. recon = 분해성분합 == grand.
  멤버축 신호는 ACODE/ACONTEXT 구조만 쓴다(계정명 0). 카테고리 소계뿐인 표(발행일 무태깅)는 has_perbond_
  dated_closed 게이트(D45)에서 걸러져 '당기 부재' 발화를 못 한다 — 발화는 발행일 있는 개별 열거만.

역할(line/total)은 RULES horizontal.line_codes/total_codes 로 선언(관측 근거). 한 셀이 둘 다 매칭하면 line 우선
(예: NotionalAmountCurrentPortionOfBonds = 명목(whole)이지 성분 아님).
"""
from __future__ import annotations

from collections import defaultdict


def _match(code: str, code_list) -> bool:
    return bool(code) and any(t in code for t in code_list)


def _exact(code: str, code_list) -> bool:
    """개념코드가 정본(canonical) 명목코드와 '정확히' 일치(부분문자열 아님).

    perbond(개별 열거) 자격 판정용(D48/루프9). grand/recon 은 _match(substring) 로 넉넉히 잡지만, **개별사채 멤버**는
    표준 명목개념(ifrs-full_BondsIssuedNominalValue 등, RULES line_codes)로 태깅된 것만 인정한다. 카테고리 롤업표
    (한국전력 DisclosureOfLocalDebtSecuritiesTable)의 멤버는 `BondsIssuedNominalValueLocalDebtSecurities…` 같은
    표-파생 확장코드라 정본과 정확히 일치하지 않는다 → 개별사채로 세지 않아 '당기 부재' 오탐을 막는다(카테고리
    소계 3개를 개별 열거로 위장 금지, [[precision-over-recall]]). 구조상수(표준 XBRL 개념코드)만 씀 — 계정명 0."""
    return bool(code) and code in code_list


def _group_current_cells(lines):
    """(table_group, unit_mult) 로 그룹. 당기(비-PFY) 숫자셀만 모은다(기간 스코핑, D42)."""
    groups = defaultdict(lambda: {"cells": [], "lines": []})
    for ln in lines:
        umult = abs(ln.unit_mult) if ln.unit_mult else 1
        g = groups[(ln.table_group, umult)]
        g["lines"].append(ln)
        for c in getattr(ln, "cells", []):
            if c.get("period") == "prior":        # 전기 배제
                continue
            g["cells"].append(c)
    return groups


def build_horizontal_closure(lines, item: dict, base_year: int) -> dict:
    """bond_schedule lines + RULES item → 수평 ClosureProof(dict).

    closed=True ⇔ 어떤 (물리표, 단위) 스코프에서 max|명목(line)| == Σ|분해성분(total, ≥2코드)| (허용오차 내).
    """
    h = item.get("horizontal", {})
    line_codes = h.get("line_codes", [])
    total_codes = h.get("total_codes", [])

    groups = _group_current_cells(lines)
    closed_groups, tried = [], []
    for (tg, umult), g in groups.items():
        # 역할 배정: line 우선(명목), 아니면 total(분해성분). 한 셀은 한 역할만. 발행일셀(is_issue_date)은 금액 아님 → 별도.
        # 명목(line) 셀은 (dim_depth, |값|) 로 보존 — 총계(min dim)와 개별사채(dim>min)를 분리하기 위함(D48).
        line_cells: list = []            # [(dim_depth, abs_value)]
        total_by_code: dict = {}
        cell_years: list = []            # 발행일셀에서 관측한 연도(전치 무관 — 물리표 전 셀, 루프7 D44)
        current_cites: list = []
        for c in g["cells"]:
            if c.get("is_issue_date"):
                yr = c.get("issue_year")
                if yr is not None:
                    cell_years.append(yr)
                    if yr == base_year:
                        current_cites.append({"code": c.get("code"), "issue_date": c.get("issue_date"),
                                              "context": c.get("context")})
                continue
            code, v = c.get("code", ""), c.get("value_won")
            if v is None:
                continue
            if _match(code, line_codes):
                dim = (c.get("context") or "").count("Member")   # 멤버축 깊이(구조상수, 계정명 아님)
                line_cells.append((dim, abs(v), _exact(code, line_codes)))   # canonical=정본 명목개념 정확일치
            elif _match(code, total_codes):
                key = next((t for t in total_codes if t in code), code)
                if abs(v) > abs(total_by_code.get(key, 0)):
                    total_by_code[key] = v          # 성분코드별 최대셀 1개(소계 중복 배제)
        # 발행일 연도: 셀 관측 우선(실데이터·전치 견고), 없으면 BondLine 레벨(fixture·행당1사채) 폴백.
        if cell_years:
            issue_years = cell_years
        else:
            issue_years = [ln.issue_year for ln in g["lines"] if getattr(ln, "issue_year", None) is not None]
            current_cites = [{"name": ln.name, "issue_date": ln.issue_date, "raw_text": ln.raw_text}
                             for ln in g["lines"] if getattr(ln, "is_current_issue", False)]
        # parts = 분해성분(distinct total code)의 합 — robust(소계중복 없음). 성분 ≥2 코드 요구.
        parts = sum(abs(v) for v in total_by_code.values())
        n_parts = len(total_by_code)
        tol = umult
        # ── 총계셀 분리(D48): grand-total 은 min dim_depth 명목셀, 개별사채는 dim>min 명목셀 ──
        #   grand/recon 은 substring(_match) 로 넉넉히. 개별사채 멤버는 정본코드 정확일치(canonical)만 — 카테고리
        #   롤업표(파생 확장코드)의 소계를 개별사채로 오인해 '당기 부재' 오탐하는 것을 막는다(루프9 KEPCO).
        max_line = max((v for _, v, _c in line_cells), default=0)
        sum_line = sum(v for _, v, _c in line_cells)
        if line_cells:
            min_dim = min(d for d, _, _c in line_cells)
            member_vals = [v for d, v, canon in line_cells if d > min_dim and v != 0 and canon]  # 개별사채(정본·깊음)
            aggr_vals = [v for d, v, _c in line_cells if d == min_dim]           # 총계/소계(min dim)
            grand = max(aggr_vals) if aggr_vals else max_line                    # grand-total = min-dim 최대
        else:
            min_dim, member_vals, grand = None, [], 0
        sum_members = sum(member_vals)
        # 명세표는 두 물리형태로 나타난다(loop6·loop9 실측):
        #   (recon) 명목 grand-total 이 분해성분 합과 닫힘 → parts == grand (SK·현대건설의 총계분해).
        #   (perbond) 개별사채(멤버) 명목이 grand-total 로 닫힘 → Σ|members| == grand (신세계·이마트·코오롱…).
        recon = parts > 0 and n_parts >= 2 and grand > 0 and abs(parts - grand) <= tol
        perbond = len(member_vals) >= 2 and grand > 0 and abs(sum_members - grand) <= tol
        closed = recon or perbond
        mode = "perbond" if perbond else ("recon" if recon else None)   # perbond 우선(개별 열거=더 강한 완독)
        modes = [m for m, ok in (("perbond", perbond), ("recon", recon)) if ok]
        residual = (sum_members - grand) if perbond else ((parts - grand) if recon else (parts - grand))
        current_here = any(y == base_year for y in issue_years)
        rec = {"table_group": tg, "unit_mult": umult, "parts_won": parts, "n_part_codes": n_parts,
               "max_line_won": max_line, "sum_line_won": sum_line, "n_line_cells": len(line_cells),
               "min_dim": min_dim, "n_members": len(member_vals), "sum_members_won": sum_members,
               "grand_total_won": grand, "is_perbond": perbond, "is_recon": recon,
               "residual_won": residual, "tolerance_won": tol, "closed": closed, "mode": mode, "modes": modes,
               "n_lines": len(g["lines"]),
               "n_issue_dated": len(issue_years),          # 발행일 관측 수(셀 우선)
               "current_issue_here": current_here,          # 이 그룹에 당기(base_year) 발행일 존재
               "part_codes": sorted(total_by_code.keys()),
               "current_issue_lines": current_cites}
        tried.append(rec)
        if closed:
            closed_groups.append(rec)

    any_closed = bool(closed_groups)
    # 발화 자격(핵심출력)은 '개별 사채를 발행일과 함께 열거한' 닫힌 표만(has_dated_closed).
    #   ★ D45(D43 확장): '당기 발행 부재'(개별 단일출처)는 그 닫힌 표가 **perbond(개별합 완독)**일 때만 낼 수 있다.
    #     recon(총계분해)은 잔액이 분해됨을 증명할 뿐 개별 사채를 다 열거했음을 증명하지 않는다 → 부재 발화 불가(유보).
    #   '당기 발행 존재'(정상)는 recon/perbond 무관(발행일이 실재하면 존재는 직접 관측 — 부재 주장 아님).
    dated_closed = [gr for gr in closed_groups if gr["n_issue_dated"] >= 1]
    current_present = any(gr["current_issue_here"] for gr in dated_closed)
    perbond_dated = any(gr["is_perbond"] and gr["n_issue_dated"] >= 1 for gr in closed_groups)
    return {
        "item_id": item["id"], "kind": "horizontal", "base_year": base_year,
        "closed": any_closed,
        "closed_groups": closed_groups, "groups_tried": tried,
        "n_lines_total": len(lines),
        "closed_modes": sorted({m for gr in closed_groups for m in gr["modes"]}),
        "has_dated_closed": bool(dated_closed),          # 발행일 태깅된 닫힌 표 존재(발화 전제, D43)
        "has_perbond_dated_closed": perbond_dated,       # 개별 열거(perbond) 완독 + 발행일 → 부재 발화 자격(D45)
        "current_issue_present": current_present,
        "current_issue_lines": [c for gr in dated_closed for c in gr["current_issue_lines"]],
        "reason": (None if any_closed else
                   "어떤 (물리표,단위) 스코프도 max|명목|==Σ|분해성분| 안 닫힘(태깅 희소/전치/혼재) "
                   "→ 완독 실패, 판정 유보."),
    }
