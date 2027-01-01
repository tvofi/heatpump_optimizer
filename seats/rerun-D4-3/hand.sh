#!/bin/sh
# by-hand arms: extra perturbations, and the raw per-cell rows for the leave-one-out figures
set -e
export HPO_PLANDATA="${TMPDIR:-/tmp}/hpo-d4/plan.json" NODE_PATH="$HOME/pwlane/node_modules" PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/pw-browsers"
D=dev/audit/rounds/round13/D4/s3
cd "$HOME/audit-r13-baseline"
node $D/findings.mjs --patch clock_24 > "$HOME/work/clock24.out"
node $D/drift_reach.mjs --unfold > "$HOME/work/unfold.out"
node $D/drift_reach.mjs --live-svg > "$HOME/work/livesvg.out"
node $D/render_grid.mjs --out "$HOME/work/sav.jsonl" --probe --states savings_page,score_open
node $D/render_grid.mjs --out "$HOME/work/loc.jsonl" --probe --states score_open,savings_page,tooltip_hover --vps 1280 --themes light --locale
node $D/render_grid.mjs --out "$HOME/work/tipE.jsonl" --probe --states tooltip_hover --langs en --vps 1280 --themes light --eur
