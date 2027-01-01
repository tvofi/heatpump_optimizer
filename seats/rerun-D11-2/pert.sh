# s5-01/02 perturbation: run the added controls through refusal_mutants.py in a scratch copy, add the rows as second-control rows, re-count.
set -eu
T=$(mktemp -d "$HOME/work/pert.XXXXXX"); trap 'rm -rf "$T"' EXIT
cp -a . "$T/tree"; cd "$T/tree"; S=dev/audit/rounds/round13/D11/s5
CMAP=perturb_map.json MUTROOT="$T/mut" PYTHONPATH=tests/hastub python3 $S/refusal_mutants.py "$T/out.tsv" tools/audit/seat/review_packet.py tools/audit/seat/roster_sync.py >&2
cat "$T/out.tsv" >&2
cat "$T/out.tsv" >> $S/cross2.tsv
PYTHONPATH=tests/hastub python3 $S/classes.py
