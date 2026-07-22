#!/usr/bin/env bash
# disclosure-crosscheck 웹 실행기 — 실행하면 브라우저에서 회사 교차검증(재무제표·주석). macOS/Linux/Git Bash.
# 미리 돌려둔 캐시 회사는 키 없이 즉시. 새 회사만 OPENDART 키를 화면에서 입력.
set -euo pipefail
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then PY=python3
elif command -v python >/dev/null 2>&1; then PY=python
else
  echo "[!] Python 이 필요합니다. https://www.python.org/downloads/ 에서 설치 후 다시 실행하세요."; exit 1
fi

if ! "$PY" -c "import flask" >/dev/null 2>&1; then
  echo "[*] Flask 를 설치합니다 (최초 1회)..."
  "$PY" -m pip install flask
fi

echo "[*] 빈 포트를 자동으로 찾아 서버를 시작합니다(5000 충돌 없음). 브라우저가 자동으로 열립니다."
echo "    열리지 않으면 콘솔에 표시된 http://127.0.0.1:포트 주소를 직접 여세요. Ctrl+C 로 종료."
exec "$PY" app.py
