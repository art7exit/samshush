#!/bin/sh
# Manage CU6979's exact-build, reversible runtime-mask boot reapplication hook.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
OPERATION=${1:-status}
TV_IP=${2:-192.0.2.10}
CALLBACK_HOST=${3:-192.0.2.20}
SDB_BIN=${SDB:-}

usage() {
    echo "Usage: $0 [install|status|run|remove] [TV_IP] [CALLBACK_HOST]" >&2
    echo "Defaults: status 192.0.2.10 192.0.2.20" >&2
    exit 2
}
case "$OPERATION" in
    install|status|run|remove) ;;
    -h|--help) usage ;;
    *) usage ;;
esac
if [ "$#" -gt 3 ]; then usage; fi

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

exec uv run --project tools --locked tools/cu6979_frame.py \
    --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
    cu6979-startup "$OPERATION"
