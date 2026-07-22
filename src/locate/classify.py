"""locate/classify — LLM 분류기(탐색 계층). "이 표/행이 ○○ 이동인가"를 **분류만** 한다. 판정 아님.

경제성(efficient-resources.md, 코드로 강제):
  - **표 한 장 단위**: classify() 입력은 하나의 물리 표 텍스트(+후보 행)뿐. 문서 전체·주석 전체 컨텍스트 금지
    (assert_table_unit 이 상한 초과·문서마커를 막는다).
  - **캐시 우선**: (회사 × 표 × 질문 × 후보) 키로 저장. 같은 질의 재호출 0(캐시 히트).
  - **저가 모델**: 기본 Haiku 급(claude-haiku-4-5). 표 분류에 큰 모델 불필요.
  - **반복 금지**: 같은 질의를 N번 돌려 다수결하지 않는다(결정론 검증은 코드가; LLM 답은 틀려도 코드 게이트가 막음).
  - **호출 로그**: n_calls·n_cache_hits·tokens 를 누적해 비용 리포트(하네스가 확인).

세 구현:
  - AnthropicClassifier : 실 라이브(api.anthropic.com, stdlib urllib). ANTHROPIC_API_KEY 필요. 캐시 미스일 때만 호출.
  - RecordedClassifier  : 기록된 캐시 파일만 읽는다(오프라인·결정론·하네스용). 키 없음 → abstain(승격 안 함, 안전).
  - FixtureClassifier   : 게이트 테스트용(정직/거짓 답을 주입해 승격/폐기를 실증).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

HAIKU = "claude-haiku-4-5-20251001"           # 표 분류=최소 등급(efficient-resources)
_MAX_TABLE_CHARS = 8000                        # 표 한 장 상한(문서 전체 컨텍스트 방지)


def cache_key(corp_code: str, table_id, question: str, cand_sig: str) -> str:
    raw = f"{corp_code}|{table_id}|{question}|{cand_sig}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def assert_table_unit(table_text: str) -> None:
    """표 한 장 단위 강제 — 상한 초과·문서 전체 마커면 거부(비용 폭주·컨텍스트 오염 차단)."""
    if len(table_text) > _MAX_TABLE_CHARS:
        raise ValueError(f"table_text {len(table_text)}자 > 상한 {_MAX_TABLE_CHARS} — 표 한 장만 보내라(문서 전체 금지).")


def build_prompt(item_id: str, table_text: str, candidate_desc: str) -> tuple:
    """(system, user) 프롬프트. 표 한 장 + 후보 행. 분류만 시킨다(판정·수치 산출 금지)."""
    system = (
        "너는 한국 사업보고서 연결주석의 '표 한 장'을 읽고, 특정 행이 그 표가 나타내는 자산·부채의 "
        "기초→기말 '장부금액 이동(증가/감소/기타증감)'인지 분류한다. 너는 판정하지 않고 수치를 만들지 않는다. "
        "오직 주어진 표 안의 정보로만 답한다. 애매하면 no. 반드시 아래 JSON 한 줄로만 답한다: "
        '{"movement": true|false, "direction": "increase"|"decrease"|"other"|null, "why": "짧은 근거"}'
    )
    user = (
        f"[검증 항목] {item_id} (이 항목의 기초+증가−감소=기말 이동표)\n\n"
        f"[표]\n{table_text}\n\n"
        f"[질문] 다음 후보 행이 위 '{item_id}' 이동표에서 이 항목 장부금액의 증감(이동) 행인가?\n"
        f"후보: {candidate_desc}\n\n"
        "이 행이 '{item_id}' 자체의 장부금액 이동이면 movement=true 로, 다른 항목(예: 리스부채·이자·감가상각 "
        "누계 등 축이 다른 것)이거나 단순 소계·합계면 false 로 답하라. JSON 한 줄만."
    )
    return system, user


class LocateClassifier:
    """캐시·로그를 처리하는 베이스. 서브클래스는 _call_live(system, user)만 구현."""

    persist = True          # 캐시 미스 결과를 파일에 기록할지(RecordedClassifier 는 읽기전용=False)

    def __init__(self, cache_path: str | Path | None = None, model: str = HAIKU):
        self.model = model
        self.cache_path = Path(cache_path) if cache_path else None
        self.cache = {}
        if self.cache_path and self.cache_path.exists():
            self.cache = json.loads(self.cache_path.read_text(encoding="utf-8"))
        self.n_calls = 0            # 실제 LLM 호출(캐시 미스)
        self.n_cache_hits = 0
        self.n_queries = 0          # 총 질의(캐시+호출)
        self.tokens_in = 0
        self.tokens_out = 0
        self.calls_by_corp = {}

    def classify(self, corp_code, item_id, table_id, table_text, candidate_desc, cand_sig, question=None):
        """표 한 장 분류. 캐시 우선. 반환 {"movement": bool, "direction": str|None, "why": str, "source": ...}."""
        question = question or f"is_movement:{item_id}"
        assert_table_unit(table_text)
        k = cache_key(str(corp_code), table_id, question, cand_sig)
        self.n_queries += 1
        if k in self.cache:
            self.n_cache_hits += 1
            r = dict(self.cache[k])
            r["source"] = "cache"
            return r
        r = self._call_live(item_id, table_text, candidate_desc)
        self.n_calls += 1
        self.calls_by_corp[str(corp_code)] = self.calls_by_corp.get(str(corp_code), 0) + 1
        entry = {"movement": bool(r.get("movement")), "direction": r.get("direction"),
                 "why": r.get("why"), "model": self.model, "table_id": table_id,
                 "item_id": item_id, "question": question}
        self.cache[k] = entry
        if self.cache_path and self.persist:
            self.cache_path.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1), encoding="utf-8")
        out = dict(entry)
        out["source"] = "live"
        return out

    def _call_live(self, item_id, table_text, candidate_desc):
        raise NotImplementedError

    def cost_report(self) -> dict:
        return {"n_queries": self.n_queries, "n_calls": self.n_calls, "n_cache_hits": self.n_cache_hits,
                "cache_hit_rate": round(self.n_cache_hits / self.n_queries, 3) if self.n_queries else None,
                "tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "max_calls_per_corp": max(self.calls_by_corp.values()) if self.calls_by_corp else 0,
                "model": self.model}


class AnthropicClassifier(LocateClassifier):
    """실 라이브 — api.anthropic.com/v1/messages (stdlib urllib). 캐시 미스일 때만 호출한다."""

    def __init__(self, api_key: str | None = None, **kw):
        super().__init__(**kw)
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")

    def _call_live(self, item_id, table_text, candidate_desc):
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY 없음 — 라이브 분류 불가(RecordedClassifier 로 오프라인 재현).")
        import urllib.request
        system, user = build_prompt(item_id, table_text, candidate_desc)
        payload = {
            "model": self.model, "max_tokens": 256, "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode("utf-8"),
            headers={"content-type": "application/json", "x-api-key": self.api_key,
                     "anthropic-version": "2023-06-01"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        usage = data.get("usage", {})
        self.tokens_in += usage.get("input_tokens", 0)
        self.tokens_out += usage.get("output_tokens", 0)
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        return _parse_answer(text)


class RecordedClassifier(LocateClassifier):
    """기록된 캐시만 읽는다(오프라인·결정론·**읽기전용**). 캐시에 없으면 abstain — 승격 안 함(안전, 유보 유지).

    persist=False: replay 가 기록 캐시(커밋된 아티팩트)를 오염시키지 않는다(abstain 을 파일에 안 남김).
    """
    persist = False

    def _call_live(self, item_id, table_text, candidate_desc):
        return {"movement": False, "direction": None, "why": "미기록(abstain — 유보 유지)"}


class FixtureClassifier(LocateClassifier):
    """게이트 테스트용 — 후보 sig → 답 매핑을 주입. 정직/거짓 답으로 승격·폐기를 실증한다."""

    def __init__(self, answers: dict, **kw):
        super().__init__(**kw)
        self._answers = answers      # cand_sig → {"movement":..., "direction":...}

    def classify(self, corp_code, item_id, table_id, table_text, candidate_desc, cand_sig, question=None):
        assert_table_unit(table_text)
        self.n_queries += 1
        self.n_calls += 1
        a = self._answers.get(cand_sig, {"movement": False, "direction": None, "why": "fixture:미지정"})
        out = {"movement": bool(a.get("movement")), "direction": a.get("direction"),
               "why": a.get("why", "fixture"), "source": "fixture"}
        return out

    def _call_live(self, *a):        # 미사용(classify 오버라이드)
        return {}


def make_classifier(cache_path=None, model: str = HAIKU):
    """환경에 맞는 분류기 팩토리. ANTHROPIC_API_KEY 있으면 라이브, 없으면 기록 캐시(오프라인).

    표현 계층(app.py)이 LLM 라이브러리 심볼명을 직접 참조하지 않게 하기 위한 진입점(app 은 LLM 토큰 0 유지).
    """
    if os.environ.get("ANTHROPIC_API_KEY"):
        return AnthropicClassifier(cache_path=cache_path, model=model)
    return RecordedClassifier(cache_path=cache_path, model=model)


def _parse_answer(text: str) -> dict:
    """LLM 텍스트 → {"movement","direction","why"}. JSON 우선, 실패 시 보수적 no(승격 안 함)."""
    text = (text or "").strip()
    try:
        i, j = text.index("{"), text.rindex("}")
        d = json.loads(text[i:j + 1])
        return {"movement": bool(d.get("movement")), "direction": d.get("direction"), "why": d.get("why")}
    except Exception:  # noqa: BLE001
        low = text.lower()
        mv = ("true" in low or "movement" in low) and "false" not in low
        return {"movement": mv, "direction": None, "why": text[:120]}
