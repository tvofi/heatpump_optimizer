#!/bin/bash
# carry_replay.sh <checkout> <d14-gh-inputs.json>: what review_carry.py --verdict-only, the answer
# `bus.sh dispatch` shadows (#3961), would have said of every pair of successive verdict heads. The
# input is the N-gate-yield row, whose `verdicts` are the reviews and comments that open `Fix review:`:
#   python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --only N-gate-yield --since ISO --until ISO --out FILE
# One line a pair: pr, time of the second verdict, CARRY|FRESH-REVIEW|undecidable, prior=<word>,
# next=<word>, heads, main. Then every CARRY that a `blocked` followed, by name, and the totals.
#
# Two traps, each of which once answered every pair alike (R11-FRICTION-HEAD-MOVED.md section 3; its
# carry-replay.txt is the output of this file as it stood at 6cf55e91f7, over perpr-*.tsv):
#   main       today's main contains every merged pull request, so every range would be empty and CARRY:
#              each pair is asked against main as it stood at the second verdict;
#   the head   app_approve.sh --carry trusts a head only while it is a branch tip of origin, and a merged
#              branch is deleted, so every pair would be FRESH-REVIEW: the pair is asked in a scratch
#              repository whose origin still holds that head, as origin did when the verdict was given.
# It cannot see a head nobody gave a verdict on, and a pair whose objects origin no longer serves is
# undecidable. Reads git alone; it writes no ref in <checkout>.
set -u
CO=$(cd "$1" && pwd) IN=$2
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
python3 - "$IN" <<'EOF' > "$W/pairs" || exit 2
import json, sys
by = {}
for v in json.load(open(sys.argv[1]))["rows"]["N-gate-yield"]["verdicts"]:
    by.setdefault(v["pr"], []).append((v["created_at"], v["block_class"] or "merge", v["head_sha"]))
for pr, said in sorted(by.items()):
    said.sort()
    for (_, was, a), (at, now, b) in zip(said, said[1:]):
        if a != b:
            print(pr, at, was, now, a, b)
EOF
git -C "$CO" fetch -q --no-tags --no-write-fetch-head origin $(cut -d' ' -f5,6 "$W/pairs" | tr ' ' '\n' | sort -u \
  | git -C "$CO" cat-file --batch-check='%(objecttype) %(objectname)' | awk '$2 == "missing" {print $1}') 2>/dev/null
OBJ=$(git -C "$CO" rev-parse --path-format=absolute --git-path objects)
one() {
  local pr=$1 at=$2 was=$3 now=$4 a=$5 b=$6 d=$W/$1-${6:0:12}-$RANDOM m out rc word
  m=$(git -C "$CO" rev-list -1 --first-parent --before="$at" origin/main)
  git init -q --bare "$d/o" && git init -q "$d/s" && echo "$OBJ" | tee "$d/o/objects/info/alternates" > "$d/s/.git/objects/info/alternates"
  git -C "$d/s" remote add origin "$d/o"
  git -C "$d/o" update-ref refs/heads/head "$b" 2>/dev/null
  out=$(timeout 300 python3 -I "$CO/tools/audit/seat/review_carry.py" --verdict-only --repo "$d/s" --main "$m" "$a" "$b" 2>&1); rc=$?
  case $rc in 0) word=CARRY ;; 1) word=FRESH-REVIEW ;; *) word="undecidable ($(printf '%s\n' "$out" | tail -n 1 | sed 's: in /.*::' | cut -c1-160))" ;; esac
  printf '#%s\t%s\t%s\tprior=%s\tnext=%s\t%s..%s\tmain=%s\n' "$pr" "$at" "$word" "$was" "$now" "${a:0:12}" "${b:0:12}" "${m:0:12}"
  rm -rf "$d"
}
export -f one; export CO W OBJ
xargs -P "${CARRY_REPLAY_JOBS:-2}" -L 1 bash -c 'one "$@"' _ < "$W/pairs" | sort > "$W/out"
cat "$W/out"
awk -F'\t' '
  { w = $3; sub(/ .*/, "", w); n[w]++; t++; if ($4 == "prior=merge") { pm[w]++; pt++ } }
  w == "CARRY" && $5 != "next=merge" { print "CARRY-THEN-BLOCKED " $1, $2, $4, $5, $6; cb++; if ($4 == "prior=merge") cbm++ }
  END { printf "RESULT pairs=%d\n", t
        split("CARRY FRESH-REVIEW undecidable", k, " ")
        for (i = 1; i <= 3; i++) printf "RESULT %s=%d after_merge=%d\n", k[i], n[k[i]], pm[k[i]]
        printf "RESULT carry_then_blocked=%d after_merge=%d\n", cb, cbm }' "$W/out"
