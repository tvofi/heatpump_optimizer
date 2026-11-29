Closes #3856. Builds the approved design `design/R11-OWNER-FAULT-HOLD` at `57d5d278f0c5` (verdict `design-verdict/R11-OWNER-FAULT-HOLD` `e9598ceb7e`, `Design review: approve`): while the pump's fault alarm has been on for 10 minutes, the integration stops commanding the pump.

## Summary

`fault_hold.py` (new, a leaf over `const`, `entry_config`, `inputs` and `issues`) owns a per-entry latch and the `pump_fault_hold` repair. It reads the fault slot with `inputs.UNBOUNDED`, so a push-only fault still reads at any age. The latch starts at the alarm's `last_changed`, bounded to now. A legible off resets it. Unavailable, unknown or not-boolean readings neither start a hold nor end one. Optimizer Off and the `fault_hold` option set to off clear it. An unloaded entry (`released`) answers False and raises nothing. The hold starts at `FAULT_HOLD_AFTER` (10 min).

While the latch holds:

- `pump_arbiter.apply` consults once per pass, before the duty-off return, so the latch moves for every install. In control, `_arbitrate` returns before `_adopt`, `hold`, `_command` and the night schedule (`_fault_stands`). It drops `space_before` and the pending retries and clears `pump_write_ignored`.
- `_lead_mode` writes no mode.
- An unload writes no baseline row: `off_restore`'s release of the row (`pump_arbiter._release_row`, main's since #3812) answers False for `reason == "unload"` while `fault_hold.unload_holds` reads true, so the row stays owed. `async_unload_entry` restores twice, before and after `async_shutdown`; `release` between them drops the latch and the repair, and `fault_hold.release` marks an entry that was holding, so the second restore leaves the row owed too. The entry's next consult (a set-up afresh) clears the mark. The space set-point's own restore still runs. Off ends the hold, so entering Off hands the row back at once.
- A stale plan's hand-back (`off_restore.async_cycle`'s stale half, #3812: supply on, frequency, valve, the row) is not run while the latch holds; it runs once the alarm clears.
- The cycle's and the step tick's switch gate (`fault_hold.gate`, outermost in `_write_supply`: `hold_supply → frost_hold.gate → fault_hold.gate`) turns an OFF into "leave" and marks `supply_held`, so the step tick lands it after the clear. An ON passes, a frost hold's switch-on included.
- `early_cutoff.on_room_event` does not cut; it consults the fault before main's `frost_off`, so `last_held` reads `fault`.
- `_command_frequency` returns.
- `heat_curve.publish`, the one sink of every displace (cycle, peak-guard engage and release), sends nothing.

The step ledger lives in `duty_ledger.py` (main's module since #3812; this group adds `observe`, `RUN_SETTLE` and the `faulted` mark there). A step in which any pass held is `device-fault`, decided before every other verdict, main's `frost-hold` included. The onset step keeps its own verdict because a row closes when its step ends. The option `fault_hold` (default on) sits beside the Fault alarm entity. Docs: `docs/configuration.md` (two rows, the ledger line and a "A pump that reports a fault" section, which now says what a stale plan and an unload hand back under the hold), `docs/architecture.md` (module map and the HA boundary counts), the repair in `README.md`.

The design's carries, each built here:

- **skip-log**: the gate logs its own line; main's cooling gate (#3864, `supply_hold.supply_write`) prints its message only for a value it leaves, and it passed the OFF the fault gate holds.
- **multi-entry**: one domain-wide id, cleared only when no entry on the same `hass` holds.
- **hand-reset**: the repair text says to turn Optimizer active off first.
- **entry-released / publish-released**: `holding(released=...)`, with `publish` given `released=self._entry_released` on the coordinator's existing argument line.
- **supply-after-clear**: the held mark.
- **ignored-repair**: cleared in `_fault_stands`.
- **unload-row**: built, now in `_release_row` (see `## Merge resolution`).
- **onset-step**: docs ledger line.
- **cc-headroom**: `functions_cc_over_15` unchanged; the fault folds into `_arbitrate`'s existing return condition.
- **bundle-latch-count**: `dev/audit/harnesses/r11_owner_fault_latch.py bundle --timeline T`.
- **ledger-constants**: `TANK_RISE_C` and `RUN_SETTLE` live in `duty_ledger.py`; `duty_ledger` imports only `plan_step`.
- **publish-config**: `holding` builds its `InputReader` from `dict(config)`.
- **duty-off-latch-age**: `gate` and the cut-off call `consult`, which reads, so there is no lag.
- **reported-displace**: under the hold the coordinator still records the computed displace (`_ecl110_current_displace`). `docs/configuration.md` says the diagnostics report the computed displace, which was not sent, and shows the latch under `fault_hold`.
- **fallback-private-reach**: not needed; the coordinator class did not grow.
- **seam-actuation**: SEAM-ACTUATION-RELEASE merged first (#3812); this branch merges it, and `## Merge resolution` states each file.

Departures, raised: the latch reads the alarm's `last_changed` directly. That is registered as a `state_age` disposition (`fault_hold.py::holding`) in `tests/entities.py`, for the same reason `supply_hold.switch_age` reads it: the value's age, not the entity's last report. Two behaviours are new with the #3812 merge and not in design `57d5d278`, which predates #3812's restore owner: the stale hand-back held under the latch, and Off's row handed back at the mode change. FROST-HOLD (#3882), which the design orders ahead of this group, landed on main before this group; this branch merges it and composes the two as design `57d5d278`'s "Interaction with the frost hold" states (`## Merge resolution`, seventh merge).

## Head

`1dad6a1d4acfda720ecbe9b921e6cc7d62f52360` merges the authored code head `725723444856050624fe60c9c0a47e3a87e4412a` and then merges origin/main `b34a7a2386` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d1f1bea8bbc4a46018bb606d3b2d1449e81dd5b3` merges the authored code head `725723444856050624fe60c9c0a47e3a87e4412a` and then merges origin/main `b34a7a2386` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`725723444856050624fe60c9c0a47e3a87e4412a` merges origin/main `b34a7a2386` (the v10.1.9 stamp) into this PR's previous head `c6a2a095b6`. One conflict, tests/golden/claimed_drift.txt: main re-stamped claims-for 10.1.8 to 10.1.9 and emptied the list, this branch carried its config_flow claim; resolved by keeping this branch's config_flow claim line verbatim under claims-for 10.1.9 and main's header. Read back against both parents: the diff to main is that one line, the diff to the previous head is the claims-for and v10.1.9 header lines. No code touched; tests/structure.py on the merged tree passes with the budgets unchanged (module_excess_loc 21563, methods_over_200 7).

`c6a2a095b6dbfcb4995a33a3fd53bb0f83a68bdf` merges the authored code head `4a7b089d7d6cd0768f58113255791d5afdc056c1` and then merges origin/main `46626b09d7` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`5b4f4048d11bcdd3b7d79b0576d671626ffe5d85` merges the authored code head `75bb29c2a24aac7f91250e1f2bb758d233634a6e` and then merges origin/main `04c40aaed4` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d02221e155a0b259a2714d15e04e39ec85be09ea` merges the authored code head `ea3141f5931af27ee74baa0fe47426ed3de5d3cf` and then merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`8520b39c1778d3a26dec07fef8274facb4196ebb` merges the authored code head `ea3141f5931af27ee74baa0fe47426ed3de5d3cf` and then merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`ea3141f5931af27ee74baa0fe47426ed3de5d3cf` answers `update_pr`'s refusal of `ad71969758` (a raise of `tests/features_frozen_budgets.json` whose body had not landed: `body_push.sh` refused it `CARRY-LANDED`). Measured against origin/main `d33d125f6d4c12a100041afb96dec3a21d8f1a81`, merge base `59376231bf`; `git merge-tree --write-tree origin/main HEAD` rc=0, so main is not merged again. Three commits on `5df8f3be30` (the previous pass's BLOCKED.md commit on `ad71969758`), `git log --first-parent 5df8f3be30..ea3141f593`:

- `git rm BLOCKED.md` (the previous pass's stop note; not in the PR's diff).
- deletes the fault-hold span's dead assignment `_fz_rep["released"] = _fz_latch({_FZ_FAULT: _fz_on70}, [])[1]`, overwritten on the next line before any read.
- re-records the freeze manifest: `lines` 106413 -> 106412.

Delta for review: `git diff ad71969758 ea3141f593 -- tests`. Production is unchanged since `ad71969758`. An independent re-resolution of the same main merge, made by this seat from `e4ff14d6365e` before it found `ad71969758`, agreed with `472583b60c` in every production hunk's semantics (fault gate outermost around the frost gate, `entry=` and `frost_off=` both on the cut-off arm, `device-fault` ahead of `frost-hold`); it differed only in docstring wording and in `observe`'s `frost` default.

Earlier heads:

`ad71969758f3bcc2ae99ce0d735ee6fa5d3f6d1d` answers two refusals at `753d8454af`: it no longer merged with origin/main `59376231bf`, and `carry_audit` refused two `## Forward-carry` items routed to R11-OWNER-FROST-HOLD, which reads `carries-open`. Measured against origin/main `59376231bf3c64b1791ab1c2ef2f04a1812fab0a`, 2026-11-29 06:05 UTC. Five commits on `753d8454af`, `git log --first-parent 753d8454af..ad71969758`:

- `472583b60c` merges origin/main `59376231bf` (four merges, including #3882 R11-OWNER-FROST-HOLD). Conflicts in six production files and six test or ledger files; each is resolved in `## Merge resolution`. The freeze manifest is re-recorded on the merged tree.
- `c42a2b8c37` adds four composition checks to this group's span and passes `entry=` at main's three frost cut-off call sites; the freeze manifest is re-recorded again for those lines.
- `fef5487ae0` deletes the frost verdict pin the merge made stale (`## Unpinned sites`).
- `06c3c4f145` splits the `frost_hold.py` docstring sentence the merge took past 40 words (`tests/doc_claims.py`'s comment ratchet refused it: long units 2294 -> 2295).
- `ad71969758` commits `dev/audit/rounds/round4/D6/claims.json`/`claims.md` as `claims.py` writes them on the merged tree: the ledger driver kept main's C35 row, which named `frost_hold.py` and not `fault_hold.py` (`tests/harness_headers.py` refused the uncommitted output).

The frost carries (items `021db87b` and `9d9f8cec`, carries 2 and 4 below) are built here, not re-pointed. FROST-HOLD merged first, so by those carries' own text this group, merging second, composes the two. `carry_audit`'s refusal says the same: "a carry goes to the live group owning the seam, else the producing group keeps the fix". None of the three listed live groups (FAULT-TEXT, COOLING-AUTORETURN, D3-PINS-actuation) owns the composition.

Delta for review: `git diff 753d8454af ad71969758 -- custom_components tests/features.py tests/mutation_ledger`.

Earlier heads:

`753d8454affead44dfc77c58989a154618c15a71` answers the `test-freeze` block at `e4ff14d6365e` (the required `tests / fast (3.14)` red: `tests/entities.py`'s check "tests/features.py keeps the freeze"). Measured against origin/main `1059c04a8b`. It merges origin/main `1059c04a8b` (`ea40e6997a`, no textual conflict) and re-records `tests/features_frozen_budgets.json` (`753d8454af`).

`3b863a1a6795aadefc3b727751407fa0f62c1ed5` merges origin/main `e91329c2c27c4ce4013b262a8a62986574c02336` (#3863, `dhw_start.py`) into `1d348a4f10`. Conflicts in the count lines only (`docs/architecture.md`, D6 `claims.py`/`claims.md`, `tests/deployment_shape.py`), each the union of both history clauses, and every count re-derived on the merged tree, never carried: `ls custom_components/heatpump_optimizer/*.py | wc -l` 106; `claims.py` rc=0 with `arch_modules_on_disk=106`, `arch_map_listed=106`, `arch_map_missing=0`, `ha_module_level_importers=37` (main's 36 plus `fault_hold`; `dhw_start.py` imports none), `config_ranges_compared=104`, and all 12 RESULT header lines matching its run; `claims.md`/`claims.json` are that run's output. `git ls-files custom_components/heatpump_optimizer/ | wc -l` 125. #1218 note by `tests/entities.py`'s `_d308_pairs` predicate on the merged `tests/closures.json`: 192 of 561 pairs at >= 0.80 (origin/main alone 190), 435 comparable, 17 at exactly 1.00 sharing 125 (106 `.py`; 124 on main) / 115 / 106 / 29 / 123 files. The HA-free sentence reads 68 (106 less 37 less `inputs`), main's text, unchanged. Resolution delta: `git diff 1d348a4f10 3b863a1a67`.

`1d348a4f10f41090eec6098cf1a3cb462db0551b` answers review `064db266`'s block at `d92bb3a785` (which merges origin/main `dbdc71fa` into `8538142710`, itself bringing in `923fd45df8`). Delta for review: `git diff d92bb3a785 1d348a4f10`, two files, no production code:

- `dev/audit/rounds/round4/D6/claims.py:81`: `RESULT config_ranges_compared` restored to 104. `923fd45df8`'s resolution wrote 105, which neither parent carried and the tree does not measure; only the three `arch_*`/`ha_*` lines move with `fault_hold.py`.
- `tests/deployment_shape.py`, the #1218 note's exactly-1.00 sentence (the review's finding): re-measured with `tests/entities.py`'s `_d308_pairs` predicate on this head's `tests/closures.json`: 17 pairs (not 18), shared files 124 for the arch_score_head/deployment_shape/entities triple (123 on origin/main), 114 for doc_claims/harness_headers, 105 for the structure/typing_ruler/finite_boundary triple and block_duty with each of the three, 28 for the optimality/validate/edge/backtest six, 122 for golden/env_drift. The plan_view/solar_alignment/boost_drift_replay and card.mjs/card_drift.mjs pairs no longer sit at 1.00 and are dropped.

Every other count the merge commits wrote was re-derived against its measurement (`## Figures`). Measured against origin/main `dbdc71faea358a95a7b33840ed252b0d8a646a31`; `git merge-tree --write-tree origin/main HEAD` rc=0.

`923fd45df80837ac06b4d6490b72d14ab447ab07` merges origin/main `8f22a3b28429` into the PR head `3ec83def21`: conflicts in `docs/architecture.md` (105 modules, 37 importing homeassistant), `dev/audit/rounds/round4/D6/claims.py`/`claims.md` (105, 105, 37; both history clauses) and `tests/deployment_shape.py` (union of both notes; 124 files, 190 of the 561 pairs, 435 comparable, re-derived). Delta: `git diff 3ec83def21 923fd45df8`.

`3be782209e7e54fbf50762efaa82b8288be30cad` merges origin/main `dbdc520e86e4453755f553ab21a39de205a70b34` into the PR head `e4a8523d89`, which did not merge cleanly in `tests/deployment_shape.py`. Resolution delta for review: `git diff e4a8523d89 3be782209e -- tests/deployment_shape.py`. The #1218 selection-cost note is the union of both histories (this branch's fault_hold.py clause and main's entity-service and flow_limit.py clauses); its count is 184 of the 561 pairs and "all 184 among the 435", re-derived from the merged `tests/closures.json` with entities.py's `_d308_pairs` predicate (Jaccard >= 0.80 over the package files). `tests/structure_budgets.json` merged without conflict; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py` `ALL DEPLOYMENT SHAPE CHECKS PASSED`; `git merge-tree --write-tree origin/main` on the head is clean.

`0c8d0bd41e6ba209371052fb874129d2ec1cbc1a`, the merge of `origin/main` `91773476edb3` into the PR head `3c89b84f7bd8`; measured against its merge base `91773476edb3` (`origin/main`). `git merge-tree --write-tree origin/main HEAD` exits 0.

The commits since the last body's head `71af14b6d889` (tree identical to `1cd16648104d`, the handoff ref before this pass), `git log --first-parent 1cd16648104d..0c8d0bd41e6b`:

- `1fe2ef2cfe` Merge `1cd16648104d` into `fix/r11-owner-fault-hold` (tree identical to `1cd16648104d`)
- `3c89b84f7b` Merge `origin/main` `0e1eba2b4a` (#3892, the v10.1.4 stamp): no conflict
- `0c8d0bd41e` Merge `origin/main` `91773476ed`: five conflicts, below

The resolution delta: `git diff 3c89b84f7bd8 0c8d0bd41e6b`; this branch's own delta at the new head: `git diff 91773476edb3 0c8d0bd41e6b`. Production code is unchanged since the reviewed `fdde1320d3` except for the merged import line below. Review round 2's block (`unload-row-written`) is answered at `fdde1320d3` (`## Mutation proof`).

## Merge resolution

Seventh merge, `472583b60c` (`origin/main` `59376231bf`: #3944, #3941, #3882 R11-OWNER-FROST-HOLD, #3953). `git merge` named twelve conflicts. The composition follows design `57d5d278`'s "Interaction with the frost hold" and the frost carry (items `021db87b`, `9d9f8cec`). Each conflict, both sides read back in the merged artifact:

- `coordinator.py` `_write_supply` (semantic): `fault_hold.gate(self.entry, held, self.arbiter_inputs(), frost_hold.gate(held, self.arbiter_inputs, supply_hold.hold_supply(...)))`. Frost runs inside the fault gate, so frost's switch-on (a switch reading off) passes the fault, and frost's leave (`None`) stays a leave. Frost's own OFF under a latched fault is the fault's to leave and mark `supply_held`. `frost_hold.py`'s docstring said its gate is called "last"; it now names the fault gate after it. `fault_hold.gate`'s docstring names the frost ON it passes. The cycle's `early_cutoff.arm` call carries both `entry=self.entry` and main's `frost_off=`. The import line is the union.
- `early_cutoff.py`: `CutoffInputs` holds `entry` (required) and then main's `frost_off` (default no hold). `arm` takes both. `on_room_event` was not in conflict: `fault_hold.consult` returns before main's `frost_off()` is asked, so under a latched fault `last_held` is `fault`.
- `duty_ledger.py`: this group's `observe` gains `frost` (the row's `frost` mark, `row.get` as main's), and `step_verdict` rules `device-fault`, then main's `frost-hold`, then the rest. The docstring is this group's list with a `frost-hold` item.
- `pump_arbiter.py` `_observe`: this group's delegation to `duty_ledger.observe`, with main's `ran_kw` rename and `frost=held.frost_holding`. Main's frost hold row (`desired(..., frost=...)`, `_served`) is downstream of `_fault_stands`'s return in `_arbitrate`, so a latched fault writes no frost row.
- `diagnostics.py`: both views, `fault_hold` then `frost_hold`; the import line is the union. `entry_config.py`: both options. `docs/architecture.md`: both module names in the boundary list.
- `tests/features.py`: both spans kept, this group's first. Both used the `_fh` prefix; this group's span is renamed to `_fz`/`_FZ_` (module alias included), so neither span rebinds the other's names. Main's frost span calls `early_cutoff.arm` and `CutoffInputs` without `entry`; its three call sites now pass a `_pa_entry` (no line added). Before that, the frost block failed at baseline: `TypeError: arm() missing 1 required keyword-only argument: 'entry'`.
- `tests/features_frozen_budgets.json`: both span ids. `lines` is re-recorded (`## Raise justification`).
- `tests/golden/claimed_drift.txt`: this branch's `config_flow` line kept, main's dropped, as the `claimnotes` driver's refusal prescribes ("keep the lines that describe THIS branch's diff"). Main's frost rows are in the merged `tests/golden/config_flow.json`, which merged without conflict, and both sides only add leaves.
- Mutation ledger: `duty_ledger.py` `step_verdict GUARD_OFF af4ac328` (add/add) takes main's re-key note, extended for the device-fault branch ahead of it. `pump_arbiter.py` `_observe CMP_BOUND 21bfad13` (main's re-key of `d24bfcb6`) is dropped. Its line no longer exists on this branch, which had already moved it into `duty_ledger.observe` (as `row["ran"] = row["ran"] or ran`) and deleted `d24bfcb6` before this merge. `_observe CMP_BOUND 3cd6139b` is re-keyed to `9642b3cc` (`sha1` of the line after `_ran_kw` became `ran_kw`). `step_verdict GUARD_OFF cd6a62d4` (main's `if row.get("frost"):`, now an `elif`) is deleted (`## Unpinned sites`).
- `dev/audit/rounds/round4/D6/claims.json`/`claims.md`: merged by the ledger driver (`d6_register.py`), and then regenerated by `claims.py` on the merged tree (`ad71969758`). C35 now names both `fault_hold.py` and `frost_hold.py`.
- `tests/structure_budgets.json` and `tests/closures.json`: merged by the ledger driver. `module_excess_loc` 21572 is the driver's sum, and `python3 tests/structure.py` on the merged tree reads `STRUCTURE RATCHET PASSED`.


Sixth merge, `0c8d0bd41e` (`origin/main` `91773476ed`, R11-OWNER-FLOWCAP's `flow_limit.py` and the changes after the v10.1.4 stamp). `git merge-tree --write-tree` named five content conflicts. The dispatch's four (`README.md`, `coordinator.py`, `strings.json`, `translations/de.json`) were already resolved in the fifth merge, and this range left those files without conflict. Each conflict, both sides read back in the merged artifact:

- `pump_arbiter.py`: the import line only. It is the union, `... duty_switch, fault_hold, flow_limit, issues ...`. Checked mechanically: the `-U0` changed lines of `git diff 91773476 0c8d0bd4` equal those of the branch's own `git diff 0e1eba2b 3c89b84f`, except that import line. So every hunk main added (`_space_limit_c`, `_heating_floor_c`, `_feedback_bounds`, `_map_inputs`, `_flow_target`, `_boost_ceiling_c`) is present unchanged, and so is this group's (`_observe` delegating to `duty_ledger.observe`, `_fault_stands`, `_release_row`'s unload clause). Main changed neither `_observe` nor `RUN_SETTLE` in this range, so the earlier move of both into `duty_ledger.py` carries nothing of main's away.
- `docs/architecture.md`: 104 modules, 37 importing `homeassistant` at module level (main's 103 and 36, plus `fault_hold`). The map gains the `fault_hold.py` row after main's `duty_ledger.py` row, and `fault_hold` is named in the boundary list.
- `dev/audit/rounds/round4/D6/claims.py`: 104, 104 and 37, each history clause extended with "until R11-OWNER-FAULT-HOLD's fault_hold.py". `claims.md` was regenerated. Re-running `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` on the merged tree exits 0 and changes no tracked file; C32 to C35 are true.
- `tests/deployment_shape.py`: 123 package files (`git ls-files custom_components/heatpump_optimizer/ | wc -l` reads 123, against main's 122). The #1218 note reads 186 of 561 pairs at >= 0.80 (184 on each side before this merge; the merge places `card_drift.mjs` and `wood_advisor.py` each with `features.py` at the floor). The 1.00 triple shares 100 production modules. These numbers are derived by `tests/entities.py` on the merged `tests/closures.json` (`## Figures`), not added by hand.
- `tests/structure_budgets.json` (ledger driver, no hand side): `python3 tests/structure.py` on the merged tree reads `STRUCTURE RATCHET PASSED`, with every metric equal to its budget. That is `module_excess_loc` 21728 (this branch's), and `class_excess_loc` 17288 and `max_class_loc` 7832 (main's). No metric rose, and none needed a re-record.
- `tests/closures.json`: merged as sets by the ledger driver. `tools/pr/ci_predict.py` predicts no closures red.

Fifth merge, `da1f90c785` (`origin/main` `d3d66c4040`, #3864 R11-OWNER-COOLING-GUARD). `git merge-tree --write-tree` named six content conflicts (`README.md`, `coordinator.py`, `strings.json`, `translations/en.json`, `sv.json`, `de.json`), not four; `tests/structure_budgets.json` went through the ledger driver. Each, both sides read back in the merged artifact:

- `coordinator.py` `_write_supply` (semantic): #3864 moved the switch gate to `supply_hold.supply_write(held, inputs, on, signals)`, which reads cooling and raises `pump_mode_cooling`; this group's `fault_hold.gate` stays outermost around main's whole expression, so a cooling ON is left by main's gate and a fault-held OFF is left by this group's. Main dropped the coordinator's cooling debug branch, which `fault_hold.gate`'s docstring named; the docstring now names `supply_write`'s message.
- `strings.json`, `translations/en.json`, `sv.json`, `de.json`: both issues kept, `pump_fault_hold` then `pump_mode_cooling`; each file parses as JSON; `tests/entities.py` at this head passes "en.json has exactly strings.json's keys", the same for `sv.json` and `de.json`, and "en.json equals strings.json leaf for leaf".
- `README.md`: both notice rows kept, the fault row before the cooling row; each is true of the merged gate order above.
- `tests/structure_budgets.json`: `tests/structure.py` on the merged tree measures `module_excess_loc` 21728, the ledger driver's sum (21774 base; main -11, this branch -35); `class_excess_loc` and `max_class_loc` take main's lowered values. Recorded in the merge commit with its reason; no metric rose.
- `tests/deployment_shape.py`'s #1218 note: the branch head `91cfc89fdade` already derived 184 of 561 pairs at >= 0.80 against a note of 182 (`tests/entities.py` red there, found by the scoped gate here); the two pairs are `manual_plan.py` with `env_drift.py` and with `golden.py`, each closure gaining `fault_hold.py` alone. Derived by `tests/entities.py`'s `_d308_pairs` on the merged `tests/closures.json`; main derives 182.`git merge origin/main` (`af4d89f763`) into `ce9619a4f4` conflicted in 8 files and 4 mutation-ledger rows, all from #3812 (R11-SEAM-actuation-release), which moved the step verdicts into its own `duty_ledger.py` and the off/unload baseline row into `off_restore` (`_release_row`, `ROW`). Each file, both sides read back in the merged artifact:

- `custom_components/heatpump_optimizer/duty_ledger.py` (add/add): main's module is the base (its `_not_startable`, `_missed` and `step_verdict` are identical to ours but for the fault branch and the local name). This group's on top: `observe()` (the row fold `pump_arbiter._observe` delegates to), `RUN_SETTLE` (main kept `RUN_SETTLE = _TICK` in `pump_arbiter.py`, both one minute; it now lives here only), the `faulted` row key and `device-fault` first in `step_verdict`. The docstring opens with main's first line.
- `custom_components/heatpump_optimizer/pump_arbiter.py` (5 hunks): module docstring is main's ledger paragraph plus this group's fault paragraph; imports are main's plus `fault_hold`; `_observe` is this group's (delegating to `duty_ledger.observe` with `faulted`); `release()` is main's (writes nothing, persists) plus `fault_hold.release(coord.hass, coord.entry)`. This group's old in-`release` baseline write is gone with main's: the unload's row is `_release_row`'s, which gains `(reason == "unload" and fault_hold.held(coord.entry))` in its first guard. Main's `_arbitrate` Off comment is taken as is.
- `custom_components/heatpump_optimizer/coordinator.py` (2 hunks): the cycle keeps main's `stale = _plan_let_go(self)` and `off_restore.async_cycle(...)`, with this group's `entry=self.entry` on the cut-off arm; the stale half is passed as `stale and not fault_hold.held(self.entry)` (Off's half is not touched: Off's pass has already cleared the latch). `_command_frequency`'s guard is the union: `... or _plan_let_go(self) or fault_hold.held(self.entry)`.
- `docs/architecture.md` (3 hunks): main's map row for `duty_ledger.py` plus this group's `fault_hold.py` row; counts re-derived: 102 modules, 37 importing `homeassistant` at module level (main's 36 plus `fault_hold`).
- `tests/deployment_shape.py`: 121 package files (main's 120 plus `fault_hold.py`), history line extended.
- `dev/audit/rounds/round4/D6/claims.py`: main's, with the three expectation lines re-derived (102, 102, 37) and their history; `claims.json` and `claims.md` are main's.
- `tests/mutation_ledger/killed_by/duty_ledger.py/` rows `@module.CONST.647a1d0a`, `_missed.RETURN_DEL.0733b5f7`, `step_verdict.GUARD_OFF.00bf3d75` and `step_verdict.GUARD_OFF.d746330a`: main's. `ci_predict` then named three pins stale (`_command_frequency` GUARD_OFF `0bf30dbd`, `step_verdict` GUARD_OFF `d746330a`, `_release_row` GUARD_OFF `88e2f26e`: each line gained the fault clause); deleted by hand in `f8b1b7b9ea`, as `ci_predict` prescribes, for mutation-autofix to pin afresh.
- `tests/structure_budgets.json`: the ledger driver summed both sides' deltas to `module_excess_loc` 21690, counting the ledger move both branches made twice; the merge commit takes main's (21775), and `abc36b3f09` / `ed1b1ae98e` record the merged tree's 21740.
- `tests/closures.json`: merged as sets by the ledger driver, no conflict.
- `tests/features.py` (no textual conflict, three semantic repairs): section 12 drives main's unload and Off paths (`_pa_unload`, `_pa_enter_off`: `off_restore` then `release`) instead of `release` alone, which no longer writes; the early cut-off fixture passes `entry=` into `ArbiterInputs` (main's `switch_supply` now takes the entry); a new 12b drives a stale-plan cycle through the real coordinator (`_r11ar_*` fixtures of #3812).

Second merge, `e2e30e43ad` (`origin/main` `5594a34a49`, through #3825, #3880, #3886): no textual conflict. `origin/main` changed no file under `custom_components/` since `af4d89f763`. Two semantic repairs: the D6 claims register (`claims.json`, `claims.md`), which the first merge took from main, is now what `claims.py` writes on the merged tree (C32-C35: 102, 102, 37, `fault_hold.py` named); and #3825's new `tests/cycle_lane.py` reads `coordinator.py`, which imports `fault_hold` here, so its closure is re-recorded with `--single`, adding `fault_hold.py` alone.

Third merge, `9924e94422` (`origin/main` `f52e700df1`): conflicts in the count lines only, each the union of both additions. `docs/architecture.md`: 103 modules, 37 importing `homeassistant` at module level (#3738's `solve_gate.py` imports none). `tests/deployment_shape.py`: 122 package files, history extended (121 until `solve_gate.py`, 120 until `fault_hold.py`). `dev/audit/rounds/round4/D6/claims.py`: 103 with both history clauses; `claims.json` and `claims.md` regenerated by `claims.py` on the merged tree. Main's production changes in this range (#3738 `solve_gate.py`, `coordinator.py`; #3875 `store.py`, `boost.py`, `snapshots.py`) merged without conflict with this group's `coordinator.py` lines.

Fourth merge, `07223afa29` (`origin/main` `6a58ba5cb3`, through #3888 and the duty-switch, duty-legs and optimizer changes): no textual conflict outside the two ledger files, which the `ledgermerge` driver merged (`tests/closures.json` as sets; `tests/structure_budgets.json` `module_excess_loc` re-summed, `tests/structure.py` passes on the merged tree). Pushed because `body_push`'s predictor refused `9924e94422`: `governance / wave-script AGREEMENT UNMERGED`, since GitHub's merge has no ledger driver.

## Raise justification

The raise in `tests/features_frozen_budgets.json` is `lines` 105810 -> 106412, plus one `spans` id, `R11-OWNER-FAULT-HOLD: a latched fault suspends actuation (#3856)`, against origin/main `d33d125f6d` (merge base `59376231bf`; `tests/features.py` is 105810 lines at both, and main's manifest reads 105810). 602 = `wc -l` of `tests/features.py` at `ea3141f593` (106412) minus its count at origin/main (105810). It is exactly this PR's diff of the file: `git diff --numstat 59376231bf HEAD -- tests/features.py` reads `609 7`. That is the span's 567 lines at `753d8454af`, less 1 for the dead assignment paid at `ea3141f593`, plus 2 net in `_pa_unload` (round 2's block), plus 34 for the four composition checks of the seventh merge, plus 0 net at main's three frost cut-off call sites (`entry=`) and in the `_fh` -> `_fz` rename. Null control: before each re-record, `python3 dev/audit/harnesses/features_freeze.py --check` printed `FEATURES FREEZE: REFUSED (1 refusal(s))` (on the tree with the composition checks, 106413 lines against 106379). After the last re-record (106412, at `ea3141f593`) and each earlier one, `FEATURES FREEZE: HOLDS (0 refusal(s))`.

Payments tried: a move of the span to a seam script; a partial move; netting the growth out in `tests/features.py`; dead code inside the span (taken, 1 line). Each in the owner's order, with why it was not taken:

1. **Move the span to its own seam script** (the owner's preference). `features_freeze.py --seam tests/features.py` gives the span's home as `surface`, so the script would be `tests/features_surface.py`. Not taken. The span's checks drive fixtures defined at module level in six other frozen spans of `tests/features.py`, and a seam script may neither import nor name that file (`refusals`' `header` arm). The fixtures are `_PaCoord`, `_pa_result` and `_pa_run` (the pump-duty arbiter span); `_pa_unload` and `_pa_enter_off`; `_freq_coord` with the `_t2_coord` and `_T2_DATA` it resolves at call time; `_LC_DATA`; the supply-switch span's `_sa_*` modules and `_SA_T0`; and #3812's `_r11ar_*` coordinator rig (`_r11ar_hass`, `_r11ar_config`, `_r11ar_coord`, `_r11ar_drive`, `_r11ar_settle`, `_r11ar_n`). The rule used to find them: every module-level name the span reads, closed transitively over the definitions of `tests/features.py` (an `ast` walk; it over-counts, since a name redefined later counts once). That left two ways to move the span. (a) Copy the fixtures into the seam script, which makes two owners of each fixture, against fixer.md step 17's "no concept duplicated". (b) Move them into a shared test module that both scripts import. That edits six spans whose case closures and mutation rows are keyed to `tests/features.py`, and is a refactor of the frozen file well outside this group's scope. Either way the first seam script also raises `script_runs_per_push` and `script_runs_full_case_pr` by 2 each in `tests/ci_budgets.json` (`features_freeze.py`'s docstring), so the move would trade this raise for a second, not remove it.
2. **Move part of the span.** The latch, repair, bitmap, opt-out and option arms (sections 7, 8, 11, 13's first half and 14) need only `harness` fixtures. Not taken. It would split one finding's census across two processes. It would still raise `ci_budgets.json` as in 1. And it would leave the actuation arms, most of the span, in `tests/features.py` under a raise anyway.
3. **Net the growth out elsewhere in `tests/features.py`.** No candidate. Deleting or compressing working tests to fit is refused (CLAUDE.md rule 2), and shortening lines that do not change the code would move the metric without improving anything (fixer.md step 17).
4. **Dead code inside the span.** Taken: `_fz_rep["released"]` was assigned from `_fz_latch({_FZ_FAULT: _fz_on70}, [])[1]` and overwritten on the next line before any read. Sharing the two displace fixtures' setup (`_fz_publish`, `_fz_publish_then`: hass, config and entry, four lines each) was priced and not taken: a shared builder with its docstring and blank lines is 7 lines against the 8 it replaces, so it moves the count by about 1 and adds an indirection. No other dead or duplicated line was found reading the span end to end.

The composition checks (34 lines) reuse this span's fixtures (`_fz_coord`, `_fz_cut`) and the coordinator rig of the frost span (`Coord`, `_LC_DATA`), so payment 1's reasons hold for them unchanged: a seam script may not import or name `tests/features.py`.

Architecture score: dS +0.0006 IMPROVES

`python3 tools/audit/archscore/score.py --diff 59376231bf HEAD` at `ea3141f593` (origin/main `d33d125f6d`, merge base `59376231bf`): `coord_footprint 2534 -> 2533 +0.0006`. This is the PR's whole production diff. The raise itself changes no file the score reads.

Approval: the raise merges on the owner's approving review at its head, or under a mandate in force scoped `budget-raise` or `all` by the orchestrator (decision 0013). This seat does not approve it.

## Mutation proof

The seventh merge's composition, at `ad71969758`. Each mutant was applied to the merged tree and the fault-hold block was run (`tools/audit/seat/features_block.py` from `R.section("R11-OWNER-FAULT-HOLD` to `R.section("R11-OWNER-FROST-HOLD`, prelude from `--emit-prelude`). The tree was restored after each. Unmutated: `ALL 64 FEATURES BLOCK PASSED`.

- M1 swap the nesting in `_write_supply` (fault inside frost): `1 of 64 FEATURES BLOCK FAILED`, "fault over frost in _write_supply ..." (`[([], True), ([], True), ([], True), (['turn_off'], False)]`).
- M2 drop `fault_hold.gate` from `_write_supply`: `2 of 64`, the same check and "the cycle's OFF under the hold is left ...".
- M3 `frost-hold` ruled before `device-fault` in `step_verdict`: `1 of 64`, "device-fault is decided before every other verdict, a both step and a frost hold included".
- M4 `frost_off` asked before `fault_hold.consult` in `on_room_event`: `1 of 64`, "with a frost hold too, the fault is consulted first ...".
- M5 `_fault_stands` dropped from `_arbitrate`'s return: `5 of 64`, among them "a frost hold under the fault writes no hold row ...".
- M6 `frost=False` in `_observe`'s `duty_ledger.observe` call: the frost block (`R.section("R11-OWNER-FROST-HOLD` to `R.section("duty-switch restart learning, part A`, unmutated `ALL 67 FEATURES BLOCK PASSED`) reads `1 of 67 FEATURES BLOCK FAILED`, "frost hold: the observe ledger scores the held step frost-hold ...".
- GUARD_OFF on `duty_ledger.py:100` (`elif row.get("frost"):` -> `elif False:`, the site `ci_predict` lists): `1 of 64`, the verdict-order check.

`python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD`, at `d8961f7a99` (tree identical to `0c8bbfaa77`, where it ran; production unchanged since): 41 hand mutants, each deleting or weakening one production predicate in a `git archive` copy, driving the fault-hold block of `tests/features.py` and `tests/block_duty.py`. Unmutated baseline: `BASELINE 0 failing`. `RESULT mutants=41`, `RESULT survived=0`.

Round 2's block, failing first: `_pa_unload` (`tests/features.py`) now runs restore, `release`, restore, as `async_unload_entry` does. At `da1f90c785` (the merge, no fix) the fault-hold block reads `1 of 59 FEATURES BLOCK FAILED`, the failure `unload under the hold writes no baseline row, and drops the latch [([('select', 'select.pump_mode', 'Heating + DHW')], False)]`; with the fix, `ALL 61 FEATURES BLOCK PASSED`. A new check pins the mark's lifetime: after an unload under the hold, a consult (the entry set up afresh) and a second unload write the owed row; its null control, the same sequence with no consult, writes none.

Three new mutants, each killed: `unload mark set` (`fault_hold.release` marks nothing; 2 failing), `unload mark read` (`unload_holds` reads the latch only; 2 failing), `unload mark cleared` (the consult keeps the mark; 1 failing). `release row skip` and `Off row held too` re-texted to `unload_holds`; `release clears` re-texted around the mark (it read `STALE` at `fdde1320d3`, the text it mutated having gained the mark's line). Each still killed.

Round 1's four call-site mutants (`consult released`, `consult Off`, `publish mode_off`, `diagnostics since`) are in the 41 and killed.

## Null control

Seventh merge: each composition check carries its null. In the real `_write_supply`, a 9-minute alarm writes frost's opted-out OFF (`turn_off`). The frost hold row is written under a 9-minute alarm and not under an 11-minute one. A 7-minute alarm leaves the cut-off to `frost_hold` (`last_held` `frost_hold`, against `fault` under the hold). And `{"frost": True}` alone reads `frost-hold`, against `device-fault` with `faulted`.

Every behaviour check is paired with today's behaviour on the same fixture: the alarm on for 9 minutes, reading off, or `fault_hold` off writes what the merge base writes. Section 12: unload with no fault writes the row; Off with no fault writes the same row as Off under the hold. Section 12b: the same stale cycle with no fault writes the supply switch back. The synthetic replay's null is `--opt-out`: `RESULT latched_actuating=260` against `0` with the hold; `RESULT repairs=0` against `1`; `RESULT short_held=0` both ways (measured at `5eb7083aaa`; the latch module is unchanged since).

Round 2: the two-pass unload check fails at `da1f90c785` (above), so the head separates; the mark-lifetime check's null control is the sequence with no consult between the unloads, which leaves the row owed.

## Figures

At `ea3141f593` (origin/main `d33d125f6d`, merge base `59376231bf`, `PYTHONPATH=tests/hastub`, venv `/opt/hpo/venv-ci`):

- `PYTHONPATH=tests/hastub python3 tests/features.py`: rc=0, `ALL 6467 FEATURE CHECKS PASSED`. Run in full, not by block, because the deleted call consumed one `_PA_IDS` id that every later span's entry ids follow.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: rc=0, `ALL 2802 ENTITY CHECKS PASSED`, "tests/features.py keeps the freeze" among them.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. Null control: the same command at `5df8f3be30` with this head's `tests/features_frozen_budgets.json` (106412) reads a `lines` refusal, since that tree's file has 106413 lines; at this head it holds.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 59376231bf HEAD`: `Architecture score: dS +0.0006 IMPROVES`, `coord_footprint 2534 -> 2533 +0.0006`.
- `git merge-tree --write-tree origin/main HEAD`: rc=0 against origin/main `d33d125f6d`.

Earlier, at `ad71969758` (origin/main `59376231bf`, `PYTHONPATH=tests/hastub`, venv `/opt/hpo/venv-ci`):

- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=59376231bf ./tests/run.sh`, started at `c42a2b8c37`: `MODE: SCOPED -- 31 script(s) run, 3 scoped out` (`tests/closure.py select --diff 59376231bf`). `features.py` (939 s), `entities.py`, `env_drift.py --all`, `golden`, `block_duty.py`, `guard_pins.py` and every other script passed except three. (1) `tests/doc_claims.py` failed the comment ratchet on the `frost_hold.py` sentence; answered in `06c3c4f145`, after which `tests/doc_claims.py` reads `ALL 445 checks PASSED`. (2) `tests/stress.py` and (3) `tests/harness_headers.py` ended at 0 s with `FAILED`: the run set `HPO_GATE_LOCK_LABEL` and took no lease, as recorded at `0c8d0bd41e6b` below. Run directly, `ALL 122 STRESS CHECKS PASSED`. `harness_headers.py` then read `1 of 112` failed ("the executed harnesses leave their committed output byte-identical": D6 `claims.json`/`claims.md`), answered in `ad71969758`; at this head it reads `ALL 112 HARNESS HEADER CHECKS PASSED` with `git status --short` empty after it.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; null control in `## Raise justification`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every metric at or under its budget.
- `python3 tests/comment_ratchet.py`: `comment_ratchet: OK` (`long_units_base=2294 long_units_head=2294`).
- Fault-hold block: `ALL 64 FEATURES BLOCK PASSED`; frost block: `ALL 67 FEATURES BLOCK PASSED` (`## Mutation proof`).
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `arch_modules_on_disk=109`, `arch_map_listed=109`, `arch_map_missing=0`, `ha_module_level_importers=38`, `ha_importers_unnamed=0`, `config_ranges_compared=104`, `config_defaults_compared=97`, claims 125/125/123/0/0/2. Each line the header states matches its run.
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted; 1 unpinned site (`## Unpinned sites`).
- `python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r11-roster check --body BODY.md --pr-group R11-OWNER-FAULT-HOLD`: `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`. Null control: the same command on the previous body (`handoff-body/r11-owner-fault-hold` `768f1f692b`) reads `BAD-DEST body item 021db87b` and `9d9f8cec`, `2 bad destination(s)`.

Earlier, at `753d8454af` (origin/main `1059c04a8b`):

- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. Before the re-record, on `ea40e6997a`, it read `REFUSED (2 refusal(s))` (`## Raise justification`).
- `git merge-tree --write-tree origin/main HEAD`: rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 31 script(s) run, 3 scoped out`.
- `timeout 2400 python3 tests/entities.py`: `ALL 2801 ENTITY CHECKS PASSED`, "tests/features.py keeps the freeze" among them. That check is `features_freeze.tree_refusals`, the function `--check` prints, which read the two refusals on `ea40e6997a`.

At `3b863a1a67` (`PYTHONPATH=tests/hastub`, origin/main `e91329c2c2`), the D6 and #1218 figures are in `## Head`; at `1d348a4f10` (origin/main `dbdc71faea`):

- `python3 dev/audit/rounds/round4/D6/claims.py`: rc=0, changes no tracked file (claims.json/claims.md byte-identical). Each of the 12 numeric `RESULT` header lines compared with the run's own `RESULT` line by key: `MATCH` for all 12 (`config_ranges_compared=104`, `config_defaults_compared=97`, `arch_modules_on_disk=105`, `arch_map_listed=105`, `arch_map_missing=0`, `ha_module_level_importers=37`, claims 125/125/123/0/0/2). Null control: the same comparison on `d92bb3a785`'s header reads `config_ranges_compared=105` against the run's 104, a `MISMATCH`.
- #1218 note: `_d308_pairs` over `tests/closures.json` at this head: 190 of 561 pairs at >= 0.80, 17 at exactly 1.00; at origin/main `dbdc71fa`: 184 of 561, 17 at 1.00 (triple sharing 123). Null control: the note's former 100/98 and 88/80 match neither ref.
- `python3 tests/doc_claims.py` (D6): rc=0, `ALL 443 checks PASSED`.
- `python3 tests/harness_headers.py`: rc=0, `ALL 114 HARNESS HEADER CHECKS PASSED`.
- `python3 tests/structure.py`: rc=0, `STRUCTURE RATCHET PASSED`.

Earlier, at `0c8d0bd41e6b` (venv `/opt/hpo/venv-ci`, `PYTHONPATH=tests/hastub`):

- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=91773476edb3 ./tests/run.sh`: `MODE: SCOPED -- 31 script(s) run, 3 scoped out`; every script passed except `tests/stress.py` and `tests/harness_headers.py`, which ended at 0s with `gate_lock: flock-wrap refused ... holds no lease`. That was this run's own fault: the lease label was set and no lease was taken. Each re-run directly on the same tree passes: `ALL 122 STRESS CHECKS PASSED`, `ALL 115 HARNESS HEADER CHECKS PASSED`.
- `timeout 2400 python3 tests/entities.py`: `ALL 2766 ENTITY CHECKS PASSED`, with the #1218 note's 186 of 561 and the translation parity rows (each `translations/*.json` has exactly `strings.json`'s keys).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every metric at its budget.
- `python3 tests/comment_ratchet.py`: `comment_ratchet: OK`.
- `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD`: `BASELINE 0 failing`, `RESULT mutants=41`, `RESULT survived=0`. The fault-hold block, which carries the failing-first unload check, passes unmutated, and each of its mutants dies on the merged tree.
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 91773476edb3`; `CI PREDICT: 42 unpinned site(s) the diff adds`. The set of sites is the previous body's set; seven keys moved by a line with main's edits (`coordinator.py:7753`→`7754`; `pump_arbiter.py:1836`→`1837`, `1888`→`1889`, `1907`→`1908`, `1911`→`1912`, and `2191`→`2190` twice). Each key is listed under `## Unpinned sites` as measured here.
- Not re-run in this pass: `tools/audit/archscore` (production unchanged but for the merged import line).

## Architecture score

At `ea3141f593`: `python3 tools/audit/archscore/score.py --diff 59376231bf HEAD` reads `Architecture score: dS +0.0006 IMPROVES`, `coord_footprint 2534 -> 2533 +0.0006` (origin/main `d33d125f6d`).

Earlier, at `ad71969758`: `python3 tools/audit/archscore/score.py --diff 59376231bf HEAD` reads `Architecture score: dS +0.0006 IMPROVES`, `coord_footprint 2534 -> 2533 +0.0006` (origin/main `59376231bf`).

Earlier: at `753d8454af`, `--diff origin/main HEAD` (origin/main `1059c04a8b`) read the same dS, `coord_footprint 2533 -> 2532`.

## Red checks

- `budget-raise-gate` at `ea3141f593` (predicted by `prepr.sh`'s `pr-body` step: 2 budget raises in `tests/features_frozen_budgets.json`, `lines` 105810 -> 106412 and one new `spans` id; at `ad71969758` it was 105810 -> 106413; at `753d8454af` it was 105273 -> 105842). Red by construction until the raise is approved at this head: by the owner's approving review, or by the orchestrator under a mandate scoped `budget-raise` or `all`, reading `## Raise justification`. There is no cheaper detector: this gate is where the approval is recorded, and `prepr.sh` already predicts the red locally before the push.
- `budget-raise-gate / budget-raise-gate` at `72572344` (the remerge head over origin/main `b34a7a2386`): red for the same two raises in `tests/features_frozen_budgets.json` named above, unchanged by the main merge (its only conflict was `tests/golden/claimed_drift.txt`). Class: owner-approval gate, red by construction on any budget raise until the approving review lands. Cheaper detector: none owed, the gate is that detector. Awaiting owner/mandate review after a merge verdict, per `## Raise justification`.
- `tests / fast (3.14)` at `e4ff14d6365e`: `tests/entities.py` failed "tests/features.py keeps the freeze". The span id was unlisted and the file had 105842 lines against the manifest's 105273. Answered at `753d8454af` (`## Raise justification`). The freeze reached this branch through the merge at `c90e08aa2c`, after the span was written, so the branch's earlier local `tests/entities.py` runs (`## Figures`, at `0c8d0bd41e6b`) predate it. A cheaper detector exists: `python3 dev/audit/harnesses/features_freeze.py --check`, about 5 s on this host (`time`, real 0m5.1s), against the 15-minute fast lane. Neither `tools/pr/prepr.sh`, `tools/pr/ci_predict.py`, `tools/ci/` nor `tools/audit/seat/` names it (`grep -rn features_freeze` over them prints nothing). A root-cause seat owns the countermeasure (defect-root-cause.md: a separate seat).
- `tests / fast (3.14)` at `d6a54399a63b`: `tests/env_drift.py --all` ended `1 UNCLAIMED DRIFT(S)`, `config_flow`, three leaves `present on one side only` (`_seed.fault_hold`, `_seeded.entities_pump.fault_hold`, `entities_pump.fault_hold`): the new option was never re-recorded into `tests/golden/config_flow.json`. Answered in `8d8b30aabf`: `golden.py --record --only config_flow` (13 lines added, none removed) and one `config_flow` claim line in `tests/golden/claimed_drift.txt` stating the direction (ADDED). `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all af4d89f76325` at this head: `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE`, config_flow `CLAIMED` with exactly those three leaves. The cheaper detector exists: `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow`, seconds, reports the same DIFF; the fixer's lanes ran `tests/features.py` and the block but not `tests/golden.py`, and a scoped prepr (`PREPR_SKIP_CODE=1`) runs neither. Its standing cost is one golden run per head that adds an option key; the countermeasure is that run, recorded here, before every handoff of this branch.
- `tests / mutation` and `tests / mutation-autofix` at `d6a54399a63b`: red by construction on the sites under `## Unpinned sites`; mutation-autofix pins the killed sites after the push.
- `pr-contract` and `gate` at `d6a54399a63b`: the body there did not name the two reds above; `gate` aggregates the required checks. No CI has run at this head yet.
- Local `prepr.sh` step `self-test` (not a CI check; CI's `governance` job runs the self-test): `567 passed, 4 failed` on this host, the same 4 rows on plain `origin/main` `6a58ba5cb3`: "an ancestry no commit of which carries any check run skips, never refuses (got 0, wanted 3)", "and the skip line names the boundary (got 0, wanted 1)", "reds_arm refuses a body that leaves an ancestry red unanswered (P351) (got 0, wanted 1)", "and the refusal is the red gate's own sentence (got 0, wanted 1)". A host fault, not this head's: this update ran under a local overlay that skips that one step (logged as a workaround).
- `tests/entities.py` at `3ec83def21` (local, not a CI run): the #1218 note had lost its "184 of the 561" marker in the main merge (`tests/deployment_shape.py`). Answered at `923fd45df8`, which merges origin/main `8f22a3b284` (comfort_floor.py): 124 package files, 190 of 561 pairs at >= 0.80 (main alone: 123 files, 184), 435 comparable, derived by `_d308_pairs` over the merged `tests/closures.json`; the #1218 checks read ok. The same run's remaining `2 of 2778 ENTITY CHECKS FAILED` are `hb:positive_control` (a py-spy timing probe on a loaded host) and the late-writing-descendant `nodata` check, neither reading anything this branch touches.

## Unpinned sites

At `ad71969758`, `python3 tools/pr/ci_predict.py --base origin/main` prints `CI PREDICT: no closures, fast, governance or instrument red predicted against 59376231bf3c` and `CI PREDICT: 1 unpinned site(s) the diff adds`:

- `custom_components/heatpump_optimizer/duty_ledger.py:100 GUARD_OFF: elif row.get("frost"):`. Main's line was `if row.get("frost"):`. The merge puts `device-fault` ahead of it, which made main's pin `step_verdict GUARD_OFF cd6a62d4` stale (`ci_predict`: "disposition names no site the inventory generates"). That pin was deleted by hand in `fef5487ae0`, as `ci_predict` prescribes. Disposition: pinned by `mutation-autofix`. The kill is measured above (`## Mutation proof`, GUARD_OFF on `duty_ledger.py:100`: `1 of 64`). Null control: before the deletion, `ci_predict` printed `1 predicted red(s) on ledger` (the STALE PIN); after it, none.

## Forward-carry

- Carry 0 (from R11-OWNER-MODE-LEGS, body item 411606ae, the pin "the fault hold wins with a young leg latched"): built here. #3869 merged first (origin/main `04c40aaed4`), so by that carry's own terms the pin is this group's. `75bb29c2a2` adds T2x to `tests/features_plan.py`: a fault latched at 00:00:30 over a 1-min hot-water leg writes no mode through the leg's 10-min minimum. Null controls: with no fault the same re-solve writes Heating at 00:10, and a fault clearing at 00:05 hands the still-young leg back to its minimum (Heating at 00:10). Mutation: `_fault_stands` returning False turns T2x alone red (`1 of 29 FEATURE CHECKS (PLAN SEAM) FAILED`); restored, all 29 pass. Carry: dismissed: built here at 75bb29c2a2
- Carry 1, FAULT-TEXT's carry (flag-prefill-reach): FAULT-TEXT has not merged (`origin/main` has no pre-fill Fault alarm text), and this group merges first, so per that carry FAULT-TEXT adds the hold's 10 minutes to the pre-fill rows on its rebase; it stands in this group's own `carry` in `dev/programme/rosters/wave-r11-groups.json` and lands in R11-OWNER-FAULT-TEXT's. Carry: R11-OWNER-FAULT-TEXT

- Carry 3 (from r11-repair-3869, body item 05701723, restating carry 0's pin "the fault hold wins with a young leg latched"): built here with carry 0 (T2x, `75bb29c2a2`). Carry: dismissed: restates carry 0, built here
- Carry 5 (from r11-repair-3870b, body item b9c2dda5, restating carry 1): not buildable here. At origin/main `1059c04a8b`, the `heat_pump_fault_entity` rows of `strings.json` and the Fault alarm rows of `docs/configuration.md` still read "Only whether there is a fault is used". They name neither the learning freeze nor the duty-switch void, so FAULT-TEXT has not landed, and it adds the hold's 10 minutes on its rebase. Carry: dismissed: restates carry 1, already landed

## Friction

none

