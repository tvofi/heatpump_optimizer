# Round 5. From the repository root: bash proto/wood.sh <empty dir>. Four cores.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 O=$1
git show 80b110546be2e613db59dfa0233fe80ed6cfb04c:d12_no_worse/rows.json > $O/rows.json
for k in 0 1 2 3; do python3 proto/wood.py play $O/rows.json $k/4 $O/w$k & done; wait
python3 proto/wood.py tally $O/w? > $O/wood.out
