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


_MANIFEST_IDX = {"sig": None, "by_corp": None, "docs": None}


def _manifest_index(client: DartClient):
    """manifest.jsonl 을 프로세스당 1회만 파싱(6MB+). corp_code→list raw_path 목록 + 캐시된 document rcept_no 집합.
    manifest 크기로 캐시 무효화(append-only). 오프라인 resolve 를 회사×호출마다 전수 스캔하지 않게 한다."""
    import json
    mp = client.manifest_path
    sig = (str(mp), mp.stat().st_size) if mp.exists() else (str(mp), -1)
    if _MANIFEST_IDX["sig"] == sig:
        return _MANIFEST_IDX["by_corp"], _MANIFEST_IDX["docs"]
    by_corp, docs = {}, set()
    if mp.exists():
        for line in mp.read_text(encoding="utf-8").splitlines():
            try:
                m = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            ep = m.get("endpoint")
            if ep == "list" and m.get("status") == "000":
                corp = m.get("params", {}).get("corp_code")
                p = m.get("raw_path")
                if corp and p:
                    by_corp.setdefault(corp, []).append((m.get("retrieved_at") or "", p))
            elif ep == "document":
                rc = m.get("params", {}).get("rcept_no")
                if rc:
                    docs.add(rc)
    _MANIFEST_IDX.update(sig=sig, by_corp=by_corp, docs=docs)
    return by_corp, docs


def resolve_cached_business_report(client: DartClient, corp_code: str):
    """오프라인 폴백: live `list.json` 이 무효 키로 실패할 때, **이미 캐시된 성공 list 응답**에서
    최신 회계연도 사업보고서 rcept_no 를 해석한다(네트워크 0).

    `resolve_latest_business_report` 와 **동일한 선택 규칙**을 쓴다(_fiscal_year 최신 → rcept_dt·rcept_no
    내림차순 첫째) — 그래야 온라인 경로와 **같은 rcept_no**(=같은 문서 판)를 돌려줘, 캐시 판정 셀 좌표와
    재구성 원문표가 정합한다. document ZIP 이 캐시된 rcept_no 만 반환(없으면 None → 상위가 '(키 필요)').
    반환 {corp_code, rcept_no, base_year, report_nm, from_cache_fallback:True} 또는 None.
    """
    import json
    from src.fetch._opendart.audit_report import _fiscal_year   # 배관 재사용(동일 로직)

    if not corp_code:
        return None
    by_corp, doc_rcepts = _manifest_index(client)
    list_paths = by_corp.get(corp_code)
    if not list_paths:
        return None
    list_paths = sorted(list_paths, key=lambda t: t[0], reverse=True)   # 최신 retrieved_at 우선
    seen, filings = set(), []
    for _, p in list_paths:
        fp = client.project_root / p if not Path(p).is_absolute() else Path(p)
        if not fp.exists():
            continue
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        for f in data.get("list", []):
            rc = f.get("rcept_no")
            if rc and rc not in seen:
                seen.add(rc)
                filings.append(f)
    yrs = [(y, f) for y, f in ((_fiscal_year(f.get("report_nm")), f) for f in filings) if y is not None]
    yrs = [(y, f) for y, f in yrs if f.get("rcept_no") in doc_rcepts]   # document 캐시 존재분만
    if not yrs:
        return None
    latest = max(y for y, _ in yrs)
    cands = [f for y, f in yrs if y == latest]
    cands.sort(key=lambda f: (f.get("rcept_dt", ""), f.get("rcept_no", "")), reverse=True)
    f = cands[0]
    return {"corp_code": corp_code, "rcept_no": f.get("rcept_no"), "base_year": latest,
            "report_nm": f.get("report_nm"), "from_cache_fallback": True}


def fetch_consolidated_notes_cached(client: DartClient, corp_code: str):
    """오프라인 폴백: 캐시된 사업보고서 document 로 연결주석 raw 를 재구성(네트워크 0).

    `fetch_consolidated_notes` 와 같은 파싱(select_business_report_body → _consolidated_notes_slice)을 쓰되,
    rcept_no 는 `resolve_cached_business_report`(캐시 해석)로 얻는다. document 가 캐시 히트가 아니면(=live 시도)
    오프라인 취지에 어긋나므로 None. 반환 (meta, notes_raw) 또는 None.
    """
    meta = resolve_cached_business_report(client, corp_code)
    if not meta:
        return None
    try:
        zip_bytes, _, from_cache = client.get_document_zip(meta["rcept_no"])
    except Exception:  # noqa: BLE001 — document 미캐시면 live 시도가 무효 키로 실패
        return None
    if not from_cache:
        return None
    _, doc_name, data = select_business_report_body(zip_bytes)
    notes_raw = _consolidated_notes_slice(data.decode("utf-8", errors="replace"), which="consolidated")
    meta = {**meta, "document_name": doc_name, "from_cache": True, "notes_char_len": len(notes_raw)}
    return meta, notes_raw


def fetch_financial_rows(client: DartClient, corp_code: str, base_year: int, fs_div: str = "CFS"):
    """crosscheck 뷰(BS/CF) — 연결 재무제표 라인 리스트. 각 라인에 account_id(개념코드)·sj_div·thstrm_amount(원).

    반환 [] 이면 그 해 재무제표 없음(status≠000). 값은 원(won) 단위 그대로.
    """
    data, status, _, _ = fetch_year(client, corp_code, base_year, fs_div)
    if status not in ("000",):
        return []
    return _rows(data)
