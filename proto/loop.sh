# From the repository root: bash proto/loop.sh TREE DIR. TREE: the spike with cure.patch on it. DIR: holds loop.py (853350e6:proto/loop.py),
# solve.py, rows.json and extra.json (48ec9c61:d12_no_worse/). Four cores; the matrix rows take about 15 minutes. verdict.py reads the result.
for k in 0 1 2 3; do python3 proto/cycles.py "$1" "$2/loop.py" "$2/solve.py" "$2/rows.json" "$2/A.$k" $k/4 18750,alone 2 1 matrix & done; wait
python3 proto/verdict.py "$2"/A.?
