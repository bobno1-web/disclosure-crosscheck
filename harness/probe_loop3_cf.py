"""PROBE (관측 전용) — 재무활동 CF 발행/상환 계정 개념코드 재관측. 판정 아님, RULES 근거용(codes-from-observation).

루프2 가설코드 `ProceedsFromIssuingBonds` 가 0/29 부재로 드러나, 실제 발행/상환 CF 계정을 가설 없이 덤프한다.
fnlttSinglAcntAll 의 sj_div=CF 행에서 account_id 지역명을 회사별로 수집해 빈도(회사수)를 낸다.
결과는 RULES.yaml loop3_cf_observations 의 근거. 이 파일은 harness(관측) 예외 — 판정 엔진에 반입 금지.

출력: out/loop3_cf_probe.json (+ 콘솔 요약).
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.fetch.notes import fetch_financial_rows, make_client        # noqa: E402

UNIVERSE = PROJECT_ROOT / "harness" / "loop0_universe.json"
OUT = PROJECT_ROOT / "out" / "loop3_cf_probe.json"

# 관측 필터(판정 아님) — 재무 관련 계정만 덤프해 사람이 읽기 쉽게. 판정엔진엔 안 감.
_FIN = re.compile("bond|borrow|repay|proceed|issu|hybrid|loan|debenture|convertible", re.I)
_ISSUE = re.compile("proceedsfrom.*(bond|borrow|convertible)|cashinflow.*issuance|proceedsfromissu", re.I)
_REPAY = re.compile("repayment|cashoutflow.*repay", re.I)


def _local(aid: str) -> str:
    return aid.split("_", 1)[1] if "_" in aid else aid


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    uni = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    per_code = Counter()          # account_id 지역명 → 회사수
    issue_codes, repay_codes = Counter(), Counter()
    measured = 0
    for rec in uni["companies"]:
        try:
            rows = fetch_financial_rows(client, rec["corp_code"], 2025)
        except Exception as e:  # noqa: BLE001
            print(f"  skip {rec['name']}: {type(e).__name__}", flush=True)
            rows = []
        if not rows:
            continue
        measured += 1
        seen = set()
        for r in rows:
            if (r.get("sj_div") or "") != "CF":
                continue
            loc = _local(r.get("account_id") or "")
            if loc and loc != "-" and _FIN.search(loc):
                seen.add(loc)
        for loc in seen:
            per_code[loc] += 1
            if _ISSUE.search(loc):
                issue_codes[loc] += 1
            elif _REPAY.search(loc):
                repay_codes[loc] += 1

    result = {
        "measured": measured,
        "issuance_codes": [{"code": c, "n": n} for c, n in issue_codes.most_common()],
        "repayment_codes": [{"code": c, "n": n} for c, n in repay_codes.most_common()],
        "all_financing_codes": [{"code": c, "n": n} for c, n in per_code.most_common()],
        "note": "관측 전용(codes-from-observation). RULES.yaml loop3_cf_observations 근거. 판정에 직접 안 씀.",
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nmeasured={measured}")
    print("-- issuance (회사수) --")
    for c, n in issue_codes.most_common(8):
        print(f"  {n:3d}  {c}")
    print("-- repayment (회사수) --")
    for c, n in repay_codes.most_common(6):
        print(f"  {n:3d}  {c}")
    print(f"→ {OUT.name}")


if __name__ == "__main__":
    main()
