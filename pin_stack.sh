#!/bin/bash
# pin_stack.sh <pr> <head40> <base40> <fetch-ref> <k> <n>: measure one shard of the unpinned sites <head> adds over <base>, the head below it in a stack.
# Unlike pin_shard.sh it merges nothing: the stacked head is measured as it is. Changes nothing in a pull request.
# Pushes refs/heads/handoff-wip/r12-pins-<pr>-<k>of<n>: head, base, status, pins.json (ledger rows), survivors.txt, run-tail.txt.
set -uo pipefail
pr=$1 head=$2 base=$3 src=$4 k=$5 n=$6; ref=refs/heads/handoff-wip/r12-pins-${pr}-${k}of${n}
git fetch -q --unshallow origin 2>/dev/null || true
git fetch -q --no-tags origin "$src" && git cat-file -e "${head}^{commit}" && git merge-base --is-ancestor "$base" "$head" || { echo "PIN-FAIL fetch"; exit 2; }
w=$HOME/pin-wt; o=$HOME/pin-out; rm -rf "$o"; mkdir -p "$o"
[ -d "$w" ] || git worktree add -q --detach "$w" "$head" || { echo "PIN-FAIL worktree"; exit 2; }
cd "$w" && git checkout -q --detach "$head" || { echo "PIN-FAIL checkout"; exit 2; }
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "$head" > "$o/head"; echo "$base" > "$o/base"
python3 -c 'import json,sys; sys.path.insert(0,"tests"); import mutation_table as m; print(json.dumps(m.load_budgets()))' > "$HOME/ledger-before.json" || { echo "PIN-FAIL ledger"; exit 2; }
python3 tests/mutation_table.py --base "$base" > "$HOME/mutation-table.txt" 2>&1  # static: refuses on the added sites and drives nothing
grep -E '^MUTATION TABLE REFUSED -- [0-9]+ unpinned site' "$HOME/mutation-table.txt" | cut -c1-170 || { tail -5 "$HOME/mutation-table.txt"; echo "PIN-FAIL no unpinned-site refusal"; exit 2; }
python3 tests/mutation_table.py --pin-killed --base "$base" --jobs 3 --budget-minutes 260 --shard "$k/$n" > "$HOME/pin-run.txt" 2>&1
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
grep -E '^PIN (KILLED|SHARD)|NOT RUN|UNPINNED|INCONCLUSIVE|REFUSED|already red' "$HOME/pin-run.txt" | cut -c1-300 > "$o/run-tail.txt"
tail -60 "$HOME/pin-run.txt" | sed "s#$HOME#~#g" >> "$o/run-tail.txt"
idx=$(mktemp -u); gd=$(git rev-parse --absolute-git-dir)
tree=$(cd "$o" && GIT_DIR=$gd GIT_WORK_TREE=$o GIT_INDEX_FILE=$idx sh -c 'git add -A -f . && git write-tree') || { echo "PIN-FAIL tree"; exit 2; }
c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "pins: #$pr shard $k/$n") || { echo "PIN-FAIL commit"; exit 2; }
git push -q --force origin "${c}:${ref}" && echo "PIN-DONE $ref $c" || echo "PIN-FAIL push"
