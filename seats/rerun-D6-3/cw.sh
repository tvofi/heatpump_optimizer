#!/bin/bash
# usage: cw.sh <file> <claimcheck command...>: runs it and repeats RESULT contradicted[<file>]=N as `RESULT contradicted_file=N units`; nothing else
f=$1; shift
out=$(bash -c "$*"); rc=$?
printf '%s\n' "$out"
printf '%s\n' "$out" | awk -v p="RESULT contradicted[$f]=" 'index($0,p)==1{v=substr($0,length(p)+1); sub(/ .*/,"",v); print "RESULT contradicted_file=" v " units"}'
exit $rc
