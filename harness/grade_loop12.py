"""LOOP 12 GRADER — 마무리 루프. 큐 품질신호 편입 + 최종 문서화·능력요약·데모. 새 기능 없음.

루프9·10·11 무반박 통과 → 엔진 검증 완료 + 산출물(큐·리포트) 완성. 루프12는 신뢰 표면 정련만 한다:
  · 큐 품질신호(D57): 앵커가 동명 개념코드 셀만 잡았을 수 있는 건을 구조 신호로 표시하고 작업지시 문구를 분기.
  · 최종 문서: README·아키텍처·능력요약(데이터 파생)·하네스이력.
  · pre-commit [1] LLM 금지 구역에 src/report/ 방어봉인 추가.

★ 이 루프는 판정 엔진(src/closure·src/crosscheck)을 건드리지 않는다. 변경은 src/report/render.py 큐 문구 +
  훅 + 문서뿐이다. 그래서 판정·큐 자격은 루프11 라이브 측정과 '구성상' 동일하다. 하네스는 루프11 실측
  (cached item_view: out/loop11_judgments.json)에서 결정론적으로 재파생해 채점한다 — API 재과금 없이, 문구
  변경이 판정·큐 자격을 바꾸지 않음을 loop11 산출과 직접 대조한다. (능력요약 수치도 이 실측에서만 파생.)

채점(no-scorecard-tampering — 결론은 측정 데이터 파생, 렌더러 하드코딩 0):
 ① 큐 품질신호: 독립 재계산한 anchor_suspect 집합 == 큐 문구 분기. 큐 자격 집합·판정 == loop11(문구만 변경).
    ★ 한정(검증방 부기2): 독립 재계산은 '구현 충실도'만 증명한다 — 술어 정당성은 원문 대조로만 확인된다(준-동어반복).
 ② 문서 정합: 능력요약 수치가 엔진 실판정 파생(하드코딩 0). README/아키텍처/하네스이력 존재 + '태깅률≠검증률' 2층 규율.
 ③ 회귀: 6항목+사채 판정 분포 == loop3/loop10 baseline. 게이트(¬closed→유보)·금액불일치 발화 불변.
 ④ pre-commit: [1] LLM 봉인이 src/report/ 를 포함.

출력: out/loop12_report.md · loop12_capabilities.md · loop12_demo.md · loop12_review_queue.md · loop12_company_reports.md.
"""
from __future__ import annotations

import inspect
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.report import render as R                                 # noqa: E402

LOOP11_JSON = PROJECT_ROOT / "out" / "loop11_judgments.json"
LOOP3_JSON = PROJECT_ROOT / "out" / "loop3_judgments.json"
LOOP10_JSON = PROJECT_ROOT / "out" / "loop10_judgments.json"
CENSUS_JSON = PROJECT_ROOT / "out" / "loop10_expansion_census.json"
PRECOMMIT = PROJECT_ROOT / ".claude" / "hooks" / "pre-commit"

OUT_MD = PROJECT_ROOT / "out" / "loop12_report.md"
OUT_CAP = PROJECT_ROOT / "out" / "loop12_capabilities.md"
OUT_DEMO = PROJECT_ROOT / "out" / "loop12_demo.md"
OUT_QUEUE = PROJECT_ROOT / "out" / "loop12_review_queue.md"
OUT_REPORTS = PROJECT_ROOT / "out" / "loop12_company_reports.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop12_judgments.json"

OLD_IDS = ["ppe", "borrowings", "lease"]
NEW_IDS = ["intangible", "provisions", "investment_property"]
SIX_IDS = OLD_IDS + NEW_IDS
DOCS = {
    "README.md": ["완독 증명", "태깅률", "판정 유보", "LLM 0"],
    "docs/ARCHITECTURE.md": ["roll-forward", "LLM-0", "완독증명"],
    "docs/HARNESS_HISTORY.md": ["검증방", "채점 조작", "anchor_suspect"],
}


# ── 캐시 로드(루프11 실측) ────────────────────────────────────────────────────
def load_cache():
    d = json.loads(LOOP11_JSON.read_text(encoding="utf-8"))
    nm = [r for r in d["new_measured"] if r.get("status") == "measured"]
    om = [r for r in d["old_measured"] if r.get("status") == "measured"]
    return nm, om, d.get("queue", [])


# ── ① 큐 품질신호 ─────────────────────────────────────────────────────────────
def _independent_suspect(v):
    """report.queue_entry 와 독립으로, 문서화된 구조 신호에서 anchor_suspect 를 재계산(수직 Case A 한정)."""
    if v.get("kind") != "vertical":
        return None
    res = v.get("residual_won")
    if not (v.get("bal_both") and res not in (None, 0)):
        return None
    cl = (v.get("closing") or {}).get("value_won")
    fm = v.get("flows_matched")
    return (fm == 0) or (isinstance(res, int) and isinstance(cl, int) and bool(cl) and abs(res) > abs(cl))


def grade_quality_signal(nm, queue, loop11_queue):
    r = {}
    # (a) 큐 자격·판정 불변: 문구만 바뀌고 (회사,항목) 집합·reason_kind 는 loop11 과 동일해야 한다.
    now_keys = {(e["company"], e["item_id"]) for e in queue}
    old_keys = {(e["company"], e["item_id"]) for e in loop11_queue}
    r["membership_unchanged"] = now_keys == old_keys
    r["queue_size"] = len(queue)
    r["loop11_queue_size"] = len(loop11_queue)
    now_reasons = {(e["company"], e["item_id"]): e["reason_kind"] for e in queue}
    old_reasons = {(e["company"], e["item_id"]): e["reason_kind"] for e in loop11_queue}
    r["reason_kind_unchanged"] = now_reasons == old_reasons
    # 모든 큐 항목이 여전히 '판정 유보'(품질신호가 판정을 안 바꿈)
    label_by = {(rec["company"], v["item_id"]): v["label"] for rec in nm for v in rec.get("views", [])}
    r["all_hold"] = all(label_by.get(k) == "판정 유보" for k in now_keys)
    # (b) 독립 재계산한 suspect 집합 == 큐가 표시한 anchor_suspect + 문구 분기 일치
    view_by = {(rec["company"], v["item_id"]): v for rec in nm for v in rec.get("views", [])}
    branch_bad, flag_bad = [], []
    n_suspect = 0
    for e in queue:
        if e["reason_kind"] != "잔차_미완독":
            continue
        v = view_by.get((e["company"], e["item_id"]))
        indep = _independent_suspect(v) if v else None
        flagged = bool(e.get("anchor_suspect"))
        if indep != flagged:
            flag_bad.append((e["company"], e["item_id"], indep, flagged))
        if flagged:
            n_suspect += 1
            # 문구가 '앵커 우선 확인'으로 분기됐는가(강한 "표는 읽혔고" 문구가 없어야).
            if "앵커가 이 항목의" not in e.get("what_to_check", "") or "이동표는 읽혔고" in e.get("what_to_check", ""):
                branch_bad.append((e["company"], e["item_id"], "미분기"))
        else:
            if "이동표는 읽혔고" not in e.get("what_to_check", ""):
                branch_bad.append((e["company"], e["item_id"], "비의심인데 강한문구 아님"))
    r["n_suspect"] = n_suspect
    r["flag_mismatch"] = flag_bad
    r["branch_bad"] = branch_bad
    # 대표 의심건(잔차_pct 큰 순) — 리포트에 데이터로 노출
    susp = sorted(
        [e for e in queue if e.get("anchor_suspect")],
        key=lambda e: -(e.get("residual_pct") or 0))
    r["examples"] = [{"company": e["company"], "item_id": e["item_id"],
                      "residual_pct": e.get("residual_pct"), "flows_matched": e.get("flows_matched"),
                      "residual_won": e.get("residual_won")} for e in susp[:8]]
    r["ok"] = (r["membership_unchanged"] and r["reason_kind_unchanged"] and r["all_hold"]
               and not flag_bad and not branch_bad)
    return r


# ── ② 문서 정합 + 능력요약(데이터 파생 생성) ──────────────────────────────────
def _closed_rate(nm, iid):
    rows = [v for rec in nm for v in rec.get("views", []) if v["item_id"] == iid]
    return sum(1 for v in rows if v.get("closed")), len(rows)


def census_two_layer():
    try:
        d = json.loads(CENSUS_JSON.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None
    measured = [x for x in d["results"] if x.get("status") == "measured"]
    n = len(measured)
    out = {"n": n}
    for fam in NEW_IDS:
        out[fam] = {"family_any": sum(1 for x in measured if x["families"][fam].get("has_family")),
                    "balance_both": sum(1 for x in measured if x["families"][fam].get("has_balance_both"))}
    return out


def build_capabilities(nm, queue, census):
    """능력요약 dict 를 엔진 실측에서 파생(하드코딩 0). 이 dict 로 out/loop12_capabilities.md 를 쓴다."""
    summ = R.verdict_summary(nm)
    cap = {"n_companies": len(nm), "per_item": {}, "verdict_total": summ["total"],
           "queue_size": len(queue), "queue_reasons": dict(Counter(e["reason_kind"] for e in queue)),
           "anchor_suspect": sum(1 for e in queue if e.get("anchor_suspect")), "census": census}
    for iid in SIX_IDS + ["bond_schedule"]:
        closed, tot = _closed_rate(nm, iid)
        d = summ["per_item"].get(iid, {})
        cap["per_item"][iid] = {"closed": closed, "total": tot,
                                "closed_pct": round(closed / tot * 100, 1) if tot else None,
                                "verdicts": d}
    return cap


def render_capabilities(cap):
    L = ["# 능력 요약 — 엔진 실측 파생 (하드코딩 0)\n",
         f"측정 표본 {cap['n_companies']}사 × 7축(6 수직 + 사채명세 수평). 아래 수치는 전부 판정 엔진의 실판정에서"
         " 계산됐다(손으로 박은 숫자 아님). **헤드라인은 산술 닫힘률(=검증률)** 이며, 개념족 태깅률(존재)과 구별한다.\n",
         "## 항목별 산술 닫힘률(검증) + 판정 분포\n",
         "| 항목 | 산술 닫힘(검증) | 정상 | 단일출처 | 금액 불일치 | 판정 유보 |",
         "|---|--:|--:|--:|--:|--:|"]
    for iid in SIX_IDS + ["bond_schedule"]:
        c = cap["per_item"][iid]; v = c["verdicts"]
        L.append(f"| {iid} | **{c['closed']}/{c['total']} ({c['closed_pct']}%)** | {v.get('정상',0)} | "
                 f"{v.get('단일출처 사실',0)} | {v.get('금액 불일치',0)} | {v.get('판정 유보',0)} |")
    t = cap["verdict_total"]
    L.append(f"\n- 전체 판정: " + " · ".join(f"{k} {t.get(k,0)}" for k in R.LABELS))
    L.append(f"- 사람확인 큐: **{cap['queue_size']}건** (" + ", ".join(f"{k} {v}" for k, v in cap["queue_reasons"].items())
             + f"), 그중 앵커 확인 우선 {cap['anchor_suspect']}건")
    if cap["census"]:
        L.append("\n## census 2층 — 개념족 태깅(존재) ≠ 산술 닫힘(검증)\n")
        L.append("| 항목 | 개념족 태깅(존재) | 기초·기말 태깅 | **산술 닫힘(검증·헤드라인)** |")
        L.append("|---|--:|--:|--:|")
        cs = cap["census"]
        for iid in NEW_IDS:
            c = cs[iid]; closed = cap["per_item"][iid]["closed"]; tot = cap["per_item"][iid]["total"]
            L.append(f"| {iid} | {c['family_any']}/{cs['n']} ({c['family_any']/cs['n']*100:.0f}%) | "
                     f"{c['balance_both']}/{cs['n']} ({c['balance_both']/cs['n']*100:.0f}%) | "
                     f"**{closed}/{tot} ({closed/tot*100:.0f}%)** |")
        L.append("\n- '99% 태깅'을 '99% 검증'으로 읽지 말 것 — 태깅은 존재, 검증은 산술 닫힘이다. 그 간극이 사람확인 큐다.")
    return "\n".join(L) + "\n"


def grade_docs(cap):
    r = {"missing": [], "marker_bad": []}
    for fn, markers in DOCS.items():
        p = PROJECT_ROOT / fn
        if not p.exists():
            r["missing"].append(fn); continue
        txt = p.read_text(encoding="utf-8")
        for m in markers:
            if m not in txt:
                r["marker_bad"].append((fn, m))
    # README 가 능력요약 산출물을 가리키고 2층 규율을 담는가
    readme = (PROJECT_ROOT / "README.md")
    rt = readme.read_text(encoding="utf-8") if readme.exists() else ""
    r["readme_points_capabilities"] = "loop12_capabilities.md" in rt
    r["readme_two_layer"] = ("태깅률 ≠ 검증률" in rt) or ("태깅률" in rt and "검증률" in rt)
    # 능력요약 파일이 방금 실측에서 생성됐고, 그 안 수치가 cap(측정 파생)과 일치하는가(하드코딩 0 확인)
    cap_txt = OUT_CAP.read_text(encoding="utf-8") if OUT_CAP.exists() else ""
    checks = []
    for iid in SIX_IDS + ["bond_schedule"]:
        c = cap["per_item"][iid]
        checks.append(f"{c['closed']}/{c['total']}" in cap_txt)
    r["capabilities_derived"] = OUT_CAP.exists() and all(checks) and f"{cap['queue_size']}건" in cap_txt
    r["ok"] = (not r["missing"] and not r["marker_bad"] and r["readme_points_capabilities"]
               and r["readme_two_layer"] and r["capabilities_derived"])
    return r


# ── ③ 회귀 ────────────────────────────────────────────────────────────────────
def _loop3_baseline():
    d = json.loads(LOOP3_JSON.read_text(encoding="utf-8"))
    dist = defaultdict(Counter)
    for rr in d.get("results", []):
        for p in rr.get("items", []):
            dist[p["item_id"]][p["label"]] += 1
    return {k: dict(v) for k, v in dist.items()}


def _loop10_baseline():
    d = json.loads(LOOP10_JSON.read_text(encoding="utf-8"))
    dist = defaultdict(Counter)
    for rr in d.get("new_per", []):
        if rr.get("status") != "measured":
            continue
        for iid, x in rr.get("items", {}).items():
            dist[iid][x["label"]] += 1
    return {k: dict(v) for k, v in dist.items()}


def grade_regression(nm, om):
    r = {}
    b3 = _loop3_baseline()
    old_dist = {iid: Counter(v["label"] for rec in om for v in rec.get("views", []) if v["item_id"] == iid)
                for iid in OLD_IDS}
    r["old_dist"] = {k: dict(v) for k, v in old_dist.items()}
    r["old_baseline"] = {k: b3.get(k, {}) for k in OLD_IDS}
    r["old_match"] = {iid: dict(old_dist[iid]) == b3.get(iid, {}) for iid in OLD_IDS}
    b10 = _loop10_baseline()
    new_dist = {iid: Counter(v["label"] for rec in nm for v in rec.get("views", []) if v["item_id"] == iid)
                for iid in NEW_IDS}
    r["new_dist"] = {k: dict(v) for k, v in new_dist.items()}
    r["new_baseline"] = {k: b10.get(k, {}) for k in NEW_IDS}
    r["new_match"] = {iid: dict(new_dist[iid]) == b10.get(iid, {}) for iid in NEW_IDS}
    gate_bad, fires = [], []
    for rec in om + nm:
        for v in rec.get("views", []):
            if v["kind"] != "vertical":
                continue
            if not v["closed"] and v["label"] != "판정 유보":
                gate_bad.append((rec["company"], v["item_id"]))
            if v["label"] == "금액 불일치":
                fires.append((rec["company"], v["item_id"]))
    r["gate_ok"] = not gate_bad
    r["gate_violations"] = gate_bad
    r["mismatch_fires"] = fires
    r["old_ok"] = all(r["old_match"].values())
    r["new_ok"] = all(r["new_match"].values())
    r["ok"] = r["old_ok"] and r["new_ok"] and r["gate_ok"]
    return r


# ── ④ pre-commit 봉인 ─────────────────────────────────────────────────────────
def grade_precommit():
    txt = PRECOMMIT.read_text(encoding="utf-8")
    # [1] 블록의 case 패턴에 src/report/ 가 포함됐는가
    sealed = False
    for line in txt.splitlines():
        if "src/closure/*" in line and "src/crosscheck/*" in line and "src/report/*" in line:
            sealed = True
    return {"report_sealed": sealed, "ok": sealed}


# ── 데모 3케이스(캐시 실데이터 · 원문보기) ────────────────────────────────────
def build_demo(nm):
    def susp(v):
        return _independent_suspect(v) is True
    # 1) 정상 사채 — perbond+recon 닫힘 + CF 발행(다중출처 정합)
    bond_normal = None
    for rec in nm:
        for v in rec["views"]:
            if (v["item_id"] == "bond_schedule" and v["label"] == "정상" and v.get("cf_issuance")
                    and "perbond" in (v.get("closed_modes") or []) and "recon" in (v.get("closed_modes") or [])):
                bond_normal = (rec["company"], v)
                break
        if bond_normal:
            break
    # 2) 유보→작업지시 — 수직 유보 비의심 + 단일 후보셀이 잔차와 가장 근접(이 셀 확인하면 닫힘)
    best = None
    for rec in nm:
        for v in rec["views"]:
            if (v["kind"] == "vertical" and v["label"] == "판정 유보" and v.get("bal_both")
                    and v.get("residual_won") not in (None, 0) and not susp(v) and v.get("unmatched")):
                res = abs(v["residual_won"])
                cand = min(v["unmatched"], key=lambda c: abs(abs(c.get("value_won") or 0) - res))
                gap = abs(abs(cand.get("value_won") or 0) - res)
                if best is None or gap < best[0]:
                    best = (gap, rec["company"], v, cand)
    hold_case = best
    # 3) 오염 차단 — 사채 미닫힘 중 line 수 최다(혼재표 → Σ 미검증 → 판정 유보 = 억지 판정 안 함)
    poll = None
    for rec in nm:
        for v in rec["views"]:
            if v["item_id"] == "bond_schedule" and not v.get("closed") and v["label"] == "판정 유보":
                n = v.get("n_lines_total") or 0
                if poll is None or n > poll[0]:
                    poll = (n, rec["company"], v)
    return bond_normal, hold_case, poll


def render_demo(bond_normal, hold_case, poll):
    L = ["# 데모 3케이스 — 도구가 어떻게 정직하게 판단하는가 (원문보기 첨부)\n",
         "각 케이스는 캐시된 루프11 실측 데이터에서 골랐다(회사명·수치·인용 전부 실데이터). 오탐 0·유보를 성과로"
         " 과장하지 않는다 — **정직하게 판단한다는 것 자체**를 보인다.\n"]
    # 1
    L.append("## 1. 정상 — 다중출처 정합 (사채 발행)\n")
    if bond_normal:
        co, v = bond_normal
        cf = v["cf_issuance"][0]
        L.append(f"**{co} / 사채명세** — 판정 **정상**. 수평 완독 {'+'.join(v.get('closed_modes') or [])}(개별합·총계분해 모두 닫힘).")
        L.append(f"- 현금흐름표 사채발행 유입: `{cf.get('code')}` = **{cf.get('value_won'):,}원**")
        cur = (v.get("current_issue_lines") or [])[:2]
        for c in cur:
            L.append(f"- 명세표 당기 발행 개별사채(원문보기): `{c.get('code')}` 발행일 {c.get('issue_date')} "
                     f"[{(c.get('context') or '')[:60]}…]")
        L.append("- → 현금흐름표의 당기 사채발행이 사채명세표의 당기 발행일 개별사채로 **확증**된다(존재 관측). 완독(Σ개별==총계)"
                 " 됐고 개별 발행이 실재하므로 정상. 억지로 '부재'를 말하지 않는다.")
    else:
        L.append("(대표 케이스 없음)")
    # 2
    L.append("\n## 2. 판정 유보 → 작업지시 (한 셀만 확인하면 닫힘)\n")
    if hold_case:
        _, co, v, cand = hold_case
        L.append(f"**{co} / {v['item_id']}** — 판정 **유보**(등식 미닫힘). 대상 주석: {v.get('note_title')}.")
        L.append(f"- 기초 {_c(v.get('opening'))}")
        L.append(f"- 기말 {_c(v.get('closing'))}")
        L.append(f"- 잔차 **{v.get('residual_won'):,}원** — 등식에 안 들어간 후보셀:")
        L.append(f"  - `{cand.get('code')}` = {cand.get('value_won'):,} (원문 “{cand.get('raw_text')}”)")
        L.append("- → 이 후보셀이 어느 증감인지 원문에서 확인해 등식에 넣으면 잔차가 0 이 돼 판정된다. 도구는 지금은"
                 " **입을 다물고**(유보), 사람에게 '이 한 셀을 보라'는 작업지시로 넘긴다.")
    else:
        L.append("(대표 케이스 없음)")
    # 3
    L.append("\n## 3. 오염 차단 — 혼재표는 억지로 닫지 않는다\n")
    if poll:
        n, co, v = poll
        L.append(f"**{co} / 사채명세** — 판정 **유보**. 개별 사채 line {n}개를 수확했으나 수평 완독 실패(모드 "
                 f"{v.get('closed_modes') or '없음'}).")
        L.append(f"- 통화·기간·카테고리가 한 표에 혼재돼 Σ개별==총계도, 총계분해(recon)도 **검증되지 않는다**.")
        L.append("- → line 을 많이 읽었어도 완독이 아니면 발화하지 않는다(가짜 닫힘 위조 차단). 억지로 판정하는 대신"
                 " 판정 유보로 남긴다 — 이게 오탐 0 의 실제 작동 방식이다.")
    else:
        L.append("(대표 케이스 없음)")
    return "\n".join(L) + "\n"


def _c(cell):
    if not cell:
        return "(인용 없음)"
    return (f"`{cell.get('code')}` [{cell.get('context')}] = **{cell.get('value_won'):,}** "
            f"(원문 “{cell.get('raw_text')}”, tr@{cell.get('tr_span')})")


# ── 렌더 ──────────────────────────────────────────────────────────────────────
def render(nm, qual, docs, reg, pc, cap):
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    L = ["# Loop 12 — 마무리: 큐 품질신호 + 최종 문서화·능력요약·데모 (새 기능 0)\n"]
    L.append("- 방향: 마지막 루프. 루프9·10·11 무반박 통과로 엔진·산출물은 검증됨. 루프12는 **신뢰 표면 정련**만 한다 —"
             " 큐 문구 신뢰도(품질신호)·문서화·데모. **판정 엔진 미변경**(변경=src/report 큐 문구 + 훅 + 문서).")
    L.append("- 채점은 루프11 라이브 실측(cached item_view)에서 결정론적으로 재파생한다 — 문구 변경이 판정·큐 자격을"
             " 바꾸지 않음을 loop11 산출과 직접 대조(API 재과금 0, 능력요약 수치도 이 실측 파생).\n")

    # ① 큐 품질신호
    L.append("## ① 큐 품질신호 — 앵커 오검출 의심 건 문구 분기(판정 불변)\n")
    L.append(f"- 큐 자격 집합 loop11 과 동일(문구만 변경): 멤버십 **{ck(qual['membership_unchanged'])}** "
             f"({qual['queue_size']} vs loop11 {qual['loop11_queue_size']}) · reason_kind **{ck(qual['reason_kind_unchanged'])}**"
             f" · 전건 판정 유보 유지 **{ck(qual['all_hold'])}**")
    L.append(f"- anchor_suspect 표시 = 독립 재계산 일치: **{ck(not qual['flag_mismatch'])}** "
             f"{qual['flag_mismatch'] or ''} · 문구 분기 정확: **{ck(not qual['branch_bad'])}** {qual['branch_bad'] or ''}")
    L.append(f"- 품질신호 감지 건 **{qual['n_suspect']}건**(구조 신호: 매칭 이동셀 0건 OR |잔차|>|기말 잔액|; 상수 없음)."
             " 이 건은 '이 셀만 확인'이 아니라 '앵커가 이 항목 이동표를 잡았는지부터 확인'으로 재프레이밍(⚠앵커 확인 우선).")
    L.append("| 회사 | 항목 | 잔차/기말(%) | 매칭 이동셀 |")
    L.append("|---|---|--:|--:|")
    for e in qual["examples"]:
        L.append(f"| {e['company']} | {e['item_id']} | {e['residual_pct']}% | {e['flows_matched']} |")
    L.append("\n- ⚠ 판정 변경 아님 — 전부 여전히 **판정 유보**. 작업지시 문구의 신뢰도만 올린다(발화·게이트 불변).")
    L.append("- **한정(검증방 부기2)**: 위 '독립 재계산'은 report.build_queue 와 같은 item_view 필드에서 술어를 다시"
             " 계산한다 → **구현 충실도**(코드가 문서화된 술어대로 동작)만 증명한다. **술어 정당성**(그 술어가 사람이"
             " 정말 판정 가능한 건을 옳게 고르는가)은 준-동어반복이라 증명 못 한다 — 원문 대조로만 확인된다.\n")

    # ② 문서
    L.append("## ② 최종 문서화 — 수치는 엔진 실판정 파생(하드코딩 0)\n")
    L.append(f"- 문서 존재(README·아키텍처·하네스이력): **{ck(not docs['missing'])}** {docs['missing'] or ''}"
             f" · 필수 마커: **{ck(not docs['marker_bad'])}** {docs['marker_bad'] or ''}")
    L.append(f"- README 가 능력요약 산출물 지시: **{ck(docs['readme_points_capabilities'])}** · '태깅률≠검증률' 2층 규율:"
             f" **{ck(docs['readme_two_layer'])}**")
    L.append(f"- 능력요약(out/{OUT_CAP.name})이 실측 파생(하드코딩 0): **{ck(docs['capabilities_derived'])}**")
    L.append(f"- 항목별 산술 닫힘률(검증·헤드라인): "
             + " · ".join(f"{iid} {cap['per_item'][iid]['closed']}/{cap['per_item'][iid]['total']}"
                          for iid in SIX_IDS + ["bond_schedule"]) + "\n")

    # ③ 회귀
    L.append("## ③ 회귀 — 6항목+사채 판정·게이트·오탐 불변\n")
    L.append("| item | 이번 분포 | baseline | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in OLD_IDS:
        L.append(f"| {iid} (vs loop3) | {reg['old_dist'][iid]} | {reg['old_baseline'][iid]} | {ck(reg['old_match'][iid])} |")
    for iid in NEW_IDS:
        L.append(f"| {iid} (vs loop10) | {reg['new_dist'][iid]} | {reg['new_baseline'][iid]} | {ck(reg['new_match'][iid])} |")
    L.append(f"\n- 게이트 불변(¬closed→판정 유보): **{ck(reg['gate_ok'])}** {reg['gate_violations'] or ''}")
    L.append(f"- 금액 불일치 발화(BS identity 만): **{len(reg['mismatch_fires'])}건** {reg['mismatch_fires'] or '(없음)'}")
    L.append(f"- 기존3 loop3 재현: **{ck(reg['old_ok'])}** · 확장3 loop10 재현: **{ck(reg['new_ok'])}** "
             "(문구·문서 변경이 판정을 안 바꿈).\n")

    # ④ pre-commit
    L.append("## ④ pre-commit — src/report/ LLM 봉인 발효\n")
    L.append(f"- [1] LLM 금지 구역이 src/report/ 를 포함: **{ck(pc['report_sealed'])}** "
             "(closure·crosscheck 에 이어 report 도 `anthropic|openai|messages.create|claude-` 커밋 차단).\n")

    # 통과기준
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(qual['ok'])}] 큐 품질신호 편입 — 고잔차·flows 0 항목 문구 분기(판정·자격 불변)")
    L.append(f"- [{ck(docs['ok'])}] README·아키텍처·능력요약·하네스이력 완성 (수치 데이터 파생)")
    L.append(f"- [{ck(docs['readme_two_layer'])}] 태깅률≠검증률 2층 표기 문서에 유지")
    L.append(f"- [{ck(OUT_DEMO.exists())}] 데모 3케이스 원문보기 첨부(out/{OUT_DEMO.name})")
    L.append(f"- [{ck(reg['ok'])}] 6항목+사채 판정·게이트·오탐 0 회귀 불변")
    L.append(f"- [{ck(pc['ok'])}] src/report/ LLM 봉인 + 하네스 반영안 함께 제출")
    return "\n".join(L) + "\n"


def _write_reports(nm):
    """루프11 렌더러로 회사별 리포트 재생성(문구 갱신 반영)."""
    picked, seen = [], Counter()
    for rec in nm:
        if any(v["label"] in ("금액 불일치", "단일출처 사실") for v in rec["views"]):
            picked.append(rec)
    for rec in nm:
        t = rec.get("tier") or "?"
        if rec not in picked and seen[t] < 3:
            picked.append(rec); seen[t] += 1
        if len(picked) >= 12:
            break
    L = ["# 회사별 판정 리포트 (루프12 재생성) — 6항목 + 사채명세 + 원문보기 인용\n",
         f"대표 표본 {len(picked)}사 상세. 전 {len(nm)}사 판정은 out/loop12_judgments.json.\n"]
    for rec in picked:
        L.append(R.render_company(rec["company"], rec["views"]))
    OUT_REPORTS.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    nm, om, loop11_queue = load_cache()
    queue = R.build_queue(nm)
    census = census_two_layer()

    qual = grade_quality_signal(nm, queue, loop11_queue)
    cap = build_capabilities(nm, queue, census)
    OUT_CAP.write_text(render_capabilities(cap), encoding="utf-8")     # 먼저 써야 grade_docs 가 검증
    docs = grade_docs(cap)
    reg = grade_regression(nm, om)
    pc = grade_precommit()

    bn, hc, poll = build_demo(nm)
    OUT_DEMO.write_text(render_demo(bn, hc, poll), encoding="utf-8")
    OUT_QUEUE.write_text(R.render_queue(queue), encoding="utf-8")
    _write_reports(nm)

    md = render(nm, qual, docs, reg, pc, cap)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_JSON.write_text(json.dumps(
        {"quality_signal": qual, "docs": docs, "regression": reg, "precommit": pc,
         "capabilities": cap, "queue": queue}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    ok = qual["ok"] and docs["ok"] and reg["ok"] and pc["ok"]
    print(f"큐 {qual['queue_size']}(의심 {qual['n_suspect']}) · 문서 {'OK' if docs['ok'] else 'NG'} · "
          f"회귀 old{reg['old_ok']}/new{reg['new_ok']} · 봉인 {pc['ok']} · 발화 {len(reg['mismatch_fires'])} "
          f"→ 통과 {ok} → {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
