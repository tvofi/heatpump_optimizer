# usage: mkprelude.sh <worktree> <out>
cd $1; export PYTHONPATH=tests/hastub
S="# R11-SEAM-actuation-release (ADR-004"; E="# ---- B1/B2 (D16-s3-02)"
python3 tools/audit/seat/features_block.py --emit-prelude $2.deps "$S" "$E" >$2.log 2>&1 || { echo EMITFAIL; tail -5 $2.log; }
a=$(grep -nF "$S" tests/features.py | head -1 | cut -d: -f1); b=$(grep -nF "$E" tests/features.py | head -1 | cut -d: -f1)
{ cat $2.deps; sed -n "${a},$((b-1))p" tests/features.py; } > $2
wc -l $2
