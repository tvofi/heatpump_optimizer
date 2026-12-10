m=$1; t=$2; cd /root/rv/mut/wt_$m
s=$(date +%s); out=$(PYTHONPATH=tests/hastub timeout 3000 python3 $t 2>&1); rc=$?
echo "$m $t rc=$rc $(( $(date +%s)-s ))s :: $(echo "$out" | grep -E '^\s*FAIL' | head -2 | cut -c1-150 | tr '\n' '|') :: $(echo "$out" | tail -1 | cut -c1-150)"
