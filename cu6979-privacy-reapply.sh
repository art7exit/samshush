#!/bin/sh
# Reapply only selected CU6979 current-boot service masks after a restart.
# Persistent app flags are verified but never written by this wrapper.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
GROUP=${1:-all}
TV_IP=${2:-192.0.2.10}
CALLBACK_HOST=${3:-192.0.2.20}
HELPER_DIR="$ROOT/.local/cu6979-owner-helper"
SDB_BIN=${SDB:-}

case "$GROUP" in
    all|voice|smartthings|presence|screen-recognition|ads-analytics|tv-plus-health|analytics-context|optional-delivery|remote-support) ;;
    *) echo "Usage: $0 {all|voice|smartthings|presence|screen-recognition|ads-analytics|tv-plus-health|analytics-context|optional-delivery|remote-support} [TV_IP] [CALLBACK_HOST]" >&2; exit 2 ;;
esac
if [ "$#" -gt 3 ]; then
    echo "Usage: $0 {all|voice|smartthings|presence|screen-recognition|ads-analytics|tv-plus-health|analytics-context|optional-delivery|remote-support} [TV_IP] [CALLBACK_HOST]" >&2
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
export SDB="$SDB_BIN"

run_group() {
    group=$1
    echo "REAPPLYING CURRENT-BOOT MASKS: $group"
    if [ "$group" = voice ]; then
        uv run --project tools --locked tools/cu6979_frame.py \
            --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
            cu6979-voice-control reapply --owner-helper-dir "$HELPER_DIR"
    else
        uv run --python 3.13 --project tools --locked tools/frame.py \
            --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
            cu6979-privacy-control "$group" reapply --owner-helper-dir "$HELPER_DIR"
    fi
}

if [ "$GROUP" = all ]; then
    # analytics-context stays manual: its apply guard refuses while ipa.service
    # is active during boot, and a failure must not block later safe scopes.
    for group in voice smartthings presence screen-recognition ads-analytics tv-plus-health optional-delivery remote-support; do
        run_group "$group"
    done
else
    run_group "$GROUP"
fi
