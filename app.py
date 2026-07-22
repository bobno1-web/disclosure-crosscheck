"""app.py — disclosure-crosscheck 웹 실행기 (LOOP 15, 표현 계층 + LLM 탐색 폴백 통합).

이 파일은 **판정하지 않는다.** 검증된 판정 엔진(src/closure·crosscheck + src/report)과 탐색 폴백(src/locate)을
호출·재사용만 한다. LLM 호출은 app.py 에 없다(pre-commit [1] 봉인) — 폴백의 LLM 은 src/locate/classify 안에 산다.

루프15 두 축:
  (A) LLM 탐색 폴백 — 코드가 못 찾아 '판정 유보'된 케이스를 표 단위로 뒤져 후보를 찾고(LLM), 코드가 원문대조·등식·
      축으로 재확인해 승격(D60). 화면엔 승격 근거(LLM 이 찾은 표 + 원문 + 닫힘 증명)를 함께 낸다.
  (B) UI 사람언어 재설계(D61) — 단일 회사·억원·연결 기준. 항목 카드(이동표 등식 요약·대사표·판정 배지·출처별 원문
      하이라이트). 개념코드·tr좌표는 '기술 정보' 토글로 기본 숨김.

불변(루프13·14 승계): 판정 엔진 코드 수정 0. 화면 판정 == 엔진 raw. 키는 메모리만(파일·로그 저장 0). 캐시 우선.
run_query/process/split_queries 는 하위호환(그레이더)용으로 유지하고, 새 단일 회사 UI 는 analyze_full 을 쓴다.
"""
from __future__ import annotations

import json
import os
import re
import socket
import sys
import threading
import webbrowser
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.report import render as R                                    # noqa: E402

_LIVE = {}


def _live_engine():
    """라이브·오프라인 측정에 필요한 엔진 심볼을 지연 로드해 캐시한다(엔진 호출만, 재정의 0)."""
    if _LIVE:
        return _LIVE
    from src.cells.bonds import harvest_bond_lines
    from src.cells.harvest import harvest_facts
    from src.closure.engine import build_closure
    from src.closure.horizontal import build_horizontal_closure
    from src.closure.rules import horizontal_items, load_rules, vertical_items
    from src.crosscheck.judge import _lookup, judge, judge_bond_schedule
    from src.fetch.notes import (
        StopConditionError, fetch_consolidated_notes, fetch_financial_rows, make_client,
    )
    from src.fetch._opendart import corp_codes as cc
    _LIVE.update(
        harvest_bond_lines=harvest_bond_lines, harvest_facts=harvest_facts,
        build_closure=build_closure, build_horizontal_closure=build_horizontal_closure,
        judge=judge, judge_bond_schedule=judge_bond_schedule, _lookup=_lookup,
        fetch_consolidated_notes=fetch_consolidated_notes, fetch_financial_rows=fetch_financial_rows,
        make_client=make_client, StopConditionError=StopConditionError, cc=cc,
    )
    rules = load_rules()
    vitems = {it["id"]: it for it in vertical_items(rules)}
    _LIVE["six_items"] = [vitems[i] for i in SIX_IDS]
    _LIVE["vitems"] = vitems
    _LIVE["bond_item"] = horizontal_items(rules)[0]
    return _LIVE


OLD_IDS = ["ppe", "borrowings", "lease"]
NEW_IDS = ["intangible", "provisions", "investment_property"]
SIX_IDS = OLD_IDS + NEW_IDS
AXIS_ORDER = SIX_IDS + ["bond_schedule"]

# 판정 라벨 4종 → CSS 클래스.
LABEL_CLASS = {"정상": "ok", "단일출처 사실": "single", "금액 불일치": "mismatch", "판정 유보": "hold"}

# item_id → 사람용 표시 라벨(설명용 — 판정·매칭 구동 아님, 엔진은 개념코드로만. index.html 주석 참조).
# 루프17(§7): 괄호 내부항목명(재무활동부채·사용권자산 등 내부 용어)을 제거해 사람 말로만 둔다.
ITEM_LABELS = {
    "ppe": "유형자산", "borrowings": "차입금·사채", "lease": "리스",
    "intangible": "무형자산", "provisions": "충당부채", "investment_property": "투자부동산",
    "bond_schedule": "사채 명세",
}

# 근거 주석·재무제표 출처의 사람용 라벨(카드 제목 옆 "근거 주석" 등에 붙임 — §7).
SOURCE_LABEL = {
    "note": "주석 이동표", "bs": "재무상태표 (연결)", "cf": "현금흐름표 (연결)",
    "bond_note": "주석 사채명세", "prospectus": "DART 발행 공시",
}

# ── 화면 계정 묶기(루프19 §2 — 표현·집계 레이어만. 엔진은 borrowings·bond_schedule 를 각각 판정, raw 불변) ──
# 차입금·사채 = 두 검증축(재무활동부채 변동 + 사채명세)을 한 계정으로 묶어 화면을 6개 계정으로 센다.
# flat cards(7개)는 그대로 유지(그레이더 하위호환)하고, 이건 렌더·6계정 요약을 위한 파생 구조다.
ACCOUNT_GROUPS = [
    ("ppe", ["ppe"]),
    ("borrowings_bond", ["borrowings", "bond_schedule"]),
    ("lease", ["lease"]),
    ("intangible", ["intangible"]),
    ("provisions", ["provisions"]),
    ("investment_property", ["investment_property"]),
]
ACCOUNT_LABELS = {
    "ppe": "유형자산", "borrowings_bond": "차입금·사채", "lease": "리스",
    "intangible": "무형자산", "provisions": "충당부채", "investment_property": "투자부동산",
}
# 묶음 계정 하위 검증축의 사람용 라벨(하위 박스 제목 — 표시용, 판정 아님).
SUBAXIS_LABELS = {"borrowings": "재무활동부채 변동 기준", "bond_schedule": "사채 명세 기준"}
FIRE_LABELS = ("금액 불일치", "단일출처 사실")   # 이상 신호(발화) 라벨 2종

CACHE_JSON = PROJECT_ROOT / "out" / "loop11_judgments.json"
LOCATE_CACHE = PROJECT_ROOT / "out" / "loop15_locate_cache.json"
BOND_EVIDENCE_JSON = PROJECT_ROOT / "out" / "loop16_bond_evidence.json"   # 증권신고서 외부근거(loop16)
UNIVERSE_FILES = [
    PROJECT_ROOT / "harness" / "loop0_universe.json",
    PROJECT_ROOT / "harness" / "loop4_universe.json",
    PROJECT_ROOT / "harness" / "loop8_universe.json",
    PROJECT_ROOT / "harness" / "loop9_gap_universe.json",
]


# ── 카탈로그 ────────────────────────────────────────────────────────────────────────
def _norm(s: str) -> str:
    return re.sub(r"\s+", "", (s or "")).casefold()


def load_catalog() -> dict:
    by_name, by_stock = {}, {}
    for uf in UNIVERSE_FILES:
        if not uf.exists():
            continue
        for c in json.loads(uf.read_text(encoding="utf-8")).get("companies", []):
            rec = {"name": c.get("name"), "corp_code": c.get("corp_code"),
                   "stock_code": c.get("stock_code"), "tier": c.get("tier"), "sector": c.get("sector")}
            if rec["name"]:
                by_name.setdefault(_norm(rec["name"]), rec)
            if rec["stock_code"]:
                by_stock.setdefault(rec["stock_code"].strip(), rec)
    precomputed, status = {}, {}
    if CACHE_JSON.exists():
        d = json.loads(CACHE_JSON.read_text(encoding="utf-8"))
        for r in d.get("new_measured", []):
            nm = r.get("company")
            if not nm:
                continue
            status[nm] = {"status": r.get("status"), "err": r.get("err")}
            if r.get("status") == "measured":
                precomputed[nm] = {"views": r.get("views", []), "tier": r.get("tier")}
    bond_evidence = {}       # 증권신고서 외부근거(corp_code → evidence), 키 없이 오프라인 재현(loop16)
    if BOND_EVIDENCE_JSON.exists():
        bond_evidence = json.loads(BOND_EVIDENCE_JSON.read_text(encoding="utf-8"))
    return {"by_name": by_name, "by_stock": by_stock, "precomputed": precomputed,
            "status": status, "bond_evidence": bond_evidence}


def resolve_local(query: str, catalog: dict):
    q = (query or "").strip()
    if not q:
        return None, "빈 입력"
    if re.fullmatch(r"\d{6}", q):
        rec = catalog["by_stock"].get(q)
        return (rec, None) if rec else (None, f"종목코드 {q} 가 로컬 디렉터리에 없음")
    rec = catalog["by_name"].get(_norm(q))
    return (rec, None) if rec else (None, f"'{q}' 가 로컬 디렉터리에 없음")


# ── 라이브 측정(엔진 호출만 — grade_loop11.measure 와 동일한 순서) ─────────────────
def _bs_line(eng, rows, item):
    e = next((x for x in item.get("crosscheck", [])
              if x.get("view") == "BS" and x.get("pairs_with") == "closing"), None)
    return eng["_lookup"](rows, e) if e else None


def measure_live(name: str, corp_code: str, key: str) -> dict:
    eng = _live_engine()
    client = eng["make_client"](key)
    meta, notes = eng["fetch_consolidated_notes"](client, corp_code)
    if not notes:
        return {"status": "empty", "err": "연결주석 미검출(별도만/스텁)"}
    facts, _ = eng["harvest_facts"](notes, meta["base_year"])
    if not facts:
        return {"status": "empty", "err": "주석 셀 수확 0"}
    rows = eng["fetch_financial_rows"](client, corp_code, meta["base_year"])
    by = meta["base_year"]
    allcodes = {f.concept_code for f in facts}
    views = []
    for it in eng["six_items"]:
        p = eng["build_closure"](facts, it, by)
        v = eng["judge"](p, it, rows, allcodes)
        views.append(R.build_vertical_view(p, v, _bs_line(eng, rows, it)))
    bi = eng["bond_item"]
    try:
        lines, _ = eng["harvest_bond_lines"](notes, by, bi["schedule_anchor_tokens"], bi["issue_date_tokens"])
        hp = eng["build_horizontal_closure"](lines, bi, by)
        hv = eng["judge_bond_schedule"](hp, bi, rows)
        views.append(R.build_horizontal_view(hp, hv))
    except Exception as e:  # noqa: BLE001
        views.append({"item_id": "bond_schedule", "kind": "horizontal", "label": "판정 유보",
                      "reason": f"사채명세 수확 실패: {str(e)[:60]}", "closed": False})
    return {"status": "measured", "views": views, "base_year": by}


def resolve_live_corp(query: str, key: str):
    eng = _live_engine()
    client = eng["make_client"](key)
    records = eng["cc"].parse_corp_codes(client.get_corpcode_xml())
    q = (query or "").strip()
    if re.fullmatch(r"\d{6}", q):
        rec = eng["cc"].resolve_by_stock(records, q)
    else:
        rec = eng["cc"].resolve_by_name(records, q)
    return rec["corp_code"], rec["corp_name"]


# ── 한 건 판정(캐시 우선 → 라이브). 하위호환(그레이더)용 — 판정의 단일 출처. ────────
def run_query(query: str, key: str, catalog: dict) -> dict:
    q = (query or "").strip()
    if not q:
        return {"query": query, "ok": False, "error": "빈 입력"}
    rec, why = resolve_local(q, catalog)
    canonical = rec["name"] if rec else q
    corp_code = rec["corp_code"] if rec else None
    if rec and canonical in catalog["precomputed"]:
        pc = catalog["precomputed"][canonical]
        return _package(query, canonical, corp_code, rec, "cache", pc["views"])
    recorded = catalog["status"].get(canonical)
    if key:
        try:
            if corp_code is None:
                corp_code, canonical = resolve_live_corp(q, key)
            res = measure_live(canonical, corp_code, key)
        except Exception as e:  # noqa: BLE001
            return {"query": query, "ok": False, "company": canonical, "corp_code": corp_code,
                    "source": "live", "error": f"라이브 조회 실패: {str(e)[:120]}"}
        if res.get("status") != "measured":
            return {"query": query, "ok": False, "company": canonical, "corp_code": corp_code,
                    "source": "live", "status": res.get("status"),
                    "error": f"판정 불가({res.get('status')}): {res.get('err','')}"}
        return _package(query, canonical, corp_code, rec, "live", res["views"], res.get("base_year"))
    if recorded and recorded["status"] != "measured":
        msg = (f"미리 돌렸으나 판정 불가로 기록됨({recorded['status']}): "
               f"{recorded.get('err') or ''}. OPENDART 키로 재시도 가능.")
    else:
        msg = (why or "캐시에 없음") + " — 미리 돌려둔 표본이 아닙니다. OPENDART 키를 입력하면 실시간 조회합니다."
    return {"query": query, "ok": False, "company": canonical, "corp_code": corp_code,
            "source": None, "error": msg, "needs_key": True}


def _package(query, company, corp_code, rec, source, views, base_year=None) -> dict:
    cards = [build_card(company, v) for v in views]
    return {
        "query": query, "ok": True, "company": company, "corp_code": corp_code,
        "tier": (rec or {}).get("tier"), "sector": (rec or {}).get("sector"),
        "stock_code": (rec or {}).get("stock_code"),
        "source": source, "cards": cards, "_views": views, "base_year": base_year,
        "summary": summarize(views), "queue": [c["queue"] for c in cards if c.get("queue")],
    }


# ── 금액 포맷 ────────────────────────────────────────────────────────────────────────
def _won(v):
    return f"{v:,}" if isinstance(v, int) else "—"


def _human(v):
    if not isinstance(v, (int, float)):
        return ""
    n = abs(v); sign = "-" if v < 0 else ""
    if n >= 1_0000_0000_0000:
        return f"{sign}{n/1_0000_0000_0000:.2f}조원"
    if n >= 1_0000_0000:
        return f"{sign}{n/1_0000_0000:.2f}억원"
    if n >= 1_0000:
        return f"{sign}{n/1_0000:.1f}만원"
    return f"{sign}{n:,}원"


def _eok(v):
    """원(won) → 억원(단위 통일, 화면 기본). 원문보기 안에서만 원단위(citations-mandatory)."""
    if not isinstance(v, (int, float)):
        return "—"
    e = v / 1_0000_0000
    if e == 0:
        return "0억"
    if abs(e) < 1:
        return f"{e:,.2f}억"
    if abs(e) < 100:
        return f"{e:,.1f}억"
    return f"{e:,.0f}억"


# 원문 표 셀 → 억원 변환(§1: 화면 금액 전면 억원 통일, 원문 표 내부 포함). 날짜·이자율·라벨은 변환 안 함.
_DATEISH = re.compile(r"\d{4}\s?[.\-/]\s?\d{1,2}(\s?[.\-/]\s?\d{1,2})?")


def _cell_amount(text, unit_mult):
    """원문 표 셀 텍스트가 '금액'이면 {eok, won}(억원 통일용), 아니면 None(날짜·이자율·회차·라벨 보존).

    표시단위(unit_mult)를 곱해 원(won)으로 되돌린 뒤 억원으로. 금액 판별은 표기 구조로만(계정명 0):
      - 날짜(YYYY.MM.DD 등)·소수-콤마없음(이자율·비율)은 금액 아님.
      - 원단위 표(unit_mult≤1)의 콤마 없는 값은 금액으로 안 봄(원단위 금액은 콤마를 단다).
    """
    from src.fetch._opendart.financials import parse_amount
    if not text:
        return None
    if _DATEISH.search(text):
        return None
    if "," not in text and "." in text:          # 소수·콤마없음 = 이자율/비율(금액 아님)
        return None
    n = parse_amount(text)
    if n is None:
        return None
    if "," not in text and (unit_mult or 1) <= 1:  # 원단위 표의 콤마 없는 숫자 = 금액 아님
        return None
    won = int(round(n * (unit_mult or 1)))
    return {"eok": _eok(won), "won": won, "raw": text}


def _cite(cell):
    if not cell:
        return None
    return {"code": cell.get("code"), "context": cell.get("context"),
            "value_won": cell.get("value_won"), "value_human": _human(cell.get("value_won")),
            "value_eok": _eok(cell.get("value_won")),
            "raw_text": cell.get("raw_text"), "tr_span": cell.get("tr_span"),
            "note_title": cell.get("note_title")}


# ── 화면 카드(하위호환 old 구조 — 그레이더가 label/item_id 를 확인) ─────────────────
def build_card(company: str, v: dict) -> dict:
    label = v.get("label")
    card = {
        "item_id": v.get("item_id"), "kind": v.get("kind"), "label": label,
        "label_class": LABEL_CLASS.get(label, "hold"), "closed": bool(v.get("closed")),
        "note_title": v.get("note_title"), "unit": v.get("unit"), "reason": v.get("reason"),
        "queue": R.queue_entry(company, v), "citation_ok": not R.citation_gaps(v),
    }
    return card


def summarize(views: list) -> dict:
    c = Counter(v.get("label") for v in views)
    closed = sum(1 for v in views if v.get("closed"))
    present = sum(1 for v in views if _concept_present(v))
    fires = c.get("금액 불일치", 0) + c.get("단일출처 사실", 0)
    return {"정상": c.get("정상", 0), "단일출처 사실": c.get("단일출처 사실", 0),
            "금액 불일치": c.get("금액 불일치", 0), "판정 유보": c.get("판정 유보", 0),
            "closed": closed, "present": present, "total": len(views), "fires": fires}


def _concept_present(v: dict) -> bool:
    if v.get("kind") == "vertical":
        return bool(v.get("bal_both")) or bool(v.get("bs_present"))
    return bool(v.get("n_lines_total"))


# ── 다중 회사(하위호환 — 새 UI 는 단일 회사 analyze_full 사용) ──────────────────────
def split_queries(raw_input: str) -> list:
    return [q.strip() for q in re.split(r"[\r\n,，、]+", raw_input or "") if q.strip()]


def aggregate(results: list) -> dict:
    agg = Counter(); closed = present = total = fires = 0
    for r in results:
        if not r.get("ok"):
            continue
        s = r["summary"]
        for k in ("정상", "단일출처 사실", "금액 불일치", "판정 유보"):
            agg[k] += s[k]
        closed += s["closed"]; present += s.get("present", 0); total += s["total"]; fires += s["fires"]
    return {"정상": agg["정상"], "단일출처 사실": agg["단일출처 사실"], "금액 불일치": agg["금액 불일치"],
            "판정 유보": agg["판정 유보"], "closed": closed, "present": present, "total": total, "fires": fires,
            "closed_pct": round(closed / total * 100, 1) if total else None,
            "present_pct": round(present / total * 100, 1) if total else None,
            "n_ok": sum(1 for r in results if r.get("ok")), "n_fail": sum(1 for r in results if not r.get("ok"))}


def process(raw_input: str, key: str, catalog: dict) -> dict:
    queries = split_queries(raw_input)
    results = [run_query(q, key, catalog) for q in queries]
    return {"results": results, "banner": aggregate(results), "n_queries": len(queries)}


# ── (A) LLM 탐색 폴백 + (B) 원문 소스뷰 — 단일 회사 리치 분석 ───────────────────────
def _get_classifier(key: str):
    """탐색 분류기(라이브 or 기록 캐시)를 팩토리로 얻는다 — app 은 LLM 라이브러리 심볼을 직접 참조하지 않는다.

    표 분류 LLM 호출은 전부 src/locate/classify 안에 산다(app.py 는 LLM 토큰 0, pre-commit [1] 봉인 유지).
    """
    from src.locate import classify as _clf
    return _clf.make_classifier(cache_path=str(LOCATE_CACHE))


def _load_context(corp_code: str, key: str):
    """연결주석 raw·facts·재무제표 rows·물리표 카탈로그(단일 회사). 캐시 회사는 키 없이 오프라인.

    실패(키 없음·미캐시)면 None — 원문/폴백만 생략하고 판정 카드는 그대로 뜬다.
    """
    if not corp_code:
        return None
    eng = _live_engine()
    from src.locate.catalog import physical_tables
    from src.fetch.notes import fetch_consolidated_notes_cached
    client = eng["make_client"](key or "")
    meta = notes = None
    try:
        meta, notes = eng["fetch_consolidated_notes"](client, corp_code)      # live 우선(키 있으면 최신 재수집)
    except Exception:  # noqa: BLE001 — 무효 키/네트워크 실패 → 오프라인 캐시 폴백
        meta = notes = None
    if not notes:                                                            # 오프라인: 캐시된 사업보고서 document
        cached = fetch_consolidated_notes_cached(client, corp_code)          # (loop20) 원문표 '—' 근본 해결
        if cached:
            meta, notes = cached
    if not notes:
        return None
    try:
        facts, _ = eng["harvest_facts"](notes, meta["base_year"])
        rows = eng["fetch_financial_rows"](client, corp_code, meta["base_year"])
        tables = physical_tables(notes)
        return {"notes": notes, "facts": facts, "rows": rows, "base_year": meta["base_year"],
                "tables": tables, "allcodes": {f.concept_code for f in facts},
                "offline_cache": bool(meta.get("from_cache_fallback"))}
    except Exception:  # noqa: BLE001 — 원문/폴백은 부가; 실패해도 판정 카드는 유효
        return None


def _run_fallback(views, ctx, key, corp_code):
    """판정 유보(잔차_미완독) 수직 케이스에 LLM 탐색 폴백. {item_id: resolve_reserved 결과}."""
    from src.locate import resolve_reserved
    eng = _live_engine()
    clf = _get_classifier(key)
    out = {}
    for v in views:
        if v.get("kind") != "vertical" or v.get("label") != "판정 유보":
            continue
        it = eng["vitems"].get(v["item_id"])
        if not it:
            continue
        p = eng["build_closure"](ctx["facts"], it, ctx["base_year"])
        vv = dict(v); vv["corp_code"] = corp_code       # 캐시 키(회사×표×질문) 정합에 필수
        r = resolve_reserved(vv, it, p, ctx["facts"], ctx["notes"], ctx["rows"], clf,
                             ctx["allcodes"], tables=ctx["tables"])
        out[v["item_id"]] = r
    return {"results": out, "cost": clf.cost_report()}


def _bond_evidence(corp_code, base_year, catalog, key):
    """사채 외부근거(증권신고서 채무증권, loop16). 캐시(committed) 우선, 없으면 라이브 fetch. **판정 아님**.

    판정 엔진은 이 값을 쓰지 않는다 — 사채 카드·큐에 '외부 근거'로만 붙여 사람 대사를 돕는다(라벨 불변).
    """
    ev = (catalog.get("bond_evidence") or {}).get(corp_code)
    if ev and ev.get("status") != "err":
        return ev if ev.get("n_current") else None
    if corp_code and base_year:                 # 라이브(캐시 회사=out/_raw 히트, 신규=키 필요)
        try:
            from src.fetch.prospectus import fetch_bond_prospectus
            client = _live_engine()["make_client"](key or "")
            pr = fetch_bond_prospectus(client, corp_code, base_year)
            return pr if pr["n_current"] else None
        except Exception:  # noqa: BLE001 — 외부근거는 부가; 실패해도 판정 카드는 유효
            return None
    return None


def analyze_full(query: str, key: str, catalog: dict) -> dict:
    """단일 회사 → 리치 분석(판정 카드 + LLM 폴백 승격 + 출처별 원문 하이라이트). 판정은 run_query 가 소스."""
    base = run_query(query, key, catalog)
    if not base.get("ok"):
        return base
    company, corp_code = base["company"], base["corp_code"]
    views = base["_views"]
    ctx = _load_context(corp_code, key if base["source"] == "live" else "")
    # LLM 탐색 승격은 **유효 키 있을 때만**(loop20): 오프라인 캐시 ctx 로는 원문표만 재구성하고 판정은 raw 불변.
    fb = _run_fallback(views, ctx, key, corp_code) if (ctx and key) else {"results": {}, "cost": None}
    # 사채 외부근거(loop16) 부착 — 사채 뷰 dict 에 필드로만 얹는다(판정 라벨·게이트·큐 자격 불변).
    bond_ev = _bond_evidence(corp_code, base.get("base_year"),
                             catalog, key if base["source"] == "live" else "")
    if bond_ev:
        for v in views:
            if v.get("item_id") == "bond_schedule":
                v["external_evidence"] = bond_ev

    cards = [build_rich_card(company, v, ctx, fb["results"].get(v["item_id"])) for v in views]
    # 요약: 폴백 승격을 반영한 라벨로 재집계(존재/닫힘은 원본).
    eff_labels = [c["label"] for c in cards]
    lc = Counter(eff_labels)
    base_summary = summarize(views)
    summary = {**base_summary,
               "정상": lc.get("정상", 0), "단일출처 사실": lc.get("단일출처 사실", 0),
               "금액 불일치": lc.get("금액 불일치", 0), "판정 유보": lc.get("판정 유보", 0),
               "fires": lc.get("금액 불일치", 0) + lc.get("단일출처 사실", 0),
               "closed_orig": base_summary["closed"],
               "promoted": sum(1 for c in cards if c.get("promoted"))}
    summary["closed"] = base_summary["closed"] + summary["promoted"]
    summary["closed_pct"] = round(summary["closed"] / summary["total"] * 100, 1) if summary["total"] else None
    summary["present_pct"] = round(summary["present"] / summary["total"] * 100, 1) if summary["total"] else None
    # 6계정 묶기(루프19 §2) — 화면 요약은 6개 계정 기준. raw 분포·fires 는 위에서 그대로(불변).
    accounts = build_accounts(cards)
    st = [a["status"] for a in accounts]
    summary["acc_total"] = len(accounts)
    summary["acc_auto"] = st.count("auto")
    summary["acc_human"] = st.count("human")
    summary["acc_signal"] = st.count("signal")
    return {"ok": True, "query": query, "company": company, "corp_code": corp_code,
            "tier": base.get("tier"), "sector": base.get("sector"), "stock_code": base.get("stock_code"),
            "source": base["source"],
            "base_year": base.get("base_year"), "cards": cards, "accounts": accounts, "summary": summary,
            "has_context": ctx is not None, "fallback_cost": fb["cost"],
            "n_promoted": summary["promoted"]}


def _account_status(members: list) -> str:
    """묶음/단일 계정의 상태 3종(요약 집계용, 루프19 §2). 하위 중 하나라도 이상신호면 signal,
    하나라도 유보면 human, 아니면 auto. raw 판정(하위 카드 label)은 불변 — 화면 집계만 6계정 기준."""
    labels = [m.get("label") for m in members]
    if any(x in FIRE_LABELS for x in labels):
        return "signal"
    if any(x == "판정 유보" for x in labels):
        return "human"
    return "auto"


def build_accounts(cards: list) -> list:
    """flat 7-card → 6 계정(표현·집계 파생). 차입금·사채는 borrowings+bond_schedule 두 하위검증을 한 계정에 묶는다.
    flat cards 는 그대로 유지(그레이더 하위호환). 하위 카드 dict 에 subaxis_label 만 얹는다(판정 불변)."""
    by_id = {c.get("item_id"): c for c in cards}
    accounts = []
    for acc_id, member_ids in ACCOUNT_GROUPS:
        members = [by_id[m] for m in member_ids if m in by_id]
        if not members:
            continue
        for m in members:
            m["subaxis_label"] = SUBAXIS_LABELS.get(m.get("item_id"))
        accounts.append({
            "account_id": acc_id, "label": ACCOUNT_LABELS.get(acc_id, acc_id),
            "members": members, "grouped": len(members) > 1,
            "status": _account_status(members),
        })
    return accounts


def build_rich_card(company, v, ctx, fb) -> dict:
    """item_view(+폴백 결과) → 리치 카드(등식 요약·대사표·원문 소스뷰·유보 안내). 판정 라벨은 왜곡 0."""
    iid = v.get("item_id")
    promoted = bool(fb and fb.get("promoted"))
    label = fb["new_label"] if promoted else v.get("label")
    card = {
        "item_id": iid, "item_label": ITEM_LABELS.get(iid, iid), "kind": v.get("kind"),
        "label": label, "label_class": LABEL_CLASS.get(label, "hold"),
        "closed": bool(v.get("closed")) or promoted, "note_title": v.get("note_title"),
        "unit": v.get("unit"), "reason_easy": _easy_reason(label, v, promoted),
        "promoted": None, "equation": None, "recon": [], "sourceviews": {},
        "reserved": None, "queue": R.queue_entry(company, v),
        "citation_ok": not R.citation_gaps(v),
        "tech": {"acode_opening": (v.get("opening") or {}).get("code") if v.get("kind") == "vertical" else None,
                 "acode_closing": (v.get("closing") or {}).get("code") if v.get("kind") == "vertical" else None},
    }
    if v.get("kind") == "vertical":
        _fill_vertical(card, v, ctx, fb, promoted)
    else:
        _fill_bond(card, v, ctx)
    return card


def _role_label(role):
    """RULES role 의 언더스코어를 사람 말로(§6). 예: 재무활동현금흐름_순증감 → 재무활동현금흐름(순증감)."""
    r = role or ""
    if "_" in r:
        head, _, tail = r.partition("_")
        return f"{head}({tail.replace('_', ' ')})"
    return r


def _easy_reason(label, v, promoted):
    if promoted:
        return ("처음엔 ‘판정 유보’였으나, 자동 탐색이 이동표에서 빠진 ‘기타증감’ 줄을 찾아 지목 → "
                "코드가 원문 대조·계산(기초+증가−감소=기말)이 0으로 맞아떨어짐·같은 항목의 증감임을 확인해 ‘정상’으로 올렸습니다.")
    return {
        "정상": "이동표 계산이 맞아떨어졌고(완독 증명), 주석·재무상태표(·현금흐름표)가 서로 맞습니다.",
        "금액 불일치": "이동표 계산은 맞았으나 재무상태표 잔액과 주석 기말이 다릅니다(차이를 아래에 표시).",
        "단일출처 사실": "현금흐름표엔 있으나 주석 어디에도 대응이 없습니다 — 사람 확인 대상입니다.",
        "판정 유보": "아직 완독을 증명하지 못했습니다 — 실패가 아니라, 사람이 원문 한두 곳만 확인하면 판정됩니다.",
    }.get(label, "")


def _fill_vertical(card, v, ctx, fb, promoted):
    # 이동표 등식 요약(억원) — 기초·기말이 읽힌 경우
    op = v.get("opening"); cl = v.get("closing")
    located = (fb.get("evidence", {}).get("located_flows") if promoted else None) or []
    if op or cl:
        flows = []
        for f in v.get("flows", []):
            contrib = f.get("contribution") or 0
            flows.append({"role": _role_label(f.get("role")), "sign": "+" if contrib >= 0 else "−",
                          "abs_eok": _eok(abs(contrib)), "abs_won": abs(contrib)})
        for lf in located:
            c = lf.get("contribution") or 0
            flows.append({"role": "기타증감(자동탐색·코드확정)", "sign": "+" if c >= 0 else "−",
                          "abs_eok": _eok(abs(c)), "abs_won": abs(c), "located": True})
        residual = 0 if promoted else v.get("residual_won")
        card["equation"] = {
            "opening_eok": _eok((op or {}).get("value_won")), "opening_won": (op or {}).get("value_won"),
            "closing_eok": _eok((cl or {}).get("value_won")), "closing_won": (cl or {}).get("value_won"),
            "flows": flows, "residual_eok": _eok(residual), "residual_won": residual,
            "closed": card["closed"],
        }
    # 대사표 — 실제 대사한 출처만
    recon = []
    if cl:
        recon.append({"what": "주석 이동표 기말 잔액", "where": "연결 주석", "amount_eok": _eok(cl.get("value_won")),
                      "amount_won": cl.get("value_won"), "src": "note", "note": "완독 증명의 기준점"})
    if v.get("bs_present"):
        bsw = v.get("bs_value_won")
        agree = (isinstance(bsw, int) and cl and bsw == cl.get("value_won"))
        recon.append({"what": "재무상태표 잔액", "where": "연결 재무상태표", "amount_eok": _eok(bsw),
                      "amount_won": bsw, "src": "bs",
                      "note": "주석 기말과 일치" if agree else ("주석 기말과 불일치" if card["label"] == "금액 불일치" else "대사")})
    for d in (v.get("value_compare") or []):
        if d.get("pairs_with") in ("취득", "발행") and isinstance(d.get("cf_value_won"), int):
            nf = d.get("note_flow_won")
            diff = (nf - d.get("cf_value_won")) if isinstance(nf, int) else None
            note = (f"주석 취득(발생)과 현금 취득의 차이{(' '+_eok(diff)) if diff else ''}는 미지급·자본화 등 "
                    "시차로 보이는 참고입니다(판정에 쓰지 않음)." if d.get("pairs_with") == "취득"
                    else "현금흐름표 사채발행 유입 — 참고(판정에 쓰지 않음).")
            recon.append({"what": f"현금흐름표 {d.get('pairs_with')}", "where": "연결 현금흐름표",
                          "amount_eok": _eok(d.get("cf_value_won")), "amount_won": d.get("cf_value_won"),
                          "src": "cf", "info": True, "note": note})
            break
    card["recon"] = recon
    # 원문 소스뷰
    if ctx:
        nv = _note_sourceview(ctx, v, located)
        if nv:
            card["sourceviews"]["note"] = nv
        if v.get("bs_present") and isinstance(v.get("bs_value_won"), int):
            bsv = _fin_sourceview(ctx, "BS", v["bs_value_won"])
            if bsv:
                card["sourceviews"]["bs"] = bsv
        cfrow = next((r for r in recon if r["src"] == "cf" and isinstance(r.get("amount_won"), int)), None)
        if cfrow:
            cfv = _fin_sourceview(ctx, "CF", cfrow["amount_won"])
            if cfv:
                card["sourceviews"]["cf"] = cfv
    # §4 대사 연결 번호(①②③) — 대사표 각 행 ↔ 그 행 원문 소스뷰의 판정 셀에 같은 번호(tr_span 정합).
    _number_recon(card, cl)
    # §2 후보 지목(표시용, 판정 아님) — 유보 카드에서 잔차와 일치하는 원문 줄을 파란 강조 + 설명.
    card["candidate"] = (_mark_candidate(card["sourceviews"].get("note"), v.get("residual_won"))
                         if card["label"] == "판정 유보" else None)
    # 승격 근거 / 유보 안내
    if promoted:
        ev = fb["evidence"]
        card["promoted"] = {
            "llm_table_title": ev.get("table_title"), "llm_why": (ev.get("llm") or {}).get("why"),
            "llm_source": (ev.get("llm") or {}).get("source"), "llm_model": (ev.get("llm") or {}).get("model"),
            "residual_before_eok": _eok(ev.get("residual_before")), "residual_before_won": ev.get("residual_before"),
            "located": [{"raw_text": lf.get("raw_text"), "eok": _eok(lf.get("value_won")),
                         "won": lf.get("value_won"), "code": lf.get("code")} for lf in ev.get("located_flows", [])],
            "raw_text_verified": ev.get("raw_text_verified"), "closed_after": ev.get("closed_after"),
        }
    elif card["label"] == "판정 유보":
        card["reserved"] = _reserved_info(v, fb, card["candidate"])


def _number_recon(card, cl):
    """대사표 각 행에 번호(①②③)를 매기고, 그 행의 원문 소스뷰 판정 셀에 같은 번호를 echo(§4 연결 시각화).

    - note: 주석 이동표의 '기말(closing)' 행에 번호. 매칭 셀 tr_span = 기말 셀(grader ④ 정합 근거).
    - bs/cf: 단일 라인 소스뷰에 번호(sv['no']).
    번호는 원문 [원문] 버튼이 실제로 있는(소스뷰 존재) 행에만 — 없는 행은 no=None(연결선 안 그림).
    """
    no = 0
    for r in card.get("recon", []):
        sv = card["sourceviews"].get(r.get("src"))
        if not sv:
            continue
        no += 1
        r["no"] = no
        if r["src"] == "note":
            for row in sv.get("rows", []):
                if row["kind"] == "closing":
                    row["no"] = no
                    break
            r["match_tr_span"] = list((cl or {}).get("tr_span") or []) or None
        else:
            sv["no"] = no
            r["match_tr_span"] = None


def _mark_candidate(sv, residual_won):
    """표시용 후보 지목(§2, 판정 아님): 원문표에서 |행 합계| ≈ |잔차|(원문 표시단위 1 이하 오차 = 반올림 수준)인
    줄을 파란 강조하고, '왜 자동 판정 못 하나'를 그 줄의 태깅 성격(회사 고유/표준/표식 없음)으로 정직히 설명한다.

    반환 {kind:'match', label, row_total_eok, tagkind, message} · {kind:'rounding', resid_eok, message} · None.
    이 함수는 판정을 바꾸지 않는다 — 유보는 유보. '답이 보이는데 못 짚는' 상태를 사람에게 넘길 뿐.
    """
    if not sv or residual_won in (None, 0):
        return None
    tol = sv.get("unit_mult") or 1                      # 원문 표시단위 1 = 반올림 granularity(마법상수 아님)
    if abs(residual_won) <= tol:
        return {"kind": "rounding", "resid_eok": _eok(residual_won),
                "message": (f"남은 차이 {_eok(residual_won)}는 원문 표 자체의 반올림 수준입니다 — "
                            "사실상 맞아떨어졌고 사람 확인만 남았습니다.")}
    for row in sv.get("rows", []):
        if row.get("is_header") or row["kind"] in ("opening", "closing"):
            continue
        tot = next((cc["won"] for cc in reversed(row["cells"]) if cc.get("won") is not None), None)
        if tot is None or abs(abs(tot) - abs(residual_won)) > tol:
            continue
        row["candidate"] = True
        row["in_excerpt"] = True
        ac = [a or "" for a in (row.get("acodes") or [])]
        label = next((cc["raw"] for cc in row["cells"]
                      if cc["raw"] and cc.get("won") is None and not cc.get("cont")), "이 줄")
        if any(a.startswith("entity") for a in ac):
            why = "이 줄은 회사 고유 방식으로 적혀 있어(표준 개념코드가 아니라) 자동 판정엔 못 쓰지만"
        elif any(a.startswith(("ifrs-full_", "dart_")) for a in ac):
            why = "이 줄은 이 항목 규칙에 아직 없는 표준 개념코드로 적혀 있어 자동 판정엔 못 쓰지만"
        else:
            why = "이 칸은 기계가 읽을 수 있는 표식이 없어 자동 판정엔 못 쓰지만"
        return {"kind": "match", "label": label, "row_total_eok": _eok(tot),
                "tagkind": ("entity" if any(a.startswith("entity") for a in ac)
                            else "standard" if any(a.startswith(("ifrs-full_", "dart_")) for a in ac)
                            else "untagged"),
                "message": (f"‘{label}’ 줄이 잔차 {_eok(residual_won)}과 정확히 일치합니다. {why}, "
                            "사람이 이 줄만 확인하면 판정됩니다.")}
    return None


def _flow_tr_spans(ctx, v):
    """view 의 매칭 flow 셀을 facts 에서 (개념코드·값)로 되찾아 tr_span 집합을 만든다(원문 하이라이트용)."""
    spans = {}
    for f in v.get("flows", []):
        code, val = f.get("code"), f.get("value_won")
        if not code or val is None:
            continue
        fact = next((x for x in ctx["facts"]
                     if x.concept_code == code and x.value_won == val and x.period_role == "flow"), None)
        if fact:
            spans[tuple(fact.tr_span)] = code
    return spans


def _note_sourceview(ctx, v, located):
    """판정에 쓴 **이동표(roll-forward) 물리 표**를 재구성 + 하이라이트. 개념코드는 tech 로.

    앵커: 등식 셀(기초·기말·매칭 flow·LLM 지목)이 가장 많이 든 물리 표를 고른다 — 잔액 요약표(취득원가−감가누계)가
    아니라 실제 이동표를 잡기 위함(기말 셀은 요약표에 있을 수 있어 flow 다수 표를 우선).
    """
    from src.locate.catalog import enclosing_table
    cl = v.get("closing"); op = v.get("opening")
    flow_spans = _flow_tr_spans(ctx, v)
    located_spans = {tuple(lf["tr_span"]) for lf in located if lf.get("tr_span")}
    cand_spans = list(flow_spans.keys()) + list(located_spans)
    for x in (op, cl):
        if x and x.get("tr_span"):
            cand_spans.append(tuple(x["tr_span"]))
    if not cand_spans:
        return None
    # 각 셀이 속한 물리 표를 세어 최다 표를 이동표로 채택
    tally = Counter()
    tbl_by_id = {}
    for sp in cand_spans:
        t = enclosing_table(ctx["tables"], sp)
        if t:
            tally[t["table_id"]] += 1
            tbl_by_id[t["table_id"]] = t
    if not tally:
        return None
    best_id = tally.most_common(1)[0][0]
    t = tbl_by_id[best_id]
    hl_spans = set(flow_spans.keys()) | located_spans
    opening_span = tuple((op or {}).get("tr_span") or ()) or None
    closing_span = tuple((cl or {}).get("tr_span") or ()) or None
    flow_texts = {f.get("raw_text") for f in v.get("flows", []) if f.get("raw_text")}
    auth = cl or op or {}                       # 판정 셀의 엔진 표시배수를 진실원천으로(§1 단위 정확성)
    return _reconstruct_table(ctx["notes"], t, hl_spans, flow_texts,
                              opening_span=opening_span, closing_span=closing_span,
                              located_spans=located_spans,
                              opening_mark=_balance_mark(op), closing_mark=_balance_mark(cl),
                              unit_mult=auth.get("unit_mult"), unit_label=auth.get("unit"))


def _balance_mark(cell):
    """기초/기말 셀의 표시값 문자열(예: '118,858'). build_closure 가 잔액을 요약표에서 잡아 tr_span 이 이동표
    행과 달라도, 이동표의 같은 값 행을 값-일치로 하이라이트하기 위함(원문 대조 보조)."""
    if not cell or cell.get("value_won") is None:
        return None
    m = cell.get("unit_mult") or 1
    disp = int(round(cell["value_won"] / m)) if m else cell["value_won"]
    return f"{abs(disp):,}"


_TR_ABS = re.compile(r"<TR\b[^>]*>.*?</TR>", re.S | re.I)
_CELL_ABS = re.compile(r"<(TE|TD|TH)\b([^>]*)>(.*?)</\1>", re.S | re.I)  # TH=원문 컬럼 헤더(§2 헤더 복원)
_TAGX = re.compile(r"<[^>]+>")
_WSX = re.compile(r"\s+")


def _celltext(inner):
    return _WSX.sub(" ", _TAGX.sub(" ", inner)).strip()


def _attr_num(attr, key):
    m = re.search(rf'{key}\s*=\s*"?(\d+)', attr, re.I)
    return int(m.group(1)) if m else 1


def _parse_tr(tr_html):
    """<TR> → 셀 리스트 {raw, colspan, rowspan, acode, is_th}. 밀림 수정의 핵심(루프18 §1: colspan·rowspan 관측)."""
    cells = []
    for cm in _CELL_ABS.finditer(tr_html):
        tag, attr, inner = cm.group(1).upper(), cm.group(2), cm.group(3)
        ac = re.search(r'ACODE\s*=\s*"([^"]*)"', attr, re.I)
        cells.append({"raw": _celltext(inner), "colspan": _attr_num(attr, "COLSPAN"),
                      "rowspan": _attr_num(attr, "ROWSPAN"), "acode": ac.group(1) if ac else None,
                      "is_th": tag == "TH"})
    return cells


def _reconstruct_table(notes, table, hl_spans, flow_texts, opening_span=None, closing_span=None,
                       located_spans=None, opening_mark=None, closing_mark=None, max_rows=60,
                       unit_mult=None, unit_label=None):
    """물리 표 → {title, unit, unit_mult, ncol, rows, n_full, source_label}. 루프18: colspan·rowspan 격자 정렬.

    루프17 밀림 버그(부모 rowspan/자식 라벨로 세부행 컬럼이 밀림)를 **HTML 표 격자 모델**로 정본 수정한다:
      - 각 <TR> 셀의 colspan·rowspan 을 읽어 ncol(=최대 총 colspan) 격자에 배치. rowspan 은 아래 행 슬롯을 점유.
      - 자식 행(부모 rowspan 아래)은 부모 라벨 슬롯이 '이어짐(cont)' 으로 비어 정렬 유지(부모 중복 라벨 제거 §1).
      - '합계 칸만 값 있는 세부행'의 0 은 — 로 표시(0 패딩 제거 §1). 각 행은 정확히 ncol 슬롯(하네스: td==헤더 정렬).
    각 셀: {raw, eok, won, cont?, dash?}. 금액은 raw(native)+eok(억원). unit_mult 는 판정 셀 배수(진실원천, 루프17).
    """
    umult = unit_mult if unit_mult else (table.get("unit_mult") or 1)
    s, e = table["char_span"]
    body = notes[s:e]
    located_spans = located_spans or set()
    # 1) TR 파싱(colspan/rowspan)
    tr_cells, tr_spans = [], []
    for m in _TR_ABS.finditer(body):
        cs = _parse_tr(m.group(0))
        if not any(c["raw"] for c in cs):
            continue
        tr_cells.append(cs); tr_spans.append((s + m.start(), s + m.end()))
        if len(tr_cells) >= max_rows:
            break
    if not tr_cells:
        return None
    ncol = max(sum(c["colspan"] for c in tr) for tr in tr_cells)
    nrow = len(tr_cells)
    # 2) 격자 배치 — rowspan/colspan 슬롯 점유
    grid = [[None] * ncol for _ in range(nrow)]
    for r, tr in enumerate(tr_cells):
        c = 0
        for cell in tr:
            while c < ncol and grid[r][c] is not None:
                c += 1
            if c >= ncol:
                break
            span_c = min(cell["colspan"], ncol - c)
            for dr in range(min(cell["rowspan"], nrow - r)):
                for dc in range(span_c):
                    if grid[r + dr][c + dc] is None:
                        grid[r + dr][c + dc] = cell if (dr == 0 and dc == 0) else {"_cont": True}
            c += span_c
    # 3) 표시 행 구성
    rows = []
    seen_numeric = False
    for r in range(nrow):
        abs_span = tr_spans[r]
        subdetail = bool(grid[r][0] and grid[r][0].get("_cont"))    # 부모 rowspan 아래 자식행
        disp, acodes, has_num = [], [], False
        for c in range(ncol):
            g = grid[r][c]
            if not g or g.get("_cont"):
                disp.append({"raw": "", "eok": None, "won": None, "cont": True})
                continue
            txt = g["raw"]
            if g.get("acode"):
                acodes.append(g["acode"])
            amt = _cell_amount(txt, umult)
            if amt:
                has_num = True
                if subdetail and amt["won"] == 0:          # 세부행 0 → — (§1 0 패딩 제거)
                    disp.append({"raw": txt, "eok": None, "won": 0, "dash": True})
                else:
                    disp.append({"raw": txt, "eok": amt["eok"], "won": amt["won"]})
            else:
                disp.append({"raw": txt, "eok": None, "won": None})
        if not any(cc["raw"] for cc in disp):
            continue
        raw_texts = [cc["raw"] for cc in disp]
        rowtext = " ".join(raw_texts)
        kind = "normal"
        if abs_span == opening_span:
            kind = "opening"
        elif abs_span == closing_span:
            kind = "closing"
        elif abs_span in located_spans:
            kind = "located"
        elif abs_span in hl_spans or any(ft and ft in rowtext for ft in flow_texts):
            kind = "flow"
        elif opening_mark and opening_mark in raw_texts:
            kind = "opening"
        elif closing_mark and closing_mark in raw_texts:
            kind = "closing"
        is_header = (not has_num) and (not seen_numeric)
        if has_num:
            seen_numeric = True
        rows.append({"cells": disp, "kind": kind, "acodes": acodes, "is_header": is_header,
                     "in_excerpt": False, "no": None, "candidate": False, "subdetail": subdetail})
    # 4) 발췌: 판정 행 + 헤더 + 인접 1행. 나머지는 '전체 보기'에서만.
    judged = {i for i, r in enumerate(rows) if r["kind"] != "normal"}
    keep = set()
    for i, r in enumerate(rows):
        if r["is_header"] or i in judged:
            keep.add(i)
    for i in judged:
        keep.add(i - 1); keep.add(i + 1)
    n_excerpt = 0
    for i, r in enumerate(rows):
        r["in_excerpt"] = i in keep and 0 <= i < len(rows)
        if r["in_excerpt"]:
            n_excerpt += 1
    if n_excerpt == 0:
        for r in rows[:12]:
            r["in_excerpt"] = True
            n_excerpt += 1
    return {"title": table.get("title"), "unit": unit_label or table.get("unit"), "unit_mult": umult,
            "ncol": ncol, "table_id": table.get("table_id"), "rows": rows, "n_full": len(rows),
            "n_excerpt": n_excerpt, "n_hidden": max(0, len(rows) - n_excerpt),
            "source_label": SOURCE_LABEL["note"]}


def _fin_sourceview(ctx, sj_div, target_won):
    """재무제표(BS/CF) 원문 라인 — account_nm + 원문 금액. 판정에 쓴 **금액과 정확히 일치**하는 라인을 인용.

    개념코드가 아니라 값으로 찾는다(citation-honest: 화면에 쓴 그 금액의 라인을 그대로 보여줌). 부호 무관 일치.
    """
    for r in ctx["rows"]:
        if (r.get("sj_div") or "") != sj_div:
            continue
        amt = r.get("thstrm_amount")
        try:
            won = int(str(amt).replace(",", ""))
        except (ValueError, TypeError):
            continue
        if abs(won) == abs(target_won):
            return {"sj_nm": r.get("sj_nm"), "account_nm": r.get("account_nm"),
                    "account_id": r.get("account_id"), "amount_won": won, "amount_eok": _eok(won),
                    "source_label": SOURCE_LABEL.get("bs" if sj_div == "BS" else "cf"), "no": None}
    return None


def _reserved_info(v, fb, candidate=None):
    """판정 유보 카드 — '읽은 것 / 남은 것 / 어디를 볼지' 행동 지시(§5). 내부 용어(태깅·스코프·축) 제거.

    read(확인한 것)·remaining(설명이 남은 것)·where(어디를 열어 확인하는지)·where_src(원문 버튼 대상)를 낸다.
    §2 후보 지목이 있으면 '찾으세요' → '파란 줄이 그 답' 으로 문구를 바꾼다(답이 보이는데 못 짚는 문제 해소).
    llm_history 는 사람 말로만 — 판정은 그대로 유보(실패 아님).
    """
    op_eok = _eok((v.get("opening") or {}).get("value_won"))
    cl_eok = _eok((v.get("closing") or {}).get("value_won"))
    resid_eok = _eok(v.get("residual_won"))
    info = {"read": [], "remaining": None, "where": None, "where_src": None,
            "read_opening_eok": op_eok, "read_closing_eok": cl_eok,
            "bal_both": bool(v.get("bal_both")), "bs_present": bool(v.get("bs_present")),
            "bs_value_eok": _eok(v.get("bs_value_won")),
            "residual_eok": resid_eok, "residual_won": v.get("residual_won"),
            "llm_history": None}
    if v.get("bal_both"):
        info["read"] = [f"기초 {op_eok} · 기말 {cl_eok}은 확인했습니다."]
        if candidate and candidate["kind"] == "match":
            info["remaining"] = f"이 표에서 {resid_eok}을 설명하는 줄이 아래 원문 표에 있습니다(파란색으로 표시)."
            info["where"] = "아래 ‘주석 이동표 원문 보기’를 열면 파란색 줄이 그 답입니다 — 이 줄만 확인하면 됩니다."
        elif candidate and candidate["kind"] == "rounding":
            info["remaining"] = f"남은 차이 {resid_eok}는 원문 표 자체의 반올림 수준입니다."
            info["where"] = "사실상 맞아떨어졌고, 원문 반올림만 남았습니다 — 사람 확인만 하면 됩니다."
        else:
            info["remaining"] = f"이 표에서 {resid_eok}을 설명하는 줄을 찾으면 판정됩니다."
            info["where"] = "아래 ‘주석 이동표 원문 보기’를 열어, 기초에서 기말 사이를 메우는 증감 줄을 확인하세요."
        info["where_src"] = "note"
    elif v.get("bs_present"):
        info["read"] = [f"재무상태표 잔액 {info['bs_value_eok']}은 확인됩니다."]
        info["remaining"] = "주석에서 이 항목의 이동표(기초·기말 합계 줄)를 아직 못 찾았습니다."
        info["where"] = "원문 주석에 이 항목의 이동표가 있는지 확인하세요."
        info["where_src"] = "bs"
    else:
        info["remaining"] = "완독을 증명할 표를 아직 못 찾았습니다."
    if fb and fb.get("attempted"):
        if fb.get("candidates_tried"):
            info["llm_history"] = (f"자동 탐색이 후보 줄 {fb['candidates_tried']}개를 찾았지만, 이 항목의 증감이 맞는지"
                                   f" 확인되지 않아 판정을 미뤘습니다(합계나 다른 항목 줄일 수 있어 안전하게 보류).")
        else:
            info["llm_history"] = ("자동 탐색으로는 그 줄을 못 찾았습니다(원문에 기계가 읽을 수 있게 표시돼 있지 않을 수 있음).")
    return info


def _fill_bond(card, v, ctx):
    cf = [{"code": c.get("code"), "eok": _eok(c.get("value_won")), "won": c.get("value_won")}
          for c in (v.get("cf_issuance") or [])]
    all_cur = v.get("current_issue_lines") or []
    n_cur = len(all_cur)
    cur = [{"issue_date": c.get("issue_date"), "context": (c.get("context") or "")[:60]}
           for c in all_cur[:8]]
    card["bond"] = {"closed_modes": v.get("closed_modes") or [], "n_lines_total": v.get("n_lines_total"),
                    "cf_issuance": cf, "current_issue_lines": cur, "n_current": n_cur,
                    "has_perbond_dated_closed": bool(v.get("has_perbond_dated_closed"))}
    recon = []
    cf_tot = sum(c["won"] or 0 for c in cf) if cf else None
    if cur:   # §5: 건수는 '무엇을'에, 금액 칸엔 건수 안 씀(명세 개별 금액은 기계 대사 불가 → —)
        recon.append({"what": f"사채명세표 당기 발행 개별사채 ({n_cur}건)", "where": "연결 주석 사채명세",
                      "amount_eok": "—", "src": "bond_note", "note": "발행일이 표시된 개별사채(개별 금액은 원문 대조)"})
    if cf:
        recon.append({"what": "현금흐름표 사채발행 유입", "where": "연결 현금흐름표",
                      "amount_eok": _eok(cf_tot), "amount_won": cf_tot, "src": "cf", "note": "재무활동 사채발행"})
    # ── 발행 근거 외부공시(loop16) — 정보(판정 불변). 발행만 '존재' 확인, 상환은 참고, 잔액 완독 불가. ──
    ev = v.get("external_evidence")
    if ev and ev.get("n_current"):
        issues = [{"date": r.get("date"), "knd": r.get("knd"), "offer": r.get("offer"),
                   "fta_eok": _eok(r.get("facvalu_won")), "fta_won": r.get("facvalu_won"),
                   "mtd": r.get("mtd"), "intr": r.get("intr"), "source": r.get("source"),
                   "repy": r.get("repy")} for r in (ev.get("issues") or [])[:16]]
        redemptions = [{"date": r.get("date"), "fta_eok": _eok(r.get("facvalu_won")),
                        "fta_won": r.get("facvalu_won"), "offer": r.get("offer"),
                        "mtd": r.get("mtd"), "knd": r.get("knd")} for r in (ev.get("redemptions") or [])[:12]]
        ob = ev.get("outstanding") or {}
        card["bond"]["external"] = {
            "n_current": ev["n_current"], "fta_sum_eok": _eok(ev.get("fta_sum_won")),
            "fta_sum_won": ev.get("fta_sum_won"),
            "fta_public_eok": _eok(ev.get("fta_public_won")) if ev.get("fta_public_won") else None,
            "fta_private_eok": _eok(ev.get("fta_private_won")) if ev.get("fta_private_won") else None,
            "issues": issues, "redemptions": redemptions, "n_redemptions": ev.get("n_redemptions") or 0,
            "outstanding_total_eok": _eok(ob.get("total_won")) if ob.get("total_won") else None,
            "outstanding_total_won": ob.get("total_won"),
            "sources": ev.get("sources"), "coverage_note": ev.get("coverage_note"),
        }
        pp = ev.get("fta_private_won")
        note = (f"회사채 {ev['n_current']}회 발행(공모"
                + (f"+사모" if pp else "")
                + ", 발행일·권면총액) — 발행 존재 확인. 상환·잔액 완독은 커버리지 한계로 불가(판정 불변).")
        recon.append({"what": "DART 공시 당기 회사채 발행", "where": ev.get("sources") or "발행실적·증권신고서",
                      "amount_eok": _eok(ev.get("fta_sum_won")), "amount_won": ev.get("fta_sum_won"),
                      "src": "prospectus", "note": note})
    # §5 세 숫자 관계 한 줄(데이터 파생): 명세 당기발행 건수 · CF 사채발행 · DART 발행. 차이는 참고.
    parts = []
    if n_cur:
        parts.append(f"명세표 당기 발행 <b>{n_cur}건</b>")
    if cf_tot:
        parts.append(f"현금흐름표 사채발행 <b>{_eok(cf_tot)}</b>")
    dart_won = (ev or {}).get("fta_sum_won") if ev else None
    if dart_won:
        pp = (ev or {}).get("fta_private_won")
        parts.append(f"DART 발행(공모{'+사모' if pp else ''}) <b>{_eok(dart_won)}</b>")
    card["bond"]["compare_line"] = (
        " · ".join(parts) + " — 세 숫자의 차이는 사모 발행·할인발행차금·명세 표시 범위 차 등입니다(참고)."
        if len(parts) >= 2 else None)
    card["recon"] = recon
    if card["label"] == "판정 유보":
        rd = []
        if v.get("closed_modes"):
            rd.append("사채 총액이 유동·비유동·할인 등으로 나뉘어 맞아떨어지는 것은 확인했습니다.")
        remaining = ("개별 사채가 발행일과 함께 하나씩 나열된 표를 못 찾아, ‘당기에 발행한 사채’를 하나씩 대조하지 못했습니다."
                     if v.get("cf_issuance") else "완독을 증명할 표를 아직 못 찾았습니다.")
        where = ("아래 ‘발행 근거’의 회차별 발행을 원문 사채명세표와 대조하면 빠르게 확인됩니다."
                 if (ev and ev.get("n_current"))
                 else "원문 사채명세표에서 당기 발행 개별사채가 있는지 확인하세요.")
        card["reserved"] = {"read": rd, "remaining": remaining, "where": where, "where_src": None,
                            "bond_recon_only": bool(v.get("cf_issuance")), "llm_history": None,
                            "has_prospectus": bool(ev and ev.get("n_current"))}


# ── Flask 계층(선택 의존) — 단일 회사 ────────────────────────────────────────────────
def create_app():
    from flask import Flask, render_template, request

    app = Flask(__name__)
    app.jinja_env.filters["won"] = lambda v: f"{v:,}" if isinstance(v, int) else "—"
    catalog = load_catalog()
    n_cached = len(catalog["precomputed"])

    # ── 4페이지 흐름(루프19): 랜딩 / → 인증키 /key → 회사·연도 /company → 결과 /result ──
    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html", n_cached=n_cached)

    @app.route("/key", methods=["GET"])
    def key():
        return render_template("key.html", n_cached=n_cached)

    @app.route("/company", methods=["GET", "POST"])
    def company():
        api_key = request.form.get("api_key", "").strip() if request.method == "POST" else ""
        return render_template("company.html", api_key=api_key, company="", n_cached=n_cached)

    @app.route("/result", methods=["POST"])
    def result():
        company_q = request.form.get("company", "").strip()
        key = request.form.get("api_key", "").strip()       # 메모리만
        year = request.form.get("year", "").strip()
        res = analyze_full(company_q, key, catalog)
        key = ""                                             # 즉시 폐기
        return render_template("results.html", company=company_q, result=res, year=year, n_cached=n_cached)

    # 하위호환: 루프13~18 그레이더가 POST /run 으로 결과 페이지를 렌더·스캔한다(같은 결과 뷰).
    @app.route("/run", methods=["POST"])
    def run():
        company_q = request.form.get("company", "").strip()
        key = request.form.get("api_key", "").strip()
        res = analyze_full(company_q, key, catalog)
        key = ""
        return render_template("results.html", company=company_q, result=res, year="", n_cached=n_cached)

    return app


def _open_browser(url: str):
    try:
        webbrowser.open(url)
    except Exception:  # noqa: BLE001
        pass


def find_free_port(preferred: int = 5050, span: int = 60) -> int:
    """PORT 미지정 시 빈 포트를 자동 탐색(5050~). 5000 고정으로 인한 다른 프로젝트와의 충돌을 회피한다.
    선호 범위가 모두 점유돼 있으면 OS 가 배정하는 임의 포트(bind 0)로 폴백. 실행 중 프로세스는 건드리지 않는다."""
    for p in range(preferred, preferred + span):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", p))   # SO_REUSEADDR 미설정 — 실제 점유 여부만 판단(Windows 오검출 방지)
                return p
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    try:
        import flask  # noqa: F401
    except ImportError:
        print("\n[!] Flask 가 설치돼 있지 않습니다:  python -m pip install flask\n"
              "  (start_windows.bat / start_unix.sh 는 자동 설치를 시도합니다.)\n", flush=True)
        sys.exit(1)
    host = "127.0.0.1"
    port = int(os.environ.get("PORT") or find_free_port())   # PORT 지정 시 그대로, 없으면 빈 포트 자동
    url = f"http://{host}:{port}/"
    application = create_app()                                # 카탈로그 로드까지 마친 뒤 브라우저를 연다(빈 화면 방지)
    print(f"\n  ▶ 브라우저에서 여세요:  {url}", flush=True)
    print(f"  disclosure-crosscheck 웹 실행기 · 포트 {port}(자동 선택, 5000 충돌 회피)", flush=True)
    print("  (콘솔을 닫으면 서버 종료. 캐시된 회사는 키 없이 즉시.)\n", flush=True)
    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(1.0, _open_browser, args=(url,)).start()
    application.run(host=host, port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
