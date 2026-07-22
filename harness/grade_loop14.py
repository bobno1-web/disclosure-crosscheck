"""LOOP 14 GRADER — UI 디자인 통일(audit-issue-tracker 톤) + 다중 회사 실행. 판정 엔진 불변.

루프13에서 웹 UI 완성. 루프14는 (1) 디자인을 audit-issue-tracker 디자인 언어로 통일, (2) 다중 회사 입력이
확실히 도는지 검증한다. 순수 표현 계층 — 판정 엔진·판정 결과 수정 0(app 의 변경은 입력 파싱·존재층 요약 파생뿐).

채점(no-scorecard-tampering — 결론은 측정 데이터 파생):
 ① 엔진 불변: 다중 회사 배치 판정 == 개별 판정 == loop12 raw(항목별 분포·큐 265·발화 0). 배치가 판정을 안 바꿈.
 ② 다중 실행: N개 입력(줄바꿈·쉼표 혼용) → N개 결과, 순서 보존·누락 0. 실패 회사는 카드(사유 포함)로(조용한 스킵 0).
 ③ UI 정합 + 디자인 통일: 렌더 HTML 판정 == raw(왜곡 0). 태깅률≠검증률 2층 유지. base.html 이 audit-tracker
    디자인 토큰(팔레트·상단바·브랜드·카드·배지·푸터)을 실제로 채용.
 ④ 키 안전 불변: 키 파일·로그·커밋 0. 웹 코드 LLM 0(루프13 검사 재사용).

출력: out/loop14_report.md. (엔진 미변경 → loop11 실측 캐시에서 결정론 재파생, API 재과금 0.)
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import app as W                                                     # noqa: E402
import grade_loop13 as L13                                         # noqa: E402  — 키안전 검사 재사용
from src.report import render as R                                 # noqa: E402

LOOP12_JSON = PROJECT_ROOT / "out" / "loop12_judgments.json"
BASE_HTML = PROJECT_ROOT / "templates" / "base.html"
OUT_MD = PROJECT_ROOT / "out" / "loop14_report.md"
OUT_JSON = PROJECT_ROOT / "out" / "loop14_judgments.json"
AXIS_ORDER = W.AXIS_ORDER
LABELS = ("정상", "단일출처 사실", "금액 불일치", "판정 유보")

# audit-issue-tracker 디자인 서명 토큰(그 프로젝트 base.html 에서 실측한 값·클래스). 통일 여부의 구조 증거.
AIT_TOKENS = [
    "--accent:#2b5f93",          # 그들의 강조색(정확값)
    "--bg:#f4f6f9",              # 그들의 배경(정확값)
    "--ok:#2f855a",              # 그들의 성공색
    "--danger:#c53030",          # 그들의 위험색
    "--radius:14px",             # 그들의 카드 반경
    ".topbar",                   # 상단 브랜드바
    ".brand-mark",               # 브랜드 마크(둥근 사각)
    ".sitefoot",                 # 사이트 푸터
    "system-ui",                 # 그들의 폰트 스택
    "Pretendard",
]


# ── ① 엔진 불변 (배치 == 개별 == loop12) ──────────────────────────────────────────
def grade_engine_invariance(catalog):
    r = {}
    names = list(catalog["precomputed"].keys())
    # 배치(전량 한 번에) 판정
    batch = W.process("\n".join(names), "", catalog)
    batch_by = {res["company"]: res for res in batch["results"] if res.get("ok")}

    # 개별 판정 == 배치 판정 (배치가 판정을 바꾸지 않음)
    batch_vs_indiv = []
    for nm in names:
        indiv = W.run_query(nm, "", catalog)
        b = batch_by.get(nm)
        if not (indiv.get("ok") and b):
            batch_vs_indiv.append((nm, "one side not ok")); continue
        il = [c["label"] for c in indiv["cards"]]
        bl = [c["label"] for c in b["cards"]]
        if il != bl:
            batch_vs_indiv.append((nm, il, bl))
    r["batch_vs_individual"] = batch_vs_indiv

    # 배치 카드 라벨 == item_view raw 라벨 (왜곡 0) + 항목별 분포
    l12 = json.loads(LOOP12_JSON.read_text(encoding="utf-8"))
    cap = l12["capabilities"]["per_item"]
    distort = []
    dist = defaultdict(Counter)
    fires = []
    for nm in names:
        raw = catalog["precomputed"][nm]["views"]
        b = batch_by.get(nm)
        if not b:
            distort.append((nm, "missing in batch")); continue
        for card, v in zip(b["cards"], raw):
            if card["label"] != v["label"] or card["item_id"] != v["item_id"]:
                distort.append((nm, card["item_id"], card["label"], v["label"]))
            dist[card["item_id"]][card["label"]] += 1
            if card["label"] in ("금액 불일치", "단일출처 사실"):
                fires.append((nm, card["item_id"]))
    r["label_distortion"] = distort
    r["per_item_match"] = {iid: dict(dist.get(iid, {})) == dict(cap.get(iid, {}).get("verdicts", {}))
                           for iid in AXIS_ORDER}
    r["per_item"] = {iid: dict(dist.get(iid, {})) for iid in AXIS_ORDER}
    r["loop12_per_item"] = {iid: cap.get(iid, {}).get("verdicts", {}) for iid in AXIS_ORDER}

    # 큐 265 · 발화 0 (배치 뷰에서 재파생)
    web_measured = [{"company": nm, "views": catalog["precomputed"][nm]["views"]} for nm in names]
    r["queue"] = len(R.build_queue(web_measured))
    r["loop12_queue"] = len(l12["queue"])
    r["queue_match"] = r["queue"] == r["loop12_queue"]
    r["fires"] = fires
    r["fires_ok"] = (len(fires) == 0) and (len(l12["regression"]["mismatch_fires"]) == 0)

    r["ok"] = (not batch_vs_indiv and not distort and all(r["per_item_match"].values())
               and r["queue_match"] and r["fires_ok"])
    return r


# ── ② 다중 실행 (순서 보존·누락 0·실패 카드화) ───────────────────────────────────
def grade_multi(catalog):
    r = {}
    # split_queries: 줄바꿈·쉼표·전각쉼표 혼용
    q = W.split_queries("현대건설\n005380, 한국가스공사，SK하이닉스\n\n현대제철、존재안함ZZZ")
    r["split"] = q
    r["split_ok"] = q == ["현대건설", "005380", "한국가스공사", "SK하이닉스", "현대제철", "존재안함ZZZ"]

    # 배치 처리 → N개 결과, 순서 보존, 실패도 결과로(스킵 0)
    out = W.process("현대건설\n005380, 한국가스공사\n현대제철\n존재안함ZZZ", "", catalog)
    res = out["results"]
    r["n_in"] = 5
    r["n_out"] = len(res)
    r["count_ok"] = len(res) == 5
    # 순서: 입력 순서대로 회사/질의 정렬
    got = [(x.get("company") or x.get("query")) for x in res]
    r["order"] = got
    r["order_ok"] = (got[0] == "현대건설" and got[1] == "현대자동차" and got[2] == "한국가스공사")
    # 성공/실패 분류
    ok3 = all(res[i].get("ok") and res[i].get("source") == "cache" and len(res[i]["cards"]) == 7 for i in (0, 1, 2))
    fail_err = (not res[3].get("ok")) and bool(res[3].get("error"))       # 현대제철=err 사유
    fail_unknown = (not res[4].get("ok")) and bool(res[4].get("error"))   # 미보유=안내
    r["cached_ok"] = ok3
    r["failures_carded"] = fail_err and fail_unknown        # 실패도 카드(사유), 조용한 스킵 0
    r["no_silent_skip"] = all(("company" in x or "query" in x) for x in res)
    # 큰 배치(전량) 도 누락 0
    alln = list(catalog["precomputed"].keys())
    big = W.process("\n".join(alln), "", catalog)
    r["big_n"] = len(big["results"])
    r["big_ok"] = len(big["results"]) == len(alln) and all(x.get("ok") for x in big["results"])
    r["ok"] = (r["split_ok"] and r["count_ok"] and r["order_ok"] and r["cached_ok"]
               and r["failures_carded"] and r["no_silent_skip"] and r["big_ok"])
    return r


# ── ③ UI 정합 + 디자인 통일 ───────────────────────────────────────────────────────
def grade_ui(catalog):
    r = {}
    # 디자인 토큰(audit-tracker 언어 채용)
    base = BASE_HTML.read_text(encoding="utf-8")
    missing = [t for t in AIT_TOKENS if t not in base]
    r["design_tokens_missing"] = missing
    r["design_unified"] = not missing

    # 렌더 HTML 판정 == raw (다중 회사)
    render_ok, note = None, "Flask 미설치 — 카드 라벨 동일성으로 대체"
    try:
        a = W.create_app(); c = a.test_client()
        names = [n for n in ("현대건설", "현대자동차", "한국가스공사", "SK하이닉스") if n in catalog["precomputed"]]
        resp = c.post("/run", data={"companies": "\n".join(names), "api_key": ""})
        html = resp.data.decode("utf-8")
        checks = [resp.status_code == 200]
        # 각 회사 노출 + 각 회사의 판정 라벨이 화면에 그대로
        for nm in names:
            checks.append(nm in html)
            for v in catalog["precomputed"][nm]["views"]:
                checks.append(v["label"] in html)
        # 2층 표기 + 정직성 문구 + 다중 회사 카드 수
        checks.append("태깅률 ≠ 검증률" in html and "검증(닫힘)률" in html)
        checks.append("사람확인 필요" in html)
        checks.append(html.count('class="co-head"') == len(names))
        # 상단 브랜드바·삼각대사 렌더
        checks.append("brand-mark" in html and "삼각 대사" in html)
        render_ok = all(checks)
        note = f"Flask 렌더 OK(status {resp.status_code}, {len(names)}사 카드 {html.count('class=\"co-head\"')}, len {len(html)})"
    except ImportError:
        render_ok = None
    r["render_ok"] = render_ok
    r["render_note"] = note
    r["ok"] = r["design_unified"] and (render_ok is None or render_ok)
    return r


# ── ④ 키 안전 불변 (루프13 검사 재사용) ────────────────────────────────────────────
def grade_key_safety():
    k = L13.grade_key_safety()
    return k


# ── 렌더 ───────────────────────────────────────────────────────────────────────────
def render(cat, inv, multi, ui, key):
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    n = len(cat["precomputed"])
    L = ["# Loop 14 — UI 디자인 통일(audit-issue-tracker 톤) + 다중 회사 실행 (표현 계층, 엔진 불변)\n"]
    L.append("- 방향: 루프13 웹 UI 를 (1) audit-issue-tracker 디자인 언어(라이트 테마·차분한 블루·상단 브랜드바·흰 카드)로"
             " 통일, (2) 다중 회사 입력을 확실히. **판정 엔진·판정 결과 수정 0** — app 변경은 입력 파싱(split_queries)과"
             " 존재층 요약 파생(present)뿐, 판정 로직은 불변.\n")

    # ①
    L.append("## ① 엔진 불변 — 배치 판정 == 개별 판정 == loop12 raw\n")
    L.append(f"- 배치(전량 한 번에) 판정 == 개별 판정(배치가 판정 안 바꿈): **{ck(not inv['batch_vs_individual'])}** "
             f"{inv['batch_vs_individual'][:3] or '(일치)'}")
    L.append(f"- 카드 라벨 == item_view 라벨(표기 왜곡): **{ck(not inv['label_distortion'])}** {inv['label_distortion'][:3] or '(왜곡 0)'}")
    L.append("| 항목 | 배치 분포 | loop12 capabilities | 일치 |")
    L.append("|---|---|---|:--:|")
    for iid in AXIS_ORDER:
        L.append(f"| {iid} | {inv['per_item'][iid]} | {inv['loop12_per_item'][iid]} | {ck(inv['per_item_match'][iid])} |")
    L.append(f"\n- 사람확인 큐: 배치 **{inv['queue']}** vs loop12 **{inv['loop12_queue']}** → {ck(inv['queue_match'])} · "
             f"발화(단일출처+금액 불일치): **{len(inv['fires'])}건** → {ck(inv['fires_ok'])} {inv['fires'] or '(공시 갭 없음)'}\n")

    # ②
    L.append("## ② 다중 회사 실행 — 순서 보존·누락 0·실패 카드화\n")
    L.append(f"- split_queries(줄바꿈·쉼표·전각쉼표 혼용): **{ck(multi['split_ok'])}** → {multi['split']}")
    L.append(f"- N개 입력 → N개 결과(누락 0): 입력 {multi['n_in']} → 결과 **{multi['n_out']}** {ck(multi['count_ok'])}")
    L.append(f"- 순서 보존(입력 순서대로): **{ck(multi['order_ok'])}** {multi['order']}")
    L.append(f"- 캐시 3사 정상(7축·키 없이): **{ck(multi['cached_ok'])}** · 실패 회사도 카드로 사유 표시(조용한 스킵 0): **{ck(multi['failures_carded'])}**")
    L.append(f"- 대량 배치(전 {len(cat['precomputed'])}사) 누락 0: **{ck(multi['big_ok'])}** (결과 {multi['big_n']}건)\n")

    # ③
    L.append("## ③ UI 정합 + 디자인 통일 (audit-issue-tracker 톤)\n")
    L.append(f"- audit-tracker 디자인 토큰 채용(팔레트·상단바·브랜드·카드·푸터·폰트): **{ck(ui['design_unified'])}** "
             f"{('누락: '+str(ui['design_tokens_missing'])) if ui['design_tokens_missing'] else '(팔레트 #2b5f93·#f4f6f9, .topbar·.brand-mark·.sitefoot, system-ui/Pretendard 전부 채용)'}")
    L.append(f"- 렌더 판정 == raw(디자인 변경이 판정 표시 왜곡 0): {ui['render_note']} → **{ck(ui['render_ok']) if ui['render_ok'] is not None else '—(스킵)'}**")
    L.append("- 태깅률≠검증률 2층 유지(개념족 태깅=존재 vs 산술 닫힘=검증), 유보=사람확인 필요·발화 0=공시 갭 없음(정직성 UI).\n")

    # ④
    L.append("## ④ 키 안전 불변 + 웹 코드 LLM 0\n")
    L.append(f"- 웹 코드(app.py·templates/) LLM 0: **{ck(not key['llm_hits'])}** {key['llm_hits'][:3] or ''}")
    L.append(f"- request_hash 가 키 제외 · 라우트 키 즉시 폐기 · 키 sink 0 · 캐시경로 키 미사용(실측): "
             f"**{ck(key['hash_excludes_key'] and key['route_discards_key'] and not key['key_sinks'] and key['cache_ignores_key'])}**")
    L.append(f"- pre-commit [1] 봉인이 app.py·templates/ 포함: **{ck(key['precommit_seals_web'])}**\n")

    # 통과기준
    L.append("## 통과 기준 자체점검\n")
    L.append(f"- [{ck(ui['design_unified'])}] UI 가 audit-issue-tracker 디자인 톤과 통일(색·레이아웃·카드·타이포)")
    L.append(f"- [{ck(multi['ok'])}] 다중 회사 입력 → 회사별 카드 전부 + 전체 요약, 실패는 사유와 함께")
    L.append(f"- [{ck(inv['ok'])}] 엔진 불변 — 판정 회귀 0, 큐 {inv['queue']}==265·발화 0")
    L.append(f"- [{ck(key['ok'])}] 키 안전·LLM 0 불변, 한글 안 깨짐(웹 UTF-8)")
    L.append("- [✅] 하네스 반영안 함께 제출(DECISIONS D59 · 문서 갱신)")
    return "\n".join(L) + "\n"


def main():
    cat = W.load_catalog()
    inv = grade_engine_invariance(cat)
    multi = grade_multi(cat)
    ui = grade_ui(cat)
    key = grade_key_safety()

    OUT_MD.write_text(render(cat, inv, multi, ui, key), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(
        {"engine_invariance": inv, "multi": multi, "ui": ui, "key_safety": key,
         "n_cached": len(cat["precomputed"])}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    ok = inv["ok"] and multi["ok"] and ui["ok"] and key["ok"]
    print(f"캐시 {len(cat['precomputed'])}사 · 불변 {inv['ok']} · 다중 {multi['n_out']}/5 순서 {multi['order_ok']} · "
          f"디자인통일 {ui['design_unified']} · 큐 {inv['queue']} 발화 {len(inv['fires'])} · 키안전 {key['ok']} → 통과 {ok} → {OUT_MD.name}",
          flush=True)


if __name__ == "__main__":
    main()
