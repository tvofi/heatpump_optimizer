# The repository's own scan, tests/closure.py no-copies, on each ref given; run from a clone.
export PYTHONPATH=tests/hastub
for r in "$@"; do
  d=$(mktemp -d); git archive "$r" | tar -x -C "$d"
  (cd "$d" && git init -q && git add -A && python3 tests/closure.py no-copies > out.txt 2>&1; rc=$?
   grep COPY-CLAIMED out.txt; echo "RESULT no_copies $r rc=$rc")
  rm -rf "${d:?}"
done
