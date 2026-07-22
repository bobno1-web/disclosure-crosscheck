"""fetch/prospectus — 사채(회사채) 발행·상환 근거를 DART 구조화 공시에서 수집. LLM 0 · 판단 0 (LOOP 16).

이 데이터는 판정을 **구동하지 않는다**(D62). 사채 카드·사람확인 큐에 **'외부 근거'로만** 붙여 사람 대사를 돕는다 —
판정 엔진(closure/crosscheck/judge)은 이 값을 참조조차 안 하므로 라벨·게이트·오탐 전부 불변이다.

세 소스(loop16 census 로 확정 — out/loop16_prospectus_census.md):
  1. **발행실적 `detScritsIsuAcmslt`**(정기보고서 주요정보, bsns_year+reprt_code): 회차별 발행일·권면총액·**공모/사모**·
     만기·이자율 + **`repy_at`(미상환/상환)**. 회사채·기업어음·전자단기가 섞여 오므로 **회사채만** 취한다(scrits_knd_nm
     은 OpenDART 구조화 '증권종류' 분류 필드 — 주석 계정명 키워드 아님. 판정 무관 표현계층 필터라 no-keyword-heuristics
     대상 아님, sj_div 필터와 동형). 커버리지는 **미상환분 위주 + 회사별 창 상이·단기물 편중**이라 회사채 누락도 있다.
  2. **증권신고서 `bdRs`**(채무증권 주요정보): 공모 회사채를 규제상 전수 담는다(발행실적이 회사채를 누락한 회사 보완).
  3. **미상환잔액 `cprndNrdmpBlce`**(정기보고서 주요정보): 공모/사모/합계 미상환 사채 잔액(참고 잔액).

★ 완독 재구성 금지(census: 잔액등식 2/30 만 닫힘, 상환 커버리지 유계): **발행만 '존재'로 확인**하고, **상환은 참고**로만
  (repy_at=상환 회차 인용, 판정·등식에 넣지 않는다). 잔액 완독은 DART 소스로 불가 → 사람 확인. 발화(부재)는 여전히
  사업보고서 내 perbond 완독만(D45). 외부 소스는 관측(존재)에 넉넉히·발화엔 안 쓴다([[precision-over-recall]] 외부소스판).
"""
from __future__ import annotations

import re

from src.fetch._opendart.financials import parse_amount

_DIG = re.compile(r"\d")
_BOND_KND = "회사채"          # OpenDART 구조화 증권종류 분류값(주석 계정명 아님). CP·전단채·신종자본 제외.


def _ymd(s: str) -> str:
    """발행일 문자열 → YYYYMMDD(8자리 정규화). '2025.02.27'/'2025년 02월 27일'/'2025-02-27' 흡수. 실패 시 ''."""
    d = "".join(_DIG.findall(s or ""))
    return d[:8] if len(d) >= 8 else (d[:4] if len(d) >= 4 else "")


def _year(s: str):
    y = _ymd(s)[:4]
    return int(y) if len(y) == 4 else None


def _fmt_date(s: str) -> str:
    d = _ymd(s)
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}" if len(d) == 8 else (s or "")


def _periodic(client, corp_code, base_year, endpoint):
    """정기보고서 주요정보 API(bsns_year+reprt_code=사업보고서). group[].list[] 평탄화. 013(무자료)=[]."""
    res = client.get_json(
        endpoint + ".json",
        {"corp_code": corp_code, "bsns_year": str(base_year), "reprt_code": "11011"},
        endpoint)
    d = res["data"]
    rows = []
    for g in (d.get("group") or []):
        rows += g.get("list") or []
    rows += d.get("list") or []
    return d.get("status"), rows


def _bdrs_public(client, corp_code, base_year):
    """증권신고서(채무증권) — 공모 회사채. group[].list[] 중첩(회차 tm·발행일 sbd·권면 fta). 013=[]."""
    res = client.get_json(
        "bdRs.json",
        {"corp_code": corp_code, "bgn_de": f"{base_year - 1}0101", "end_de": f"{base_year}1231"},
        "bdRs")
    d = res["data"]
    rows = []
    for g in (d.get("group") or []):
        for r in (g.get("list") or []):
            if "tm" in r and "fta" in r:
                rows.append(r)
    return rows


def fetch_bond_prospectus(client, corp_code: str, base_year: int) -> dict:
    """corp_code + 당기 → 사채(회사채) 발행/상환 외부 근거. 판단 0.

    반환 dict: base_year, issues(당기 회사채 발행: 공모+사모, dedup·소스태그), n_current, fta_sum_won/공모/사모,
      redemptions(repy_at=상환 회사채, 참고), n_redemptions, outstanding(미상환잔액 참고), coverage_note, sources.
    각 issue: {date(YYYY-MM-DD), facvalu_won, offer(공모/사모), knd, mtd, intr, source(발행실적/증권신고서), repy}.
    """
    out = {"base_year": base_year, "issues": [], "n_current": 0, "redemptions": [],
           "n_redemptions": 0, "outstanding": None,
           "sources": "발행실적(정기보고서)·증권신고서(채무증권)·미상환잔액 — DART 구조화 공시",
           "coverage_note": ("발행은 DART 공시로 확인. 상환·잔액 완독은 커버리지 창(회사별 상이·단기물 편중)으로 "
                             "불가 → 상환은 '참고'로만, 잔액 완독은 사람 확인.")}

    # ── 1) 발행실적(detScritsIsuAcmslt) — 회사채(공모+사모) + repy_at ──
    detail_bonds = []
    try:
        _, rows = _periodic(client, corp_code, base_year, "detScritsIsuAcmslt")
        detail_bonds = [r for r in rows if _BOND_KND in (r.get("scrits_knd_nm") or "")]
    except Exception:  # noqa: BLE001 — 외부근거는 부가; 실패해도 판정 카드 유효
        pass

    merged = {}       # key=(YYYYMMDD, facvalu_won) → issue(dedup); 발행실적 우선(공모/사모·repy 보유)
    for r in detail_bonds:
        if _year(r.get("isu_de")) != base_year:
            continue
        won = parse_amount(r.get("facvalu_totamt"))
        if won is None:
            continue
        won = int(won)
        key = (_ymd(r.get("isu_de")), won)
        merged[key] = {
            "date": _fmt_date(r.get("isu_de")), "facvalu_won": won,
            "offer": r.get("isu_mth_nm"), "knd": r.get("scrits_knd_nm"),
            "mtd": _fmt_date(r.get("mtd")), "intr": r.get("intr"),
            "source": "발행실적", "repy": r.get("repy_at"),
        }

    # ── 2) 증권신고서(bdRs) — 공모 회사채 보완(발행실적이 회사채 누락한 회사) ──
    try:
        for r in _bdrs_public(client, corp_code, base_year):
            if _year(r.get("sbd")) != base_year and _year(r.get("pymd")) != base_year:
                continue
            won = parse_amount(r.get("fta"))
            if won is None:
                continue
            won = int(won)
            dt = r.get("sbd") or r.get("pymd")
            key = (_ymd(dt), won)
            if key in merged:                        # 이미 발행실적에 있음(중복 방지)
                continue
            merged[key] = {
                "date": _fmt_date(dt), "facvalu_won": won, "offer": "공모",
                "knd": r.get("bdnmn"), "mtd": _fmt_date(r.get("rpd")), "intr": r.get("intr"),
                "source": "증권신고서", "repy": None,
            }
    except Exception:  # noqa: BLE001
        pass

    issues = sorted(merged.values(), key=lambda x: (x["date"], -x["facvalu_won"]))
    out["issues"] = issues
    out["n_current"] = len(issues)
    out["fta_sum_won"] = sum(i["facvalu_won"] for i in issues) or None
    out["fta_public_won"] = sum(i["facvalu_won"] for i in issues if i["offer"] == "공모") or None
    out["fta_private_won"] = sum(i["facvalu_won"] for i in issues if i["offer"] == "사모") or None
    # 하위호환(loop16 초기 필드명): current_rows/current_fta_sum_won 유지
    out["current_rows"] = issues
    out["current_fta_sum_won"] = out["fta_sum_won"]

    # ── 3) 상환 참고(repy_at=상환) — 회사채, 판정·등식 무참조. 커버리지 창 한정 ──
    redemptions = []
    for r in detail_bonds:
        if r.get("repy_at") == "상환":
            won = parse_amount(r.get("facvalu_totamt"))
            redemptions.append({
                "date": _fmt_date(r.get("isu_de")), "facvalu_won": int(won) if won is not None else None,
                "offer": r.get("isu_mth_nm"), "mtd": _fmt_date(r.get("mtd")), "knd": r.get("scrits_knd_nm"),
            })
    out["redemptions"] = redemptions[:12]
    out["n_redemptions"] = len(redemptions)

    # ── 4) 미상환잔액(cprndNrdmpBlce) 참고 ──
    try:
        _, rows = _periodic(client, corp_code, base_year, "cprndNrdmpBlce")
        def _sum(label):
            for r in rows:
                if (r.get("remndr_exprtn2") or "") == label:
                    return parse_amount(r.get("sm"))
            return None
        tot, pub, pri = _sum("합계"), _sum("공모"), _sum("사모")
        if tot is not None or pub is not None:
            out["outstanding"] = {
                "total_won": int(tot) if tot is not None else None,
                "public_won": int(pub) if pub is not None else None,
                "private_won": int(pri) if pri is not None else None,
            }
    except Exception:  # noqa: BLE001
        pass

    return out
