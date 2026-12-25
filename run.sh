#!/usr/bin/env bash
# D1 replay pair: is batch D1's planner slower than main's (ciproxy-d1-replay-q2).
# Started detached; publishes RESULT.md to refs/heads/ciproxy/d1-replay-q2 after every run.
set -u
R=<repo>
W=<work>
OUT=$W/out
RES=$W/res
MAIN=381da76e7e8f303993c2fafa6b79775b8ae1e422
D=32ae616ba0b6417f140332b352d3b14cf1afbd12
REF=refs/heads/ciproxy/d1-replay-q2
export PYTHONPATH=tests/hastub
mkdir -p "$OUT"

# planned steps, in order, with their exact labels; rc is filled as each runs
PLANNED=(
  "warm-up D import"
  "warm-up D run (synthetic-dhw-only, discarded)"
  "warm-up MAIN import"
  "warm-up MAIN run (synthetic-dhw-only, discarded)"
  "run 1: D install-away"
  "run 2: MAIN install-away"
  "run 3: D synthetic-dhw-only"
  "run 4: MAIN synthetic-dhw-only"
)
declare -A RC=()
NOTE_EXTRA=""
PUBLISHED_FINAL=0

sanitize() {
  sed -i -e "s#$W#<work>#g" -e "s#$R#<repo>#g" -e "s#<tmp> '\"]*#<tmp>#g" \
         -e "s#<home>#<home>#g" -e "s#<home>#<home>#g" -e "s#/Users/[a-z][^ '\"]*#<home>#g" "$1"
}

path_hits() {
  grep -rnE '/tmp/[a-z]+-[0-9]+/|/home/[a-z]|<home>/|/Users/[a-z]' "$RES" --exclude-dir=.git --exclude=.git | wc -l
}

figures_row() {  # run-name fixture tree
  local name=$1 fx=$2 tree=$3 rc=${RC[$1]:-NOT RUN}
  if [ ! -e "$OUT/$name.log" ]; then
    echo "| $name | $fx | $tree | $rc | | | | | |"; return
  fi
  python3 -I "$W/parse.py" "$OUT/$name.log" "$(cat "$OUT/$name.rc" 2>/dev/null || echo na)" > "$OUT/$name.json"
  python3 -I - "$OUT/$name.json" "$name" "$fx" "$tree" <<'PY'
import json, sys
j = json.load(open(sys.argv[1])); name, fx, tree = sys.argv[2:5]
f = lambda x: "null" if x is None else (f"{x:.6g}" if isinstance(x, float) else str(x))
sc = "; ".join(f"{k}={v}" for k, v in j["solver_counters"].items()) or "none in record"
print(f"| {name} | {fx} | {tree} | {j['rc']} | {f(j['cpu_ratio'])} | {f(j['loop_cpu_ratio'])} | {f(j['ref_ms'])} | {f(j['loop_ref_ms'])} | {sc} |")
PY
}

ratios() {
  python3 -I - "$OUT" <<'PY'
import json, os, sys
out = sys.argv[1]
def get(r):
    p = os.path.join(out, r + ".json")
    return json.load(open(p)) if os.path.exists(p) else None
for fx, d, m in (("install-away", "run1", "run2"), ("synthetic-dhw-only", "run3", "run4")):
    a, b = get(d), get(m)
    if not a or not b:
        print(f"- {fx}: NOT RUN (one of the pair has no figures)"); continue
    def ratio(k):
        if a[k] is None or b[k] is None or not b[k]:
            return "null"
        return f"{a[k] / b[k]:.4f}"
    print(f"- {fx}: cpu_ratio D/MAIN = {ratio('cpu_ratio')}; loop_cpu_ratio D/MAIN = {ratio('loop_cpu_ratio')}")
PY
}

publish() {  # $1 = verdict line text
  local v=$1
  rm -rf "$RES/raw"; mkdir -p "$RES/raw"
  cp "$OUT"/*.log "$OUT"/*.rc "$OUT"/*.json "$RES/raw/" 2>/dev/null
  for f in "$RES"/raw/*; do [ -f "$f" ] && sanitize "$f"; done
  cp "$W/run.sh" "$W/parse.py" "$RES/"; sanitize "$RES/run.sh"; sanitize "$RES/parse.py"
  {
    echo "VERDICT: $v"
    echo
    echo "# ciproxy-d1-replay-q2: is batch D1's planner slower than main's"
    echo
    echo "- D (head, #4923 batch D1): $D"
    echo "- MAIN (target): $MAIN"
    echo "- origin/main at fetch: $(git -C "$R" rev-parse --short origin/main 2>/dev/null)"
    echo "- tree D: $(git -C "$R" rev-parse "$D^{tree}" 2>/dev/null)  tree MAIN: $(git -C "$R" rev-parse "$MAIN^{tree}" 2>/dev/null)"
    echo "- python: $(python3 --version 2>&1); numpy $(python3 -c 'import numpy;print(numpy.__version__)' 2>&1)"
    echo
    echo "## Planned commands (rc, or NOT RUN)"
    echo
    for p in "${PLANNED[@]}"; do echo "- $p: rc=${RC[$p]:-NOT RUN}"; done
    echo
    echo "## Figures"
    echo
    echo "| run | fixture | tree | rc | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms | solver/evaluation counters |"
    echo "|---|---|---|---|---|---|---|---|---|"
    figures_row run1 install-away D
    figures_row run2 install-away MAIN
    figures_row run3 synthetic-dhw-only D
    figures_row run4 synthetic-dhw-only MAIN
    echo
    echo "## D/MAIN ratios, same fixture"
    echo
    ratios
    echo
    echo "## Notes"
    echo
    echo "- Warm-up runs are discarded from the record; their raw output is kept in raw/."
    echo "- Exit 1 from a run is expected and is data: the record is still read."
    echo "- Each run prints one JSON record behind the marker line <<<replay-json>>>; the full output of every run is in raw/."
    echo "- Figures are read by key name anywhere in the record; null means the key is absent. Solver/evaluation counters are listed only where the record holds a matching key."
    echo "- Environment: the canonical CI setup approximated on this box (python 3.14.7, numpy, PYTHONPATH=tests/hastub). This is not a CI runner."
    echo "- The red-history lint was not read on this box (boxlint skip line); it is read once per head before the merge."
    echo "- One pair per fixture on one box. A difference inside this box's noise is not a measured regression."
    [ -n "$NOTE_EXTRA" ] && echo "- $NOTE_EXTRA"
    echo
    echo "End of record."
  } > "$RES/RESULT.md"
  sanitize "$RES/RESULT.md"
  local left; left=$(path_hits)
  if [ "$left" != "0" ]; then
    echo "path scan left $left hits; not pushing" >&2; return 1
  fi
  ( cd "$RES" && git add -A && git commit -q -m "ciproxy d1 replay pair: run record ($v)" && git push -q origin "HEAD:$REF" ) \
      > "$W/push.log" 2>&1 || { echo "push failed" >&2; cat "$W/push.log" >&2; }
  git -C "$RES" ls-remote origin "$REF" > "$W/readback.txt" 2>&1
  return 0
}

on_exit() {
  if [ "$PUBLISHED_FINAL" = 0 ]; then
    NOTE_EXTRA="The run stopped before the last step (stopped or time limit). Planned steps marked NOT RUN did not run."
    publish "INCOMPLETE (stopped or timed out)" || true
  fi
  touch "$HOME/done-ciproxy-d1-replay-q2"
}
trap on_exit EXIT TERM

# ---- setup -----------------------------------------------------------------
cd "$R" || exit 1
git config user.name hpo-fixer
git config user.email 70032254+tvofi@users.noreply.github.com
git worktree prune
[ -d "$W/main" ] || git worktree add --detach "$W/main" "$MAIN" >/dev/null 2>&1
[ -d "$W/d" ] || git worktree add --detach "$W/d" "$D" >/dev/null 2>&1
if [ "$(git -C "$W/main" rev-parse HEAD 2>/dev/null)" != "$MAIN" ] || [ "$(git -C "$W/d" rev-parse HEAD 2>/dev/null)" != "$D" ]; then
  NOTE_EXTRA="SETUP-REFUSED: the worktree SHAs do not match the pinned D and MAIN."
  PUBLISHED_FINAL=1
  publish "FAIL SETUP-REFUSED: worktree SHA mismatch" || true
  exit 1
fi

# result worktree: an orphan branch, so it carries no code of main
[ -d "$RES" ] || git worktree add --detach "$RES" "$MAIN" >/dev/null 2>&1
( cd "$RES" && git checkout -q --orphan ciproxy/d1-replay-q2 2>/dev/null; git rm -rfq . 2>/dev/null; true )

run_one() {  # tree-dir, step label, output name, fixture
  local dir=$1 label=$2 name=$3 fx=$4
  ( cd "$dir" && python3 tests/replay.py --one "tests/replay/$fx" ) > "$OUT/$name.log" 2>&1
  local rc=$?
  echo "$rc" > "$OUT/$name.rc"
  RC[$label]=$rc
  RC[$name]=$rc
  return 0
}

# warm-up: one import of the integration, then one discarded run per tree
( cd "$W/d" && python3 -c 'import custom_components.heatpump_optimizer' ) > "$OUT/warm-import-d.log" 2>&1
RC["warm-up D import"]=$?
( cd "$W/main" && python3 -c 'import custom_components.heatpump_optimizer' ) > "$OUT/warm-import-main.log" 2>&1
RC["warm-up MAIN import"]=$?
run_one "$W/d"    "warm-up D run (synthetic-dhw-only, discarded)"    warm-d    synthetic-dhw-only.json
run_one "$W/main" "warm-up MAIN run (synthetic-dhw-only, discarded)" warm-main synthetic-dhw-only.json
publish "INCOMPLETE" || true

# the four runs: each pair D then MAIN
run_one "$W/d"    "run 1: D install-away"          run1 install-away.json
publish "INCOMPLETE" || true
run_one "$W/main" "run 2: MAIN install-away"       run2 install-away.json
publish "INCOMPLETE" || true
run_one "$W/d"    "run 3: D synthetic-dhw-only"    run3 synthetic-dhw-only.json
publish "INCOMPLETE" || true
run_one "$W/main" "run 4: MAIN synthetic-dhw-only" run4 synthetic-dhw-only.json

# final verdict: PASS only when all four runs produced both ratio figures
ok=1
for r in run1 run2 run3 run4; do
  [ -e "$OUT/$r.log" ] || { ok=0; continue; }
  python3 -I "$W/parse.py" "$OUT/$r.log" "$(cat "$OUT/$r.rc")" > "$OUT/$r.json"
  python3 -I -c 'import json,sys; j=json.load(open(sys.argv[1])); sys.exit(0 if j["cpu_ratio"] is not None and j["loop_cpu_ratio"] is not None else 1)' "$OUT/$r.json" || ok=0
done
if [ "$ok" = 1 ]; then V="PASS"; else V="FAIL one or more runs produced no figures (see the figures table)"; fi
NOTE_EXTRA=""
PUBLISHED_FINAL=1
publish "$V" || true
echo done > "$OUT/finished"
exit 0
