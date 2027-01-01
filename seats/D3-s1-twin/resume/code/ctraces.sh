# ctraces.sh: one traced clean run per big script, each in its own tree
export HOME=@ROOT@ D3_TRPY=@ROOT@/venv-tr/bin/python3
k=0
for s in features_actuation features_model features_surface features_dhw features features_plan entities finite_boundary; do
  w=@TREES@/c$k t=@TREES@/ctmp$k
  cd $w
  TMPDIR=$t HPO_PLANDATA=$t/plandata PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    setsid nohup nice -n 5 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/ckpt.py trace tests/$s.py \
    > @ROOT@/work/logs/ctrace-$s.log 2>&1 < /dev/null &
  k=$((k+1))
done
