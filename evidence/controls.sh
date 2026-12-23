set -u
S=/home/user/heatpump_optimizer; D=$(mktemp -d /root/ctl.XXXX); git clone -q --shared --no-checkout $S $D/r; cd $D/r
C=$(git rev-parse $2^{commit}); git checkout -q --detach $C; git update-ref refs/remotes/origin/main $(git rev-parse $C^2)
[ $3 = base ] || git -C $S diff 7aaeca63f4 d064bb503b -- tests/structure.py | git apply -3 2>/dev/null || echo APPLY-FAIL
[ $1 != B ] || for i in 0 1 2 3 4 5 6 7 8 9; do echo "_PLANT_$i = $i" >> custom_components/heatpump_optimizer/optimizer.py; done
[ $1 != E ] || sed -i 's/"recorded_at": "[0-9a-f]*"/"recorded_at": "1111111111111111111111111111111111111111"/' tests/structure_budgets.json
python3 tests/structure.py > o.txt 2>&1; echo "== run $1 ($3) rc=$?"; grep -E 'gain |BREACHED|IMPROVED|PASSED|^FAIL|PR-local' o.txt
