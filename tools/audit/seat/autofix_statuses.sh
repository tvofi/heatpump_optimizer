#!/bin/bash
# autofix_statuses.sh <out-dir> [pages]: what the two repairing autofix jobs
# actually answered, re-derived from their job logs (R9-CI-1).
#
# For the newest <pages> x 100 pull_request runs of ci.yml (default 3), it
# lists every `tests / mutation-autofix` and `tests / closures-autofix` job
# that ran (the umbrella names a called job `<unit> / <job>`; runs before the
# R10-CI-LAYOUT P2b cut-over are tests.yml's and are not read), reads the
# `AUTOFIX: <status>` line from each job's log, and, for a closures-autofix
# skip, names the failure heading the same run's `tests / closures` job printed
# (UNDER-SCOPED, INERT READS UNDER-APPROXIMATED, PHANTOM, NOT A FILE). It
# prints the status counts, then the API failures beside them: a log GitHub
# no longer serves (they expire) is counted, never read as a status, so a
# count is over the logs it could read and says how many it could not.
#
# Paced for the shared API quota (owner, 2026-10-07): one call a second at
# most, and each run's job list is fetched once and cached under jobs/.
# Writes <out-dir>/runs.tsv, jobs.tsv, status.tsv, jobs/ and logs/. Needs `gh`.
#   autofix_statuses.sh --self-test   offline, over a stub gh, job-log reader and sleep
set -uo pipefail
self_test() {
  local w self out n=0 bad=0
  self=$(cd "$(dirname "$0")" && pwd)/$(basename "$0"); w=$(mktemp -d); mkdir "$w/bin"
  ck() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "  ok   $1"; else bad=$((bad + 1)); echo "  FAIL $1: $2, not $3"; fi; }
  # two runs: 1 holds a changed mutation-autofix and a closures-autofix that skipped, 2 a job list that cannot be read
  cat > "$w/bin/gh" <<'GH'
#!/bin/bash
case "$*" in
  *ci.yml/runs*" page=1 "*) printf '1\tb1\taaaaaaaaaa\n2\tb2\tbbbbbbbbbb\n' ;;
  *ci.yml/runs*) exit 1 ;;
  *actions/runs/1/jobs*) cat "$FIX/jobs.json" ;;
  *) exit 1 ;;
esac
GH
  cat > "$w/bin/python3" <<'PY'
#!/bin/bash
[ "$2" = job-log ] && [ -f "$FIX/$3.log" ] && exec cat "$FIX/$3.log"
exit 1
PY
  printf '#!/bin/bash\n' > "$w/bin/sleep"; chmod +x "$w"/bin/*
  printf '{"jobs":[%s,%s,%s,%s]}\n' \
    '{"id":11,"name":"tests / mutation-autofix","conclusion":"success"}' \
    '{"id":12,"name":"tests / closures-autofix","conclusion":"success"}' \
    '{"id":13,"name":"tests / closures","conclusion":"failure"}' \
    '{"id":14,"name":"tests / fast (3.14)","conclusion":"success"}' > "$w/jobs.json"
  echo 'x AUTOFIX: changed' > "$w/11.log"; echo 'x AUTOFIX: skip-merge-failed' > "$w/12.log"; echo 'UNDER-SCOPED: a' > "$w/13.log"
  run() { FIX=$w PATH="$w/bin:$PATH" bash "$self" "$w/$1" "${@:2}" 2>&1; }
  out=$(run a 2)
  ck "each job's answer is read, a closures skip with its heading" \
    "$(cut -f5,7,8 "$w/a/status.tsv" | tr '\t\n' ' ;')" "tests / mutation-autofix changed -;tests / closures-autofix skip-merge-failed UNDER-SCOPED;"
  ck "a page and a job list that cannot be read are counted beside the totals" \
    "$(grep -oE '\((page|job-list|log) failures: [0-9]+\)' <<< "$out" | tr -dc '0-9\n' | paste -sd, -)" 1,1,0
  rm "$w/11.log"; out=$(run b 1)
  ck "a log that is gone is a failure, never a status" "$(wc -l < "$w/b/status.tsv" | tr -d ' ') $(grep -c 'log failures: 1)' <<< "$out")" "1 1"
  run c two > /dev/null; ck "a page count that is no number is refused" $? 2
  rm -rf "${w:?}"
  echo "autofix_statuses self-test: $n checks, $bad failed"
  [ "$bad" = 0 ]
}
if [ "${1:-}" = --self-test ]; then self_test; exit; fi
OUT=${1:?usage: autofix_statuses.sh <out-dir> [pages]}
PAGES=${2:-3}
R=tvofi/heatpump_optimizer
# Job logs are read by merge_train.job_log (`job-log`), the one reader.
SEAT=$(cd "$(dirname "$0")" && pwd)
joblog() { sleep 1; python3 "$SEAT/merge_train.py" job-log "$1" "$R"; }
api() { sleep 1; gh api "$@"; }
mkdir -p "$OUT/logs" "$OUT/jobs"
cd "$OUT" || exit 2
: > runs.tsv
rf=0
# Not `seq 1 "$PAGES"`: BSD seq counts DOWN from 1 when PAGES is 0.
case $PAGES in ''|*[!0-9]*) echo "pages must be a whole number" >&2; exit 2 ;; esac
for ((p = 1; p <= PAGES; p++)); do
  api -X GET "repos/$R/actions/workflows/ci.yml/runs" -f event=pull_request \
    -f per_page=100 -f page="$p" \
    --jq '.workflow_runs[] | [.id, .head_branch, .head_sha[0:10]] | @tsv' >> runs.tsv \
    || rf=$((rf + 1))
done
jf=0
: > jobs.tsv
while IFS=$'\t' read -r run br sha; do
  j=jobs/$run.json
  [ -s "$j" ] || api "repos/$R/actions/runs/$run/jobs?per_page=100" > "$j" \
    || { jf=$((jf + 1)); rm -f "$j"; continue; }
  out=$(jq -r '.jobs[]
      | select(.name == "tests / mutation-autofix" or .name == "tests / closures-autofix")
      | select(.conclusion != "skipped" and .conclusion != null)
      | [.id, .name, .conclusion] | @tsv' "$j")
  [ -n "$out" ] && printf '%s\n' "$out" \
    | awk -v r="$run" -v b="$br" -v s="$sha" -F'\t' '{print r"\t"b"\t"s"\t"$0}' >> jobs.tsv
done < runs.tsv
lf=0
: > status.tsv
while IFS=$'\t' read -r run br sha jid name concl; do
  f=logs/$jid.log
  [ -s "$f" ] || joblog "$jid" > "$f" 2>/dev/null \
    || { lf=$((lf + 1)); rm -f "$f"; continue; }
  st=$(grep -m1 -oE 'AUTOFIX: [a-z-]+' "$f" | cut -d' ' -f2)
  why=-
  if [ "$name" = "tests / closures-autofix" ] && [ "${st:-}" != changed ]; then
    cj=$(jq -r '.jobs[] | select(.name == "tests / closures") | .id' "jobs/$run.json")
    c=logs/closures-$cj.log
    if [ -n "$cj" ] && { [ -s "$c" ] || joblog "$cj" > "$c" 2>/dev/null; }; then
      why=$(grep -oE '(UNDER-SCOPED|INERT READS UNDER-APPROXIMATED|PHANTOM|NOT A FILE):' "$c" \
        | sort -u | tr -d ':' | paste -sd, -)
    else
      lf=$((lf + 1)); rm -f "$c"; why=log-unavailable
    fi
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$run" "$br" "$sha" "$jid" "$name" \
    "$concl" "${st:-<none>}" "${why:--}" >> status.tsv
done < jobs.tsv
echo "runs listed: $(wc -l < runs.tsv | tr -d ' ') (page failures: $rf)"
echo "autofix jobs that ran: $(wc -l < jobs.tsv | tr -d ' ') (job-list failures: $jf)"
echo "statuses read: $(wc -l < status.tsv | tr -d ' ') (log failures: $lf)"
cut -f5,7,8 status.tsv | sort | uniq -c | sort -rn
