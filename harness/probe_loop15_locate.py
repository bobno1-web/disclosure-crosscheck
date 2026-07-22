"""probe_loop15_locate — LLM 폴백 대상(잔차_미완독 + 스코프 내 미선언 동축 후보) 전수 census + 분류 프롬프트 생성.

두 산출(둘 다 결정론·LLM 0):
  1) out/loop15_locate_prompts.json : 승격 후보마다 (회사·항목·표 한 장 텍스트·후보 행·cache_key)을 담은 분류 질의.
     → Haiku 급 subagent(또는 라이브 Anthropic)가 이 표 한 장씩 movement true/false 를 답해 캐시를 채운다.
  2) 승격 상한(auto-yes) census : 전 80사에서 폴백 대상 수·후보 수·(LLM 이 전부 확인 시) 승격 수·새 판정 분포.

관측 코드(harness) 규약: 판정 엔진에 아무 것도 반입하지 않는다. 표 단위·캐시·저가 모델은 classify 가 강제한다.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import app as W                                                        # noqa: E402
from src.fetch.notes import make_client, fetch_consolidated_notes, fetch_financial_rows  # noqa: E402
from src.cells.harvest import harvest_facts                           # noqa: E402
from src.closure.engine import build_closure                          # noqa: E402
from src.closure.rules import load_rules, vertical_items              # noqa: E402
from src.locate import physical_tables, residual_candidates, resolve_reserved  # noqa: E402
from src.locate.catalog import table_context_text, row_text           # noqa: E402
from src.locate.classify import FixtureClassifier, cache_key, build_prompt  # noqa: E402

PROMPTS_JSON = PROJECT_ROOT / "out" / "loop15_locate_prompts.json"
CEILING_JSON = PROJECT_ROOT / "out" / "loop15_ceiling.json"


def sweep():
    rules = load_rules()
    vitems = {it["id"]: it for it in vertical_items(rules)}
    key = os.environ.get("OPENDART_API_KEY", "")
    client = make_client(key)
    cat = W.load_catalog()
    names = list(cat["precomputed"].keys())

    prompts = []
    ceiling = {"reserved_with_candidate": 0, "promoted_autoyes": 0,
               "labels": Counter(), "by_item": Counter(), "non_normal": []}

    for nm in names:
        rec = cat["by_name"].get(W._norm(nm))
        if not rec:
            continue
        meta, notes = fetch_consolidated_notes(client, rec["corp_code"])
        facts, _ = harvest_facts(notes, meta["base_year"])
        by = meta["base_year"]
        rows = fetch_financial_rows(client, rec["corp_code"], by)
        allcodes = {f.concept_code for f in facts}
        tables = physical_tables(notes)
        for iid, it in vitems.items():
            view = next((v for v in cat["precomputed"][nm]["views"] if v["item_id"] == iid), None)
            if not view or view["label"] != "판정 유보":
                continue
            p = build_closure(facts, it, by)
            cands = residual_candidates(facts, it, p, tables=tables, notes_raw=notes)
            if not cands:
                continue
            ceiling["reserved_with_candidate"] += 1
            # 각 on_axis 후보의 분류 프롬프트를 기록(표 한 장). 최상위 후보 1개만 질의(랭킹 1위)로 충분.
            top = next((c for c in cands if c["on_axis"]), None)
            if top:
                t = next((x for x in tables if x["table_id"] == top["table_id"]), None)
                table_text = table_context_text(notes, t) if t else ""
                desc = " ; ".join(f"행 「{row_text(notes, f.tr_span)}」 (해당 셀 원문 '{f.raw_text}')"
                                  for f in top["facts"])
                q = f"is_movement:{iid}"
                ck = cache_key(str(rec["corp_code"]), top["table_id"], q, top["sig"])
                system, user = build_prompt(iid, table_text, desc)
                prompts.append({
                    "company": nm, "corp_code": rec["corp_code"], "item_id": iid,
                    "table_id": top["table_id"], "table_title": top["table_title"],
                    "cand_sig": top["sig"], "cache_key": ck, "question": q,
                    "candidate_desc": desc,
                    "residual_won": p["residual_won"], "codes": top["codes"],
                    "system": system, "user": user, "table_text": table_text,
                })
            # auto-yes 상한(LLM 이 전부 확인 시)
            ans = {c["sig"]: {"movement": True, "direction": "other", "why": "ceiling"}
                   for c in cands if c["on_axis"]}
            v2 = dict(view); v2["corp_code"] = rec["corp_code"]
            r = resolve_reserved(v2, it, p, facts, notes, rows, FixtureClassifier(ans), allcodes, tables=tables)
            if r["promoted"]:
                ceiling["promoted_autoyes"] += 1
                ceiling["labels"][r["new_label"]] += 1
                ceiling["by_item"][iid] += 1
                if r["new_label"] != "정상":
                    ceiling["non_normal"].append((nm, iid, r["new_label"]))

    ceiling["labels"] = dict(ceiling["labels"])
    ceiling["by_item"] = dict(ceiling["by_item"])
    return prompts, ceiling


def main():
    prompts, ceiling = sweep()
    PROMPTS_JSON.write_text(json.dumps(prompts, ensure_ascii=False, indent=1), encoding="utf-8")
    CEILING_JSON.write_text(json.dumps(ceiling, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"폴백 대상(후보 보유) {ceiling['reserved_with_candidate']} · auto-yes 승격 상한 {ceiling['promoted_autoyes']} "
          f"· 새 판정 {ceiling['labels']} · 비정상 {ceiling['non_normal']}")
    print(f"분류 프롬프트 {len(prompts)}건 → {PROMPTS_JSON.name} (표 한 장씩, Haiku 급 분류용)")


if __name__ == "__main__":
    main()
