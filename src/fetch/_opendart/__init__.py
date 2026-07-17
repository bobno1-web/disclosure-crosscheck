"""_opendart — OpenDART 수집·파싱·캐시 배관 (편입/vendored, LLM 0, 판단 로직 0).

이 프로젝트를 독립적으로 만들기 위해 OpenDART 수집·파싱 **배관만** 이 안으로 편입했다(외부 저장소 의존 제거).
- 가져온 것: OpenDART HTTP·캐시(dart_client), corpCode 매핑(corp_codes), 사업보고서 목록·연도(audit_report),
  본문/주석 섹션 슬라이싱(notes_body), 금액 파서·재무제표 행(financials 의 parse_amount·_rows·fetch_year),
  주석 셀 정규식·단위·기간 판별(da_notes 의 detect_unit·_consolidated_notes_slice·_TE/_TR·_period_current 등).
- 가져오지 않은 것(판단 로직): 원천의 D&A 판정(da_notes.extract_da·find_nature_note), 재무개념 탐지
  (financials.detect·collect_series), 감사보고서 선택 등 — 이 도구가 안 쓴다.
- 회사명·계정명 하드코딩 0, 개인경로 0. 판정은 여전히 src/closure·src/crosscheck 가 개념코드·산술로만 한다.

배관 설계는 공개 패턴(dartlens / audit-issue-tracker) 재사용.
"""
