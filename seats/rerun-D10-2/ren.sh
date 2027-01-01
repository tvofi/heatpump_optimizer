#!/bin/bash
# usage: ren.sh <from RESULT name> <to name> <command...>: runs the command, prints its lines, then <to>=<value of from>
from=$1; to=$2; shift 2
out=$(bash -c "$*"); rc=$?
printf '%s\n' "$out" | sed "/^RESULT $to=/d"
v=$(printf '%s\n' "$out" | sed -n "s/^RESULT $from=\([^ ]*\).*/\1/p" | tail -1)
echo "RESULT $to=$v count"
exit $rc
