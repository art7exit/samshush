#!/bin/sh
# Repeat the Samshush voice-control change on the validated Samsung GU43CU6979UXZG.
# The frame.py command enforces the exact model/build and OwnerExec manifest checks.
# It does not bypass compatibility checks or install a boot hook.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
OPERATION=${1:-apply}
TV_IP=${2:-${TV_IP:-192.0.2.10}}
CALLBACK_HOST=${3:-${CALLBACK_HOST:-192.0.2.20}}
HELPER_DIR="$ROOT/.local/cu6979-owner-helper"
SDB_BIN=${SDB:-}

usage() {
    echo "Usage: $0 [apply|reapply|status|runtime-restore|restore] [TV_IP] [CALLBACK_HOST]" >&2
    echo "Defaults: apply 192.0.2.10 192.0.2.20" >&2
    exit 2
}

case "$OPERATION" in
    apply|reapply|status|runtime-restore|restore) ;;
    -h|--help) usage ;;
    *) usage ;;
esac

if [ "$#" -gt 3 ]; then
    usage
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

# Build only into a fresh ignored .local directory. An incomplete helper is kept
# for inspection; this script will not delete or overwrite it.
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
    cu6979-voice-control "$OPERATION" \
    --owner-helper-dir "$HELPER_DIR"
