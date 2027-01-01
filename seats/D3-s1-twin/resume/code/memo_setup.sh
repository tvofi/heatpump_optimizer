# the venv that carries d3memo, and the clean package's digests
set -e
export HOME=@ROOT@
cd @ROOT@
V=venv-memo/lib/python3.14/site-packages
[ -d venv-memo ] || cp -a "$(readlink -f venv-ci)" venv-memo
cp bin/d3memo.py $V/d3memo.py
echo "import os; os.environ.get('D3MEMO') and __import__('d3memo')" > $V/zz_d3memo.pth
mkdir -p memo
[ -f memo/meta ] || D3MEMO=@ROOT@/memo venv-memo/bin/python3 -c "import d3memo; d3memo.prepare('@TREES@/c0')"
ls -la memo
