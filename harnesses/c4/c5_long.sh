#!/usr/bin/env bash
# c4 D5 C5 harness: comment/docstring units holding a sentence over 40 words, in the
# twelve test files of chunk 4. Measured with tests/comment_ratchet.py:long_units (the
# repository's own C5 instrument over tools/audit/text_ledger.py units). Key: one count per
# unit (first long sentence), as long_units returns it.
# Usage: bash c5_long.sh <tree-root> [file ...]   prints per-file counts and RESULT.
set -euo pipefail
ROOT=${1:?tree root}; shift || true
FILES=("$@")
if [ ${#FILES[@]} -eq 0 ]; then
  FILES=(tests/comment_ratchet.py tests/config_flow_steps.py tests/coverage_ratchet.py tests/cycle_lane.py
         tests/debug_collect.py tests/delivery_status.py tests/deployment_shape.py tests/derive_closures.sh
         tests/doc_claims.py tests/dom_stub.mjs tests/dst_checks.py tests/features_actuation.py)
fi
cd "$ROOT"
PYTHONHASHSEED=0 python3 -I - "${FILES[@]}" <<'PY'
import sys
sys.path.insert(0, "tests"); sys.path.insert(0, "tools/audit")
import comment_ratchet as cr
tot = 0
for f in sys.argv[1:]:
    n = len(cr.long_units(f, open(f, encoding="utf-8").read()))
    print(f"FILE {f} long_units={n}")
    tot += n
print(f"RESULT long_units={tot}")
PY
