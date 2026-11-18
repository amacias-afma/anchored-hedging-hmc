#!/bin/bash
# Lane runner for the stability study (exploratory). Usage: run_stability.sh <V2|V4> seeds...
# Resumable: a seed whose files exist is skipped; each finished seed is committed and pushed.
cd "$(dirname "$0")/.." || exit 1
gen=$1; shift
for s in "$@"; do
  p=notebooks/scratch_stability_${gen}_s${s}
  [ -f "${p}_metrics.csv" ] && { echo "$gen seed $s: exists, skip"; continue; }
  python3 notebooks/scratch_stability.py "$p" "$gen" "$s" || { echo "$gen seed $s FAILED"; exit 1; }
  ( flock 9
    git add -f "${p}_metrics.csv" "${p}_hedge.csv" && git -c user.name="Alvaro Macias" -c user.email="amacias@afmaing.cl" commit -q -m "Stability study (exploratory, validation): $gen seed $s

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01MwAdy11KXYLWkecu4GeA8z" && git pull -q --rebase && git push -q
  ) 9>.git/exec_cost.lock
  echo "$gen seed $s committed"
done
echo "LANE $gen $* COMPLETE"
