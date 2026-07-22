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

## LLM 의 자리 — 탐색(후보 제시)만, 확정은 언제나 코드 (루프15, D60)
주석 셀은 XBRL 태깅돼 있다: `<TE ACODE="ifrs-full_..." ACONTEXT="CFY2025dFY">1,234</TE>`
편입 배관(`src/fetch/_opendart/da_notes.py`)이 이 방식으로 셀·단위·기간을 LLM 없이 결정론 파싱한다.

- **판정 엔진은 LLM 0.** `src/closure/`·`src/crosscheck/`·`src/report/`·`app.py`·`templates/` 에 LLM 호출이 단
  한 줄도 없다. **pre-commit [1] 훅이 강제한다.**
- **탐색 계층에만 LLM(루프15, `src/locate/`).** 코드(XBRL 태깅)가 못 찾아 '판정 유보'된 건을, 표 한 장 단위 LLM
  (Haiku 급)이 뒤져 후보 행을 지목한다 — **분류·국소화까지만**. 그 후보를 **코드가** 원문대조·등식(0 닫힘)·동축
  (axis_family)으로 재확인해 닫히면 승격한다. LLM 답이 틀려도 이 코드 게이트가 막아 오탐을 못 만든다(승격 실패=유보
  유지). LLM 호출은 `src/locate/classify.py` 한 곳에만 산다.
- **경제성([[efficient-resources]]):** 표 한 장 단위(문서 전체 금지)·(회사×표×질문) 캐시(재호출 0)·저가 모델·repeat
  N 금지·호출 상한 로그. 연결(CFS) 스코프는 문서구조 앵커로 결정론 유지(LLM 으로 연결/별도 판단 금지).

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
- `efficient-resources.md`(Loop 15 추가 — Subagent·LLM 적극 활용하되 낭비 금지: LLM 은 탐색만·표 단위·캐시·저가 모델)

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
- **Loop 13 (완료 — 웹 UI 실행기: 표현 계층, 판정 엔진 불변)**: 새 판정 로직·항목·축 0. 진입점이 grade 채점
  스크립트뿐(콘솔·한글깨짐)이라 사람이 못 쓰던 것을, audit-tracker 처럼 `.bat` 더블클릭 → 브라우저 → 회사 입력 →
  6항목+사채 판정으로 전환. **`app.py`(Flask)·`templates/`** 신설(표현 계층) — item_view 를 화면 카드·closure 등식·
  삼각대사(주석↔BS↔CF)·사람확인 큐로 **옮기기만**(라벨 왜곡 0). 판정 엔진(closure·crosscheck·judge)·산출(report)
  **수정 0**, `app.measure_live` 는 grade_loop11.measure 와 동일 순서로 엔진 호출만(재정의 0, 하네스가 구조 확인).
  **캐시 우선**: 미리 돌린 80사는 저장된 엔진 raw 판정(out/loop11_judgments.json)을 **키 없이 즉시**(네트워크 0),
  새 회사만 화면 입력 키로 라이브 1회. **키 안전**: 메모리만 — 파일·로그·매니페스트에 안 남김(request_hash 가
  crtfc_key 제외 + 라우트 즉시 폐기 + 캐시경로 키 미사용을 실측). **정직성 UI**: 유보=실패 아님("사람확인 필요"),
  발화 0="이 표본 공시 갭 없음", 헤드라인=검증(닫힘)률(태깅률≠검증률 2층 유지). 한글 웹(UTF-8)로 콘솔 인코딩 원천
  해소. **엔진 불변(실측)**: 웹 판정==loop12 raw(항목별 분포·큐 **265**·발화 **0** 완전 재현), 게이트·오탐 0.
  pre-commit [1] LLM 봉인에 `app.py`·`templates/*` 추가. → `app.py`, `templates/`, `harness/grade_loop13.py`,
  `out/loop13_report.md`. 규약 D58.
- **Loop 14 (완료 — UI 디자인 통일 + 다중 회사 실행, 표현 계층 엔진 불변)**: 새 판정 로직 0. (a) **디자인 통일**:
  계열 프로젝트 audit-issue-tracker 의 `src/web/templates/base.html` 을 실측해 그 디자인 언어(라이트 팔레트
  `--accent:#2b5f93`·`--bg:#f4f6f9`, 반경 14px, 상단 브랜드바 `.topbar`/`.brand-mark`, 흰 카드+미묘한 그림자,
  system-ui/Pretendard, `.sitefoot`)를 `templates/` 에 전면 채용. 도구 고유요소(판정 4종 배지·삼각 대사·사람확인 큐)는
  그 톤 안에서, **태깅률≠검증률 2층은 그들의 `.termrow`/`.termlabel` 관용구로** 표현. (b) **다중 회사**: `split_queries`
  가 줄바꿈·쉼표·전각쉼표 균일 분리(순서 보존·누락 0), `process` 순차 처리(캐시 우선), **실패도 카드로 사유 표시**(조용한
  스킵 0). 6사 혼합입력 스모크 통과. (c) **엔진 불변(실측)**: 배치 판정 == 개별 판정 == loop12 raw(항목별 분포·큐 **265**·
  발화 **0** 완전 재현). app 변경은 입력 파싱 + 존재층(present) 요약 파생뿐, 판정 라벨·수치 불변. 키 안전·LLM 0·pre-commit
  봉인 불변. → `app.py`, `templates/`, `harness/grade_loop14.py`, `out/loop14_report.md`. 규약 D59.
- **Loop 15 (완료 — LLM 탐색 폴백(확정은 코드) + UI 사람언어 재설계, 판정 엔진 불변)**: 두 축을 한 루프로. (A) **LLM
  탐색 폴백** — 코드가 못 찾아 '판정 유보'된 잔차_미완독 건을 표 한 장 단위 LLM(Haiku)이 뒤져 후보 행을 지목하고,
  **코드가** 원문대조·등식(0 닫힘)·동축(axis_family) **3중 게이트**로 재확인해 승격(D60). 신설 탐색 계층 `src/locate/`
  (catalog=물리표 카탈로그·후보추출 LLM0 · classify=Haiku 분류기 캐시·표단위·호출로그 · fallback=오케스트레이터). 판정
  엔진(closure·crosscheck·report) **수정 0** — 승격 판정은 검증된 judge 가 닫힌 등식 위에서 낸다. LLM 은 classify.py
  한 곳에만(라이브=stdlib urllib, 새 의존성 0; 오프라인=기록 캐시). **실측(80사)**: 사람확인 큐 **265→254**(11건 lease
  유보→정상 승격, 전건 정상=새 발화 0=오탐 0). 승격 근거 전건 사람확인 가능(LLM 표+원문+닫힘 증명). **LLM load-bearing**:
  arithmetic 상한 24 중 실 Haiku 는 11만 승격(총계/집계 행 후보 13 거부=정밀도 우선). **LLM 단독 승격 0**(4중 게이트
  전부 통과, fixture 로 거짓·위조 폐기 실증). (B) **UI 사람언어 재설계**(D61) — 단일 회사·억원·연결(CFS) 기준. 항목
  카드=이동표 등식 요약+대사표[무엇을|어디서|금액|원문버튼]+판정 배지+쉬운 한 줄. 출처별 원문보기(물리표 발췌·재구성
  +판정셀 노란 하이라이트, 하이라이트==판정셀 하네스 확인), 개념코드·tr좌표는 '기술 정보' 토글에만(기본 숨김). 표현
  계층이라 판정 회귀 0(항목별 분포·큐 265·발화 0 == loop12 raw). 비용: 표 단위(assert_table_unit)·캐시 히트율 100%·
  Haiku·문서 전체 호출 0. 키 안전·판정 구역 LLM 0(훅) 불변. Step0: `efficient-resources.md` 규칙 신설 + DECISIONS
  D60·D61(지시서 'D59'는 D59 중복이라 정정 채번). → `src/locate/`, `app.py`, `templates/`, `harness/grade_loop15.py`·
  `probe_loop15_locate.py`, `out/loop15_report.md`·`loop15_locate_cache.json`. 규약 D60·D61.
- **Loop 16 (완료 — 사채 발행 근거 보강: 큐·UI, 판정 엔진 불변)**: 새 판정 로직·항목·축 0. '사채는 주석 이동표가 드물어
  유보 많음 → 외부공시로 삼각대사 보강'이라는 스펙을 **census 가 반증**(가정 위에 안 짓는다): (a) 잔액등식(기초+발행−
  상환=기말) 재구성은 **2/30(7%)만 닫힘** — BS 유동성 사채 분리 미태깅(현재분 재분류 불가시), (b) 현대건설은 **이미
  정상**(loop7 해결, 스펙 전제 outdated). **상환 정정**: 수시공시 0/30이나 발행실적 `repy_at='상환'` **부분 존재 6/30**
  (커버리지 창 유계·단기물 편중 → 당기 상환 완독 불가 확증). → closure 재구성 = **데이터 파생 no-go**([[closure-before-
  absence]]). **사용자 결정=옵션1(발행 근거 보강+유보 유지)**: 3 DART 구조화 공시 union 을 '발행 근거'로만 부착 — 발행실적
  `detScritsIsuAcmslt`(회사채 **공모+사모**·발행일·권면·repy_at) + 증권신고서 `bdRs`(공모, 발행실적 회사채 누락 보완 —
  케이씨씨=CP 323행뿐→bdRs 2회) + 미상환잔액 `cprndNrdmpBlce`(참고). `src/fetch/prospectus.py`(★계열A 5번째 near-miss:
  bdRs 초기 top-level `list` misparse=0/30 가짜천장, census 확정 전 원문검증으로 `group[].list[]` 중첩 발견·정정) + 커밋
  캐시 `out/loop16_bond_evidence.json`(95사·당기발행 **59**·사모 37·상환참고 19, 키 없이 오프라인). **발행만 '존재' 확인
  (공모+사모), 상환·잔액은 '참고'(판정·등식 무참조)**. 판정 엔진(closure/crosscheck/judge)은 `external_evidence`·
  `repy_at` 를 **참조조차 안 함**(구조적 판정 불변, 하네스 확인). **판정 라벨·closed·게이트 불변 7/7, 큐 265 불변(사채
  유보 8건 보강), 새 발화 0, 승격 0.** '부재(단일출처)'는 여전히 사업보고서 내 perbond 완독만·D45. 이 루프 **LLM 호출 0**
  (외부근거는 순수 fetch), census=결정론 subprocess(LLM subagent 0=낭비 회피, [[efficient-resources]]). 규약 D62.
  → `src/fetch/prospectus.py`, `harness/{probe_loop16_prospectus,build_loop16_evidence,grade_loop16}.py`,
  `out/loop16_{prospectus_census,report}.md`·`loop16_bond_evidence.json`.
- **Loop 17 (완료 — UI 가독성 전면 개선: 표현 계층, 판정 엔진 불변)**: 새 판정 로직·항목·축 0. 실사용 검증서 나온
  "만든 사람만 아는 화면" 문제 7건을 한 루프로 고쳤다 — app·templates 만 변경, closure·crosscheck·cells·scope **워킹트리
  diff 0**(하네스 확인). (1) **단위 억원 전면 통일**: 원문 표 셀 내부까지. 셀 변환의 진실원천은 **엔진 판정 셀의 unit_mult**
  (physical_tables detect_unit 은 표 밖 '(단위:백만원)' 놓쳐 1 로 오검출 → 기초·기말 배수로 변환) → 같은 사실이 대사표·등식·
  원문 표서 같은 억원(육안 대조 100%), 원단위는 title·기술토글에만, 날짜·이자율 미변환. (2) **원문 표 `<THEAD><TH>` 헤더
  복원**(취득원가·감가상각누계액…, 원문 실재분만·지어내기 0) + 판정 줄±맥락 **발췌**('전체 N줄 보기' 토글) + 출처 라벨.
  (3) **상단 지표 쉬운 문장**(데이터 파생: "N개 중 M개 자동 확인 완료·K개 사람 확인 필요·이상 신호 없음") + 태깅≠검증 2층은
  '있는지 vs 맞는지'로. **화면 가시 텍스트 금지어(닫힘·태깅·스코프·발화·flow·axis·개념족) 0**(80사 렌더 스캔). (4) **대사표↔
  원문 번호 연결(①②③)** — 대사표 행 ↔ 소스뷰 판정 셀 같은 번호, note 는 tr_span 정합 100%(기말 행이 별도 요약표라 표에
  없는 건 정직 집계). (5) **유보 카드 = '읽은 것/남은 것/어디를 볼지' 행동 지시**(내부어 제거, 판정은 그대로 유보). (6) **하이
  라이트 단일색**(+승격 초록 1색). (7) **카드 라벨 사람 말**('차입금·사채', '리스'). **회귀(grade_loop17)**: 엔진 분포·큐
  **== loop12 raw**, 승격 후 **새 발화 0**, 판정 구역 LLM 0(pre-commit 봉인), loop12·15·16 그레이더 재통과(승격 11·큐 265
  불변). → `app.py`, `templates/{base,results}.html`, `harness/grade_loop17.py`, `out/loop17_report.md`. 규약 D63.
- **Loop 18 (완료 — UI 정밀 수정 + 후보 지목 + 규칙 갭 census: 판정 엔진·RULES 불변)**: 루프17 실렌더 검수 결함 정정.
  (A) **이동표 세부행 밀림 = colspan·rowspan 격자 정본 수정**(루프17 재구성이 `<TH>`·colspan·rowspan 무시 → 부모 rowspan
  아래 자식행 밀림; HTML 표 격자 모델로 ncol 정렬 → **80사 전 원문표 tr 셀수 균일·밀림 0**, 자식 부모라벨 1회·세부행 0은 —).
  (B) **후보 줄 자동 지목(표시용, 판정 아님)**: 유보 카드에서 |잔차|≈원문 줄 합계(원문단위 1 이하=반올림)면 **파란 강조+
  콜아웃**(현대건설 차입금 현재가치할인차금상각·충당 사용및환입 표적) — '답이 보이는데 못 짚는' 해소, **판정은 유보 유지**.
  (★) **규칙 갭 census(가설 0)로 스펙 §3 기전 반증**: 조정셀은 태깅됐으나 **회사별 `entity{corp}_` 고유 코드**(차입금
  현할차상각 닫는 5사 전부 다른 entity 코드·공유 ifrs-full 0; 충당 사용및환입=표준 2코드 결합 커스텀) → RULES 추가 =
  하드코딩([[no-hardcoding]])/의미매칭([[no-keyword-heuristics]]) → **no-go, RULES·유보 불변**(loop16 처럼 census 가 스펙
  낙관 실측 반증). 발화 대신 (B) 후보 지목으로 사람에게 넘김. (C) 정보용 대사행 회색·'참고' 배지, CF 시차 사람말, 사채
  3숫자 비교(명세 N건·CF·DART 발행)+발행일 표, role 언더스코어 humanize, 배지 '승격'→'자동탐색 확인', 헤더 ⇄. **원문 셀
  원문 언더스코어(사용권자산_항공기)는 정직 보존**([[citations-mandatory]]). **회귀(grade_loop18)**: 엔진 분포·큐 == loop12,
  새 발화 0, closure·crosscheck·cells·scope·**RULES.yaml diff 0**, LLM 0. loop12·15·16·17 재통과. → `app.py`,
  `templates/{base,results,_form}.html`, `harness/grade_loop18.py`, `out/loop18_report.md`. 규약 D64.
- **Loop 19 (완료 — DARTCross 디자인 시스템 실구현 + 6계정 묶기: 표현 계층, 판정 엔진 불변)**: 새 판정 로직·항목·축 0.
  UI 목업을 **DARTCross 디자인**으로 확정 + **2페이지(랜딩+폼→결과) → 4페이지 흐름**: 랜딩(/)→인증키(/key)→회사·연도
  (/company)→결과(/result), 각 단계표시(1 인증키›2 회사·연도›3 결과). `base.html` CSS **전면 교체**(스펙 전문 토큰:
  크림 #fcfbf9·앰버 신호색 #854f0b/#fdf7ec·중립 #f2f0eb·세이지 체크 #a8b5a0·Pretendard 400/600/700·사방 0.5px·부드러운
  그림자) — **초록·빨강 판정색 제거**(정상=무채색, 위험=앰버), 카드 왼쪽 세로선·회색 꽉찬배경 0. 검정 로고박스+흰 돋보기·
  상태 아이콘은 **인라인 SVG**(CDN 의존 0=오프라인 안전, Pretendard 만 CDN). 키/회사 페이지 **보안문구·예시칸 제거**
  (실무=키 받아 사용). 사업연도=최신 사업보고서 기준(엔진이 base_year 결정, 셀렉터는 2025 고정 — 억지 연도선택 안 함).
  (★) **6계정 묶기**: borrowings+bond_schedule 두 축을 화면에서 '차입금·사채' **한 계정**으로 묶어 두 하위박스(재무활동
  부채 변동/사채 명세)로 — 요약 카운트 6계정 기준, **계정 상태 규칙**(하위 하나라도 유보→사람확인·발화→이상신호)을 코드로
  명확히(`_account_status`·`build_accounts`). **flat cards(7)·raw summary.fires·판정 라벨 불변**(그레이더 하위호환), accounts/
  acc_* 는 파생 집계만. 루프17·18 기능(원문 **앰버** 하이라이트·①②③ 대사표·THEAD 복원·억원·후보 지목·발행 근거) 전부
  유지(합성 sourceview 렌더로 실증). **회귀(grade_loop19)**: per_item 분포·큐 **265 == loop12 raw**(7축 전건 일치), raw
  발화 **0**, closure·crosscheck·cells·scope·report·RULES.yaml 워킹트리 diff **0**, 판정 구역(+templates) LLM 0(pre-commit
  [1] 봉인). 값 정합 847셀: 화면 won==엔진 raw(억원 변환만)·eok==_eok(won)·인용(원문값·tr_span) 결손 0. 통과기준 전 ✅.
  (한계: 라이브 sourceview/후보 지목은 유효 키·연결주석 재수집 필요 — 오프라인선 캐시 판정만, 원문 하이라이트는 합성 렌더로 검증.)
  → `templates/{base,index,key,company,results,_steps}.html`·`_{check,info,alert}.svg`, `app.py`, `harness/grade_loop19.py`,
  `out/loop19_report.md`. 규약 D65.
- **Loop 12 이후 (사람 결정 몫)**: 마무리 루프 종료. 능력 확장은 사람 지시 시 — (a) **닫힘률↑**: 확장 3종 유보(무형 48·
  충당 46·투자부동산 37)를 스코프/변형코드 census 로 파고들어 정합 검증 폭↑(유보 완화 아님, 닫힘률 상승으로만). (b) **CF
  방향 census 후 단일출처 편입**(무형 취득 CF↔주석 이동표 발생≥현금 census 후 cf_to_note 활성화 — D56 규율 확장). (c)
  **축확장**: 전환사채/신종자본 명세표(D40 별도 축, 솔브레인 CB). 규칙 6종 확장은 그 다음.
- 루프마다: ① 결과 ② 규칙·훅·스킬 변경안 ③ 비개발자 3줄 요약 을 함께 제출한다. 한계는 `docs/limitations.md` 에 갱신.
