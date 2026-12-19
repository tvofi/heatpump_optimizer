STATUS: FINAL

# R12 pre-intake judge: D14 (recurring bug classes)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Input: `r12pre/find/D14-k1` (17), `-k2` (25), `-k3` (2), 44 findings in all, and verifier lenses `r12pre/verify/D14-L1`, `-L2`, `-L3`. Deduped against the already-judged `r12pre/judge/{D1,D10,D13,D15,D16,D17,D4,D5,D8}` issues.

## Rulings
- real: 39 (39 issues, no grouping: no two survivors share both an owning seam and one fix)
- duplicate-of: 4
  - D14-k1-2 -> [D5] Tooling comments outside seat/ carry sentences over 40 words
  - D14-k1-10 -> [D10] Unloaded entries' coordinators stay alive via pump_arbiter wiring
  - D14-k1-15 -> [D10] Persistent repair dhw_disinfection_switch_lost is never deleted
  - D14-k2-A1 -> [D1] Epoch-number stamps bypass the store load's ahead-of-clock instant bound
- void: 1. For D14-k2-E4 the harness count was keyed on topic_grammar.family. topic_grammar.owner_topic, the grammar's head-to-group rule, gives replan's answer on all 3 seams (divergent 0).
- security or privacy dropped: 0
- Severity: 9 medium, 30 low. Verifier majority, with three judge overrides to low: D14-k1-14, D14-k1-17 and D14-k2-B2.

## Judge re-measurement (load1 0.3 to 0.8, 4 cores, thread_factor 0.90 to 1.00; all count metrics)
Refuted by at least one lens, so re-run in full:
- D14-k1-14: 56 instances; the perturbation gives 55, and the probe's warnings go 0 -> 5; null 0. Real. The count includes deliberate sites, and three instances are already filed under D1.
- D14-k1-17: 14 instances and 4 diverging surfaces. A judge variant whose unavailable state keeps the unit gives 0, and a removed feed gives 4. Real, with a narrower trigger.
- D14-k2-B2: live 1066 of 2000 moved, copy 0, null 0. No production concurrent party was found, so the race is latent. Real, as hygiene.
- D14-k2-E4: void, as above.

Spot-checks of confirmed findings all reproduced:
- D14-k1-4: 1 instance, updates=1.
- D14-k2-B1: 4 of 4 outside the bar at cop 0.9; 0 at the null.
- D14-k2-C3: misjudged 2 -> 0 with --fix.
- D14-k3-1: metadata offenders 0 -> 3 under the state_class plant; the replay stays at 0.

## Carry
- D14-k1-1 touches the exact-head approval binding that CLAUDE.md rule 2 states. A fix at budget_raise_gate.py or merge_train.py is a policy change: owner approval before merge.

## Files
`JUDGE.json` holds every finding id with its ruling and reason. `issues.jsonl` holds one object per issue to file.
