#!/bin/sh
# Preview the portfolio at http://localhost:8080 (macOS / Linux).
cd "$(dirname "$0")"
if command -v npm >/dev/null 2>&1; then
  [ -d node_modules ] || npm install
  exec npm start
elif command -v python3 >/dev/null 2>&1; then
  echo "Node.js not found. Serving the already-built _site folder instead."
  exec python3 -m http.server 8080 --directory _site
else
  echo "Install Node.js from https://nodejs.org, then run this again."
fi
