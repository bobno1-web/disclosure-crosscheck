"""crosscheck — ClosureProof + 다른 뷰(BS/CF) 대사 → 판정 4종. LLM 금지 구역. 계정명 문자열 금지.

판정 게이트(closure-before-absence, 코드 강제):
  closed=False 이면 무조건 `판정 유보`만 반환한다. 부재·불일치 주장은 완독(등식 닫힘) 없이 못 한다.

판정 4종:
  정상        = closed ∧ 대응 뷰 일치(또는 차이가 조정/시차로 설명)
  단일출처 사실 = closed ∧ 어떤 뷰엔 있는 사실이 대응 뷰·수확 셀 어디에도 없음(D36 억제 통과)
  금액 불일치  = closed ∧ 뷰 간 금액차가 설명 안 됨(잔차 명시)
  판정 유보    = ¬closed ∨ 대응 셀 미검출 ∨ 단위·기간 불명

루프3:
  - D35: _lookup 은 entry.view 를 fnlttSinglAcntAll 의 sj_div 로 먼저 필터(순서-불변). code|codes 둘 다 지원.
  - Step2 값비교: crosscheck.compare=accrual_ge_cash 인 CF 셀 vs 주석 flow 를 금액 비교(정보용, D56 발화 안 함).
      |차|≤표시단위 → 일치. 발생≥현금·현금>발생 **둘 다 시차**(비셀·CIP/선급). 금액 불일치는 BS identity 로만.
  - Step3 단일출처(cf_to_note): CF 에 발행/상환 사실이 nonzero 인데 그 개념족(note_family)이 수확 셀 어디에도
      없으면 후보. note_family 가 수확 셀에 있으면 D36 억제(정상 scope 분리 — 솔브레인 전환사채). all_note_codes
      미제공이면 검증 불가 → 보수적으로 억제(오탐 방지).
  부호·단위: 재무제표(fnlttSinglAcntAll) 금액·주석 value_won 모두 원(won). 표시단위(unit_mult)=반올림 허용오차.
"""
from __future__ import annotations

from src.fetch._opendart.financials import parse_amount   # (금액 파서 재사용)

# 뷰 → fnlttSinglAcntAll sj_div (D35: 순서-불변 필터). 모르면 None → 필터 없음(하위호환).
_VIEW_SJDIV = {"BS": "BS", "CF": "CF", "CIS": "CIS", "IS": "IS"}


def _local(code: str) -> str:
    return code.split("_", 1)[1] if "_" in code else code


def _entry_codes(entry: dict) -> list:
    if entry.get("codes"):
        return list(entry["codes"])
    return [entry["code"]] if entry.get("code") else []


def _lookup(rows, entry):
    """crosscheck entry → 재무제표 라인. view 를 sj_div 로 필터(D35) 후 로컬 개념명 **정확일치 우선**, 없으면 부분일치.

    code 단일 또는 codes 집합(발행/상환 파편화) 지원. 첫 매칭 반환.

    루프11 D55(부기2 정밀화): 예전엔 첫 부분일치(`local in aid`) 행을 곧바로 잡아, 통합코드(`InvestmentProperty`)가
    더 긴 파생코드 행(`InvestmentPropertyUnderConstruction`)을 순서에 따라 물어올 수 있었다 → BS identity 자기보호가
    깨지는 오매칭. 그래서 **1차 로컬 개념명 정확일치**(네임스페이스·대소문자 무관)로 좁히고, 정확일치가 없을 때만
    **2차 부분일치**로 접미사 케이스(계정 account_id 에 접미가 붙은 회사)를 하위호환 흡수한다. 정확일치가 존재하는
    회사에선 결과가 동일(회귀 불변) — 파생코드 오매칭만 차단된다([[precision-over-recall]] 자기보호형 crosscheck).
    """
    view = entry.get("view")
    div = _VIEW_SJDIV.get(view)          # None → 필터 안 함
    out = {"view": view, "pairs_with": entry.get("pairs_with"),
           "codes": _entry_codes(entry), "present": False}
    codes = _entry_codes(entry)
    filtered = [r for r in rows if div is None or (r.get("sj_div") or "") == div]   # ── D35 순서-불변 뷰 필터 ──

    def _hit(r, code, kind):
        v = parse_amount(r.get("thstrm_amount"))
        if v is None:
            return False
        out.update({"present": True, "value_won": int(v), "match_kind": kind,
                    "matched_code": code, "account_id": r.get("account_id"),
                    "sj_div": r.get("sj_div")})
        return True

    for code in codes:                   # 1차: 로컬 개념명 정확일치(파생 확장코드 오매칭 차단, D55)
        local = _local(code).lower()
        for r in filtered:
            if _local(r.get("account_id") or "").lower() == local and _hit(r, code, "exact"):
                return out
    for code in codes:                   # 2차 폴백: 부분일치(접미사 흡수) — 정확일치 없을 때만
        local = _local(code).lower()
        for r in filtered:
            if local in (r.get("account_id") or "").lower() and _hit(r, code, "substr"):
                return out
    return out


def _reflected_in_notes(families: list, all_note_codes) -> bool:
    """note_family 토큰(개념족)이 수확 셀 개념코드 어디에라도 나타나면 그 사실은 주석에 반영됨(D36)."""
    if all_note_codes is None:
        return True                       # 검증 불가 → 보수적 억제(오탐 방지)
    return any(fam in code for fam in families for code in all_note_codes)


def _value_compare(proof, item, views):
    """Step2 값비교. crosscheck.compare 있는 CF 셀 vs 대응 주석 flow. diag 리스트 반환(발화 판단은 judge)."""
    tol = abs((proof.get("closing") or {}).get("unit_mult") or 1)
    flow_by_role = {f["role"]: f for f in proof.get("flows", []) if f.get("matched")}
    diags = []
    for v, e in zip(views, item.get("crosscheck", [])):
        cmp = e.get("compare")
        if not cmp or v.get("view") != "CF" or not v.get("present"):
            continue
        fr = flow_by_role.get(e.get("pairs_with"))
        if not fr or not fr.get("value_won"):
            continue
        note_amt = abs(fr["value_won"])
        cf_amt = abs(v["value_won"])
        diff = note_amt - cf_amt                # 발생 − 현금
        if abs(diff) <= tol:
            bucket = "일치"
        elif cmp == "accrual_ge_cash":
            # 발생-현금 차는 **양방향 모두 시차**(비셀), 발화 안 함(D56, 루프11): 발생>현금=미지급취득·자본화이자,
            # 현금>발생=CIP(건설중)·선급금 등 주석 '취득'라인이 배제하는 현금. 단일 CF셀 vs 단일 주석 flow 는 스코프가
            # 달라(총현금 vs 취득만) 어느 방향 차도 '불일치'로 확정 못 한다 → 정보용. 금액 불일치는 BS identity 만.
            bucket = "시차_발생초과" if diff > 0 else "시차_현금초과"
        else:
            bucket = "정보"                     # informational (측정기준 상이 — 발화 안 함)
        diags.append({"pairs_with": e.get("pairs_with"), "cf_code": v.get("matched_code"),
                      "cf_value_won": cf_amt, "note_flow_won": note_amt, "diff_won": diff,
                      "tolerance_won": tol, "bucket": bucket})
    return diags


def _single_source_cf(proof, item, views, all_note_codes):
    """Step3 단일출처(cf_to_note). CF 사실 nonzero ∧ note_family 가 수확 셀 어디에도 없음(D36 억제 통과)."""
    raw, fired = [], []
    for v, e in zip(views, item.get("crosscheck", [])):
        if e.get("single_source_dir") != "cf_to_note":
            continue
        if not v.get("present") or not v.get("value_won"):
            continue
        fams = e.get("note_family", [])
        reflected = _reflected_in_notes(fams, all_note_codes)
        cand = {"pairs_with": e.get("pairs_with"), "cf_code": v.get("matched_code"),
                "cf_value_won": v["value_won"], "note_family": fams,
                "reflected_in_notes": reflected, "suppressed_by_d36": reflected}
        raw.append(cand)
        if not reflected:
            fired.append(cand)
    return raw, fired


def _verdict(label, proof, reason, views, **extra):
    out = {"item_id": proof["item_id"], "label": label, "closed": proof["closed"],
           "residual_won": proof.get("residual_won"), "note_title": proof.get("note_title"),
           "crosscheck_views": views, "reason": reason}
    out.update(extra)
    return out


def judge(proof: dict, item: dict, rows: list, all_note_codes=None) -> dict:
    """ClosureProof + 재무제표 라인 → 판정 dict. closed=False 면 판정 유보만(게이트).

    all_note_codes: 수확된 모든 개념코드 집합(D36 검증용). 미제공이면 단일출처(cf_to_note) 억제.
    """
    # ── 게이트: 완독(등식 닫힘) 없이는 부재·불일치를 말하지 않는다 ──
    if not proof["closed"]:
        return _verdict("판정 유보", proof,
                        reason=proof.get("reason") or "등식 미닫힘 → 완독 실패", views=[])

    views = [_lookup(rows, e) for e in item.get("crosscheck", [])]
    closing = (proof.get("closing") or {}).get("value_won")
    unit_mult = (proof.get("closing") or {}).get("unit_mult") or 1
    tol = abs(unit_mult)
    diags = _value_compare(proof, item, views)
    ss_raw, ss_fired = _single_source_cf(proof, item, views, all_note_codes)

    # ── 금액 불일치 [1]: BS 잔액 vs 주석 기말 (동일해야 하는 identity, 강력·무오탐) ──
    for v in views:
        if v.get("view") == "BS" and v.get("pairs_with") == "closing" and v.get("present") and closing is not None:
            diff = v["value_won"] - closing
            if abs(diff) > tol:
                return _verdict("금액 불일치", proof,
                                reason="BS 잔액 ≠ 주석 기말(반올림 초과, 설명 안 됨)", views=views,
                                mismatch={"kind": "bs_identity", "code": v.get("matched_code"),
                                          "bs_value_won": v["value_won"], "note_closing_won": closing,
                                          "diff_won": diff, "tolerance_won": tol},
                                value_compare=diags, single_source_raw=ss_raw)

    # ── 금액 불일치는 BS identity(동일 정의·동일 집계수준)로만 발화한다(D56, 루프11). 단일 CF셀 vs 단일 주석 flow
    #    값비교(value_compare)는 스코프 차(총현금 vs 취득만·CIP·선급)로 양방향 시차라 발화하지 않는다(정보용).
    #    루프11 실측: ppe 6사(한온·CJ대한통운·신세계·금호석화·SKC·KG모빌리티)의 '현금>발생' 은 전건 BS identity 성립
    #    (주석 기말==BS, 원단위 일치)한 정상 시차 → 값비교 발화는 오탐이었다. diags 는 리포트에 정보로만 노출. ──

    # ── 단일출처 사실: CF 사실이 수확 셀 어디에도 없음(D36 억제 통과분만) ──
    if ss_fired:
        return _verdict("단일출처 사실", proof,
                        reason="CF 에 있으나 주석 어떤 셀에도 대응 개념족 없음 — 사람 확인 대상", views=views,
                        single_source=ss_fired, single_source_raw=ss_raw, value_compare=diags)

    bs_verified = any(v.get("view") == "BS" and v.get("present") for v in views)
    return _verdict("정상", proof,
                    reason=("등식 닫힘 + BS 잔액 == 주석 기말" if bs_verified
                            else "등식 닫힘 + 대응 뷰 무모순(단, BS 대응 없음)"),
                    views=views, bs_verified=bs_verified, value_compare=diags,
                    single_source_raw=ss_raw)


def judge_bond_schedule(hproof: dict, item: dict, rows: list) -> dict:
    """사채명세표 수평 completeness(D38) + CF 발행 대사 → 판정. 게이트: 수평 미닫힘 → 판정 유보만.

    두 완독 유형(loop6 D42): recon(총계분해: max|명목|==Σ성분) · perbond(개별합: Σ명목==총계).
    ★ 완독 '유형'이 발화 '자격'을 가른다:
      · 존재(정상): 당기 발행일 개별사채가 명세에 **실재**하면 정상 — recon/perbond 무관(직접 관측, 부재 주장 아님).
      · 부재(단일출처): '당기 발행이 명세에 없다'는 개별 열거를 다 읽었을 때만(=**perbond** 완독) 말할 수 있다(D45).
        recon(총계분해)만으론 개별 사채를 다 열거했음을 증명 못 해 부재를 태깅갭(D39)과 구분 불가 → 판정 유보.
      루프7 D44: 발행일 토큰을 관측집합으로 넓혀(YearOfIssue·DateOfIssue·BorrowingsIssue) 발행일을 실제로 읽는다.

    발화(핵심출력):
      · has_dated_closed ∧ 당기 발행일 개별사채 존재 → 정상(다중출처 확인). [recon/perbond 무관]
      · has_perbond_dated_closed ∧ 당기 발행일 개별사채 부재 ∧ CF 사채발행 유입 → 단일출처 사실.
      · has_dated_closed ∧ 당기 부재 ∧ recon 만(개별 열거 미증명) ∧ CF 발행 → 판정 유보(D45).
      · 발행일 미태깅 닫힘(recon 총계분해만) ∧ CF 발행 → 판정 유보(개별 대사 불가).
      · 닫혔고 CF 발행 없음 → 정상(무모순).
    """
    item_id = hproof["item_id"]
    base = {"item_id": item_id, "kind": "bond_schedule", "closed": hproof["closed"],
            "closed_modes": hproof.get("closed_modes"), "has_dated_closed": hproof.get("has_dated_closed"),
            "has_perbond_dated_closed": hproof.get("has_perbond_dated_closed"),
            "horizontal": {k: hproof.get(k) for k in ("closed_groups", "groups_tried",
                                                      "current_issue_present", "n_lines_total")}}
    if not hproof["closed"]:
        return {**base, "label": "판정 유보",
                "reason": hproof.get("reason") or "수평 completeness 미닫힘 → 명세 완독 실패"}

    entries = item.get("crosscheck", [])
    cf_issue = [_lookup(rows, e) for e in entries if e.get("dir") == "발행"]
    cf_issue_present = [v for v in cf_issue if v.get("present") and v.get("value_won")]
    cf_cite = [{"code": v.get("matched_code"), "value_won": v.get("value_won")} for v in cf_issue_present]

    # ── 발행일 태깅된 닫힌 표가 없으면(예: recon 총계분해만) 개별 발행 대사 불가 ──
    if not hproof.get("has_dated_closed"):
        if cf_issue_present:
            return {**base, "label": "판정 유보",
                    "reason": "명세 완독은 총계분해(recon) 수준 — 개별 사채가 발행일과 함께 열거되지 않아 "
                              "'당기 발행 부재'를 태깅갭(D39)과 구분 불가. CF 사채발행은 존재(대사는 사람).",
                    "cf_issuance": cf_cite}
        return {**base, "label": "정상",
                "reason": "명세 완독(총계분해/개별합) + CF 사채발행 없음(무모순). 발행일 미태깅이라 개별 발행 대사는 범위 밖."}

    # ── 발행일 읽힌 닫힌 표 존재 ──
    # (1) 당기 발행 개별사채가 명세에 실재 → 정상(존재 관측, recon/perbond 무관)
    if hproof["current_issue_present"]:
        return {**base, "label": "정상",
                "reason": "명세표 완독 + 당기(base_year) 발행일 개별사채가 명세에 실재(다중출처 확인) — 과잉 유보 해소",
                "current_issue_lines": hproof["current_issue_lines"], "cf_issuance": cf_cite}
    # (2) 당기 발행 개별사채 부재 — 부재 발화는 perbond(개별 열거 완독)만 자격(D45)
    if not hproof.get("has_perbond_dated_closed"):
        if cf_issue_present:
            return {**base, "label": "판정 유보",
                    "reason": "발행일은 읽혔으나 완독이 총계분해(recon)라 개별 사채 열거 완독 미증명 — '당기 발행 부재'를 "
                              "recon 만으론 확정 불가(D45). CF 사채발행 존재(대사는 사람).",
                    "cf_issuance": cf_cite}
        return {**base, "label": "정상",
                "reason": "발행일 읽힌 명세표 완독(recon) + 당기 발행 없음 ∧ CF 발행 없음(무모순)"}
    # (3) perbond(개별합) 완독 + 발행일 + 당기 부재
    if cf_issue_present:
        return {**base, "label": "단일출처 사실",
                "reason": "개별 열거 완독(perbond)인데 당기 발행 개별사채 부재 ∧ CF 사채발행 유입 존재 — 사람 확인 대상",
                "single_source": {"cf_issuance": cf_cite, "schedule_current_issue_lines": 0}}
    return {**base, "label": "정상",
            "reason": "개별 열거 완독(perbond) + 당기 발행 line 없음 ∧ CF 발행 없음(무모순)"}
