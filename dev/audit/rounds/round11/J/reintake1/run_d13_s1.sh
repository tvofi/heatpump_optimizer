cd $HOME/j-main
export D13S1_CACHE=$HOME/judge/d13/tmp/s1c/window.json TMPDIR=$HOME/judge/d13/tmp
O=$HOME/judge/d13/out
PYTHONPATH=tests/hastub node dev/audit/rounds/round11/D13/s1/yield_rounds.mjs > $O/s1.main.out 2>&1; echo "exit=$?" >> $O/s1.main.out
for p in dedup,bus-union reshape; do PYTHONPATH=tests/hastub node dev/audit/rounds/round11/D13/s1/yield_rounds.mjs --perturb $p > $O/s1.main.$p.out 2>&1; echo "exit=$?" >> $O/s1.main.$p.out; done
echo S1DONE
