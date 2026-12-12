#!/bin/sh
# Launch Quiet Home (the demo-player overlay container) on the validated CU6979
# through the temporary root route. sdb shell is closed on this retail firmware,
# so app_launcher must be invoked via frame.py, not `sdb shell`.
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
APP_ID=${1:-com.samsung.tv.demo-player}
TV_IP=${2:-192.0.2.10}
CALLBACK_HOST=${3:-192.0.2.20}
SDB_BIN=${SDB:-}
if [ -z "$SDB_BIN" ]; then
    CACHED_SDB="$HOME/.tizen-extension-platform/server/sdktools/data/tools/sdb"
    if [ -x "$CACHED_SDB" ]; then SDB_BIN=$CACHED_SDB; else SDB_BIN=$(command -v sdb || true); fi
fi
if [ -z "$SDB_BIN" ] || [ ! -x "$SDB_BIN" ] || ! command -v uv >/dev/null 2>&1; then
    echo "uv and the official Samsung sdb executable are required." >&2
    exit 2
fi
export UV_CACHE_DIR="$ROOT/.local/uv-cache"
export UV_PYTHON_INSTALL_DIR="$ROOT/.local/uv-python"
cd "$ROOT"
"$SDB_BIN" connect "$TV_IP:26101" >/dev/null 2>&1 || true
exec uv run --project tools --locked tools/cu6979_frame.py \
    --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
    cu6979-launch --app-id "$APP_ID"
