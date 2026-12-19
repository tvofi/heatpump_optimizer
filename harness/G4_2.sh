#!/bin/bash
# G4_2 -- is app_push.sh's "refusing to push main" refusal pinned by its own --self-test?
# Run from the tree root:  bash <path>/G4_2.sh
# Count key: the exit status of `bash tools/pr/app_push.sh --self-test` with the line
#   [ "$br" != "main" ] || die "refusing to push main: ..."
# replaced by `:`. RESULT main_refusal_mutant_killed=1 when the self-test goes red, 0 when green.
# Also prints which refusal the self-test's `mainbr` case actually met (its stderr), from a direct run
# against the same stubs. The file is mutated in place and restored by an EXIT trap.
set -u
f=tools/pr/app_push.sh
bak=$(mktemp); cp -p "$f" "$bak"; sum=$(sha256sum < "$f")
trap 'cp -p "$bak" "$f"; rm -f "$bak"; [ "$(sha256sum < "$f")" = "$sum" ] || echo "RESTORE FAILED" >&2' EXIT
export PYTHONPATH=tests/hastub
n=$(grep -c '^  \[ "\$br" != "main" \] || die "refusing to push main' "$f")
[ "$n" = 1 ] || { echo "anchor not found ($n)"; exit 2; }
sed -i 's/^  \[ "\$br" != "main" \] || die "refusing to push main.*$/  : # MUTANT: main refusal removed/' "$f"
out=$(bash "$f" --self-test 2>&1); mut=$?
echo "$out" | grep -E "pushing main|^app_push self-test:" 
echo "RESULT main_refusal_mutant_killed=$([ "$mut" -ne 0 ] && echo 1 || echo 0)"
