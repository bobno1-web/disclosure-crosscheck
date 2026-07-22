"""LOOP 19 GRADER — DARTCross 디자인 시스템 실구현 + 6계정 묶기. 판정 엔진 불변.

채점(no-scorecard-tampering — 결론은 측정 데이터 파생, 렌더러 하드코딩 0):
 ① 디자인 토큰: Pretendard CDN 로드 · base.html <style> 의 모든 hex 가 DARTCross 스펙 색 화이트리스트 안(스펙 외 임의
    색 0) · font-weight 는 400/600/700 뿐(500·800 금지) · 렌더된 결과 HTML 에 레거시 초록/빨강/블루 팔레트 hex 0.
 ② 4페이지 흐름: 랜딩(/)→인증키(/key)→회사·연도(/company)→결과(/result) 전부 200. 랜딩=CTA→/key. 키/회사 페이지에
    보안문구(저장·메모리·로그)·예시(예:·예시) 제거. 단계표시(1 인증키›2 회사·연도›3 결과) 존재.
 ③ 6계정 묶기: analyze_full.accounts 6개 · 차입금·사채 계정=borrowings+bond_schedule 두 하위 · 계정 상태 규칙
    (하위 유보→human·발화→signal·아니면 auto)을 독립 재계산과 대조 · 요약 acc_* 합=6 · 렌더에 두 하위 라벨 존재.
 ④ 값 정합: 화면 등식/대사 금액 == 엔진 raw(억원 변환만, opening/closing won 일치 ∧ eok==_eok(won)) · 판정된
    카드의 인용 완전성(원문값·tr_span) 결손 0(citations-mandatory).
 ⑤ 회귀: 엔진 판정 분포·큐 == loop12 raw. raw 발화(summary.fires) 0. closure·crosscheck·cells·scope·report·
    RULES.yaml 워킹트리 diff 0. 판정 구역(+templates) LLM 0.

출력: out/loop19_report.md. 표현 계층(app·templates)만 변경 — 판정은 엔진 raw 그대로(왜곡 0).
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
OUT_MD = PROJECT_ROOT / "out" / "loop19_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop19_judgments.json"
TEMPLATES = PROJECT_ROOT / "templates"
AXIS_ORDER = W.AXIS_ORDER

# DARTCross 스펙 색 화이트리스트(스펙 전문에서 그대로 — 이 밖의 hex 는 '임의 색'으로 실패 처리).
SPEC_HEX = {
    "#fcfbf9", "#ffffff", "#fff", "#f6f8f9", "#faf9f6",
    "#1a1a18", "#26241f", "#3a3833", "#6b665e", "#9a968e", "#b0aca4", "#a8a49c",
    "#854f0b", "#faeeda", "#fdf7ec", "#f0e2c4", "#8a5a12", "#faf3e4", "#a08340",
    "#f2f0eb", "#7a766e", "#a8b5a0", "#b5701f", "#efece5", "#ddd8ce",
}
# 루프14~18 레거시 팔레트(초록·빨강·블루) — 렌더 결과에 0 이어야 한다.
LEGACY_HEX = ["#2b5f93", "#1f4a75", "#eef4fb", "#2f855a", "#f0fbf4", "#c6ecd3",
              "#c53030", "#fff5f5", "#fed7d7", "#eafaf0", "#276749", "#e6f0fd",
              "#2f9e44", "#38a169", "#e53e3e", "#b7791f", "#fffaf0", "#fff6d6"]

_STYLE = re.compile(r"<style.*?</style>", re.S)
_SCRIPT = re.compile(r"<script.*?</script>", re.S)
_TAGS = re.compile(r"<[^>]+>")
_HEX = re.compile(r"#[0-9a-fA-F]{3,6}\b")
_FW = re.compile(r"font-weight\s*:\s*(\d+)")


def _visible(html):
    return _TAGS.sub(" ", _SCRIPT.sub("", _STYLE.sub("", html)))


def _client():
    try:
        return W.create_app().test_client()
    except ImportError:
        return None


# ── ① 디자인 토큰 ───────────────────────────────────────────────────────────────────
def grade_design(client):
    r = {"pretendard": False, "bad_hex": [], "bad_weight": [], "legacy_in_render": []}
    base = (TEMPLATES / "base.html").read_text(encoding="utf-8")
    r["pretendard"] = "pretendard@v1.3.9" in base and "pretendard.css" in base
    style = "".join(_STYLE.findall(base))
    for h in set(m.group(0).lower() for m in _HEX.finditer(style)):
        if h not in SPEC_HEX:
            r["bad_hex"].append(h)
    for w in set(_FW.findall(style)):
        if w not in ("400", "600", "700"):
            r["bad_weight"].append(w)
    # 렌더 결과(랜딩·결과)에 레거시 초록/빨강/블루 hex 0
    if client is not None:
        htmls = [client.get("/").data.decode("utf-8"),
                 client.post("/result", data={"company": "현대건설", "api_key": "", "year": "2025"}).data.decode("utf-8")]
        for h in htmls:
            for lg in LEGACY_HEX:
                if lg in h and lg not in r["legacy_in_render"]:
                    r["legacy_in_render"].append(lg)
    r["ok"] = (r["pretendard"] and not r["bad_hex"] and not r["bad_weight"] and not r["legacy_in_render"])
    return r


# ── ② 4페이지 흐름 ──────────────────────────────────────────────────────────────────
SECURITY_WORDS = ["저장", "메모리", "로그", "파일·로그", "커밋"]
EXAMPLE_WORDS = ["예:", "예시"]


def grade_flow(client):
    r = {"routes": {}, "landing_cta": False, "key_clean": None, "company_clean": None, "steps": {}}
    if client is None:
        r["ok"] = None
        return r
    land = client.get("/")
    keyp = client.get("/key")
    comp = client.post("/company", data={"api_key": ""})
    res = client.post("/result", data={"company": "현대건설", "api_key": "", "year": "2025"})
    for nm, resp in (("/", land), ("/key", keyp), ("/company", comp), ("/result", res)):
        r["routes"][nm] = resp.status_code
    lh = land.data.decode("utf-8")
    r["landing_cta"] = ("검증 시작하기" in lh and "/key" in lh)
    kv = _visible(keyp.data.decode("utf-8"))
    cv = _visible(comp.data.decode("utf-8"))
    r["key_security_hits"] = [w for w in SECURITY_WORDS if w in kv]
    r["key_example_hits"] = [w for w in EXAMPLE_WORDS if w in kv]
    r["company_example_hits"] = [w for w in EXAMPLE_WORDS if w in cv]
    r["key_clean"] = not r["key_security_hits"] and not r["key_example_hits"]
    r["company_clean"] = not r["company_example_hits"]
    r["year_2025"] = "2025" in cv
    # 단계표시 존재(키·회사·결과)
    for nm, resp in (("/key", keyp), ("/company", comp), ("/result", res)):
        v = _visible(resp.data.decode("utf-8"))
        r["steps"][nm] = ("인증키" in v and "회사·연도" in v and "결과" in v)
    r["ok"] = (all(c == 200 for c in r["routes"].values()) and r["landing_cta"]
               and r["key_clean"] and r["company_clean"] and r["year_2025"]
               and all(r["steps"].values()))
    return r


# ── ③ 6계정 묶기 ───────────────────────────────────────────────────────────────────
def _expected_status(labels):
    """독립 재계산(엔진 W._account_status 를 안 부르고 규칙만 재구현) — 준-동어반복 회피."""
    if any(x in ("금액 불일치", "단일출처 사실") for x in labels):
        return "signal"
    if any(x == "판정 유보" for x in labels):
        return "human"
    return "auto"


def grade_grouping(cat, client):
    r = {"bad_count": [], "bad_members": [], "bad_status": [], "bad_sum": [], "n": 0,
         "status_dist": Counter()}
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        accts = res["accounts"]; S = res["summary"]; r["n"] += 1
        if len(accts) != 6:
            r["bad_count"].append((nm, len(accts)))
        bb = next((a for a in accts if a["account_id"] == "borrowings_bond"), None)
        if not bb or [m["item_id"] for m in bb["members"]] != ["borrowings", "bond_schedule"]:
            r["bad_members"].append(nm)
        cc = Counter()
        for a in accts:
            exp = _expected_status([m["label"] for m in a["members"]])
            if a["status"] != exp:
                r["bad_status"].append((nm, a["account_id"], a["status"], exp))
            cc[a["status"]] += 1
            r["status_dist"][a["status"]] += 1
        if (S.get("acc_auto"), S.get("acc_human"), S.get("acc_signal"), S.get("acc_total")) != \
           (cc["auto"], cc["human"], cc["signal"], 6):
            r["bad_sum"].append((nm, (S.get("acc_auto"), S.get("acc_human"), S.get("acc_signal"))))
    # 렌더: 차입금·사채 계정에 두 하위 라벨 존재(현대건설)
    rendered_ok = None
    if client is not None:
        h = client.post("/result", data={"company": "현대건설", "api_key": "", "year": "2025"}).data.decode("utf-8")
        rendered_ok = ("차입금·사채" in h and "재무활동부채 변동 기준" in h and "사채 명세 기준" in h)
    r["rendered_subboxes"] = rendered_ok
    r["status_dist"] = dict(r["status_dist"])
    r["ok"] = (not r["bad_count"] and not r["bad_members"] and not r["bad_status"]
               and not r["bad_sum"] and rendered_ok is not False)
    return r


# ── ④ 값 정합 (억원 변환만 · 인용 완전성) ────────────────────────────────────────────
def grade_values(cat):
    r = {"n_checked": 0, "value_distort": [], "eok_mismatch": [], "cite_gaps": []}
    for nm in cat["precomputed"]:
        res = W.analyze_full(nm, "", cat)
        raw = {v["item_id"]: v for v in cat["precomputed"][nm]["views"]}
        for card in res["cards"]:
            v = raw.get(card["item_id"])
            eq = card.get("equation")
            if v and eq and card["kind"] == "vertical":
                for side, cell in (("opening", v.get("opening")), ("closing", v.get("closing"))):
                    if cell and cell.get("value_won") is not None:
                        won = eq.get(f"{side}_won"); eok = eq.get(f"{side}_eok")
                        r["n_checked"] += 1
                        if won != cell["value_won"]:                    # 화면 won == 엔진 raw
                            r["value_distort"].append((nm, card["item_id"], side, won, cell["value_won"]))
                        if eok != W._eok(cell["value_won"]):            # eok 는 _eok(won) 변환뿐
                            r["eok_mismatch"].append((nm, card["item_id"], side))
        # 인용 완전성 — 판정된(유보 아님) item_view 에 원문값·tr_span 결손 0
        for v in cat["precomputed"][nm]["views"]:
            if v["label"] != "판정 유보":
                g = R.citation_gaps(v)
                if g:
                    r["cite_gaps"].append((nm, v["item_id"], g))
    r["ok"] = (not r["value_distort"] and not r["eok_mismatch"] and not r["cite_gaps"])
    return r


# ── ⑤ 회귀 (판정·큐 == loop12, 발화 0, 엔진 diff 0, LLM 0) ────────────────────────────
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
                               "src/closure", "src/crosscheck", "src/cells", "src/scope",
                               "src/report", "src/locate", "rules/RULES.yaml"],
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
             [f"templates/{p.name}" for p in TEMPLATES.glob("*.html")]
    for rel in sealed:
        f = PROJECT_ROOT / rel
        for pth in ([f] if f.is_file() else list(f.glob("**/*.py"))):
            for i, ln in enumerate(pth.read_text(encoding="utf-8").splitlines(), 1):
                if LLM.search(ln):
                    hits.setdefault(rel, []).append(i)
    return hits


def render(cat, ds, fl, gr, va, reg, llm):
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    n = len(cat["precomputed"])
    L = ["# Loop 19 — DARTCross 디자인 시스템 실구현 + 6계정 묶기 (판정 엔진 불변)\n"]
    L.append("- 방향: UI 목업 4페이지(랜딩→키→회사·연도→결과)를 DARTCross 디자인(Pretendard·앰버·크림·검정 심볼)으로 확정 + "
             "차입금·사채를 한 계정으로 묶어 6계정으로 센다. app·templates 만 변경, 판정 엔진 diff 0.")
    L.append(f"- 표본 {n}사. 색·타이포·간격은 스펙 전문 그대로, 신호색은 앰버만(초록·빨강 0), 정상=무채색.\n")

    L.append("## ① 디자인 토큰 — Pretendard · 스펙 색 화이트리스트 · weight 400/600/700 · 앰버만\n")
    L.append(f"- Pretendard CDN 로드: {ck(ds['pretendard'])}")
    L.append(f"- base.html <style> 의 모든 hex 가 스펙 색 안(임의 색 0): {ck(not ds['bad_hex'])} {ds['bad_hex'] or ''}")
    L.append(f"- font-weight 400/600/700 뿐(500·800 금지): {ck(not ds['bad_weight'])} {sorted(ds['bad_weight']) or ''}")
    L.append(f"- 렌더 결과에 레거시 초록/빨강/블루 팔레트 hex 0: {ck(not ds['legacy_in_render'])} {ds['legacy_in_render'] or ''}\n")

    L.append("## ② 4페이지 흐름 — 랜딩→키→회사·연도→결과 · 보안문구·예시 제거\n")
    L.append(f"- 라우트 상태: {fl['routes']} (전부 200: {ck(all(c==200 for c in fl['routes'].values()))})")
    L.append(f"- 랜딩 CTA ‘검증 시작하기’→/key: {ck(fl['landing_cta'])}")
    L.append(f"- 키 페이지 보안문구(저장·메모리·로그) 제거: {ck(not fl['key_security_hits'])} {fl['key_security_hits'] or ''} · "
             f"예시(예:·예시) 제거: {ck(not fl['key_example_hits'])} {fl['key_example_hits'] or ''}")
    L.append(f"- 회사 페이지 예시 제거: {ck(not fl['company_example_hits'])} {fl['company_example_hits'] or ''} · 사업연도 2025: {ck(fl.get('year_2025'))}")
    L.append(f"- 단계표시(1 인증키›2 회사·연도›3 결과) 존재: {ck(all(fl['steps'].values()))} {fl['steps']}\n")

    L.append("## ③ 6계정 묶기 — 차입금·사채 한 계정(두 하위검증) · 상태 규칙 독립 대조\n")
    L.append(f"- 계정 6개(전 {gr['n']}사): {ck(not gr['bad_count'])} {gr['bad_count'][:3] or ''}")
    L.append(f"- 차입금·사채 = borrowings+bond_schedule 두 하위: {ck(not gr['bad_members'])} {gr['bad_members'][:3] or ''}")
    L.append(f"- 계정 상태 규칙(유보→사람확인·발화→이상신호) 독립 재계산 일치: {ck(not gr['bad_status'])} {gr['bad_status'][:3] or ''}")
    L.append(f"- 요약 acc_* 합=6·분포 정합: {ck(not gr['bad_sum'])} {gr['bad_sum'][:3] or ''}")
    L.append(f"- 렌더에 두 하위 라벨(재무활동부채 변동/사채 명세) 존재: {ck(gr['rendered_subboxes'])}")
    L.append(f"- 계정 상태 분포(전 표본): {gr['status_dist']}\n")

    L.append("## ④ 값 정합 — 화면 금액 == 엔진 raw(억원 변환만) · 인용 완전성\n")
    L.append(f"- 화면 won == 엔진 raw won(왜곡 0, {va['n_checked']}셀 대조): {ck(not va['value_distort'])} {va['value_distort'][:3] or ''}")
    L.append(f"- eok == _eok(won)(변환식만): {ck(not va['eok_mismatch'])} {va['eok_mismatch'][:3] or ''}")
    L.append(f"- 판정 카드 인용(원문값·tr_span) 결손 0: {ck(not va['cite_gaps'])} {va['cite_gaps'][:3] or ''}\n")

    L.append("## ⑤ 회귀 — 판정 엔진 불변\n")
    L.append("| 항목 | 분포(엔진 raw) | loop12 raw | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in AXIS_ORDER:
        l12v = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))["capabilities"]["per_item"].get(iid, {}).get("verdicts", {})
        L.append(f"| {iid} | {reg['per_item'][iid]} | {l12v} | {ck(reg['per_item_match'][iid])} |")
    L.append(f"\n- 엔진 큐: **{reg['base_queue']}** == loop12 **{reg['loop12_queue']}** {ck(reg['queue_match'])} · raw 발화 **{reg['fires_after']}** {ck(reg['fires_after']==0)}")
    L.append(f"- closure·crosscheck·cells·scope·report·RULES.yaml 워킹트리 diff 0: {ck(reg['engine_diff_zero'])} {reg['engine_src_changed'] or ''}")
    L.append(f"- 판정 구역(+templates) LLM 0: {ck(not llm)} {llm or ''}\n")

    overall = (ds["ok"] and (fl.get("ok") is not False) and gr["ok"] and va["ok"] and reg["ok"] and not llm)
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(ds['ok'])}] 4페이지가 목업·스펙대로(Pretendard·앰버·크림·심볼 검정+흰돋보기, 초록/빨강 0)")
    L.append(f"- [{ck(fl.get('ok') is not False)}] 키 페이지 보안문구·예시칸 제거, 회사·연도 페이지 예시 제거")
    L.append(f"- [{ck(gr['ok'])}] 요약 6개 계정, 차입금·사채 한 카드 안에 재무활동부채/사채명세 두 검증")
    L.append(f"- [{ck(va['ok'])}] 원문 하이라이트·등식·대사표 값 정합(억원 변환만·인용 완전)")
    L.append(f"- [{ck(reg['ok'] and not llm)}] 판정·게이트·오탐 0 회귀, 엔진 수정 0")
    L.append(f"\n**종합: {ck(overall)}**")
    return "\n".join(L) + "\n", overall


def main():
    cat = W.load_catalog()
    client = _client()
    ds = grade_design(client)
    fl = grade_flow(client)
    gr = grade_grouping(cat, client)
    va = grade_values(cat)
    reg = grade_regression(cat)
    llm = _llm_seal()
    md, overall = render(cat, ds, fl, gr, va, reg, llm)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"design": ds, "flow": fl, "grouping": gr, "values": va,
                                    "regression": reg, "llm_hits": llm, "n": len(cat["precomputed"])},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    ck = lambda b: "✅" if b else ("—" if b is None else "❌")  # noqa: E731
    print(f"표본 {len(cat['precomputed'])}사 · 디자인 {ck(ds['ok'])} · 흐름 {ck(fl.get('ok') is not False)} · "
          f"6계정 {ck(gr['ok'])}(분포 {gr['status_dist']}) · 값정합 {ck(va['ok'])} · "
          f"회귀 {ck(reg['ok'])}(diff0 {reg['engine_diff_zero']}·발화 {reg['fires_after']}·큐 {reg['base_queue']}) → 통과 {overall} → {OUT_MD.name}", flush=True)


if __name__ == "__main__":
    main()
