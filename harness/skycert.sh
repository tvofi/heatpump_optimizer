#!/bin/bash
# the hot-water certificates on CI's BLAS kernel, for the controls
export OPENBLAS_CORETYPE=SkylakeX
for v in new:main old:old patch:B patchD:D; do ( cd "$HOME/w/${v%%:*}"; python3 $HOME/res/harness/cert_cells.py dhw 2>&1 | awk -v v="${v##*:}" '/dhw/{print v" "$0}' > "$HOME/res/skycert-${v##*:}.txt" ) & done; wait; touch $HOME/done-skycert
