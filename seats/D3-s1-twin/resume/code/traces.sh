export HOME=@ROOT@
k=16
for s in features features_plan features_model features_actuation entities; do
  w=/tmp/d3/w$k
  if [ ! -d $w ]; then
    git -C @ROOT@/repo worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
    git -C $w commit -q --allow-empty -m "round 13 seat base"
    (cd $w && xargs -0 rm -f < /tmp/d3/deleted)
  fi
  mkdir -p /tmp/d3/tmp$k
  (cd $w && TMPDIR=/tmp/d3/tmp$k HPO_PLANDATA=/tmp/d3/tmp$k/plandata PYTHONPATH=tests/hastub setsid nohup nice -n 5 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/d3_runner.py trace --work @ROOT@/work --script tests/$s.py > @ROOT@/work/logs/trace5-$s.log 2>&1 &)
  k=$((k+1))
done
bash @ROOT@/bin/restart.sh
sleep 60
ps -u runner -o ni,pcpu,etime,args | grep "runner.py [t]race" | awk '{print $1,$2,$3,$NF}'
grep . @ROOT@/work/trace/*.progress
