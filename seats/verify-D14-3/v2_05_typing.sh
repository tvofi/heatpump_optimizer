#!/bin/bash
# V3 for D14-s2-05: does mypy, at the repository's pin, refuse the planted read? run: bash $HOME/verify-D14-3/v2_05_typing.sh
T=${TMPDIR:-/tmp}/v05mypy; python3 -m venv $T && $T/bin/pip -q install "$(grep -m1 -oE '^mypy==[0-9.]+' $HOME/audit-r13-D14-s2/tests/requirements-typing.txt || echo mypy)" 2>&1 | tail -1
cd $HOME/work/cp05_notifier; for f in base plant; do [ $f = base ] && git show HEAD~1:custom_components/heatpump_optimizer/notifier.py > $T/keep.py || cp custom_components/heatpump_optimizer/notifier.py $T/keep.py
 mkdir -p $T/$f/heatpump_optimizer; cp -r custom_components/heatpump_optimizer/. $T/$f/heatpump_optimizer/; cp $T/keep.py $T/$f/heatpump_optimizer/notifier.py
 (cd $T/$f; $T/bin/mypy --strict --ignore-missing-imports --follow-imports=silent heatpump_optimizer/notifier.py > out.txt 2>&1; echo "RESULT mypy $f rc=$? errors=$(grep -c ': error' out.txt) naming_key=$(grep -c zz_never out.txt)"; tail -n 1 out.txt); done
