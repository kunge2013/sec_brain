#!/bin/bash
# Capture - Quick Note Capture Shell Wrapper

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/capture.py"

if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "Error: capture.py not found at $PYTHON_SCRIPT"
    exit 1
fi

python3 "$PYTHON_SCRIPT" "$@"
