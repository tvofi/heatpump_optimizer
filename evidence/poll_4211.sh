cd /home/user/heatpump_optimizer
for i in $(seq 1 60); do
  out=$(timeout 200 python3 tools/audit/seat/merge_train.py classify 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3 --pr 4211 2>&1); rc=$?
  echo "$(date -u +%H:%M:%SZ) rc=$rc $out" >> /tmp/tmp.aN2LfQRfr9/ev/classify_poll.txt
  [ $rc -ne 3 ] && break
  sleep 90
done
