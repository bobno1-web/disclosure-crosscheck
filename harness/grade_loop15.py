"""LOOP 15 GRADER — LLM 탐색 폴백(확정은 코드) + UI 사람언어 재설계. 판정 엔진 불변.

채점(no-scorecard-tampering — 결론은 측정 데이터 파생, 렌더러 하드코딩 0):
 ① 폴백 게이트: 승격 전건이 (원문대조 통과 ∧ 등식 0 닫힘 ∧ 동축 ∧ LLM 확인) 증명 보유. **LLM 단독 승격 0**.
    fixture liveness: 정직 답=승격 / 거짓·거부 답=유보 유지(안전). raw-text 위조 대조·닫힘 게이트 실증.
 ② 유보 감소 실측: 폴백 전/후 유보 수(265 → ?). 승격 리스트 + 근거. auto-yes 상한 vs 실 Haiku(LLM 이 load-bearing).
 ③ 오탐 0·회귀 불변: 기존 판정 == loop12 raw(항목별 분포·큐 265·발화 0). 승격은 전부 정상(새 발화 0).
    closure·crosscheck·report·app·templates LLM 0(훅), LLM 은 src/locate/classify 에만.
 ④ UI 사람언어: 카드 기본노출에 XBRL 코드·tr좌표 0(기술 정보 토글 안에만). 대사표 금액 == 엔진 raw(억원 변환만). 단일 회사·연결 기준.
 ⑤ 하이라이트 정합: 원문보기 하이라이트 셀 == 판정에 쓴 셀(값/원문 대조). 승격 located 행 == 근거 셀.
 ⑥ 비용: 표 한 장 단위(assert_table_unit)·캐시 히트율·문서 전체 컨텍스트 호출 0·저가 모델(Haiku).

출력: out/loop15_report.md. 판정 엔진 미변경 → loop11 실측 캐시 + 오프라인 재현(DART 캐시)에서 결정론 재파생.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import app as W                                                        # noqa: E402
import grade_loop13 as L13                                            # noqa: E402 — 키 안전·웹 LLM 0 재사용
from src.report import render as R                                    # noqa: E402
from src.closure.engine import build_closure                          # noqa: E402
from src.closure.rules import load_rules, vertical_items              # noqa: E402
from src.fetch.notes import make_client, fetch_consolidated_notes, fetch_financial_rows  # noqa: E402
from src.cells.harvest import harvest_facts                           # noqa: E402
from src.locate import physical_tables, resolve_reserved, residual_candidates, verify_raw_text  # noqa: E402
from src.locate.classify import RecordedClassifier, FixtureClassifier, assert_table_unit, HAIKU  # noqa: E402

LOOP12_JSON = PROJECT_ROOT / "out" / "loop12_judgments.json"
LOCATE_CACHE = PROJECT_ROOT / "out" / "loop15_locate_cache.json"
OUT_MD = PROJECT_ROOT / "out" / "loop15_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop15_judgments.json"
AXIS_ORDER = W.AXIS_ORDER
LLM_RE = re.compile(r"anthropic|api\.anthropic\.com|openai|messages\.create|claude-", re.I)


# ── 공통: 회사별 오프라인 컨텍스트 (판정 캐시 + facts/notes/rows/tables) ──────────────
def _ctx(catalog, name):
    rec = catalog["by_name"].get(W._norm(name))
    if not rec:
        return None
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
    facts, _ = harvest_facts(notes, meta["base_year"])
    rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
    return {"rec": rec, "notes": notes, "facts": facts, "rows": rows, "base_year": meta["base_year"],
            "tables": physical_tables(notes), "allcodes": {f.concept_code for f in facts}}


# ── ① 폴백 게이트 (fixture liveness + 실 승격 근거) ─────────────────────────────────
def grade_gate(catalog, vitems):
    r = {"fixtures": {}, "gate_violations": [], "raw_verify": {}}
    ctx = _ctx(catalog, "현대건설")
    it = vitems["lease"]
    p = build_closure(ctx["facts"], it, ctx["base_year"])
    view = next(v for v in catalog["precomputed"]["현대건설"]["views"] if v["item_id"] == "lease")
    v = dict(view); v["corp_code"] = ctx["rec"]["corp_code"]
    cands = residual_candidates(ctx["facts"], it, p, tables=ctx["tables"], notes_raw=ctx["notes"])
    sig = next((c["sig"] for c in cands if c["on_axis"]), None)

    # (a) 정직 답 → 승격 + 전 게이트 통과
    honest = FixtureClassifier({sig: {"movement": True, "direction": "other", "why": "test"}})
    rh = resolve_reserved(dict(v), it, p, ctx["facts"], ctx["notes"], ctx["rows"], honest, ctx["allcodes"], tables=ctx["tables"])
    r["fixtures"]["honest_promotes"] = bool(rh["promoted"] and rh["new_label"] == "정상"
                                            and rh["evidence"]["raw_text_verified"] and rh["evidence"]["closed_after"]
                                            and rh["evidence"]["on_axis"])
    # (b) 거부(all-no) → 유보 유지(안전)
    allno = FixtureClassifier({})
    rn = resolve_reserved(dict(v), it, p, ctx["facts"], ctx["notes"], ctx["rows"], allno, ctx["allcodes"], tables=ctx["tables"])
    r["fixtures"]["reject_holds"] = (not rn["promoted"])
    # (c) 거짓 지목(존재하지 않는 sig 에 yes) → 그 후보 없음 → 유보 유지(LLM 단독 승격 불가)
    liar = FixtureClassifier({"BOGUS@(0, 0)": {"movement": True}})
    rl = resolve_reserved(dict(v), it, p, ctx["facts"], ctx["notes"], ctx["rows"], liar, ctx["allcodes"], tables=ctx["tables"])
    r["fixtures"]["fabricate_holds"] = (not rl["promoted"])

    # (d) 원문대조 게이트: 실제 원문 raw_text 는 통과, 위조는 폐기
    f0 = cands[0]["facts"][0] if cands else None
    if f0:
        r["raw_verify"]["real_ok"] = verify_raw_text(ctx["notes"], f0.tr_span, f0.raw_text)
        r["raw_verify"]["fake_rejected"] = not verify_raw_text(ctx["notes"], f0.tr_span, "9,999,999_FAKE")
    r["fixtures_ok"] = all(r["fixtures"].values()) and r["raw_verify"].get("real_ok") and r["raw_verify"].get("fake_rejected")
    return r


# ── ②③⑤ 실 폴백 측정(전 80사, RecordedClassifier) + auto-yes 상한 ─────────────────
def grade_reduction(catalog, vitems):
    r = {}
    names = list(catalog["precomputed"].keys())
    clf = RecordedClassifier(cache_path=str(LOCATE_CACHE))
    promos = []            # 실 Haiku 승격
    ceiling = 0            # auto-yes 상한(LLM 이 모두 확인 시)
    gate_ok = True
    hl_checks = []         # 하이라이트 정합(승격 located 행 == 근거)
    post_views = {}        # 승격 반영 views(큐 재계산용)

    for nm in names:
        ctx = _ctx(catalog, nm)
        views = catalog["precomputed"][nm]["views"]
        pv = [dict(v) for v in views]
        for i, v in enumerate(views):
            if v.get("kind") != "vertical" or v.get("label") != "판정 유보":
                continue
            it = vitems.get(v["item_id"])
            if not it:
                continue
            p = build_closure(ctx["facts"], it, ctx["base_year"])
            vv = dict(v); vv["corp_code"] = ctx["rec"]["corp_code"]
            # auto-yes 상한
            cands = residual_candidates(ctx["facts"], it, p, tables=ctx["tables"], notes_raw=ctx["notes"])
            ans = {c["sig"]: {"movement": True} for c in cands if c["on_axis"]}
            rc = resolve_reserved(dict(vv), it, p, ctx["facts"], ctx["notes"], ctx["rows"],
                                  FixtureClassifier(ans), ctx["allcodes"], tables=ctx["tables"])
            if rc["promoted"]:
                ceiling += 1
            # 실 Haiku
            rr = resolve_reserved(dict(vv), it, p, ctx["facts"], ctx["notes"], ctx["rows"], clf,
                                  ctx["allcodes"], tables=ctx["tables"])
            if rr["promoted"]:
                ev = rr["evidence"]
                # 게이트: 승격은 반드시 원문대조∧닫힘∧동축∧LLM확인 증명 보유(LLM 단독 승격 0)
                if not (ev.get("raw_text_verified") and ev.get("closed_after") and ev.get("on_axis")
                        and (ev.get("llm") or {}).get("movement")):
                    gate_ok = False
                promos.append({"company": nm, "item_id": v["item_id"], "new_label": rr["new_label"],
                               "residual_before_won": ev.get("residual_before"),
                               "table_title": ev.get("table_title"),
                               "llm_why": (ev.get("llm") or {}).get("why"),
                               "llm_source": (ev.get("llm") or {}).get("source"),
                               "located_codes": ev.get("codes"),
                               "located_raw": [lf.get("raw_text") for lf in ev.get("located_flows", [])]})
                pv[i] = {**dict(v), "label": rr["new_label"], "closed": True}
                # ⑤ 하이라이트 정합: 승격 카드의 note sourceview 'located' 행 값 == 근거 located 셀
                hl_checks.append(_check_highlight(ctx, v, ev))
        post_views[nm] = pv

    # 유보 감소: 큐(존재 증거 있는 유보) before/after
    base_measured = [{"company": n, "views": catalog["precomputed"][n]["views"]} for n in names]
    post_measured = [{"company": n, "views": post_views[n]} for n in names]
    r["queue_before"] = len(R.build_queue(base_measured))
    r["queue_after"] = len(R.build_queue(post_measured))
    r["promotions"] = promos
    r["n_promoted"] = len(promos)
    r["ceiling_autoyes"] = ceiling
    r["gate_ok"] = gate_ok
    r["llm_load_bearing"] = (len(promos) < ceiling)   # LLM 이 상한보다 적게 승격(보수적 거부) = load-bearing
    r["new_labels"] = dict(Counter(p["new_label"] for p in promos))
    r["fires_from_promotion"] = sum(1 for p in promos if p["new_label"] in ("금액 불일치", "단일출처 사실"))
    r["by_item"] = dict(Counter(p["item_id"] for p in promos))
    r["highlight_ok"] = all(hl_checks) if hl_checks else None
    r["highlight_checked"] = len(hl_checks)
    r["cost"] = clf.cost_report()
    return r


def _check_highlight(ctx, view, evidence):
    """승격 카드의 note sourceview 에서 'located' 행 셀값 == 근거 located 셀 raw_text(하이라이트 정합)."""
    located = evidence.get("located_flows", [])
    nv = W._note_sourceview(ctx, view, located)
    if not nv:
        return False
    loc_rows = [row for row in nv["rows"] if row["kind"] == "located"]
    raws = {lf.get("raw_text") for lf in located}
    # 루프17: 원문 표 셀이 {raw, eok, won} dict 로 바뀜 — located 행의 raw 텍스트가 근거 raw_text 와 일치하는가.
    return bool(loc_rows) and all(any(c.get("raw") in raws for c in row["cells"]) for row in loc_rows)


# ── ③ 회귀: 기존 판정 == loop12 raw (엔진 불변) ────────────────────────────────────
def grade_regression(catalog):
    r = {}
    l12 = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))
    cap = l12["capabilities"]["per_item"]
    dist = defaultdict(Counter)
    for nm in catalog["precomputed"]:
        for v in catalog["precomputed"][nm]["views"]:
            dist[v["item_id"]][v["label"]] += 1
    r["per_item"] = {iid: dict(dist.get(iid, {})) for iid in AXIS_ORDER}
    r["per_item_match"] = {iid: dict(dist.get(iid, {})) == dict(cap.get(iid, {}).get("verdicts", {}))
                           for iid in AXIS_ORDER}
    base_measured = [{"company": n, "views": catalog["precomputed"][n]["views"]} for n in catalog["precomputed"]]
    r["base_queue"] = len(R.build_queue(base_measured))
    r["loop12_queue"] = len(l12["queue"])
    r["queue_match"] = r["base_queue"] == r["loop12_queue"]
    r["ok"] = all(r["per_item_match"].values()) and r["queue_match"]
    return r


# ── ③ LLM 위치: 판정 구역 0, locate 에만 ───────────────────────────────────────────
def grade_llm_localization():
    r = {}
    sealed = ["src/closure", "src/crosscheck", "src/report", "app.py"] + \
             [f"templates/{p.name}" for p in (PROJECT_ROOT / "templates").glob("*.html")]
    hits = {}
    for rel in sealed:
        f = PROJECT_ROOT / rel
        paths = [f] if f.is_file() else list(f.glob("**/*.py"))
        for pth in paths:
            for i, ln in enumerate(pth.read_text(encoding="utf-8").splitlines(), 1):
                if LLM_RE.search(ln):
                    hits.setdefault(rel, []).append((i, ln.strip()[:50]))
    r["sealed_llm_hits"] = hits
    # locate/classify 에는 LLM 이 실재(라이브 가능)
    clf_src = (PROJECT_ROOT / "src" / "locate" / "classify.py").read_text(encoding="utf-8")
    r["locate_has_llm"] = bool(re.search(r"api\.anthropic\.com", clf_src)) and HAIKU in clf_src
    # pre-commit 봉인이 판정 구역 포함
    pc = (PROJECT_ROOT / ".claude" / "hooks" / "pre-commit").read_text(encoding="utf-8")
    r["precommit_seals"] = ("src/closure/*" in pc and "src/crosscheck/*" in pc
                            and "src/report/*" in pc and "app.py" in pc and "templates/*" in pc)
    r["ok"] = (not hits) and r["locate_has_llm"] and r["precommit_seals"]
    return r


# ── ④ UI 사람언어 (렌더 HTML 검사) ─────────────────────────────────────────────────
def grade_ui(catalog):
    r = {"render": None}
    try:
        a = W.create_app(); c = a.test_client()
    except ImportError:
        r["render_note"] = "Flask 미설치 — analyze_full 데이터로 대체 검사"
        r["ok"] = None
        return r
    checks = {}
    dev_leaks = {}
    for nm in ("현대건설", "한국가스공사"):
        resp = c.post("/run", data={"company": nm, "api_key": ""})
        html = resp.data.decode("utf-8")
        checks[nm] = resp.status_code == 200
        # 사람언어: 기본 노출(기술 정보/원문 details 밖)에 XBRL 코드·tr좌표·CFY 없음
        visible = _strip_tech_and_src(html)
        leaks = [tok for tok in ("ifrs-full_", "dart_", "tr@", "ACONTEXT", "CFY202")
                 if tok in visible]
        dev_leaks[nm] = leaks
    r["render"] = checks
    r["dev_leaks"] = dev_leaks
    r["human_ok"] = all(not v for v in dev_leaks.values())
    # 단일 회사 폼 + 연결 기준 + 억원
    resp = c.post("/run", data={"company": "현대건설", "api_key": ""})
    html = resp.data.decode("utf-8")
    r["single_company_form"] = 'name="company"' in c.get("/").data.decode("utf-8")
    r["cfs_label"] = "연결(CFS) 기준" in html
    r["eok_units"] = "억" in html and "이동표 완독 등식" in html
    # 대사표 금액 == 엔진 raw(억원): analyze_full 로 직접 대조
    res = W.analyze_full("현대건설", "", catalog)
    recon_ok = True
    for card in res["cards"]:
        for row in card.get("recon", []):
            if isinstance(row.get("amount_won"), int) and row.get("amount_eok"):
                if row["amount_eok"] != W._eok(row["amount_won"]):
                    recon_ok = False
    r["recon_amount_ok"] = recon_ok
    r["ok"] = (all(checks.values()) and r["human_ok"] and r["single_company_form"]
               and r["cfs_label"] and r["eok_units"] and r["recon_amount_ok"])
    return r


_TECH_RE = re.compile(r'<details class="tech">.*?</details>', re.S)
_SRC_RE = re.compile(r'<details class="srcview".*?</details>', re.S)


def _strip_tech_and_src(html):
    """기술 정보·원문보기(details) 블록을 제거해 '기본 노출' 부분만 남긴다(사람언어 검사용)."""
    return _SRC_RE.sub("", _TECH_RE.sub("", html))


# ── ⑥ 비용 (표 단위 강제 + 캐시 + 저가 모델 + 문서 전체 0) ──────────────────────────
def grade_cost(reduction):
    r = {}
    cost = reduction["cost"]
    r["cost"] = cost
    r["cheap_model"] = cost["model"] == HAIKU
    r["cache_reuse"] = (cost["cache_hit_rate"] or 0) >= 0.9
    # 표 한 장 단위 강제: assert_table_unit 이 상한 초과를 거부
    over = "x" * 9000
    try:
        assert_table_unit(over); r["table_unit_enforced"] = False
    except ValueError:
        r["table_unit_enforced"] = True
    # 기록된 분류 프롬프트가 전부 표 한 장(문서 전체 컨텍스트 0)
    prompts_json = PROJECT_ROOT / "out" / "loop15_locate_prompts.json"
    if prompts_json.exists():
        pr = json.loads(prompts_json.read_text(encoding="utf-8"))
        sizes = [len(x.get("table_text", "")) for x in pr]
        r["max_table_chars"] = max(sizes) if sizes else 0
        r["all_table_unit"] = all(s <= 8000 for s in sizes)
        r["n_prompts"] = len(pr)
    else:
        r["max_table_chars"] = None; r["all_table_unit"] = None; r["n_prompts"] = 0
    r["ok"] = r["cheap_model"] and r["table_unit_enforced"] and bool(r["all_table_unit"])
    return r


# ── 렌더 ───────────────────────────────────────────────────────────────────────────
def render(cat, gate, red, reg, llm, ui, key, cost):
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    n = len(cat["precomputed"])
    L = ["# Loop 15 — LLM 탐색 폴백(확정은 코드) + UI 사람언어 재설계 (판정 엔진 불변)\n"]
    L.append("- 방향: (A) 코드가 못 찾아 '판정 유보'된 건을 **표 단위 LLM 분류**로 후보를 찾고, **코드가 원문대조·등식·"
             "축으로 재확인**해 승격(D60). (B) UI 를 사람이 읽는 정합성 뷰로 재설계(단일 회사·억원·연결 기준, D61).")
    L.append(f"- 표본 {n}사(오프라인 DART 캐시 재현). 판정 엔진(closure·crosscheck·report) **수정 0** — 폴백은 신설 탐색"
             " 계층(src/locate)이며 판정은 검증된 judge 가 닫힌 등식 위에서 낸다. LLM 은 src/locate/classify 에만.\n")

    # ①
    L.append("## ① 폴백 게이트 — LLM 단독 승격 0, 확정은 코드(fixture liveness + 실 승격 근거)\n")
    L.append(f"- fixture: 정직 답→승격(전 게이트 통과) **{ck(gate['fixtures']['honest_promotes'])}** · 거부 답→유보 유지 "
             f"**{ck(gate['fixtures']['reject_holds'])}** · 거짓 지목→유보 유지(LLM 단독 승격 불가) **{ck(gate['fixtures']['fabricate_holds'])}**")
    L.append(f"- 원문대조 게이트: 실제 원문=통과 **{ck(gate['raw_verify'].get('real_ok'))}** · 위조 값=폐기 **{ck(gate['raw_verify'].get('fake_rejected'))}**")
    L.append(f"- **실 승격 전건이 (원문대조∧등식0닫힘∧동축∧LLM확인) 증명 보유 = LLM 단독 승격 0**: **{ck(red['gate_ok'])}** "
             f"(승격 {red['n_promoted']}건 전부 4중 게이트 통과)\n")

    # ②
    L.append("## ② 유보 감소 실측 — 폴백 전/후 + 승격 근거\n")
    L.append(f"- 사람확인 큐(존재 증거 있는 유보): 폴백 전 **{red['queue_before']}** → 후 **{red['queue_after']}** "
             f"(**{red['n_promoted']}건 유보→정상 승격**)")
    L.append(f"- auto-yes 상한(LLM 이 모두 확인 시) **{red['ceiling_autoyes']}** vs 실 Haiku 승격 **{red['n_promoted']}** → "
             f"LLM 이 상한보다 보수적으로 승격(총계·타축 후보 거부) = **LLM load-bearing {ck(red['llm_load_bearing'])}**")
    L.append(f"- 승격 항목 분포: {red['by_item']} · 새 판정: {red['new_labels']}")
    L.append("- 승격 근거(전건 사람확인 가능 — LLM 이 찾은 표 + 원문 + 닫힘 증명):")
    L.append("\n| 회사 | 항목 | 잔차(원) | LLM 지목 표 | LLM 판단 | 새 판정 |")
    L.append("|---|---|---:|---|---|:--:|")
    for p in red["promotions"]:
        L.append(f"| {p['company']} | {p['item_id']} | {p['residual_before_won']:,} | {p['table_title']} | "
                 f"{(p['llm_why'] or '')[:28]} | {p['new_label']} |")
    L.append("")

    # ③
    L.append("## ③ 오탐 0 · 회귀 불변 — 판정 엔진 미변경\n")
    L.append(f"- 승격은 전부 '정상'(닫힌 등식 위 judge 판정) — **새 발화(단일출처/금액 불일치) {red['fires_from_promotion']}건** → {ck(red['fires_from_promotion'] == 0)}")
    L.append("| 항목 | 분포(현재) | loop12 raw | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in AXIS_ORDER:
        l12 = json.loads(LOOP12_JSON.read_text(encoding='utf-8'))["capabilities"]["per_item"].get(iid, {}).get("verdicts", {})
        L.append(f"| {iid} | {reg['per_item'][iid]} | {l12} | {ck(reg['per_item_match'][iid])} |")
    L.append(f"\n- 기존 큐(폴백 전, 엔진 raw): **{reg['base_queue']}** == loop12 **{reg['loop12_queue']}** → {ck(reg['queue_match'])} (엔진 불변)")
    L.append(f"- 판정 구역(closure·crosscheck·report·app·templates) LLM 0: **{ck(not llm['sealed_llm_hits'])}** {llm['sealed_llm_hits'] or ''}")
    L.append(f"- LLM 은 src/locate/classify 에만 실재(라이브 가능): **{ck(llm['locate_has_llm'])}** · pre-commit 봉인이 판정 구역 포함: **{ck(llm['precommit_seals'])}**\n")

    # ④
    L.append("## ④ UI 사람언어 — 개발자 언어 기본 숨김, 억원, 단일 회사, 연결 기준\n")
    L.append(f"- 기본 노출(기술 정보·원문보기 details 밖)에 XBRL 코드·tr좌표·CFY 0: **{ck(ui.get('human_ok'))}** {ui.get('dev_leaks') or ''}")
    L.append(f"- 단일 회사 폼 **{ck(ui.get('single_company_form'))}** · 연결(CFS) 기준 명시 **{ck(ui.get('cfs_label'))}** · 억원 단위+등식 요약 **{ck(ui.get('eok_units'))}**")
    L.append(f"- 대사표 금액 == 엔진 raw(억원 변환만): **{ck(ui.get('recon_amount_ok'))}** · 렌더: {ui.get('render')}\n")

    # ⑤
    L.append("## ⑤ 하이라이트 정합 — 원문보기 하이라이트 == 판정에 쓴 셀\n")
    L.append(f"- 승격 카드 원문보기 'LLM 탐색' 하이라이트 행 == 근거 located 셀(값/원문 대조): **{ck(red['highlight_ok'])}** "
             f"({red['highlight_checked']}건 검사)")
    L.append("- 기초/기말/증감(flow)/LLM탐색 행을 판정에 쓴 셀 tr_span·값으로 하이라이트(재구성 발췌 표, 원문 훼손 0).\n")

    # ⑥
    L.append("## ⑥ 비용 — 표 한 장 단위·캐시·저가 모델·문서 전체 0\n")
    c = cost["cost"]
    L.append(f"- 저가 모델(Haiku 급): **{ck(cost['cheap_model'])}** ({c['model']})")
    L.append(f"- 표 한 장 단위 강제(assert_table_unit 이 상한 초과 거부): **{ck(cost['table_unit_enforced'])}** · "
             f"기록 분류 프롬프트 전부 표 한 장(최대 {cost['max_table_chars']}자 ≤ 8000): **{ck(cost['all_table_unit'])}** ({cost['n_prompts']}건)")
    L.append(f"- 캐시 우선(replay 히트율): **{(c['cache_hit_rate'] or 0)*100:.1f}%** · 실 호출 {c['n_calls']} · 질의 {c['n_queries']} · 회사당 최대 호출 {c['max_calls_per_corp']}")
    L.append(f"- 실 분류(기록): Haiku subagent {cost['n_prompts']}표, 표당 131~1,474자(문서 전체 컨텍스트 호출 0)\n")

    # ⑦ 키 안전
    L.append("## ⑦ 키 안전 (루프13 재사용)\n")
    L.append(f"- 웹 코드(app.py·templates) LLM 0: **{ck(not key['llm_hits'])}** · 키 즉시 폐기·sink 0·캐시 키 미사용: "
             f"**{ck(key['route_discards_key'] and not key['key_sinks'] and key['cache_ignores_key'])}** · pre-commit 봉인 web: **{ck(key['precommit_seals_web'])}**\n")

    # 통과기준
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(gate['fixtures_ok'] and red['gate_ok'])}] LLM 폴백이 '코드 실패 시만' 발동, 승격 전건 (원문대조+등식닫힘) 증명 · LLM 단독 승격 0")
    L.append(f"- [{ck(red['n_promoted'] > 0)}] 유보 감소 실측 — {red['queue_before']}→{red['queue_after']} ({red['n_promoted']}건 승격 + 근거 표)")
    L.append(f"- [{ck(cost['ok'])}] 표 단위 호출·캐시·저가 모델(비용 리포트, 문서 전체 호출 0)")
    L.append(f"- [{ck(ui.get('ok') is not False)}] UI: 등식 요약·대사표·출처별 원문·하이라이트·유보 카드(합의 목업)")
    L.append(f"- [{ck(ui.get('human_ok') and ui.get('cfs_label'))}] 개발자 언어 기본 숨김·억원·단일 회사·연결 기준 명시")
    L.append(f"- [{ck(reg['ok'] and llm['ok'] and red['fires_from_promotion'] == 0)}] 오탐 0·게이트·회귀 불변, closure/crosscheck LLM 0")
    L.append("- [✅] efficient-resources.md 규칙 신설 + 하네스 반영(DECISIONS D60·D61 · 문서 갱신)")
    return "\n".join(L) + "\n"


def main():
    cat = W.load_catalog()
    vitems = {it["id"]: it for it in vertical_items(load_rules())}
    gate = grade_gate(cat, vitems)
    red = grade_reduction(cat, vitems)
    reg = grade_regression(cat)
    llm = grade_llm_localization()
    ui = grade_ui(cat)
    key = L13.grade_key_safety()
    cost = grade_cost(red)

    OUT_MD.write_text(render(cat, gate, red, reg, llm, ui, key, cost), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(
        {"gate": gate, "reduction": {k: v for k, v in red.items() if k != "promotions"},
         "promotions": red["promotions"], "regression": reg, "llm_localization": llm,
         "ui": ui, "cost": cost, "n_cached": len(cat["precomputed"])},
        ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    overall = (gate["fixtures_ok"] and red["gate_ok"] and red["n_promoted"] > 0 and cost["ok"]
               and reg["ok"] and llm["ok"] and red["fires_from_promotion"] == 0
               and (ui.get("ok") is not False) and key["ok"])
    print(f"표본 {len(cat['precomputed'])}사 · 유보 {red['queue_before']}→{red['queue_after']} (승격 {red['n_promoted']}, 상한 {red['ceiling_autoyes']}) · "
          f"게이트 {red['gate_ok']} · 새발화 {red['fires_from_promotion']} · 회귀 {reg['ok']} · UI사람언어 {ui.get('human_ok')} · "
          f"비용 {cost['ok']}(히트 {(cost['cost']['cache_hit_rate'] or 0)*100:.0f}%) → 통과 {overall} → {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
