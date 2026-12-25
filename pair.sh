#!/bin/bash
# D1 replay pairing: MAIN (381da76e) against D (32ae616b), cycle_cost via --one.
# Run detached. Last act: touch $DONE.
set -u
W=$HOME/ciproxy-work
OUT=$W/out
PUB=$W/pub
DONE=$HOME/done-ciproxy-d1
FIXTURES="install-away.json synthetic-dhw-only.json"
PAIRS=5
MAIN_SHA=381da76e7e8f303993c2fafa6b79775b8ae1e422
D_SHA=32ae616ba0b6417f140332b352d3b14cf1afbd12
REPO=<repo>/heatpump_optimizer
URL=$(git -C "$REPO" remote get-url origin)
BRANCH=ciproxy/d1-replay-pair
export PYTHONPATH=tests/hastub
PUBLISHED_FINAL=0
STOPPED=0

mkdir -p "$OUT" "$PUB"
[ -d "$PUB/.git" ] || git -C "$PUB" init -q -b ciproxy-d1-replay-pair
: > "$OUT/runs.tsv"
echo "start $(date -u +%FT%TZ)" >> "$OUT/log.txt"

publish() {
  local verdict="$1"
  python3 "$W/stats.py" "$OUT" "$verdict" "$D_SHA" "$MAIN_SHA" \
    "$(git -C "$W/main" rev-parse "$MAIN_SHA^{tree}")" \
    "$(git -C "$W/d" rev-parse "$D_SHA^{tree}")" > "$PUB/RESULT.md" 2>>"$OUT/log.txt"
  # raw outputs and the script, with this box's paths replaced
  mkdir -p "$PUB/raw"
  for f in "$OUT"/*.txt "$OUT/runs.tsv" "$OUT/log.txt"; do
    [ -f "$f" ] || continue
    sed -e "s#$HOME#<box>#g" -e "s#<box>/#<box>/#g" -e "s#<repo>/#<repo>/#g" \
        -e 's#<tmp> ]*#<tmp>#g' "$f" > "$PUB/raw/$(basename "$f")"
  done
  cp "$W/pair.sh" "$W/stats.py" "$PUB/"
  sed -i -e "s#$HOME#<box>#g" -e "s#<box>/#<box>/#g" "$PUB/pair.sh" "$PUB/stats.py"
  sed -i -e "s#$HOME#<box>#g" -e "s#<box>/#<box>/#g" -e "s#<repo>/#<repo>/#g" \
      -e 's#<tmp> ]*#<tmp>#g' "$PUB/RESULT.md"
  # refuse to publish a path of this box
  local left
  left=$(grep -rEl '<tmp> "$PUB" --exclude-dir=.git | wc -l)
  if [ "$left" -ne 0 ]; then
    echo "PATH-LEFT $left files, not published" >> "$OUT/log.txt"
    return 1
  fi
  git -C "$PUB" add -A
  git -C "$PUB" -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com \
    commit -q -m "ciproxy d1 replay pair: $(echo "$verdict" | cut -c1-60)" 2>/dev/null || true
  local n=0
  until git -C "$PUB" push -q "$URL" "HEAD:refs/heads/$BRANCH" 2>>"$OUT/log.txt"; do
    n=$((n+1)); [ $n -ge 5 ] && { echo "PUSH-FAILED" >> "$OUT/log.txt"; return 1; }
    sleep $((n*15))
  done
  git ls-remote "$URL" "refs/heads/$BRANCH" >> "$OUT/log.txt" 2>&1
}

finish() {
  if [ "$PUBLISHED_FINAL" -eq 0 ]; then
    if [ "$STOPPED" -eq 1 ]; then
      publish "VERDICT: INCOMPLETE (stopped)"
    else
      publish "VERDICT: INCOMPLETE (time limit or failure; see the NOT RUN list)"
    fi
  fi
  touch "$DONE"
}
trap finish EXIT
trap 'STOPPED=1; exit 143' TERM

# repo setup: detached worktrees at the brief's SHAs (already created by the seat)
cd "$W/main" && git checkout -q --detach "$MAIN_SHA"
cd "$W/d" && git checkout -q --detach "$D_SHA"

# warm-up: import the integration once, one discarded run, in each tree
for t in main d; do
  ( cd "$W/$t" && python3 -c "import importlib,os
for d in os.listdir('custom_components'):
    if os.path.isfile(os.path.join('custom_components', d, '__init__.py')):
        importlib.import_module('custom_components.' + d)" ) >> "$OUT/warm-$t-import.txt" 2>&1
  echo "warm $t import rc=$?" >> "$OUT/log.txt"
  ( cd "$W/$t" && python3 tests/replay.py --one tests/replay/install-away.json ) \
      > "$OUT/warm-$t-discarded.txt" 2>&1
  echo "warm $t discarded rc=$?" >> "$OUT/log.txt"
done

run_one() {  # tree fixture index
  local tree=$1 fix=$2 i=$3 rc
  ( cd "$W/$tree" && python3 tests/replay.py --one "tests/replay/$fix" ) \
      > "$OUT/$tree-${fix%.json}-$i.txt" 2>&1
  rc=$?
  echo "$tree $fix $i rc=$rc" >> "$OUT/runs.tsv"
}

first_pair_done=0
for fix in $FIXTURES; do
  for i in $(seq 1 $PAIRS); do
    run_one main "$fix" "$i"
    run_one d "$fix" "$i"
    if [ $first_pair_done -eq 0 ]; then
      publish "VERDICT: INCOMPLETE" && echo "interim published" >> "$OUT/log.txt"
      first_pair_done=1
    fi
  done
done

publish "AUTO" && PUBLISHED_FINAL=1
