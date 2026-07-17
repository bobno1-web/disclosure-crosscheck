# 사람 확인 큐 — 반자동 대사 작업지시서

'판정 유보' 중 **사람이 원문을 열면 판정 가능한** 건이다(존재 증거 있음). 각 항목은 무엇이 미태깅이라
유보인지·무엇을 확인하면 판정되는지·원문 어디를 볼지를 담는다. 이건 실패 목록이 아니라 작업 지시서다.

- 총 265건 · 사유 분포: 잔차_미완독 247, 이동표_미검출 10, 사채_개별대사불가 8

## 1. 삼성전자 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 853,126,000,000(0.3962%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 215,304,784,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **215,304,784,000,000** (원문 “215,304,784”, tr@[578481, 580772])

## 2. 삼성전자 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -20,605,000,000(0.3824%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,388,707,000,000** (원문 “5,388,707”, tr@[681801, 683614])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -50,186,000,000 (원문 “(50,186)”)

## 3. 삼성전자 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -468,847,000,000(1.5904%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 29,480,565,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **29,480,565,000,000** (원문 “29,480,565”, tr@[725606, 727518])

## 4. 삼성전자 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 172,873,000,000(1.6323%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **10,590,970,000,000** (원문 “10,590,970”, tr@[1004176, 1006049])

## 5. SK하이닉스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 7,860,972,000,000(31.7514%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_CarryingAmountAccumulatedDepreciationAmortisationAndImpairmentAndGrossCarryingAmountAxis_dart_ReportedAmountMember] = **24,757,848,000,000** (원문 “24,757,848”, tr@[2744654, 2745197])

## 6. SK하이닉스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -686,000,000(0.0294%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,336,457,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,336,457,000,000** (원문 “2,336,457”, tr@[1244228, 1245818])

## 7. SK하이닉스 / investment_property — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 188,000,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 188,000,000

## 8. 현대자동차 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -130,066,000,000(0.2668%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 48,749,832,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **48,749,832,000,000** (원문 “48,749,832”, tr@[532881, 534139])

## 9. 현대자동차 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 25,254,934,000,000(23.6247%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_dart_BondsIssuedMember] = **106,900,459,000,000** (원문 “106,900,459”, tr@[2499392, 2500837])

## 10. 현대자동차 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 145,422,000,000(12.2129%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,190,726,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,190,726,000,000** (원문 “1,190,726”, tr@[883878, 885564])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -145,422,000,000 (원문 “(145,422)”)

## 11. 현대자동차 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 156,115,000,000(1.6383%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_WarrantyProvisionMember] = **9,529,060,000,000** (원문 “9,529,060”, tr@[1423104, 1424326])

## 12. 현대자동차 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -28,515,000,000(17.2636%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 165,174,000,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **165,174,000,000** (원문 “165,174”, tr@[628168, 629377])

## 13. POSCO홀딩스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,558,556,000,000(12.1489%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = **21,060,043,000,000** (원문 “21,060,043”, tr@[4015389, 4017215])

## 14. POSCO홀딩스 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 36,010,000,000(2.3729%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,517,531,000,000** (원문 “1,517,531”, tr@[924747, 927239])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -36,010,000,000 (원문 “(36,010)”)

## 15. POSCO홀딩스 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -4,354,000,000(0.2574%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,691,625,124,364
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,691,625,000,000** (원문 “1,691,625”, tr@[671644, 672866])

## 16. LG화학 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -154,197,000,000(0.4462%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **34,558,218,000,000** (원문 “34,558,218”, tr@[3577557, 3579724])
  - 후보 셀: `entity00356361_DecreaseThroughAmortizationOfLiabilitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 154,197,000,000 (원문 “154,197”)

## 17. LG화학 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 88,273,000,000(8.4272%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,047,477,000,000** (원문 “1,047,477”, tr@[1762182, 1762892])

## 18. NAVER / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 4,429,434,000(0.1228%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 3,607,613,771,641
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **3,607,613,772,000** (원문 “3,607,613,772”, tr@[927513, 928779])

## 19. NAVER / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -267,694,503,000(5.7722%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **4,637,679,139,000** (원문 “4,637,679,139”, tr@[3076832, 3080546])

## 20. NAVER / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -793,524,076,000(86.0337%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 922,341,292,305
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **922,341,292,000** (원문 “922,341,292”, tr@[1033022, 1033432])

## 21. 현대모비스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 275,707,000,000(15.1611%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = **1,818,510,000,000** (원문 “1,818,510”, tr@[2021178, 2022683])

## 22. 현대모비스 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -6,342,000,000(0.8726%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 726,784,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **726,784,000,000** (원문 “726,784”, tr@[594800, 597619])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 6,342,000,000 (원문 “6,342”)

## 23. 현대모비스 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -273,452,000,000(15.8586%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_WarrantyProvisionMember] = **1,724,312,000,000** (원문 “1,724,312”, tr@[922294, 922786])

## 24. 한국전력공사 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 694,284,000,000(0.5298%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **131,051,441,000,000** (원문 “131,051,441”, tr@[10416246, 10419046])

## 25. 한국전력공사 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 31,350,000,000(1.1911%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,631,937,000,000** (원문 “2,631,937”, tr@[5872078, 5881117])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -31,350,000,000 (원문 “(31,350)”)

## 26. 대한항공 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 114,549,000,000(0.8786%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LeaseLiabilitiesMember] = **13,037,559,000,000** (원문 “13,037,559”, tr@[2987590, 2989773])

## 27. 롯데케미칼 / ppe — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,063,660,927,000(7.2928%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 14,585,075,825,700
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **14,585,075,826,000** (원문 “14,585,075,826”, tr@[955048, 957116])
  - 후보 셀: `entity00165413_IncreaseDecreaseDueToChangesInTheScopeOfConsolidationPlantAndEquipmentOfDisclosureOfDetailedInformationAboutPropertyPlantAndEquipmentLineItemsOfDisclosureOfPropertyPlantAndEquipmentTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -1,063,660,927,000 (원문 “(1,063,660,927)”)

## 28. 롯데케미칼 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 5개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 33,161,609,000(8.6214%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 384,642,170,430
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **384,642,170,000** (원문 “384,642,170”, tr@[1154051, 1155664])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -20,405,450,000 (원문 “(20,405,450)”)
  - 후보 셀: `entity00165413_ImpairmentLossRightOfUseOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -18,983,330,000 (원문 “(18,983,330)”)
  - 후보 셀: `entity00165413_IncreaseDecreaseThroughModificationRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 6,590,565,000 (원문 “6,590,565”)
  - 후보 셀: `entity00165413_IncreaseDecreaseDueToChangesInTheScopeOfConsolidationRightOfUseOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -2,508,493,000 (원문 “(2,508,493)”)
  - 후보 셀: `entity00165413_IncreaseDecreaseThroughTransfersRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 2,145,099,000 (원문 “2,145,099”)

## 29. 롯데케미칼 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 495,533,578,000(18.7334%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,645,192,066,056
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,645,192,066,000** (원문 “2,645,192,066”, tr@[1323871, 1325553])
  - 후보 셀: `entity00165413_ImpairmentLossesAndReversalsOfDisclosureOfReconciliationOfChangesInIntangibleAssetsAndGoodwillLineItemsOfDisclosureOfReconciliationOfChangesInIntangibleAssetsAndGoodwillTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -493,726,374,000 (원문 “(493,726,374)”)
  - 후보 셀: `entity00165413_IncreaseDecreaseDueToChangesInTheScopeOfConsolidationIntangibleAssetsAndGoodwillOfDisclosureOfReconciliationOfChangesInIntangibleAssetsAndGoodwillLineItemsOfDisclosureOfReconciliationOfChangesInIntangibleAssetsAndGoodwillTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -1,807,204,000 (원문 “(1,807,204)”)

## 30. 두산에너빌리티 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 127,013,000,000(2.1987%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 5,776,625,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,776,625,000,000** (원문 “5,776,625”, tr@[1976950, 1979543])

## 31. 두산에너빌리티 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 5,248,000,000(1.7176%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **305,537,000,000** (원문 “305,537”, tr@[2780389, 2782145])

## 32. 두산에너빌리티 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 121,000,000(0.0014%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 8,723,585,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **8,723,585,000,000** (원문 “8,723,585”, tr@[2143177, 2146696])

## 33. HMM / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 10,209,000,000(0.0886%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 11,522,793,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **11,522,793,000,000** (원문 “11,522,793”, tr@[763799, 767355])

## 34. HMM / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,051,804,000,000(19.8413%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 5,301,078,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,301,078,000,000** (원문 “5,301,078”, tr@[849009, 851338])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -333,187,000,000 (원문 “(333,187)”)

## 35. HMM / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 47,435,000,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 47,435,000,000

## 36. CJ제일제당 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 29,389,212,000(0.2380%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 12,348,602,058,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **12,348,602,058,000** (원문 “12,348,602,058”, tr@[1486755, 1488830])

## 37. CJ제일제당 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 386,812,148,000(17.6094%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,196,620,517,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,196,620,517,000** (원문 “2,196,620,517”, tr@[1726287, 1728942])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 1,604,117,000 (원문 “1,604,117”)

## 38. CJ제일제당 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 1,173,761,000가 기말 124,263,000의 944.5780%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **124,263,000** (원문 “124,263”, tr@[4369074, 4371700])
  - 후보 셀: `dart_IncreaseDecreaseInTotalContractCostsByChangesInAccountingEstimates` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -59,724,534,000 (원문 “(59,724,534)”)
  - 후보 셀: `dart_IncreaseDecreaseInTotalContractRevenueByChangesInAccountingEstimates` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -32,148,651,000 (원문 “(32,148,651)”)
  - 후보 셀: `dart_ImpactOnProfitOrLossForTheYearOfIncreaseDecreaseInTotalContractRevenueAndCostsByChangesInAccountingEstimates` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 25,166,681,000 (원문 “25,166,681”)
  - 후보 셀: `dart_ImpactOnProfitOrLossForTheSucceedingYearOfIncreaseDecreaseInTotalContractRevenueAndCostsByChangesInAccountingEstimates` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 2,409,202,000 (원문 “2,409,202”)

## 39. 현대건설 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -6,250,000,000(0.1580%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **3,956,919,000,000** (원문 “3,956,919”, tr@[5428861, 5430826])

## 40. 현대건설 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,078,000,000(0.9238%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 116,689,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **116,689,000,000** (원문 “116,689”, tr@[1281881, 1283084])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_CarryingAmountAccumulatedDepreciationAmortisationAndImpairmentAndGrossCarryingAmountAxis_dart_ReportedAmountMember] = -1,078,000,000 (원문 “(1,078)”)

## 41. 현대건설 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,000,000(0.0001%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 764,681,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **764,681,000,000** (원문 “764,681”, tr@[1204628, 1206327])

## 42. 현대건설 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 578,970,000,000(60.7876%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **952,447,000,000** (원문 “952,447”, tr@[1542954, 1544687])

## 43. 코웨이 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 193,777,191,000(18.8405%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_dart_BondsIssuedMember] = **1,028,515,254,000** (원문 “1,028,515,254”, tr@[2034171, 2035849])

## 44. 코웨이 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -4,859,179,000(4.1355%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **117,498,713,000** (원문 “117,498,713”, tr@[1621752, 1623122])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 2,778,721,000 (원문 “2,778,721”)

## 45. 오리온 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 4,824,225,000(0.2811%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,716,028,601,401
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,716,028,601,000** (원문 “1,716,028,601”, tr@[293983, 302438])

## 46. 오리온 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -2,333,000(0.0065%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **35,665,935,000** (원문 “35,665,935”, tr@[2292575, 2296328])

## 47. 오리온 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -10,810,625,000(11.1052%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 97,347,300,747
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **97,347,301,000** (원문 “97,347,301”, tr@[657235, 658579])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 470,882,000 (원문 “470,882”)

## 48. 오리온 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 잔차가 기말 잔액을 초과(|잔차|>|기말|)(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 1,432,814,000가 기말 971,381,000의 147.5028%이고 잔차가 기말 잔액을 초과(|잔차|>|기말|). 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_WarrantyProvisionMember] = **971,381,000** (원문 “971,381”, tr@[1124514, 1124997])

## 49. 한미약품 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 760,153,909,427
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **760,153,909,000** (원문 “760,153,909”, tr@[787761, 789420])

## 50. 한미약품 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -3,735,987,000(0.8604%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **434,211,479,000** (원문 “434,211,479”, tr@[2509551, 2511301])

## 51. 한미약품 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -382,656,000(1.4640%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 26,137,988,051
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **26,137,988,000** (원문 “26,137,988”, tr@[1335797, 1337018])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 382,657,000 (원문 “382,657”)

## 52. 고려아연 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -8,968,336,000(5.6508%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 158,709,176,172
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **158,709,176,000** (원문 “158,709,176”, tr@[1247643, 1249379])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 4,403,918,000 (원문 “4,403,918”)

## 53. 고려아연 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=1,600,000,000,000

## 54. 삼성전기 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 63,181,963,000(1.0155%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 6,221,642,021,592
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **6,221,642,022,000** (원문 “6,221,642,022”, tr@[507588, 508855])

## 55. 삼성전기 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -137,718,096,000(6.0477%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,277,209,814,000** (원문 “2,277,209,814”, tr@[1605213, 1607320])

## 56. 삼성전기 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 8,463,255,000(7.0796%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 119,543,508,336
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **119,543,508,000** (원문 “119,543,508”, tr@[678276, 679644])

## 57. 삼성전기 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 -2,290,765,000가 기말 6,040,251,000의 37.9250%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **6,040,251,000** (원문 “6,040,251”, tr@[932896, 933958])

## 58. 한화오션 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,000,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 5,273,172,770,567
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,273,173,000,000** (원문 “5,273,173”, tr@[867713, 870389])

## 59. 한화오션 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -11,863,000,000(0.2054%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,776,855,000,000** (원문 “5,776,855”, tr@[3079593, 3081703])

## 60. 한화오션 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -18,649,000,000(13.4968%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 138,173,292,676
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **138,173,000,000** (원문 “138,173”, tr@[941803, 944360])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 18,651,000,000 (원문 “18,651”)
  - 후보 셀: `entity00111704_DepreciationrightofuseassetsattributedtoordinarydevelopmentexpensesellinggeneraladministrativeexpensesOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_VehiclesMember] = 1,205,000,000 (원문 “1,205”)

## 61. 한화오션 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 6,841,000,000(1.8877%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 362,397,284,321
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **362,397,000,000** (원문 “362,397”, tr@[1025509, 1027785])
  - 후보 셀: `entity00111704_OrderBacklogOfDisclosureOfDetailedInformationAboutIntangibleAssetsLineItemsOfDisclosureOfIntangibleAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 8,498,000,000 (원문 “8,498”)
  - 후보 셀: `entity00111704_DevelopmentCostOfDisclosureOfDetailedInformationAboutIntangibleAssetsLineItemsOfDisclosureOfIntangibleAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 4,030,000,000 (원문 “4,030”)

## 62. 한화오션 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=280,895,916,800

## 63. 에코프로비엠 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,043,299,000(99.6780%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 3,053,128,690
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **3,053,129,000** (원문 “3,053,129”, tr@[758655, 760908])

## 64. 펄어비스 / borrowings — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 잔차가 기말 잔액을 초과(|잔차|>|기말|)(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 96,835,938,000가 기말 56,200,000,000의 172.3059%이고 잔차가 기말 잔액을 초과(|잔차|>|기말|). 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = **56,200,000,000** (원문 “56,200,000”, tr@[2200597, 2202690])
  - 후보 셀: `ifrs-full_IncreaseDecreaseInLiabilitiesArisingFromFinancingActivities` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = 45,000,000,000 (원문 “45,000,000”)

## 65. 펄어비스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 39,823,000(0.2506%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **15,892,387,000** (원문 “15,892,387”, tr@[1087868, 1089112])

## 66. 펄어비스 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 59,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 256,987,865,450
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **256,987,865,000** (원문 “256,987,865”, tr@[1171429, 1177314])

## 67. 스튜디오드래곤 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -16,599,319,000(72.8040%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_ShorttermBorrowingsMember] = **22,800,000,000** (원문 “22,800,000”, tr@[1287699, 1288644])

## 68. 스튜디오드래곤 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -322,119,000(17.7538%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,814,362,528
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,814,363,000** (원문 “1,814,363”, tr@[513991, 515344])

## 69. 스튜디오드래곤 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -11,984,000(1.7470%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_ProvisionForDecommissioningRestorationAndRehabilitationCostsMember] = **685,982,000** (원문 “685,982”, tr@[724379, 724881])

## 70. 클래시스 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -333,259,000(0.3809%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **87,499,601,000** (원문 “87,499,601”, tr@[1587899, 1590820])
  - 후보 셀: `entity01061327_IncreaseThrounghInterestExpenseOnPresentValueDiscountsLiabilitiesArisingFromFinancingActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 333,259,000 (원문 “333,259”)

## 71. 솔브레인 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 211,880,000(0.0369%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 574,932,545,746
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **574,932,546,000** (원문 “574,932,546”, tr@[692314, 695617])

## 72. 솔브레인 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 584,117,000(2.8978%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 20,157,081,846
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **20,157,082,000** (원문 “20,157,082”, tr@[954427, 955818])
  - 후보 셀: `entity01489648_AcquisitionsThroughBusinessCombinationsRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 8,794,043,000 (원문 “8,794,043”)

## 73. 솔브레인 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 123,534,282,310
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **123,534,282,000** (원문 “123,534,282”, tr@[873744, 875638])

## 74. 파라다이스 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,542,362,830,249
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,542,362,830,000** (원문 “2,542,362,830”, tr@[384135, 385399])

## 75. 파라다이스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 485,816,000(0.2998%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 162,038,991,427
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **162,038,991,000** (원문 “162,038,991”, tr@[477759, 479111])

## 76. 파라다이스 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -9,888,729,000(9.1855%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 107,656,326,551
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **107,656,327,000** (원문 “107,656,327”, tr@[311384, 312522])

## 77. 콜마비앤에이치 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 3개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 10,269,767,000(4.7659%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **215,482,597,000** (원문 “215,482,597”, tr@[1640783, 1643552])
  - 후보 셀: `dart_DecreaseDueToTerminationOrCancellationOfLeaseContractsLeaseLiabilities` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -10,524,758,000 (원문 “(10,524,758)”)
  - 후보 셀: `ifrs-full_InterestExpenseOnLeaseLiabilities` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 254,991,000 (원문 “254,991”)
  - 후보 셀: `entity01032404_ReclassificationLiabilitiesArisingFromFinancingActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 0 (원문 “0”)

## 78. 하나마이크론 / ppe — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,080,812,000(0.2029%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,025,551,104,472
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,025,551,104,000** (원문 “1,025,551,104”, tr@[741073, 743132])
  - 후보 셀: `ifrs-full_IncreaseDecreaseThroughTransfersAndOtherChangesPropertyPlantAndEquipment` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -2,080,812,000 (원문 “(2,080,812)”)

## 79. 하나마이크론 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -5,171,888,000(0.4798%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,078,005,904,000** (원문 “1,078,005,904”, tr@[2223055, 2225012])
  - 후보 셀: `entity00445054_IncreaseDecreaseThroughNonCashTransactionsDueToUnwindlingOfDiscountOnProvisionsLiabilitiesArisingFromFinancingActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 5,171,888,000 (원문 “5,171,888”)

## 80. 하나마이크론 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 125,838,000(2.5316%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 4,970,721,853
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **4,970,722,000** (원문 “4,970,722”, tr@[992920, 993328])

## 81. 하나마이크론 / investment_property — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 -2,433,090,000가 기말 216,132,965,000의 1.1257%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 재무상태표 잔액(존재 증거): 216,225,108,309
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_MeasurementAxis_ifrs-full_AtFairValueMember] = **216,132,965,000** (원문 “216,132,965”, tr@[2709852, 2716092])

## 82. 원익IPS / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 322,582,791,922
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **322,582,792,000** (원문 “322,582,792”, tr@[467552, 469209])

## 83. 원익IPS / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -445,961,000(17.4077%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,561,863,849
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,561,864,000** (원문 “2,561,864”, tr@[1937892, 1938941])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 445,961,000 (원문 “445,961”)

## 84. 원익IPS / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 27,679,385,978 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 27,679,385,978

## 85. 한화솔루션 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 485,316,000,000(4.3402%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 11,181,814,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **11,181,814,000,000** (원문 “11,181,814”, tr@[1237226, 1239403])

## 86. 한화솔루션 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 8,217,000,000(2.6324%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 312,146,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **312,146,000,000** (원문 “312,146”, tr@[1556317, 1558910])

## 87. 한화솔루션 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 7,675,000,000(0.4157%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,846,420,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,846,420,000,000** (원문 “1,846,420”, tr@[1395126, 1396400])

## 88. 한화솔루션 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 26,630,000,000(16.4071%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 162,308,000,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **162,308,000,000** (원문 “162,308”, tr@[1180850, 1182180])

## 89. 롯데지주 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 37,378,000,000(0.4477%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 8,348,886,080,784
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **8,348,886,000,000** (원문 “8,348,886”, tr@[975244, 999526])

## 90. 롯데지주 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -211,270,000,000(2.2209%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **9,512,723,000,000** (원문 “9,512,723”, tr@[2344852, 2347182])

## 91. 롯데지주 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 28,526,000,000(3.6597%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 779,471,100,655
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **779,471,000,000** (원문 “779,471”, tr@[2351187, 2353140])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_RightofuseAssetsMember] = -22,971,000,000 (원문 “(22,971)”)

## 92. 롯데지주 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 24,612,000,000(76.3921%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_dart_ClassesOfCurrentAndNoncurrentValuesUsedForChangesInAssetAndLiabilityAxis_dart_AssetAndLiabilityClassifiedAsCurrentMember] = **32,218,000,000** (원문 “32,218”, tr@[1512407, 1518157])

## 93. 롯데지주 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=1,156,802,478,105

## 94. 대상 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -22,538,000,000(21.9786%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 102,545,409,973
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_RightofuseAssetsMember] = **102,545,000,000** (원문 “102,545”, tr@[2335039, 2336433])

## 95. 대상 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -18,550,000,000(11.3746%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 163,082,006,610
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **163,082,000,000** (원문 “163,082”, tr@[1124103, 1125864])
  - 후보 셀: `ifrs-full_IncreaseDecreaseInIntangibleAssetsAndGoodwill` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 18,550,000,000 (원문 “18,550”)

## 96. 현대백화점 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 106,711,816,000(1.7832%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 5,984,317,918,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,984,317,918,000** (원문 “5,984,317,918”, tr@[952827, 953274])

## 97. 현대백화점 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -172,377,840,000(6.7537%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,552,340,576,000** (원문 “2,552,340,576”, tr@[2646618, 2650262])

## 98. 현대백화점 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 143,776,576,000(21.3048%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 674,854,272,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **674,854,272,000** (원문 “674,854,272”, tr@[1340509, 1341201])

## 99. LS / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -9,450,000,000(0.1628%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_ShorttermBorrowingsMember] = **5,804,770,000,000** (원문 “5,804,770”, tr@[2484758, 2486390])

## 100. LS / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 5,092,000,000(2.9636%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 171,817,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **171,817,000,000** (원문 “171,817”, tr@[2857186, 2858784])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -543,000,000 (원문 “(543)”)

## 101. LS / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -2,266,000,000(0.2350%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 964,240,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **964,240,000,000** (원문 “964,240”, tr@[873352, 875416])

## 102. SK네트웍스 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 131,595,000,000(12.7122%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,035,186,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,035,186,000,000** (원문 “1,035,186”, tr@[902748, 904010])

## 103. SK네트웍스 / borrowings — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 잔차가 기말 잔액을 초과(|잔차|>|기말|)(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 1,178,829,000,000가 기말 967,265,000,000의 121.8724%이고 잔차가 기말 잔액을 초과(|잔차|>|기말|). 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_dart_BondsIssuedMember] = **967,265,000,000** (원문 “967,265”, tr@[3260968, 3263145])

## 104. SK네트웍스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 7,472,000,000(5.6062%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 133,280,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **133,280,000,000** (원문 “133,280”, tr@[1230270, 1231473])

## 105. SK네트웍스 / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 640,151,000,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 640,151,000,000

## 106. SK네트웍스 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 137,000,000(0.6375%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **21,489,000,000** (원문 “21,489”, tr@[1828552, 1829991])

## 107. SK네트웍스 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -80,541,000,000(62.6729%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 128,510,000,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **128,510,000,000** (원문 “128,510”, tr@[1182629, 1183846])

## 108. CJ대한통운 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 6,463,632,000(0.3876%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,667,516,114,271
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,667,516,114,000** (원문 “1,667,516,114”, tr@[857285, 859667])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -233,667,000 (원문 “(233,667)”)

## 109. CJ대한통운 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 4,338,442,000(14.4022%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_LegalProceedingsProvisionMember] = **30,123,562,000** (원문 “30,123,562”, tr@[1278698, 1279833])

## 110. 두산 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 127,013,000,000(1.7865%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 7,109,517,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **7,109,517,000,000** (원문 “7,109,517”, tr@[1297506, 1299753])

## 111. 두산 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 5,330,000,000(0.9893%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **538,791,000,000** (원문 “538,791”, tr@[1401463, 1403319])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -13,839,000,000 (원문 “(13,839)”)

## 112. 두산 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -360,004,000,000(51.1740%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **703,490,000,000** (원문 “703,490”, tr@[2447612, 2449766])

## 113. 세아베스틸지주 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,090,365,703(0.0327%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 3,336,066,938,418
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **3,336,066,938,418** (원문 “3,336,066,938,418”, tr@[284702, 285152])

## 114. 세아베스틸지주 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,400,455,686(8.9552%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 37,971,774,965
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **37,971,774,965** (원문 “37,971,774,965”, tr@[450798, 451254])

## 115. 한온시스템 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -18,163,295,000(3.0060%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 604,232,334,040
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **604,232,334,000** (원문 “604,232,334”, tr@[1100939, 1103579])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 12,103,765,000 (원문 “12,103,765”)

## 116. 한온시스템 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -874,969,000(0.9583%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_WarrantyProvisionMember] = **91,308,508,000** (원문 “91,308,508”, tr@[1278512, 1279336])

## 117. 롯데쇼핑 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 329,772,391,000(1.3704%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 24,063,480,735,799
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **24,063,480,736,000** (원문 “24,063,480,736”, tr@[742871, 767164])

## 118. 롯데쇼핑 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -127,244,858,000(4.4965%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,829,878,425,844
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,829,878,426,000** (원문 “2,829,878,426”, tr@[4146469, 4148135])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_CarryingAmountAccumulatedDepreciationAmortisationAndImpairmentAndGrossCarryingAmountAxis_dart_ReportedAmountMember] = 202,981,401,000 (원문 “202,981,401”)

## 119. 롯데쇼핑 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 -37,815,357,000가 기말 207,090,331,000의 18.2603%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **207,090,331,000** (원문 “207,090,331”, tr@[1764249, 1767997])

## 120. 이마트 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 60,902,000,000(0.6362%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 9,572,472,875,701
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **9,572,473,000,000** (원문 “9,572,473”, tr@[1180099, 1182051])

## 121. 이마트 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 153,498,000,000(1.2253%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **12,527,367,000,000** (원문 “12,527,367”, tr@[3890404, 3892557])

## 122. 이마트 / lease — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 2,912,447,967,378 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 2,912,447,967,378

## 123. 이마트 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,000,000(0.0001%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 3,936,735,408,229
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **3,936,735,000,000** (원문 “3,936,735”, tr@[1433795, 1435423])

## 124. 이마트 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 315,313,000,000(20.9478%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,505,233,507,796
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,505,234,000,000** (원문 “1,505,234”, tr@[1270154, 1272302])

## 125. 신세계 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -34,046,000,000(0.6031%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,645,380,000,000** (원문 “5,645,380”, tr@[3253555, 3256196])

## 126. 신세계 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 147,763,000,000(12.4968%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,182,402,137,080
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,182,402,000,000** (원문 “1,182,402”, tr@[905444, 906794])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 69,000,000 (원문 “69”)

## 127. 신세계 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,000,000(0.0001%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 908,293,606,263
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **908,294,000,000** (원문 “908,294”, tr@[858782, 859992])

## 128. GS건설 / ppe — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 59,289,000,000(3.6464%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,625,949,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,625,949,000,000** (원문 “1,625,949”, tr@[3041121, 3058606])
  - 후보 셀: `dart_WritedownsOfPropertyPlantAndEquipment` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -59,289,000,000 (원문 “(59,289)”)

## 129. GS건설 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -110,377,000,000(1.6190%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **6,817,530,000,000** (원문 “6,817,530”, tr@[6318987, 6326097])

## 130. GS건설 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -15,603,000,000(6.5142%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 239,522,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **239,522,000,000** (원문 “239,522”, tr@[3490563, 3491404])

## 131. GS건설 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 30,694,000,000(2.5776%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,190,807,000,000** (원문 “1,190,807”, tr@[3192277, 3206342])
  - 후보 셀: `ifrs-full_AmortisationExpense` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -30,694,000,000 (원문 “(30,694)”)

## 132. GS건설 / investment_property — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -6,856,000,000(0.4396%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,559,553,000,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,559,553,000,000** (원문 “1,559,553”, tr@[3407436, 3413042])
  - 후보 셀: `entity00120030_ExchangeDifferencesOfDisclosureOfChangesInInvestmentPropertyLineItemsOfDisclosureOfChangesInInvestmentPropertyTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 6,856,000,000 (원문 “6,856”)

## 133. 대우건설 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -2,829,000,000(1.9286%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 146,688,738,054
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **146,689,000,000** (원문 “146,689”, tr@[2261129, 2262219])

## 134. 대우건설 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,773,000,000(2.7503%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 64,464,776,956
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **64,465,000,000** (원문 “64,465”, tr@[2147607, 2149508])

## 135. 대우건설 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 167,912,000,000(20.6367%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **813,658,000,000** (원문 “813,658”, tr@[3180802, 3182311])

## 136. 대우건설 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 122,570,000,000(72.3280%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 169,464,438,397
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **169,464,000,000** (원문 “169,464”, tr@[2205799, 2207250])

## 137. DL이앤씨 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 27,000,000(0.0357%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 75,642,931,200
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **75,643,000,000** (원문 “75,643”, tr@[1391569, 1397154])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -27,000,000 (원문 “(27)”)

## 138. DL이앤씨 / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 20,844,510,250 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 20,844,510,250

## 139. DL이앤씨 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,000,000(0.0002%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 546,701,929,717
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **546,702,000,000** (원문 “546,702”, tr@[1556420, 1563557])

## 140. IPARK현대산업개발 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -260,184,000,000(31.0009%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 839,278,392,972
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **839,278,000,000** (원문 “839,278”, tr@[755456, 756706])

## 141. IPARK현대산업개발 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -181,879,000,000(7.0537%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,578,484,000,000** (원문 “2,578,484”, tr@[1878998, 1883959])

## 142. IPARK현대산업개발 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,342,000,000(5.0548%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 66,116,459,752
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **66,116,000,000** (원문 “66,116”, tr@[1123449, 1128063])

## 143. IPARK현대산업개발 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -137,416,000,000(26.3082%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **522,332,000,000** (원문 “522,332”, tr@[1318640, 1320376])

## 144. IPARK현대산업개발 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=150,319,776,800

## 145. 한화 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 27,574,000,000(0.0744%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 37,085,264,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **37,085,264,000,000** (원문 “37,085,264”, tr@[2584962, 2587023])

## 146. 한화 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -130,052,000,000(8.6850%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,497,434,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,497,434,000,000** (원문 “1,497,434”, tr@[3546891, 3550228])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 130,052,000,000 (원문 “130,052”)

## 147. 한화 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,915,000,000(0.0167%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 11,444,585,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **11,444,585,000,000** (원문 “11,444,585”, tr@[3153676, 3155747])

## 148. CJ / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 9,142,021,000(0.0616%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 14,831,117,702,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **14,831,117,702,000** (원문 “14,831,117,702”, tr@[1396989, 1399065])

## 149. CJ / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 660,349,868,000(3.5672%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **18,511,676,690,000** (원문 “18,511,676,690”, tr@[2771850, 2773426])

## 150. CJ / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 412,761,240,000(9.8473%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 4,191,612,875,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **4,191,612,875,000** (원문 “4,191,612,875”, tr@[1553775, 1554188])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_CarryingAmountAccumulatedDepreciationAmortisationAndImpairmentAndGrossCarryingAmountAxis_dart_ReportedAmountMember] = 14,403,033,000 (원문 “14,403,033”)

## 151. CJ / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -3,995,283,000(0.0508%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 7,861,951,557,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **7,861,951,557,000** (원문 “7,861,951,557”, tr@[1627525, 1647015])

## 152. CJ / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 286,957,000(0.0463%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **620,376,742,000** (원문 “620,376,742”, tr@[2355874, 2357406])

## 153. CJ / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 714,468,000(0.1151%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 620,839,090,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **620,839,090,000** (원문 “620,839,090”, tr@[1863779, 1864203])

## 154. GS / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -102,241,000,000(1.2132%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_dart_BorrowingsMember] = **8,427,524,000,000** (원문 “8,427,524”, tr@[3371566, 3372129])

## 155. GS / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 7,711,000,000(0.3571%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,159,083,000,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,159,083,000,000** (원문 “2,159,083”, tr@[811157, 812528])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 4,589,000,000 (원문 “4,589”)

## 156. GS / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 10,910,000,000(0.5650%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,931,070,000,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,931,070,000,000** (원문 “1,931,070”, tr@[1033065, 1034681])

## 157. GS / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 8,133,000,000(2.9084%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **279,635,000,000** (원문 “279,635”, tr@[1693813, 1695252])

## 158. AK홀딩스 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -326,112,749,000(13.6071%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,396,630,185,210
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,396,630,185,000** (원문 “2,396,630,185”, tr@[763168, 765708])

## 159. AK홀딩스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -82,245,939,000(4.7883%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_ShorttermBorrowingsMember] = **1,717,644,214,000** (원문 “1,717,644,214”, tr@[1941145, 1942619])

## 160. AK홀딩스 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 107,439,881,000(9.2271%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,164,392,008,893
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,164,392,009,000** (원문 “1,164,392,009”, tr@[1042671, 1045074])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -100,172,114,000 (원문 “(100,172,114)”)

## 161. AK홀딩스 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,959,254,000(1.5911%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 185,988,680,720
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **185,988,681,000** (원문 “185,988,681”, tr@[939792, 942508])

## 162. AK홀딩스 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,513,914,000(0.6623%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **379,549,242,000** (원문 “379,549,242”, tr@[1337719, 1339283])

## 163. 코오롱 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -353,518,448,000(23.1911%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,524,370,362,341
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,524,370,362,000** (원문 “1,524,370,362”, tr@[1853105, 1855161])

## 164. 코오롱 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 67,907,766,000(2.5854%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,626,604,218,000** (원문 “2,626,604,218”, tr@[6424909, 6428910])

## 165. 코오롱 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,729,704,000(1.9771%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 188,641,041,413
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **188,641,041,000** (원문 “188,641,041”, tr@[2049853, 2052983])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 9,347,713,000 (원문 “9,347,713”)

## 166. 코오롱 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -78,270,000(0.0064%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,213,741,152,000** (원문 “1,213,741,152”, tr@[2277429, 2281954])

## 167. 코오롱 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 54,066,263,000(37.5838%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **143,855,109,000** (원문 “143,855,109”, tr@[3257486, 3259845])

## 168. 코오롱인더 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 51,545,016,000(1.7558%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,935,619,933,511
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,935,619,934,000** (원문 “2,935,619,934”, tr@[1150238, 1152739])

## 169. 코오롱인더 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -113,661,291,000(9.4636%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_ShorttermBorrowingsMember] = **1,201,039,055,000** (원문 “1,201,039,055”, tr@[3027983, 3030146])

## 170. 코오롱인더 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,774,079,000(2.6668%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **104,020,932,000** (원문 “104,020,932”, tr@[2804140, 2805354])

## 171. 코오롱인더 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 221,370,000(0.1774%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 124,789,352,458
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **124,789,352,000** (원문 “124,789,352”, tr@[1427884, 1429554])

## 172. 코오롱인더 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,729,983,000(34.3637%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,034,332,000** (원문 “5,034,332”, tr@[1793827, 1795636])

## 173. 금호석유화학 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -37,247,000,000(6.2889%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = **592,263,000,000** (원문 “592,263”, tr@[2161748, 2164843])
  - 후보 셀: `ifrs-full_IncreaseDecreaseThroughChangesInFairValuesLiabilitiesArisingFromFinancingActivities` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_ShorttermBorrowingsMember] = 0 (원문 “0”)

## 174. 금호석유화학 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 3개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -71,120,000,000(51.5867%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 137,865,093,948
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **137,865,000,000** (원문 “137,865”, tr@[377072, 379434])
  - 후보 셀: `entity00106368_IncreaseDecreaseThroughChangesInLeaseContractsRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 72,263,000,000 (원문 “72,263”)
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -1,531,000,000 (원문 “(1,531)”)
  - 후보 셀: `entity00106368_AcquisitionsThroughBusinessCombinationsRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 388,000,000 (원문 “388”)

## 175. 금호석유화학 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 631,000,000(28.9715%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_ProvisionForDecommissioningRestorationAndRehabilitationCostsMember] = **2,178,000,000** (원문 “2,178”, tr@[1149531, 1151163])

## 176. 대한유화 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -16,298,369,000(2.0208%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,665,368,974,545
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfPropertyPlantAndEquipmentAxis_ifrs-full_MachineryMember] = **806,536,693,000** (원문 “806,536,693”, tr@[608163, 625717])

## 177. 대한유화 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -6,176,100,000(1.9912%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **310,162,281,000** (원문 “310,162,281”, tr@[1771917, 1774480])

## 178. 대한유화 / lease — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 -4,807,523,000가 기말 24,966,116,000의 19.2562%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 재무상태표 잔액(존재 증거): 25,572,438,267
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_SegmentConsolidationItemsAxis_entity00260383_PetrochemicalProductsMemberOfEntitysTotalForSegmentConsolidationItemsMemberOfDisclosureOfOperatingSegmentsTableOfMember] = **24,966,116,000** (원문 “24,966,116”, tr@[1939052, 1942476])

## 179. 대한유화 / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 97,494,418,871 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 97,494,418,871

## 180. 대한유화 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -339,000(0.0022%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 15,457,684,519
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_LandMember] = **15,457,003,000** (원문 “15,457,003”, tr@[927187, 931249])

## 181. 티케이지휴켐스 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -3,628,616,000(0.9205%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 394,181,181,243
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **394,181,181,000** (원문 “394,181,181”, tr@[438465, 449767])

## 182. 티케이지휴켐스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -42,407,062,000(47.0728%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **90,088,188,000** (원문 “90,088,188”, tr@[2924665, 2928208])

## 183. 티케이지휴켐스 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -633,703,000(21.6610%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 2,925,542,416
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,925,542,000** (원문 “2,925,542”, tr@[880531, 885931])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 125,446,000 (원문 “125,446”)

## 184. SKC / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,498,539,000(2.6304%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 94,987,662,559
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **94,987,663,000** (원문 “94,987,663”, tr@[1566076, 1568059])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -2,498,539,000 (원문 “(2,498,539)”)

## 185. OCI홀딩스 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 200,348,988,000(7.5514%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,653,121,735,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,653,121,735,000** (원문 “2,653,121,735”, tr@[1560250, 1562407])

## 186. OCI홀딩스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,761,761,000(7.0026%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **53,719,568,000** (원문 “53,719,568”, tr@[4012426, 4014015])

## 187. OCI홀딩스 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 41,188,899,000(25.1741%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 163,616,374,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **163,616,374,000** (원문 “163,616,374”, tr@[1787040, 1788703])

## 188. OCI홀딩스 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -24,589,860,000(30.5414%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 38,896,281,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_MeasurementAxis_ifrs-full_AtFairValueMember] = **80,513,085,000** (원문 “80,513,085”, tr@[2042906, 2045410])

## 189. 케이씨씨 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -237,630,040,000(5.4956%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 4,324,028,830,664
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_PropertyPlantAndEquipmentMember] = **4,324,028,831,000** (원문 “4,324,028,831”, tr@[575779, 586387])

## 190. 케이씨씨 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 7개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 156,735,223,000(2.9811%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,257,618,210,000** (원문 “5,257,618,210”, tr@[3398142, 3402314])
  - 후보 셀: `entity00105271_DecreaseOfIncreaseDecreaseThroughFinancingCashFlowsLiabilitiesArisingFromFinancingActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -6,650,342,664,000 (원문 “(6,650,342,664)”)
  - 후보 셀: `entity00105271_IncreaseOfIncreaseDecreaseThroughFinancingCashFlowsLiabilitiesArisingFromFinancingActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 6,238,135,528,000 (원문 “6,238,135,528”)
  - 후보 셀: `entity00105271_InterestexpensesIncludingBorrowingCostsCapitalisedOfOtherAdjustmentsForNonCashItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 342,205,699,000 (원문 “342,205,699”)
  - 후보 셀: `ifrs-full_OtherAdjustmentsForWhichCashEffectsAreInvestingOrFinancingCashFlow` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -131,579,073,000 (원문 “(131,579,073)”)
  - 후보 셀: `entity00105271_DividendsDeclaredOfOtherAdjustmentsForNonCashItemsOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 73,541,710,000 (원문 “73,541,710”)
  - 후보 셀: `ifrs-full_GainsLossesOnExchangeDifferencesOnTranslationRecognisedInProfitOrLoss` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -28,696,423,000 (원문 “(28,696,423)”)

## 191. 케이씨씨 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -73,873,977,000(25.5833%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 288,758,339,995
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_PropertyPlantAndEquipmentByOperatingLeaseStatusAxis_ifrs-full_RightofuseAssetsMember] = **288,758,340,000** (원문 “288,758,340”, tr@[3164709, 3172555])

## 192. 케이씨씨 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 42,604,190,000(3.6490%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_IntangibleAssetsAndGoodwillMember] = **1,167,570,732,000** (원문 “1,167,570,732”, tr@[873330, 880172])

## 193. 케이씨씨 / investment_property — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 8,908,809,000가 기말 1,030,191,653,000의 0.8648%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 재무상태표 잔액(존재 증거): 1,030,191,653,046
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,030,191,653,000** (원문 “1,030,191,653”, tr@[3082965, 3084189])
  - 후보 셀: `ifrs-full_Revenue` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 6,483,819,486,000 (원문 “6,483,819,486”)

## 194. 케이씨씨 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=2,229,651,759,388

## 195. 한일시멘트 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -8,853,190,000(0.6069%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,458,819,341,700
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,458,819,342,000** (원문 “1,458,819,342”, tr@[596363, 598420])

## 196. 한일시멘트 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 13,795,822,000(34.6903%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 39,768,544,044
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **39,768,544,000** (원문 “39,768,544”, tr@[844965, 846727])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_CarryingAmountAccumulatedDepreciationAmortisationAndImpairmentAndGrossCarryingAmountAxis_dart_ReportedAmountMember] = 18,734,000 (원문 “18,734”)

## 197. 한일시멘트 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -2,389,265,000(6.7768%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 35,256,628,247
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **35,256,628,000** (원문 “35,256,628”, tr@[798854, 802945])

## 198. 롯데칠성음료 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -39,339,000,000(3.1259%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_dart_BondsIssuedMember] = **1,258,479,000,000** (원문 “1,258,479”, tr@[3282967, 3284643])

## 199. 롯데칠성음료 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -16,974,000,000(11.3104%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 150,074,233,178
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **150,074,000,000** (원문 “150,074”, tr@[1190750, 1192201])

## 200. 롯데칠성음료 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -46,340,000,000(33.0062%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 140,397,945,078
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **140,398,000,000** (원문 “140,398”, tr@[1247995, 1249038])

## 201. 하이트진로 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -4,349,463,550(0.4101%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,060,503,085,675** (원문 “1,060,503,085,675”, tr@[1753005, 1755450])
  - 후보 셀: `entity00150244_AmortisationIncreaseDecreaseInLiabilitiesArisingFromFinancialActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsBy2023712152858165OfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 4,349,463,550 (원문 “4,349,463,550”)
  - 후보 셀: `entity00150244_ChangesFromLiquidityTransferIncreaseDecreaseInLiabilitiesArisingFromFinancialActivitiesOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesLineItemsBy2023712152922866OfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 0 (원문 “0”)

## 202. 하이트진로 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -485,363,297(0.7283%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 66,641,997,116
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **66,641,997,116** (원문 “66,641,997,116”, tr@[1111681, 1112934])

## 203. 하이트진로 / intangible — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 잔차가 기말 잔액을 초과(|잔차|>|기말|)(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 66,004,764,580가 기말 33,603,266,387의 196.4237%이고 잔차가 기말 잔액을 초과(|잔차|>|기말|). 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 재무상태표 잔액(존재 증거): 33,603,266,387
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **33,603,266,387** (원문 “33,603,266,387”, tr@[955535, 956826])

## 204. 하이트진로 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 5,123,070,213(10.2634%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 49,915,839,646
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **49,915,839,646** (원문 “49,915,839,646”, tr@[580003, 581254])

## 205. 팬오션 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -962,000,000(0.0111%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 8,652,710,000,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **8,652,710,000,000** (원문 “8,652,710”, tr@[764608, 769297])

## 206. 팬오션 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -555,815,000,000(13.4337%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_LiabilitiesArisingFromFinancingActivitiesAxis_ifrs-full_LongtermBorrowingsMember] = **4,137,465,000,000** (원문 “4,137,465”, tr@[1791159, 1792473])

## 207. 팬오션 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 20,126,000,000(8.2874%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **242,851,000,000** (원문 “242,851”, tr@[2225832, 2227886])

## 208. 한국가스공사 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 34,070,000,000(2.9438%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,157,336,000,000** (원문 “1,157,336”, tr@[2846596, 2848201])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -34,070,000,000 (원문 “(34,070)”)

## 209. E1 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 26,157,489,000(1.6203%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,614,370,269,585
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,614,370,270,000** (원문 “1,614,370,270”, tr@[1166158, 1167820])

## 210. E1 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 537,441,783,000(7.2356%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **7,427,715,008,000** (원문 “7,427,715,008”, tr@[4821638, 4825701])

## 211. E1 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,459,840,000(0.5259%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 277,580,055,012
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **277,580,055,000** (원문 “277,580,055”, tr@[1641065, 1642677])
  - 후보 셀: `entity00165583_EffectsOfBusinessOfCombinationOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -1,853,403,000 (원문 “(1,853,403)”)
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 393,562,000 (원문 “393,562”)

## 212. E1 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 3개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -3,000(0.0000%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 351,016,467,621
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **351,016,468,000** (원문 “351,016,468”, tr@[1469259, 1470932])
  - 후보 셀: `ifrs-full_PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfIntangibleAssetsAndGoodwillAxis_ifrs-full_OtherIntangibleAssetsMember] = 7,960,335,000 (원문 “7,960,335”)
  - 후보 셀: `ifrs-full_IncreaseDecreaseThroughTransfersAndOtherChangesIntangibleAssetsOtherThanGoodwill` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfIntangibleAssetsAndGoodwillAxis_ifrs-full_OtherIntangibleAssetsMember] = 740,439,000 (원문 “740,439”)
  - 후보 셀: `ifrs-full_ImpairmentLossRecognisedInProfitOrLossIntangibleAssetsOtherThanGoodwill` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfIntangibleAssetsAndGoodwillAxis_ifrs-full_OtherIntangibleAssetsMember] = -118,482,000 (원문 “(118,482)”)

## 213. E1 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 27,537,000(0.1982%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **13,894,381,000** (원문 “13,894,381”, tr@[2618527, 2618950])

## 214. 삼천리 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -2,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,241,779,645,731
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,241,779,646,000** (원문 “2,241,779,646”, tr@[580772, 582714])

## 215. 삼천리 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,440,681,000(0.1474%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **977,383,870,000** (원문 “977,383,870”, tr@[2537557, 2541516])

## 216. 삼천리 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -8,293,767,000(6.1126%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 135,683,950,906
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **135,683,951,000** (원문 “135,683,951”, tr@[728207, 730034])

## 217. 삼천리 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -711,136,000(2.8278%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 25,148,097,233
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **25,148,097,000** (원문 “25,148,097”, tr@[867970, 869755])

## 218. 삼천리 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -3,509,973,000(3.0533%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 114,958,067,351
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **114,958,067,000** (원문 “114,958,067”, tr@[820176, 821441])

## 219. 현대로템 / borrowings — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 잔차가 기말 잔액을 초과(|잔차|>|기말|)(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 221,833,308,000가 기말 132,428,677,000의 167.5115%이고 잔차가 기말 잔액을 초과(|잔차|>|기말|). 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **132,428,677,000** (원문 “132,428,677”, tr@[1917774, 1919361])

## 220. 현대로템 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 4,029,242,000(18.2289%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 22,103,639,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **22,103,639,000** (원문 “22,103,639”, tr@[454518, 455671])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -4,060,630,000 (원문 “(4,060,630)”)

## 221. 현대로템 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -27,192,086,000(10.5356%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfLiabilitiesAxis_entity00302926_ProvisionsOtherThanConstructionLossProvisionsMemberOfLiabilitiesMemberOfAdjustmentForChangesInProvisionsTableOfMember] = **258,097,049,000** (원문 “258,097,049”, tr@[750756, 753023])

## 222. 현대로템 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 9,974,553,000(62.9136%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 29,129,484,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfAssetsAxis_ifrs-full_BuildingsMember] = **15,854,362,000** (원문 “15,854,362”, tr@[412347, 414020])

## 223. 두산밥캣 / ppe — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 1,247,092,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 1,247,092,000

## 224. 두산밥캣 / intangible — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 3,997,029,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 3,997,029,000

## 225. 두산밥캣 / investment_property — 이동표_미검출
- 왜 유보: 주석에서 이 항목의 기초·기말 이동표 합계셀 미검출(표 없음/미태깅)
- 확인 지시: 재무상태표엔 잔액 76,728,000 실재하나 주석 이동표 합계셀을 못 잡음. 원문 주석에 이 항목 이동표가 있는지·태깅됐는지 확인.
- 재무상태표 잔액(존재 증거): 76,728,000

## 226. 태영건설 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 37,446,456,000(39.0839%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 95,810,533,370
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **95,810,533,000** (원문 “95,810,533”, tr@[922913, 946589])

## 227. 태영건설 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,730,720,000(15.9517%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **10,849,777,000** (원문 “10,849,777”, tr@[1094715, 1100292])

## 228. 태영건설 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 121,509,175,000가 기말 804,624,681,000의 15.1013%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **804,624,681,000** (원문 “804,624,681”, tr@[1785761, 1789194])

## 229. 금호타이어 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 143,992,000,000(5.6049%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 2,569,035,829,529
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **2,569,036,000,000** (원문 “2,569,036”, tr@[266311, 267574])

## 230. 금호타이어 / borrowings — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -151,809,000,000(8.1034%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,873,404,000,000** (원문 “1,873,404”, tr@[1158301, 1161494])
  - 후보 셀: `entity00481454_IncreaseDecreaseThroughTransferLiabilitiesArisingFromFinancingActivitiesOfChangesInLiabilitiesArisingFromFinancingActivitiesAbstractOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 142,644,000,000 (원문 “142,644”)
  - 후보 셀: `entity00481454_IncreaseDecreaseThroughAmortisationLiabilitiesArisingFromFinancingActivitiesOfChangesInLiabilitiesArisingFromFinancingActivitiesAbstractOfDisclosureOfReconciliationOfLiabilitiesArisingFromFinancingActivitiesTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 9,165,000,000 (원문 “9,165”)

## 231. 금호타이어 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,919,000,000(1.3056%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 146,979,070,758
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **146,979,000,000** (원문 “146,979”, tr@[361273, 361679])

## 232. 아시아나항공 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 209,995,144,000(3.7372%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **5,618,986,726,000** (원문 “5,618,986,726”, tr@[767824, 769054])

## 233. 아시아나항공 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 789,333,000(1.6619%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 47,494,725,377
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **47,494,725,000** (원문 “47,494,725”, tr@[568338, 569599])

## 234. 아시아나항공 / provisions — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 55,500,360,000가 기말 1,222,988,927,000의 4.5381%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,222,988,927,000** (원문 “1,222,988,927”, tr@[1025573, 1027364])

## 235. 롯데관광개발 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 4,610,660,000(0.2821%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 1,634,487,074,855
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,634,487,075,000** (원문 “1,634,487,075”, tr@[654543, 657001])

## 236. 롯데관광개발 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,239,947,000(0.0957%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,295,057,035,000** (원문 “1,295,057,035”, tr@[1751148, 1753644])

## 237. 롯데관광개발 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 64,678,000(0.0231%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 280,112,851,951
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **280,112,852,000** (원문 “280,112,852”, tr@[866334, 867547])

## 238. 롯데관광개발 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -630,323,000(100.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_dart_ClassesOfCurrentAndNoncurrentValuesUsedForChangesInAssetAndLiabilityAxis_dart_AssetAndLiabilityClassifiedAsCurrentMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_MiscellaneousOtherProvisionsMember] = **630,323,000** (원문 “630,323”, tr@[1177717, 1180656])

## 239. CJ CGV / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -9,705,920,000(1.2346%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 786,158,235,232
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **786,158,235,000** (원문 “786,158,235”, tr@[875593, 877624])

## 240. CJ CGV / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 13,613,236,000(1.2894%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,055,760,356,774
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,055,760,357,000** (원문 “1,055,760,357”, tr@[1000327, 1002109])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 1,976,611,000 (원문 “1,976,611”)

## 241. CJ CGV / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -27,979,532,000(5.2309%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 534,894,515,126
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **534,894,515,000** (원문 “534,894,515”, tr@[1062257, 1063898])

## 242. 대한전선 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -169,225,181,000(19.9572%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 847,939,425,871
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **847,939,426,000** (원문 “847,939,426”, tr@[693260, 695316])

## 243. 대한전선 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -24,913,855,000(2.7090%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **919,665,176,000** (원문 “919,665,176”, tr@[1875418, 1881138])

## 244. 대한전선 / lease — 잔차_미완독 ⚠앵커 확인 우선
- 왜 유보: 이 항목 이동표를 앵커가 잡았는지 불확실 — 매칭된 당기 이동셀 0건(동명 개념코드가 다른 주석에서 잡혔을 수 있음)
- 확인 지시: 잔차 -4,695,987,000가 기말 17,425,093,000의 26.9496%이고 매칭된 당기 이동셀 0건. 먼저 원문에서 **이 앵커가 이 항목의 이동표를 실제로 잡았는지** 확인하라(동명 셀 오태깅 가능). 이동표가 맞으면 미편입 이동셀을 메우고, 아니면 앵커 오검출이므로 유보 유지가 맞다.
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **17,425,093,000** (원문 “17,425,093”, tr@[779047, 780257])

## 245. 대한전선 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -4,290,661,000(19.7039%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **21,775,645,000** (원문 “21,775,645”, tr@[857013, 858683])

## 246. 동국홀딩스 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -7,163,000,000(2.4625%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **290,888,000,000** (원문 “290,888”, tr@[2043168, 2044375])

## 247. 동국홀딩스 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -13,460,000,000(31.8000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 42,326,869,808
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **42,327,000,000** (원문 “42,327”, tr@[661699, 667232])

## 248. 코오롱글로벌 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,037,000,000(0.3110%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 976,475,291,595
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **976,475,000,000** (원문 “976,475”, tr@[752278, 766472])

## 249. 코오롱글로벌 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 3,460,000,000(0.3531%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **979,784,000,000** (원문 “979,784”, tr@[3075347, 3079662])

## 250. 코오롱글로벌 / lease — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -8,827,000,000(19.6719%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 44,870,994,170
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **44,871,000,000** (원문 “44,871”, tr@[1170948, 1182563])

## 251. 코오롱글로벌 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 1,181,000,000(14.1032%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 8,374,342,931
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **8,374,000,000** (원문 “8,374”, tr@[1033825, 1041448])

## 252. 코오롱글로벌 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=77,481,090,000

## 253. 한진칼 / ppe — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 2,923,077,000(0.8722%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 335,127,639,000
- 기말 인용: `ifrs-full_PropertyPlantAndEquipment` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **335,127,639,000** (원문 “335,127,639”, tr@[494636, 497610])

## 254. 한진칼 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 11,342,776,000(96.0295%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 11,811,765,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **11,811,765,000** (원문 “11,811,765”, tr@[552053, 553723])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -2,092,000 (원문 “(2,092)”)

## 255. 한진칼 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -161,569,249,000(46.2264%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 349,516,923,000
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **349,516,923,000** (원문 “349,516,923”, tr@[350304, 351360])

## 256. AJ네트웍스 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 513,681,000(1.2790%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 40,163,769,000
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **40,163,769,000** (원문 “40,163,769”, tr@[481796, 484691])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -513,681,000 (원문 “(513,681)”)

## 257. AJ네트웍스 / intangible — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,000(0.0000%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 23,507,866,000
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **23,507,866,000** (원문 “23,507,866”, tr@[636122, 637391])

## 258. AJ네트웍스 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=166,633,542,000

## 259. 한신공영 / borrowings — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -1,140,000,000(0.1473%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_LiabilitiesArisingFromFinancingActivities` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **774,185,000,000** (원문 “774,185”, tr@[3504348, 3507191])

## 260. 한신공영 / provisions — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -23,021,000,000(46.0945%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 기말 인용: `ifrs-full_OtherProvisions` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember_ifrs-full_ClassesOfProvisionsAxis_ifrs-full_ProvisionForDecommissioningRestorationAndRehabilitationCostsMember] = **49,943,000,000** (원문 “49,943”, tr@[1781656, 1782828])

## 261. 한신공영 / investment_property — 잔차_미완독
- 왜 유보: 스코프(anchor <TR>) 내 미편입 후보 0 — 잔차는 미태깅 이동이거나 스코프 밖 표기
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 -400,000,000(0.0785%)가 남으나 스코프 내 미편입 후보 셀이 없음. 원문 이동표를 열어 기초→기말 차이를 메우는 이동(미태깅/타표기)을 확인.
- 재무상태표 잔액(존재 증거): 509,585,575,973
- 기말 인용: `ifrs-full_InvestmentProperty` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **509,586,000,000** (원문 “509,586”, tr@[1323234, 1324295])

## 262. 한신공영 / bond_schedule — 사채_개별대사불가
- 왜 유보: 개별 사채가 발행일과 함께 열거된 닫힌 표 부재(완독이 총계분해 recon 수준)
- 확인 지시: 명세표 완독이 총계분해(recon) 수준이라 개별 사채 열거를 다 못 읽음. CF 사채발행 1건 실재 → 원문 사채명세표에서 당기 발행 개별사채가 있는지 확인(있으면 정상, 없으면 단일출처).
- CF 사채발행 인용: `ifrs-full_ProceedsFromBonds`=140,967,994,545

## 263. KG모빌리티 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 512,570,000(4.6234%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 11,086,339,681
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **11,086,340,000** (원문 “11,086,340”, tr@[575479, 577395])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -652,717,000 (원문 “(652,717)”)
  - 후보 셀: `entity00138242_CurrencyDifferencesRightOfUseAssetsOfDisclosureOfQuantitativeInformationAboutRightOfUseAssetsLineItemsOfDisclosureOfQuantitativeInformationAboutRightofuseAssetsTableOfItems` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 140,147,000 (원문 “140,147”)

## 264. KG모빌리티 / intangible — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 2개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 50,296,697,000(17.2740%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 291,170,397,492
- 기말 인용: `ifrs-full_IntangibleAssetsAndGoodwill` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **291,170,397,000** (원문 “291,170,397”, tr@[454251, 454704])
  - 후보 셀: `ifrs-full_AmortisationExpense` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -50,296,698,000 (원문 “(50,296,698)”)
  - 후보 셀: `dart_ProceedsFromSalesOfIntangibleAssetsOtherThanGoodwill` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = 0 (원문 “0”)

## 265. 한솔홈데코 / lease — 잔차_미완독
- 왜 유보: 등식에 편입 안 된 당기 이동셀 1개(미선언/미태깅 개념코드)
- 확인 지시: 이동표는 읽혔고(기초·기말 확보) 잔차 6,382,000(0.4139%)가 남음. 원문 표에서 아래 후보 셀이 어느 증감인지 확인해 등식을 메우면 판정된다.
- 재무상태표 잔액(존재 증거): 1,542,001,626
- 기말 인용: `ifrs-full_RightofuseAssets` [CFY2025eFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = **1,542,002,000** (원문 “1,542,002”, tr@[514559, 515924])
  - 후보 셀: `dart_IncreaseDecreaseThroughOtherChangesRightofuseAssets` [CFY2025dFY_ifrs-full_ConsolidatedAndSeparateFinancialStatementsAxis_ifrs-full_ConsolidatedMember] = -6,382,000 (원문 “(6,382)”)
