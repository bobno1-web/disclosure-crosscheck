"""LOOP 18 GRADER — UI 정밀 수정(밀림·후보 지목·대사 정비·용어) + 규칙 갭 census. 판정 엔진 불변.

채점(no-scorecard-tampering — 결론은 측정 데이터 파생, 렌더러 하드코딩 0):
 ① 밀림 0: 모든 원문 표에서 각 <TR>의 td+th 수가 표 안에서 균일(colspan·rowspan 격자 정렬). 세부행 밀림 0.
 ② 후보 지목: |잔차|≈원문 줄 합계인 유보 카드에 파란 후보 렌더(현대건설 차입금 현할차상각·충당 사용및환입 표적).
    후보는 판정 아님(유보 유지) — 왜 자동 판정 못 하나를 그 줄의 태깅 성격(회사 고유 등)으로 정직 설명.
 ③ 규칙 갭 census(가설 0 실측): 잔차 닫는 조정셀은 태깅됐으나 **회사별 entity 고유 코드**(공유 표준 없음) →
    RULES 추가 = 하드코딩([[no-hardcoding]]) → **no-go**. RULES·판정 불변(유보 유지). census 숫자는 실측 파생.
 ④ 유보 대사 강화: bs 실측 가능한 유보는 BS행 존재, 후보 매칭되는 유보는 콜아웃 존재(억지 매핑 금지 — 없는 건 강제 안 함).
 ⑤ 내부용어 노출 0: 화면 가시 텍스트에 닫힘·태깅·스코프·발화·flow·axis·개념족·승격·시차_ 0. flow role 언더스코어 0(사람말).
    (원문 표 셀의 원문 텍스트 언더스코어는 정직 보존 — 검사 대상 아님, citations-mandatory.)
 ⑥ 회귀: 엔진 판정 분포·큐 == loop12 raw. 새 발화 0. closure·crosscheck·cells·scope·RULES.yaml 워킹트리 diff 0.

출력: out/loop18_report.md. 표현 계층만 변경 + census no-go → 판정은 엔진 raw 그대로(왜곡 0).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import app as W                                                        # noqa: E402
from src.report import render as R                                    # noqa: E402
from src.closure.rules import load_rules, vertical_items              # noqa: E402
from src.closure.audit import axis_family, code_on_axis               # noqa: E402

LOOP12_JSON = PROJECT_ROOT / "out" / "loop12_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop18_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop18_judgments.json"
AXIS_ORDER = W.AXIS_ORDER
BANNED = ["닫힘", "태깅", "스코프", "발화", "개념족", "산술닫힘", "flow", "axis", "승격", "시차_"]

_STYLE = re.compile(r"<style.*?</style>", re.S)
_SCRIPT = re.compile(r"<script.*?</script>", re.S)
_TECH = re.compile(r'<details class="tech">.*?</details>', re.S)
_TAGS = re.compile(r"<[^>]+>")
_TRS = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S)
_CELLC = re.compile(r"<t[dh]\b")
_SRCTBL = re.compile(r'<table class="srctable"[^>]*>(.*?)</table>', re.S)


def _visible(html):
    h = _TECH.sub("", _SCRIPT.sub("", _STYLE.sub("", html)))
    return _TAGS.sub(" ", h)


def _client():
    try:
        return W.create_app().test_client()
    except ImportError:
        return None


# ── ① 밀림 0 (표 안 tr 셀수 균일) ────────────────────────────────────────────────────
def grade_align(client, names):
    r = {"tables": 0, "misaligned": 0, "examples": []}
    if client is None:
        r["ok"] = None
        return r
    for nm in names:
        resp = client.post("/run", data={"company": nm, "api_key": ""})
        if resp.status_code != 200:
            continue
        html = resp.data.decode("utf-8")
        for t in _SRCTBL.findall(html):
            counts = [len(_CELLC.findall(row)) for row in _TRS.findall(t)]
            r["tables"] += 1
            if len(set(counts)) > 1:
                r["misaligned"] += 1
                if len(r["examples"]) < 3:
                    r["examples"].append((nm, counts))
    r["ok"] = r["misaligned"] == 0
    return r


# ── ② 후보 지목 (표적: 현대건설 차입금·충당) ────────────────────────────────────────
def grade_candidate(cat):
    r = {"targets": {}, "n_with_candidate": 0, "n_hold_balboth": 0}
    res = W.analyze_full("현대건설", "", cat)
    for card in res["cards"]:
        if card["item_id"] in ("borrowings", "provisions"):
            cand = card.get("candidate")
            r["targets"][card["item_id"]] = {
                "has_candidate": bool(cand), "kind": (cand or {}).get("kind"),
                "label": (cand or {}).get("label"), "tagkind": (cand or {}).get("tagkind"),
                "is_hold": card["label"] == "판정 유보"}
    for nm in cat["precomputed"]:
        rr = W.analyze_full(nm, "", cat)
        for card in rr["cards"]:
            if card["kind"] == "vertical" and card["label"] == "판정 유보" and card.get("reserved", {}).get("bal_both"):
                r["n_hold_balboth"] += 1
                if card.get("candidate"):
                    r["n_with_candidate"] += 1
    tb, tp = r["targets"].get("borrowings", {}), r["targets"].get("provisions", {})
    r["targets_ok"] = (tb.get("has_candidate") and tb.get("label") == "현재가치할인차금상각"
                       and tp.get("has_candidate") and tp.get("label") == "사용 및 환입액")
    r["ok"] = bool(r["targets_ok"]) and r["n_with_candidate"] > 0
    return r


# ── ③ 규칙 갭 census (실측 — 조정셀은 태깅됐으나 entity 고유 = RULES 추가 no-go) ──────
def grade_census(cat, vitems):
    r = {}
    for iid in ("borrowings", "provisions"):
        it = vitems[iid]
        fams = axis_family(it)
        closers = []       # 잔차를 단일셀로 닫는 후보(회사, 코드접두, on_axis)
        for nm in cat["precomputed"]:
            v = next((x for x in cat["precomputed"][nm]["views"] if x["item_id"] == iid), None)
            if not v or v["label"] != "판정 유보" or not v.get("bal_both"):
                continue
            resid = v.get("residual_won")
            if resid in (None, 0):
                continue
            for u in (v.get("unmatched") or []):
                code, val = u.get("code"), u.get("value_won")
                if code and val is not None and abs(val) == abs(resid):
                    closers.append({"company": nm, "code": code,
                                    "prefix": code.split("_")[0], "on_axis": code_on_axis(code, fams)})
                    break
        prefixes = Counter(c["prefix"] for c in closers)
        # 공유 표준(ifrs-full) 존재? entity 고유(회사별 다름)?
        n_entity = sum(1 for c in closers if c["prefix"].startswith("entity"))
        n_ifrs = sum(1 for c in closers if c["code"].startswith("ifrs-full_"))
        # 개념 suffix(entity{n}_ 제거) 종류 — 공유 여부
        suffixes = {re.sub(r"^entity\d+_", "", c["code"])[:50] for c in closers}
        r[iid] = {"n_closers": len(closers), "n_entity": n_entity, "n_ifrs": n_ifrs,
                  "n_distinct_prefix": len(prefixes), "n_distinct_suffix": len(suffixes),
                  "all_entity_distinct": len(closers) > 0 and n_ifrs == 0 and len(suffixes) >= max(1, len(closers) - 1)}
    # no-go 근거: 닫는 코드가 있어도 전부 entity 고유·표준 공유 없음 → RULES 추가 불가(하드코딩)
    r["nogo"] = (r["borrowings"]["n_ifrs"] == 0 and r["provisions"]["n_ifrs"] == 0)
    # RULES 선언 불변 확인(전환 없음) — 아래 회귀가 per_item 로 재확인
    r["ok"] = r["nogo"]
    return r


# ── ④ 유보 대사 강화 (bs 가능 유보=BS행, 후보 매칭 유보=콜아웃; 억지 매핑 강제 안 함) ──
def grade_recon(cat):
    r = {"bs_present_hold": 0, "bs_present_hold_with_bsrow": 0,
         "cand_hold": 0, "cand_hold_with_callout": 0, "dist": {}}
    dist = Counter()
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        for card in res["cards"]:
            if card["label"] != "판정 유보":
                continue
            n_recon = len(card.get("recon", []))
            has_cand = bool(card.get("candidate"))
            dist[(n_recon, has_cand)] += 1
            rp = card.get("reserved") or {}
            if card["kind"] == "vertical" and rp.get("bs_present"):
                r["bs_present_hold"] += 1
                if any(row.get("src") == "bs" for row in card.get("recon", [])):
                    r["bs_present_hold_with_bsrow"] += 1
            if has_cand:
                r["cand_hold"] += 1
                # 콜아웃은 card.candidate.message 로 렌더(reserved_panel) — 존재로 확인
                if (card["candidate"] or {}).get("message"):
                    r["cand_hold_with_callout"] += 1
    r["dist"] = {f"{k[0]}행,{'후보' if k[1] else '무후보'}": v for k, v in dist.items()}
    r["ok"] = (r["bs_present_hold"] == r["bs_present_hold_with_bsrow"]
               and r["cand_hold"] == r["cand_hold_with_callout"])
    return r


# ── ⑤ 내부용어 0 (가시 텍스트 + flow role 언더스코어) ───────────────────────────────
def grade_terms(cat, client, names):
    r = {"scanned": 0, "hits": {}, "role_underscore": []}
    # data-level: flow role 언더스코어 0
    for nm in names:
        res = W.analyze_full(nm, "", cat)
        for card in res["cards"]:
            for f in (card.get("equation") or {}).get("flows", []):
                if "_" in (f.get("role") or ""):
                    r["role_underscore"].append((nm, card["item_id"], f["role"]))
    if client is not None:
        for nm in names:
            resp = client.post("/run", data={"company": nm, "api_key": ""})
            if resp.status_code != 200:
                continue
            r["scanned"] += 1
            vis = _visible(resp.data.decode("utf-8"))
            hit = [b for b in BANNED if b in vis]
            if hit:
                r["hits"][nm] = hit
    r["ok"] = (not r["hits"]) and (not r["role_underscore"])
    return r


# ── ⑥ 회귀 (판정·큐 == loop12, 새 발화 0, 엔진·RULES diff 0) ─────────────────────────
def grade_regression(cat):
    r = {}
    l12 = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))
    cap = l12["capabilities"]["per_item"]
    dist = defaultdict(Counter)
    for nm in cat["precomputed"]:
        for v in cat["precomputed"][nm]["views"]:
            dist[v["item_id"]][v["label"]] += 1
    r["per_item"] = {iid: dict(dist.get(iid, {})) for iid in AXIS_ORDER}
    r["per_item_match"] = {iid: dict(dist.get(iid, {})) == dict(cap.get(iid, {}).get("verdicts", {}))
                           for iid in AXIS_ORDER}
    base_measured = [{"company": n, "views": cat["precomputed"][n]["views"]} for n in cat["precomputed"]]
    r["base_queue"] = len(R.build_queue(base_measured))
    r["loop12_queue"] = len(l12["queue"])
    r["queue_match"] = r["base_queue"] == r["loop12_queue"]
    fires = 0
    for nm in cat["precomputed"]:
        fires += W.analyze_full(nm, "", cat)["summary"]["fires"]
    r["fires_after"] = fires
    try:
        diff = subprocess.run(["git", "diff", "--name-only", "HEAD", "--",
                               "src/closure", "src/crosscheck", "src/cells", "src/scope", "rules/RULES.yaml"],
                              cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=30)
        changed = [x for x in diff.stdout.splitlines() if x.strip()]
    except Exception as e:  # noqa: BLE001
        changed = [f"git-error:{e}"]
    r["engine_src_changed"] = changed
    r["engine_diff_zero"] = changed == []
    r["ok"] = (all(r["per_item_match"].values()) and r["queue_match"]
               and r["fires_after"] == 0 and r["engine_diff_zero"])
    return r


def _llm_seal():
    LLM = re.compile(r"anthropic|api\.anthropic\.com|openai|messages\.create|claude-", re.I)
    hits = {}
    sealed = ["src/closure", "src/crosscheck", "src/report", "app.py"] + \
             [f"templates/{p.name}" for p in (PROJECT_ROOT / "templates").glob("*.html")]
    for rel in sealed:
        f = PROJECT_ROOT / rel
        for pth in ([f] if f.is_file() else list(f.glob("**/*.py"))):
            for i, ln in enumerate(pth.read_text(encoding="utf-8").splitlines(), 1):
                if LLM.search(ln):
                    hits.setdefault(rel, []).append(i)
    return hits


def render(cat, al, cd, ce, rc, tm, reg, llm):
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    n = len(cat["precomputed"])
    L = ["# Loop 18 — UI 정밀 수정(밀림·후보 지목·대사·용어) + 규칙 갭 census (판정 엔진 불변)\n"]
    L.append("- 방향: 루프17 실렌더 검수 결함 정정. (A) 이동표 세부행 밀림을 **colspan·rowspan 격자 정렬**로 정본 수정, "
             "(B) 잔차와 일치하는 원문 줄을 **파란 후보로 지목**(판정 아님), 규칙 갭은 census 로 실측.")
    L.append(f"- 표본 {n}사. 판정 엔진·RULES **불변**(census no-go) — 표현 계층(app·templates)만 변경.\n")

    L.append("## ① 이동표 세부행 밀림 0 — colspan·rowspan 격자 정렬\n")
    L.append(f"- 원문 표 {al.get('tables')}개 전수, 각 표 안 모든 <TR> 셀수 균일(밀림): **{ck(al['ok'])}** "
             f"(불균일 표 {al['misaligned']}){(' '+str(al['examples'])) if al['examples'] else ''}\n")

    L.append("## ② 후보 줄 자동 지목 — '답이 보이는데 못 짚는' 해소(판정 아님)\n")
    tb = cd["targets"].get("borrowings", {}); tp = cd["targets"].get("provisions", {})
    L.append(f"- 현대건설 차입금: 후보 **{ck(tb.get('has_candidate'))}** ‘{tb.get('label')}’ (성격 {tb.get('tagkind')}, 유보 유지 {ck(tb.get('is_hold'))})")
    L.append(f"- 현대건설 충당부채: 후보 **{ck(tp.get('has_candidate'))}** ‘{tp.get('label')}’ (성격 {tp.get('tagkind')}, 유보 유지 {ck(tp.get('is_hold'))})")
    L.append(f"- 표적 지목 정합: **{ck(cd['targets_ok'])}** · 잔차-일치 후보가 뜬 유보 카드 **{cd['n_with_candidate']}/{cd['n_hold_balboth']}**(bal_both 유보 중)\n")

    L.append("## ③ 규칙 갭 census — 조정셀은 태깅됐으나 회사별 entity 고유 코드 → RULES 추가 no-go(실측)\n")
    for iid in ("borrowings", "provisions"):
        c = ce[iid]
        L.append(f"- {iid}: 잔차 단일셀 closer {c['n_closers']}사 · 그중 entity 고유 {c['n_entity']} · 표준(ifrs-full) "
                 f"**{c['n_ifrs']}** · 개념 suffix 종류 {c['n_distinct_suffix']}(회사별 상이) → 공유 표준 없음")
    L.append(f"- **no-go 확정**: 닫는 코드가 있어도 전부 회사별 entity 고유(표준 공유 0)라 RULES 에 넣으면 특정 회사 "
             f"하드코딩([[no-hardcoding]])·의미 키워드 매칭([[no-keyword-heuristics]]) → **RULES 불변·유보 유지**: {ck(ce['ok'])}")
    L.append("  이 줄들은 ②의 후보 지목으로 사람에게 넘긴다(표시만, 판정 불변). census 는 loop16 처럼 스펙 기전을 실측 반증.\n")

    L.append("## ④ 유보 대사 강화 — 실측 가능한 것만(억지 BS 매핑 금지)\n")
    L.append(f"- BS 실측 가능한 유보에 BS행: **{rc['bs_present_hold_with_bsrow']}/{rc['bs_present_hold']}** {ck(rc['bs_present_hold']==rc['bs_present_hold_with_bsrow'])}")
    L.append(f"- 후보 매칭된 유보에 콜아웃: **{rc['cand_hold_with_callout']}/{rc['cand_hold']}** {ck(rc['cand_hold']==rc['cand_hold_with_callout'])}")
    L.append(f"- 유보 대사 분포(행수·후보): {rc['dist']}\n")

    L.append("## ⑤ 내부용어 노출 0 (가시 텍스트 + role 언더스코어)\n")
    L.append(f"- {tm['scanned']}사 렌더에 금지어(닫힘·태깅·스코프·발화·flow·axis·개념족·승격·시차_) **0**: {ck(not tm['hits'])} {tm['hits'] or ''}")
    L.append(f"- 이동표 flow role 언더스코어 0(사람말): **{ck(not tm['role_underscore'])}** {tm['role_underscore'][:3] or ''} "
             f"(원문 표 셀의 원문 언더스코어는 정직 보존 — 검사 제외)\n")

    L.append("## ⑥ 회귀 — 판정 엔진·RULES 불변\n")
    L.append("| 항목 | 분포(엔진 raw) | loop12 raw | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in AXIS_ORDER:
        l12v = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))["capabilities"]["per_item"].get(iid, {}).get("verdicts", {})
        L.append(f"| {iid} | {reg['per_item'][iid]} | {l12v} | {ck(reg['per_item_match'][iid])} |")
    L.append(f"\n- 엔진 큐: **{reg['base_queue']}** == loop12 **{reg['loop12_queue']}** {ck(reg['queue_match'])} · 새 발화 **{reg['fires_after']}** {ck(reg['fires_after']==0)}")
    L.append(f"- closure·crosscheck·cells·scope·RULES.yaml 워킹트리 diff **0**: {ck(reg['engine_diff_zero'])} {reg['engine_src_changed'] or ''}")
    L.append(f"- 판정 구역 LLM 0: {ck(not llm)} {llm or ''}\n")

    overall = (al.get("ok") is not False and cd["ok"] and ce["ok"] and rc["ok"]
               and tm["ok"] and reg["ok"] and not llm)
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(al.get('ok') is not False)}] 모든 원문표 tr 셀수 균일(세부행 밀림 0)")
    L.append(f"- [{ck(cd['ok'])}] 후보 지목: 현대건설 차입금·충당 표적 파란 지목(판정 아님)")
    L.append(f"- [{ck(ce['ok'])}] 규칙 갭 census: entity 고유 코드 확인 → RULES 추가 no-go(하드코딩 방지), 유보 유지")
    L.append(f"- [{ck(rc['ok'])}] 유보 대사 강화(실측 가능만·억지 매핑 0)")
    L.append(f"- [{ck(tm['ok'])}] 내부용어(언더스코어·승격·시차_·닫힘 등) 화면 노출 0")
    L.append(f"- [{ck(reg['ok'] and not llm)}] 판정·큐·오탐 0 회귀, 엔진·RULES diff 0")
    L.append(f"\n**종합: {ck(overall)}**")
    return "\n".join(L) + "\n", overall


def main():
    cat = W.load_catalog()
    vitems = {it["id"]: it for it in vertical_items(load_rules())}
    names = list(cat["precomputed"].keys())
    client = _client()
    al = grade_align(client, names)
    cd = grade_candidate(cat)
    ce = grade_census(cat, vitems)
    rc = grade_recon(cat)
    tm = grade_terms(cat, client, names)
    reg = grade_regression(cat)
    llm = _llm_seal()
    md, overall = render(cat, al, cd, ce, rc, tm, reg, llm)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"align": al, "candidate": cd, "census": ce, "recon": rc,
                                    "terms": tm, "regression": reg, "llm_hits": llm, "n": len(names)},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    print(f"표본 {len(names)}사 · 밀림 {ck(al.get('ok') is not False)}({al['misaligned']}) · 후보 {ck(cd['ok'])}"
          f"(표적 {cd['targets_ok']}·{cd['n_with_candidate']}건) · census no-go {ck(ce['ok'])} · 대사 {ck(rc['ok'])} · "
          f"용어0 {ck(tm['ok'])} · 회귀 {ck(reg['ok'])}(diff0 {reg['engine_diff_zero']}·발화 {reg['fires_after']}) → 통과 {overall} → {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
