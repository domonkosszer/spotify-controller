#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${BASE_URL:-http://127.0.0.1:8088}"
header=()
if [[ -n "${SPOTIFY_BRIDGE_API_KEY:-}" ]]; then
  header=(-H "X-API-Key: ${SPOTIFY_BRIDGE_API_KEY}")
fi
curl -fsS "$BASE_URL/health"; echo
curl -fsS "${header[@]}" "$BASE_URL/status"; echo
curl -fsS "${header[@]}" "$BASE_URL/devices"; echo
