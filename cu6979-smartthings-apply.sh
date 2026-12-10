#!/bin/sh
# Apply the journaled SmartThings/Find integration controls for the validated CU6979.
# The frame.py command enforces the exact model, firmware, owner and helper checks.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
TV_IP=${1:-${TV_IP:-192.0.2.10}}
CALLBACK_HOST=${2:-${CALLBACK_HOST:-192.0.2.20}}
HELPER_DIR="$ROOT/.local/cu6979-owner-helper"
SDB_BIN=${SDB:-}

if [ "$#" -gt 2 ]; then
    echo "Usage: $0 [TV_IP] [CALLBACK_HOST]" >&2
    exit 2
fi

export UV_CACHE_DIR="$ROOT/.local/uv-cache"
export UV_PYTHON_INSTALL_DIR="$ROOT/.local/uv-python"
cd "$ROOT"

if [ -z "$SDB_BIN" ]; then
    CACHED_SDB="$HOME/.tizen-extension-platform/server/sdktools/data/tools/sdb"
    if [ -x "$CACHED_SDB" ]; then
        SDB_BIN=$CACHED_SDB
    else
        SDB_BIN=$(command -v sdb || true)
    fi
fi
if [ -z "$SDB_BIN" ] || [ ! -x "$SDB_BIN" ]; then
    echo "SDB not found; set SDB to the official Samsung sdb executable." >&2
    exit 2
fi
if ! command -v uv >/dev/null 2>&1; then
    echo "uv is required; install it before running this script." >&2
    exit 2
fi
if [ ! -f "$HELPER_DIR/manifest.json" ]; then
    if [ -e "$HELPER_DIR" ]; then
        echo "Incomplete helper directory exists: $HELPER_DIR" >&2
        echo "Inspect it before building a replacement; no files were removed." >&2
        exit 2
    fi
    python3 tools/cu6979_ownerexec.py --output "$HELPER_DIR"
fi

exec uv run --python 3.13 --project tools --locked tools/frame.py \
    --tv "$TV_IP" \
    --callback-host "$CALLBACK_HOST" \
    --sdb "$SDB_BIN" \
    cu6979-privacy-control smartthings apply \
    --owner-helper-dir "$HELPER_DIR"
