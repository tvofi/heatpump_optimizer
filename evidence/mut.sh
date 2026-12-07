#!/bin/bash
# usage: mut.sh name sed-expr
cd /tmp/rv; F=custom_components/heatpump_optimizer/coordinator.py
for spec in \
 "M1_2043_LINE_REVERT|2043s/global _PROCESS_WORKER, _JOB_IN_WORKER/global _PROCESS_WORKER/" \
 "M2_2115_GUARD_OFF|2115s/if _JOB_IN_WORKER is not None and _JOB_IN_WORKER\[0\] is cancelled:/if False:/" \
 "M3_2117_RAISE_DEL|2117s/raise/pass/" \
 "M4_2071_GUARD_OFF|2071s/if killed:/if False:/" \
 "M5_2056_GUARD_OFF|2056s/if cancelled is not None and cancelled.is_set():/if False:/" \
 "M6_2116_STMT_DEL|2116s/_JOB_IN_WORKER\[1\].kill()/pass/" \
 ; do
  n=${spec%%|*}; e=${spec#*|}
  sed -i "$e" $F
  echo "== $n: $(git diff --numstat $F)"; git diff -U0 $F | grep '^[+-] '
  /tmp/claude-0/K.sh
  git checkout -q $F
done
git status --short
