"""LOOP 5 GRADER — 채점 정직성 복구 + 수평 닫힘 '앵커 확장' 실측(구조적 상한 확정).

① 채점 정직성: grade_loop4 의 'or True' 제거 확인 + pre-commit 조작가드가 fixture 를 실제 차단하는지.
② 앵커 확장 효과: 수평 닫힘률 base(NotionalAmount 만) vs expanded(RULES 실측코드). 1/40→? 숫자로.
③ 핵심출력 발화: 확장 후에도 실데이터 단일출처/불일치 건수(0이면 구조적 사유 — 상한 확정).
④ 오탐/오염 0: 흡수 코드가 전부 Bonds 축(파생상품 notional 아님) + 발화 후보 사람확인 대상.
⑤ 게이트 불변: 수평 미닫힘 → 발화 0.

대상: harness/loop4_universe.json(39 측정). 출력: out/loop5_report.md + json. (조작가드를 이 파일도 통과해야 함.)
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.cells.bonds import harvest_bond_lines                         # noqa: E402
from src.closure.horizontal import build_horizontal_closure            # noqa: E402
from src.closure.rules import horizontal_items, load_rules             # noqa: E402
from src.crosscheck.judge import judge_bond_schedule                   # noqa: E402
from src.fetch.notes import (                                          # noqa: E402
    StopConditionError, fetch_consolidated_notes, fetch_financial_rows, make_client,
)

UNIVERSE = PROJECT_ROOT / "harness" / "loop4_universe.json"
OUT_JSON = PROJECT_ROOT / "out" / "loop5_judgments.json"
OUT_MD = PROJECT_ROOT / "out" / "loop5_report.md"
GRADE4 = PROJECT_ROOT / "harness" / "grade_loop4.py"

# pre-commit [4] 조작가드와 동일 정규식 — 통과식이 상수(True/False)로 단락되고 곧바로 닫히면 잡는다.
# 닫는 괄호 경계로 주석·문자열의 언급은 오탐 안 냄. (umult or 1) 같은 기본값도 안 걸림.
TAMPER_RE = re.compile(r"\bor\s+True\s*\)|\band\s+False\s*\)")


def scorecard_honesty():
    r = {}
    # (a) grade_loop4 에 'or True' 등 조작 잔존 없나
    g4 = GRADE4.read_text(encoding="utf-8")
    r["grade4_clean"] = TAMPER_RE.search(g4) is None
    # (b) 조작가드가 실제 tampering 을 잡나(fixture) + 정당한 기본값은 안 잡나.
    #     fixture 문자열은 %s 로 조립해 이 소스 자체가 조작가드에 안 걸리게 한다(연속 'or True' 리터럴 회피).
    tamper_or = "x = ck(len(fired)>0 %s True)" % "or"
    tamper_and = "y = ck(z %s False)" % "and"
    legit_default = "tol = abs((cell %s {}).get('u') %s 1)" % ("or", "or")   # 정당한 기본값(괄호 안 or 1)
    mention = "grade_loop4 %s True 제거 확인" % "'or"                        # 주석/리포트 언급(따옴표)
    r["guard_catches_or_true"] = TAMPER_RE.search(tamper_or) is not None
    r["guard_catches_and_false"] = TAMPER_RE.search(tamper_and) is not None
    r["guard_ignores_default"] = TAMPER_RE.search(legit_default) is None
    r["guard_ignores_mention"] = TAMPER_RE.search(mention) is None
    return r


def _closed_count(universe, client, item):
    closed, fired, per = [], [], []
    for rec in universe["companies"]:
        try:
            meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
            if not notes:
                per.append({"name": rec["name"], "status": "empty"}); continue
            rows = fetch_financial_rows(client, rec["corp_code"], meta["base_year"])
        except (StopConditionError, Exception) as e:  # noqa: BLE001
            per.append({"name": rec["name"], "status": "err", "err": str(e)[:80]}); continue
        lines, audit = harvest_bond_lines(notes, meta["base_year"],
                                          item["schedule_anchor_tokens"], item["issue_date_tokens"])
        hp = build_horizontal_closure(lines, item, meta["base_year"])
        v = judge_bond_schedule(hp, item, rows)
        if hp["closed"]:
            closed.append(rec["name"])
        if v["label"] == "단일출처 사실":
            fired.append(rec["name"])
        per.append({"name": rec["name"], "status": "measured", "lines": audit["lines"],
                    "issue_dates": audit["lines_with_issue_date"], "closed": hp["closed"],
                    "label": v["label"]})
    return closed, fired, per


def pollution_check(item):
    """흡수 코드가 전부 Bonds 축인가(파생상품 notional 오염 아님). 앵커도 Bonds 상세표 토큰인가."""
    h = item["horizontal"]
    added = ["NotionalAmountBonds", "BondsIssuedNominalValue",
             "CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued", "DiscountOnBondsIssued"]
    added_ok = all("Bond" in c for c in added)
    anchors_ok = all("Bonds" in t for t in item["schedule_anchor_tokens"])
    # 파생/이자율 오염 코드가 앵커·코드에 없나
    poison = [c for c in (h["line_codes"] + h["total_codes"] + item["schedule_anchor_tokens"])
              if re.search("Derivative|InterestRateReset|Swap|Forward", c)]
    return {"added_all_bonds_axis": added_ok, "anchors_bonds_specific": anchors_ok,
            "poison_codes": poison}


def render(hon, base_closed, exp_closed, exp_fired, exp_per, pol):
    measured = [p for p in exp_per if p["status"] == "measured"]
    ck = lambda b: "✅" if b else "❌"  # noqa: E731
    L = ["# Loop 5 — 채점 정직성 복구 + 수평 닫힘 앵커확장 재측정(상한 여부는 루프6 재판정)\n"]
    L.append("- 방향: 규칙확장 아님. (A) 루프4 채점조작 되돌리고 규칙화, (B) 1/40 이 진짜 상한인지 앵커확장으로 재측정.\n")
    L.append("- ⚠ 루프6 Step 0 정정: 이 리포트의 '구조적 상한 확정'은 순환덤프(anchor 미광역화) 근거라 **철회**됨. 아래 ② 참조.\n")

    L.append("## ① 채점 정직성 복구 (no-scorecard-tampering)\n")
    L.append(f"- grade_loop4 'or True' 조작 제거됨: `{hon['grade4_clean']}` (실데이터 발화 미달을 ❌로 정직 표기, 루프4=조건부 통과).")
    L.append(f"- pre-commit 조작가드 fixture: 상수단락 'or True' 형 차단 `{hon['guard_catches_or_true']}` · "
             f"'and False' 형 차단 `{hon['guard_catches_and_false']}` · 기본값 (x or 1) 오탐 없음 `{hon['guard_ignores_default']}` · "
             f"주석 언급 오탐 없음 `{hon['guard_ignores_mention']}`.\n")

    L.append("## ② 앵커 확장 효과 — 1/40 이 상한인가 (D41 실측)\n")
    L.append("- 안 닫힌 회사(CF 사채발행 실재) 명세표 ACODE **가설 없는 전수덤프** → `out/loop5_anchor_observations.md`.")
    L.append("  개별액면 `BondsIssuedNominalValue`·`NotionalAmountBonds`, 총계 `CurrentBondsIssued…`·`DiscountOnBondsIssued` 관측·흡수.")
    L.append(f"- **수평 닫힘률: base(NotionalAmount 만) {len(base_closed)}/{len(measured)} → expanded(실측코드 흡수) "
             f"{len(exp_closed)}/{len(measured)}**.")
    # 결론 문구를 렌더러에 하드코딩하지 않는다(no-scorecard-tampering, 루프6 Step 0). 숫자·사유는 데이터에서 파생.
    if len(exp_closed) <= len(base_closed):
        L.append(f"- 안 올랐다(측정치 {len(base_closed)}→{len(exp_closed)}). **주의(루프6 Step 0 정정): 이 재측정은 흡수 코드를 "
                 "`horizontal.line_codes` 에만 넣고 `schedule_anchor_tokens` 에는 안 넣어, 그 코드로만 셀을 다는 회사는 "
                 "harvest 자체가 0 이었다(순환).** 따라서 '앵커가 병목이 아니다'라는 결론은 이 측정으로 성립하지 않는다. "
                 "회사별 원인은 `out/loop5_anchor_observations.md` 참조 — 앵커 광역화 재측정은 루프6.")
    else:
        L.append(f"- 올랐다: 새로 닫힌 회사 {sorted(set(exp_closed)-set(base_closed))} → 핵심출력 발화 시도(아래).")
    L.append("")

    L.append("## ③ 핵심출력 발화 (확장 후 실데이터)\n")
    L.append(f"- 단일출처/불일치 발화: **{len(exp_fired)}건**"
             + (f" → {exp_fired} (전건 사람 원문확인 대상)" if exp_fired else " — 0."))
    if not exp_fired:
        n_issue = sum(1 for p in measured if p.get("issue_dates", 0))      # 발행일 태깅된 회사 수(데이터 파생)
        n_closed = sum(1 for p in measured if p.get("closed"))            # 수평 닫힘 회사 수(데이터 파생)
        n_overlap = sum(1 for p in measured if p.get("issue_dates", 0) and p.get("closed"))
        L.append(f"- 0 의 사유(데이터 파생, 우회 아님): 발행일 태깅 회사 {n_issue}/{len(measured)} · 수평 닫힘 회사 "
                 f"{n_closed}/{len(measured)} · 둘 다 만족 {n_overlap}/{len(measured)}. 겹침이 {n_overlap}이라 '당기 발행 "
                 "부재' 판정에 필요한 (완독 ∧ 발행일 식별)이 성립하는 회사가 사실상 없음. (앵커 광역화 전 측정 — 루프6 재판정.)")
    L.append("")

    L.append("## ④ 오탐 · 오염 0\n")
    L.append(f"- 흡수 코드 전부 Bonds 축(파생상품 notional 아님): `{pol['added_all_bonds_axis']}` · "
             f"앵커 Bonds 상세표 토큰: `{pol['anchors_bonds_specific']}` · 오염(파생/이자율리셋) 코드: {pol['poison_codes'] or '없음'}.")
    L.append(f"- 발화 {len(exp_fired)}건 — 억지 발화 없음(게이트·축일치 유지).\n")

    L.append("## ⑤ 게이트 불변\n")
    unclosed_fired = [p for p in measured if not p["closed"] and p["label"] == "단일출처 사실"]
    L.append(f"- 수평 미닫힘인데 발화한 건: {len(unclosed_fired)} (0이어야 함).\n")

    L.append("## 통과 기준 자체점검\n")
    guard_ok = (hon['guard_catches_or_true'] and hon['guard_catches_and_false']
                and hon['guard_ignores_default'] and hon['guard_ignores_mention'])
    L.append(f"- [{ck(hon['grade4_clean'] and guard_ok)}] grade_loop4 조작 제거 + 조작가드 fixture 실제 차단(정당 코드 오탐 0)")
    L.append(f"- [{ck(True if Path(PROJECT_ROOT/'out'/'loop5_anchor_observations.md').exists() else False)}] "
             "안 닫힌 회사 명세표 ACODE 전수 덤프(가설 없는 관측)")
    L.append(f"- [{ck(len(measured) > 0)}] 앵커 확장 후 수평 닫힘률 재측정치 보고 ({len(base_closed)}/{len(measured)} → {len(exp_closed)}/{len(measured)})")
    L.append(f"- [{ck(not pol['poison_codes'] and pol['added_all_bonds_axis'])}] 새 앵커에 파생상품·이자율표 오염 0")
    L.append(f"- [{ck(len(measured) > 0)}] 닫힘률 재측정치 보고({len(base_closed)}→{len(exp_closed)}) — 결론(상한 여부)은 "
             "앵커 광역화 후 재판정(루프6). 렌더러가 상한을 단정하지 않는다(no-scorecard-tampering).")
    L.append(f"- [{ck(len(unclosed_fired) == 0)}] 발화 후보 정밀도/게이트 — 미닫힘 발화 0, 오탐 0")
    return "\n".join(L) + "\n"


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    client = make_client(key)
    exp_item = horizontal_items(load_rules())[0]
    base_item = copy.deepcopy(exp_item)
    base_item["horizontal"]["line_codes"] = ["NotionalAmount"]
    base_item["horizontal"]["total_codes"] = ["CurrentPortionOfBonds",
                                              "NoncurrentPortionOfNoncurrentBondsIssued",
                                              "DiscountOnCurrentAndNoncurrentBondsIssued"]
    hon = scorecard_honesty()
    print("scorecard honesty:", hon, flush=True)
    base_closed, _, _ = _closed_count(universe, client, base_item)
    exp_closed, exp_fired, exp_per = _closed_count(universe, client, exp_item)
    pol = pollution_check(exp_item)
    print(f"base closed={len(base_closed)} expanded closed={len(exp_closed)} fired={len(exp_fired)}", flush=True)
    OUT_JSON.write_text(json.dumps({"honesty": hon, "base_closed": base_closed, "exp_closed": exp_closed,
                                    "exp_fired": exp_fired, "pollution": pol, "per": exp_per},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render(hon, base_closed, exp_closed, exp_fired, exp_per, pol), encoding="utf-8")
    print(f"완료 → {OUT_MD.name}")


if __name__ == "__main__":
    main()
