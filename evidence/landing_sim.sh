# reviewer's landing simulation: d4bd8ed29e (#3735 merge head) with this PR's structure.py ratchet() code
set -u
S=/home/user/heatpump_optimizer; D=$(mktemp -d /root/sim.XXXX); git clone -q --shared --no-checkout $S $D/r; cd $D/r
git config user.name hpo-fixer; git config user.email 70032254+tvofi@users.noreply.github.com
git checkout -q --detach d4bd8ed29e9bd50fa7f17263c9783acbe603faa4
BASE=$(git rev-parse d4bd8ed29e^2); git update-ref refs/remotes/origin/main $BASE
git -C $S diff 7aaeca63f4 80d94119ea65f630997a2ce6c6a209600090c0c2 -- tests/structure.py | git apply -3 || echo APPLY-FAIL
git commit -qam "delta rule"
run(){ python3 tests/structure.py > $D/$1.txt 2>&1; echo "== $1 rc=$?"; grep -E 'module_excess_loc|BREACHED|IMPROVED|PASSED|^FAIL' $D/$1.txt | grep -v RESULT; }
echo "base=$BASE head=$(git rev-parse HEAD) recorded_at=$(grep recorded_at tests/structure_budgets.json)"
run pr_head
# land it: a merge commit on main, exactly what a push to main then grades
git checkout -q --detach $BASE; git merge -q --no-ff --no-edit $(git rev-parse HEAD@{1}) || echo MERGE-FAIL
git update-ref refs/remotes/origin/main HEAD
run main_after_landing
# an unrelated PR opened on that main
echo "# unrelated" >> README.md; git commit -qam unrelated
run unrelated_pr
echo DIR $D
