R12-SEAM-test-gates-F: checks and lanes of the test suite that stayed green under the defect they are there for. Every finding and lead was reproduced at the base first, then its check was rebuilt so that the defect goes red. Tests only: no production file, budget, golden or claim file changes. Branch from `origin/main` 7e94959af0, not stacked: `coord-stack-r12` had no handoff ref for its first merge at the start, and the changed blocks of leads 20, 24 and 28 to 31 stay green on the head of #4854, whose `tests/entities.py` merges without a conflict.

The nine numbered findings, from their texts at `design-input/r12-finding-texts` f6b271e88e:

| finding | outcome |
|---|---|
| D3-s3-01 | Built. Every mutation operator cuts a line at the syntax tree's byte offsets through one helper, `_cut`. The cited package line is gone from main, so the defect is shown on a planted line; three `CONST` mutants that did not parse are repaired, and a mutant that does not parse is printed as `GENERATOR FAULT`. |
| D3-s2-01 | Built for new credit. Without `HPO_TYPING_PYTHON` the typing ruler checks nothing, so it no longer drives mutants there. No workflow sets the variable. 201 recorded rows in 31 files still name it as killer and are left as recorded: re-measuring them needs the pinned interpreter. |
| D3-s1-04 | Built. `_LC_DATA` moves to `tests/harness.py`, so `tests/features_cycle.py` no longer loads the coordinator. |
| D9-s3-04 | Built. The room history's limits are 1.5 times its observed size. Peak memory gets a limit against the base tree's on the same host, because the recorded value varies 1.24 to 1.44 times between hosts. |
| D9-s3-08 | Built. The cycle lane counts the solver's real pauses apart from zero-length ones and holds them to a floor read from the solve's own restarts and starts. |
| D9-s3-06 | Fixed before this group, by 766c6c0758 (#4817). |
| D9-s3-05 | Open. It reproduces at the 512 B floor #4817 set, and no lower floor is honest: clean readings run from 6 to 110 B per cycle, and the limits without the floor are 48 to 130. |
| D9-s3-07 | Built, held out: it needs a budget raise. See the question below. |
| D9-s3-02 | Open, measured. Solver-call counts and CPU already cover all 54 scenarios; the count of production Python calls covers the 20 cheapest. Covering the other 34 adds about 4 minutes to the pull-request lane. |

**Question for tvofi (D9-s3-07).** Two of the cycle lane's five scenarios drop the building type or the cycling cost, so they measure another house than the one they are named for. The fix is one commit at `handoff-wip/r12-fix-test-gates-f-cycle-house`. With the right house `tests/cycle_budgets.json` needs `heavy_old/shoulder.solves` 1 to 2 and `heavy_old/shoulder.yields` 442 to 170 (a floor, so lower is looser), the same in three runs. May those two values be recorded? Payments considered: the two settings alone on the lane's old configuration still solve twice; passing only the cycling cost leaves `heavy_old` measuring the wrong house; swapping or dropping the scenario removes capped keys, which is also a raise.

Built, by lead number of the group's carry:

- 17: the hot-water clamp's check compared a literal with itself. It now drives `_clamp_dhw_to_capacity` on a small tank. The comment claimed a `1e-6` floor production does not have; corrected (D5-s7-01).
- 18: every key of `_ET_KEYS` is raised by an `_et_check` or named in `_ET_NOT_DRIVEN_HERE`, with the script that asserts it, or as asserted nowhere. The "each of the 13 raise sites" sentence is corrected (D5-s7-01).
- 19: the slot-reclaim check plants an expired lease with no pid (taken) and one with a live pid (kept); docstring corrected (D5-s9-01).
- 20: `_P2_FENCED` must equal the steps the coordinator fences; six steps were missing, and `_async_step_tail` joins the cycle path.
- 21: the slot check covers every row of the slot table, each with a hand-written device class or none.
- 22: a `simulate_plan` number field in no disposition is a finding. `day_start_hour` and `day_end_hour` had none; both are mapped to `apply_schedule`, whose range they already share.
- 23: the thermostat slider walk calls the real coordinator's `async_set_target_temperature`.
- 24: every P2 registry fact needs a null-control plant; sixteen plants added.
- 25: the suggested entity ids are pinned as a written list, since the translation key cannot vouch for itself.
- 26: comment only. A file may sit in a measured closure and in `GATE_FILES`; "exactly one" is now "at least one" (D5-s9-01).
- 27: no workflow file may name `SEAT_AUTHOR_TOKEN`; the comment cited a check that did not exist (D5-s9-01).
- 28: the gate workflows are an exact set, judged over the directory instead of a hand list.
- 29: every function that writes a pump action's mode, by dict literal, subscript or keyword, is a named producer. `boost.py` and `manual_plan.py` writers were unseen; `_run_system_identification` wrote none and leaves the list.
- 30: every tracked program `policy-docs` runs after the restore step is one the restore covers.
- 31: each mutation budget is compared with its job's timeout as numbers. `mutation-ledger-plan` passes 200 minutes over a 150-minute timeout and that is not a defect: with `--make-plan` the number sizes the shards and sets no deadline, so it must equal the ledger's.
- 32: one fixture mutant has two killers, so the named killer depends on driver order.
- 33: `min_electrical_power` is read from the syntax tree; a comment satisfied the old check.

D12 combination matrix: no axis is reached, since no file under `custom_components/` or `www/` changes. The null control is that the diff touches no golden.

`dev/audit/config/scopes.json` takes the two lines of `handoff/r12-fix-4843-scope` 69b4891c unchanged, on the orchestrator's note: main holds 4501 units in scope D5 s2, one over its limit.

`tests/features.py` is frozen at its recorded line count. The additions are paid inside the two sections they touch: the seam table of fixed floors and three comment blocks are condensed, and two unused imports go.

Alternatives rejected: driving all remaining translated raises here (lead 18), since most are asserted by other scripts and the named set refuses a new silent one; anchoring entity ids to `unique_id` (lead 25), see the list's comment; editing the same "exactly one" sentence in `tests/closure.py`, a gate file, for one word.

## Head

41b7402ce68999070b5f4083db55e62280c4e9c6

## Mutation proof

`tools/audit/seat/mutant_run.py` draws nothing under `tests/`, so each perturbation is by hand, on a copy or reverted. Every one left the old check green and turns the new one red:

- 17, `capacity = max(capacity, 0.05)` in `_clamp_dhw_to_capacity`: "the capacity clamp fills a small tank to its ceiling and no further" (the tank reaches 60.0 °C against 55.0).
- 18, a new key in `_ET_KEYS` and every catalogue, and a driven key left in the set: "every exception key is raised by an _et_check above or named as not driven here".
- 19, the expiry arm of `gate_lock._free_slot` removed, and its `owner.pid is None` half dropped: "a heavy slot whose owner process is gone is reclaimed; a live owner's is not (#2267)" (`bare: False`, then `named: True`).
- 20, `await self._command_valve_target()` without its fence: "P2 owners: the steps the coordinator fences are exactly _P2_FENCED, so a new fence is listed".
- 21, the buffer-room slot's device class set to none: "buffer_room_temp_entity asks for a temperature probe" (no check covered it before).
- 22, a planted bounded number field: named by `_ss_findings`, which returned `[]`.
- 23, a coordinator refusing 20.5: "every position the slider offers is one the coordinator accepts".
- 24, a plant removed: "P2 owners: every registry fact has a null-control plant".
- 25, the `compressor_starts` translation key renamed: "the suggested object ids are the pinned list new installs have always got".
- 27, the token in `codeql.yml`: "no workflow file names SEAT_AUTHOR_TOKEN".
- 28, `pages.yml` added to `closure.GATE_FILES`: "and the gate workflows are exactly these, and no other workflow forces the FULL suite".
- 29, a planted function writing a mode as a dict, as `action["mode"] =`, as `.update(mode=)` or as `dict(mode=)`: "every function building a pump action is a named producer".
- 30, `'tools/policy/*.mjs'` dropped from the restore step: "and every tracked program `policy-docs` runs after the restore is one the restore covers".
- 31, the ledger's timeout lowered to 150 under its 200-minute budget: "mutation-nightly, mutation-ledger and the pin step each pass a budget under their timeout, and the plan deals the ledger's budget".
- 32, the fixture's drivers run in reverse, and the first to complete named: "the split's verdicts and pins are byte-identical to the serial schedule's, the named killer included".
- 33, every `min_electrical_power` attribute read renamed: "optimizer.py reads min_electrical_power off the model's params, and ThermalParameters has that field".
- 26 is a comment; no check changed.
- D3-s3-01, the guard operator slicing by characters again: "every operator cuts a non-ASCII line at the AST's byte offsets, and CONST doubles a hex or exponent literal whole (D3-s3-01)".
- D3-s2-01, the ruler left in the net with the variable unset: "the typing ruler drives no mutant without the interpreter its census needs, and drives them with it (D3-s2-01)".
- D9-s3-04, a history of doubled rows: "a doubled room history fails both room-history limits"; a planted 122 MiB import reads 241 MiB and fails the empty-probe limit.
- D9-s3-08, `cycle_lane.py --arm zeropause`: only `real_yields` goes red. The old lane flagged no pause with every real one zeroed.

## Null control

The base 7e94959af0 passes `tests/entities.py` whole, so each old check was green, and each stayed green under its perturbation. With no perturbation every new check is green at the head. The scoped gate, the ratchets and `tools/pr/ci_predict.py` predict no red. Goldens are byte-identical: the diff holds two files, both under `tests/`.

## Figures

The judge's leads are re-run with the verifier's harnesses, from ref `handoff/audit-r12-verify-d5-late`, `harnesses/s9` and `harnesses/s7` (`$EXPORT` below), at base 7e94959af0 and at this head.

- `PYTHONPATH=tests/hastub python3 $EXPORT/s9/h_b.py .` (sha1 `357cb27ffcb80dc15cc2500355c9d45981fb3407`): lead 20 base `requires()=[]`, no matcher hit; head `requires()=['self._command_valve_target']` and one hit. Lead 32 base reversed drivers give identical verdicts and pins; head they do not. Leads 28 and 30 read flat at both ends, since the harness evaluates its own copy of the old predicate, and leads 19, 21, 23 and 29 no longer run at the head, since it extracts names this diff changes; for these the perturbations under `## Mutation proof` are the reading. Lead 25 reads `[]` at both ends: the old check stays, and the pinned list beside it is what goes red.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s9/h_d.py .` (sha1 `ba4893e2a8b4c9cf30f8d36ecc7e649b957daec5`): lead 22 base `[]`; head names the planted field. Lead 24 base 16 of 38 registry facts without a null-control plant; head 0.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s9/h_c61.py .` (sha1 `dbf88f00fdb93a58d11cb66b43326896e6952550`): lead 27 base no reader of the token in test code; head one, `tests/entities.py`.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s9/h_c33.py .` (sha1 `28af2148ce56edaad9cf1e4014f345ac76de56b1`): lead 26 base 29 files both in a measured closure and in `GATE_FILES`, no orphan.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s9/h_c90.py .` (sha1 `12cb536cd85c7e012fdb66e6d7f066a0123ee217`): lead 31 budget and timeout per job, 270/330, 200/330, 260/350 and the plan's 200/150, the same at both ends. Lead 33 flat by design, a copy of the old predicate.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s7/h_suite.py .` (sha1 `60833fdbe3c52f46c5378f00493c94badd3b7ba2`, stop line moved to the base's): lead 18 base 20 of 41 translated raise sites not executed. This diff names them; it does not drive them.
- `PYTHONPATH=tests/hastub python3 $EXPORT/s7/h_mutant.py . clamp` (sha1 `3d8bfb66b8736ed3c08115ea6bfdb4ddb3b7d466`, stop line moved likewise): lead 17 base the clamp check stays green under the mutant.
- Seams of lead 29, by an AST scan for every site that puts a "mode" key into a dict (literal, subscript, keyword, `setdefault`, merge): 26 sites, 12 seen by the census, 14 not pump actions (operation mode, frequency control, disinfection view, MQTT context, store schema, selector, diagnostics).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: 3326 passed; base 3293 passed.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: 6488 passed.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: 478 passed. `python3 tests/class_ratchet.py`: `failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: passed (`ALL 112 HARNESS HEADER CHECKS PASSED`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED`, 32 scripts run, 12 scoped out; all 32 were run and passed at 2fda90ac30. The one commit since moves two lines of `dev/audit/config/scopes.json` and selects only `tests/entities.py`, run again at this head and on its merge with main 0ad00ad3c4.
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py`: 30 of 30 passed; `--self-check`: passed, the new `zeropause` arm included.
- `PYTHONPATH=tests/hastub python3 tests/stress.py`: 139 passed, run alone under the gate lease.
- `tests/features_cycle.py`, `features_dhw.py`, `features_inputs.py`, `features_actuation.py`, `features_plan.py`, `features_model.py`, `features_surface.py`: all passed (3, 29, 186, 210, 377, 353 and 870 checks).
- D3-s1-04, package modules loaded when `tests/features_cycle.py` ends: 104 before, 5 after; 1.1 to 1.4 s before, 0.3 s after.
- D3-s3-01, `python3 tests/mutation_table.py --list`: 10831 ratcheted sites and 558 unpinned, before and after.
- D9-s3-04, largest room history: 1.72 MiB held and 323 KiB stored; limits 2.6 MiB and 485 KiB, before 8 MiB and 512 KiB.
- D9-s3-05, a planted leak of about 90 B per cycle passes in 5 of 5 scenarios, before and after.
- D9-s3-06, 5300 calls added in another package module: counted 5300 (10713 to 16013).
- D9-s3-07, scenarios that differ from the sweep they are named for: 2 of 5 at this head, 0 at the held commit.
- D9-s3-02, calls tripled in `shoulder/tariff+cycle`: not noticed with the 20 counted scenarios, over at 3.000x with all 54. Metering the other 34: 241 s of wall time, against 98 s for the 20.
- `python3 tests/structure.py`: passed. `python3 tests/comment_ratchet.py`: long units 2244 to 2243.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: no red predicted.

## Red checks

`none`

## Forward-carry

- `tests/cycle_budgets.json`: D9-s3-07 waits for the ruling asked above. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/stress.py`: D9-s3-02 needs a ruling: about 4 minutes on the pull-request lane, or an all-scenario mode run by the nightly, which is a workflow edit. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/cycle_lane.py`: D9-s3-05 stays open; a lower retained-memory floor first needs a reading with less noise than the leak it is to see. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/mutation_table.py`: the 201 recorded rows crediting the typing ruler, and nine pinned `CONST` mutants whose value is changed but not doubled (`2000000.0e6`), need a re-measuring drive. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/closure.py`: the `orphan_files` docstring says "exactly one of four places"; the check tests at least one (lead 26). Carry: dismissed: not dropped, its owner R12-TEXT-comments-tests is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
