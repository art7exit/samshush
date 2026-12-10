#!/bin/sh
# Apply one reviewed CU6979 privacy group through frame.py's exact-target checks.
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
GROUP=${1:-}
TV_IP=${2:-192.0.2.10}
CALLBACK_HOST=${3:-192.0.2.20}
HELPER_DIR="$ROOT/.local/cu6979-owner-helper"
SDB_BIN=${SDB:-}

case "$GROUP" in
    smartthings|sound-sensor|presence|screen-recognition|ads-analytics|tv-entertainment|tv-plus-health|gaming-backend|analytics-context|optional-delivery|remote-support) ;;
    *) echo "Usage: $0 {smartthings|sound-sensor|presence|screen-recognition|ads-analytics|tv-entertainment|tv-plus-health|gaming-backend|analytics-context|optional-delivery|remote-support} [TV_IP] [CALLBACK_HOST]" >&2; exit 2 ;;
esac
if [ "$#" -gt 3 ]; then
    echo "Usage: $0 {smartthings|sound-sensor|presence|screen-recognition|ads-analytics|tv-entertainment|tv-plus-health|gaming-backend|analytics-context|optional-delivery|remote-support} [TV_IP] [CALLBACK_HOST]" >&2
    exit 2
fi

export UV_CACHE_DIR="$ROOT/.local/uv-cache"
export UV_PYTHON_INSTALL_DIR="$ROOT/.local/uv-python"
cd "$ROOT"
if [ -z "$SDB_BIN" ]; then
    CACHED_SDB="$HOME/.tizen-extension-platform/server/sdktools/data/tools/sdb"
    if [ -x "$CACHED_SDB" ]; then SDB_BIN=$CACHED_SDB; else SDB_BIN=$(command -v sdb || true); fi
fi
if [ -z "$SDB_BIN" ] || [ ! -x "$SDB_BIN" ] || ! command -v uv >/dev/null 2>&1; then
    echo "uv and the official Samsung sdb executable are required." >&2
    exit 2
fi
if [ ! -f "$HELPER_DIR/manifest.json" ]; then
    if [ -e "$HELPER_DIR" ]; then
        echo "Incomplete helper directory exists: $HELPER_DIR; inspect it before rebuilding." >&2
        exit 2
    fi
    python3 tools/cu6979_ownerexec.py --output "$HELPER_DIR"
fi

exec uv run --python 3.13 --project tools --locked tools/frame.py \
    --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
    cu6979-privacy-control "$GROUP" apply --owner-helper-dir "$HELPER_DIR"
