"""build_loop16_evidence — 증권신고서(채무증권) 외부근거 캐시 생성 (LOOP 16).

app 이 캐시된 80사에 대해 **키 없이 오프라인**으로 사채 외부근거(회차·발행일·권면총액)를 보여줄 수 있게,
production fetch(src/fetch/prospectus.fetch_bond_prospectus)로 회사별 당기 발행 내역을 미리 뽑아
out/loop16_bond_evidence.json 에 저장한다(loop11_judgments.json 이 판정을 키 없이 재현하는 것과 동형).

- 판정 아님(외부 근거만). LLM 0.
- 캐시 우선·순차·간격(rate limit 방어). base_year 는 캐시된 사업보고서로 결정(추가 네트워크 최소).
- 없는 회사(bdRs 013·발행 0)는 n_current=0 로 저장 → app 이 '렌더 0'(없는 문서 안 그림).
키: 환경변수 OPENDART_API_KEY(.env source).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.fetch.notes import StopConditionError, make_client                  # noqa: E402
from src.fetch.prospectus import fetch_bond_prospectus                       # noqa: E402
from src.fetch._opendart.notes_body import resolve_latest_business_report    # noqa: E402

UNIVERSES = [PROJECT_ROOT / "harness" / "loop8_universe.json",
             PROJECT_ROOT / "harness" / "loop9_gap_universe.json"]
OUT = PROJECT_ROOT / "out" / "loop16_bond_evidence.json"


def _universe():
    seen, out = set(), []
    for uf in UNIVERSES:
        if not uf.exists():
            continue
        for c in json.loads(uf.read_text(encoding="utf-8")).get("companies", []):
            cc = c.get("corp_code")
            if cc and cc not in seen:
                seen.add(cc)
                out.append(c)
    return out


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    if not key:
        print("OPENDART_API_KEY 없음 (.env source). STOP"); sys.exit(2)
    client = make_client(key, delay=0.3)
    companies = _universe()
    evidence = {}
    for i, c in enumerate(companies, 1):
        cc, name = c["corp_code"], c.get("name")
        try:
            meta = resolve_latest_business_report(client, cc)
            by = meta["base_year"]
            pr = fetch_bond_prospectus(client, cc, by)
        except StopConditionError as e:
            print(f"[{i}/{len(companies)}] {name}: STOP {str(e)[:50]}")
            evidence[cc] = {"name": name, "status": "err", "err": str(e)[:80]}
            if "인증" in str(e):
                break
            continue
        except Exception as e:  # noqa: BLE001
            print(f"[{i}/{len(companies)}] {name}: ERR {type(e).__name__}")
            evidence[cc] = {"name": name, "status": "err", "err": f"{type(e).__name__}: {str(e)[:60]}"}
            continue
        evidence[cc] = {
            "name": name, "base_year": by,
            "n_current": pr["n_current"], "issues": pr["issues"],
            "fta_sum_won": pr["fta_sum_won"], "fta_public_won": pr.get("fta_public_won"),
            "fta_private_won": pr.get("fta_private_won"),
            "n_redemptions": pr["n_redemptions"], "redemptions": pr["redemptions"],
            "outstanding": pr["outstanding"], "sources": pr["sources"],
            "coverage_note": pr["coverage_note"],
        }
        print(f"[{i}/{len(companies)}] {name}: 당기발행 {pr['n_current']}회 "
              f"(공모 {pr.get('fta_public_won')}·사모 {pr.get('fta_private_won')}) 상환참고 {pr['n_redemptions']}")
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=1), encoding="utf-8")
    n_with = sum(1 for v in evidence.values() if v.get("n_current"))
    print(f"\n→ {OUT}  (회사 {len(evidence)} · 당기발행 있는 회사 {n_with})")


if __name__ == "__main__":
    main()
