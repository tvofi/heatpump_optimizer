#!/bin/bash
# V2 for D14-s2-01. Metric: how many new one-line seams appended to a production module (tariff.py) the unmodified gate script accepts per class.
# run: bash $HOME/verify-D14-3/v2_01_slack.sh
. $HOME/verify-D14-3/lib.sh; C=$HOME/work/cp01; mk $C; cd $C
go(){ cls=$1; n=$2; git checkout -q -- .; for i in $(seq 1 $n); do
 if [ $cls = P7 ]; then printf '\ndef zz%s(a: "datetime", b: "datetime") -> bool: return a < b\n' $i; else printf '\n\ndef zz%s(raw):\n    try:\n        pos = float(raw["position"])\n    except (KeyError, TypeError, ValueError):\n        return None\n    return pos\n' $i; fi; done >> $P/tariff.py
 python3 tests/class_ratchet.py $cls > out.txt 2>&1; echo "RESULT $cls planted=$n rc=$? $(grep -E "^(ok|FAIL) +$cls" out.txt | head -1 | cut -c1-120)"; }
for n in 0 1 2; do go P7 $n; done; for n in 0 1 4 5; do go P1 $n; done
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"
