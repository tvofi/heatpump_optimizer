#!/bin/bash
# fails.sh <dir> <script...>: FAIL lines and a fatal traceback's tail
D=$1; shift; for s in "$@"; do echo "== $s"; grep -E '^\s*FAIL' $D/$s.log | cut -c1-420; tail -1 $D/$s.log | grep -E 'Error' && grep -n 'tests/'$s'.py", line\|tests/.*line' $D/$s.log | tail -2; done
