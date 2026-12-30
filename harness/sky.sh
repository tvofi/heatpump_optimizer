#!/bin/bash
# the red rows on CI's BLAS kernel, trees interleaved, one process at a time
export OPENBLAS_CORETYPE=SkylakeX
for i in 1 2; do for t in old new patch patchA; do cd "$HOME/w/$t"; python3 $HOME/res/harness/skylake_ratio.py 2 winter/tariff+cycle winter/tariff+pv+cycle winter/pv winter/cycle 2>&1 | grep '^ratio' | sed "s/^/$t /" >> $HOME/res/sky.txt; done; done; touch $HOME/done-sky
