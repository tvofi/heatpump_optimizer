#!/usr/bin/env bash
# c4 D5 C2 harness over chunk 4's twelve test files: sums unresolved_refs.sh per file.
# Key: one count per (file, unit line, unresolved path / commit id / helper name).
# Usage: bash c2_all.sh <tree-root>
set -euo pipefail
ROOT=${1:?root}; H=$(cd "$(dirname "$0")" && pwd)
tot=0
for f in tests/comment_ratchet.py tests/config_flow_steps.py tests/coverage_ratchet.py tests/cycle_lane.py \
         tests/debug_collect.py tests/delivery_status.py tests/deployment_shape.py tests/derive_closures.sh \
         tests/doc_claims.py tests/dom_stub.mjs tests/dst_checks.py tests/features_actuation.py; do
  extra=(); [ "$f" = tests/config_flow_steps.py ] && extra=(_entity)
  out=$(bash "$H/unresolved_refs.sh" "$ROOT" "$f" "${extra[@]}")
  echo "$out" | grep -v '^RESULT' || true
  n=$(echo "$out" | sed -n 's/^RESULT unresolved_refs=//p'); tot=$((tot + n))
done
echo "RESULT unresolved_refs=$tot"
