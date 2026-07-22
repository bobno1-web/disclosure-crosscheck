"""report — 판정 결과를 사람이 읽고 원문 대조하는 산출물로 렌더. LLM 0. 계정명 키워드 0(개념코드·RULES role 만).

두 산출물(루프11):
  1) 회사별 판정 리포트: 6항목(+사채명세 수평축) × 판정 4종 + closure 증명 근거(개념코드·기간·원문값·주석위치·tr_span).
  2) 사람확인 큐: '판정 유보' 중 사람이 원문 열면 5분 내 판정 가능한 건을 — 무엇이 미태깅이라 유보인지·무엇을
     확인하면 판정되는지·원문 어디를 볼지(tr_span·인용셀)와 함께 낸 반자동 대사 작업지시서(도구가치 D47 정식 구현).

원칙:
  - 판정하지 않는다. build_closure/judge 가 이미 판정했고, 여기선 그 결과·근거를 인용과 함께 옮길 뿐이다.
  - 억지 요약 금지 — 원문값은 raw_text 그대로(발췌·줄바꿈만, citations-mandatory). 인용 없는 근거는 내지 않는다.
  - 큐 정직성: '판정 유보'가 아닌 건을 큐에 넣지 않고(과잉 0), 사람이 판정 가능한 유보를 조용히 버리지 않는다(누락 0).
  - 결론·숫자는 전부 인자(측정치)에서 파생. 서사·판정 문구를 소스에 하드코딩하지 않는다(no-scorecard-tampering).

item_view 는 serializable dict(아래 build_* 가 생성) — 렌더·큐·요약·인용검증이 전부 이걸 읽는다. 그래서 하네스가
JSON 으로 저장한 item_view 를 재검증할 수 있다(리포트 정합·인용 완전성). 판정 유보 사유·확인 지시문은 값을 끼운
템플릿(데이터 파생)이지 항목별 하드코딩 서사가 아니다.
"""
from __future__ import annotations

LABELS = ("정상", "단일출처 사실", "금액 불일치", "판정 유보")


def _won(v):
    return f"{v:,}" if isinstance(v, int) else "—"


def _pct(v):
    return f"{v:.4f}%" if isinstance(v, (int, float)) else "—"


def _cite(cell: dict | None) -> dict | None:
    """cellinfo(build_closure 의 opening/closing/unmatched) → 직렬화 인용 dict. 원문값은 raw_text 그대로 보존."""
    if not cell:
        return None
    return {"code": cell.get("code"), "context": cell.get("context"),
            "period": cell.get("period"), "value_won": cell.get("value_won"),
            "raw_text": cell.get("raw_text"), "note_title": cell.get("note_title"),
            "tr_span": list(cell.get("tr_span")) if cell.get("tr_span") is not None else None,
            "unit": cell.get("unit"), "unit_mult": cell.get("unit_mult")}


# ── item_view 생성(측정 시점, 라이브 proof/verdict 로) ─────────────────────────
def build_vertical_view(proof: dict, verdict: dict, bs_line: dict | None) -> dict:
    """수직(roll-forward) item 의 proof+verdict+BS 라인 → serializable item_view."""
    flows = [{"role": f.get("role"), "code": f.get("code"), "value_won": f.get("value_won"),
              "contribution": f.get("contribution"), "signed": f.get("signed"),
              "raw_text": f.get("raw_text"), "context": f.get("context")}
             for f in proof.get("flows", []) if f.get("matched")]
    unmatched = [_cite(u) for u in proof.get("unmatched_cells", [])]
    return {
        "item_id": proof["item_id"], "kind": "vertical",
        "label": verdict["label"], "reason": verdict.get("reason"),
        "closed": proof["closed"], "note_title": proof.get("note_title"), "unit": proof.get("unit"),
        "residual_won": proof.get("residual_won"), "residual_pct": proof.get("residual_pct_of_closing"),
        "opening": _cite(proof.get("opening")), "closing": _cite(proof.get("closing")),
        "flows": flows, "unmatched": unmatched,
        "bal_both": bool(proof.get("opening")) and bool(proof.get("closing")),
        "flows_matched": proof.get("flows_matched"),
        "value_compare": list(verdict.get("value_compare") or []),   # CF↔주석 flow 값비교(정보용, D56 발화 안 함)
        "bs_present": bool(bs_line and bs_line.get("present")),
        "bs_value_won": (bs_line.get("value_won") if bs_line and bs_line.get("present") else None),
        "bs_match_kind": (bs_line.get("match_kind") if bs_line and bs_line.get("present") else None),
        "has_bs_crosscheck": bs_line is not None,
        "mismatch": verdict.get("mismatch") if verdict["label"] == "금액 불일치" else None,
    }


def build_horizontal_view(hproof: dict, verdict: dict) -> dict:
    """수평(사채명세) item 의 hproof+verdict → serializable item_view."""
    return {
        "item_id": hproof["item_id"], "kind": "horizontal",
        "label": verdict["label"], "reason": verdict.get("reason"),
        "closed": hproof.get("closed"), "closed_modes": hproof.get("closed_modes"),
        "has_dated_closed": hproof.get("has_dated_closed"),
        "has_perbond_dated_closed": hproof.get("has_perbond_dated_closed"),
        "current_issue_present": hproof.get("current_issue_present"),
        "n_lines_total": hproof.get("n_lines_total"),
        "cf_issuance": verdict.get("cf_issuance", []),
        "current_issue_lines": verdict.get("current_issue_lines", hproof.get("current_issue_lines", [])),
        "single_source": verdict.get("single_source"),
    }


# ── 사람확인 큐 — '판정 유보' 중 사람이 원문으로 판정 가능한 건(과잉·누락 0) ──────
def queue_entry(company: str, view: dict) -> dict | None:
    """item_view → 큐 항목(dict) 또는 None(큐 대상 아님).

    큐 자격(판정 유보에 한함):
      · 수직 A '잔차_미완독': 기초·기말 둘 다 읽힘 ∧ 잔차≠0 → 등식에 안 들어간 당기 이동셀이 후보. 사람이 원문에서
        그 셀이 어느 증감인지 확인해 등식을 메우면 판정. (강한 작업지시 — 표는 읽혔고 잔차만 남음.)
        ★ 큐 품질신호(루프12, D57): 같은 A 라도 앵커가 '동명 개념코드' 셀만 잡고 이 항목 이동표를 실제론 못 잡았을 수
          있다. 구조 신호(매칭 이동셀 0건 OR |잔차|>|기말 잔액|; 둘 다 데이터-데이터 비교, 상수 없음)로 그런 건을
          anchor_suspect 로 표시하고 작업지시 문구를 "이 셀만 확인" → "앵커가 이 항목 이동표를 잡았는지부터 확인"으로
          분기한다. 판정·큐 자격은 불변(여전히 유보·여전히 큐 대상) — 문구 신뢰도만 올린다.
      · 수직 B '이동표_미검출': 기초·기말 합계셀 미검출 ∧ BS 잔액 실재 → 자산은 있는데 주석 이동표를 못 잡음.
        사람이 원문 주석에 이동표가 있는지·태깅됐는지 확인. (약한 포인터 — BS 로만 존재 확증.)
      · 수평 '사채_개별대사불가': recon 닫힘(총계분해) ∧ CF 사채발행 실재 → 개별 열거 미완독이라 '당기 발행 부재'
        확정 불가(D45). 사람이 사채명세표 원문에서 당기 발행 개별사채를 확인.
    이 셋 다 '판정 유보'이면서 존재 증거가 있는 건이다. 그 외 유보(존재 증거도 없음)는 큐에 안 넣는다(과잉 0).
    """
    if view["label"] != "판정 유보":
        return None
    iid = view["item_id"]
    if view["kind"] == "vertical":
        res = view.get("residual_won")
        if view.get("bal_both") and res not in (None, 0):          # Case A
            n = len(view.get("unmatched", []))
            fm = view.get("flows_matched")
            cl = (view.get("closing") or {}).get("value_won")
            rp = view.get("residual_pct")
            # 큐 품질신호(D57): 앵커가 '동명 개념코드' 셀만 잡고 이 항목 이동표는 실제론 못 잡았을 수 있는 구조 신호.
            #   상수 없이 데이터-데이터 비교만 쓴다: (1) 매칭된 당기 이동셀 0건, (2) |잔차| > |기말 잔액|
            #   (잔차가 잔액을 넘음 = 같은 표 이동으로 설명 불가). 판정·큐 자격 불변 — 작업지시 문구만 분기.
            anchor_suspect = (fm == 0) or (
                isinstance(res, int) and isinstance(cl, int) and bool(cl) and abs(res) > abs(cl))
            if anchor_suspect:
                why = "매칭된 당기 이동셀 0건" if fm == 0 else "잔차가 기말 잔액을 초과(|잔차|>|기말|)"
                untag = f"이 항목 이동표를 앵커가 잡았는지 불확실 — {why}(동명 개념코드가 다른 주석에서 잡혔을 수 있음)"
                check = (f"잔차 {_won(res)}가 기말 {_won(cl)}의 {_pct(rp)}이고 {why}. 먼저 원문에서 **이 앵커가 이 항목의"
                         f" 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고,"
                         f" 아니면 앵커 오검출이므로 유보 유지가 맞다.")
            elif n:
                untag = f"등식에 편입 안 된 당기 이동셀 {n}개(미선언/미태깅 개념코드)"
                check = (f"이동표는 읽혔고(기초·기말 확보) 잔차 {_won(res)}({_pct(rp)})가 남음."
                         f" 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.")
            else:   # 스코프 내 미편입 후보 0 — 잔차는 미태깅이거나 스코프 밖 이동
                untag = "스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기"
                check = (f"이동표는 읽혔고(기초·기말 확보) 잔차 {_won(res)}({_pct(rp)})가 남으나"
                         f" 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.")
            return {
                "company": company, "item_id": iid, "reason_kind": "잔차_미완독",
                "residual_won": res, "residual_pct": rp,
                "note_title": view.get("note_title"), "unit": view.get("unit"),
                "balance_opening": view.get("opening"), "balance_closing": view.get("closing"),
                "candidate_cells": view.get("unmatched", [])[:6],
                "bs_value_won": view.get("bs_value_won"),
                "flows_matched": fm, "anchor_suspect": anchor_suspect,
                "what_untagged": untag, "what_to_check": check,
                "source_tr_spans": [c.get("tr_span") for c in
                                    (view.get("opening"), view.get("closing")) if c and c.get("tr_span")],
            }
        if not view.get("bal_both") and view.get("bs_present"):     # Case B
            return {
                "company": company, "item_id": iid, "reason_kind": "이동표_미검출",
                "residual_won": None, "note_title": view.get("note_title"),
                "bs_value_won": view.get("bs_value_won"),
                "candidate_cells": [],
                "what_untagged": "주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)",
                "what_to_check": (f"재무상태표엔 잔액 {_won(view.get('bs_value_won'))} 실재하나 주석 이동표 합계셀을"
                                  f" 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인."),
                "source_tr_spans": [],
            }
        return None
    # horizontal(bond): recon 닫힘 + CF 발행 존재(D45) → 개별 대사 불가 유보
    cf = view.get("cf_issuance") or []
    if cf:
        # 발행 근거 외부공시(loop16) — 있으면 '무엇을 확인하면 되는지'를 회차·발행일까지 구체화(판정·큐 자격 불변).
        ev = view.get("external_evidence") or {}
        n_iss = ev.get("n_current") or 0
        extra = ""
        if n_iss:
            pp = ev.get("fta_private_won")
            mix = "공모" + ("+사모" if pp else "")
            rc = f" · 상환 표시 {ev.get('n_redemptions')}회(참고)" if ev.get("n_redemptions") else ""
            extra = (f" [발행 근거] DART 공시(발행실적·증권신고서)에 당기 회사채 발행 {n_iss}회({mix}, 발행일·권면총액){rc}"
                     f" → 사람이 이 회차가 명세표에 있는지 대조하면 5분 내 확인. 발행만 확인이고 상환·잔액 완독은 커버리지 한계로 불가.")
        return {
            "company": company, "item_id": iid, "reason_kind": "사채_개별대사불가",
            "residual_won": None, "note_title": None,
            "closed_modes": view.get("closed_modes"),
            "cf_issuance": cf, "candidate_cells": [],
            "what_untagged": "개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)",
            "what_to_check": (f"명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 {len(cf)}건"
                              f" 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).{extra}"),
            "external_evidence": ev or None,
            "source_tr_spans": [],
        }
    return None


def build_queue(measured: list) -> list:
    """measured(회사별 {company, views:[item_view]}) → 큐 항목 리스트(회사·항목 순)."""
    out = []
    for rec in measured:
        for v in rec.get("views", []):
            e = queue_entry(rec["company"], v)
            if e:
                out.append(e)
    return out


# ── 판정 요약 ─────────────────────────────────────────────────────────────────
def verdict_summary(measured: list) -> dict:
    """항목별·전체 판정 카운트 + 유보 사유 분포(데이터 파생)."""
    from collections import Counter
    per_item = {}
    total = Counter()
    reasons = Counter()
    for rec in measured:
        for v in rec.get("views", []):
            per_item.setdefault(v["item_id"], Counter())[v["label"]] += 1
            total[v["label"]] += 1
    for e in build_queue(measured):
        reasons[e["reason_kind"]] += 1
    return {"per_item": {k: dict(v) for k, v in per_item.items()},
            "total": dict(total), "queue_reasons": dict(reasons)}


# ── 인용 완전성(원문보기 검증가능) — 인용 없는 근거 0 ──────────────────────────
def citation_gaps(view: dict) -> list:
    """item_view 의 근거 인용이 실제로 존재·검증가능한지 검사. 빠진 인용의 사유 리스트(빈 리스트=완전).

    - 닫힌 수직: opening·closing·매칭 flow 각각 raw_text(원문값)와 tr_span(원문위치)이 있어야 한다.
    - 금액 불일치: mismatch 에 bs_value·note_closing·차가 있고 closing 인용이 있어야 한다.
    - 판정 유보(큐 대상): 근거(잔차 or BS 값)와 위치가 있어야 큐가 검증가능(억지 요약·인용위조 0).
    """
    g = []

    def _need(cell, who):
        if not cell:
            g.append(f"{who}:인용없음")
            return
        if not cell.get("raw_text"):
            g.append(f"{who}:원문값없음")
        if cell.get("tr_span") is None:
            g.append(f"{who}:위치없음")

    if view["kind"] == "vertical":
        if view["closed"]:
            _need(view.get("opening"), "기초")
            _need(view.get("closing"), "기말")
            for f in view.get("flows", []):
                if not f.get("raw_text"):
                    g.append(f"flow:{f.get('code')}:원문값없음")
        if view["label"] == "금액 불일치":
            mm = view.get("mismatch") or {}
            # 금액 불일치 종류별 인용 키(D56 이후 발화는 bs_identity 만이나, 종류-무관하게 검증가능하도록 분기).
            keys = (("bs_value_won", "note_closing_won", "diff_won") if mm.get("kind") == "bs_identity"
                    else ("cf_value_won", "note_flow_won", "diff_won"))
            for k in keys:
                if mm.get(k) is None:
                    g.append(f"mismatch:{k}없음")
            if mm.get("kind") == "bs_identity":
                _need(view.get("closing"), "기말")
    else:  # horizontal
        if view["label"] == "단일출처 사실":
            ss = view.get("single_source") or {}
            if not ss.get("cf_issuance"):
                g.append("단일출처:CF인용없음")
    return g


# ── 마크다운 렌더 ─────────────────────────────────────────────────────────────
def _fmt_cite(cell: dict | None) -> str:
    if not cell:
        return "(인용 없음)"
    return (f"`{cell.get('code')}` [{cell.get('context')}] = **{_won(cell.get('value_won'))}** "
            f"(원문 “{cell.get('raw_text')}”, tr@{cell.get('tr_span')})")


def render_company(name: str, views: list) -> str:
    """회사 1사 판정 리포트(md). 항목마다 판정 + closure 증명 근거(인용) + BS identity/crosscheck."""
    L = [f"### {name}\n"]
    for v in views:
        head = f"**[{v['item_id']}] {v['label']}**"
        if v["kind"] == "vertical":
            if v["closed"]:
                L.append(f"{head} — 등식 닫힘(완독 증명)")
                L.append(f"- 대상 주석: {v.get('note_title')} · 표시단위 {v.get('unit')}")
                L.append(f"- 기초: {_fmt_cite(v.get('opening'))}")
                L.append(f"- 기말: {_fmt_cite(v.get('closing'))}")
                for f in v.get("flows", []):
                    sign = "+" if (f.get("contribution") or 0) >= 0 else "−"
                    L.append(f"  - {f.get('role')}: `{f.get('code')}` = {sign}{_won(abs(f.get('contribution') or 0))}"
                             f" (원문 “{f.get('raw_text')}”)")
                L.append(f"- 잔차: **{_won(v.get('residual_won'))}** (0 = 완독)")
                for d in v.get("value_compare", []):
                    if d.get("bucket") != "일치":
                        L.append(f"- CF 대사(정보, 발화 안 함): {d.get('pairs_with')} 현금 {_won(d.get('cf_value_won'))} "
                                 f"vs 주석 flow {_won(d.get('note_flow_won'))} → {d.get('bucket')}"
                                 f"(차 {_won(d.get('diff_won'))}; 스코프 차 CIP·선급 등, 금액 불일치는 BS identity 로만 — D56)")
                if v.get("has_bs_crosscheck"):
                    if v.get("bs_present"):
                        L.append(f"- BS identity: 재무상태표 잔액 **{_won(v.get('bs_value_won'))}** "
                                 f"vs 주석 기말 {_won((v.get('closing') or {}).get('value_won'))} "
                                 f"({'일치' if v['label']=='정상' else '불일치'}, 매칭 {v.get('bs_match_kind')})")
                    else:
                        L.append("- BS identity: 재무상태표에 통합 대사라인 없음 → present=False(자기보호, 억지 대사 안 함)")
            elif v["label"] == "금액 불일치":
                mm = v.get("mismatch") or {}
                L.append(f"{head} — BS 잔액 ≠ 주석 기말(설명 안 됨)")
                L.append(f"- BS {_won(mm.get('bs_value_won'))} vs 주석 기말 {_won(mm.get('note_closing_won'))} "
                         f"→ 잔차 **{_won(mm.get('diff_won'))}** (허용 {_won(mm.get('tolerance_won'))})")
                L.append(f"- 기말 인용: {_fmt_cite(v.get('closing'))}")
            else:  # 판정 유보
                L.append(f"{head} — {v.get('reason')}")
                if v.get("bal_both"):
                    L.append(f"- 기초 {_fmt_cite(v.get('opening'))} / 기말 {_fmt_cite(v.get('closing'))}")
                    L.append(f"- 잔차 **{_won(v.get('residual_won'))}** — 미편입 당기 이동셀 후보 {len(v.get('unmatched',[]))}개")
                elif v.get("bs_present"):
                    L.append(f"- 주석 이동표 미검출. 재무상태표 잔액 {_won(v.get('bs_value_won'))} 실재(사람확인 큐 대상).")
        else:  # horizontal
            L.append(f"{head} — 사채명세 수평 완독 {'닫힘' if v.get('closed') else '미닫힘'}"
                     f"{'('+','.join(v.get('closed_modes') or [])+')' if v.get('closed') else ''}")
            if v.get("cf_issuance"):
                L.append(f"- CF 사채발행 {len(v['cf_issuance'])}건 실재: "
                         + ", ".join(f"`{c.get('code')}`={_won(c.get('value_won'))}" for c in v["cf_issuance"][:4]))
            if v["label"] == "단일출처 사실":
                L.append("- ★ 단일출처: 개별 열거 완독(perbond)인데 당기 발행 개별사채 부재 ∧ CF 발행 존재 → 사람 확인.")
        L.append("")
    return "\n".join(L)


def render_queue(entries: list) -> str:
    """사람확인 큐(md) — 반자동 대사 작업지시서. 실패 목록 아님."""
    from collections import Counter
    by_reason = Counter(e["reason_kind"] for e in entries)
    L = ["# 사람 확인 큐 — 반자동 대사 작업지시서\n",
         "'판정 유보' 중 **사람이 원문을 열면 판정 가능한** 건이다(존재 증거 있음). 각 항목은 무엇이 미태깅이라",
         "유보인지·무엇을 확인하면 판정되는지·원문 어디를 볼지를 담는다. 이건 실패 목록이 아니라 작업 지시서다.\n",
         f"- 총 {len(entries)}건 · 사유 분포: "
         + ", ".join(f"{k} {v}" for k, v in by_reason.items()) + "\n"]
    for i, e in enumerate(entries, 1):
        tag = " ⚠앵커 확인 우선" if e.get("anchor_suspect") else ""
        L.append(f"## {i}. {e['company']} / {e['item_id']} — {e['reason_kind']}{tag}")
        L.append(f"- 왜 유보: {e['what_untagged']}")
        L.append(f"- 확인 지시: {e['what_to_check']}")
        if e.get("bs_value_won") is not None:
            L.append(f"- 재무상태표 잔액(존재 증거): {_won(e['bs_value_won'])}")
        if e.get("balance_closing"):
            L.append(f"- 기말 인용: {_fmt_cite(e['balance_closing'])}")
        for c in e.get("candidate_cells", []):
            L.append(f"  - 후보 셀: `{c.get('code')}` [{c.get('context')}] = {_won(c.get('value_won'))} "
                     f"(원문 “{c.get('raw_text')}”)")
        if e.get("cf_issuance"):
            L.append("- CF 사채발행 인용: "
                     + ", ".join(f"`{c.get('code')}`={_won(c.get('value_won'))}" for c in e["cf_issuance"][:4]))
        ev = e.get("external_evidence")
        if ev and ev.get("n_current"):
            pp = ev.get("fta_private_won")
            L.append(f"- 발행 근거(DART 공시 · 회사채 {ev.get('n_current')}회 · 권면합 {_won(ev.get('fta_sum_won'))}"
                     + (f" · 공모 {_won(ev.get('fta_public_won'))}+사모 {_won(pp)}" if pp else "") + "):")
            for r in (ev.get("issues") or [])[:8]:
                L.append(f"  - {r.get('date')} {r.get('knd')} {r.get('offer')} 권면 {_won(r.get('facvalu_won'))} "
                         f"만기 {r.get('mtd')} [{r.get('source')}]")
            if ev.get("n_redemptions"):
                L.append(f"  - 상환 표시 {ev.get('n_redemptions')}회(참고 — 커버리지 창 내, 판정·등식 무참조): "
                         + ", ".join(f"{r.get('date')} {_won(r.get('facvalu_won'))}" for r in (ev.get("redemptions") or [])[:4]))
            if (ev.get("outstanding") or {}).get("total_won"):
                L.append(f"  - 미상환 사채 잔액(참고): {_won(ev['outstanding']['total_won'])} (잔액 완독 불가, 판정 무참조)")
        L.append("")
    return "\n".join(L)
