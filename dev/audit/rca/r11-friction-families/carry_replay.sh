#!/bin/bash
# carry_replay.sh <checkout> <per-pr.tsv>... : for every rework pair (a verdict after a `merge` verdict
# at another head), ask today's review_carry.py --verdict-only whether the move carries; one line each:
# pr, time, next verdict word, rc, last line of review_carry's output.
set -u
CO=$1; shift
python3 - "$@" <<'EOF' > "${TMPDIR:-/tmp}/carry_pairs.$$"
import sys
for f in sys.argv[1:]:
    for line in open(f):
        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
        if len(p) < 5 or not p[3]:
            continue
        seq = [v.split("|") for v in p[3].split(" ; ")]
        for i in range(1, len(seq)):
            if seq[i - 1][1] == "merge" and seq[i - 1][2] != seq[i][2]:
                print(p[0], seq[i][0][:16], seq[i][1], seq[i - 1][2], seq[i][2])
EOF
one() {
  local pr=$1 at=$2 word=$3 a b out rc
  a=$(git -C "$CO" rev-parse --verify -q "$4^{commit}") || { echo -e "#$pr\t$at\t$word\tunread"; return; }
  b=$(git -C "$CO" rev-parse --verify -q "$5^{commit}") || { echo -e "#$pr\t$at\t$word\tunread"; return; }
  # main as it stood when the re-verification was posted: today's origin/main contains every merged
  # PR, so `--not origin/main` would empty each range and read CARRY for all (the replay's null trap).
  m=$(git -C "$CO" rev-list -1 --first-parent --before="$at:00Z" origin/main)
  out=$(cd "$CO" && timeout 300 python3 tools/audit/seat/review_carry.py --verdict-only --main "$m" "$a" "$b" 2>&1); rc=$?
  echo -e "#$pr\t$at\t$word\trc=$rc\tmain=${m:0:10}\t$(printf '%s\n' "$out" | grep -v '^$' | tail -n 1 | cut -c1-200)"
}
export -f one; export CO
xargs -P 6 -L 1 bash -c 'one "$@"' _ < "${TMPDIR:-/tmp}/carry_pairs.$$"
rm -f "${TMPDIR:-/tmp}/carry_pairs.$$"
