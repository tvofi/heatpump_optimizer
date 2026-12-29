#!/usr/bin/env bash
# Round 12's start evaluation, finalisation after round 11's closeout stamp.
#
# Usage: bash dev/audit/rounds/round12/evaluation/finalise.sh STAMP_SHA OBJECTIVE_JSON [P01 P07 ...]
#
#   STAMP_SHA       round 11's closeout stamp (`stamp.py --round-close 11`); the window ends at its commit time
#   OBJECTIVE_JSON  dev/audit/yardstick/round11/OBJECTIVE.json as the orchestrator wrote it (a path to a file)
#   P01..P19        run only these entries; default all. Pnn is the index of the entry in EVALUATION.json's
#                   `pending_remeasure` (P01 the first), and each entry there carries `finalise: Pnn`.
#
# Environment (each named where an entry needs it; an entry missing one prints MISSING and is skipped):
#   WT          a checkout to run in; default: a detached worktree at STAMP_SHA made under $TMPDIR
#   SCORECARD   the beat's scorecard/ state directory (round_metrics.py produce's output), re-produced to the stamp
#   ROSTER_REF  round 11's roster ref at the close; default origin/handoff/audit-r11-roster
#   D16_LEDGER  D16's cell ledger at the close, in `product_reads.py operation`'s format
#   D12_LEDGER  the generality ledger; default dev/audit/rounds/round11/product-reads/generality.tsv
#   PROJECTS    colon-separated host project directories for session_yield.py (local transcripts only)
#   BASE        round 12's baseline for the D5/D6 cut entry; default STAMP_SHA (a proxy until BASE exists)
#   RUN_HEAVY=1 run the entries marked HEAVY here; otherwise each prints its command for a cloud seat
#
# Every entry prints `== Pnn <what> [LOCAL|HEAVY]`, the OBJECTIVE.json record of the term where it has one,
# the command, its output's figure lines, and `rc=`. Nothing here writes to the evaluation: the seat copies
# each figure into EVALUATION.json with the command that printed it. Bash only.
set -u -o pipefail

if [ $# -lt 2 ]; then sed -n '2,24p' "$0"; exit 2; fi
STAMP=$1; OBJ=$2; shift 2
ONLY=" $* "
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$(git -C "$HERE" rev-parse --show-toplevel)
[ -f "$OBJ" ] || { echo "REFUSE: $OBJ is no file (round 11's OBJECTIVE.json)"; exit 2; }
OBJ=$(cd "$(dirname "$OBJ")" && pwd)/$(basename "$OBJ")
EVAL=$SRC/dev/audit/yardstick/round12/EVALUATION.json
STAMP=$(git -C "$SRC" rev-parse --verify "$STAMP^{commit}") || { echo "REFUSE: $STAMP is no commit here (git fetch first)"; exit 2; }
if [ -z "${WT:-}" ]; then
  WT=$(mktemp -d "${TMPDIR:-/tmp}/r12-finalise.XXXXXX")/wt
  git -C "$SRC" worktree add --detach -q "$WT" "$STAMP" || exit 2
fi
[ "$(git -C "$WT" rev-parse HEAD)" = "$STAMP" ] || { echo "REFUSE: $WT is not at $STAMP"; exit 2; }
ROSTER_REF=${ROSTER_REF:-origin/handoff/audit-r11-roster}
ROSTER="$(git -C "$WT" rev-parse --short=12 "$ROSTER_REF" 2>/dev/null):dev/programme/rosters/wave-r11-groups.json"
D12_LEDGER=${D12_LEDGER:-dev/audit/rounds/round11/product-reads/generality.tsv}
BASE=${BASE:-$STAMP}
FROM=2026-11-15T05:22:47Z
UNTIL=$(TZ=UTC git -C "$WT" show -s --format=%cd --date=format-local:%Y-%m-%dT%H:%M:%SZ "$STAMP")
echo "STAMP $STAMP  window $FROM..$UNTIL  WT $WT  OBJECTIVE $OBJ  ROSTER $ROSTER"

want() { [ "$ONLY" = "  " ] || [[ "$ONLY" == *" $1 "* ]]; }
record() {  # the closing record's entry for a term, printed beside the re-run
  python3 -I -c 'import json,sys; t=json.load(open(sys.argv[1])).get("terms",{}).get(sys.argv[2]); print("   OBJECTIVE.json", sys.argv[2], "->", json.dumps(t)[:600] if t is not None else "ABSENT (a term neither read nor NO-READ: check_scopes.py --round refuses it)")' "$OBJ" "$1"
}
need() { for v in "$@"; do [ -n "${!v:-}" ] || { echo "   MISSING \$$v: entry skipped"; return 1; }; done; }
run() {  # run KIND COMMAND...: a HEAVY one only with RUN_HEAVY=1
  local kind=$1; shift
  echo "   \$ (cd $WT && $*)"
  if [ "$kind" = HEAVY ] && [ "${RUN_HEAVY:-0}" != 1 ]; then echo "   HEAVY: not run here; run on a cloud seat at $STAMP"; return 0; fi
  (cd "$WT" && bash -c "$*") 2>&1 | tail -n "${TAIL:-12}" | sed 's/^/   /'; echo "   rc=${PIPESTATUS[0]}"
}
hdr() { echo; echo "== $1 $2 [$3]"; }

want P01 && { hdr P01 "term regret" HEAVY; record regret
  run HEAVY python3 -I tools/audit/regret_oracle.py grid --repo . --jobs 4; }
want P02 && { hdr P02 "term operation" HEAVY; record operation
  run LOCAL "python3 tools/audit/enumerate.py d16-writes | wc -l; python3 tools/audit/enumerate.py d16-writes --cells | wc -l"
  need D16_LEDGER && run HEAVY python3 -I tools/audit/product_reads.py operation --ledger "$D16_LEDGER" --repo . --jobs 2; }
want P03 && { hdr P03 "term generality" HEAVY; record generality
  run LOCAL python3 tools/audit/check_scopes.py --repo . --ref "$STAMP" --population
  run HEAVY python3 -I tools/audit/product_reads.py generality --ledger "$D12_LEDGER" --repo . --jobs 2; }
want P04 && { hdr P04 "term unowned" LOCAL; record unowned
  need SCORECARD && TAIL=40 run LOCAL "python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref $ROSTER_REF --runs $SCORECARD | grep -iE 'round 11|owned_by|none|unread|escapes'"; }
want P05 && { hdr P05 "term escapes" LOCAL; record escapes
  need SCORECARD && TAIL=40 run LOCAL "python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref $ROSTER_REF --runs $SCORECARD | grep -iE 'escapes'"
  run LOCAL "git tag --contains v10.0.0 --merged $STAMP -l 'v*' | grep -vx v10.0.0 | wc -l"; }
want P06 && { hdr P06 "term injected" LOCAL; record injected
  need SCORECARD && run LOCAL "python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref $ROSTER_REF --runs $SCORECARD | grep -iE 'injected'"
  run LOCAL "python3 tools/audit/machinery_ratchet.py --measure --repo . --head $STAMP --window \$(git rev-list --first-parent --merges --count v10.0.0..$STAMP)"; }
RM() { need SCORECARD && run LOCAL "python3 -I tools/audit/seat/round_metrics.py report --dir $SCORECARD --repo . --round 11 | grep -E '$1'"; }
want P07 && { hdr P07 "term product_green" LOCAL; record product_green; RM 'product_green'; }
want P08 && { hdr P08 "term coverage" LOCAL; record coverage
  TAIL=40 run LOCAL python3 -I "$HERE/coverage_read.py" --repo . --ref "$STAMP" --round 11 --steps; }
want P09 && { hdr P09 "term unexamined" LOCAL; record unexamined; RM 'unexamined'; }
want P10 && { hdr P10 "term first_pass" LOCAL; record first_pass
  run LOCAL python3 tools/audit/seat/flow_metrics.py --repo . --tree "$STAMP" --window "$FROM..$UNTIL" --roster "$ROSTER" --prefix R11-
  run LOCAL python3 tools/audit/seat/review_strength.py --repo . --tree "$STAMP" --window "r11=$FROM..$UNTIL" --roster "$ROSTER"; }
want P11 && { hdr P11 "term lead_time" LOCAL; record lead_time; RM 'lead_time'; }
want P12 && { hdr P12 "term closure_slip" LOCAL; record closure_slip; RM 'closure_slip'; }
want P13 && { hdr P13 "term tokens_per_change" LOCAL; record tokens_per_change; RM 'tokens'; }
want P14 && { hdr P14 "every dimension row's escapes in its territory" LOCAL
  TAIL=40 run LOCAL python3 -I dev/audit/rounds/round11/evaluation/dimension_read.py --repo . --ref "$STAMP" --round 11 --roster "$ROSTER"
  run LOCAL python3 dev/audit/rounds/round11/evaluation/escapes.py --repo . --ref "$STAMP" --roster "$ROSTER"; }
want P15 && { hdr P15 "fixer.md and fix-review.md (round 11's injected)" LOCAL; record injected
  need SCORECARD && run LOCAL "python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref $ROSTER_REF --runs $SCORECARD | grep -iE 'injected'"; }
want P16 && { hdr P16 "the cost lines of every object (lines; window merges)" LOCAL
  python3 -I -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["objects"]))' "$EVAL" | while read -r f; do
    l=$(git -C "$WT" show "$STAMP:$f" 2>/dev/null | wc -l | tr -d ' ')
    m=$(git -C "$WT" log --first-parent --oneline "v10.0.0..$STAMP" -- "$f" | wc -l | tr -d ' ')
    echo "   $f lines=$l merges_in_window=$m"
  done
  echo "   (per object: git show $STAMP:<f> | wc -l; git log --first-parent --oneline v10.0.0..$STAMP -- <f> | wc -l)"; }
want P17 && { hdr P17 "the D5 and D6 seat cut" LOCAL
  TAIL=30 run LOCAL "python3 -I tools/audit/check_scopes.py --repo . --ref $BASE 2>&1 | grep -E 'D5|D6|max_units|units'"; }
want P18 && { hdr P18 "instrument and gate rows' local-class figures" LOCAL
  if need PROJECTS; then
    args=(); IFS=: read -ra ps <<<"$PROJECTS"; for p in "${ps[@]}"; do args+=(--projects "$p"); done
    TAIL=60 run LOCAL python3 -I tools/audit/seat/session_yield.py ${args[*]} --since "$FROM" --until "$UNTIL" --repo .
  fi; }
want P19 && { hdr P19 "card E12-TRIM-COVERAGE's how-much at the baseline (the finder cut's in-scope files per universe)" LOCAL
  # cut.py exits 1 while a D5/D6 seat is over ledger.max_units (P17); its --out file is still the cut
  CUTREF=${CUTREF:-origin/handoff/r12-finder-cut}; CUTD=$(mktemp -d "${TMPDIR:-/tmp}/cut.XXXXXX"); CUTPY=$CUTD/cut.py; CUTOUT=$CUTD/CUT.json
  git -C "$SRC" show "$CUTREF:dev/audit/rounds/round12/finder-cut/cut.py" > "$CUTPY" || { echo "   MISSING $CUTREF"; }
  TAIL=3 run LOCAL python3 -I "$CUTPY" --repo . --base "$BASE" --out "$CUTOUT"
  [ -s "$CUTOUT" ] && python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print("   " + " ".join("%s=%s:%s/%s" % (k, v["mode"], v["in_scope_files"], v["universe"]) for k, v in sorted(d["dimensions"].items())))' "$CUTOUT"; }
echo; echo "DONE STAMP $STAMP; copy each figure with its command into EVALUATION.json, then re-run tally.py"
