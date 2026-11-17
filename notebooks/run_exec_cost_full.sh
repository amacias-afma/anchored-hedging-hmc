#!/bin/bash
# Lane runner for the execution-cost full recursion (exploratory). Usage: run_exec_cost_full.sh <V2|V4> [seeds...]
# Resumable: a seed whose CSV exists is skipped; each finished seed is committed and pushed.
cd "$(dirname "$0")/.." || exit 1
gen=$1; shift; seeds=${@:-0 1 2 3 4 5 6 7 8 9}
for s in $seeds; do
  f=notebooks/scratch_exec_cost_full_${gen}_s${s}.csv
  [ -f "$f" ] && { echo "$gen seed $s: exists, skip"; continue; }
  python3 notebooks/scratch_exec_cost_full.py "$f" "$gen" "$s" || { echo "$gen seed $s FAILED"; exit 1; }
  ( flock 9
    git add -f "$f" && git -c user.name="Alvaro Macias" -c user.email="amacias@afmaing.cl" commit -q -m "Execution-cost full recursion (exploratory, validation): $gen seed $s

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01MwAdy11KXYLWkecu4GeA8z" && git push -q
  ) 9>.git/exec_cost.lock
  echo "$gen seed $s committed"
done
echo "LANE $gen COMPLETE"
