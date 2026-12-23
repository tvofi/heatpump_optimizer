# One PR on today's main: +260 lines of its own in optimizer.py; arms differ in recorded_at and in which structure.py judges.
# usage: rollback_sim.sh <base|head> <keep|rollback>
set -u
S=/home/user/heatpump_optimizer; H=80d94119ea65f630997a2ce6c6a209600090c0c2; MB=7aaeca63f4714c93fc586e68efb0b3bde8ec762a
D=$(mktemp -d /root/rb.XXXX); git clone -q --shared --no-checkout $S $D/r; cd $D/r
git config user.name hpo-fixer; git config user.email 70032254+tvofi@users.noreply.github.com
git checkout -q --detach $H 2>/dev/null
[ $1 = head ] || { git checkout -q $MB -- tests/structure.py; git commit -qm "base rule"; }
git update-ref refs/remotes/origin/main HEAD   # main already carries the judging structure.py
python3 - <<'P'
p="custom_components/heatpump_optimizer/optimizer.py"; t=open(p).read(); open(p,"w").write("#pad\n"*260+t)
P
OLD=$(git rev-parse 59b17e97ae^1)
[ $2 = keep ] || sed -i "s/\"recorded_at\": \"[0-9a-f]*\"/\"recorded_at\": \"$OLD\"/" tests/structure_budgets.json
git commit -qam "PR: own growth"; 
echo "== rule=$1 recorded_at=$2 diff:"; git diff --stat origin/main HEAD | cat; git diff origin/main HEAD -- tests/structure_budgets.json | grep '^[-+] '
printf "## Raise justification\n\nnone\n" > $D/body.md; python3 -I tools/policy/budget_raise_gate.py --check-body $D/body.md --base $(git rev-parse origin/main) --head $(git rev-parse HEAD) 2>&1 | tail -4; echo "raise gate rc=${PIPESTATUS[0]}"
python3 tests/structure.py > $D/o.txt 2>&1; echo "structure.py rc=$?"; grep -E '^FAIL|BREACHED|IMPROVED|PASSED|landed at|PR-local|gain ' $D/o.txt
