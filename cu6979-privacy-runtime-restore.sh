#!/bin/sh
# Restore only selected CU6979 current-boot service masks; app flags stay as-is.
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
    echo "Owner helper is missing: $HELPER_DIR; run a reviewed apply wrapper first." >&2
    exit 2
fi
export SDB="$SDB_BIN"

restore_group() {
    group=$1
    echo "RESTORING CURRENT-BOOT MASKS: $group"
    if [ "$group" = voice ]; then
        uv run --project tools --locked tools/cu6979_frame.py \
            --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
            cu6979-voice-control runtime-restore --owner-helper-dir "$HELPER_DIR"
    else
        uv run --python 3.13 --project tools --locked tools/frame.py \
            --tv "$TV_IP" --callback-host "$CALLBACK_HOST" --sdb "$SDB_BIN" \
            cu6979-privacy-control "$group" runtime-restore --owner-helper-dir "$HELPER_DIR"
    fi
}

if [ "$GROUP" = all ]; then
    for group in remote-support optional-delivery analytics-context tv-plus-health ads-analytics screen-recognition presence smartthings voice; do
        restore_group "$group"
    done
else
    restore_group "$GROUP"
fi
