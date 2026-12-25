#!/bin/bash
# Publish RESULT.md, raw outputs and scripts for the D1 pairing, sanitised.
# usage: pubnow.sh "<VERDICT line or AUTO>"
set -u
W=$HOME/ciproxy-work
OUT=$W/out
PUB=$W/pub
REPO=<repo>/heatpump_optimizer
URL=$(git -C "$REPO" remote get-url origin)
BRANCH=ciproxy/d1-replay-pair
MAIN_SHA=381da76e7e8f303993c2fafa6b79775b8ae1e422
D_SHA=32ae616ba0b6417f140332b352d3b14cf1afbd12
VERDICT="$1"
SAN() {  # sanitise one file in place: box home, repo, tmp paths
  sed -i -e "s#$HOME#<box>#g" -e "s#<box>/#<box>/#g" -e "s#<repo>/#<repo>/#g" \
      -e 's#<tmp> ]*#<tmp>#g' "$1"
}
mkdir -p "$PUB/raw"
[ -d "$PUB/.git" ] || git -C "$PUB" init -q -b "$BRANCH"

python3 "$W/stats.py" "$OUT" "$VERDICT" "$D_SHA" "$MAIN_SHA" \
  "$(git -C "$W/main" rev-parse "$MAIN_SHA^{tree}")" \
  "$(git -C "$W/d" rev-parse "$D_SHA^{tree}")" > "$PUB/RESULT.md" || { echo "STATS-FAILED"; exit 1; }
SAN "$PUB/RESULT.md"

for f in "$OUT"/*.txt "$OUT/runs.tsv" "$OUT/log.txt"; do
  [ -f "$f" ] || continue
  cp "$f" "$PUB/raw/$(basename "$f")"
  SAN "$PUB/raw/$(basename "$f")"
done
cp "$W/pair.sh" "$W/stats.py" "$W/pubnow.sh" "$PUB/"
for f in "$PUB/pair.sh" "$PUB/stats.py" "$PUB/pubnow.sh"; do SAN "$f"; done

left=$(grep -rEl '<tmp> "$PUB" --exclude-dir=.git | wc -l)
if [ "$left" -ne 0 ]; then
  echo "PATH-LEFT $left files, nothing pushed"
  grep -rEn '<tmp> "$PUB" --exclude-dir=.git | cut -c1-160
  exit 1
fi

git -C "$PUB" add -A
git -C "$PUB" -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com \
  commit -q -m "ciproxy d1 replay pair: partial result" 2>/dev/null || true
n=0
until git -C "$PUB" push -q "$URL" "HEAD:refs/heads/$BRANCH"; do
  n=$((n+1)); [ $n -ge 5 ] && { echo "PUSH-FAILED"; exit 1; }
  sleep $((n*15))
done
echo "PUSHED"
git ls-remote "$URL" "refs/heads/$BRANCH"
