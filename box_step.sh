#!/bin/bash
# mutpin box step (mut-pindown, round 11): ONE chunk of the batch per invocation, so no command
# outlives a cloud session's 2 h background-command limit (box_run.sh drained a whole module in one
# command and 8 boxes were killed mid-drain on 12-05). Run it from the checkout, as a background
# command, again and again until it exits 0:
#   bash $KIT/box_step.sh <bid> <module,module,...>
#   exit 10  one chunk done (or one module finished), more remain: run it again
#   exit 3   inbox STOP: stop and wait for RESUME
#   exit 0   every module reported and handoff/mutpin-<bid> pushed: the box is done
# A module's chunks live in mod/<base>/chunks/c<k>/ (write_drain's files each) and are checkpointed to
# the wip ref after every chunk, so a re-fire resumes at the next chunk. When the last chunk lands,
# the chunks merge into mod/<base>/ (pins union, survivors concatenated, survived union) and the module
# reports exactly as box_run.sh reports it. Survivors are listed, never triaged (ci-autofix.md).
set -u
BID=$1; MODS=$2
CHUNK=${MUTPIN_CHUNK:-5}
REPO=$(pwd); KIT=$(cd "$(dirname "$0")" && pwd)
export BOX=mutpin-$BID ROUND=11 COMMS_REPO=$REPO
printf 'export BOX=%s ROUND=11 COMMS_REPO=%s\n' "$BOX" "$REPO" > "$HOME/.boxcomms.env"
C="bash $KIT/box_comms.sh"
RES=$HOME/mutpin-$BID; mkdir -p "$RES/mod"
JOBS=$(( $(nproc) > 8 ? 8 : $(nproc) ))
[ -f "$RES/init.txt" ] || $C init | tee "$RES/init.txt"
WIP="$HOME/.boxcomms-r11-$BOX/tree/seats"
( $C loop 600 >>"$RES/loop.out" 2>&1 ) & LOOP=$!
trap 'kill $LOOP 2>/dev/null' EXIT

merge_chunks() { # <base> -> writes mod/<base>/{pins.json,head,survivors.txt,survived.json,status}
  python3 - "$RES/mod/$1" "$REPO" <<'PY'
import json, os, sys
d, repo = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(repo, "tests"))
import mutation_table as m
cd = os.path.join(d, "chunks")
pins, surv, survived, heads, refused = {}, [], {}, set(), []
for c in sorted(os.listdir(cd), key=lambda c: int(c[1:])):
    p = os.path.join(cd, c)
    st = open(os.path.join(p, "status")).read().strip() if os.path.exists(os.path.join(p, "status")) else None
    if st is None:
        refused.append(c)
        continue
    if os.path.exists(os.path.join(p, "pins.json")):
        pins.update(json.load(open(os.path.join(p, "pins.json"))))
    if os.path.exists(os.path.join(p, "survivors.txt")):
        surv += [l for l in open(os.path.join(p, "survivors.txt")).read().splitlines() if l.strip()]
    if os.path.exists(os.path.join(p, "survived.json")):
        survived.update(json.load(open(os.path.join(p, "survived.json"))))
    if os.path.exists(os.path.join(p, "head")):
        heads.add(open(os.path.join(p, "head")).read().strip())
if refused:
    print("REFUSED-CHUNKS " + " ".join(refused))
    sys.exit(1)
if len(heads) > 1:
    print("HEADS-DIFFER " + " ".join(sorted(heads)))
    sys.exit(1)
if heads:
    m.write_drain(__import__("pathlib").Path(d), pins, heads.pop(), surv, survived)
else:
    open(os.path.join(d, "status"), "w").write("skip-nothing-drivable\n")
print("MERGED pins=%d survivors=%d" % (len(pins), len(surv)))
PY
}

for mod in ${MODS//,/ }; do
  base=$(basename "$mod" .py)
  if [ -f "$RES/mod/$base/status" ] || grep -qx "reported $base" "$RES/init.txt"; then continue; fi
  # a re-fire: take back the chunks a previous fire checkpointed
  if [ -d "$WIP/$base/chunks" ]; then
    mkdir -p "$RES/mod/$base/chunks"
    for c in "$WIP/$base/chunks"/c*; do
      [ -d "$c" ] && [ ! -d "$RES/mod/$base/chunks/$(basename "$c")" ] && cp -R "$c" "$RES/mod/$base/chunks/"
    done
  fi
  $C gate "$base"; g=$?
  [ $g = 3 ] && { echo "STOPPED by inbox"; exit 3; }
  [ $g = 1 ] && { mkdir -p "$RES/mod/$base"; echo skipped-by-inbox > "$RES/mod/$base/SKIPPED"; continue; }
  [ -f "$RES/mod/$base/SKIPPED" ] && continue
  n=$(python3 "$KIT/module_drain.py" "$REPO" "$mod" --count 2>/dev/null | tail -1)
  case "$n" in ''|*[!0-9]*) echo "count failed for $mod"; $C heartbeat "module $base count failed"; exit 1;; esac
  K=$(( (n + CHUNK - 1) / CHUNK )); [ $K = 0 ] && K=1
  mkdir -p "$RES/mod/$base/chunks"
  next=""
  for k in $(seq 0 $((K - 1))); do
    [ -f "$RES/mod/$base/chunks/c$k/status" ] || [ -f "$RES/mod/$base/chunks/c$k/REFUSED" ] || { next=$k; break; }
  done
  if [ -n "$next" ]; then
    $C status "$base" running
    t0=$(date +%s)
    out="$RES/mod/$base/chunks/c$next"
    python3 "$KIT/module_drain.py" "$REPO" "$mod" "$out" "$JOBS" "$CHUNK" "$next" > "$RES/mod-$base-c$next.log" 2>&1
    rc=$?
    mkdir -p "$out"; cp "$RES/mod-$base-c$next.log" "$out/drain.log"
    secs=$(( $(date +%s) - t0 ))
    echo "rc=$rc secs=$secs jobs=$JOBS chunk=$CHUNK index=$next of=$K sites=$n host=$(uname -sm) nproc=$(nproc)" > "$out/RUN.txt"
    [ -f "$out/status" ] || echo "rc=$rc" > "$out/REFUSED"
    $C checkpoint "$base" "$RES/mod/$base"
    $C heartbeat "module $base chunk $((next + 1))/$K rc=$rc secs=$secs status=$(cat "$out/status" 2>/dev/null || echo refused)"
    exit 10
  fi
  # every chunk measured: merge, report
  msg=$(merge_chunks "$base"); mrc=$?
  total=0
  for r in "$RES/mod/$base/chunks"/c*/RUN.txt; do
    s=$(sed -n 's/.*secs=\([0-9]*\).*/\1/p' "$r"); total=$(( total + ${s:-0} ))
  done
  echo "rc=$mrc secs=$total jobs=$JOBS chunks=$K chunk=$CHUNK sites=$n host=$(uname -sm) nproc=$(nproc) merge=$msg" > "$RES/mod/$base/RUN.txt"
  cat "$RES/mod/$base/chunks"/c*/drain.log > "$RES/mod/$base/drain.log" 2>/dev/null
  $C checkpoint "$base" "$RES/mod/$base"
  $C status "$base" "$([ -f "$RES/mod/$base/status" ] && echo reported || echo refused)"
  $C heartbeat "module $base $msg secs=$total status=$(cat "$RES/mod/$base/status" 2>/dev/null || echo none)"
  [ -f "$RES/mod/$base/status" ] || touch "$RES/mod/$base/SKIPPED"
  exit 10
done

# results-only commit on handoff/mutpin-<bid> (the same commit box_run.sh writes)
W=$(mktemp -d); mkdir -p "$W/mod"
for d in "$WIP"/*; do [ -d "$d" ] && cp -R "$d" "$W/mod/"; done
cp -R "$RES/mod/." "$W/mod/"; git -C "$REPO" rev-parse HEAD > "$W/HEAD_MEASURED"
GD=$(git -C "$REPO" rev-parse --absolute-git-dir)
tree=$(cd "$W" && GIT_DIR="$GD" GIT_INDEX_FILE="$W/.idx" GIT_WORK_TREE="$W" sh -c 'git add -A -f mod HEAD_MEASURED && git write-tree')
commit=$(git -C "$REPO" -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "mutpin $BID: drain results at $(cat "$W/HEAD_MEASURED")")
for try in 1 2 3 4 5; do git -C "$REPO" push -q -f origin "$commit:refs/heads/handoff/mutpin-$BID" && { echo "RETURNED $commit handoff/mutpin-$BID"; break; }; sleep $try; done
$C done
exit 0
