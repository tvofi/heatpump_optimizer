# usage: mut.sh <name> <python edit snippet operating on files>
set -u
name=$1; shift
python3 - "$@" <<'PY'
import sys,re,pathlib
exec(sys.argv[1])
PY
PYTHONPATH=tests/hastub:tests python3 -c "import replay as R; print([ (n,d[:200]) for n, ok, d in R.controls() if not ok])" 2>&1 | tail -3
git checkout -q -- tests/ .github/
