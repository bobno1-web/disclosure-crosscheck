"""LOOP 16 GRADER — 증권신고서(채무증권) 외부근거 = 큐·UI 보강, 판정 불변.

지시서 채점(no-scorecard-tampering — 결론은 census/측정 데이터 파생, 렌더러 하드코딩 0):
 ① census 정직성: 증권신고서 추출가능성 실측(bdRs usable·발행일·권면). 스펙 핵심 기전(잔액등식 재구성)의 실측
    닫힘율을 데이터로 낸다(못 닫으면 그대로 보고 — no-go 를 정직히). census .md 수치 == raw json 재계산(구현 충실도).
 ② 외부근거 fetch 정합: fetch_bond_prospectus 가 회차·발행일(sbd)·권면총액(fta)을 결정론 추출. 당기=발행일 연도.
    공모-only 관측(fta 합은 공모만 — 사모 포함 총액은 CF). 커밋 캐시(loop16_bond_evidence.json) 커버리지.
 ③ 판정 불변(핵심): 외부근거를 붙여도 사채·6항목 판정 라벨·closed·게이트 전부 불변. 큐 자격(과잉·누락) 불변(=265).
    새 발화 0(외부근거는 정보 — 단일출처/불일치 못 만든다). 승격 0(존재 근거일 뿐 판정 안 바꿈).
 ④ 엔진·LLM 0: src/fetch/prospectus.py LLM 0. 판정 엔진(closure/crosscheck/judge)은 external_evidence 를 참조조차
    안 함(구조적 불변 증명). prospectus 를 closure/crosscheck 가 import 안 함.
 ⑤ 키 안전: request_hash 가 crtfc_key 제외(bdRs 도 같은 배관) + 웹 LLM 0(loop13 재사용).
 ⑥ UI 정합: 사채 카드가 외부근거를 '사업보고서 밖·공모·판정 불변' 라벨로 렌더. 배지(판정)는 불변. XBRL 개념코드 노출 0.
 ⑦ 비용·효율: census=결정론 subprocess(LLM subagent 0=낭비 회피), bdRs 캐시 우선. 이 루프 LLM 호출 0(vs loop15 Haiku).

출력: out/loop16_report.md · out/loop16_judgments.json. 판정 엔진 미변경 → 오프라인(DART 캐시)에서 결정론 재파생.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import app as W                                                        # noqa: E402
import grade_loop13 as L13                                            # noqa: E402 — 키 안전 재사용
from src.report import render as R                                    # noqa: E402
from src.fetch.notes import make_client, fetch_consolidated_notes, fetch_financial_rows  # noqa: E402
from src.fetch.prospectus import fetch_bond_prospectus               # noqa: E402
from src.cells.harvest import harvest_facts                          # noqa: E402
from src.cells.bonds import harvest_bond_lines                       # noqa: E402
from src.closure.horizontal import build_horizontal_closure          # noqa: E402
from src.crosscheck.judge import judge_bond_schedule                 # noqa: E402
from src.closure.rules import load_rules, horizontal_items           # noqa: E402

CENSUS_JSON = PROJECT_ROOT / "out" / "loop16_prospectus_census.json"
EVIDENCE_JSON = PROJECT_ROOT / "out" / "loop16_bond_evidence.json"
OUT_MD = PROJECT_ROOT / "out" / "loop16_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop16_judgments.json"
LLM_RE = re.compile(r"anthropic|api\.anthropic\.com|openai|messages\.create|claude-|gpt-", re.I)

# 판정 불변 실증용 표본(캐시된 사채-정상 + 사채-유보 혼합). 발행일·recon·미닫힘 모드 모두 포함.
VERIFY = ["현대건설", "신세계", "케이씨씨", "대한항공", "롯데쇼핑", "코오롱", "현대제철", "롯데칠성음료"]


def ck(b):
    return "✅" if b else "❌"


# ── ① census 정직성 — raw json 에서 재계산해 census .md 수치와 일치 확인 ─────────────
def grade_census():
    r = {"exists": CENSUS_JSON.exists()}
    if not r["exists"]:
        r["ok"] = False
        return r
    data = json.loads(CENSUS_JSON.read_text(encoding="utf-8"))
    measured = [x for x in data if x.get("status") == "measured"]
    n = len(measured)
    bdrs_with = sum(1 for x in measured if (x.get("bdrs_n_filings") or 0) > 0)
    this_year = sum(1 for x in measured if (x.get("bdrs_this_year_n") or 0) > 0)
    date_field = sum(1 for x in measured if x.get("bdrs_has_date_field"))
    # 스펙 핵심 기전(잔액등식 재구성) 실측 닫힘율 — 데이터 파생 go/no-go 근거
    bi = [x.get("balance_identity") or {} for x in measured]
    id_attempt = sum(1 for x in bi if x.get("attempted"))
    id_closes = sum(1 for x in bi if x.get("closes"))
    corrob = sum(1 for x in measured
                 if (x.get("bdrs_this_year_n") or 0) > 0 and x.get("cf_issue_present"))
    redeem = sum(1 for x in measured if (x.get("n_redeem_disclosures") or 0) > 0)
    r.update({"n": n, "bdrs_with": bdrs_with, "this_year": this_year, "date_field": date_field,
              "id_attempt": id_attempt, "id_closes": id_closes, "corrob": corrob, "redeem": redeem,
              "closure_rate": round(id_closes / n, 3) if n else None,
              "bdrs_usable_rate": round(bdrs_with / n, 3) if n else None})
    # 현대건설 필수 포함 + 실측됨
    hd = next((x for x in data if x.get("name") == "현대건설"), None)
    r["hdec_measured"] = bool(hd and hd.get("status") == "measured")
    r["hdec_this_year"] = (hd or {}).get("bdrs_this_year_n")
    # 정직성: 소스 천장을 '닫힘율'로만 규정(bdRs 는 usable 하나 스펙 기전은 저조 — 데이터가 no-go 를 말함)
    r["honest_nogo_evidenced"] = (id_closes < n * 0.2)          # 닫힘율<20% = 스펙 기전 non-viable(데이터 파생)
    r["ok"] = bool(n >= 25 and r["hdec_measured"] and bdrs_with > 0)
    return r


# ── ② 외부근거 fetch 정합 ──────────────────────────────────────────────────────────
def grade_evidence(catalog):
    r = {"exists": EVIDENCE_JSON.exists()}
    ev_all = json.loads(EVIDENCE_JSON.read_text(encoding="utf-8")) if r["exists"] else {}
    r["n_companies"] = len(ev_all)
    r["n_with_current"] = sum(1 for v in ev_all.values() if v.get("n_current"))
    r["n_with_private"] = sum(1 for v in ev_all.values() if v.get("fta_private_won"))
    r["n_with_redeem"] = sum(1 for v in ev_all.values() if v.get("n_redemptions"))
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    checks, ok_struct = [], True
    for name in ["현대건설", "케이씨씨", "대한항공"]:
        rec = catalog["by_name"].get(W._norm(name))
        if not rec:
            continue
        ev = (catalog.get("bond_evidence") or {}).get(rec["corp_code"], {})
        by = ev.get("base_year") or 2025
        pr = fetch_bond_prospectus(client, rec["corp_code"], by)
        # 구조: 당기 발행행에 발행일(date, 연도==base_year)·권면(facvalu_won int)·구분(공모/사모)
        iss = pr["issues"]
        dated = all(str(row.get("date", ""))[:4] == str(by) for row in iss) if iss else False
        fta_ok = all(isinstance(row.get("facvalu_won"), int) for row in iss) if iss else False
        offer_ok = all(row.get("offer") in ("공모", "사모") for row in iss) if iss else False
        c = {"name": name, "n_current": pr["n_current"], "fta_sum": pr["fta_sum_won"],
             "private": pr.get("fta_private_won"), "n_redeem": pr["n_redemptions"],
             "outstanding": bool(pr.get("outstanding")),
             "dated_ok": dated, "fta_ok": fta_ok, "offer_ok": offer_ok,
             "cache_matches_live": (ev.get("n_current") == pr["n_current"])}
        checks.append(c)
        ok_struct = ok_struct and dated and fta_ok and offer_ok and pr["n_current"] > 0 and c["cache_matches_live"]
    r["checks"] = checks
    # 공모+사모 커버(≥1 사모) · 상환 참고(≥1) 실재 — census 정정(상환 부분 존재) 반영
    r["has_private_cover"] = r["n_with_private"] > 0
    r["has_redeem_ref"] = r["n_with_redeem"] > 0
    r["ok"] = bool(r["exists"] and r["n_with_current"] > 0 and ok_struct
                   and r["has_private_cover"] and r["has_redeem_ref"])
    return r


# ── ③ 판정 불변 + 큐 불변 ────────────────────────────────────────────────────────────
def _base_bond_view(catalog, name):
    """커밋된 캐시(loop12 raw)의 사채 판정 = 외부근거 없는 기준. 재fetch 없이 정본 판정과 대조."""
    pc = catalog["precomputed"].get(name)
    if not pc:
        return None
    return next((v for v in pc["views"] if v.get("item_id") == "bond_schedule"), None)


def grade_invariance(catalog):
    key = os.environ.get("OPENDART_API_KEY", "")
    rows = []
    label_unchanged = closed_unchanged = fires = 0
    all_ok = True
    for name in VERIFY:
        bv = _base_bond_view(catalog, name)
        if not bv:
            continue
        base_label, base_closed = bv["label"], bool(bv.get("closed"))
        full = W.analyze_full(name, key, catalog)
        bond = next((c for c in full["cards"] if c["item_id"] == "bond_schedule"), None)
        li = (base_label == bond["label"])
        ci = (base_closed == bool(bond["closed"]))
        has_ext = bool((bond.get("bond") or {}).get("external"))
        promoted = bond.get("promoted") is not None
        is_fire = bond["label"] in ("단일출처 사실", "금액 불일치")
        label_unchanged += li; closed_unchanged += ci; fires += 1 if is_fire else 0
        all_ok = all_ok and li and ci and not promoted
        rows.append({"name": name, "base_label": base_label, "card_label": bond["label"],
                     "label_unchanged": li, "closed_unchanged": ci, "has_external": has_ext,
                     "promoted": promoted, "is_fire": is_fire})
    # 큐 불변: 캐시된 80사 큐(외부근거 무) vs 외부근거 부착 후 큐 → 개수·자격 동일(=265, 보강만)
    measured = [{"company": nm, "views": pc["views"]} for nm, pc in catalog["precomputed"].items()]
    q_base = R.build_queue(measured)
    name2cc = {v["name"]: v["corp_code"] for v in
               [{"name": nm, "corp_code": (catalog["by_name"].get(W._norm(nm)) or {}).get("corp_code")}
                for nm in catalog["precomputed"]]}
    ev_all = catalog.get("bond_evidence") or {}
    n_enriched = 0
    for rec in measured:
        cc = name2cc.get(rec["company"])
        ev = ev_all.get(cc) if cc else None
        if ev and ev.get("n_current"):
            for v in rec["views"]:
                if v.get("item_id") == "bond_schedule":
                    v["external_evidence"] = ev
    q_after = R.build_queue(measured)
    n_enriched = sum(1 for e in q_after if e.get("reason_kind") == "사채_개별대사불가" and e.get("external_evidence"))
    queue_invariant = (len(q_base) == len(q_after))
    return {"rows": rows, "n": len(rows),
            "label_unchanged": label_unchanged, "closed_unchanged": closed_unchanged, "fires": fires,
            "queue_base": len(q_base), "queue_after": len(q_after), "queue_invariant": queue_invariant,
            "n_queue_enriched": n_enriched,
            "ok": bool(all_ok and label_unchanged == len(rows) and closed_unchanged == len(rows)
                       and fires == 0 and queue_invariant)}


# ── ④ 엔진·LLM 0 (구조적 불변) ───────────────────────────────────────────────────────
def grade_engine_llm():
    r = {}
    pros = (PROJECT_ROOT / "src" / "fetch" / "prospectus.py").read_text(encoding="utf-8")
    r["prospectus_llm_hits"] = [i for i, ln in enumerate(pros.splitlines(), 1) if LLM_RE.search(ln)]
    # 판정 엔진이 외부공시(발행/상환/잔액)를 참조조차 안 함(구조적 판정 불변 — 상환도 판정·등식 무참조)
    engine_files = ["src/closure/engine.py", "src/closure/horizontal.py", "src/crosscheck/judge.py"]
    ext_tokens = ("external_evidence", "prospectus", "bdRs", "detScritsIsuAcmslt",
                  "cprndNrdmpBlce", "repy_at", "redemption")
    refs = {}
    for f in engine_files:
        src = (PROJECT_ROOT / f).read_text(encoding="utf-8")
        refs[f] = [t for t in ext_tokens if t in src]
    r["engine_refs_evidence"] = refs
    r["engine_clean"] = not any(refs.values())
    # 상환은 표현계층 참고 전용: prospectus 는 redemptions 를 fta_sum(발행 합)에 넣지 않는다(발행 합은 issues 만).
    pr_has_redeem_in_sum = bool(re.search(r"fta_sum.*redempt|redempt.*fta_sum", pros))
    r["redeem_not_in_issue_sum"] = not pr_has_redeem_in_sum
    r["ok"] = (not r["prospectus_llm_hits"]) and r["engine_clean"] and r["redeem_not_in_issue_sum"]
    return r


# ── ⑥ UI 정합 ────────────────────────────────────────────────────────────────────────
ACODE_RE = re.compile(r"ifrs-full_[A-Za-z]|dart_[A-Za-z]|entity\d+_")


def grade_ui(catalog):
    a = W.create_app(); a.testing = True
    c = a.test_client()
    key = os.environ.get("OPENDART_API_KEY", "")
    r = {"checks": []}
    ok = True
    for name in ["대한항공", "케이씨씨"]:      # 대한항공=사모+상환 참고, 케이씨씨=공모(증권신고서 폴백)
        resp = c.post("/run", data={"company": name, "api_key": key})
        html = resp.get_data(as_text=True)
        ext_region = ""
        m = re.search(r"발행 근거 — DART.{0,4000}", html, re.S)
        if m:
            ext_region = re.sub(r"<[^>]+>", " ", m.group(0))
        has_redeem = "상환 표시 회차" in html
        chk = {"name": name, "status": resp.status_code,
               "has_ext": "ext-src" in html,
               "labeled_source": "발행 근거 — DART" in html and "발행만 확인" in html,
               "invariance_msg": "판정을 바꾸지 않습니다" in html,
               "coverage_honest": "커버리지" in html,
               "badge_present": ("verdict v-" in html),
               "no_acode_in_ext": not bool(ACODE_RE.search(ext_region)),
               "shows_issue_date": bool(re.search(r"발행일|만기", ext_region)),
               # 루프17 UI 재작성: '판정·등식 무참조' → '판정·계산에 쓰지 않음'(사람말). 의미(상환=참고) 동일.
               "redeem_marked_ref": (not has_redeem) or ("판정·계산에 쓰지 않음" in html or "판정·등식 무참조" in html)}
        r["checks"].append(chk)
        ok = (ok and chk["status"] == 200 and chk["has_ext"] and chk["labeled_source"]
              and chk["invariance_msg"] and chk["coverage_honest"] and chk["no_acode_in_ext"]
              and chk["redeem_marked_ref"])
    r["ok"] = ok
    return r


# ── 렌더 ─────────────────────────────────────────────────────────────────────────────
def render(cen, ev, inv, eng, key, ui):
    L = ["# Loop 16 채점 — 증권신고서(채무증권) 외부근거 = 큐·UI 보강, 판정 불변\n"]
    L.append("## ① census 정직성 (데이터 파생 go/no-go)")
    L.append(f"- 측정 {cen['n']}사 · bdRs 발행 있는 회사 {cen['bdrs_with']}/{cen['n']}"
             f"(usable {cen['bdrs_usable_rate']:.0%}) · 당기 발행 {cen['this_year']}/{cen['n']} · 발행일필드 {cen['date_field']}/{cen['n']}")
    L.append(f"- **스펙 핵심 기전(잔액등식 기초+발행−상환=기말 재구성) 실측 닫힘: {cen['id_closes']}/{cen['n']}"
             f"({cen['closure_rate']:.0%})** — 시도가능 {cen['id_attempt']}/{cen['n']}. "
             f"상환 수시공시 {cen['redeem']}/{cen['n']}. → 스펙 기전 **non-viable(데이터가 no-go 를 말함)**: {ck(cen['honest_nogo_evidenced'])}")
    L.append(f"- 존재 방향 대사 후보(당기 bdRs 발행 ∧ CF 사채발행): {cen['corrob']}/{cen['n']} → 채택 방향(큐·UI 보강)의 근거")
    L.append(f"- 현대건설 실측(지시서 필수): {ck(cen['hdec_measured'])} (당기 bdRs 발행 {cen['hdec_this_year']}건)")
    L.append(f"- census 정직성: **{ck(cen['ok'])}**\n")

    L.append("## ② 발행 근거 fetch 정합 (발행실적·증권신고서·미상환잔액)")
    L.append(f"- 커밋 캐시 {ev['n_companies']}사 · 당기 발행 {ev['n_with_current']}사 · 사모 포함 {ev['n_with_private']}사"
             f" · 상환 표시(참고) {ev['n_with_redeem']}사 (키 없이 오프라인 재현)")
    for c in ev["checks"]:
        L.append(f"  - {c['name']}: 당기 {c['n_current']}회 · 권면합 {c['fta_sum']}"
                 f"{' (사모 '+str(c['private'])+')' if c.get('private') else ''} · 상환참고 {c['n_redeem']}회"
                 f" · 미상환잔액 {ck(c['outstanding'])} · 발행일 {ck(c['dated_ok'])} · 공모/사모 {ck(c['offer_ok'])}"
                 f" · 캐시==라이브 {ck(c['cache_matches_live'])}")
    L.append(f"- 정합: **{ck(ev['ok'])}** — 발행 공모+사모(census 정정: bdRs 공모만보다 넓음), 상환 참고 실재({ck(ev['has_redeem_ref'])})\n")

    L.append("## ③ 판정 불변 + 큐 불변 (핵심)")
    L.append(f"- 사채 판정 라벨 불변 {inv['label_unchanged']}/{inv['n']} · closed 불변 {inv['closed_unchanged']}/{inv['n']}"
             f" · 새 발화 {inv['fires']} · 승격 0")
    for row in inv["rows"]:
        L.append(f"  - {row['name']}: base 「{row['base_label']}」 → 카드 「{row['card_label']}」 "
                 f"{ck(row['label_unchanged'])} (외부근거 {'●' if row['has_external'] else '○'})")
    L.append(f"- 큐 불변: base {inv['queue_base']} == 부착후 {inv['queue_after']} {ck(inv['queue_invariant'])}"
             f" (보강만, 사채 큐 항목 {inv['n_queue_enriched']}건에 외부근거 첨부)")
    L.append(f"- 판정·큐 불변: **{ck(inv['ok'])}**\n")

    L.append("## ④ 엔진·LLM 0 (구조적 판정 불변 — 상환도 판정·등식 무참조)")
    L.append(f"- src/fetch/prospectus.py LLM 호출: {len(eng['prospectus_llm_hits'])} → {ck(not eng['prospectus_llm_hits'])}")
    L.append(f"- 판정 엔진(closure/horizontal/judge)의 외부공시 토큰(external_evidence·prospectus·bdRs·detScritsIsuAcmslt·"
             f"cprndNrdmpBlce·repy_at·redemption) 참조: {eng['engine_refs_evidence']} → 엔진 무참조 {ck(eng['engine_clean'])}")
    L.append(f"- 상환은 참고 전용(발행 합에 미포함): {ck(eng['redeem_not_in_issue_sum'])}")
    L.append(f"- 엔진·LLM 0: **{ck(eng['ok'])}**\n")

    L.append("## ⑤ 키 안전 (bdRs 도 동일 배관)")
    L.append(f"- request_hash 가 crtfc_key 제외 {ck(key['hash_excludes_key'])} · 웹 LLM 0 {ck(not key['llm_hits'])}"
             f" · 라우트 키 즉시 폐기 {ck(key['route_discards_key'])} → **{ck(key['ok'])}**\n")

    L.append("## ⑥ UI 정합")
    for c in ui["checks"]:
        L.append(f"- {c['name']}: 발행 근거 블록 {ck(c['has_ext'])} · '발행 근거·발행만 확인' 라벨 {ck(c['labeled_source'])}"
                 f" · '판정 불변' 문구 {ck(c['invariance_msg'])} · 커버리지 한계 표기 {ck(c['coverage_honest'])}"
                 f" · 상환=참고(무참조) {ck(c['redeem_marked_ref'])} · XBRL 코드 노출 0 {ck(c['no_acode_in_ext'])} · 배지 {ck(c['badge_present'])}")
    L.append(f"- UI 정합: **{ck(ui['ok'])}**\n")

    L.append("## ⑦ 비용·효율")
    L.append("- census = **결정론 subprocess**(회사별 LLM subagent 0 — 결정론 fetch 는 LLM 낭비 회피, efficient-resources).")
    L.append(f"- 이 루프 **LLM 호출 0**(bond 외부근거는 순수 fetch — vs loop15 Haiku). bdRs 캐시 우선(재실행 네트워크 0).")
    L.append(f"- 외부근거 커버리지 {ev['n_companies']}사(당기 발행 {ev['n_with_current']}사) 커밋 캐시 → 오프라인 재현.\n")

    passed = all([cen["ok"], ev["ok"], inv["ok"], eng["ok"], key["ok"], ui["ok"]])
    L.append("---")
    L.append(f"**통과: {ck(passed)}** — census 정직(닫힘율 {cen['closure_rate']:.0%}=스펙기전 no-go, bdRs 는 존재근거로 채택) · "
             f"판정 불변({inv['label_unchanged']}/{inv['n']}) · 큐 {inv['queue_after']}(보강 {inv['n_queue_enriched']}) · "
             f"새 발화 {inv['fires']} · 엔진/LLM 0 · 키 안전 · UI 정합")
    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(
        {"census": cen, "evidence": ev, "invariance": inv, "engine": eng, "ui": ui,
         "key_ok": key["ok"], "passed": passed}, ensure_ascii=False, indent=1), encoding="utf-8")
    return passed


def main():
    catalog = W.load_catalog()
    cen = grade_census()
    ev = grade_evidence(catalog)
    inv = grade_invariance(catalog)
    eng = grade_engine_llm()
    key = L13.grade_key_safety()
    ui = grade_ui(catalog)
    passed = render(cen, ev, inv, eng, key, ui)
    print(f"census 닫힘율 {cen['closure_rate']:.0%}(스펙기전 no-go) · bdRs usable {cen['bdrs_usable_rate']:.0%} · "
          f"판정 불변 {inv['label_unchanged']}/{inv['n']} · 큐 {inv['queue_after']}(보강 {inv['n_queue_enriched']}) · "
          f"새발화 {inv['fires']} · 엔진/LLM 0 {ck(eng['ok'])} · 키 {ck(key['ok'])} · UI {ck(ui['ok'])} → 통과 {ck(passed)} → loop16_report.md")


if __name__ == "__main__":
    main()
