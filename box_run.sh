#!/bin/bash
# mutpin box runner (mut-pindown, round 11). usage, from the repository checkout at the pinned main sha:
#   bash $KIT/box_run.sh <bid> <module,module,...>
# Per module: `mutation_table.py --drain` over that module's whole unpinned stock (module_drain.py),
# then a checkpoint of that module's result to the wip ref. At the end, every module's result goes to
# refs/heads/handoff/mutpin-<bid> (a parentless results-only commit) and the box heartbeats DONE.
# Survivors are listed, never triaged: verdicts stay manual (ci-autofix.md).
set -u
BID=$1; MODS=$2
REPO=$(pwd); KIT=$(cd "$(dirname "$0")" && pwd)
export BOX=mutpin-$BID ROUND=11 COMMS_REPO=$REPO
printf 'export BOX=%s ROUND=11 COMMS_REPO=%s\n' "$BOX" "$REPO" > "$HOME/.boxcomms.env"
C="bash $KIT/box_comms.sh"
RES=$HOME/mutpin-$BID; mkdir -p "$RES"
JOBS=$(( $(nproc) > 8 ? 8 : $(nproc) ))
$C init | tee "$RES/init.txt"
# the cloud session kills a background command at 7200 s: slice the drain at 6600 s from here, checkpoint
# every driver run under the comms tree (pushed by each heartbeat, every 5 min), and let a re-fire resume
START=$(date +%s); export MUTPIN_SLICE_END=$((START + ${MUTPIN_SLICE_SECS:-6600}))
CKDIR=$HOME/.boxcomms-r11-$BOX/tree/ckpt; mkdir -p "$CKDIR"; SLICED=0
( $C loop 300 >"$RES/loop.out" 2>&1 ) & LOOP=$!
# a module another box owns is not run twice: listed in this kit's skip.txt (`<batch> <module>`), or already
# reported by another box's results ref (owned_elsewhere). Its seat is marked skipped, which is terminal.
owned_elsewhere() {
  local sha ref
  while read -r sha ref; do
    [ "$ref" = "refs/heads/handoff/mutpin-$BID" ] && continue
    git -C "$REPO" fetch -q origin "$sha" 2>/dev/null || continue
    if git -C "$REPO" ls-tree -r --name-only "$sha" 2>/dev/null | grep -qx "mod/$1/status"; then echo "${ref##*/}"; return 0; fi
  done < <(git -C "$REPO" ls-remote origin 'refs/heads/handoff/mutpin-*')
  return 1
}
for mod in ${MODS//,/ }; do
  base=$(basename "$mod" .py)
  if [ -f "$RES/mod/$base/status" ] || grep -qx "reported $base" "$RES/init.txt"; then echo "skip $base (reported)"; continue; fi
  if grep -qx "$BID $base" "$KIT/skip.txt" 2>/dev/null; then
    echo "skip $base (owned by another box: skip.txt)"; $C status "$base" skipped; continue; fi
  if owner=$(owned_elsewhere "$base"); then
    echo "skip $base (reported by $owner)"; $C status "$base" skipped; continue; fi
  $C gate "$base"; g=$?
  [ $g = 3 ] && { echo "STOPPED by inbox"; break; }
  [ $g = 1 ] && continue
  $C status "$base" running
  t0=$(date +%s)
  MUTPIN_CKPT="$CKDIR/$base.jsonl" python3 "$KIT/module_drain.py" "$REPO" "$mod" "$RES/mod/$base" "$JOBS" > "$RES/mod-$base.log" 2>&1
  rc=$?
  if [ $rc = 75 ]; then  # time slice reached: the module is NOT reported, its checkpoint is pushed, a re-fire resumes
    mkdir -p "$RES/slice"; cp "$RES/mod-$base.log" "$RES/slice/$base.drain.log"
    $C heartbeat "SLICE-END resume $base ckpt=$(grep -c . "$CKDIR/$base.jsonl" 2>/dev/null || echo 0) line(s) secs=$(( $(date +%s) - START ))"
    SLICED=1; break
  fi
  mkdir -p "$RES/mod/$base"; cp "$RES/mod-$base.log" "$RES/mod/$base/drain.log"
  echo "rc=$rc secs=$(( $(date +%s) - t0 )) jobs=$JOBS host=$(uname -sm) nproc=$(nproc)" > "$RES/mod/$base/RUN.txt"
  [ -f "$RES/mod/$base/pool_seconds.json" ] && cp "$RES/mod/$base/pool_seconds.json" "$RES/mod/pool_seconds.json"
  $C checkpoint "$base" "$RES/mod/$base"
  $C status "$base" "$([ -f "$RES/mod/$base/status" ] && echo reported || echo refused)"
  $C heartbeat "module $base rc=$rc status=$(cat "$RES/mod/$base/status" 2>/dev/null || echo none) killed=$(python3 -c 'import json,sys;print(len(json.load(open(sys.argv[1]))))' "$RES/mod/$base/pins.json" 2>/dev/null || echo 0) survived=$(grep -c . "$RES/mod/$base/survivors.txt" 2>/dev/null || echo 0)"
done
# results-only commit on handoff/mutpin-<bid>
W=$(mktemp -d); mkdir -p "$W/mod"
# modules a previous fire reported live in the restored wip tree; this fire's own results win
for d in "$HOME/.boxcomms-r11-$BOX/tree/seats"/*; do [ -d "$d" ] && cp -R "$d" "$W/mod/"; done
[ -d "$RES/mod" ] && cp -R "$RES/mod/." "$W/mod/"; git -C "$REPO" rev-parse HEAD > "$W/HEAD_MEASURED"
GD=$(git -C "$REPO" rev-parse --absolute-git-dir)
tree=$(cd "$W" && GIT_DIR="$GD" GIT_INDEX_FILE="$W/.idx" GIT_WORK_TREE="$W" sh -c 'git add -A -f mod HEAD_MEASURED && git write-tree')
commit=$(git -C "$REPO" -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "mutpin $BID: drain results at $(cat "$W/HEAD_MEASURED")")
for try in 1 2 3 4 5; do git -C "$REPO" push -q -f origin "$commit:refs/heads/handoff/mutpin-$BID" && { echo "RETURNED $commit handoff/mutpin-$BID"; break; }; sleep $try; done
[ "$SLICED" = 1 ] && echo "SLICED $BID: time slice reached after $(( $(date +%s) - START )) s; checkpoint pushed; re-fire resumes (no module lost)"
$C done; kill $LOOP 2>/dev/null
