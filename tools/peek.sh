#!/usr/bin/env bash
# Render one frame to a PNG for a quick look: tools/peek.sh <frame path> <w> <h> <out.png> [scale]
set -euo pipefail
P=$(mktemp -d /tmp/voio-peek-XXXX)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$P" --no-first-run \
  --no-default-browser-check --disable-background-networking --allow-file-access-from-files --force-device-scale-factor="${5:-1}" \
  --window-size="$2,$3" --virtual-time-budget=3000 --screenshot="$4" "file://$1" >/dev/null 2>&1
rm -rf "$P"
