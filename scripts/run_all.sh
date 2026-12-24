#!/bin/bash
# run_all.sh EVIDENCE_DIR [churn]: every number of this study, from the repository root of a full clone. About two minutes on four cores.
set -eu; EV=$(realpath "$1"); H=$(cd "$(dirname "$0")" && pwd); D=$H/../data; export PYTHONWARNINGS=ignore OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
[ "${2:-}" != churn ] || python3 "$H/churn.py" "$EV" "$D/churn.json"
cd "$H"
python3 weigh.py "$EV" ../data/churn.json ../data/weigh.json 600 > ../data/weigh.txt
python3 table.py ../data/weigh.json ../data/pin_vector.json ../proposed_weights.json > ../data/table.txt
python3 predict.py "$EV" ../data/churn.json ../data/predict.json 200 > ../data/predict.txt
python3 cost.py "$EV" ../data/churn.json ../data/cost.json 600 > ../data/cost.txt &
python3 evaluate.py "$EV" ../data/churn.json ../data/evaluate.json > ../data/evaluate.txt &
python3 form.py "$EV" ../data/churn.json ../data/form.json 200 > ../data/form.txt &
python3 rescore.py "$EV" ../proposed_weights.json ../data/rescore.json > ../data/rescore.txt & wait
