#!/bin/bash
# Round 2 (run v4's review): plant one bug per solved v4 program, then
# review each mutant and clean program with sonnet, then with haiku.
cd "$(dirname "$0")"
export TASKS=tasks_v4
for step in plant review; do
  PAT_CONTEXT=guide+examples python3 harness/review.py $step v4-pat-guide-examples sonnet pat 6
  python3 harness/review.py $step v4-pyrs sonnet python,rust 6
done
PAT_CONTEXT=guide+examples python3 harness/review.py review v4-pat-guide-examples haiku pat 6
python3 harness/review.py review v4-pyrs haiku python,rust 6
echo ROUND2-DONE
