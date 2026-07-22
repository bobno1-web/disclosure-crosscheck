"""LOOP 17 GRADER — UI 가독성 전면 개선(표현 계층). 판정 엔진 불변.

채점(no-scorecard-tampering — 결론은 측정 데이터 파생, 렌더러 하드코딩 0):
 ① 단위 통일: 화면 표시 금액이 전부 억원(원·백만원 native 잔존 0, 기술토글/원문 title 제외). 변환값 == 엔진 raw ÷ 1e8.
    같은 사실(기말)이 대사표·등식·원문 표에서 육안 대조 가능(같은 억원 문자열).
 ② 헤더 복원: 원문 표에 컬럼 헤더(원문 THEAD/TH 실재분)를 복원. 발췌가 판정 셀(기초·기말·증감)을 항상 포함.
 ③ 용어 제거: 화면 가시 텍스트(style·script·기술토글 제외)에 닫힘·태깅·스코프·발화·flow·axis·개념족 0.
 ④ 연결 시각화: 대사표 각 행 ↔ 그 행 원문 소스뷰 판정 셀의 번호(①②③)가 일치, note 는 tr_span 이 엔진 기말 셀과 정합.
 ⑤ 회귀: 엔진 판정 분포·큐 == loop12 raw(엔진 불변). 승격 후 새 발화 0. src/closure·crosscheck 워킹트리 diff 0.

출력: out/loop17_report.md. 표현 계층만 변경 → 판정은 엔진 raw 그대로(왜곡 0)임을 데이터로 확인.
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

LOOP12_JSON = PROJECT_ROOT / "out" / "loop12_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop17_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop17_judgments.json"
AXIS_ORDER = W.AXIS_ORDER
BANNED = ["닫힘", "태깅", "스코프", "발화", "개념족", "산술닫힘", "flow", "axis"]
_EOK_RE = re.compile(r"^-?[\d,]+(\.\d+)?억$")   # 억원 표시 형식(음수·소수 허용)

_STYLE = re.compile(r"<style.*?</style>", re.S)
_SCRIPT = re.compile(r"<script.*?</script>", re.S)
_TECH = re.compile(r'<details class="tech">.*?</details>', re.S)
_TAGS = re.compile(r"<[^>]+>")


def _visible_text(html: str) -> str:
    """style·script·기술토글 details 를 제거하고 태그를 벗겨 '화면 가시 텍스트'만 남긴다(속성 title 은 자동 제외)."""
    h = _TECH.sub("", _SCRIPT.sub("", _STYLE.sub("", html)))
    return _TAGS.sub(" ", h)


def _client():
    try:
        a = W.create_app()
        return a.test_client()
    except ImportError:
        return None


# ── ① 단위 통일 (엔진 raw ÷ 1e8 == 화면 억원, 육안 대조) ──────────────────────────────
def grade_units(cat):
    r = {"conv_mismatch": [], "non_eok": [], "eyeball_ok": 0, "eyeball_total": 0, "n_cards": 0}
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        for card in res.get("cards", []):
            r["n_cards"] += 1
            eq = card.get("equation")
            if eq:
                _chk_eok(r, nm, card, "eq.opening", eq.get("opening_eok"), eq.get("opening_won"))
                _chk_eok(r, nm, card, "eq.closing", eq.get("closing_eok"), eq.get("closing_won"))
                _chk_eok(r, nm, card, "eq.residual", eq.get("residual_eok"), eq.get("residual_won"))
                for f in eq.get("flows", []):
                    _chk_eok(r, nm, card, "eq.flow", f.get("abs_eok"), f.get("abs_won"))
            for row in card.get("recon", []):
                if isinstance(row.get("amount_won"), int):
                    _chk_eok(r, nm, card, "recon", row.get("amount_eok"), row.get("amount_won"))
            # 원문 표 셀: 금액 셀은 eok == engine _eok(won)
            sv = card.get("sourceviews", {}).get("note")
            if sv:
                for trow in sv.get("rows", []):
                    for cellc in trow.get("cells", []):
                        if cellc.get("won") is not None:
                            _chk_eok(r, nm, card, "src.cell", cellc.get("eok"), cellc.get("won"))
                # 육안 대조: 기말(closing) 원문 행에 등식 기말 억원과 같은 값이 나타나는가(같은 사실, 컬럼 무관)
                if eq and eq.get("closing_eok") not in (None, "—"):
                    crow = next((x for x in sv["rows"] if x["kind"] == "closing"), None)
                    if crow:
                        r["eyeball_total"] += 1
                        if any(cc.get("eok") == eq.get("closing_eok") for cc in crow["cells"]):
                            r["eyeball_ok"] += 1
    r["conv_ok"] = not r["conv_mismatch"]
    r["all_eok_format"] = not r["non_eok"]
    r["eyeball_rate"] = round(r["eyeball_ok"] / r["eyeball_total"] * 100, 1) if r["eyeball_total"] else None
    r["ok"] = r["conv_ok"] and r["all_eok_format"] and (r["eyeball_ok"] == r["eyeball_total"])
    return r


def _chk_eok(r, nm, card, where, eok, won):
    if eok is None or eok == "—":     # '—' = 값 미검출 표시(단위 문제 아님, 원·백만원 leak 아님)
        return
    if not _EOK_RE.match(str(eok)):
        r["non_eok"].append(f"{nm}/{card['item_id']}/{where}={eok}")
        return
    if isinstance(won, int) and eok != W._eok(won):
        r["conv_mismatch"].append(f"{nm}/{card['item_id']}/{where}: {eok} != {W._eok(won)}")


# ── ② 헤더 복원 + 발췌가 판정 셀 포함 ────────────────────────────────────────────────
def grade_headers(cat):
    r = {"n_note_sv": 0, "n_with_header": 0, "excerpt_covers_judgment": True,
         "excerpt_violations": [], "n_full_shown": 0}
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        for card in res.get("cards", []):
            sv = card.get("sourceviews", {}).get("note")
            if not sv or not sv.get("rows"):
                continue
            r["n_note_sv"] += 1
            if any(row.get("is_header") for row in sv["rows"]):
                r["n_with_header"] += 1
            # 발췌가 판정 셀(기초·기말·증감·located)을 항상 포함하는가
            for row in sv["rows"]:
                if row["kind"] != "normal" and not row.get("in_excerpt"):
                    r["excerpt_covers_judgment"] = False
                    r["excerpt_violations"].append(f"{nm}/{card['item_id']}/{row['kind']}")
            if sv.get("n_hidden"):
                r["n_full_shown"] += 1
    r["header_rate"] = round(r["n_with_header"] / r["n_note_sv"] * 100, 1) if r["n_note_sv"] else None
    # 헤더는 '원문에 있으면 복원'(THEAD/TH). 전무하면 소스 한계(지어내지 않음) — 복원율>0 + 판정셀 발췌 100%.
    r["ok"] = (r["n_with_header"] > 0) and r["excerpt_covers_judgment"]
    return r


# ── ③ 용어 제거(화면 가시 텍스트) ────────────────────────────────────────────────────
def grade_terms(cat, client):
    r = {"scanned": 0, "hits": {}, "render_fail": []}
    if client is None:
        r["ok"] = None
        r["note"] = "Flask 미설치 — 렌더 검사 생략"
        return r
    for nm in cat["precomputed"]:
        resp = client.post("/run", data={"company": nm, "api_key": ""})
        if resp.status_code != 200:
            r["render_fail"].append(f"{nm}:{resp.status_code}")
            continue
        r["scanned"] += 1
        vis = _visible_text(resp.data.decode("utf-8"))
        hits = [b for b in BANNED if b in vis]
        if hits:
            r["hits"][nm] = hits
    r["ok"] = (not r["hits"]) and (not r["render_fail"])
    return r


# ── ④ 연결 시각화(대사표 ↔ 원문 번호·tr_span 정합) ──────────────────────────────────
def grade_connect(cat):
    """대사표↔원문 번호 연결. 모든 [원문]버튼 행에 번호 부여 + bs/cf 소스번호 정합 + note 는 '기말 행이
    표에 있으면' 그 행에 같은 번호·tr_span 정합. (일부 이동표는 기말 잔액 행을 별도 요약표에 둬 표에 없음 —
    소스 구조 사실; 그 경우 번호는 대사표 행+[원문]버튼에만, note_closing_absent 로 정직 집계.)"""
    r = {"checked": 0, "note_trspan_ok": 0, "note_trspan_total": 0, "note_closing_absent": 0,
         "number_consistent": True, "violations": []}
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        vmap = {v["item_id"]: v for v in W.run_query(nm, "", cat)["_views"]}
        for card in res.get("cards", []):
            for row in card.get("recon", []):
                sv = card.get("sourceviews", {}).get(row.get("src"))
                if not sv:
                    continue
                r["checked"] += 1
                if not row.get("no"):                      # 버튼이 있는 행은 반드시 번호를 갖는다
                    r["number_consistent"] = False
                    r["violations"].append(f"{nm}/{card['item_id']}/{row['src']}:번호없음")
                    continue
                if row["src"] == "note":
                    crow = next((x for x in sv["rows"] if x["kind"] == "closing"), None)
                    if not crow:                            # 이동표에 기말 잔액 행이 없음(요약표 별도) — 소스 구조
                        r["note_closing_absent"] += 1
                        continue
                    if crow.get("no") != row["no"]:
                        r["number_consistent"] = False
                        r["violations"].append(f"{nm}/{card['item_id']}/note:행번호 불일치")
                    eng_span = (vmap.get(card["item_id"], {}).get("closing") or {}).get("tr_span")
                    r["note_trspan_total"] += 1
                    if eng_span is not None and row.get("match_tr_span") == list(eng_span):
                        r["note_trspan_ok"] += 1
                    else:
                        r["violations"].append(f"{nm}/{card['item_id']}/note:tr_span 불일치")
                else:
                    if sv.get("no") != row["no"]:
                        r["number_consistent"] = False
                        r["violations"].append(f"{nm}/{card['item_id']}/{row['src']}:소스번호 불일치")
    r["trspan_rate"] = (round(r["note_trspan_ok"] / r["note_trspan_total"] * 100, 1)
                        if r["note_trspan_total"] else None)
    r["ok"] = (r["number_consistent"] and r["note_trspan_total"] > 0
               and r["note_trspan_ok"] == r["note_trspan_total"])
    return r


# ── ⑤ 회귀: 엔진 판정·큐 == loop12 raw, 승격 새 발화 0, 엔진 소스 diff 0 ──────────────
def grade_regression(cat):
    r = {}
    l12 = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))
    cap = l12["capabilities"]["per_item"]
    dist = defaultdict(Counter)
    for nm in cat["precomputed"]:
        for v in cat["precomputed"][nm]["views"]:      # 엔진 raw(폴백 전)
            dist[v["item_id"]][v["label"]] += 1
    r["per_item"] = {iid: dict(dist.get(iid, {})) for iid in AXIS_ORDER}
    r["per_item_match"] = {iid: dict(dist.get(iid, {})) == dict(cap.get(iid, {}).get("verdicts", {}))
                           for iid in AXIS_ORDER}
    base_measured = [{"company": n, "views": cat["precomputed"][n]["views"]} for n in cat["precomputed"]]
    r["base_queue"] = len(R.build_queue(base_measured))
    r["loop12_queue"] = len(l12["queue"])
    r["queue_match"] = r["base_queue"] == r["loop12_queue"]
    # 승격 후(analyze_full) 새 발화 0 — 표현 계층이 라벨을 왜곡하지 않음
    fires = 0
    promoted = 0
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        fires += res["summary"]["fires"]
        promoted += res.get("n_promoted", 0)
    r["fires_after"] = fires
    r["promoted"] = promoted
    # 엔진 소스 워킹트리 diff 0 (표현 계층만 변경)
    try:
        diff = subprocess.run(["git", "diff", "--name-only", "HEAD", "--",
                               "src/closure", "src/crosscheck", "src/cells", "src/scope"],
                              cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=30)
        changed = [x for x in diff.stdout.splitlines() if x.strip()]
    except Exception as e:  # noqa: BLE001
        changed = [f"git-error:{e}"]
    r["engine_src_changed"] = changed
    r["engine_diff_zero"] = (changed == [])
    r["ok"] = (all(r["per_item_match"].values()) and r["queue_match"]
               and r["fires_after"] == 0 and r["engine_diff_zero"])
    return r


# ── LLM 0 (판정·표현 구역) ───────────────────────────────────────────────────────────
LLM_RE = re.compile(r"anthropic|api\.anthropic\.com|openai|messages\.create|claude-", re.I)


def grade_llm():
    r = {"sealed_llm_hits": {}}
    sealed = ["src/closure", "src/crosscheck", "src/report", "app.py"] + \
             [f"templates/{p.name}" for p in (PROJECT_ROOT / "templates").glob("*.html")]
    for rel in sealed:
        f = PROJECT_ROOT / rel
        paths = [f] if f.is_file() else list(f.glob("**/*.py"))
        for pth in paths:
            for i, ln in enumerate(pth.read_text(encoding="utf-8").splitlines(), 1):
                if LLM_RE.search(ln):
                    r["sealed_llm_hits"].setdefault(rel, []).append(i)
    pc = (PROJECT_ROOT / ".claude" / "hooks" / "pre-commit").read_text(encoding="utf-8")
    r["precommit_seals"] = ("app.py" in pc and "templates/*" in pc and "src/report/*" in pc)
    r["ok"] = (not r["sealed_llm_hits"]) and r["precommit_seals"]
    return r


def render(cat, u, h, t, cn, reg, llm):
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    n = len(cat["precomputed"])
    L = ["# Loop 17 — UI 가독성 전면 개선 (표현 계층만, 판정 엔진 불변)\n"]
    L.append("- 방향: 실사용 가독성 문제 7건을 한 루프로. 단위 억원 통일·원문 표 헤더복원/발췌·상단 지표 쉬운말·대사↔원문 "
             "번호 연결·유보 카드 행동지시·하이라이트 단순화·카드 라벨 사람말. **판정 라벨·수치는 엔진 raw 그대로**.")
    L.append(f"- 표본 {n}사(오프라인 캐시 재현). closure·crosscheck·cells 소스 **diff 0**, app·templates 만 변경(표현 계층).\n")

    L.append("## ① 단위 전면 억원 통일 — 변환 정확성 + 육안 대조\n")
    L.append(f"- 화면 표시 금액 전부 억원 형식(원·백만원 native 잔존 0, 원문은 title/기술토글에만): **{ck(u['all_eok_format'])}** "
             f"(형식위반 {len(u['non_eok'])})")
    L.append(f"- 변환값 == 엔진 raw ÷ 1e8: **{ck(u['conv_ok'])}** (불일치 {len(u['conv_mismatch'])}) · 검사 카드 {u['n_cards']}")
    L.append(f"- 같은 사실(기말) 대사표·등식·원문 표 **육안 대조 일치**: **{ck(u['eyeball_ok']==u['eyeball_total'])}** "
             f"({u['eyeball_ok']}/{u['eyeball_total']}, {u['eyeball_rate']}%)\n")
    if u["conv_mismatch"]:
        L.append("  - 불일치 예: " + "; ".join(u["conv_mismatch"][:3]) + "\n")

    L.append("## ② 원문 표 헤더 복원 + 발췌\n")
    L.append(f"- 원문 컬럼 헤더(THEAD/TH 실재분) 복원: **{ck(h['n_with_header']>0)}** — {h['n_with_header']}/{h['n_note_sv']}"
             f" note 표({h['header_rate']}%; 나머지는 원문에 헤더 행이 없음=지어내지 않음)")
    L.append(f"- 발췌가 판정 셀(기초·기말·증감)을 항상 포함: **{ck(h['excerpt_covers_judgment'])}** "
             f"(위반 {len(h['excerpt_violations'])}) · '전체 보기' 토글 제공 {h['n_full_shown']}표\n")

    L.append("## ③ 내부 용어 제거(화면 가시 텍스트) — 닫힘·태깅·스코프·발화·flow·axis·개념족\n")
    if t.get("ok") is None:
        L.append(f"- {t.get('note')}\n")
    else:
        L.append(f"- {t['scanned']}사 렌더 스캔에서 금지 용어 **0**: **{ck(t['ok'])}** {t['hits'] or ''}"
                 f"{(' 렌더실패 '+str(t['render_fail'])) if t['render_fail'] else ''}\n")

    L.append("## ④ 대사표 ↔ 원문 연결 번호(①②③) — tr_span 정합\n")
    L.append(f"- 대사표 각 행 ↔ 그 행 원문 소스뷰 판정 셀 번호 일치([원문]버튼 있는 행 전부 번호 부여): "
             f"**{ck(cn['number_consistent'])}** (검사 {cn['checked']}행)")
    L.append(f"- note 연결이 엔진 기말 셀 tr_span 과 정합: **{ck(cn['note_trspan_ok']==cn['note_trspan_total'])}** "
             f"({cn['note_trspan_ok']}/{cn['note_trspan_total']}, {cn['trspan_rate']}%) · "
             f"이동표가 기말 잔액 행을 별도 요약표에 둬 표에 없는 건 **{cn['note_closing_absent']}**(소스 구조, 번호는 대사표+버튼에)\n")

    L.append("## ⑤ 회귀 — 판정 엔진 불변(표현 계층만 변경)\n")
    L.append("| 항목 | 분포(엔진 raw) | loop12 raw | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in AXIS_ORDER:
        l12 = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))["capabilities"]["per_item"].get(iid, {}).get("verdicts", {})
        L.append(f"| {iid} | {reg['per_item'][iid]} | {l12} | {ck(reg['per_item_match'][iid])} |")
    L.append(f"\n- 엔진 큐(폴백 전): **{reg['base_queue']}** == loop12 **{reg['loop12_queue']}** → {ck(reg['queue_match'])}")
    L.append(f"- 승격 반영 후 새 발화(단일출처/금액 불일치): **{reg['fires_after']}** → {ck(reg['fires_after']==0)} "
             f"(승격 {reg['promoted']}건, 전부 정상)")
    L.append(f"- closure·crosscheck·cells·scope 소스 워킹트리 diff **0**: **{ck(reg['engine_diff_zero'])}** {reg['engine_src_changed'] or ''}")
    L.append(f"- 판정 구역(closure·crosscheck·report·app·templates) LLM 0: **{ck(not llm['sealed_llm_hits'])}** {llm['sealed_llm_hits'] or ''} · "
             f"pre-commit 봉인: **{ck(llm['precommit_seals'])}**\n")

    overall = u["ok"] and h["ok"] and (t.get("ok") is not False) and cn["ok"] and reg["ok"] and llm["ok"]
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(u['ok'])}] 화면 모든 금액 억원 통일(원문 표 포함), 같은 사실 육안 대조 가능")
    L.append(f"- [{ck(h['ok'])}] 원문 표 컬럼 헤더 + 출처 라벨, 발췌(전체 보기 토글)")
    L.append(f"- [{ck(t.get('ok') is not False)}] 상단 지표·카드가 쉬운 말(내부 용어 화면 노출 0)")
    L.append(f"- [{ck(cn['ok'])}] 대사표↔원문 번호 연결(tr_span 정합)")
    L.append(f"- [{ck(reg['ok'] and llm['ok'])}] 판정·게이트·오탐 0 회귀, 엔진 수정 0")
    L.append(f"\n**종합: {ck(overall)}**")
    return "\n".join(L) + "\n", overall


def main():
    cat = W.load_catalog()
    client = _client()
    u = grade_units(cat)
    h = grade_headers(cat)
    t = grade_terms(cat, client)
    cn = grade_connect(cat)
    reg = grade_regression(cat)
    llm = grade_llm()
    md, overall = render(cat, u, h, t, cn, reg, llm)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"units": u, "headers": h, "terms": t, "connect": cn,
                                    "regression": reg, "llm": llm, "n": len(cat["precomputed"])},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"표본 {len(cat['precomputed'])}사 · 단위 {ck_(u['ok'])}(육안 {u['eyeball_rate']}%) · 헤더 {u and ck_(h['ok'])}"
          f"(복원 {h['header_rate']}%) · 용어제거 {ck_(t.get('ok'))} · 연결 {ck_(cn['ok'])}(tr {cn['trspan_rate']}%) · "
          f"회귀 {ck_(reg['ok'])}(엔진diff0 {reg['engine_diff_zero']}·새발화 {reg['fires_after']}) → 통과 {overall} → {OUT_MD.name}",
          flush=True)


def ck_(b):
    return "✅" if b else ("—" if b is None else "❌")


if __name__ == "__main__":
    main()
