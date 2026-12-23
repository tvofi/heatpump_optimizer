#!/bin/bash
# pin_shard.sh <pr> <head40> <k> <n>: one mutation-pins shard, the measuring step of tests.yml's job, off GitHub.
# Pushes refs/heads/pins/<pr>-<head8>/<k>of<n> holding head, status, pins.json, survivors.txt, run-tail.txt. Changes nothing in the PR.
set -uo pipefail
pr=$1 head=$2 k=$3 n=$4; ref=refs/heads/pins/${pr}-${head:0:8}/${k}of${n}
git fetch -q --unshallow origin 2>/dev/null || true
git fetch -q --no-tags origin main "pull/${pr}/head" && git cat-file -e "${head}^{commit}" || { echo "PIN-FAIL fetch"; exit 2; }
w=$HOME/pin-wt; o=$HOME/pin-out; rm -rf "$o"; mkdir -p "$o"
[ -d "$w" ] || git worktree add -q --detach "$w" "$head" || exit 2
cd "$w" && git checkout -q --detach "$head" || exit 2
python3 tests/env_drift.py --install-merge-driver >/dev/null 2>&1
base=origin/main
git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com merge -q --no-edit origin/main || {
  git merge --abort; base=$(git merge-base origin/main "$head"); echo "main conflicts: measuring the head unmerged against $base"; }
echo "$head" > "$o/head"
python3 -c 'import json,sys; sys.path.insert(0,"tests"); import mutation_table as m; print(json.dumps(m.load_budgets()))' > "$HOME/ledger-before.json" || exit 2
git show "${PIN_SRC:?}:table-${pr}.txt" > "$HOME/mutation-table.txt" || { echo "PIN-FAIL no table"; exit 2; }  # the CI drive's own table
grep -E '^MUTATION TABLE REFUSED' "$HOME/mutation-table.txt" | cut -c1-160
if [ -n "${PIN_SITE:-}" ]; then
  python3 - --pin-killed --base "$base" --jobs 3 --budget-minutes 120 --shard 1/1 > "$HOME/pin-run.txt" 2>&1 <<'PY'
import os, sys
sys.path.insert(0, "tests")
import mutation_table as m
f, line = os.environ["PIN_SITE"].rsplit(":", 1)
m.pin_shard = lambda pool, k, n: [s for s in pool if s["file"] == f and s["line"] == int(line)]
sys.exit(m.main(sys.argv[1:]))
PY
else
python3 tests/mutation_table.py --pin-killed --base "$base" ${PIN_SCRIPTS:+--scripts "$PIN_SCRIPTS"} --jobs 3 --budget-minutes 260 --shard "$k/$n" > "$HOME/pin-run.txt" 2>&1
fi
echo "pin rc=$?"
python3 - "$HOME" "$o" <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, "tests")
import mutation_table as m
h, o = Path(sys.argv[1]), Path(sys.argv[2])
run = (h / "pin-run.txt").read_text()
status, added = m.measurement((h / "mutation-table.txt").read_text(), run, json.loads((h / "ledger-before.json").read_text()), m.load_budgets())
(o / "pins.json").write_text(json.dumps(added, indent=2)); (o / "status").write_text(status + "\n")
if status in ("measured", "skip-nothing-killed"):
    (o / "survivors.txt").write_text("".join(f"{x}\n" for x in m.survivor_sites(run)))
print(f"measure: {status}, {len(added)} anchor(s)")
PY
tail -60 "$HOME/pin-run.txt" | sed "s#$HOME#~#g" > "$o/run-tail.txt"
idx=$(mktemp -u); gd=$(git rev-parse --absolute-git-dir)
tree=$(cd "$o" && GIT_DIR=$gd GIT_WORK_TREE=$o GIT_INDEX_FILE=$idx sh -c 'git add -A -f . && git write-tree') || exit 2
c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "pins: #$pr shard $k/$n") || exit 2
git push -q origin "$c:$ref" && echo "PIN-DONE $ref $c"
