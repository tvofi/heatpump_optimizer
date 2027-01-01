set -e
export HOME=@ROOT@
cd @ROOT@/repo
T=@ROOT@/audit-r13-D3-s2-twin
mkdir -p /tmp/d3
git -C $T ls-files -z --deleted > /tmp/d3/deleted
for k in $(seq 0 15); do
  w=/tmp/d3/w$k
  [ -d $w ] && continue
  git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
  git -C $w commit -q --allow-empty -m "round 13 seat base"
  (cd $w && xargs -0 rm -f < /tmp/d3/deleted)
done
cd /tmp/d3/w0
PYTHONPATH=tests/hastub @ROOT@/venv-ci/bin/python3 @ROOT@/bin/d3_runner.py sites --work @ROOT@/work
@ROOT@/venv-ci/bin/python3 @ROOT@/bin/early.py
cat @ROOT@/warm.rc || echo warm-running
du -sh /tmp/d3
