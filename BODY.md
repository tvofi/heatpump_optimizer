The duty ledger read hot water from the operating-mode select alone, so a select that shows the optimizer's own write (an `optimistic` template) scored every hot-water step on the write. Part 2 of R11-OUTSIDE-DHW-EVIDENCE, as the approved design names it (design.md at 49fe4a31769018bf099cd253b10f86ec044beec7, `Design review: approve` in design-verdict 127d4341a5, round 2): from outside issue #4243 by nickles-lee. Part 1 (documentation) shipped as #4246.

- `inputs.read_dhw_running(hass, entity_id)`: the DHW set-point entity's hot-water evidence, `bool | None`. Only a `climate` answers: its `hvac_action` decides (`heating` True; `idle` and `off` False; any other action None), and with no action its mode `off` is False and any other mode None. `unavailable`/`unknown`/missing is None.
- `inputs.reads_back(hass, entity_id)`: False exactly when the state's `assumed_state` is True (`inputs.ASSUMED_STATE_ATTR`, held to Home Assistant's `ATTR_ASSUMED_STATE` by a `tests/ha_contract.py` const probe and a `block_duty` check).
- `duty_ledger.dhw_evidence(climate, mode_dhw, reads_back)`: the climate overrules the select; without it a select that reads back decides; one that does not is no evidence (None).
- `duty_ledger.observe` takes the evidence as `dhw_mode: bool | None` plus `dhw_echo` (the select shows DHW, read back or not). The row gains `dhw_read` and `dhw_echo`. `_actual(row, rose, planned)`: on a measured run, a rise or evidence is `dhw`; else `space` when a pass read the kind; else a `dhw`/`both` step is None; else (space, idle, baseline) the echo as today. `step_verdict`: `actual is None` on a measured run with the tank flat at both ends closes `no-rise`, otherwise `unknown`.
- `pump_arbiter._observe` reads the three and passes them; `_observed` reads the slot's state once instead of three times (the payment, `## Figures`).
- `docs/configuration.md`, *A select that shows what was written*: the echo caveat updated now that the climate is read, with the ESPHome residual.
- `dev/audit/harnesses/dhw_echoed_mode.py`: the finder's harness ported, with `--assumed` and `--climate off|heating`.

**Changed behaviour the verdict's fixer note 1 asks to state:** on a select with `assumed_state` and no climate evidence, a closed row's `dhw_min` is 0 on every step (rows 4, 4s, 4i): the echo's minutes are not hot-water minutes. On a readback select it is unchanged (the row 2 and row 4s checks pin both sides). Row 11 (a climate reporting `heating` on a planned space step turns `delivered` into `dhw-instead`) is the design's own red-tested change.

Closes #4243

## Head

Code head measured: 962e148eb7442c037279a938911a1226e5fb1c2b on base 15612092bf12006db7b44b28a458e807f25312f0 (`after: R11-OUTSIDE-DHW-RESTART-HEATING-CUT`, #4223, is that merge). `origin/main` at measurement: b6d3339453a3f6c1506da57cf74d2e717871498e, 2026-12-12 16:51 UTC.

## Mutation proof

Failing test first: `tests/block_duty.py` `_dhw_evidence` (commit 558ec7d0bd), run against the base's production code: `16 of 274 BLOCK DUTY CHECKS FAILED`. The 16 are the readers, the precedence and rows 3, 4, 4-open, 4s/4i `dhw_min`, 5, 6, 8, 10-assumed and 11. At the head: `ALL 274 BLOCK DUTY CHECKS PASSED`.

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site> <op>' ... --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/block_duty.py'` over every mutant `--list --path custom_components/` draws for the diff (48), run at 360ae60cda (the production files are byte-identical at the head: `git diff --stat 360ae60cda HEAD -- custom_components/` prints nothing): 47 `PROOF` lines, among them the fix's own reverts:

- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1842 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the `_observe` call back to its base text)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:204 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the readers' import)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:205 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1841 LINE_REVERT` (not drawn by `--list`), applied by hand: the module no longer compiles (`SyntaxError: keyword argument repeated: faulted`, its base text pairs with the base's next line), `tests/block_duty.py` exits 1. Its pair `:1842 LINE_REVERT` is the `PROOF` above, so the call's revert is proven through that line.
- `duty_ledger.py:77 GUARD_OFF`, `:78 RETURN_DEL`, `:79 RETURN_DEL` (the precedence's three branches); `:179`-`:189` GUARD_OFF/RETURN_DEL (every `_actual` branch, branch 3's planned-kind test at `:187`); `:214`/`:215 STMT_DEL` (the `no-rise` branch at `actual is None`); `:119`/`:120`/`:121 STMT_DEL` (the `dhw_mode`, `dhw_read` and `dhw_echo` folds); `inputs.py:580`-`:591` (the reader's availability, `hvac_action` and `off` branches, the reads-back predicate): each `PROOF`, killed by `tests/block_duty.py`.
- The echo's fold (`duty_ledger.py:121`, verdict note 2) applied by hand: `3 of 274 BLOCK DUTY CHECKS FAILED`, rows 4s, 4i (its DHW-echo idle arm) and 4b; each fails on the step's `actual` turning `space` where the echo read `dhw`.
- The one survivor, `pump_arbiter.py:1520 STMT_DEL` (the state read hoisted in `_observed`), is under `## Unpinned sites`.

A LINE_REVERT of `duty_ledger.py:115` (`dhw_last` taking `dhw_mode is True`) survived on 735d90f94c: `None` is already falsy in `_advance`, so the edit was dropped in f5acd3a252 and the line is the base's.

## Null control

The design's two null controls, each a `block_duty` check green at the base and at the head: (1) no climate evidence and a select that reads back (rows 1, 2, 7, 10-readback), every verdict, `actual` and `dhw_min` as at base; (2) an `assumed_state` select with no climate evidence on space, idle and baseline steps (rows 4s, 4i, 4b), every verdict and `actual` as at base. The harness's default arm reads `mode_alone_decides=yes` at both ends (`## Figures`). Goldens: no golden carries ledger rows; `GOLDEN_MODE=drift` against the merge base reports GOLDEN, and no claim file is touched.

### D12 combination matrix

Axes reached: the mode slot (readback select, `assumed_state` select, none), the DHW set-point entity (number, water_heater, climate with or without `hvac_action`, absent), the optional tank sensor (both ends, one end, none at the open), the step's planned duty (dhw, both, space, idle, baseline), the meter (measured, unmeasured, idle). Buffer, secondary heat, mixing valve, emitters, zones and cooling are not reached: the change reads no entity of theirs and changes no write (design.md section 5). Each row is a `block_duty` `_dhw_evidence` check, driven through `pump_arbiter._observe` with a `FakeHass` over one step:

| # | mode slot | DHW set-point | tank | base | head | check |
|---|---|---|---|---|---|---|
| 1 | readback | number, or none | both, flat / rose | no-rise / delivered | unchanged | `row 1 null control` |
| 2 | readback | number | one end | DHW delivered, Heating space-instead, `dhw_min` 15 | unchanged | `row 2 null control` |
| 3 | assumed | number | both, flat / rose | no-rise / delivered | no-rise (actual None) / delivered | `row 3` |
| 4 | assumed | number | one end; dhw and both | delivered | unknown, `dhw_min` 0 | `row 4`, `row 4 a missing tank` |
| 4s | assumed | number | one, flat, rose; space ran | delivered / dhw-instead | unchanged, `dhw_min` 0 | `row 4s`, `rows 4s/4i` |
| 4i | assumed | number | one, flat, rose; idle ran | space-instead / dhw-instead | unchanged, `dhw_min` 0 | `row 4i` (kills the echo's fold) |
| 4b | assumed | number | baseline / idle pump / unmeasured | baseline / idle-instead / unknown | unchanged | `row 4b` |
| 5 | readback and assumed | climate `off`, no action | one end | delivered | space-instead | `row 5` |
| 6 | either | climate with action | one end; both ends flat | the select decides | the action decides; flat still no-rise | `row 6`, `row 6 a flat tank` |
| 7 | none | number | one end / rose | space-instead / delivered | unchanged | `row 7 null control` |
| 8 | either | climate unavailable, or `heat` with no action | one end | as 2 / 4 | falls to the select rule | `row 8` |
| 9 | assumed | any | — | the hold never repairs the mode | unchanged (hold not touched) | design section 3; no code |
| 10 | Heating + DHW, readback / assumed | number | one end; both step | delivered | delivered / unknown | `row 10 readback`, `row 10 assumed` |
| 11 | readback | climate `heating` | one end; space step | delivered | dhw-instead | `row 11`, with its null control |
| r | — | number, water_heater with the same attributes | — | — | reader None | `null control: only a climate answers` |

## Figures

- Failing test first: `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/block_duty.py` with the new `_dhw_evidence` block against the base's production code (15612092bf): `16 of 274 BLOCK DUTY CHECKS FAILED`; at the head `ALL 274 BLOCK DUTY CHECKS PASSED`. Null control: the rows that pass at base are the ones the design calls unchanged.
- Finder's harness, `repro_echoed_mode.py` of intake 4243 exported from b386d08b3dd78714b2999e5f19b1996f0b07c62b, sha1 29df849ae92dfc56f793b9dcaf7980a81faa606b, `PYTHONPATH=tests/hastub:tests:custom_components python3 $EXPORT/dev/audit/intake/4243/repro_echoed_mode.py`: at base `VERDICT mode_alone_decides=yes control_flat=no-rise`, exit 0; at the head it raises `TypeError: observe() missing 1 required keyword-only argument: 'dhw_echo'` (the signature it drives changed), so it is ported (fixer.md step 3).
- Ported harness `dev/audit/harnesses/dhw_echoed_mode.py` (sha1 efbec9605b7db77cf0453c163371c5b97c35cab8), `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/dhw_echoed_mode.py <arm>`, one-end verdict and VERDICT, base 15612092bf / head:
  - default (readback select, no climate; the null control): delivered, `mode_alone_decides=yes`, exit 0 / delivered, `yes`, exit 0.
  - `--assumed`: delivered, `yes`, exit 0 / unknown, `no` (`control_flat=no-rise`), exit 1.
  - `--climate off`: delivered, `yes`, exit 0 / space-instead, `no`, exit 1.
  - `--mode-heating` (the finder's perturbation): space-instead, `no`, exit 1 at both.
  - `--climate heating --mode-heating`: space-instead, `no`, exit 1 / delivered, `yes`, exit 0 (the climate decides).
- Scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: SCOPED -- 37 script(s) run, 4 scoped out`. Run here: `tests/block_duty.py` `ALL 274`, `tests/entities.py` `ALL 3073 ENTITY CHECKS PASSED`, `tests/doc_claims.py` `ALL 473 checks PASSED`, `tests/harness_headers.py` `ALL 112`, `tests/ha_contract.py` `ALL 115 contracts PASSED`, `tests/features_actuation.py` `ALL 124`, `tests/features_inputs.py` `ALL 69`, `tests/guard_pins.py` `ALL 602`, `tests/finite_boundary.py` `ALL 134`, `tests/typing_ruler.py` `ALL 12`, `tests/validate.py` `NO ISSUES`, `node tests/md_tables.mjs` `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`, `tests/features.py` `1 of 6489 FEATURE CHECKS FAILED` at the head and at the base alike, the one failure `_bootstrap drops the package directory so datetime is stdlib`, a path check this container fails (`diff` of the two runs' FAIL lines is empty); before 962e148eb7 the head's run raised `AttributeError: 'types.SimpleNamespace' object has no attribute 'hass'` in three `_observe` fixtures, which now carry the `ArbiterInputs` field. The rest (`stress.py`, `backtest.py`, the card and solve lanes) is left to CI.
- Goldens: `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`; neither claim file is touched.
- Structure: `python3 tests/structure.py` at 735d90f94c printed `FAIL module_excess_loc 21584 > 21582 (+2)` (the evidence read in `pump_arbiter._observe`). Payment, 7fc800b658: `_observed` read the slot's state in three branches with the same expression; it now reads it once. After it, `ok module_excess_loc 21582 <= 21582`, rc 0, no budget file touched. Alternatives considered: a raise (refused: a payment improving the code exists); moving the evidence read into `duty_ledger` (refused: the ledger is pure and takes no `hass`, fixer.md step 17).
- Architecture score: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` prints `Architecture score: dS +0.0000 NULL`.
- Mutants: `mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD --path custom_components/` draws 48; the probe's tally is in `## Mutation proof`.

## Unpinned sites

- `custom_components/heatpump_optimizer/pump_arbiter.py:1520 STMT_DEL` (`raw = getattr(inp.hass.states.get(entity) ...)`, hoisted in `_observed`): a value check. The existing `tests/guard_pins.py` `_observed` pins kill it (`mutant_run.py --probe ... --cmd '... tests/guard_pins.py'` prints `VACUOUS ... rule A: killed by tests/guard_pins.py, none of which the diff added or changed`). The line moves base behaviour without changing it, so the pre-existing pin is the right killer.
- `custom_components/heatpump_optimizer/duty_ledger.py:77 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:79 RETURN_DEL`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:179 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:181 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:183 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:185 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:187 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/duty_ledger.py:189 RETURN_DEL`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/inputs.py:578 BOOLOP`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (not drawn by the probe; applied by hand, `and` -> `or`: `tests/block_duty.py` exits 1 on `AttributeError: 'NoneType' object has no attribute 'startswith'`, raised in the arbiter pass `main` drives through `arb._arbitrate` on an install with no DHW set-point entity; its STMT_DEL at :578 is a `PROOF`).
- `custom_components/heatpump_optimizer/inputs.py:580 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/inputs.py:583 GUARD_OFF`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/inputs.py:585 RETURN_DEL`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).
- `custom_components/heatpump_optimizer/inputs.py:591 RETURN_DEL`: pinned by `mutation-autofix` on the pull request; killed by `tests/block_duty.py` (`PROOF` in `## Mutation proof`).

## Architecture score

n/a: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` prints `Architecture score: dS +0.0000 NULL`; no gate metric rises.

## Red checks

- `tests / mutation`: predicted red by `prepr.sh`'s `ci_predict.py` on the 13 added sites above, not yet in the ledger; each is killed by `tests/block_duty.py` and `mutation-autofix` pins them on the pull request (`ci-autofix.md`). The cheaper detector exists and ran: `ci_predict.py`, about 6 s per prepr run, named every site before the handoff; no further detector is owed.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), item 8524d686 (carry 0, moved from R11-OUTSIDE-DHW-EVIDENCE on the orchestrator's ruling of 2026-12-12): the code, the echo caveat's update and the D12 matrix are built in this pull request. Carry: dismissed: built here
- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), verdict fixer note 1 (`dhw_min` on rows 4, 4s, 4i): pinned in `rows 4s/4i` and `row 4`, the change stated above. Carry: dismissed: built here
- `dev/programme/rosters/wave-r11-groups.json` (this group's own entry), verdict fixer note 2 (the echo's fold killable only by an `assumed_state` case): its killer is `row 4i` (the DHW-echo idle arm); its mutant is in `## Mutation proof`. Carry: dismissed: built here

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
