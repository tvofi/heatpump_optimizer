#!/bin/sh
# wrapper: pick.sh <output file> <RESULT name printed> <name to print it as>
v=$(grep -m1 "^RESULT $2=" "$1" | sed "s/^RESULT $2=//")
[ -n "$v" ] && echo "RESULT $3=$v"
