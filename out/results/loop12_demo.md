# 데모 3케이스 — 도구가 어떻게 정직하게 판단하는가 (원문보기 첨부)

각 케이스는 캐시된 루프11 실측 데이터에서 골랐다(회사명·수치·인용 전부 실데이터). 오탐 0·유보를 성과로 과장하지 않는다 — **정직하게 판단한다는 것 자체**를 보인다.

## 1. 정상 — 다중출처 정합 (사채 발행)

**현대건설 / 사채명세** — 판정 **정상**. 수평 완독 perbond+recon(개별합·총계분해 모두 닫힘).
- 현금흐름표 사채발행 유입: `ifrs-full_ProceedsFromBonds` = **779,724,000,000원**
- 명세표 당기 발행 개별사채(원문보기): `YearOfIssueOfTitleOfDisclosureOfDetailsOnBondsTableOfItems` 발행일 2025-02-27 [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStateme…]
- 명세표 당기 발행 개별사채(원문보기): `YearOfIssueOfTitleOfDisclosureOfDetailsOnBondsTableOfItems` 발행일 2025-02-27 [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStateme…]
- → 현금흐름표의 당기 사채발행이 사채명세표의 당기 발행일 개별사채로 **확증**된다(존재 관측). 완독(Σ개별==총계) 됐고 개별 발행이 실재하므로 정상. 억지로 '부재'를 말하지 않는다.

## 2. 판정 유보 → 작업지시 (한 셀만 확인하면 닫힘)

**현대자동차 / lease** — 판정 **유보**(등식 미닫힘). 대상 주석: 12. 리스 및 운용리스자산 (연결).
- 기초 `ifrs-full_RightofuseAssets` [PFY2024eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,338,817,000,000** (원문 “1,338,817”, tr@[874806, 876500])
- 기말 `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,190,726,000,000** (원문 “1,190,726”, tr@[883878, 885564])
- 잔차 **145,422,000,000원** — 등식에 안 들어간 후보셀:
  - `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` = -145,422,000,000 (원문 “(145,422)”)
- → 이 후보셀이 어느 증감인지 원문에서 확인해 등식에 넣으면 잔차가 0 이 돼 판정된다. 도구는 지금은 **입을 다물고**(유보), 사람에게 '이 한 셀을 보라'는 작업지시로 넘긴다.

## 3. 오염 차단 — 혼재표는 억지로 닫지 않는다

**한국가스공사 / 사채명세** — 판정 **유보**. 개별 사채 line 196개를 수확했으나 수평 완독 실패(모드 없음).
- 통화·기간·카테고리가 한 표에 혼재돼 Σ개별==총계도, 총계분해(recon)도 **검증되지 않는다**.
- → line 을 많이 읽었어도 완독이 아니면 발화하지 않는다(가짜 닫힘 위조 차단). 억지로 판정하는 대신 판정 유보로 남긴다 — 이게 오탐 0 의 실제 작동 방식이다.
