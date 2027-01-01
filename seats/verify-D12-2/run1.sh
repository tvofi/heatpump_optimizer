cd $HOME/audit-r13-baseline
export PYTHONPATH=tests/hastub
python3 $HOME/verify-D12-2/$1.py > $HOME/verify-D12-2/runs/$1.log 2>&1; echo "rc=$?" >> $HOME/verify-D12-2/runs/$1.log
