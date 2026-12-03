m=$1; d=$HOME/mut-$m
cd /home/user/heatpump_optimizer && git worktree add -q --detach $d e5338054d1d129c96a74e6f4cde4f2426ac08207
cd $d && python3 $HOME/mutants.py $m > $HOME/mut-$m.log 2>&1 || { echo "APPLY-FAIL" >> $HOME/mut-$m.log; exit 1; }
git diff --stat >> $HOME/mut-$m.log
PYTHONPATH=tests/hastub python3 -u tests/entities.py > $HOME/mut-$m.run 2>&1 &
pid=$!
until [ "$(grep -cE 'reads the survivor record and the ledger push writes it' $HOME/mut-$m.run)" -ge 1 ] || ! kill -0 $pid 2>/dev/null; do sleep 3; done
kill $pid 2>/dev/null
grep -E 'unmeasured anchor before a recorded|recorded by anchor and line text|rewrite the survivor record in place|reads the survivor record and the ledger push' $HOME/mut-$m.run | cut -c1-400 >> $HOME/mut-$m.log
echo DONE >> $HOME/mut-$m.log
