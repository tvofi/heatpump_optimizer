#!/bin/bash
# v03_plant.sh: D5-s10-03, executed: a roster with a dead path citation planted in dev/programme/rosters/, then the no-argument brief_lint CI runs. Runs in the clone $HOME/work/trees/g03.
# Metric: lines of the default run's output naming the planted roster (wave-r99), and errors on it when linted by name.
cd "$HOME/work/trees/g03" || exit 2; p=dev/programme/rosters/wave-r99-groups.json
printf '{ "groups": [ this is not json\n' > $p; git add -N $p
node tools/policy/brief_lint.mjs > $HOME/work/v03-default.out 2>&1; echo "default rc=$?"
echo "RESULT default_mentions_planted=$(grep -c wave-r99 $HOME/work/v03-default.out) lines"
node tools/policy/brief_lint.mjs $p > $HOME/work/v03-named.out 2>&1; echo "named rc=$?"; echo "RESULT named_mentions_planted=$(grep -c wave-r99 $HOME/work/v03-named.out) lines"; head -5 $HOME/work/v03-named.out | cut -c1-300
