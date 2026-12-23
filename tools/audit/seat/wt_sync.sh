#!/bin/bash
# Snapshot every worktree whose state is not already on origin (unpushed commits, or uncommitted/untracked files) to
# origin/wip-sync/<slug>, without touching the worktree or its index, and keep a scratch directory's archives on this disk.
# Usage: tools/audit/seat/wt_sync.sh [--state <dir>] [--budget <s>] [--words-from <file>] [--scratch <dir> --saves <dir>]
#   run from any checkout of the repo; loop it detached, e.g. every 15 min. A session crash loses only what no ref holds.
# SCRATCH (scripts, notes, bodies) is never pushed: <saves>/scratch-<UTC>.tgz when its content changed, the newest KEEP stay.
# WORKTREES go on from the one after the last one handled (<state>/cursor), so a pass that ends at --budget (default 240 s)
# resumes instead of starting over. The slug is ref_privacy.py's (#2310) and its guard, --strict, reads the names, the
# messages and the content of everything the push publishes. A refused worktree is kept in <state>/bundles/<slug>.bundle and
# named in <state>/refused.txt. --words-from names a file of paths, each a content_guard.py --words list; one that is
# missing or empty refuses every worktree.
# <state> defaults to wt-sync in the repository's git directory. <state>/status, for loop_effect.py:
#   <epoch> scratch=ok|FAILED|none walked=<n> of=<n> pushed=<n> refused=<n> failed=<n>
set -uo pipefail
RP="$(cd "$(dirname "$0")" && pwd)/ref_privacy.py"; KEEP=8
R=$(git rev-parse --path-format=absolute --git-common-dir)/..; R=$(cd "$R" && pwd)
S="" V="" ST="$(git rev-parse --path-format=absolute --git-common-dir)/wt-sync" IDS="" BUDGET=240
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || { echo "wt_sync: $1 needs a value" >&2; exit 2; }
  case $1 in --scratch) S=$(cd "$2" && pwd) || exit 2 ;; --saves) V=$2 ;; --state) ST=$2 ;; --budget) BUDGET=$2 ;;
    --words-from) IDS=$2 ;; *) echo "wt_sync: unknown argument $1" >&2; exit 2 ;; esac; shift 2
done
[ -z "$S" ] || [ -n "$V" ] || { echo "wt_sync: --scratch needs --saves: a scratch directory is archived here, never pushed" >&2; exit 2; }
[ -z "$S" ] || case "$V/" in "$S"/*) echo "wt_sync: --saves is inside --scratch" >&2; exit 2 ;; esac
mkdir -p "$ST/bundles"
t0=$(date +%s); scratch=none; walked=0; pushed=0; refused=0; failed=0; total=0
trap 'echo "$(date +%s) scratch=$scratch walked=$walked of=$total pushed=$pushed refused=$refused failed=$failed" > "$ST/status"' EXIT

files() { find . -type f -size -2M -not -path '*/.git/*' -not -path '*/wt/*' -print0; }
save_scratch() {
  local sum f n x
  scratch=FAILED; mkdir -p "$V" || return
  sum=$(cd "$S" && files | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256 | cut -c1-16) || return
  n=$(find "$V" -name 'scratch-*.tgz' | wc -l)
  if [ "$sum" != "$(cat "$V/.last" 2>/dev/null)" ] || [ "$n" -eq 0 ]; then
    f=$V/scratch-$(date -u +%Y%m%dT%H%M%SZ).tgz
    { (cd "$S" && files | tar --null -T - -czf "$f.part") && tar -tzf "$f.part" >/dev/null; } || { rm -f "$f.part"; return; }
    mv "$f.part" "$f"; echo "$sum" > "$V/.last"; echo "saved $(basename "$f")"
    find "$V" -name 'scratch-*.tgz' | LC_ALL=C sort -r | tail -n +$((KEEP + 1)) | while IFS= read -r x; do rm -f "$x"; done
  fi
  scratch=ok
}

if [ -n "$IDS" ]; then
  WORDS=$(grep -v '^$' "$IDS" 2>/dev/null | paste -sd: -)
  export HPO_WITHHELD_WORDS="${WORDS:-$IDS.missing}"
fi
refuse() { # <worktree> <slug> <commit> <why>
  local b=$ST/bundles/$2.bundle
  [ -d "$1" ] || { echo "gone $2: its seat removed the worktree during the pass, nothing is left to save"; return; }
  rm -f "$b"; git -C "$1" update-ref "refs/wip-local/$2" "$3" && git -C "$1" bundle create -q "$b" "refs/wip-local/$2" --not --remotes 2>/dev/null
  git -C "$1" update-ref -d "refs/wip-local/$2"
  if [ -s "$b" ]; then refused=$((refused + 1)); echo "WT-REFUSED $2 $4; kept in bundles/$2.bundle" >> "$ST/refused.now"
  else failed=$((failed + 1)); echo "WT-UNSAVED $2 $4; the bundle failed too" >> "$ST/refused.now"; fi
}
snap() { # <worktree> <slug>
  local w=$1 slug=$2 idx head tree msg c why rc
  head=$(git -C "$w" rev-parse HEAD) || return 1
  idx=$(mktemp); GIT_INDEX_FILE=$idx git -C "$w" read-tree HEAD
  GIT_INDEX_FILE=$idx git -C "$w" add -A . 2>/dev/null
  tree=$(GIT_INDEX_FILE=$idx git -C "$w" write-tree); rm -f "$idx"
  msg="wip-sync $slug $(date -u +%FT%TZ)"
  c=$(git -C "$w" commit-tree "$tree" -p "$head" -m "$msg") || return 1
  why=$(timeout 120 python3 -I "$RP" guard --ref "wip-sync/$slug" --commits "$c" --strict -C "$w" 2>&1); rc=$?
  if [ $rc != 0 ]; then
    printf '%s\n' "$why" >&2
    refuse "$w" "$slug" "$c" "guard rc=$rc $(printf '%s\n' "$why" | awk '/^CONTENT/{print $2}' | sort -u | tr '\n' ' ')"; return 0
  fi
  timeout 120 git -C "$w" push -q --no-verify -f origin "$c:refs/heads/wip-sync/$slug" && echo "synced $slug ${c:0:8}" && pushed=$((pushed + 1)) \
    && rm -f "$ST/bundles/$slug.bundle"
}

[ -z "$S" ] || save_scratch
git -C "$R" fetch -q origin main || echo "wt_sync: origin/main not refreshed; an older one is only stricter" >&2
: > "$ST/refused.now"; : > "$ST/handled"
list=$(git -C "$R" worktree list --porcelain | awk '/^worktree /{print substr($0,10)}' | grep -vxF "$R")
total=$(printf '%s\n' "$list" | grep -c .)
last=$(cat "$ST/cursor" 2>/dev/null)
order=$(printf '%s\n' "$list" | awk -v l="$last" '{a[NR]=$0; if ($0==l) k=NR} END{for(i=1;i<=NR;i++) print a[(k+i-1)%NR+1]}')
while IFS= read -r w; do
  [ -n "$w" ] && [ $(($(date +%s) - t0)) -lt "$BUDGET" ] || break
  walked=$((walked + 1)); echo "$w" > "$ST/cursor"; [ -d "$w" ] || continue
  dirty=$(git -C "$w" status --porcelain | head -1)
  if [ -z "$dirty" ]; then ahead=$(git -C "$w" rev-list -n 1 HEAD --not --remotes) && [ -z "$ahead" ] && continue; fi
  slug=$(python3 -I "$RP" slug "$w" --root repo="$R") || { failed=$((failed + 1)); continue; }
  echo "$slug" >> "$ST/handled"
  snap "$w" "$slug" || { failed=$((failed + 1)); echo "FAILED $slug"; }
done <<< "$order"
# a pass that walked them all replaces the list; a partial one replaces the lines of the worktrees it handled
if [ "$walked" -ge "$total" ]; then mv "$ST/refused.now" "$ST/refused.txt"
else
  { awk 'NR==FNR{h[$1]=1; next} !($2 in h)' "$ST/handled" "$ST/refused.txt" 2>/dev/null; cat "$ST/refused.now"; } | sort -u > "$ST/refused.next"
  mv "$ST/refused.next" "$ST/refused.txt"; rm -f "$ST/refused.now"
fi
[ "$scratch" != FAILED ] && [ "$failed" = 0 ]
