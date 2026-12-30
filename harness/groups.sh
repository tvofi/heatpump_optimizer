#!/bin/bash
one() { t=${1%%:*}; v=${1##*:}; cd "$HOME/w/$t"; echo "$v $(VARIANT=$v python3 $HOME/res/harness/groups.py $2 2>&1 | tail -1)" >> $HOME/res/groups.txt; }; export -f one
for h in "2 0" "2 1" "3 0" "3 1" "4 0" "4 1"; do for d in "winter_typical winter_cold" "shoulder shoulder" "winter_extreme winter_cold"; do for t in old:old fix:merged fix:raw patch:patch; do printf '%s\0%s\0' $t "$h $d"; done; done; done | xargs -0 -P 2 -n 2 bash -c 'one "$0" "$1"'
touch $HOME/done-groups
