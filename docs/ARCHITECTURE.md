# 아키텍처 — 4레이어, 왜 LLM-0, 왜 완독증명이 심장인가

## 데이터 흐름

```
  OpenDART 사업보고서
        │
   ┌────▼────┐   src/fetch/        연결 주석 raw + 재무제표 행(rows). LLM 0.
   │  fetch  │   (OpenDART 배관은 src/fetch/_opendart 에 편입 — 수집·파싱만, 판단 로직은 안 가져온다)
   └────┬────┘
        │  notes(HTML/XBRL), base_year, financial rows
   ┌────▼────┐   src/cells/        <TE ACODE="ifrs-full_…" ACONTEXT="CFY2025dFY">1,234</TE>
   │  cells  │   → Fact(concept_code, value_won, period_role, dim_depth, tr_span, note_title …)
   └────┬────┘   개념코드로 수확(넉넉하게). 명세표 개별 line 은 src/cells/bonds.py.
        │  facts[]
   ┌────▼────────┐  src/closure/     ★ 심장. 기초 + Σ증가 − Σ감소 + Σ조정 = 기말.
   │   closure   │  build_closure(수직 roll-forward) · build_horizontal_closure(수평 Σ==총계)
   │  (LLM 금지) │  closed = (opening·closing 읽힘 ∧ residual==0). 스코핑이 조정항목 편입보다 먼저(D29).
   └────┬────────┘  출력 = ClosureProof(dict): closed·residual·opening·closing·flows·unmatched·scope.
        │  proof
   ┌────▼────────┐  src/crosscheck/  하나의 Fact 가 나타나야 할 출처(V1~V5)에 다 나타났는지 대사.
   │ crosscheck  │  judge(proof, item, rows) → 판정 4종. closed==False → 판정 유보만 가능(게이트, 코드 강제).
   │  (LLM 금지) │  BS identity(주석 기말 == 재무상태표 잔액; 자기보호형) · 사채명세 수평 게이트(D45).
   └────┬────────┘  금액 불일치 발화는 BS identity 로만(D56). 값비교(CF↔주석)는 정보용.
        │  verdict
   ┌────▼────────┐  src/report/      판정하지 않는다 — judge 결과·근거를 인용과 함께 렌더.
   │   report    │  회사별 리포트 · 사람확인 큐 · 능력요약. item_view(serializable dict)로 하네스가 재검증 가능.
   │  (LLM 금지) │  큐 품질신호(D57): 앵커 오검출 의심 건 문구 분기(판정 불변).
   └─────────────┘
```

## 4레이어 경계

- **fetch / cells** = 추출(extraction). 여기선 LLM 을 쓸 여지가 있었으나(태깅률이 낮았다면) 실측
  중앙 태깅률 89.7%로 **LLM 0 이 유효**했다. 셀 수확은 넉넉하게 — 못 읽은 건 못 읽었다고 기록(은폐 금지).
- **closure / crosscheck / report** = 판정과 그 렌더. **LLM 한 줄도 없다.** pre-commit [1] 훅이
  `anthropic|openai|messages.create|claude-` 문자열을 이 세 구역에서 커밋 차단한다. report 는 판정하지
  않지만(judge 결과만 옮김) 판정 인접이라 루프12에서 방어봉인에 추가했다 — LLM 으로 '요약·해석'을 끼우면
  인용 위조·서사 오염의 문이 되기 때문.

## 왜 LLM-0 인가

1. **주석 셀은 XBRL 로 태깅돼 있다.** `<TE ACODE ACONTEXT>` 에서 개념코드·기간(`CFY{y}eFY`=기말,
   `PFY{y-1}eFY`=기초, `CFY{y}dFY`=플로우)·멤버축 깊이를 결정론적으로 읽을 수 있다. LLM 의 해석이 필요 없다.
2. **오탐 비용이 치명적이다.** 이 도구는 사람에게 결론을 들이민다. LLM 을 판정에 끼우면 재현 불가능한
   환각·서사가 결론에 섞인다. 판정은 산술(등식)과 구조상수(개념코드)로만 — 그래야 근거를 100% 역추적한다.
3. **회사 무관성의 구조적 증명.** 주석을 제목("사채"·"유형자산")으로 찾지 않고 개념코드의 존재로 찾는다
   (no-keyword-heuristics). 계정명 문자열이 `src/*.py` 에 없다는 것 자체가 회사 무관성의 증거다(훅 [2] 강제).

> LLM 도입은 지금도 **미정**이다. 도입한다면 표 한 장 단위로만, 반복 실행 없이 — 그러나 현재 태깅률로는
> 필요가 없다. 이것이 이 도구가 'LLM 으로 후보를 넓히는 리콜 우선' 접근과 정반대인 지점이다.

## 왜 완독증명(closure)이 심장인가

"대응 공시가 식별되지 않는다"(부재)를 말하려면 먼저 "나는 그 표를 완독했다"를 증명해야 한다. 증명 수단은
단 하나 — **roll-forward 등식의 산술적 닫힘**.

- **수직(roll-forward)**: 기초 + Σ증가 − Σ감소 + Σ조정 = 기말. 잔차==0 이면 그 표의 모든 셀을 읽었다.
- **수평(Σ==총계)**: 명세표 개별 항목의 합이 총계와 같으면 그 목록을 다 읽었다. 두 물리형태 —
  **recon**(총계분해: max|명목|==Σ성분)과 **perbond**(개별합: Σ개별명목==총계, 멤버축 dim 분리·정본코드 정확일치, D48).
- **완독 유형이 발화 자격을 가른다(D43·D45)**: recon 은 잔액 분해만 증명 → '개별 발행 부재'는 못 낸다(유보).
  perbond(개별 열거 완독)라야 '당기 발행이 명세에 없다'를 낼 수 있다. **존재는 recon 무관, 부재는 perbond 만.**

잔차가 크면 "회사가 이상하다"가 아니라 "내가 못 읽었다"를 먼저 의심한다. 초기 잔차는 회사의 채점표가 아니라
우리 시스템의 채점표다. 이 규율이 코드로 강제된다 — 부재를 주장하는 함수는 `closure_proof` 를 인자로 받고,
`closed==False` 면 `판정 유보`만 반환할 수 있다.

## 검증 단위 = 주석이 아니라 '사실(Fact)'

주석A ↔ 주석B 비교는 코드로 못 짠다(주석 이름·개수가 회사마다 다르다). 중심은 하나의 사실이고, 그 사실은
여러 출처에 나타나야 한다.

```
사실: "당기 사채 신규 발행 X원"
  V1 현금흐름표 재무활동 — 사채 발행 유입 (ifrs-full_ProceedsFromBonds)
  V2 재무상태표 — 사채 잔액 (기초→기말)
  V3 차입금·사채 주석 이동표 — 발행 행
  V4 사채 명세표 — 발행일이 당기인 개별 사채
  V5 재무활동에서 생기는 부채의 변동 주석
```

"사채 주석을 찾아라"라고 하지 않는다. **"이 개념코드 셀을 가진 출처를 채워라"**라고 한다.

## 단일 엔진 (item-agnostic)

6항목(유형자산·차입금·리스·무형자산·충당부채·투자부동산)은 전부 같은 roll-forward 엔진을 탄다. 무형·충당·
투자부동산 3종은 루프10에서 **RULES 선언만으로** 편입됐다 — `src/closure`·`src/crosscheck` 소스에 새 item id·
개념족 토큰이 0(엔진 코드 수정 0). 이것이 엔진이 특정 항목에 맞춰진 게 아니라는 구조적 증명이다. 새 항목/축은
가설이 아니라 **다양 표본 실측 census**(harness/probe)로만 편입한다(codes-from-observation).
