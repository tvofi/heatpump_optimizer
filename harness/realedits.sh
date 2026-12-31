#!/bin/bash
# realedits.sh LANE.PY CHECKOUT OUT: record tests/features_inputs.py clean, then five edits at the end of its FIRST section that leave a shared table or
# function changed for later, unedited sections. Whole script against four lanes cut by the clean recording (rule 4).
L=$1; C=$2; O=$3; cd $C; mkdir -p $O; S=tests/features_inputs.py
export PYTHONPATH=tests:tests/hastub PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
git checkout -q -- $S; [ -s $O/fi.json ] || python3 $L whole $S --rec $O/fi.json > $O/fi-whole.txt 2>&1
python3 $L plan $S --rec $O/fi.json --n 4 | tail -1
i=0
while IFS= read -r e; do i=$((i+1))
  git checkout -q -- $S
  python3 - "$S" "$e" <<'P'
import sys; p, e = sys.argv[1:]; s = open(p).read(); at = s.index('R.section("R11-SEAM-combi-split: the settlement counts'); open(p, "w").write(s[:at] + e + "\n" + s[at:])
P
  python3 $S > $O/w$i.txt 2>&1; w=$?
  for k in 1 2 3 4; do echo $k; done | xargs -P 4 -I{} sh -c "python3 $L lane $S --rec $O/fi.json --lane {}/4 --no-verify > $O/l$i-{}.txt 2>&1; echo \$? > $O/l$i-{}.rc"
  wf=$(grep -cE '^ +FAIL' $O/w$i.txt); lf=$(cat $O/l$i-[1-4].txt | grep -cE '^ +FAIL')
  echo "edit $i: whole rc $w, $wf FAIL lines | lanes rc $(cat $O/l$i-[1-4].rc | tr '\n' ' '), $lf FAIL lines | $(grep -h CARRIED $O/l$i-1.txt) | $e"
done <<'X'
pass  # null control: an edit that changes nothing
_in_const.POWER_UNIT_TO_KW["w"] = 0.01
_in_const.PRICE_ENERGY_TO_KWH["mwh"] = 0.01
_in_const.FLOW_UNIT_TO_KG_S.clear()
_in_const.INPUT_MAX_AGE_MINUTES.update({k: 0.001 for k in _in_const.INPUT_MAX_AGE_MINUTES})
heat_energy.math = None
X
git checkout -q -- $S
