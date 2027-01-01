n=$1; shift; s=$(date +%s); python3 "$@" > $O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s" >> $O/rc
