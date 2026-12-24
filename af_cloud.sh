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
for t in head base; do python3 "$s/eqc.py" "$w/$t" > "$out/eqc.$t" 2>&1 & python3 "$s/eqf.py" "$w/$t" 3 4 5 6 10 > "$out/eqf.$t" 2>&1 & done
wait
for k in eqc eqf; do cmp "$out/$k.head" "$out/$k.base" && echo "$k SAME $(wc -l < "$out/$k.head") lines" || echo "$k DIFFERS"; tail -1 "$out/$k.head" | cut -c1-100; done
python3 "$s/afm3.py" "$w/head" 2>&1 | tee "$out/mutants.txt"
for t in head base; do for m in none 40 60 63 75 100; do python3 "$s/rstr.py" "$w/$t" $m each1; done > "$out/rstr.$t" 2>&1 & done; wait
for t in head base; do for m in 60 75 90; do python3 "$s/drop.py" "$w/$t" $m 0 1 3 5 20; done > "$out/drop.$t" 2>&1 & done; wait
for k in small m4; do python3 "$s/chg.py" "$w/head" $k > "$out/chg.$k" 2>&1; echo "chg $k: $(tail -1 "$out/chg.$k")"; done
(cd "$w/head" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_rate.py --phases --check) > "$out/m4_rate.txt" 2>&1; echo "m4_rate --check rc=$?"
(cd "$w/base" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --json "$out/runs.base.json") > "$out/runs.base.txt" 2>&1
(cd "$w/head" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --json "$out/runs.head.json" --against "$out/runs.base.json") > "$out/runs.head.txt" 2>&1; echo "m4_runs: $(tail -1 "$out/runs.head.txt")"
for t in head base; do (cd "$w/$t" && PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --off) > "$out/runs.off.$t" 2>&1 & done; wait
cmp "$out/runs.off.head" "$out/runs.off.base" && echo "loop off SAME" || echo "loop off DIFFERS"
