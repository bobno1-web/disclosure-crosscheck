#!/usr/bin/env bash
# disclosure-crosscheck — 키 없이 재현되는 채점 실행(경로 A). macOS/Linux/Git Bash.
# 저장된 판정 캐시(out/loop*_judgments.json, 공개 DART 파생)에서 결정론 재파생 — API 키 불필요.
# 원본 라이브 실행(경로 B)은 README 참고(.env 의 OPENDART_API_KEY 만 필요 — 배관은 저장소에 편입돼 있다).
set -euo pipefail
cd "$(dirname "$0")"
python harness/grade_loop12.py
