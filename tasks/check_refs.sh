#!/bin/sh
# Re-run every ref.py on its task.md examples and on every hidden test; diff stdout and exit code.
cd "$(dirname "$0")" && exec python3 check_refs.py
