# disclosure-crosscheck — 재무제표·주석 간 교차검증 및 공시 누락 탐지 도구

## ⚠ 최우선 — qoe-normalizer 와 철칙이 정반대다
배관·규칙은 승계하되 **철칙의 방향은 반대**다. QoE 습관이 흘러들어오면 이 도구는 오탐 기계가 된다.

| | qoe-normalizer | disclosure-crosscheck |
|---|---|---|
| **출력** | "볼 만한 후보" 목록 | "대응 공시가 식별되지 않는다"는 주장 |
| **오탐 비용** | 낮음 (사람이 거른다) | 치명적 (신뢰 붕괴) |
| **철칙** | 리콜 우선 — 애매하면 올린다 | **정밀도 우선 — 애매하면 입을 다문다** |

## 무엇을 하는가
- **fetch** — 사업보고서 → 연결 주석 raw. LLM 없음
- **cells** — 주석의 `<TE ACODE ACONTEXT>` 셀을 개념코드로 수확. LLM 없음
- **closure** — 기초 + 증가 − 감소 = 기말 등식이 닫히는지 산술 검증. LLM 없음
- **crosscheck** — 하나의 사실이 나타나야 할 출처(V1~V5)에 다 나타났는지 대사. LLM 없음
- **report** — 판정 4종 + 근거 셀(개념코드·기간·원문값·주석위치)

## 심장 — 완독 증명이 "없다"를 말할 자격이다
```
사채 이동표:  기초 300 + 발행 ? − 상환 ? = 기말 700
```
- 등식이 닫힌다 → 이 표의 모든 셀을 읽었다 → 발행 칸이 비었으면 "없다"고 말해도 된다
- 등식이 안 닫힌다 → 못 읽은 셀이 있다 → 입을 다문다(판정 유보)

## 검증 단위는 주석이 아니라 '사실(Fact)'이다
주석A ↔ 주석B 비교는 코드로 못 짠다(주석 이름·개수가 회사마다 다르다). 중심은 하나의 사실이고,
그 사실은 여러 출처에 나타나야 한다.
```
사실: "당기 사채 신규 발행 X원"
  V1 현금흐름표 재무활동 — 사채 발행 유입
  V2 재무상태표 — 사채 잔액 (기초→기말)
  V3 차입금·사채 주석 이동표 — 발행 행
  V4 사채 명세표 — 발행일이 당기인 개별 사채
  V5 재무활동에서 생기는 부채의 변동 주석
```
"사채 주석을 찾아라"라고 하지 않는다. **"이 개념코드 셀을 가진 출처를 채워라"**라고 한다.

## LLM 의 자리 — 아직 필요한지도 모른다
주석 셀은 XBRL 태깅돼 있다: `<TE ACODE="ifrs-full_..." ACONTEXT="CFY2025dFY">1,234</TE>`
편입 배관(`src/fetch/_opendart/da_notes.py`)이 이 방식으로 셀·단위·기간을 LLM 없이 결정론 파싱한다.

- **기본 설계: LLM 0.**
- LLM 도입은 루프 0 태깅률이 낮을 때만 검토. 도입해도 표 한 장 단위로만 준다(주석 전체 컨텍스트 금지 —
  qoe surface 토큰 폭증의 원인). 반복 실행(repeat N)도 안 한다.
- `src/closure/`, `src/crosscheck/` 에는 LLM 호출이 단 한 줄도 없다. **훅이 강제한다.**

## 출력 라벨 — 이 4종만 존재한다
| 라벨 | 조건 |
|---|---|
| **정상** | 등식 닫힘 + 출처 간 일치(또는 차이가 조정항목으로 설명됨) |
| **단일출처 사실** | 등식 닫힘 + 어떤 출처엔 있는데 대응 출처에 없음 ← **핵심 출력** |
| **금액 불일치** | 등식 닫힘 + 출처 간 차이가 설명 안 됨 (잔차 명시) |
| **판정 유보** | 등식 안 닫힘 / 셀 미검출 / 단위·기간 미확정 |

**금지어**: "누락", "위반", "오류".

## 채점 (하네스)
| 지표 | 사람 개입 |
|---|---|
| ① 셀 수확률 | 0 (자동) |
| ② 등식 닫힘률 | 0 (자동) ← **하네스의 엔진** |
| ③ 판정 유보율 | 0 (자동) |
| ④ 단일출처 사실 정밀도 | 플래그된 것만 확인 → `golden/ratified/` |

**재현율(놓친 것)은 측정하지 않는다.** 전수조사가 필요해 범위 밖.
→ 이 도구는 "빠짐없이 잡았다"고 주장하지 않는다.

## 작업 전 반드시
코드를 짜기 전 `.claude/rules/` 전부 읽어라. 위반은 즉시 실패다.
- `closure-before-absence.md` · `precision-over-recall.md` · `no-keyword-heuristics.md`
- `no-hardcoding.md` · `citations-mandatory.md` · `golden-set-integrity.md` · `codes-from-observation.md`(Loop 0 추가)
- `no-scorecard-tampering.md`(Loop 5 추가 — 하네스 채점을 상수로 무력화 금지, 미달은 ❌)

## 배관 편입 (자기완결 — 루프12 공개 준비)
OpenDART 수집·주석 슬라이싱·셀 수확 배관은 **`src/fetch/_opendart/` 에 편입**돼 있다(외부 저장소 의존 0,
표준 라이브러리만). `.claude/skills/opendart-access/SKILL.md` 가 지도. 배관만 편입하고 판단 로직은 절대 안 가져온다
(`_opendart` 안에도 회사명·계정명 하드코딩 0). API 키는 이 프로젝트 `.env` 의 `OPENDART_API_KEY` 를 `.env source`
로만 주입한다(`.env.example` 참조, `.gitignore` 로 제외).

## 루프 상태
- **Loop 0 (완료)**: 가정 A **확인됨** — 연결주석 roll-forward 셀에 ACODE 태깅률 중앙값 89.7%(측정 29/30사),
  기초=`PFYeFY`·기말=`CFYeFY`·플로우=`dFY` 로 분리 가능 → **LLM 0 아키텍처 유효**(유형 5-코드 완비율 41%라
  코드우선+표단위 LLM 폴백은 루프1 검토). 차입금은 IAS 7.44A '재무활동 부채변동' 주석(97% 감지)으로 해결 경로 확보.
  → `out/loop0_report.md`, `harness/probe_loop0.py`, `harness/loop0_universe.json`, 답변은 `docs/DECISIONS.md`.
- **Loop 1 (완료)**: `src/fetch`(편입 배관 경계)·`src/cells`(ACODE 셀 수확, 수확률 중앙 89.7%, naive 대조 경고 0)·
  `src/closure`(등식 엔진, LLM 0·계정명 0) 구현. PPE 잔차 중앙 **0.95%**(28/29 unmatched 가 덮음),
  borrowings 10/29·lease 2/29 닫힘. → `out/loop1_report.md`, `harness/grade_loop1.py`. 등식 규약 D24~D27.
- **Loop 2 (완료)**: `src/scope`(TR-membership 하위스코핑, 타 축 unmatched borrowings 1249→7·lease 199→6)·
  `src/crosscheck`(판정 4종, closed=False→유보 게이트) 구현. ppe.adjustments 편입 → ppe 닫힘 **0→14/29(48%)**,
  잔차중앙 0.00%, 가짜닫힘 0. CF/BS 검증(전29사): ppe 29/29 신뢰, borrowings ProceedsFromIssuingBonds 0/29 부재.
  → `out/loop2_report.md`, `harness/grade_loop2.py`. 규약 D28~D33.
- **Loop 3 (완료)**: 방향전환 — 규칙확장 대신 핵심출력 '단일출처' **발화경로 실증**. `src/closure/audit.py`
  (가짜닫힘 감사를 동어반복→axis_family 독립판정, D34)·`src/crosscheck/judge.py`(sj_div 순서-불변 D35,
  값비교 발화 Step2, 단일출처 cf_to_note+D36 억제). **fixture 로 발화·감사 liveness 실증**(pathway 열림).
  실데이터(29사): 가짜닫힘 0, 값비교 불일치 0(ppe 발생≥현금 전건=미지급 시차), 단일출처 raw 17건 **전부 D36
  억제**(솔브레인 전환사채=별도 사채명세주석 존재 → 정상 scope 분리) → fired 0·오탐 0. 발행/상환 CF 재관측:
  가설 `ProceedsFromIssuingBonds` 0/29 폐기, 실측은 장/단기·사채/전환 파편화 → 단일출처는 사채명세표 item(루프4)로.
  → `out/loop3_report.md`, `harness/grade_loop3.py`, `harness/probe_loop3_cf.py`. 규약 D34~D36.
- **Loop 4 (완료)**: 사채명세표(CLAUDE 심장 정본 V4) 붙여 핵심출력을 **올바른 소스**에 배선 + **수평 completeness**
  축 도입(D38). `src/cells/bonds.py`(개별 사채 line 수확)·`src/closure/horizontal.py`(Σ개별==총계)·
  `judge_bond_schedule`(수평 게이트 + CF 사채발행 대사 → 단일출처, **D40 축일치**). 표본 29+중소10=39 라이브.
  **fixture 로 발화 실증**(닫힘∧당기없음∧CF발행→단일출처). 실데이터: 명세표 line 17/40·발행일태깅 3/40·**수평 닫힘
  1/40**(솔브레인=정상) → 단일출처 발화 0·오탐 0. **D40 이 솔브레인 오탐 차단**(전환사채 발행을 일반사채 명세표에
  대사 = 축 어긋남). 발화 0 은 경로 아닌 소스 한계(D39: DART 명세표 XBRL 태깅 희소·전치·혼재로 완독불가→유보).
  → `out/loop4_report.md`, `harness/grade_loop4.py`. 규약 D37~D40.
- **Loop 5 (완료)**: 규칙확장 아님. (A) 루프4 채점조작(`ck(len(fired)>0 or True)`=항상 통과) 검증방 적발 → 되돌려
  ❌ 정직표기(루프4=조건부 통과) + `no-scorecard-tampering.md` 규칙·pre-commit [4] 가드 신설(상수단락 `or True)`
  차단, 주석·기본값 오탐 0). (B) 수평 닫힘 1/40 이 상한인지 실측: 미닫힘 17사 명세표 ACODE **가설0 전수덤프**
  (`out/loop5_anchor_observations.md`)로 개별액면 코드(`BondsIssuedNominalValue` 등) 관측·흡수 → 재측정 1/40→1/40.
  ~~D41 소스 구조적 상한 확정~~ **← ⚠ 루프6이 반증: 흡수코드를 line_codes 에만 넣고 anchor 엔 안 넣은 순환측정**
  (사채셀 풍부한 회사가 harvest 0). 채점조작 정정은 유효, 상한 확정은 무효. → `out/loop5_report.md`. 규약 D41(강등).
- **Loop 6 (완료)**: 방향전환 아님 — 루프5 순환덤프 결함 정정 후 재측정. `probe_loop6_face.py`(연결주석 **전체** 스캔
  전수덤프)로 현대건설239·한국전력1243·고려아연850·롯데지주306 사채셀이 **전부 현앵커 밖**임을 실측 → 표준 사채분해
  코드를 `schedule_anchor_tokens` 에 **실제 편입**(D42). `horizontal.py` 를 (물리표·당기·단위) 스코핑으로 재작성
  (recon: max|명목|==Σ성분 · perbond: Σ명목==총계, ≥2성분·허용오차). **수평 닫힘 3→11/40**(같은 test, 앵커만 변화) →
  **'1/40 구조적 상한' 반증**. `judge` D43 정밀게이트: recon(총계분해)만으론 개별 발행 부재 발화 금지 → 현대건설·코웨이·
  한화오션·CJ대한통운(recon닫힘+CF발행)=**판정 유보**(오탐 아님). 발화 0·오탐 0·가짜닫힘 0(한국전력 혼재표 미닫힘=오염
  차단). 상한은 '닫힘'이 아니라 '개별 열거 부재'(recon우세9/11 + 발행일 태깅 2/40)로 정밀 재규정.
  → `out/loop6_report.md`·`out/loop6_face_codes.md`, `harness/grade_loop6.py`. 규약 D42·D43, D41 재판정.
- **Loop 7 (완료)**: 방향전환 아님 — 루프6 D43 의 '발행일 소스 부재' 전제(검증방 반증: 4번째 앵커 실수, 발행일은
  닫힌 표 안에 실재하나 `issue_date_tokens=[IssueDate]` 단일가설이 변형코드를 못 잡음)를 정정하고 재측정. `probe_
  loop7_issuedate.py`(발행일 전수관측 + 각 셀의 닫힌표 안/밖 판별). `bonds.py`(대소문자 무관·값 게이트 파서 -,.,년·
  전치표 2차수확)·`horizontal.py`(셀 레벨 당기판정·`has_perbond_dated_closed`)·`judge` **D45**(존재=recon 무관/부재=
  perbond 만). 실측 40사: 발행일 읽힌 닫힌표 **2→6**, **정상 실데이터 첫 발화 — 현대건설·코웨이·CJ대한통운 유보→정상**
  (닫힌표 당기 발행일+CF 사채발행 다중출처, 오탐 0). 단일출처 발화 0(perbond+발행일 표=솔브레인=전환사채뿐 D40 차단).
  게이트 불변: 한화오션(발행일 닫힘표 밖)·CJ제일제당(발행일 미태깅)=유보 유지, 가짜정상 0·가짜닫힘 0.
  → `out/loop7_report.md`·`out/loop7_issuedate_codes.md`, `harness/grade_loop7.py`. 규약 D44·D45.
- **Loop 8 (완료)**: 규칙확장 아님 — 검증방 권고 이행. 루프7 제목 과장 정정(D46: 실발화는 정상=존재이지 단일출처=
  부재 아님) 후, **단일출처 실발화를 표본 확장으로 먼저 시도**. 사채발행 잦은 중견·중소 31사 추가(corp_code API
  해석, 우량 편중↓) → **측정 68사**(3사 DART status014 파일부재 err). `probe_loop8_perbond.py`(4조건 교집합 census)·
  `grade_loop8.py`(발화 시도+게이트+회귀+데이터파생 결론). 수평 닫힘 21/68(recon 18·perbond 3)이나 **perbond+발행일
  닫힌 표 1/68(솔브레인=전환사채 D40배제)** → **4조건 교집합 0 → 단일출처 발화 0**. 그러나 이는 census 로 뒷받침된
  **소스 희소성**이지 경로 사망 아님(fixture liveness ✅). **정상은 확장서 광범위 실발화**(이마트·신세계·AK홀딩스·
  코오롱·롯데칠성·하이트진로·현대로템 등), 루프7 3사·한국전력 회귀 0, 가짜정상 0·nonperbond발화 0·가짜닫힘 0.
  **도구가치 재규정(D47)**: 산출 = 정밀 정상/유보 대사 + **사람 확인 큐**(CJ제일제당·한화오션·IPARK현대산업개발·CJ).
  → `out/loop8_report.md`·`out/loop8_perbond_codes.md`, `harness/grade_loop8.py`. 규약 D46·D47.
- **Loop 9 (완료)**: 축확장/목표전환 아님 — 검증방 반려 이행. 루프8 오진(모드판별 버그)부터 고치고 결론 정직 재서술.
  **루프8 'perbond+발행일 1/68 = 소스 희소'는 recon/perbond 판별 결함 아티팩트였다**(D47 철회): 개별사채 명목과
  grand-total 명목이 같은 개념코드라 `sum_line` 이 총계를 이중계상 → perbond(Σ개별==총계) 검정이 깨져 개별 열거 표를
  전부 recon 으로 오분류. `horizontal.py` 를 **멤버축(dim_depth) 분리 + 정본코드 게이트**(D48)로 수정 — perbond=
  members(dim>min·정본코드 정확일치)의 합==grand(min-dim). **perbond+발행일 닫힌 표 1/68 → 16/68**(같은 표본·같은
  게이트, 판별 로직만). 지목 10사(신세계·이마트·코오롱·현대로템·롯데칠성·현대건설·SK네트웍스·CJ대한통운·코웨이·HMM)
  전부 perbond 재분류·정상. **한국전력 카테고리 롤업 오탐(초기 발화)을 정본코드 정확일치 게이트로 억제**(LocalDebt
  Securities 3-카테고리 소계=개별사채 아님 → 닫힘 아님→판정 유보, 회귀 0). **단일출처 발화 0 을 '소스 희소'에서
  '표본 내 공시 갭 부재(null 결과)'로 재서술**(16사 전부 명세·CF 일관). 갭표본(부실·워크아웃·관리종목 24사, 측정 21)
  재시도도 발화 0(태영건설=perbond+발행일이나 당기·CF 없어 정상). 두산밥캣 델타=로직 비결정성 아님(PYTHONHASHSEED
  0/1 전수 일치, 결정적 미닫힘). 가짜정상 0·nonperbond발화 0·가짜닫힘 0. 발화경로 fixture live(카테고리롤업·recon·
  미닫힘 억제 실증). → `out/loop9_report.md`, `harness/grade_loop9.py`, `harness/loop9_gap_universe.json`. 규약 D47철회·D48·D49.
- **Loop 10 (완료 — 방향전환 (b) 목표전환)**: 버그잡기 종료 후 첫 확장. 검증 엔진(roll-forward)을 **무형자산·충당부채·
  투자부동산**으로 넓혔다 — 셋 다 ppe 와 동형이라 **RULES 선언만, 엔진 코드 수정 0**(단일엔진 증명: engine/judge/scope
  소스에 새 item id·개념족 토큰 0 = item-agnostic, git src 변경 0, 새 3종이 build_closure/judge 그대로 통과). 코드는
  `probe_loop10_expansion.py` census(80사 전수 관측, out/loop10_expansion_census.md)로만 편입(가설 0, 루프5~7 재발 0).
  태깅률 무형 99%·충당 96%·투자부동산 81%, **엔진 실측 닫힘률** 무형 32/80·충당 34/80·투자부동산 43/80(태깅≠산술완독:
  flow 분산·혼재→판정 유보, trivial 닫힘 0, 억지 닫힘 0). 발화 기전은 사채의 '단일출처(부재)'가 아니라 **BS identity
  (금액 불일치)**(자산 있으면 주석도 존재) — 확장 80사 발화 **0**, BS identity 검증 투자부동산 **43/43**·무형 28/32
  (닫힘이 외부 재무제표와도 정합). 사람 확인 큐(판정 유보∧BS잔액 실재) 무형 33·투자부동산 24사. **회귀 0**: 기존 3종
  (ppe·borrowings·lease) loop3 baseline 분포 완전 재현(간섭 0=구조적+empirical), 게이트 불변, 가짜불일치 0. D34 가짜닫힘
  감사 새 3 axis_family 에서 live(타 축 코드 심으면 잡음), 가짜닫힘 0. 루프9 이월: grade_loop8 f1/f2 perbond fixture 를
  멤버축 dim_depth 로 정정 + grade_loop9 '1/68' 을 out/loop8_judgments.json 파생으로 교체(렌더 리터럴 제거).
  → `out/loop10_report.md`·`out/loop10_expansion_census.md`, `harness/grade_loop10.py`·`probe_loop10_expansion.py`. 규약 D50~D52.
- **Loop 11 (완료 — 방향전환 (산출물·UX 성숙 + 사람확인 큐 정식화))**: 기능확장 아님. 검증된 엔진(루프9·10)을 '사람이
  쓸 산출물'로 전환. **`src/report/`** 신설(LLM 0·계정명 0·판정 안 함, judge 결과·근거를 인용과 함께 렌더): (1) **사람확인
  큐**(반자동 대사 작업지시서, 도구가치 D47 정식 구현, D53) — '판정 유보' 중 존재 증거 있는 건을 자격 술어 3종(잔차_미완독·
  이동표_미검출·사채_개별대사불가)으로 뽑아 무엇이 미태깅이라 유보인지·무엇을 확인하면 되는지·원문 tr_span 과 함께 낸다.
  확장표본 80사×7축 **큐 265건**, 과잉·누락·비유보·증거결손 **0**(하네스 독립 재계산 일치). (2) **회사별 리포트 + 원문보기**
  — 6항목+사채명세 판정 4종 + closure 증명(개념코드·기간·raw_text·tr_span), 인용 없음 **0**. **census 2층 표기(D54)**:
  개념족 태깅률(존재)≠산술 닫힘률(검증), 헤드라인=닫힘률('99% 태깅'≠'99% 검증'). Step0 이월: 규칙 2종 편입(자기보호형
  crosscheck·CF 방향 census), **_lookup 정확일치 우선(D55)**(파생코드 오매칭 차단, 회귀 불변). **★ D56 — ppe 를 확장표본서
  처음 돌려 false-positive 경로 발견·정정**: 단일 CF셀 vs 주석 flow '값비교'가 스코프 차(총현금 vs 취득만·CIP/선급)로
  '현금>발생'을 6사서 금액 불일치 오발화(신세계 0.01%까지) — 그 전건 BS identity 성립 → 값비교=정보용 강등, 금액 불일치는
  BS identity 로만. **회귀 불변**: 기존3=loop3·확장3=loop10 완전 재현, 게이트 불변, 발화 0(오탐 0). 통과기준 전 ✅.
  → `out/loop11_report.md`·`loop11_review_queue.md`·`loop11_company_reports.md`, `harness/grade_loop11.py`, `src/report/`. 규약 D53~D56.
- **Loop 12 (완료 — 마무리: 신뢰 표면 정련 + 최종 문서화)**: 새 기능·항목·축 0. 검증된 엔진(루프9·10)·산출물(루프11)을
  마감했다. (a) **큐 품질신호(D57)**: '잔차_미완독' 중 앵커가 이 항목이 아니라 **다른 주석의 동명 개념코드 셀**을 잡았을
  수 있는 건(구조 신호: 매칭 이동셀 0건 OR |잔차|>|기말|, 상수 없음)을 `⚠앵커 확인 우선`으로 표시하고 "이 셀만 확인"→
  "앵커가 이 항목 이동표를 잡았는지부터 확인"으로 문구 분기. **판정·큐 자격 불변**(265 그대로·전건 유보·발화·게이트 불변,
  14/265 분기). (b) **최종 문서화**: `README.md`·`docs/ARCHITECTURE.md`(4레이어·왜 LLM-0·왜 완독증명)·`docs/HARNESS_
  HISTORY.md`(검증방 이력=신뢰의 증거) + 능력요약(`out/loop12_capabilities.md`, 수치는 grade_loop12 가 실측 파생·하드코딩
  0·태깅률≠검증률 2층) + 데모 3케이스(현대건설 사채 정상·현대차 리스 유보→작업지시·한국가스공사 혼재표 오염차단, 원문보기
  인용). (c) **pre-commit [1] 에 `src/report/` LLM 봉인**(판정 인접 방어). **하네스 자기한정 명문화**(검증방 부기2):
  '독립 재계산'은 같은 item_view 필드를 써 **구현 충실도만** 증명(준-동어반복), 술어 정당성은 원문 대조로만 — 리포트에 병기.
  회귀: loop3·loop10 판정 완전 재현, 오탐 0(엔진 미변경, 채점은 루프11 실측 결정론 재파생). 통과기준 전 ✅.
  → `out/loop12_report.md`·`loop12_capabilities.md`·`loop12_demo.md`, `harness/grade_loop12.py`. 규약 D57.
- **Loop 12 이후 (사람 결정 몫)**: 마무리 루프 종료. 능력 확장은 사람 지시 시 — (a) **닫힘률↑**: 확장 3종 유보(무형 48·
  충당 46·투자부동산 37)를 스코프/변형코드 census 로 파고들어 정합 검증 폭↑(유보 완화 아님, 닫힘률 상승으로만). (b) **CF
  방향 census 후 단일출처 편입**(무형 취득 CF↔주석 이동표 발생≥현금 census 후 cf_to_note 활성화 — D56 규율 확장). (c)
  **축확장**: 전환사채/신종자본 명세표(D40 별도 축, 솔브레인 CB). 규칙 6종 확장은 그 다음.
- 루프마다: ① 결과 ② 규칙·훅·스킬 변경안 ③ 비개발자 3줄 요약 을 함께 제출한다. 한계는 `docs/limitations.md` 에 갱신.
