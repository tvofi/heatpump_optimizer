# RESULT: ciproxy-g2g1-a5b49561-gate2

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (74 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (73 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN to its end yet: running for 3 min, last line: ok   a plan whose cheapest steps open on an Off hour runs its due disinfection cycle where the whole hold fits: 60 C for three steps, asked of the store at no O
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
