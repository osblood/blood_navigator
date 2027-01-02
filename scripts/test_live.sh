#!/usr/bin/env bash
# Uses the happs in the running programs of this Hero. Of `make test-live` and `hlab make test-live`, which build it first.
#   test_live.sh PROGRAM
set -euo pipefail
cd "$(dirname "$0")/.."
program=$(realpath "$1")
shopt -s nullglob
# One that does not start has nothing to say below, and that looks the same as good.
"$program" --version >/dev/null
! "$program" --check ../blood_*/services/*/happs2/* | grep -v "ADVICE\|^ok" || exit 1
python3 examples/test/tour_test.py --hnav "$program"
for t in walk control use terminal planner desktop books reader apps folder; do python3 "examples/test/${t}_test.py" "$program"; done
