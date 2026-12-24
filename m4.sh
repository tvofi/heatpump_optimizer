#!/bin/bash
# af_cloud.sh <head sha> <dir with these scripts> <out dir>: the hand mutants of actuation-feedback r2, and the proof
# that a slow meter's runs equal batch B's (ae0c5f19 production) bit for bit. Run in the repository, any CWD-clean tree.
set -u
h=$1; s=$2; out=$3; b=ae0c5f19093cd65c19e4887262a3099140c87f99; w=$(mktemp -d); mkdir -p "$out"
mkdir -p "$w/head" "$w/base"
git archive "$h" custom_components tests dev/audit/harnesses docs | tar -x -C "$w/head"
git archive "$b" custom_components tests dev/audit/harnesses | tar -x -C "$w/base"
sed -e 's/held\.trim_k))/getattr(held, "trim_k", 0.0)))/' -e '/for rate in (_fb_pa.state_for/d' -e '/rate.late = not paced/d' "$w/head/tests/plants.py" > "$w/base/tests/plants.py"; cp "$w"/head/dev/audit/harnesses/m4_*.py "$w/base/dev/audit/harnesses/"
export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
(cd "$w/base" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --json "$out/runs.base.json") > "$out/runs.base.txt" 2>&1
(cd "$w/head" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --json "$out/runs.head.json" --against "$out/runs.base.json") > "$out/runs.head.txt" 2>&1; echo "m4_runs: $(tail -1 "$out/runs.head.txt")"
for t in head base; do (cd "$w/$t" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --off) > "$out/runs.off.$t" 2>&1 & done; wait
cmp "$out/runs.off.head" "$out/runs.off.base" && echo "loop off SAME" || echo "loop off DIFFERS"
