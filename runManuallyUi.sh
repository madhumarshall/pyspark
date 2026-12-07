#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$root"

python_cmd="${PYSPARK_MANUAL_PYTHON:-}"
if [ -z "$python_cmd" ]; then
    if command -v python3 >/dev/null 2>&1; then
        python_cmd="$(command -v python3)"
    elif command -v python >/dev/null 2>&1; then
        python_cmd="$(command -v python)"
    else
        echo "Python 3.10 or newer is required." >&2
        exit 1
    fi
fi

"$python_cmd" -c 'import sys; assert sys.version_info >= (3, 10)'
exec "$python_cmd" runManuallyUi.py "$@"
