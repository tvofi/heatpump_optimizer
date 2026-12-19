STATUS: FINAL

# D12 verifier, lens 2 of 3 (V2 independent)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees (one per sub-seat, removed after use). Input: r12pre/find/D12-k1 (1 finding), -k2 (3), -k3 (3): 7 findings, all examined. Security/privacy findings dropped: 0.

For each finding the finder's harness was re-run with its perturbation and null control (readings in `verdicts.jsonl` under `rerun`). An own harness with an own metric definition was also written and run on baseline, under an in-memory perturbation of the claimed cause, and on a null cell (`independent`; the scripts are under `harness/<tag>/`; `harness_path` fields name the scratch path they ran from). Every finder number reproduced exactly. All counts are contention-immune; load1 is recorded per run (0.5-2.9, shared box).

| id | verdict | finder harness (base -> perturbed / null) | own metric (base -> perturbed / null) | severity opinion |
|---|---|---|---|---|
| D12-k1-1 | confirm | phantom_rows 10 -> 0 / 0 | dead_advice 8 -> 0 / 0 | low-medium (advice display only; DHW row worse) |
| D12-k2-1 | confirm | qs_clear_stale 2 -> 0 / 0 | probes still in force 4/4 -> 0/4 / 0 lost; a None post also stays 4/4 (derive drops falsy) | medium |
| D12-k2-2 | confirm | lever_claims 3 -> 2 / ref 0 | phantom_sends 2 -> 0, payload_claims 2 -> 0 / 0 | low |
| D12-k2-3 | confirm | nowrite_adopted_cycles 3 -> 0 / write arm 3 | held_steps 30 -> 0, savings 23.321 -> 22.825 / flat prices 0 | low |
| D12-k3-1 | confirm | absorbed_kw 4.000 -> -0.217 / 0.000 | +2.250 kW -> span refused / 0.000 and +0.094 | low-medium |
| D12-k3-2 | confirm | switch_only cold/mild 2/4 -> 0/0 / 0/0 | sub-p_min ON steps 15 and 31 -> 0 / 0 | low-medium |
| D12-k3-3 | confirm | fabricated_fields 6 -> 0 / 0 | surface_vals 8 -> 2 (data key only) / 4 backed | low |

## Corrections to claims (not affecting the verdicts)
- D12-k3-2: the stated property "can(S') implies can(S) for S ⊆ S'" holds on the code (0 violations). The violated direction is the reverse: adding the set-point to {switch} removes can_duty_cycle. The bug as described (switch-only read as able to duty-cycle) stands. Consequence is an upper bound: docs/heat-curve.md:27-29 has the pump's own thermostat cycle a sub-p_min step, which a switch-only plant may do; no integration path splits a step.
- D12-k3-3 (and k2-2): heat_curve.commanded and ECL110_TOPIC_SLOTS are not the same set (the slots include ecl110_state_topic). On a state-topic-only install the ECL110 Displace sensor is available and shows 3.3 with nothing sent. A fix should gate on commanded.
- D12-k3-1: the finder harness line house_scale_step_at_charge_span always prints +0.0000 (its list is never filled), so its note that the scale did not step measured nothing. Own replay probe: single-zone d_room 0.00000 K for 7.0 vs 3.0 kW span heat (span heat never reaches the predicted room); two-zone +0.533 K, scale step 1.000 -> 1.010 per contaminated span. Severity rests on two-zone installs and the COP learner.
- D12-k2-3: a main-process patch of an optimizer method does not reach the solve worker subprocess (coordinator._run_in_process). The finder's perturbation acts through pickled parameters and is valid. The finder's 0.88 savings delta includes downgrading the whole valve model; the hold alone is 0.50 of 23.3 in the own run.
- D12-k1-1: advisor.py's header still states "Expected: phantom_rows=6"; the executed 10 matches the finding. A fix changes value-bearing coord_* goldens (sensor_advisor attribute), which a fixer must claim.
- D12-k2-2 and D12-k3-3 overlap on climate.ecl110_displace and HeatPumpActionSensor.ecl110_displace. k2-2 alone adds publish() returning True and ecl110_last_payload; k3-3 alone adds climate.ecl110_effective_displace.

## Step 4
No finding is a test-gap claim (all n/a). No test pins the switch-only can_duty_cycle surface, ecl110_last_payload, or the unseen-excursion path.

## Leads (unmeasured, out of these findings)
- topology advisor also lists buffer_tank_temp_entity on plants with no buffer (same class as k1-1).
- heat_curve.publish ignores publish_ecl110_topics' return value, so it returns True on a failed MQTT publish.
- On single-zone installs a counter span's measured heat never informs the house heat-loss learner (replay step), contaminated or not.
