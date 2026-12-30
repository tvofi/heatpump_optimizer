# RESULT: ciproxy-brc-f24cf262-open

head=f24cf262ab6f829b5e3bc269699020f3df1e315d
target=f24cf262ab6f829b5e3bc269699020f3df1e315d
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=6b593a66ddcf76282674b7194561f1929688190c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
