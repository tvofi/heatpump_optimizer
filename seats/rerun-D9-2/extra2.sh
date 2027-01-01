cd $HOME/work/hist
git fetch -q --unshallow origin 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 || git fetch -q --depth 100000 origin 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
git cat-file -t 39b77a4679
echo "=== D9-s3-04-run"; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/valve_drift.py 2>&1 | tail -30; echo "rc=${PIPESTATUS[0]}"
cd $HOME/audit-r13-baseline
echo "=== D9-s3-02-retake"; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/family_cpu_2x.py
