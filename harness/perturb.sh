#!/bin/bash
# Writes a perturbed copy of the card for one finding's perturbation arm.
#   harness/perturb.sh <export root> <arm> <out.js>
# arms: axis   VALUE_LABEL_CLEAR_EM 0.8 -> 1.25                      (D4-k1-1)
#       chip   "Configure" baseline yTop+13 -> yTop+11               (D4-k1-2)
#       tab    layout-editor pipes tabindex 0 -> -1, boxes emitted in (x,y) order (D4-k1-3)
#       tabpipe  pipes tabindex 0 -> -1 only                          (D4-k1-3, partial arm)
#       null-overlap  plant .tile-k{margin-bottom:-14px} (detector self-test, P1 must rise)
#       null-contrast plant .tile-k{color:#ddd !important} (detector self-test, P2 must rise)
set -e
CARD="$1/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
case "$2" in
  axis) sed 's/^const VALUE_LABEL_CLEAR_EM = 0.8;/const VALUE_LABEL_CLEAR_EM = 1.25;/' "$CARD" > "$3" ;;
  chip) sed 's/y="${r2(yTop + 13)}">${esc(L("setup.configure"))}/y="${r2(yTop + 11)}">${esc(L("setup.configure"))}/' "$CARD" > "$3" ;;
  tabpipe) sed 's/` tabindex="0" role="button" aria-label="${esc($/` tabindex="-1" role="button" aria-label="${esc(/' "$CARD" > "$3" ;;
  tab) sed -e 's/` tabindex="0" role="button" aria-label="${esc($/` tabindex="-1" role="button" aria-label="${esc(/' \
           -e '/^  const chip = (x, yTop, h, pageLines, attr, aria) => {$/,/^  for (const b of boxes) {$/ s/^  for (const b of boxes) {$/  for (const b of [...boxes].sort((p, q) => p.x - q.x || p.y - q.y)) {/' "$CARD" > "$3" ;;
  null-overlap) sed '0,/^      \.tile-k {/s//      .tile-k { margin-bottom:-14px;/' "$CARD" > "$3" ;;
  null-contrast) sed '0,/^      \.tile-k {/s//      .tile-k { color:#dddddd !important;/' "$CARD" > "$3" ;;
  *) echo "unknown arm $2" >&2; exit 2 ;;
esac
if cmp -s "$CARD" "$3"; then echo "perturbation $2 did not apply" >&2; exit 2; fi
diff "$CARD" "$3" | head -8
