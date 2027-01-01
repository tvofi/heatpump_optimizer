# on @FIRSTHOST@: tracing venv, tracing trees, traces of the big scripts
set -e
export HOME=@ROOT@
cd @ROOT@
if [ ! -d venv-tr ]; then
  cp -a "$(readlink -f venv-ci)" venv-tr
  cp bin/d3trace.py venv-tr/lib/python3.14/site-packages/d3trace.py
  echo "import d3trace" > venv-tr/lib/python3.14/site-packages/zz_d3trace.pth
fi
cp bin/d3trace.py venv-tr/lib/python3.14/site-packages/d3trace.py
mkdir -p work/ctrace work/logs
B=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
git -C @TREES@/w0 log -1 --format='w0 head %H %s'
git -C @TREES@/w0 status --short | head
git -C @TREES@/w0 worktree list | head -40
