cd $HOME/audit-r13-baseline
export NODE_PATH=/usr/local/lib/node_modules_global HPO_PY=$HOME/venv-ci/bin/python3 PYTHON=$HOME/venv-ci/bin/python3 HPO_PLANDATA=$PLANDIR/plandata.json
D=dev/audit/rounds/round13/D4
r(){ echo "=== $*"; node "$@" 2>&1; }
r $D/s1/slot_cuts.mjs; r $D/s1/drift_reach.mjs; r $D/s1/drift_reach.mjs --unfold
r $D/s1/copy.mjs; r $D/s1/copy.mjs --perturb clock
for n in advisor_unpriced_overflow html_target_floor_gaps savings_table_overflow wi_field_overflow chart_secondary_line_contrast; do r $D/s1-twin/$n.mjs; done
