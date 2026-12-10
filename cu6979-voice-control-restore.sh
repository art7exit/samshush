#!/bin/sh
# Dedicated restore entry point; restores the voice group journal only.
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ "$#" -gt 2 ]; then
    echo "Usage: $0 [TV_IP] [CALLBACK_HOST]" >&2
    exit 2
fi
TV_IP=${1:-192.0.2.10}
CALLBACK_HOST=${2:-192.0.2.20}
exec "$ROOT/cu6979-voice-control.sh" restore "$TV_IP" "$CALLBACK_HOST"
