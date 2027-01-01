#!/bin/bash
# s7-02 null control: unedited copies
rm -f $HOME/rerun-D11-3/N.tsv
python3 dev/audit/rounds/round13/D11/s7/mutate.py --out $HOME/rerun-D11-3/N.tsv --null > $HOME/rerun-D11-3/null_m.out 2>&1
python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --null > $HOME/rerun-D11-3/null_p.out 2>&1
cat $HOME/rerun-D11-3/null_m.out $HOME/rerun-D11-3/null_p.out
k=$(sed -n 's/^RESULT killed=\([0-9]*\).*/\1/p' $HOME/rerun-D11-3/null_m.out); h=$(sed -n 's/^RESULT hung=\([0-9]*\).*/\1/p' $HOME/rerun-D11-3/null_m.out); n=$(sed -n 's/^RESULT null_red=\([0-9]*\).*/\1/p' $HOME/rerun-D11-3/null_p.out)
echo "RESULT free_sites=$((k+h+n)) red_controls"
