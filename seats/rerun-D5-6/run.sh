export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd $HOME/audit-r13-baseline || exit 1
for i in 1 2 3 4; do
  python3 tools/audit/judge_batch.py --input $HOME/rerun-D5-6/s$i.json --label rerun-D5-6 --out-json $HOME/rerun-D5-6/rows$i.json --out-md $HOME/rerun-D5-6/rows$i.md
  echo "SHARD $i rc=$?"
done
