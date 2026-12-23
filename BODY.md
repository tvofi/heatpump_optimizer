Close four blind spots of the class ratchet: extend the P1 enumerator, add enumerators for P7, N-unreleased-hold and N-registry-leak, and move N-unreleased-hold out of `void`. No file under `custom_components/` changes and no new `tests/*.py` script is added.

This round answers the review at `42b23573f6`. P7 and N-registry-leak no longer choose by name: both read types from a new shared module, `tools/audit/classes/pkg_types.py`.

**The P1 record rises from main's 39 to 80.** No new defect was added. On the same tree main's enumerator flags 39 seams and this one flags the same 39 plus 41 it could not see before. The rise needs an explicit approval before merge.

| class | record on main | record here | what is new |
|---|---|---|---|
| P1 | 39 | 80 | five more shapes; every `bool-number` check in a function is read, not only the first |
| P7 | none | 31 | orderings of datetimes not known to be UTC: `<`, `<=`, `>`, `>=`, `min`, `max`, `sorted`, `.sort`, `bisect` (71 checked, 23 with no type on either side) |
| N-unreleased-hold | void | 1 | `pump_mode.py:378 write_mode`; 9 write sites and 9 exits checked |
| N-registry-leak | none | 1 | `arbiter_record.py:139 STATES`; 7 strong and 33 weak registries checked |

#4874 is on main, so this diff no longer carries its files. `tests/class_ratchet.py` prints each seam by name.

## The review's findings

**1. N-registry-leak skipped weak-keyed registries.** Fixed. A `WeakKeyDictionary` is strong on its value, so each one's stored value is now followed to its key through fields, constructor and call arguments, containers, bound methods, closures, `partial` and listener releases. A field that a function run at unload resets no longer counts.

| tree | finder's `r10_registry_leak.py` | reviewed enumerator | this enumerator |
|---|---|---|---|
| round-10 baseline `17f1c55fad1b` | `early_cutoff._STATES` pins (review's reading) | does not list it | lists `early_cutoff.py:134 _STATES` |
| this head, and main | torn_alive=5 of 5 | 0 seams | 1 seam: `ArbiterState.wiring -> SupplyWiring.inputs = self.arbiter_inputs` |
| this head with `held.wiring = None` added to `pump_arbiter.release_supply` (scratch copy) | torn_alive=0 | not run | 0 seams |

The last row is the null control for the other 32: with that one field dropped, nothing else keeps a coordinator alive in the finder's run. The leak itself is a production fix and is carried below, as the review directs.

**2. P7 chose operands by variable name.** Fixed. The reviewer's `p7_quiet_windows_probe.py` now reads `listed_by_enumerator=True` for lines 267, 268 and 278 and `False` for the float lines 263 and 275. `coordinator.py:742` and `accuracy.py:601` are listed. `plan_step.py:85` is listed too, although it orders UTC instants whenever `now` is a datetime: its other branch passes `now` through untyped, and the enumerator reads an unread branch as open.

The rule also changed for one-sided UTC. Python orders stamps with different `tzinfo` objects by instant, so one UTC operand is enough. Over every pair of 40 quarter-hour stamps on 2026-10-25, two local operands order 16 of 1600 pairs wrongly and one UTC operand orders none wrongly. The old rule demanded both, and listed such comparisons.

A seam here is an ordering the code does not show to be true across the fold, not a measured misfire.

**Not enumerated**, and stated in both docstrings and in `bugclasses.json`: `==`; a tuple ordered with a datetime inside it and no key; a comparison with no type on either side (printed as `UNTYPED`); a stored value of no stated type; a key reached through `hass` or a third-party object; a registry that is not a module-level name.

**Runtime check.** `dev/audit/harnesses/r12_order_trace.py` rewrites the package at import and records what each ordering really compares. Over five test scripts, 45 executed sites ordered datetimes: no listed seam ordered only non-datetimes, and no `UNTYPED` line ordered datetimes. It reports one line as missed, `inputs.py:353`. That line compares a Home Assistant state's `last_reported` and `last_updated`, which Home Assistant writes in UTC and the test fixtures build in local time. 17 of the 31 seams ran, so the other 14 are unmeasured. Its `--perturb` control drops one listed seam and must then report exactly one more miss.

## Head

`b6ae1692a59507d1426798e013fef67c1629325e` merges #4830 at `fc812189c6` into `5bcf50b61eacf662cb68c51e2ab51158c5d854ee` and adds two commits: the class-ratchet `reads` declarations and a fixed sample in the `review_packet` self-test. The figures below were taken at the earlier heads named here.

5bcf50b61eacf662cb68c51e2ab51158c5d854ee

Main merged at `96384820e3c22d90f23537ab177ff84b990ac895`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant '<below>' --cmd 'python3 <the mutated file> --controls'`

```
PROOF tools/audit/classes/p1_nonfinite_input.py:170 LINE_REVERT: killed by tools/audit/classes/p1_nonfinite_input.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/classes/n_registry_leak.py:256 GUARD_OFF: killed by tools/audit/classes/n_registry_leak.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/classes/p7_dst_compare.py:107 GUARD_OFF: killed by tools/audit/classes/p7_dst_compare.py, which the diff changed; green on the head and on an inert edit
```

## Unpinned sites

A wave of the 1116 mutants `mutant_run.py --list` draws in `pkg_types.py`, `p7_dst_compare.py` and `n_registry_leak.py`, each run against the type table, both null controls and every perturbation, left 299 alive. That wave ran one commit before the head, which adds the controls for the table's reporter and the `UNTYPED` list. The survivors were read, not each killed. They are mostly constant swaps that change no answer (`rsplit(".", 1)` to 2), early exits and caches that cost only time, argument parsing, and branches of the strong-registry and `hass.data` rules this round did not change. No CI lane mutates `tools/`.

## Null control

`PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` reads 0 on every null control:

- `CONTROL P1 null --null: seams_flagged=0 (want 0)`
- `CONTROL P7 null --null: seams=0 (want 0)`, which first requires the marked table in `pkg_types.py` to read as marked; `--misread` swaps one mark and must be refused
- `CONTROL N-unreleased-hold null --null: seams=0 (want 0)`
- `CONTROL N-registry-leak null --null: seams=0 (want 0)`

Each planted perturbation moves its count by one: P1 12, P7 17, N-unreleased-hold 6, N-registry-leak 18.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=21 controls_run=18 void=1 failed=0`
- `python3 tools/audit/classes/p7_dst_compare.py` -> `RESULT comparisons_checked=71 untyped=23 seams=31`
- `python3 tools/audit/classes/n_registry_leak.py` -> `RESULT registries=7 weak_registries=33 seams=1`
- `python3 tools/audit/classes/p1_nonfinite_input.py` -> `RESULT seams_flagged=80`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r10_registry_leak.py` -> `RESULT torn_alive=5 count`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_order_trace.py tests/dst_checks.py tests/manual_plan.py tests/open_meteo.py tests/debug_collect.py tests/backtest.py --timeout 500` -> `RESULT sites_executed=1152 datetime_sites=45 shared_zone_sites=1 missed=1 false_numeric=0 datetime_untyped=0 seams=31 seams_executed=17`
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_order_trace.py --perturb` -> `CONTROL missed rose by 1`
- `python3 tests/structure.py`, `python3 tests/doc_claims.py`, `python3 tests/closure.py selftest`, `python3 tests/layout.py`, `python3 tests/harness_headers.py`, `python3 tests/entities.py`, `python3 tools/audit/fold_ledger.py check` and `python3 tools/audit/seat/ref_privacy.py --check` -> exit 0
- `python3 tools/pr/ci_predict.py --base origin/main` -> `no closures, fast, governance or instrument red predicted against 96384820e3c2`

## Red checks

none

## Forward-carry

- `custom_components/heatpump_optimizer/pump_arbiter.py`: `release_supply` drops the step tick but not `held.wiring`, so every reload keeps the old coordinator alive. Adding `held.wiring = None` there takes the finder's harness from 5 to 0, and the N-registry-leak record then drops to 0. Not dropped: `R12-SEAM-actuation-lifecycle` on `handoff/audit-r12-roster` holds the class and the file and has not started. Carry: dismissed: the owner R12-SEAM-actuation-lifecycle is a round-12 group, and the audit reads the round-11 roster
- `custom_components/heatpump_optimizer/quiet_windows.py`: `now < finish` in `next_gchv_window` orders 2 of 40 stamps wrongly on the autumn day (class P7). Not dropped: no open round-12 group holds the class, so `R12-P3-REPLAN` places it. Carry: dismissed: the owner R12-P3-REPLAN is a round-12 group, and the audit reads the round-11 roster

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
