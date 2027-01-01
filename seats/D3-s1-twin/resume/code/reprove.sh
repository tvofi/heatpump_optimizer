set -e
export HOME=@ROOT@ TMPDIR=@BOX@/tmp
echo 13 > @ROOT@/work/procs
cd @ROOT@/repo
for k in 0 1 2; do
  w=@TREES@/r$k
  if [ ! -d $w ]; then
    git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
    git -C $w commit -q --allow-empty -m "round 13 seat base"
    (cd $w && xargs -0 rm -f < @TREES@/deleted)
  fi
  mkdir -p @TREES@/rtmp$k
  (cd $w && TMPDIR=@TREES@/rtmp$k HPO_PLANDATA=@TREES@/rtmp$k/plandata PYTHONPATH=tests/hastub setsid nohup nice -n 10 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/reprove.py --work @ROOT@/work $k 3 > @ROOT@/work/logs/reprove-$k.log 2>&1 < /dev/null &)
done
sleep 60
cat @ROOT@/work/logs/reprove-*.log | head
cat @ROOT@/work/reprove.jsonl | cut -c1-250
