# hand steps: second perturbation of D0-s1-01 and the full-grid aggregates of D0-s1-01 and D0-s1-02
cd $HOME/audit-r13-D0-s1
export PYTHONPATH=tests/hastub
PY=$HOME/venv-ci/bin/python3; S=dev/audit/rounds/round13/D0/s1; G=$HOME/work/grid
mkdir -p $G/dp $G/strict $G/race
c=winter_extreme/winter_mild/single-zone/dhw/plain/24h
$PY $S/dhw_dp.py --out $G/p2 --cells $c --floor-power 2.0 > $G/p2.log 2>&1
echo "p2 rc=$?"
for i in 0 1 2 3; do $PY $S/dhw_dp.py --shard $i/4 --out $G/dp > $G/dp$i.log 2>&1 & done; wait; echo "dp done $(cat $G/dp/*.jsonl | wc -l)"
for i in 0 1 2 3; do $PY $S/dhw_dp.py --close-shortfall --shard $i/4 --out $G/strict > $G/strict$i.log 2>&1 & done; wait; echo "strict done $(cat $G/strict/*.jsonl | wc -l)"
for i in 0 1 2 3; do $PY $S/race.py --filter /24h --shard $i/4 --out $G/race > $G/race$i.log 2>&1 & done; wait; echo "race done $(cat $G/race/*.jsonl | wc -l)"
git status --porcelain | head
touch $HOME/done-grid
