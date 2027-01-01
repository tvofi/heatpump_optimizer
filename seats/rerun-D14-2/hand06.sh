cd "$HOME/audit-r13-D14-s3"
H=dev/audit/rounds/round13/D14/s3
B=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
echo "== main"; PYTHONPATH=tests/hastub python3 $H/cycle_calls.py 7aaeca63f4 $B > "$HOME/work/raw06-main.log" 2>&1; echo rc=$?
echo "== null-calls"; PYTHONPATH=tests/hastub python3 $H/cycle_calls.py $B $B > "$HOME/work/raw06-null.log" 2>&1; echo rc=$?
echo "== null-cost"; PYTHONPATH=tests/hastub python3 $H/cycle_cost_ab.py 3 9b111749ab 9b111749ab > "$HOME/work/raw06-costnull.log" 2>&1; echo rc=$?
