#!/bin/bash
one() { cd "$HOME/w/fix"; VARIANT=$0 python3 $HOME/res/harness/cert_cells.py $1 2>&1 | grep -E 'two\||Error' | sed "s/^/$0 /" > $HOME/res/cert-$0-$1.txt; }; export -f one
for v in "$@"; do for c in dhw space; do printf '%s\0%s\0' $v $c; done; done | xargs -0 -P 3 -n 2 bash -c 'one "$1"' ; touch $HOME/done-cert
