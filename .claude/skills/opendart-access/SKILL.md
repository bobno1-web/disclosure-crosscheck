---
name: opendart-access
description: OpenDART(한국 전자공시)에서 재무제표·감사보고서·주석 본문을 가져오는 배관 패턴. corp_code 조회 → 문서/재무제표/주석 수집 → 구조 앵커로 파싱. 이 프로젝트에서 OpenDART를 건드릴 때(주석 수집, 셀 수확 등) 참조한다. 배관 코드는 src/fetch/_opendart 에 편입돼 있고 이 문서는 지도·불변식·함정만 담는다.
---

# opendart-access — OpenDART 접근 배관 (재사용 지도)

배관만 재사용하고 판단 로직은 절대 가져오지 않는다. 배관 = 수집·파싱·캐시. 판단 = 무엇이
불일치/부재/유보인지 결정 — 판단은 closure(산수)·crosscheck(대사)·사람이 하지 이 배관이 하지 않는다.

## 이 프로젝트에서의 위치 (배관은 src/fetch/_opendart 에 편입 — 외부 저장소 의존 0)
disclosure-crosscheck 는 OpenDART **배관만** 저장소 안에 편입해 자기완결이다(표준 라이브러리만). `src/fetch/notes.py`
가 유일한 네트워크 경계이고, 아래 모듈을 임포트한다. 판단 로직은 편입하지 않았다(수집·파싱·캐시만).
- `src/fetch/_opendart/dart_client.py` — urllib 클라이언트. `request_hash`,
  `DartClient.get_json/get_corpcode_xml/get_document_zip`. 캐시·스냅샷·manifest·하드스톱의 핵심.
- `src/fetch/_opendart/corp_codes.py` — corpCode 마스터 파싱, `resolve_by_stock/name`, `listed_companies`.
- `src/fetch/_opendart/notes_body.py` — 사업보고서 본문→재무제표 주석 섹션(TITLE ATOC=Y 앵커 슬라이싱).
- `src/fetch/_opendart/da_notes.py` — `<TE ACODE ACONTEXT>` 셀 수확·`detect_unit`·`_period_current` (파싱 배관만; D&A 판정은 편입 안 함).
- `src/fetch/_opendart/audit_report.py` — `list_business_reports`, `resolve_latest_*`.
- `src/fetch/_opendart/financials.py` — `parse_amount`(콤마·괄호·공백 처리) + `fetch_year`/`_rows`.
이 프로젝트의 `src/closure`·`src/crosscheck` 는 배관이 아니라 **판정 엔진**을 담는다. 판단 로직을 배관에 섞지 말 것.

## 엔드포인트 (params 는 API 키 제외)
- `corpCode.xml` — 상장사 마스터(ZIP 안 CORPCODE.xml). stock_code(6자리)↔corp_code(8자리) 매핑. induty_code 없음.
- `fnlttSinglAcntAll.json` — 재무제표. `reprt_code=11011`(사업보고서), `fs_div=CFS`(연결)/`OFS`(별도), `bsns_year`.
- `list.json` — 공시목록. `pblntf_detail_ty=A001`(사업보고서). 날짜창은 오늘 기준 역산(특정날짜 하드코딩 금지).
- `document.xml` — 원문 ZIP(`PK` 매직). 엔트리마다 `<DOCUMENT-NAME>` 로 종류 구분.
### 사채 외부근거 엔드포인트 (루프16, `src/fetch/prospectus.py` — 판정 아님·외부근거만·D62)
사채(회사채) 발행/상환 근거를 DART 구조화 공시에서 모은다. **판정 엔진엔 절대 안 넣는다**(사채 카드·큐에 '발행 존재
근거'로 부착만, 판정 라벨·게이트 불변). 세 소스 union:
- `detScritsIsuAcmslt.json` — **발행실적**(정기보고서 주요정보). params `corp_code`+**`bsns_year`**+`reprt_code=11011`
  (bgn/end 아님 — 안 주면 status 100). 회차별 `isu_de`(발행일)·`facvalu_totamt`(권면)·`isu_mth_nm`(**공모/사모**)·`mtd`
  (만기)·**`repy_at`(미상환/상환)**. ★ 함정: **회사채·기업어음·전자단기가 섞임** → `scrits_knd_nm`(구조화 증권종류
  분류값, 주석 계정명 아님)에 '회사채' 포함만 취한다(케이씨씨는 CP 323행뿐이라 회사채 0 → bdRs 로 보완). 커버리지는
  **미상환분 위주·회사별 창 상이·단기물 편중** → 회사채 누락도 있고 **당기 상환 완독 불가**(repy_at 은 '참고'로만).
- `bdRs.json` — **채무증권 증권신고서 주요정보**(공모 회사채). params `corp_code`+`bgn_de`/`end_de`(**최초접수일** 창).
  ★ 응답은 top-level `list` 아니라 **`group[{title,list[]}]` 중첩** — 회차(tm)·권면(fta)·발행일(sbd)·납입일(pymd)·만기(rpd).
  공모만이나 규제상 전수 → 발행실적이 회사채 누락한 회사(케이씨씨) 보완.
- `cprndNrdmpBlce.json` — **미상환 사채 잔액**(정기보고서 주요정보, 같은 params). 공모/사모/합계 × 만기버킷. **참고 잔액만**
  (잔액등식 완독 재구성은 census 로 반증=2/30 → 판정에 안 씀).
발행은 '존재'로만 확인(공모+사모 union), 상환·잔액은 '참고'(커버리지 유계). 부재(단일출처)는 여전히 사업보고서 내
perbond 완독만(D45). 외부 소스는 관측(존재)에 넉넉히·발화엔 안 씀([[precision-over-recall]] 외부소스판).

## 불변식 (깨지면 배관 실패)
- **API 키는 request_hash·캐시키·로그에서 제외.** 스냅샷은 out/_raw/ 에 request_hash 파일명으로, manifest.jsonl 에 기록. 캐시 우선.
- **하드스톱**: status 010/011(인증), 800(점검), 020(레이트리밋) 및 ZIP 이 `PK` 아니면 즉시 StopConditionError. 조용히 넘어가지 않는다.
- **금액은 정확산술.** `parse_amount`: 공백·'-'→None(0 아님), 괄호=음수, 콤마 제거. 원값만, 임계·색·라벨 금지.
- **단위 함정**: 주석 표는 섹션 헤더의 `(단위: 백만원)` 로 곱수 결정. 못 잡으면 원 단위 정합 불가 → 폐기(추정 금지).
- **키는 .env source 로만 주입**(커맨드라인 하드코딩 금지). 이 프로젝트의 `.env` 에 `OPENDART_API_KEY` 를 둔다(`.env.example` 참조, .gitignore 로 제외).

## 구조 앵커 (no-hardcoding 예외 = 회계공시 표준 구조; 키워드 매칭 아님)
- **문서 엔트리 선택**: `<DOCUMENT-NAME>` 에 '사업보고서'∧¬'감사보고서'(본문). 정확히 1개 아니면 STOP.
- **주석 섹션**: `<TITLE ATOC="Y" ENG="Notes to the consolidated financial statements">`(= 연결 재무제표 주석).
  경계 = 같은 부모의 다음 형제 최상위 섹션. **AASSOCNOTE 숫자코드는 판본별로 변함 → ENG/한글 제목으로 앵커, 경계는 형제구조로.**
- **셀**: `<TE ACODE="ifrs-full_..." ACONTEXT="CFY{연도}dFY">1,234</TE>`. 개념코드+기간토큰으로 결정론 추출(라벨 매칭 아님).

## 함정
- **셀 수확 스코핑(루프0 확정)**: 주석 셀 ACODE/ACONTEXT 는 `<TR>` 행 범위로 스코핑해 수확한다.
  `<TR>` 밖 naive `<TE>` 카운트와 대조해 누락·은닉을 감시한다(루프0 검증: 4사에서 naive==scoped 성립).
- **합계행 선택**: 같은 코드·기간의 셀이 여럿이면(자산분류별 멤버) '합계행'은 ACONTEXT 멤버축(`_...Member`)이
  가장 적은 셀이다(min dim-depth). 계정명·'합계' 문자열로 찾지 않는다. (루프1 검증: PPE 잔차 중앙 0.95%로 안정.)
- **표 스코핑(루프1 확정)**: 대상 roll-forward 표는 `<TITLE>` 섹션이 아니라 **앵커 개념코드군이 사는 `<TR>` 근방**
  으로 좁힌다. `<TITLE>` 섹션은 상한이다 — 현금흐름 주석(borrowings IAS 7.44A)·리스 주석은 무관한 표(영업활동
  조정·리스부채)를 같은 섹션에 공유해서, 섹션 단위로 잡으면 unmatched 에 무관 코드가 섞인다.
- **IAS 7.44A 표(borrowings)**: `ifrs-full_LiabilitiesArisingFromFinancingActivities` 표는 재무부채(차입금+사채+
  리스부채) 순증감이며, 현금흐름표 영업활동 조정 셀(`AdjustmentsFor…`)과 같은 주석 근방에 있어 naive 수확 시 섞인다.
  개념코드군이 사는 `<TR>` 로 하위스코핑해야 영업조정 셀이 빠지고 등식이 자족적으로 닫힌다(루프2 src/scope).
- **스코핑은 TR-membership(루프2 확정)**: anchor 코드가 '들어있는 <TR>' 만 취한다. 연속 char-range 는 인접 표
  (리스부채)를 물어와 타 축 셀이 남는다. TR-membership 은 잔차·닫힘 동일하며 타 축 unmatched 를 0에 수렴시킨다(D31).
- **재무제표 계정 매칭은 부분일치 + sj_div 로 뷰 필터(루프3 D35)**: fnlttSinglAcntAll 의 `account_id` 는 접미사가
  붙는다(예: `…PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities`) → 개념코드 부분일치로 찾되,
  **entry.view(BS/CF)를 `sj_div`(BS/CF/CIS/IS)로 먼저 필터**한다. 안 그러면 같은 코드가 BS·이동표 양쪽에 있을 때
  행 순서에 따라 다른 표 값을 물어온다. 금액은 원(won)이라 주석 value_won 과 직접 비교. BS 잔액 == 주석 기말은 강력한 identity(오탐 0).
- **fnlttSinglAcntAll CF 는 투자·재무를 안 가른다 → 자동 합산 금지(루프3)**: sj_div=CF 는 투자활동·재무활동 현금흐름을
  한 덩어리로 준다. account_id 로 '재무'를 신뢰성 있게 못 가른다(발행/상환 계정도 장/단기·사채/전환 파편화 16+종).
  substring 으로 재무 CF 를 합산하면 투자 항목이 섞여 가짜 잔차가 난다. 값 대사는 **단일 셀↔단일 셀**만. IAS7.44A
  순증감 셀은 정의상 재무 CF 순액과 같지만(삼성·롯데·HMM 원단위 일치) 그 검증도 합산이 필요해 안 한다.
- **단일출처는 '전 수확 셀에 없다'로만 발화(루프3 D36)**: 어떤 금융사실(CF 사채발행)이 대상 주석엔 없어도 **다른 주석**
  (사채명세·전환사채)에 개념코드 셀로 있으면 단일출처 아님(정상 scope 분리, 솔브레인 전환사채). 한 주석 부재로 발화하면 오탐.
- **사채명세표는 수평 completeness(Σ개별==총계)로 완독 증명(루프4 D38)**: roll-forward 없는 명세표류는 개별 사채행
  액면 합 == 총계(유동+비유동+할인)로 완독을 증명한다. 앵커=`DetailedInformationAboutBonds/ConvertibleBonds` 토큰,
  발행일=`IssueDate*`(당기 발행 = 날짜가 base_year 시작; 후속사건 2026·과거 2021 배제). 총계는 각 코드 최대셀 1개만
  (소계 중복 배제). 안 닫히면 판정 유보.
- **명세표 XBRL 은 희소·전치·혼재 → 대부분 못 읽음(루프4 D39)**: 발행일 태깅 ~3/40, 수평 닫힘 ~1/40. 표가 전치
  (속성이 행, 사채가 열)돼 개별-총계 정렬이 회사마다 다르고, `NotionalAmount` 만 앵커하면 이자율리셋표를 물어온다
  (`NotionalAmountBonds`/상세표 토큰으로 좁혀야). 못 읽는 명세표는 억지 추출 말고 판정 유보.
- **명세표 단일출처는 CF 발행유형↔명세표유형 축일치일 때만(루프4 D40)**: 일반사채(ProceedsFromBonds)↔일반사채명세표
  만. 전환사채(ProceedsFromConvertibleBonds)를 일반사채 명세표에 대사하면 가짜 부재(오탐). 전환/신종은 그 표 완독 후.
- Windows 콘솔(cp949)은 `sys.stdout.reconfigure(encoding="utf-8")` 로 크래시 방지. 파일은 항상 UTF-8.
- 무거운 의존성 없음(urllib 표준 라이브러리). opendartreader 도입 안 함 — DartClient 로 자족.
- 연결(CFS) 고정 / 사업보고서만(분·반기 축약) / 당기 1개년(PFY 배제) — DECISIONS.md 참조.

## 판단 로직 편입 금지 (배관과 섞지 말 것)
원천 배관에 딸려 있던 판단 로직(EBITDA 가산·비용 위치판정·개념 탐지 등)은 **편입하지 않았다** — 전부 '판단'이라
이 배관 밖이다. 이 프로젝트는 셀 수확 방식(ACODE 결정론 추출)만 가져오고, 판정은 자체 closure/crosscheck 로 한다.
