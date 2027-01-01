# whole.sh MODE SCRIPTSTEM TREE: one clean run to the end, MODE = record | use | plain
export HOME=@ROOT@ PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 D3MEMO_SAY=1
T=@TREES@; cd $T/c$3
[ $1 = plain ] || export D3MEMO=@ROOT@/memo D3MEMO_MODE=$1
TMPDIR=$T/ctmp$3 HPO_PLANDATA=$T/ctmp$3/plandata setsid nohup nice -n 5 @ROOT@/venv-memo/bin/python3 \
  @ROOT@/bin/ckpt.py whole tests/$2.py @ROOT@/work/whole-$1 > @ROOT@/work/logs/whole-$1-$2.log 2>&1 < /dev/null &
