# RESULT: ciproxy-safety-d7fe903f-features

head=d7fe903fc087d162dc9927d5af9984a2512a72cc
target=d7fe903fc087d162dc9927d5af9984a2512a72cc
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=002bb47b4e831879d690a9c5aa29db0a2cc39e2d

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1 (939 s, logs/000.log)

    FAIL registry (d): a pass that restores nothing does not save the store, one that restores saves it once  [{'order': ['number.a', 'number.b'], 'cycle_none': (0, []), 'cycle_stale': (1, ['number.b'], ['_r11ar_a']), 'cycle_off': (2, ['number.a', 'number.b'], []), 'saves': (0, 2), 'forget': ["Removed w
    ok   registry (f): removing an entry with a neutral key still armed logs a warning naming the key
    Release of _r11ar_rel on mode_off failed: release failed
    ok   registry (e): a release consumer answering False stays armed, one answering True is disarmed, and one that raises stays armed and does not raise into the restore
    the last lines:
    |   ok   null: with detection enabled the switch is effective, and off publishes no key (#3862)
    |   ok   the cached burn reaches the solve with the switch off, and the switch lifts it (#3862)
    |   ok   null: with detection disabled the switch on leaves the cached burn in the solve (#3862)
    |   ok   precondition: the no-fire plan buys hot water in the two hours a fire suppresses (#3862)
    |   ok   null: with the switch off a fire suppresses discretionary hot water (#3862)
    |   ok   with the switch on the fire's hot-water plan equals the no-fire plan slot for slot (#3862)
    |   ok   null: an entity-reported fire blocks with the switch off (#3862)
    |   ok   the switch lifts an entity-reported fire's block, and the fire stays detected from the entity (#3862)
    |   ok   null: with the switch off a fire credits the space plan with free heat (#3862)
    |   ok   with the switch on the space plan gets no free-heat credit (#3862)
    |   ok   the published wood-fuel view is the same with the switch on as off (#3862)
    |   ok   with the switch on during a fire the learners stay frozen (#3862)
    |   ok   null: with no fire the switch freezes nothing (#3862)
    |   ok   the boost store carries the switch only while it is on (#3862)
    |   ok   a stored true restores the switch on; stored false or absent restores it off (#3862)
    |   ok   turning the switch off waits for the restore, then wins over the stored on (#3862)
    |   ok   null: diagnostics of an untouched coordinator report the switch off and not effective (#3862)
    |   ok   diagnostics report the switch on and, with detection disabled, not effective (#3862)
    |   ok   diagnostics report the switch on and, with detection enabled, effective (#3862)
    |   ok   a switch-plus-setpoint install clamps a sub-minimum level up to p_min and keeps off off
    |   ok   null control: the duty-cycle reading of 0.3 kW still runs when no floor is passed
    |   ok   the probe reports a fully metered install only when power and frequency are both present
    |   ok   from_mapping clamps only the unmetered write surface, and an explicit false opts out
    |   ok   the heating flow is the ceiling at full power and the floor set-point at p_min, and a configured ceiling moves it
    |   ok   the house learner freezes on an unmetered switch-plus-setpoint install and not on a metered one
    |   ok   flow_heat_c defaults to the arbiter's heating-flow constant
    |   ok   the baseline flow ceiling is the configured heating flow, not the literal 55
    | Traceback (most recent call last):
    |   File "./tests/features.py", line 77499, in <module>
    |     _pp_low = _pa._flow_target(
    |         _PaNS(mode="auto",
    |     ...<11 lines>...
    |         _PA_T0,
    |     )
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 802, in _flow_target
    |     stop_c = _combi_heat_stop_c(inp, curve)
    |   File "./custom_components/heatpump_optimizer/pump_arbiter.py", line 811, in _combi_heat_stop_c
    |     if not getattr(inp.params, "combi_store_limited", False):
    |                    ^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'params'
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=1: FAIL registry (d): a pass that restores nothing does not save the store, one that restores saves it once  [{'order': ['number.a', 'number.b'], 'cycle_none': (0, []), 'cycle_stale': (1, ['number.b'], ['_r11ar_a']), 'cycle_off': (2
VERDICT: INCOMPLETE
