INCOMPLETE (stopped on orchestrator NOTE: a newer head, 960fe257, is tested by other boxes)
Head tested: 334ce79f4bf806cb2a06706be468c03bba2ca99c (refs/heads/handoff-wip/r12-m2-final-alt). Base of checks: e6494df9f1. PYTHONPATH=tests/hastub.
Missing from this head: 277b32a5ae and 7175ebbb1d (per the NOTE). No check was run on 960fe257.

## Stacked on 3321d46ddb
Order pieces 1-5; piece 6 (both COORD_ARGUMENT and WHATIF_ARGUMENT added, both killed by tests/block_duty.py; topology.py wording already right);
piece 7 (six coord_* claim lines, claims-for 11.3.5); piece 9 (houses-fixes, 3 commits); piece 10 (e58e20cb1a); 0675061164 (per inbox NOTE; the order had said skip).
c33 loop cap mutant (combi stop removed in pump_arbiter._feedback_bounds): KILLED by guard_pins.py, NULL survived.

## Hand-combined conflicts
- closeout.py: identical to bf5863b844's file. 64 check() names on each side and after; one name is the later side's rewording. Self-test 77/0.
- guard_pins.py: both sides kept. Names 3321d46ddb 1387, 129ff01183 1363, after 1403; none of 3321d46ddb's missing. One name of 129ff01183 is absent
  ('r12-i2 ... dhw_charges _StoreProgram.plan yields GIL'), removed on 3321d46ddb's side by 6e823b02f3 together with the sleep it checked.
- 7 catalogues pump_duty_mode: word-level three-way merge, both sides' changes, no key kept from one side only.
- docs/configuration.md: intro sentence and No cooling circuit row from 6299060a26; mode entity row from 3321d46ddb.

## Results at 334ce79f4b (rc | last line)
structure 0 | STRUCTURE RATCHET PASSED (nothing to re-record)
budget_raise_gate 0 | PASS: no budget raise; no owner review is owed
mutation_table --scope changed --max 0 0 | MUTATION TABLE PASSED (empty pool); 0 unpinned sites (13 at base)
comment_ratchet 0 | comment_ratchet: OK
closure canonical 0 | closures.json is in the layout
closure no-copies 0 | no test file defines a symbol production also defines
env_drift --claims-only 0 | claims hygiene: ok
env_drift --all 0 | NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes
guard_pins 0 | ALL 1067 GUARD PIN CHECKS PASSED
doc_claims 0 | ALL 494 checks PASSED
features_actuation 0 | ALL 739 FEATURE CHECKS (ACTUATION SEAM) PASSED
open_meteo 0 | ALL OPEN-METEO CHECKS PASSED
closeout --self-test 0 | 77 checks, 0 failed
plan_view 0, card.mjs 0 ALL CARD CHECKS PASSED, card_drift 0 | 2 state(s) moved and claimed, 48 identical
entities 0 | ALL 3501 ENTITY CHECKS PASSED
features_model 0 | ALL 1167 FEATURE CHECKS (MODEL SEAM) PASSED
features_inputs 0 | ALL 400 FEATURE CHECKS (inputs) PASSED
features 1 | 3 of 6440 FEATURE CHECKS FAILED

## Red (features.py)
1. 'a learners reset drops every learned key...': learned left ('thermal_learning', 'buffer_tank_volume_anchor').
2. 'without the probe the entry is invalid and the requirement says why': got the wording 'a wood-tank probe (top or bottom)'.
   1 and 2 also fail at 15a59faedc (3321d46ddb plus its stand-in fix only) and at 969145d1cf, so they are not from this join's other pieces.
   Cause of 2, inferred: L1 Part B changed the setup catalogue text and this check still expects the old one. Cause of 1: not traced.
3. 'registry (d): a pass that restores nothing does not save the store...': cause not traced; the comparison runs were stopped before reaching it.

## Not run
Full suite, stress.py, replay.py; any run on 960fe257.
