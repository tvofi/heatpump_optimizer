#!/bin/bash
# s7-02 null control: unedited copies
D=$HOME/rerun-D11-3; H=dev/audit/rounds/round13/D11/s7
rm -f "$D/N.tsv"
python3 $H/mutate.py --out "$D/N.tsv" --null > "$D/null_m.out" 2>&1
python3 $H/prepr_sections.py --null > "$D/null_p.out" 2>&1
cat "$D/null_m.out" "$D/null_p.out"
k=$(sed -n 's/^RESULT killed=\([0-9]*\).*/\1/p' "$D/null_m.out"); h=$(sed -n 's/^RESULT hung=\([0-9]*\).*/\1/p' "$D/null_m.out"); n=$(sed -n 's/^RESULT null_red=\([0-9]*\).*/\1/p' "$D/null_p.out")
echo "RESULT free_sites=$((k+h+n)) red_controls"
