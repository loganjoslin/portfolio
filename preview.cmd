@echo off
rem Preview the portfolio at http://localhost:8080
cd /d "%~dp0"
where npm >nul 2>nul
if %errorlevel%==0 (
  if not exist node_modules (
    echo Installing build tools - first run only...
    call npm install
  )
  echo Starting the preview at http://localhost:8080 - press Ctrl+C to stop.
  start "" http://localhost:8080
  call npm start
  goto :eof
)
where python >nul 2>nul
if %errorlevel%==0 (
  echo Node.js not found. Serving the already-built _site folder instead.
  start "" http://localhost:8080
  python -m http.server 8080 --directory _site
  goto :eof
)
echo Neither Node.js nor Python was found.
echo Install Node.js from https://nodejs.org, then run this file again.
pause
