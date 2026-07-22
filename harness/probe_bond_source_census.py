"""BOND SOURCE FULL CENSUS — 사채 발행/상환을 대사 가능한 형태로 담은 DART 공시유형 전수 관측.

별도 방(Loop 16 후속). 판정 0·엔진 0·LLM 0. '가설 없는 관측'만 한다(codes-from-observation).
Loop 16 census 는 "상환 소스 0/30" 이라 했으나 그건 증권신고서(bdRs)+CF+report_nm 키워드만 봤다.
이 프로브는 DART 의 채무·사채 관련 구조화 API 를 전수로 훑어, '상환일·상환금액을 대사 가능한 형태'로
담은 유형이 실재하는지 확정한다.

관측 대상(회사당):
  A. detScritsIsuAcmslt (채무증권 발행실적, 사업보고서 주요정보) — 회차별 발행일·만기·권면·**상환여부(repy_at)**.
     ★ 발행실적은 회사마다 커버리지 창(당해년만 vs 3년)이 달라, 만기상환된 과거 회사채가 창 밖으로 빠진다.
       repy_at=상환 은 대개 전자단기사채/기업어음(연내 발행·상환)에 몰린다 → 회사채 만기상환은 계통적 누락.
  B. cprndNrdmpBlce (회사채 미상환잔액, 사업보고서) — 당기/전기 두 해를 받아 delta(상환 파생) 가용성 관측.
  C. 기타 미상환잔액(srtpd 단기사채·entrprs 기업어음·cndl 조건부자본·newCapl 신종자본) — 존재/합계.
  D. CB/BW/EB 발행결정(주요사항보고서 cvbdIsDecsn/bdwtIsDecsn/exbdIsDecsn) — 전환류 발행 보강.
  E. CF 발행/상환 + BS 사채잔액(fnlttSinglAcntAll) — Loop 16 로직 재사용. cf_repay = 유일한 직접 상환 소스(netted).
  F. list.json report_nm 상환/매입소각/조기상환 키워드 — 수시공시 상환 존재 관측(순수 관측 그룹핑).

핵심 대사 지표(회사별): '발행실적에 repy_at=상환 으로 잡힌 회사채 권면 합'(flagged) 대(對) 'CF 사채상환'(장부가,
netted) 대(對) '미상환잔액 delta 로 파생한 상환'. flagged << 나머지 면 → 구조화 상환 소스가 회사채 만기상환을
계통적으로 누락 → 잔액등식 독립 완독 불가. 이 판단은 데이터에서 파생하며 리포트 렌더러에 하드코딩하지 않는다.

report_nm/scrits_knd_nm 키워드 그룹핑은 판정을 구동하지 않는 harness 관측 예외(no-keyword-heuristics '관측 예외').

출력: --out 로 지정한 JSON(원자료). 여러 슬라이스로 나눠 돌린 뒤 render 로 병합해 census MD 를 만든다.
키: 환경변수 OPENDART_API_KEY(.env source). 캐시 우선·순차·간격(rate limit 방어).
사용:  python harness/probe_bond_source_census.py --out out/bond_census_slice1.json 현대건설 대한항공 ...
       (인자 없으면 기본 30사, --out 없으면 out/bond_source_census.json)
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

from src.fetch._opendart.financials import fetch_year, parse_amount, _rows       # noqa: E402
from src.fetch._opendart.notes_body import resolve_latest_business_report        # noqa: E402
from src.fetch.notes import StopConditionError, make_client                      # noqa: E402

UNIVERSE = PROJECT_ROOT / "harness" / "loop8_universe.json"

# Loop 16 과 동일 30사(사채 발행·상환 잦은 대/중 + 현대건설 필수). 슬라이스로 나눠 병렬 실행.
SAMPLE_30 = [
    "현대건설", "한국전력공사", "한국가스공사", "롯데지주", "CJ", "GS", "한화",
    "이마트", "신세계", "현대제철", "대한항공", "HMM", "롯데케미칼", "SK네트웍스",
    "코오롱", "현대로템", "GS건설", "대우건설", "DL이앤씨", "롯데쇼핑",
    "롯데칠성음료", "하이트진로", "대상", "LS", "케이씨씨", "두산",
    "한온시스템", "CJ대한통운", "현대백화점", "E1",
]

CF_ISSUE_TOK = ("IssuingBonds", "IssueOfBonds", "ProceedsFromBonds", "IssuingDebentures")
CF_REPAY_TOK = ("RepaymentsOfBonds", "RedemptionOfBonds", "RepaymentOfDebentures",
                "RedemptionOfDebentures")
BS_BOND_TOK = ("BondsIssued", "DebenturesIssued", "Bonds")
# report_nm 상환/발행 관측 그룹핑 토큰(순수 관측).
REDEEM_NM_TOK = ("상환", "만기", "원리금", "매입소각", "조기상환", "소각", "콜옵션")
ISSUE_NM_TOK = ("증권신고", "일괄신고", "발행실적", "채무증권")
# 발행실적에서 '회사채'로 볼 종류(전자단기사채·기업어음·신종자본증권 제외 — 잔액등식 대상은 회사채).
CORP_BOND_KND = "회사채"


def _load_universe_map():
    recs = json.loads(UNIVERSE.read_text(encoding="utf-8"))["companies"]
    return {r["name"]: r for r in recs}


def _year_window(base_year):
    return f"{base_year - 1}0101", f"{base_year}1231"


def _get(client, ep, params):
    """status 013(무자료)·기타 정상 반환. STOP 조건(010/011/800)은 상위로 전파."""
    res = client.get_json(ep + ".json", params, ep)
    return res["data"]


def _isu_year(row):
    s = (row.get("isu_de") or "").strip()
    return s[:4] if len(s) >= 4 and s[:4].isdigit() else None


def _is_summary_row(row):
    """발행실적 소계/합계행: 발행일 없음(isu_de='-') → 개별 사채 아님."""
    return (row.get("isu_de") or "-").strip() in ("", "-")


def _sum_won(rows, key):
    tot = 0
    for r in rows:
        v = r.get(key)
        if v is not None and str(v).lstrip("-").isdigit():
            tot += int(v)
    return tot


def measure_company(name, rec, client):
    out = {"name": name, "corp_code": rec["corp_code"], "tier": rec.get("tier"),
           "sector": rec.get("sector")}
    cc = rec["corp_code"]
    try:
        meta = resolve_latest_business_report(client, cc)
        base_year = meta["base_year"]
        out["base_year"] = base_year
    except Exception as e:  # noqa: BLE001
        out["status"] = "err_base"; out["err"] = f"{type(e).__name__}: {str(e)[:80]}"
        return out
    bgn, end = _year_window(base_year)

    # ── A. 채무증권 발행실적(detScritsIsuAcmslt) — 회차별 발행일·만기·권면·상환여부 ──
    try:
        d = _get(client, "detScritsIsuAcmslt",
                 {"corp_code": cc, "bsns_year": str(base_year), "reprt_code": "11011"})
        raw = d.get("list") or []
        rows = [r for r in raw if not _is_summary_row(r)]
        out["det_status"] = d.get("status")
        out["det_n"] = len(rows)
        repy = Counter((r.get("repy_at") or "").strip() for r in rows)
        knd = Counter((r.get("scrits_knd_nm") or "").strip() for r in rows)
        mth = Counter((r.get("isu_mth_nm") or "").strip() for r in rows)
        yrs = sorted({y for y in (_isu_year(r) for r in rows) if y})
        out["det_repy_counts"] = dict(repy)
        out["det_knd_counts"] = dict(knd)
        out["det_mth_counts"] = dict(mth)
        out["det_issue_years"] = yrs
        out["det_window_span"] = (int(yrs[-1]) - int(yrs[0]) + 1) if yrs else 0

        def _facv(r):
            return parse_amount(r.get("facvalu_totamt"))

        def _is_corp_bond(r):
            return CORP_BOND_KND in (r.get("scrits_knd_nm") or "")

        redeemed = [r for r in rows if (r.get("repy_at") or "").strip() == "상환"]
        redeemed_corp = [r for r in redeemed if _is_corp_bond(r)]
        issued_cur_corp = [r for r in rows
                           if _isu_year(r) == str(base_year) and _is_corp_bond(r)]
        out["det_n_redeemed_all"] = len(redeemed)
        out["det_n_redeemed_corpbond"] = len(redeemed_corp)
        out["det_flagged_redeem_all_won"] = str(sum(v for v in (_facv(r) for r in redeemed) if v is not None))
        out["det_flagged_redeem_corpbond_won"] = str(sum(v for v in (_facv(r) for r in redeemed_corp) if v is not None))
        out["det_issued_curyear_corpbond_won"] = str(sum(v for v in (_facv(r) for r in issued_cur_corp) if v is not None))
        # 상환플래그가 붙은 종류가 회사채인지 단기물인지 — 회사채 만기상환 커버 여부의 핵심 신호
        out["det_redeemed_knd_counts"] = dict(Counter((r.get("scrits_knd_nm") or "").strip() for r in redeemed))
    except StopConditionError:
        raise
    except Exception as e:  # noqa: BLE001
        out["det_status"] = "ERR"; out["det_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── B. 회사채 미상환잔액(cprndNrdmpBlce) — 당기/전기 합계로 delta ──
    try:
        def _sm_total(yr):
            c = _get(client, "cprndNrdmpBlce",
                     {"corp_code": cc, "bsns_year": str(yr), "reprt_code": "11011"})
            cl = c.get("list") or []
            tot = next((x for x in cl if (x.get("remndr_exprtn2") or "") == "합계"), None)
            # 합계행 없으면 공모/사모 개별합
            if tot is not None:
                return c.get("status"), parse_amount(tot.get("sm")), tot.get("stlm_dt")
            s = sum(v for v in (parse_amount(x.get("sm")) for x in cl) if v is not None) if cl else None
            return c.get("status"), s, (cl[0].get("stlm_dt") if cl else None)

        st_cur, sm_cur, dt_cur = _sm_total(base_year)
        st_pri, sm_pri, dt_pri = _sm_total(base_year - 1)
        out["cprnd_status"] = st_cur
        out["cprnd_sm_cur"] = str(sm_cur) if sm_cur is not None else None
        out["cprnd_sm_prior"] = str(sm_pri) if sm_pri is not None else None
        out["cprnd_dt_cur"] = dt_cur
        out["cprnd_dt_prior"] = dt_pri
        out["cprnd_delta"] = str(sm_cur - sm_pri) if (sm_cur is not None and sm_pri is not None) else None
    except StopConditionError:
        raise
    except Exception as e:  # noqa: BLE001
        out["cprnd_status"] = "ERR"; out["cprnd_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── C. 기타 미상환잔액(단기사채·기업어음·조건부·신종) — 존재/합계 ──
    for ep, tag in (("srtpdPsndbtNrdmpBlce", "srtpd"), ("entrprsBilScritsNrdmpBlce", "entrprs"),
                    ("cndlCaplScritsNrdmpBlce", "cndl"), ("newCaplScritsNrdmpBlce", "newcapl")):
        try:
            c = _get(client, ep, {"corp_code": cc, "bsns_year": str(base_year), "reprt_code": "11011"})
            cl = c.get("list") or []
            vals = [parse_amount(x.get("sm")) for x in cl]
            present = any(v is not None for v in vals)
            out[f"{tag}_present"] = present
            out[f"{tag}_sm"] = str(sum(v for v in vals if v is not None)) if present else None
        except StopConditionError:
            raise
        except Exception:  # noqa: BLE001
            out[f"{tag}_present"] = None

    # ── D. CB/BW/EB 발행결정(주요사항보고서) — 전환류 발행 보강 ──
    for ep, tag in (("cvbdIsDecsn", "cb"), ("bdwtIsDecsn", "bw"), ("exbdIsDecsn", "eb")):
        try:
            c = _get(client, ep, {"corp_code": cc, "bgn_de": bgn, "end_de": end})
            cl = c.get("list") or []
            out[f"{tag}_n"] = len(cl)
        except StopConditionError:
            raise
        except Exception:  # noqa: BLE001
            out[f"{tag}_n"] = None

    # ── F. list.json report_nm 상환/발행 관측 ──
    try:
        c = _get(client, "list", {"corp_code": cc, "bgn_de": bgn, "end_de": end,
                                  "page_no": 1, "page_count": 100})
        filings = c.get("list") or []
        out["list_n"] = len(filings)
        redeem_nm = sorted({f.get("report_nm", "") for f in filings
                            if any(t in (f.get("report_nm") or "") for t in REDEEM_NM_TOK)})
        issue_nm = sorted({f.get("report_nm", "") for f in filings
                           if any(t in (f.get("report_nm") or "") for t in ISSUE_NM_TOK)})
        out["n_redeem_disclosures"] = len(redeem_nm)
        out["redeem_disclosures"] = redeem_nm[:15]
        out["n_issue_disclosures"] = len(issue_nm)
        out["issue_disclosures"] = issue_nm[:15]
    except StopConditionError:
        raise
    except Exception as e:  # noqa: BLE001
        out["list_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    # ── E. CF 발행/상환 + BS 사채잔액(Loop 16 로직) ──
    try:
        data, status, _, _ = fetch_year(client, cc, base_year, "CFS")
        cf_issue, cf_repay, bs_bond = [], [], []
        if status == "000":
            for row in _rows(data):
                aid = row.get("account_id") or ""
                anm = row.get("account_nm") or ""
                sj = row.get("sj_div") or ""
                th = parse_amount(row.get("thstrm_amount"))
                fr = parse_amount(row.get("frmtrm_amount"))
                if sj == "CF" and any(t in aid for t in CF_ISSUE_TOK):
                    cf_issue.append({"won": str(th) if th is not None else None})
                if sj == "CF" and any(t in aid for t in CF_REPAY_TOK):
                    cf_repay.append({"won": str(th) if th is not None else None})
                if sj == "BS" and (("사채" in anm) or any(t in aid for t in BS_BOND_TOK)):
                    bs_bond.append({"end_won": str(th) if th is not None else None,
                                    "begin_won": str(fr) if fr is not None else None})
        out["cf_issue_won"] = str(_sum_won(cf_issue, "won"))
        out["cf_repay_won"] = str(abs(_sum_won(cf_repay, "won")))
        out["cf_issue_present"] = len(cf_issue) > 0
        out["cf_repay_present"] = len(cf_repay) > 0
        begin = _sum_won(bs_bond, "begin_won"); endv = _sum_won(bs_bond, "end_won")
        out["bs_bond_begin_won"] = str(begin)
        out["bs_bond_end_won"] = str(endv)
        out["bs_bond_present"] = len(bs_bond) > 0
        # BS 잔액 잔차로 파생한 상환(기초+발행−기말) — 순환(등식) 파생임을 명시
        cf_iss = _sum_won(cf_issue, "won")
        out["bs_implied_redeem_won"] = str(begin + cf_iss - endv) if (begin and endv) else None
    except StopConditionError:
        raise
    except Exception as e:  # noqa: BLE001
        out["fin_err"] = f"{type(e).__name__}: {str(e)[:80]}"

    out["status"] = "measured"
    return out


def main():
    args = sys.argv[1:]
    out_path = PROJECT_ROOT / "out" / "bond_source_census.json"
    if "--out" in args:
        i = args.index("--out")
        out_path = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    names = args or SAMPLE_30

    key = os.environ.get("OPENDART_API_KEY", "")
    if not key:
        print("OPENDART_API_KEY 없음 (.env source 로 주입). STOP")
        sys.exit(2)
    umap = _load_universe_map()
    client = make_client(key, delay=0.35)

    results = []
    for i, name in enumerate(names, 1):
        rec = umap.get(name)
        if not rec:
            print(f"[{i}/{len(names)}] {name}: 유니버스에 없음 — skip")
            results.append({"name": name, "status": "err_universe"})
            continue
        print(f"[{i}/{len(names)}] {name} ...", flush=True)
        try:
            r = measure_company(name, rec, client)
        except StopConditionError as e:
            print(f"  STOP: {e}")
            results.append({"name": name, "corp_code": rec["corp_code"], "status": "STOP",
                            "err": str(e)[:120]})
            if "인증" in str(e):
                break
            continue
        results.append(r)
        print(f"  det_n={r.get('det_n')} 상환flag={r.get('det_n_redeemed_all')}"
              f"(회사채{r.get('det_n_redeemed_corpbond')}) cf상환={r.get('cf_repay_present')}"
              f" 미상환delta={r.get('cprnd_delta')}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n→ {out_path}")


if __name__ == "__main__":
    main()
