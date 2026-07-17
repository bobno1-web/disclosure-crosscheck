"""LOOP 0 PROBE — 아키텍처 가정 A 실측 (관측만; 파서·엔진·LLM 없음).

가정 A: 주석의 roll-forward 표(기초/증가/감소/기말) 셀에 XBRL 개념코드(ACODE)가 붙어 있다.
이 스크립트는 그것만 잰다. 판정하지 않는다. 임계값을 만들지 않는다. 관측하고 표로 남긴다.

배관(편입, src/fetch/_opendart):
  - DartClient(캐시·스냅샷·하드스톱), corp_codes(stock→corp_code), notes_body(사업보고서 본문 슬라이싱),
    da_notes(<TE ACODE ACONTEXT> 셀 수확·detect_unit·기간토큰), financials.parse_amount.
  - 배관만 쓰고 판단 로직은 쓰지 않는다.

측정:
  1) 셀 태깅률          — 전체 금액셀 / ACODE 보유 / ACONTEXT 보유 / ifrs-full_* / dart_*·기타
  2) roll-forward 개념코드 실재 여부 (RULES.yaml 가설) + 차입금 IAS7.44A 주석 존재율 + ★ 가설 없는 전체 ACODE 덤프
  3) 단위·기간 검출률    — detect_unit 히트 / CFY{base}·PFY 토큰 / 단위 미검출 표섹션 비율
  4) 유형자산 등식 예비 닫힘 — 5개 코드 다 잡힌 회사에서 잔차 관측 (잔차≠0 은 실패 아님, 관측 대상)

출력: out/loop0_measurements.json (원자료) + out/loop0_report.md (표 4개 + 덤프 + 함의 3줄).
실패 회사는 사유와 함께 표에 남는다(조용히 빠지면 실패).

키: 환경변수 OPENDART_API_KEY (`.env source` 로 주입). 커맨드라인 하드코딩 금지.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# --- 경로: 편입된 OpenDART 배관(src/fetch/_opendart). 외부 저장소 의존 없음. ---
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.fetch._opendart import corp_codes as cc                            # noqa: E402
from src.fetch._opendart.da_notes import (                                  # noqa: E402
    _ATTR, _TE_RE, _TR_RE, _consolidated_notes_slice, _note_of, _period_current,
    _text, _titles_pos, detect_unit,
)
from src.fetch._opendart.dart_client import DartClient, StopConditionError  # noqa: E402
from src.fetch._opendart.financials import parse_amount                     # noqa: E402
from src.fetch._opendart.notes_body import (                                # noqa: E402
    resolve_latest_business_report, select_business_report_body,
)

RAW_DIR = PROJECT_ROOT / "out" / "_raw"
CACHE_DIR = PROJECT_ROOT / "out"
OUT_JSON = PROJECT_ROOT / "out" / "loop0_measurements.json"
OUT_MD = PROJECT_ROOT / "out" / "loop0_report.md"
UNIVERSE = PROJECT_ROOT / "harness" / "loop0_universe.json"

# RULES.yaml DRAFT 의 가설 개념코드를 그대로 미러링(하네스 관측용; 엔진 아님).
# kind: notes_closure = 주석 이동표에 있어야 할 코드 / cf_bs_view = 재무제표(CF·BS)에 사는 코드(주석엔 없을 수 있음)
HYP_CODES = [
    ("ppe_balance",       "ifrs-full_PropertyPlantAndEquipment",                                                "notes_closure", "유형 기초·기말잔액"),
    ("ppe_additions",     "ifrs-full_AdditionsOtherThanThroughBusinessCombinationsPropertyPlantAndEquipment",   "notes_closure", "유형 취득(증가)"),
    ("ppe_disposals",     "ifrs-full_DisposalsPropertyPlantAndEquipment",                                       "notes_closure", "유형 처분(감소)"),
    ("ppe_depreciation",  "ifrs-full_DepreciationPropertyPlantAndEquipment",                                    "notes_closure", "유형 감가상각(감소)"),
    ("ppe_impairment",    "ifrs-full_ImpairmentLossRecognisedInProfitOrLossPropertyPlantAndEquipment",          "notes_closure", "유형 손상(감소)"),
    ("lease_rou_balance", "ifrs-full_RightofuseAssets",                                                         "notes_closure", "리스 사용권자산 잔액"),
    ("lease_rou_depr",    "ifrs-full_DepreciationRightofuseAssets",                                             "notes_closure", "리스 사용권자산 감가상각"),
    ("borrow_bonds_iss",  "ifrs-full_ProceedsFromIssuingBonds",                                                 "cf_bs_view",    "사채 발행 유입(CF)"),
    ("borrow_repay",      "ifrs-full_RepaymentsOfBorrowings",                                                   "cf_bs_view",    "차입금 상환(CF)"),
    ("lease_pmt_cf",      "ifrs-full_PaymentsOfLeaseLiabilities",                                               "cf_bs_view",    "리스부채 상환(CF)"),
    ("ppe_purchase_cf",   "ifrs-full_PurchaseOfPropertyPlantAndEquipment",                                      "cf_bs_view",    "유형 취득 지출(CF)"),
    ("ppe_sale_cf",       "ifrs-full_ProceedsFromSalesOfPropertyPlantAndEquipment",                             "cf_bs_view",    "유형 처분 유입(CF)"),
]
PPE_CLOSURE_5 = ["ppe_balance", "ppe_additions", "ppe_disposals", "ppe_depreciation", "ppe_impairment"]

# 차입금 IAS 7.44A '재무활동에서 생기는 부채의 변동' 감지용 개념코드 단서(계정명 아님, 표준 구조코드).
FIN_LIAB_CODE_HINT = re.compile(r"ArisingFromFinancingActivities", re.I)

_MONEY_HINT = re.compile(r"\d")
# 표 셀은 <TE>(XBRL 태깅 대상), <TD>(태깅 안 된 데이터셀), <TH>(헤더)로 나뉜다.
# 태깅률의 분모 = 데이터셀(TE+TD)의 '숫자' 셀 전부. 분자 = ACODE 를 가진 TE 숫자셀.
# TH(헤더=연도·항목명)는 데이터가 아니라 제외. 이 구분이 '태깅률'을 순환이 아니게 만든다.
_CELL_RE = re.compile(r"<(TE|TD)\b([^>]*)>(.*?)</\1>", re.S | re.I)


# (편입 후 제거) 예전 loop0 은 외부 캐시에서 content-addressed 블롭을 시드했으나,
# 이 프로젝트는 자체 out/_raw 캐시(request_hash 로 재현)만 쓴다 — 외부 저장소 의존 없음.


def acode_prefix(acode: str) -> str:
    if acode.startswith("ifrs-full_"):
        return "ifrs-full"
    if acode.startswith("dart_"):
        return "dart"
    return "other"


def harvest_cells(notes_raw: str, base_year: int):
    """주석 슬라이스에서 데이터셀(<TE>·<TD>)을 (note, tag, acode, acontext, text, value, is_money) 로.
    라벨 매칭 없음 — 셀 단위 결정론 수확. ACODE 는 <TE> 만 가질 수 있다(<TD>는 태깅 안 됨)."""
    titles = _titles_pos(notes_raw)
    cells = []
    for trm in _TR_RE.finditer(notes_raw):
        note = _note_of(titles, trm.start())
        row_label = None
        for cm in _CELL_RE.finditer(trm.group(1)):
            tag, attrs, inner = cm.group(1).upper(), cm.group(2), cm.group(3)
            txt = _text(inner)
            if row_label is None:
                row_label = txt
            acode = _ATTR(attrs, "ACODE") if tag == "TE" else ""
            acontext = _ATTR(attrs, "ACONTEXT") if tag == "TE" else ""
            val = parse_amount(txt)
            is_money = (val is not None) and bool(_MONEY_HINT.search(txt))
            cells.append({
                "note": note, "label": row_label, "tag": tag, "acode": acode,
                "acontext": acontext, "text": txt, "value": val, "is_money": is_money,
            })
    return cells, titles


def period_class(acontext: str, base_year: int) -> str:
    if not acontext:
        return "none"
    tok = acontext.split("_", 1)[0]
    if tok.startswith(f"CFY{base_year}"):
        return "current"
    if tok.startswith("PFY") or tok.startswith(f"CFY{base_year - 1}"):
        return "prior"
    return "other"


def measure_company(rec, client):
    """한 회사에 대해 4개 측정 + 덤프 원자료를 계산. 실패 시 error 필드로 사유를 남긴다."""
    out = {"stock_code": rec["stock_code"], "corp_code": rec["corp_code"],
           "name": rec["name"], "tier": rec["tier"], "sector": rec["sector"]}
    try:
        meta = resolve_latest_business_report(client, rec["corp_code"], days_back=450)
        base_year = meta["base_year"]
        out["base_year"] = base_year
        out["rcept_no"] = meta["rcept_no"]
        zip_bytes, _, from_cache = client.get_document_zip(meta["rcept_no"])
        out["from_cache"] = from_cache
        _, _, data = select_business_report_body(zip_bytes)
        body = data.decode("utf-8", errors="replace")
        notes_raw = _consolidated_notes_slice(body, which="consolidated")
        if not notes_raw:
            out["error"] = "연결 재무제표 주석 섹션 앵커 미검출(별도만 있거나 판본 구조 상이)"
            return out
        out["notes_char_len"] = len(notes_raw)
    except StopConditionError as e:
        out["error"] = f"STOP: {str(e)[:200]}"
        return out
    except Exception as e:  # noqa: BLE001 — 관측 하네스: 어떤 실패든 회사별로 사유 남기고 계속
        out["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        return out

    cells, titles = harvest_cells(notes_raw, base_year)
    money = [c for c in cells if c["is_money"]]                      # 숫자 데이터셀 전부(TE+TD)
    money_te = [c for c in money if c["tag"] == "TE"]
    money_td = [c for c in money if c["tag"] == "TD"]                # 태깅 안 된 숫자셀
    money_with_acode = [c for c in money if c["acode"]]              # ACODE 보유(=태깅됨)
    money_with_ctx = [c for c in money if c["acontext"]]

    # --- 측정 1: 셀 태깅률 (분모=숫자 데이터셀 전부, 분자=ACODE 보유) ---
    pref = Counter(acode_prefix(c["acode"]) for c in money_with_acode)
    out["m1"] = {
        "money_cells": len(money),
        "te_money": len(money_te),
        "td_money_untagged": len(money_td),
        "acode_cells": len(money_with_acode),
        "acontext_cells": len(money_with_ctx),
        "acode_rate": round(len(money_with_acode) / len(money), 4) if money else None,
        "acontext_rate": round(len(money_with_ctx) / len(money), 4) if money else None,
        "ifrs_full_of_acode": round(pref["ifrs-full"] / len(money_with_acode), 4) if money_with_acode else None,
        "dart_of_acode": round(pref["dart"] / len(money_with_acode), 4) if money_with_acode else None,
        "other_of_acode": round(pref["other"] / len(money_with_acode), 4) if money_with_acode else None,
    }

    # --- 측정 2: 가설 개념코드 실재 + 샘플 ---
    acode_set = {c["acode"] for c in cells if c["acode"]}
    hyp = {}
    for key, code, kind, desc in HYP_CODES:
        present = code in acode_set
        sample = None
        if present:
            for c in cells:
                if c["acode"] == code and c["is_money"]:
                    sample = {"note": c["note"][:60], "label": c["label"][:40],
                              "acontext": c["acontext"], "value_text": c["text"]}
                    break
        hyp[key] = {"code": code, "kind": kind, "desc": desc, "present": present, "sample": sample}
    out["m2_hyp"] = hyp

    # 차입금 IAS 7.44A '재무활동에서 생기는 부채의 변동' 주석 감지 (2방식: 개념코드 / 구조 TITLE)
    fin_liab_codes = sorted({c["acode"] for c in cells if c["acode"] and FIN_LIAB_CODE_HINT.search(c["acode"])})
    title_hit = None
    for pos, lab in titles:
        low = lab.lower()
        if (("재무활동" in lab and "부채" in lab)
                or ("financing activ" in low and "liabilit" in low)):
            title_hit = lab[:80]
            break
    # 주석 안 ACODE 덤프(존재하면)
    fin_liab_note_acodes = []
    if fin_liab_codes:
        anchor_notes = {c["note"] for c in cells if c["acode"] in fin_liab_codes}
        fin_liab_note_acodes = sorted({c["acode"] for c in cells if c["note"] in anchor_notes and c["acode"]})
    out["m2_finliab"] = {
        "by_code": bool(fin_liab_codes), "codes": fin_liab_codes,
        "by_title": title_hit is not None, "title": title_hit,
        "note_acodes": fin_liab_note_acodes[:60],
    }

    # ★ 가설 없는 관측: 전체 ACODE 빈도 + 유형/리스 앵커 주석의 동거 ACODE
    out["m2_all_acodes"] = dict(Counter(c["acode"] for c in cells if c["acode"]).most_common())
    for anchor_key, anchor_code in (("ppe", "ifrs-full_PropertyPlantAndEquipment"),
                                    ("rou", "ifrs-full_RightofuseAssets")):
        anchor_notes = {c["note"] for c in cells if c["acode"] == anchor_code}
        co = Counter(c["acode"] for c in cells if c["note"] in anchor_notes and c["acode"])
        out.setdefault("m2_anchor_notes", {})[anchor_key] = {
            "anchor_present": bool(anchor_notes),
            "co_acodes": dict(co.most_common(40)),
        }

    # --- 측정 3: 단위·기간 ---
    seg_bounds = titles + [(len(notes_raw), "")]
    seg_total = seg_with_unit = seg_table = seg_table_with_unit = 0
    for i in range(len(titles)):
        s = titles[i][0]
        e = seg_bounds[i + 1][0]
        seg = notes_raw[s:e]
        ustr, umult = detect_unit(seg)
        has_unit = umult is not None
        has_table = "<TE" in seg and bool(_MONEY_HINT.search(seg))
        seg_total += 1
        seg_with_unit += int(has_unit)
        if has_table:
            seg_table += 1
            seg_table_with_unit += int(has_unit)
    ctx_prefixes = Counter((c["acontext"].split("_", 1)[0]) for c in money_with_ctx)
    # 기간 분류는 태깅된 셀(ACODE 보유) 기준 — 태깅 안 된 TD 는 원래 기간토큰이 없다.
    pcls = Counter(period_class(c["acontext"], base_year) for c in money_with_acode)
    out["m3"] = {
        "note_segments": seg_total,
        "segments_with_unit": seg_with_unit,
        "table_segments": seg_table,
        "table_segments_with_unit": seg_table_with_unit,
        "table_unit_rate": round(seg_table_with_unit / seg_table, 4) if seg_table else None,
        "table_no_unit_rate": round(1 - seg_table_with_unit / seg_table, 4) if seg_table else None,
        "current_token_cells": pcls["current"],
        "prior_token_cells": pcls["prior"],
        "other_token_cells": pcls["other"],
        "no_token_cells": pcls["none"],
        "acontext_prefix_top": dict(ctx_prefixes.most_common(12)),
    }

    # --- 측정 4: 유형자산 등식 예비 닫힘 (best-effort 관측; 잔차≠0 은 실패 아님) ---
    have5 = all(hyp[k]["present"] for k in PPE_CLOSURE_5)
    m4 = {"has_all_5_codes": have5}
    if have5:
        code_of = {k: dict((kk, cc2) for kk, cc2, _, _ in HYP_CODES)[k] for k in PPE_CLOSURE_5}
        bal_code = code_of["ppe_balance"]
        # PPE 노트 = 잔액코드 셀이 가장 많이 모인 주석
        note_counts = Counter(c["note"] for c in cells if c["acode"] == bal_code)
        ppe_note = note_counts.most_common(1)[0][0] if note_counts else None
        in_note = [c for c in cells if c["note"] == ppe_note and c["value"] is not None]

        def pick(code, cls):
            grp = [c for c in in_note if c["acode"] == code and period_class(c["acontext"], base_year) == cls]
            if not grp:
                return None
            return max(grp, key=lambda c: abs(c["value"]))

        closing = pick(bal_code, "current")
        opening = pick(bal_code, "prior")
        add = pick(code_of["ppe_additions"], "current")
        dis = pick(code_of["ppe_disposals"], "current")
        dep = pick(code_of["ppe_depreciation"], "current")
        imp = pick(code_of["ppe_impairment"], "current")

        def av(c):
            return abs(c["value"]) if c else None

        vals = {"opening": av(opening), "closing": av(closing), "additions": av(add),
                "disposals": av(dis), "depreciation": av(dep), "impairment": av(imp)}
        residual = None
        if all(vals[k] is not None for k in ("opening", "closing", "additions", "disposals", "depreciation", "impairment")):
            residual = (vals["opening"] + vals["additions"] - vals["disposals"]
                        - vals["depreciation"] - vals["impairment"] - vals["closing"])
        # 잔차를 설명할 후보: PPE 노트의 '다른' 당기 이동 ACODE (잔액·이미쓴 5코드 제외)
        used = set(code_of.values())
        other_flow = Counter(
            c["acode"] for c in in_note
            if c["acode"] and c["acode"] not in used
            and period_class(c["acontext"], base_year) == "current"
        )
        ppe_unit, ppe_mult = detect_unit(_segment_of(notes_raw, titles, ppe_note)) if ppe_note else (None, None)
        m4.update({
            "ppe_note": (ppe_note or "")[:70],
            "values_display": {k: (str(v) if v is not None else None) for k, v in vals.items()},
            "residual_display": (str(residual) if residual is not None else None),
            "residual_is_zero": (residual == 0) if residual is not None else None,
            "residual_pct_of_closing": (
                round(float(abs(residual) / vals["closing"]) * 100, 3)
                if (residual is not None and vals["closing"]) else None),
            "unit": ppe_unit,
            "opening_from_prior_token": opening is not None,
            "candidate_adjustment_acodes": dict(other_flow.most_common(20)),
        })
    out["m4"] = m4

    # 연결주석 앵커는 잡혔으나 데이터셀(표) 0 → 측정 불가. 도구 상으로는 '판정 유보' 대상이다
    # (연결주석이 스텁이고 실질 내용이 별도주석에 있는 회사 등). 조용히 0으로 두지 않고 분리 표기.
    out["status"] = "measured" if out["m1"]["money_cells"] > 0 else "empty_consolidated_notes"
    return out


def _segment_of(notes_raw, titles, note_label):
    for i, (s, lab) in enumerate(titles):
        if lab == note_label:
            nxt = titles[i + 1][0] if i + 1 < len(titles) else len(notes_raw)
            return notes_raw[s:nxt]
    return ""


# ---------------- 리포트 렌더링 ----------------

def _med(xs):
    xs = sorted(v for v in xs if v is not None)
    if not xs:
        return None
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def render_report(results, universe):
    ok_all = [r for r in results if "error" not in r]
    ok = [r for r in ok_all if r.get("status") == "measured"]        # 표(데이터셀)가 있어 측정된 회사
    empty = [r for r in ok_all if r.get("status") != "measured"]      # 연결주석 표 0개 → 측정 불가(도구상 판정 유보)
    fail = [r for r in results if "error" in r]
    L = []
    L.append("# Loop 0 Probe Report — 아키텍처 가정 A 실측\n")
    L.append(f"- 표본: {len(results)}개사 → **측정됨 {len(ok)} / 측정불가 {len(empty)} / 수집실패 {len(fail)}**. "
             f"tier: large {sum(r['tier']=='large' for r in results)} / "
             f"mid {sum(r['tier']=='mid' for r in results)} / "
             f"small {sum(r['tier']=='small' for r in results)}. "
             f"업종 {len({r['sector'] for r in results})}종.")
    L.append("- 데이터: 연결(CFS) 사업보고서 최신 1개년 주석. LLM 0. 판정 0 — 관측만.")
    L.append("- 아래 측정 표·중앙값은 '측정됨' 회사만으로 낸다. '측정불가'는 조용히 빠지지 않고 전용 절에 남긴다.")
    L.append("- **잔차≠0, 코드 미검출은 '실패'가 아니라 관측 대상이다.** 이 표는 회사가 아니라 우리 시스템을 채점한다.\n")

    # ---- 측정 1 ----
    L.append("## 측정 1 — 셀 태깅률 (연결 주석 전체 금액셀 기준)\n")
    L.append("| 회사 | tier | 업종 | 금액셀 | ACODE% | ACONTEXT% | ifrs% | dart% | 기타% |")
    L.append("|---|---|---|--:|--:|--:|--:|--:|--:|")
    for r in ok:
        m = r["m1"]
        def pc(x):
            return f"{x*100:.1f}" if x is not None else "—"
        L.append(f"| {r['name']} | {r['tier']} | {r['sector']} | {m['money_cells']} | "
                 f"{pc(m['acode_rate'])} | {pc(m['acontext_rate'])} | {pc(m['ifrs_full_of_acode'])} | "
                 f"{pc(m['dart_of_acode'])} | {pc(m['other_of_acode'])} |")
    ar = [r["m1"]["acode_rate"] for r in ok]
    cr = [r["m1"]["acontext_rate"] for r in ok]
    def stat(xs):
        xs = [x for x in xs if x is not None]
        return (f"중앙값 {_med(xs)*100:.1f}% · 최소 {min(xs)*100:.1f}% · 최대 {max(xs)*100:.1f}%"
                if xs else "—")
    L.append(f"\n- **ACODE 태깅률**: {stat(ar)}")
    L.append(f"- **ACONTEXT 태깅률**: {stat(cr)}")
    L.append("- (ACODE% 와 ACONTEXT% 가 회사마다 동일한 것은 DART XBRL 이 태깅셀에 개념코드와 기간컨텍스트를 "
             "항상 함께 붙이기 때문이다 — 태깅되면 기간도 확정된다.)\n")

    # ---- 측정 2 ----
    L.append("## 측정 2 — roll-forward 개념코드 실재 여부 ★핵심\n")
    L.append(f"가설 코드가 {len(ok)}개 성공회사 중 몇 곳의 연결주석에 실재하는가. "
             "kind=notes_closure 는 주석 이동표에 있어야 할 코드, cf_bs_view 는 재무제표(CF·BS)에 사는 "
             "코드라 주석엔 없을 수 있음(그 부재는 아키텍처 반증 아님).\n")
    L.append("| 코드 | kind | 뜻 | 실재 회사수 | 비율 |")
    L.append("|---|---|---|--:|--:|")
    for key, code, kind, desc in HYP_CODES:
        n = sum(r["m2_hyp"][key]["present"] for r in ok)
        L.append(f"| `{code.replace('ifrs-full_','if:')}` | {kind} | {desc} | {n}/{len(ok)} | "
                 f"{(n/len(ok)*100):.0f}% |")
    # 샘플 셀 (실재하는 첫 회사)
    L.append("\n**실재 코드 원문 셀 샘플(각 코드 첫 발견):**\n")
    for key, code, kind, desc in HYP_CODES:
        s = next((r["m2_hyp"][key]["sample"] for r in ok if r["m2_hyp"][key]["present"]), None)
        if s:
            L.append(f"- `{code.replace('ifrs-full_','if:')}` — [{s['note']}] {s['label']} "
                     f"= `{s['value_text']}` (ctx {s['acontext']})")

    # 차입금 IAS 7.44A
    n_code = sum(r["m2_finliab"]["by_code"] for r in ok)
    n_title = sum(r["m2_finliab"]["by_title"] for r in ok)
    n_any = sum(r["m2_finliab"]["by_code"] or r["m2_finliab"]["by_title"] for r in ok)
    L.append("\n### 차입금 — '재무활동에서 생기는 부채의 변동'(IAS 7.44A) 주석 존재율\n")
    L.append(f"- 개념코드 감지(ArisingFromFinancingActivities): {n_code}/{len(ok)} ({n_code/len(ok)*100:.0f}%)")
    L.append(f"- 구조 TITLE 감지(재무활동·부채): {n_title}/{len(ok)} ({n_title/len(ok)*100:.0f}%)")
    L.append(f"- 둘 중 하나라도: {n_any}/{len(ok)} ({n_any/len(ok)*100:.0f}%)")
    fl_codes = Counter()
    for r in ok:
        for a in r["m2_finliab"]["note_acodes"]:
            fl_codes[a] += 1
    if fl_codes:
        L.append("- 그 주석 안에서 관측된 ACODE(회사수):")
        for a, n in fl_codes.most_common(25):
            L.append(f"    - `{a}` — {n}")

    # ★ 가설 없는 전체 ACODE 덤프
    L.append("\n### ★ 가설 없는 관측 — 연결주석 전체 ACODE 빈도 (상위 60, 전 회사 합산)\n")
    glob = Counter()
    glob_comp = defaultdict(set)
    for r in ok:
        for a, n in r.get("m2_all_acodes", {}).items():
            glob[a] += n
            glob_comp[a].add(r["stock_code"])
    L.append("| ACODE | 총 출현 | 회사수 |")
    L.append("|---|--:|--:|")
    for a, n in glob.most_common(60):
        L.append(f"| `{a}` | {n} | {len(glob_comp[a])} |")

    # 유형자산 앵커 주석 동거 코드
    L.append("\n### 유형자산 주석(잔액코드 앵커) 안에서 동거하는 ACODE (회사수, 상위 40)\n")
    ppe_co = Counter()
    ppe_present = 0
    for r in ok:
        an = r.get("m2_anchor_notes", {}).get("ppe", {})
        if an.get("anchor_present"):
            ppe_present += 1
            for a in an.get("co_acodes", {}):
                ppe_co[a] += 1
    L.append(f"_유형자산 잔액코드(if:PropertyPlantAndEquipment) 앵커가 잡힌 회사: {ppe_present}/{len(ok)}_\n")
    L.append("| ACODE | 회사수 |")
    L.append("|---|--:|")
    for a, n in ppe_co.most_common(40):
        L.append(f"| `{a}` | {n} |")

    # ---- 측정 3 ----
    L.append("\n## 측정 3 — 단위·기간 검출률\n")
    L.append("| 회사 | 표섹션 | 단위잡힘 | 표단위율 | 당기셀 | 전기셀 | 기타ctx | ctx없음 |")
    L.append("|---|--:|--:|--:|--:|--:|--:|--:|")
    for r in ok:
        m = r["m3"]
        tur = f"{m['table_unit_rate']*100:.0f}%" if m["table_unit_rate"] is not None else "—"
        L.append(f"| {r['name']} | {m['table_segments']} | {m['table_segments_with_unit']} | {tur} | "
                 f"{m['current_token_cells']} | {m['prior_token_cells']} | {m['other_token_cells']} | {m['no_token_cells']} |")
    turs = [r["m3"]["table_unit_rate"] for r in ok]
    L.append(f"\n- **표섹션 단위 검출률**: {stat(turs)}")
    ctx_all = Counter()
    for r in ok:
        for k, v in r["m3"]["acontext_prefix_top"].items():
            ctx_all[k] += v
    L.append("- **관측된 ACONTEXT 접두 토큰(전 회사 합산 상위 15)** — 기초/기말 구분 가능성의 근거:")
    for k, v in ctx_all.most_common(15):
        L.append(f"    - `{k}` — {v}")

    # ---- 측정 4 ----
    L.append("\n## 측정 4 — 유형자산 등식 예비 닫힘 (best-effort 관측)\n")
    have = [r for r in ok if r["m4"].get("has_all_5_codes")]
    L.append(f"- 유형자산 5개 closure 코드가 **모두** 잡힌 회사: **{len(have)}/{len(ok)}**")
    L.append("- 방법(best-effort, 루프1 엔진 아님): PPE 잔액코드가 가장 많이 모인 주석을 유형자산 노트로 보고, "
             "그 안에서 당기=기말·전기=기초 잔액(절대값 최대셀), 당기 취득/처분/감가/손상(절대값 최대셀)으로 "
             "잔차 = 기초+취득−처분−감가−손상−기말 을 계산. 셀 선택이 조악해 잔차는 상한 관측치다.\n")
    if have:
        L.append("| 회사 | 단위 | 기초 | 기말 | 취득 | 처분 | 감가 | 손상 | 잔차 | 잔차/기말% | 0? |")
        L.append("|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|:--:|")
        for r in have:
            m = r["m4"]
            v = m["values_display"]
            def g(k):
                return v.get(k) or "—"
            z = "✅" if m.get("residual_is_zero") else ("—" if m.get("residual_display") is None else "❌")
            pct = m.get("residual_pct_of_closing")
            L.append(f"| {r['name']} | {m.get('unit') or '—'} | {g('opening')} | {g('closing')} | "
                     f"{g('additions')} | {g('disposals')} | {g('depreciation')} | {g('impairment')} | "
                     f"{m.get('residual_display') or '—'} | {pct if pct is not None else '—'} | {z} |")
        closed = sum(1 for r in have if r["m4"].get("residual_is_zero"))
        L.append(f"\n- 잔차 0(원 단위 정확 닫힘): **{closed}/{len(have)}** — "
                 "닫히지 않는 것이 정상(조정항목·셀선택 조악). Q3(조정항목 개수)의 입력.")
        adj = Counter()
        for r in have:
            for a in r["m4"].get("candidate_adjustment_acodes", {}):
                adj[a] += 1
        if adj:
            L.append("- 유형자산 노트에서 관측된 **잔차 설명 후보 ACODE**(5코드 밖 당기 이동, 회사수 상위 25):")
            for a, n in adj.most_common(25):
                L.append(f"    - `{a}` — {n}")

    # ---- 측정 불가 (연결주석 표 0개) ----
    L.append("\n## 측정 불가 — 연결주석에 데이터셀(표) 0개 (도구상 '판정 유보' 대상)\n")
    if empty:
        L.append("연결 재무제표 주석 앵커는 잡혔으나 그 섹션이 스텁이고 실질 표가 없음(내용이 별도주석에 존재하는 "
                 "구조 등). DECISIONS 상 OFS fallback 금지 → 이런 회사는 정상적으로 **판정 유보**여야 한다. "
                 "0 을 정상 성공으로 위장하지 않기 위해 분리한다.\n")
        L.append("| 회사 | tier | 업종 | 연결주석 char | 비고 |")
        L.append("|---|---|---|--:|---|")
        for r in empty:
            L.append(f"| {r['name']} | {r['tier']} | {r['sector']} | {r.get('notes_char_len','—')} | "
                     "연결주석 스텁 — 실질 내용 별도주석 추정. 도구는 판정 유보. |")
    else:
        L.append("_없음._")

    # ---- 실패 ----
    L.append("\n## 수집·파싱 실패 회사 (조용히 빠지지 않는다)\n")
    if fail:
        L.append("| 회사 | tier | 업종 | 사유 |")
        L.append("|---|---|---|---|")
        for r in fail:
            L.append(f"| {r['name']} | {r['tier']} | {r['sector']} | {r['error']} |")
    else:
        L.append(f"_없음 — {len(results)}개사 전부 수집·파싱 성공(측정됨 {len(ok)} + 측정불가 {len(empty)})._")

    # ---- 함의 3줄 (보고용 밴드; 엔진 하드코딩 아님) ----
    L.append("\n## 이 결과가 아키텍처에 주는 함의 (3줄)\n")
    L.extend(architecture_implication(ok))
    return "\n".join(L) + "\n"


def architecture_implication(ok):
    """관측치 → 3줄 함의. 밴드는 '보고용'이며 엔진 판정선이 아니다(no-hardcoding)."""
    if not ok:
        return ["- 성공 회사 0 — 함의를 낼 수 없다. 수집 경로부터 재점검."]
    ar = [r["m1"]["acode_rate"] for r in ok if r["m1"]["acode_rate"] is not None]
    med_ar = _med(ar) if ar else 0
    ppe5 = sum(r["m4"].get("has_all_5_codes") for r in ok) / len(ok)
    n_any_finliab = sum(r["m2_finliab"]["by_code"] or r["m2_finliab"]["by_title"] for r in ok) / len(ok)
    if med_ar >= 0.6 and ppe5 >= 0.6:
        band = ("태깅 **높음** → LLM 0 아키텍처 유효. 코드가 셀을 집고 등식을 계산하면 된다(토큰≈0). "
                "루프 1 은 closure/crosscheck 엔진 구현으로 직행.")
    elif med_ar >= 0.3 or ppe5 >= 0.3:
        band = ("태깅 **중간** → 코드 우선 + LLM 폴백(표 한 장 단위). 잘 태깅된 표는 코드가, "
                "빈 표만 LLM 이 읽는다. 태깅 편차(회사·표 종류별)를 루프 1 에서 표별로 잰다.")
    else:
        band = ("태깅 **낮음** → 표 파서를 새로 짜야 함. 루프 계획 전면 재설계. "
                "roll-forward 를 <TR>/<TE> 위치·정렬로 복원하는 구조 파서가 선행 과제.")
    l1 = f"1) 연결주석 ACODE 태깅률 중앙값 ≈ {med_ar*100:.0f}%, 유형자산 5-코드 완비율 {ppe5*100:.0f}% → {band}"
    l2 = (f"2) 차입금은 잔액코드 이동표가 드물 수 있으나 IAS 7.44A '재무활동 부채변동' 주석이 "
          f"{n_any_finliab*100:.0f}% 에서 감지됨 → Q2 의 대체 출처가 실재. borrowings closure 는 "
          "이 주석 코드로 재설계 검토(RULES.yaml borrowings=UNRESOLVED 해소 방향).")
    l3 = ("3) 잔차는 회사가 아니라 우리 셀선택/조정항목 미비를 채점한다 → 루프 1 은 (a)기초·기말 셀을 "
          "ACONTEXT 로 정확 분리, (b)측정 4가 덤프한 '잔차 설명 후보 ACODE'를 조정항목으로 편입하는 "
          "순서로 등식 닫힘률을 올린다(유보율은 그 결과로만 내린다).")
    return [f"- {l1}", f"- {l2}", f"- {l3}"]


def main():
    key = os.environ.get("OPENDART_API_KEY", "")
    universe = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    client = DartClient(key, RAW_DIR, CACHE_DIR, PROJECT_ROOT, delay=0.2)

    results = []
    for i, rec in enumerate(universe["companies"], 1):
        print(f"[{i:2d}/{len(universe['companies'])}] {rec['name']} ({rec['stock_code']}) ...", flush=True)
        r = measure_company(rec, client)
        if "error" in r:
            print(f"     -> 실패: {r['error']}", flush=True)
        else:
            m1 = r["m1"]
            print(f"     -> 금액셀 {m1['money_cells']}, ACODE {m1['acode_rate'] and round(m1['acode_rate']*100,1)}%, "
                  f"유형5코드 {'O' if r['m4'].get('has_all_5_codes') else 'x'}", flush=True)
        results.append(r)

    OUT_JSON.write_text(json.dumps({"universe": universe, "results": results},
                                   ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    OUT_MD.write_text(render_report(results, universe), encoding="utf-8")
    ok = sum("error" not in r for r in results)
    print(f"\n완료: 성공 {ok}/{len(results)}. → {OUT_MD.name}, {OUT_JSON.name}")


if __name__ == "__main__":
    main()
