#!/bin/bash
# pool.sh <jobs> <done-name>
cd $HOME; xargs -a $1 -P4 -d '\n' -I{} bash -c 'IFS="|" read -r a b c d e <<< "$1"; bash $HOME/res/scripts/run.sh "$a" "$b" "$c" "$d" "$e"' _ {}
touch $HOME/done-$2
