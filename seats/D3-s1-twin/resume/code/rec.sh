# rec.sh MODE STEM TREE: refresh the module in its venv, then whole.sh
cp @ROOT@/bin/d3memo.py @ROOT@/venv-memo/lib/python3.14/site-packages/d3memo.py
bash @ROOT@/bin/whole.sh "$@"
