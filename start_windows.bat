@echo off
chcp 65001 >nul
REM disclosure-crosscheck 웹 실행기 — 더블클릭하면 브라우저에서 회사 교차검증(재무제표·주석).
REM 미리 돌려둔 캐시 회사는 키 없이 즉시. 새 회사만 OPENDART 키를 화면에서 입력.
REM 포트는 app.py 가 빈 포트를 자동으로 찾아 띄운다(5000 고정 아님 → 다른 프로젝트와 충돌 0).
REM 특정 포트를 강제하려면:  set PORT=8123  후 실행.
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [!] Python 이 필요합니다. https://www.python.org/downloads/ 에서 설치 후 다시 실행하세요.
  pause
  exit /b 1
)

python -c "import flask" >nul 2>nul
if errorlevel 1 (
  echo [*] Flask 를 설치합니다 ^(최초 1회^)...
  python -m pip install flask
)

echo [*] 빈 포트를 자동으로 찾아 서버를 시작합니다(5000 충돌 없음). 브라우저가 자동으로 열립니다.
echo     열리지 않으면 아래 콘솔에 표시된 http://127.0.0.1:포트 주소를 직접 여세요. 이 창을 닫으면 서버가 종료됩니다.
python app.py
pause
