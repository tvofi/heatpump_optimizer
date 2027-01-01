#!/bin/bash
# run.sh <shots|receipt> <card.js> <tag> <out>: from a checkout's root, with playwright resolvable and HPO_PLANDATA set.
# The tail is appended to tests/card_browser.mjs's own fixtures, up to where that lane starts its browser.
set -eu
H=$(cd "$(dirname "$0")" && pwd); n=$(grep -n '^const browser = await chromium.launch' tests/card_browser.mjs | cut -d: -f1)
head -$((n-1)) tests/card_browser.mjs > "tests/lr_$1.mjs"; cat "$H/$1.mjs" >> "tests/lr_$1.mjs"; mkdir -p "$4"
LR_SRC=$2 LR_HEAD=$2 LR_TAG=$3 LR_OUT=$4 node "tests/lr_$1.mjs"
