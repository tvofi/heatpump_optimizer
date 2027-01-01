#!/bin/bash
# V2 for D14-s2-03. Metric: single-line edits of a slider's min in the production card that tests/card.mjs, the class ratchet and card_browser.mjs all accept.
# run: bash $HOME/verify-D14-3/v2_03_sliders.sh [arm name]
ARM="$1"; . $HOME/verify-D14-3/lib.sh; C=$HOME/work/cp03_${1:-all}; mk $C; cd $C; export HPO_PLANDATA=${TMPDIR:-/tmp}/verify-D14-3-03-${1:-all}-plandata.json; J=$P/www/heatpump-optimizer-card.js
go(){ n=$1; case "$n" in *"$ARM"*) ;; *) return;; esac; git checkout -q -- .; [ -n "$2" ] && { sed -i "$2" $J; [ "$(git diff --numstat | cut -f1)" = 1 ] || { echo "RESULT $n edit not one line"; return; }; }
 python3 tests/plan_view.py > pv.txt 2>&1; a=$?
 node tests/card.mjs > c.txt 2>&1; b=$?; python3 tools/audit/classes/n_step_grid.py --no-card > g.txt 2>&1; python3 tools/audit/classes/n_step_grid.py > f.txt 2>&1
 node tests/card_browser.mjs > w.txt 2>&1; w=$?
 echo "RESULT $n plan_view=$a card.mjs=$b ratchet_form=$(grep -o 'seams_total=[0-9]*' g.txt) full=$(grep -o 'seams_total=[0-9]*' f.txt) card_browser=$w $(grep -E 'FAIL|✗' w.txt | head -2 | cut -c1-160)"; }
go base ""; go temp_min_16.25 's/class="wi-temp" min="16"/class="wi-temp" min="16.25"/'; go dhw_min_35.5_step_kept 's/class="wi-dhw-min" min="35"/class="wi-dhw-min" min="35.03"/'; go frac_min_0.615 's/class="wi-quiet-frac" min="0.6"/class="wi-quiet-frac" min="0.615"/'; go frac_step_0.05 's/max="1" step="0.01"/max="1" step="0.05"/'
