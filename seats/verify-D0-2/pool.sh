#!/bin/bash
# Run jobs.txt (<name>|<command>) three at a time beside the lanes; logs in out/<name>.log
export PYTHONPATH=tests/hastub TMPDIR=$HOME/tmp-v O=$HOME/verify-D0-2/out PYTHONDONTWRITEBYTECODE=1; cd $HOME/audit-r13-D0-s2
xargs -a "$1" -d '\n' -P "${2:-3}" -I{} bash -c 'l="$1"; n=${l%%|*}; s=$(date +%s); bash -c "${l#*|}" > $O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s"' _ {}
