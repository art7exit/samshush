#!/bin/sh
# Restore the exact Home route recorded before CU6979 assignment.
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
TV_IP=${1:-192.0.2.10}
CALLBACK_HOST=${2:-192.0.2.20}
SDB_BIN=${SDB:-}
if [ "$#" -gt 2 ]; then
    echo "Usage: $0 [TV_IP] [CALLBACK_HOST]" >&2
    exit 2
fi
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
exec uv run --python 3.13 --project tools --locked tools/cu6979_frame.py \
    --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
    cu6979-home-route restore
