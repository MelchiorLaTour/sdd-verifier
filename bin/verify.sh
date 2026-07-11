#!/usr/bin/env bash
# SDD Lane-1 runner: run every check named in the manifest, print per-line
# PASS/FAIL, then the lane verdict. FAIL = any script failed (deterministic,
# non-negotiable). Usage: verify.sh <manifest.json>
set -u
[ $# -eq 1 ] || { echo "usage: verify.sh <manifest.json>" >&2; exit 2; }
dir="$(cd "$(dirname "$0")" && pwd)"
fail=0
for c in dates arithmetic format house; do
  python3 "$dir/check_$c.py" "$1" || fail=1
done
echo "----"
if [ "$fail" -eq 0 ]; then echo "LANE1: PASS"; else echo "LANE1: FAIL"; fi
exit "$fail"
