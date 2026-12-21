# #4332 ci_time: the coverage stage's wall, old instrument vs new, one tree

Tree: 46536c9627fda06ce579e2b68925514c33b4e6b8 (PR #4332 head), merge base 1a50e099de2c2955cd79d06721002e18b7d9e1fc. Host: 4 CPUs (`nproc` 4), coverage 7.18.0 from tests/requirements-coverage.txt in $W5P_WORK/site; the two runs ran back to back, nothing else measured on the host.

- before (old instrument, `git show 1a50e099de2c2955cd79d06721002e18b7d9e1fc:tools/coverage/coverage_tree.sh > old.sh`): `W5P_WORK=$(mktemp -d) bash -c 'a=$(date +%s); bash old.sh fast; echo $(( $(date +%s)-a ))'`
- after (new instrument at the head): `W5P_WORK=$(mktemp -d) bash -c 'a=$(date +%s); bash tools/coverage/coverage_tree.sh fast; echo $(( $(date +%s)-a ))'`

## Timing lines

```
old start 2026-12-17T15:11:28Z
old rc=0 wall=2351s end 2026-12-17T15:50:39Z
new start 2026-12-17T15:50:39Z
new rc=0 wall=1065s end 2026-12-17T16:08:24Z
```

## Per-script walls, old instrument

```
ran tests/assistant.py exit=0 wall=3s
ran tests/block_duty.py exit=0 wall=12s
ran tests/boost_drift_replay.py exit=0 wall=240s
ran tests/boost_duration.py exit=0 wall=1s
ran tests/config_flow_steps.py exit=0 wall=24s
ran tests/cycle_lane.py exit=0 wall=52s
ran tests/debug_collect.py exit=0 wall=1s
ran tests/deployment_shape.py exit=0 wall=2s
ran tests/doc_claims.py exit=1 wall=187s
ran tests/entities.py exit=0 wall=1023s
ran tests/features.py exit=0 wall=946s
ran tests/features_actuation.py exit=0 wall=4s
ran tests/features_cycle.py exit=0 wall=1s
ran tests/features_inputs.py exit=0 wall=24s
ran tests/features_model.py exit=0 wall=15s
ran tests/features_plan.py exit=0 wall=659s
ran tests/features_surface.py exit=0 wall=44s
ran tests/finite_boundary.py exit=0 wall=99s
ran tests/frontend.py exit=0 wall=0s
ran tests/golden.py exit=1 wall=131s
ran tests/guard_pins.py exit=0 wall=9s
ran tests/ha_contract.py exit=0 wall=1s
ran tests/manual_plan.py exit=0 wall=6s
ran tests/open_meteo.py exit=0 wall=0s
ran tests/plan_view.py exit=0 wall=1s
ran tests/solar_alignment.py exit=0 wall=1s
ran tests/structure.py exit=0 wall=23s
ran tests/typing_ruler.py exit=0 wall=20s
ran tests/wood_advisor.py exit=0 wall=1s
```

## Per-script walls, new instrument

```
ran tests/assistant.py exit=0 wall=3s
ran tests/block_duty.py exit=0 wall=12s
ran tests/boost_drift_replay.py exit=0 wall=208s
ran tests/boost_duration.py exit=0 wall=1s
ran tests/config_flow_steps.py exit=0 wall=25s
ran tests/cycle_lane.py exit=0 wall=59s
ran tests/debug_collect.py exit=0 wall=1s
ran tests/deployment_shape.py exit=0 wall=2s
ran tests/doc_claims.py exit=1 wall=185s
ran tests/entities.py exit=0 wall=1017s
ran tests/features.py exit=0 wall=917s
ran tests/features_actuation.py exit=0 wall=4s
ran tests/features_cycle.py exit=0 wall=1s
ran tests/features_inputs.py exit=0 wall=22s
ran tests/features_model.py exit=0 wall=15s
ran tests/features_plan.py exit=0 wall=638s
ran tests/features_surface.py exit=0 wall=43s
ran tests/finite_boundary.py exit=0 wall=98s
ran tests/frontend.py exit=0 wall=0s
ran tests/golden.py exit=1 wall=134s
ran tests/guard_pins.py exit=0 wall=9s
ran tests/ha_contract.py exit=0 wall=1s
ran tests/manual_plan.py exit=0 wall=6s
ran tests/open_meteo.py exit=0 wall=0s
ran tests/plan_view.py exit=0 wall=0s
ran tests/solar_alignment.py exit=0 wall=1s
ran tests/structure.py exit=0 wall=24s
ran tests/typing_ruler.py exit=0 wall=17s
ran tests/wood_advisor.py exit=0 wall=0s
```

## Same measurement

`coverage.json` with `meta` dropped: sha1 95e1f4e6613123cb5ff67ab356a5fd921c5310eb old, 95e1f4e6613123cb5ff67ab356a5fd921c5310eb new. `python3 -I -S tests/coverage_ratchet.py --coverage <json>` output sha1 58b74c468420fbd64692b73eefd71b25d56d2492 old, 58b74c468420fbd64692b73eefd71b25d56d2492 new; `cmp` reports both pairs identical.
