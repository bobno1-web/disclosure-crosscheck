# Codes From Observation — 개념코드는 가정하지 않고 관측한다

## 원칙 (Loop 0 이 비싸게 배운 것)
RULES.yaml 에 들어가는 XBRL 개념코드는 **다양 표본의 실측 덤프**에 근거해야 한다. 손으로 가설한
코드 목록은 틀린다. Loop 0 증거:
- 가설한 유형자산 처분코드 `DisposalsPropertyPlantAndEquipment` 는 67% 회사에서만 실재. 나머지는
  `DisposalsAndRetirements…`·`Retirements…` 등 **변형 코드**를 썼다.
- 5-코드 완비율은 41% 뿐. 잔차를 닫는 조정 코드(Transfers·OtherChanges·BusinessCombinations·
  ExchangeDifferences…)는 가설에 없었고 덤프로만 드러났다.

## 규칙
- 새 개념코드를 RULES.yaml 에 넣기 전, **가설 없는 ACODE 빈도 덤프**(harness/probe 류)를 다양 표본
  (대/중/소 + 다업종, 최소 30사)에서 돌려 실재율·회사수를 첨부한다.
- 코드마다 `n`(관측 회사수)과 출처(리포트 경로)를 남긴다. 근거 없는 코드는 `가설`로만 표시하고
  등식·판정에 쓰지 않는다.
- **제목(TITLE)로 대상 주석을 찾지 않는다**(no-keyword-heuristics). Loop 0 에서 IAS 7.44A 주석은
  개념코드로 97% 감지됐지만 제목으로는 3% 뿐이었다 — 제목 의존은 놓친다.

## 커스텀 코드
`dart_*`·`entity{corp}_*` 커스텀 코드 비중이 회사별 7~38%로 크다. `ifrs-full_` 만 화이트리스트에
넣으면 이동표 일부를 놓친다. 커스텀 코드도 덤프로 관측해 편입 여부를 판단한다.

## 조이는 방향
관측(무엇이 실재하는가)은 넓게 덤프한다. 편입(무엇을 등식에 쓰는가)은 실재율·출처로 좁힌다.
관측을 곧바로 임계값으로 박지 않는다([[no-hardcoding]]).

## 관측 코드는 '수확 게이트'까지 도달해야 실제로 시험된다 (Loop 6 이 비싸게 배운 것)
관측한 코드를 계산부(등식의 line/total, 합산코드)에만 넣고 **수확 게이트(anchor/스코프)에는 안 넣으면**, 그
코드로만 셀을 태깅하는 회사는 애초에 harvest 조차 안 돼 **시험 대상에서 빠진다** — 그런데 그 빠진 회사를 근거로
'상한'을 확정하면 순환 측정(가짜 상한)이다. 루프5 실사례: `BondsIssuedNominalValue` 를 `horizontal.line_codes` 에만
넣고 `schedule_anchor_tokens` 에 안 넣어, 사채셀이 풍부한 회사(현대건설 239·한국전력 1243셀 등)가 전부 line 0 으로
수확 안 됨 → '1/40 상한'이 위조됐다(루프6이 앵커 편입 후 3→11/40 로 반증).
- 규칙: 코드를 편입할 땐 **그 코드가 harvest 되는 경로(anchor/스코프)에 실제로 반영됐는지** 확인한다.
- 관측(덤프)은 **앵커에 걸리든 안 걸리든** 소스 전체를 스캔해야 한다. '이미 잡힌 것 안에서만' 덤프하면 못 잡는
  것을 영원히 못 본다([[precision-over-recall]] 의 '셀 수확은 넉넉하게'와 연결). 하네스 결론도 데이터에서만 낸다
  ([[no-scorecard-tampering]] — 렌더러 하드코딩 금지).

## 새 축(발행일·이자율·만기 등)을 열 때도 토큰은 가설이 아니라 전수 관측이다 (Loop 7 이 비싸게 배운 것)
새 검증 축을 도입할 때 그 축의 셀을 식별하는 토큰(`issue_date_tokens` 등)을 **한 개의 가설 substring**으로 박지
않는다. XBRL 은 같은 개념을 회사마다 다른 로컬명으로 태깅한다 — 발행일 하나가 `IssueDate`·`DateOfIssue`·
`YearOfIssue`·`BorrowingsIssueOf…`(소문자·점표기 값 포함)로 흩어진다. `["IssueDate"]`(대소문자 구분 단일
substring)는 `DateOfIssue`(CJ대한통운)·`YearOfIssue`(현대건설)·`BorrowingsIssue`(코웨이)를 전부 놓쳤다 —
루프5(line_codes)·루프6(schedule_anchor)에 이은 **세 번째 같은 실수(축만 다름)**.
- 규칙: 새 축의 토큰은 소스 전체 전수덤프에서 **회사별 변형까지** 관측해 코드집합으로 편입한다. 매칭은 대소문자
  무관. 값 파싱(날짜·연도)도 표기 변형(`-`/`.`/`년`)을 관측해 맞춘다.
- 값으로도 교차확인: 계정명이 애매하면(`BorrowingsIssueOf…`가 발행'액'인지 발행'일'인지) **셀 값이 날짜/연도로
  파싱되는가**로 축을 확정한다(계정명 단독 신뢰 금지). 만기(`Maturity`)·후속사건(`NonAdjustingEvents`) 날짜는
  발행일이 아니므로 토큰에서 제외한다([[precision-over-recall]] — 넓게 관측하되 편입은 좁게).

## 판별 로직(모드) 자체가 틀리면 census 는 '소스 천장'을 위조한다 (Loop 8→9 이 비싸게 배운 것 — 네 번째)
'소스에 X 가 얼마나 희소한가'를 census 로 규정하기 전에, **그 X 를 식별하는 판별 로직이 옳은지부터 검증**해야 한다.
루프8은 "개별 열거(perbond) 명세표가 1/68 로 소스 희소"라고 census 로 확정했지만, 그 1/68 은 소스가 아니라
`build_horizontal_closure` 의 **recon/perbond 모드판별 결함**이 만든 아티팩트였다: 개별사채 명목과 grand-total 명목이
**같은 개념코드**(BondsIssuedNominalValue)라 dim 무관 합산이 총계를 이중계상 → Σ개별==총계 검정이 깨져 개별 열거
표를 전부 recon 으로 오분류. 멤버축(dim_depth) 분리로 고치자 **1/68 → 16/68**(같은 표본·게이트, 판별만 변경).
- 이는 루프5(line_codes)·6(schedule_anchor)·7(issue_date_tokens)에 이은 **네 번째 같은 계열의 실수** — '도구 로직의
  한계'를 '소스의 구조적 천장'으로 오인. 이번엔 '어느 코드/토큰을 harvest 하나'가 아니라 '**harvest 한 셀을 어떻게
  판별하나**'로 층만 옮겨 재발했다.
- 규칙: '소스가 X 를 못 준다'는 결론([[no-scorecard-tampering]] 의 데이터 파생 결론)을 내기 전, **X 를 뽑는 판별기를
  다양 표본 실덤프로 반증 시도**한다(검증방 지목 회사가 정말 X 를 못 갖는지 원문 확인). 판별기 수정으로 숫자가
  뒤집히면 그 census 는 소스가 아니라 도구를 잰 것이다.

## 집계 셀 vs 개별 셀 — '개별 열거 완독'은 개별 항목이 정본코드로 태깅될 때만 (Loop 9, D48)
개별 항목의 합이 총계와 같다고(Σ==총계) 곧 '개별 열거 완독(perbond)'은 아니다. **카테고리 소계**도 Σ==총계로 닫힌다
(한국전력 LocalDebtSecurities: 전력채·회사채1·회사채2 세 카테고리 소계가 총계와 일치, 발행일도 붙음 → '당기 부재'
오발화 위험). 개별사채와 카테고리 소계를 가르는 구조 신호:
- **멤버축 깊이(dim_depth)**: 개별사채는 사채축(BorrowingsByNameAxis) 멤버를 달아 dim 이 깊다(dim>min). grand-total·
  소계는 min dim. Σ(dim>min members)==grand(min-dim) 로 개별합을 판정한다.
- **정본 개념코드 정확일치**: 개별사채 member 는 표준 명목개념(`ifrs-full_BondsIssuedNominalValue` 등)에 **정확히**
  일치할 때만 센다. 카테고리 소계는 `BondsIssuedNominalValueLocalDebtSecurities…` 같은 **표-파생 확장코드**라 정확일치
  게이트가 배제한다(부분문자열 매칭이면 통과해 오탐). grand/recon 은 여전히 substring 으로 넉넉히([[precision-over-recall]]
  의 '관측 넓게, 부재 발화 좁게'). 이 둘 다 구조상수(멤버축·표준 XBRL 코드)만 쓴다 — 멤버 라벨 의미 파싱 금지([[no-keyword-heuristics]]).

## CF 방향(발생≥현금)은 값 관계를 census 한 뒤에만 발화한다 (Loop 10→11 편입)
새 항목에 CF↔주석 값비교(Step2 `compare`)를 걸 때, 그 축의 **방향 관계(발생≥현금 시차가 정상인가)**를 다양 표본에서
관측·검증하기 전에는 `accrual_ge_cash`(금액 불일치 발화 가능) 로 선언하지 않는다. 검증 전에는 `informational`(present 만
관측, 금액 발화 억제)로 둔다. 루프10 실사례: 무형자산 취득 CF(`PurchaseOfIntangibleAssets…`)가 재무제표에 실재하지만,
그 유입이 주석 이동표의 '취득' flow 와 **발생≥현금**으로 정렬되는지(자본화·미지급 시차 방향)를 census 하지 않았다 →
`accrual_ge_cash` 로 올리면 방향을 모른 채 '현금>발생' 을 불일치로 발화할 오탐 위험. 그래서 informational 로 두고,
방향 census(발생≥현금 성립률, 예외 유형) 후 다음 루프에서 승격을 검토한다.
- 규칙: `compare: accrual_ge_cash` 승격은 그 항목의 CF-주석 방향을 **실측 census 로 뒷받침**할 때만. ppe 는 루프2~3에서
  이 방향(29/29 취득 발생≥현금)을 관측했기에 승격됐다 — 관측 없이 구조 유사성만으로 복붙하지 않는다([[no-hardcoding]]).
- 처분(장부가 vs 처분대가)처럼 **측정기준이 근본적으로 다른** 짝은 census 해도 방향이 없다 → 영구 informational.
