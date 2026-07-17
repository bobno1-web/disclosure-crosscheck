"""fetch — 사업보고서 → 연결 주석 raw. LLM 없음. 배관은 src/fetch/_opendart (편입).

이 파일이 OpenDART/네트워크를 만지는 유일한 곳이다. cells/closure 는 여기서 나온 문자열만 다룬다.
"""
from __future__ import annotations

from pathlib import Path

from src.fetch._opendart import corp_codes as _cc
from src.fetch._opendart.da_notes import _consolidated_notes_slice
from src.fetch._opendart.dart_client import DartClient, StopConditionError
from src.fetch._opendart.financials import _rows, fetch_year
from src.fetch._opendart.notes_body import (
    resolve_latest_business_report, select_business_report_body,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
# content-addressed 블롭·매니페스트는 이 프로젝트 out/ 아래(request_hash 로 캐시 재현).
RAW_DIR = PROJECT_ROOT / "out" / "_raw"
CACHE_DIR = PROJECT_ROOT / "out"

StopConditionError = StopConditionError  # re-export


def make_client(api_key: str, delay: float = 0.2) -> DartClient:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    return DartClient(api_key, RAW_DIR, CACHE_DIR, PROJECT_ROOT, delay=delay)


def load_corp_records(client: DartClient):
    return _cc.parse_corp_codes(client.get_corpcode_xml())


def resolve_stock(records, stock_code: str) -> dict:
    return _cc.resolve_by_stock(records, stock_code)


def fetch_consolidated_notes(client: DartClient, corp_code: str, days_back: int = 450):
    """corp_code → (meta, 연결주석 raw 문자열). meta 에 base_year·rcept_no 포함.

    연결주석 앵커가 없거나(별도만) 스텁이면 raw 가 비거나 매우 짧다 — 판정은 상위(cells/closure)가.
    """
    meta = resolve_latest_business_report(client, corp_code, days_back)
    zip_bytes, _, from_cache = client.get_document_zip(meta["rcept_no"])
    _, doc_name, data = select_business_report_body(zip_bytes)
    body = data.decode("utf-8", errors="replace")
    notes_raw = _consolidated_notes_slice(body, which="consolidated")
    meta = {**meta, "document_name": doc_name, "from_cache": from_cache,
            "notes_char_len": len(notes_raw)}
    return meta, notes_raw


def fetch_financial_rows(client: DartClient, corp_code: str, base_year: int, fs_div: str = "CFS"):
    """crosscheck 뷰(BS/CF) — 연결 재무제표 라인 리스트. 각 라인에 account_id(개념코드)·sj_div·thstrm_amount(원).

    반환 [] 이면 그 해 재무제표 없음(status≠000). 값은 원(won) 단위 그대로.
    """
    data, status, _, _ = fetch_year(client, corp_code, base_year, fs_div)
    if status not in ("000",):
        return []
    return _rows(data)
