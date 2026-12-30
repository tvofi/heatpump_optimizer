#!/bin/bash
# D on CI's BLAS kernel, one process at a time: the ratios of the red rows, then the ftol check, the certificates and the equal groups on that kernel
export OPENBLAS_CORETYPE=SkylakeX VARIANT=early1inplacelate1; cd "$HOME/w/fix"
for i in 1 2; do python3 $HOME/res/harness/skylake_ratio.py 2 winter/tariff+cycle winter/tariff+pv+cycle winter/pv winter/cycle 2>&1 | awk '/^ratio/{print "D "$0}' >> $HOME/res/skyd.txt; done
for f in ftol_case.py cert_cells.py split8.py; do python3 $HOME/res/harness/$f 2>&1 | awk '/winter|K=/{print "D sky "$0}' >> $HOME/res/skyd.txt; done; touch $HOME/done-skyd
