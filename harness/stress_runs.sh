#!/bin/bash
# stress_runs.sh <tree:baseline:tag ...>: tests/stress.py itself, one tree after the other on an idle box, on the BLAS kernel CI judged
export OPENBLAS_CORETYPE=SkylakeX
for a in "$@"; do IFS=: read -r t ref tag <<< "$a"; cd "$HOME/w/$t"; s=$(date +%s); GOLDEN_REF=$ref PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 tests/stress.py > $HOME/res/gate-sky-$tag.log 2>&1; echo "EXIT $? after $(( $(date +%s) - s )) s" >> $HOME/res/gate-sky-$tag.log; touch $HOME/done-sky-$tag; done
