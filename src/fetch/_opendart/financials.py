"""financials — OpenDART 재무제표(fnlttSinglAcntAll) 수집 + 금액 파서 (편입 배관, 판단 0).

이 도구가 쓰는 것만 남겼다:
  - parse_amount: OpenDART 금액 문자열 → Decimal. 공란/'-'는 0이 아니라 None, 괄호는 음수, verbatim.
  - fetch_year / _rows: 그 해 전체 CFS 재무제표 행을 한 번에 받아 행 목록으로.
가져오지 않음(판단 로직): 원천의 detect/collect_series/OPERATING_* — 특정 재무개념을 계정명으로 찾는 판정.
이 도구는 재무제표 행 매칭을 crosscheck 가 개념코드(account_id)로만 한다([[no-keyword-heuristics]]).
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

REPRT_ANNUAL = "11011"  # 사업보고서 (OpenDART 표준 보고서 코드)


def parse_amount(raw):
    """OpenDART 금액 문자열 -> Decimal. 공란/'-'는 None(0 아님), 괄호는 음수."""
    if raw is None:
        return None
    s = str(raw).strip().replace(",", "")
    if s in ("", "-"):
        return None
    neg = s.startswith("(") and s.endswith(")")
    if neg:
        s = s[1:-1]
    try:
        v = Decimal(s)
    except InvalidOperation:
        return None
    return -v if neg else v


def _rows(data):
    return data.get("list") or []


def fetch_year(client, corp_code: str, bsns_year, fs_div: str = "CFS"):
    """그 해의 전체 CFS 재무제표를 받아 (data, status, request_hash, raw_path) 반환."""
    res = client.get_json(
        "fnlttSinglAcntAll.json",
        {"corp_code": corp_code, "bsns_year": str(bsns_year),
         "reprt_code": REPRT_ANNUAL, "fs_div": fs_div},
        "fnlttSinglAcntAll",
    )
    return res["data"], res.get("status"), res["request_hash"], res["raw_path"]
