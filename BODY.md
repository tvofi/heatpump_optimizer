R11-SEAM-store-cells, part 5 of the approved design (design/R11-SEAM-store-cells at e6977c1f00, Design review: approve at a8486c7799): pump_duty and dhw_legionella. The design's rule (section 2) sorts both as pairs, so their fields take `whole=`. Seeding every slot of the duty record, so that each new `whole=` is measured rather than declared on an unread field, surfaced a loader defect in the same record, fixed here.

- `custom_components/heatpump_optimizer/store.py`: a reason constant `_WRITTEN`, given as `whole=` to every `written/<slot>/0` and `written/<slot>/1` of `pump_duty` (`load_record` keeps a slot's (value, at) pair or drops it); `dhw_legionella:last_attempt` takes `whole=` (`DhwLegionella.async_load` reads `last_attempt_peak` only beside a readable attempt). `last_attempt_peak` stays cell-only: a bad peak costs only itself. Three comments name the floor hacs.json declares instead of 2025.2.0 (carry 1).
- `custom_components/heatpump_optimizer/arbiter_record.py`: `writable` bounds a night register to its clock field (hour 0-23, minute 0-59), as store.py declares it. Before, any `int` passed: a stored hour of -12 or 35, or a minute of 89, was restored to `held.written`, `held.dropped` and `held.night_before` and held live. `writable`'s only callers are `load_record` and `_restored_slots` (`git grep -n "writable(" custom_components/`), both on load.
- `tests/finite_boundary.py`: the `_a4_seed` duty record writes every slot (`SLOTS` and `NIGHT_KEYS`), not `dhw_setpoint` alone; the `pump_duty:` and `dhw_legionella:` entries of `_A6_CELL_SPENT` are deleted; a new check, `_duty_night_bounds_check`, drives `writable` and `store.in_domain` at each night register's edges and one past them, since the domain sweep's probes (-12, 35; -30, 89) land far outside and a bound moved by one survived them. Eight sentences naming the 2025.2.0 floor name the floor hacs.json declares (carry 1).

Carry 0 (the cell-only entries of `_A6_CELL_SPENT`, from #3714 item 8b287256): open, part 5 of the design. This part removes the pump_duty and dhw_legionella entries; parts 1, 2, 3, 6 and 7 remain, each re-measuring `RESULT domain_cell_spent` at its own merge base. Carry 1 (the 2025.2.0 floor in tests/finite_boundary.py): closed here.

Alternatives. (1) `whole=` on `written/dhw_setpoint/*` alone, the one slot the seed wrote: lost, every slot goes through the same `load_record` pair, and the other declarations would contradict the loader the day the seed wrote them; seeded, each costs exactly 1 (Figures). (2) `whole=` on every slot without seeding them: lost, a `LINE_REVERT` of each unseeded declaration survives the sweep (it reads no unseeded field), so the declaration would be unmeasured. (3) For the night bound, a clip on load: lost, a register value no writer produced is no evidence of a write (fixer.md step 17: refuse, never guess).

D12 combination matrix (axes the change reaches; the declarations are metadata no production code reads: `git grep -n "\.whole\b" custom_components/` returns only store.py's own declarations):

| axis | row | expected behaviour | pinned by |
|---|---|---|---|
| control surface | night-mode registers written (GCHV, #1913) | a stored hour 0-23 / minute 0-59 restores; outside, the slot is dropped, its siblings kept | `_duty_night_bounds_check`; domain sweep with every slot seeded (`domain_refused=0`) |
| control surface | no night register configured | no `night_*` key stored, `load_record` iterates only stored slots: unchanged | the base seed (dhw_setpoint only) at the merge base, `domain_refused=0` |
| control surface | on/off mode, space set-point, silent | each (value, at) pair kept or dropped whole, as before | domain sweep COST lines, 1 each |
| control surface | frequency, power | unreached: the duty record holds no such slot (`arbiter_record.SLOTS`) | - |
| DHW | none | no dhw_setpoint slot and no legionella attempt stored: the declarations are not read | the declarations are metadata (grep above) |
| DHW | a tank (any of separate, combi, coil) | the attempt and its peak load as before; a bad attempt drops its peak, as before | COST dhw_legionella:last_attempt 1 |
| buffer, secondary heat, mixing valve, emitters, zones, cooling, optional sensors | all rows | unreached: neither loader reads configuration or a sensor | - |

Null control: an install whose stored record holds only in-range values loads byte-identically (the round-trip check "the healthy rich seed round-trips unchanged through every loader and saver (null control)", ok at the head, with every slot seeded); no golden moves (the store loaders feed no solver fixture); neither claim file is touched. Perturbation: dropping the night slots from the seed (the base seed) removes their four COST lines and the `domain_refused` reds they drive at the base.

## Head

f25f0b5a04f0d62306dcee5713118bb3f61ef60e, measured on merge base 0dca3ae40a2b4215429fef610fdf3c5f73770c04 (origin/main 0dca3ae40a at 2026-12-06T23:33Z). Every figure below was taken at a3a375f81e; the head adds only the deletion of `tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json`, the pin on `writable`'s old night-register line, which `tools/pr/ci_predict.py` (prepr.sh) predicted as a `ledger` STALE PIN.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 0dca3ae40a...HEAD --mutant '<file>:<line> <OP>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'`:

- `PROOF custom_components/heatpump_optimizer/store.py:594 LINE_REVERT: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/arbiter_record.py:230 CONST_SWAP: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/arbiter_record.py:231 CMP_BOUND: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:592 CONST_SWAP: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit`

The full draw, `mutant_run.py --diff 0dca3ae40a...HEAD --path custom_components/ --cmd '<same>'`, printed no `SURVIVED` line at the head (exit 0); at 2a9a119a2f, before `_duty_night_bounds_check`, the same draw left five survivors (store.py:592 and :593 `CONST_SWAP`, arbiter_record.py:230 `CONST_SWAP`, :231 `CMP_BOUND` and `CONST_SWAP`), which that check was written for. The fix's own revert (`writable` unbounded) is the failing-test run under Null control (`domain_refused=8`). A `STMT_DEL` of the `_WRITTEN` assignment or of `top = ...` is a `NameError` on the first load. The design owes no mutation for the `whole=` half (section 6).

## Null control

- Each field given `whole=` keeps its measured cost: the head's `COST pump_duty:written/dhw_setpoint/# 1 other leaves (whole)` and `COST dhw_legionella:last_attempt 1 other leaves (whole)` equal the removed entries (1 each at the base); the six slots the seed now writes each read `COST ... 1`.
- Failing test first: with the two entries deleted and no `whole=` (commit 458a988ae0's tree less its store.py hunk), `tests/finite_boundary.py` printed `CELL dhw_legionella:last_attempt costs 1 other leaves, declared cell-only (recorded 0)` and `CELL pump_duty:written/dhw_setpoint/# costs 1 other leaves, declared cell-only (recorded 0)`, `1 of 127 FINITE BOUNDARY CHECKS FAILED`. With every slot seeded and `writable` unbounded, it printed eight `DOMAIN pump_duty:written/night_*` refusals (`held -12 out of domain`, `held 35`, `held -30`, `held 89`), `domain_refused=8`, `1 of 127 ... FAILED`.
- Carry 1: every `RESULT` line of `tests/finite_boundary.py` other than the three this part moves is identical at the base and the head (`diff` of the `RESULT` lines less `*_seconds`; the moved ones in Figures). The three later-version claims the reworded sentences rest on were re-checked in the homeassistant 2025.6.0 wheel: `helpers/storage.py` names `UnsupportedStorageVersionError` 0 times and `_load_future` 8 times, and hands any version mismatch, newer included, to `_async_migrate_func`; `components/climate/__init__.py` names `native_target_temperature` 0 times (control: `def target_temperature` 4 times).

## Figures

From `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (Arm 6), at the merge base and at the head:

- `RESULT domain_cell_spent`: 82 at the base, 80 at the head; the fall is the two deleted entries.
- `RESULT domain_whole_fields`: 82 and 91 (the two labels moved from the cell sweep, and the seven slots the seed now writes); `RESULT domain_cell_fields`: 204 and 202.
- `RESULT domain_fields`: 1444 and 1458; `RESULT domain_probes`: 1106 and 1120 (the seeded slots).
- `RESULT domain_cell_refused`, `RESULT domain_whole_unused`, `RESULT domain_refused`: 0 and 0 each.
- `RESULT class_mutants`: 6103 at the base, 6249 at the head (the seeded slots); `RESULT class_seams`: 0 and 0.
- `ALL 128 FINITE BOUNDARY CHECKS PASSED` at the head (127 at the base; the new check).
- `tools/pr/prepr.sh` (`MUTANT_CMD='env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py'`), its diff-mutants step at f25f0b5a04: `no survivor among the diff's first 40 mutant(s)`, the `RETURN_DEL` above among them.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff 0dca3ae40a2b4215429fef610fdf3c5f73770c04`: `Architecture score: dS +0.0000 NULL`.
- Scope, `python3 tests/closure.py select --diff 0dca3ae40a`: `MODE: SCOPED -- 29 script(s) run, 11 scoped out.` `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0dca3ae40a ./tests/run.sh`: `31 TEST SCRIPT(S) PASSED; 10 SCOPED OUT AND NOT RUN` (the 29 and the run-always lines), run at 2a9a119a2f; the head adds only `_duty_night_bounds_check` to tests/finite_boundary.py, re-run at the head above.

## Unpinned sites

- `custom_components/heatpump_optimizer/arbiter_record.py:231 CMP_BOUND*2`: pinned by `mutation-autofix`; killed by tests/finite_boundary.py (the `CMP_BOUND` PROOF above, and `_duty_night_bounds_check` drives both edges).
- `custom_components/heatpump_optimizer/arbiter_record.py:231 RETURN_DEL`: pinned by `mutation-autofix`; killed by tests/finite_boundary.py (no night register restores, so the healthy round-trip changes).

## Red checks

- `mutation` (predicted by `tools/pr/ci_predict.py` in prepr.sh: `ADDED UNPINNED` on the three `arbiter_record.py:231` sites under `## Unpinned sites`): the sites are killed by tests/finite_boundary.py and carry no ledger pin yet; `mutation-autofix` pins them on the pull request (`ci-autofix.md`). The cheaper detector is the prediction that already named them before the handoff, at no added standing cost; no further countermeasure exists, as the pin is the job's by contract.
- `tests / mutation` at f25f0b5a04f0: red by construction on the 2 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- `.github/workflows/tests.yml` says the 3.13 interpreter floor "follows from the Home Assistant 2025.2.0 floor, whose own requires-python is >=3.13.0"; at the declared 2025.6.0 the wheel's `Requires-Python` is `>=3.13.2`, so the 3.13 conclusion holds and only the cited version is old; a `.github/` edit forces `MODE: FULL` on a diff that is otherwise scoped. Carry: dismissed: the conclusion it states still holds at the declared floor
- `custom_components/heatpump_optimizer/__init__.py`'s `_async_lazy` docstring names 2025.2.0 as where the #588 probe ran: a record of a measurement, which stays as written (fixer.md step 10). Carry: dismissed: a recounting record, not a claim about the floor

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
