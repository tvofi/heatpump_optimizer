# Draws chart-anatomy.svg with a card that paints its series in reverse, in a scratch copy of the tree ($1).
set -e
cd "$1"
f=custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
[ "$(sed -n '12988p' $f | tr -d ' ')" = "for(constsofvisible){" ]
sed -i '12988s/of visible)/of [...visible].reverse())/' $f
export PYTHONPATH=tests/hastub HPO_PLANDATA="${TMPDIR:-/tmp}/rerun-d6-plan1.json"
python3 tests/plan_view.py > plan1.log 2>&1
HPO_PLAN_TWO_ZONE=1 HPO_PLANDATA="${TMPDIR:-/tmp}/rerun-d6-plan2.json" python3 tests/plan_view.py > plan2.log 2>&1
HPO_PLANDATA_TWO_ZONE="${TMPDIR:-/tmp}/rerun-d6-plan2.json" node docs/img/card/make_card_figures.mjs > figs.log 2>&1
cp docs/img/card/chart-anatomy.svg "$2"
