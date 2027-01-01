#!/bin/bash
# V2 for D6-s10-06. Own metric: FAIL lines of the WHOLE tests/doc_claims.py beyond those of the unplanted copy (2: a missing archive file, no merge base), one wrong count appended to docs/architecture.md.
# usage: v2_plant.sh <git checkout of the tree without the ._ files>   Expected: 2 failed checks in clean, sensors_switches_actions and number_word; more in control_99_services. About 6 min, four runs side by side.
src=$1; W=$(mktemp -d)
one(){ cp -a "$src" "$W/$1"; cd "$W/$1"; [ -n "$2" ] && printf '\n%s\n' "$2" >> docs/architecture.md; PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py > "$W/$1.log" 2>&1; r=$?; echo "RESULT doc_claims_$1 rc=$r"; grep -E '^ *FAIL' "$W/$1.log" | cut -c1-200; }
one clean "" & one sensors_switches_actions "The integration has 99 sensors, 99 switches and 99 actions." & one number_word "The integration has ninety-nine services." & one control_99_services "The integration has 99 services." & wait
