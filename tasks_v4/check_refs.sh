#!/bin/sh
# Re-run every ref.py of this task set on its task.md examples and on every hidden test; diff stdout and exit code.
cd "$(dirname "$0")" && exec python3 ../tasks/check_refs.py "$PWD"
