#!/bin/bash
# usage: mut.sh <wt> <name> <sed-expr>; applies to tests/replay.py line 409, runs controls, restores
cd "$1" || exit 9
sed -i "409$3" tests/replay.py
echo "== $2: $(sed -n 409p tests/replay.py | sed 's/^ *//')"
python3 "$(dirname "$0")/ctl.py" 2>&1 | tail -1
git checkout -q -- tests/replay.py
