Fix review: blocked ddaa547f289ce76f38c6fa9fe60150315fa2f95e class-open: axis d12 unenumerated (e.g. heat_pump_duty_entity present: duty heating under a readback DHW select closes delivered)

bus-nonce: caa91ca64644b71536c2626da0629277

Round 1 (first review of #4258; no --reviewed-head).

## Block

The PR's base carries the actual-duty role `heat_pump_duty_entity` ("Duty under way", `const.CONF_HEAT_PUMP_DUTY_ENTITY`), added by #4223 (15612092bf, the predecessor this PR's body names): an optional sensor the pump uses to report the duty it is serving now (`hot_water`, heating, defrost, `no_request`), read by `pump_signals.read_duty` through `pump_mode.served_duty`. It is a running signal for the exact concern this PR owns ("what one pass counts as making hot water"), and the new precedence (`duty_ledger.dhw_evidence` fed by `pump_arbiter._observe`) never reads it. Neither the body's D12 matrix nor the design's sibling rule (design.md 49fe4a3176 section 5, `grep -n '_slot_state(inp, "mode")\|heat_pump_mode_entity'`, run at base 86376ab448, before #4223 merged) lists it, and no named residue covers it. Design section 4 turned down "a new hot-water-running entity key" on its options cost; that precondition no longer holds, because the key now exists and costs nothing more to read.

The probe drives `pump_arbiter._observe` over one planned `dhw` step, as `block_duty` `_dhw_evidence`'s `step()` does (number DHW set-point, tank read at one end, meter 2.0 kW), with a duty sensor added (`ev/duty_entity_probe.py`, built by this reviewer, not by the finder; output `ev/duty_entity_probe_head.txt`):
- Control: the production reader resolves the sensor (`read_duty` = `dhw` for `hot_water`, `space` for `heating`).
- Readback `DHW (Hot Water)` select with the duty sensor reading `heating`: the step closes `actual=dhw verdict=delivered dhw_min=15`. This is #4243's own defect (a step scored `delivered` while the pump heated space), on an install whose configured device signal says otherwise. It is also the residual that docs/configuration.md now states for the ESPHome optimistic select, and the reporter's select is one.
- `assumed_state` select with the duty sensor reading `hot_water`: the step closes `actual=None verdict=unknown dhw_min=0`, though the device reports hot water.
- Perturbation: across duty states None, `hot_water` and `heating` the closed row does not move under any of the three selects. The select label does move it (`Heating` gives `space-instead`), so the probe is driving the ledger, and the duty-sensor axis is the one left unread.

Owed: either read the duty role in the precedence (where it sits against the climate is the designer's or fixer's call), with D12 rows for the sensor present (dhw, space, idle/defrost, stale or unknown) and absent (the null control), or get a design amendment that names it as a residue with its reason.

## Findings

- Out of scope: `heat_energy.HeatEnergy.observe_mode` splits metered heat between space and DHW by the mode select's dwell (`observed_duty(signals.mode.key, signals.mode_live)`). `pump_signals.PumpSignals.mode_live` does not exclude an owned (written) mode, so on an echoing select the energy split follows the optimizer's write. That is the #4243 class at a sibling seam. The design's sibling rule does return `pump_signals.py:510`, but it is ruled out of scope as "the user's own season", which leaves out this dwell use. This was read from code, not measured. Carry: R11-OUTSIDE-DHW-EVIDENCE-P2

## Notes

- Note: stale-figure: the body's LINE_REVERT lines `pump_arbiter.py:1841`/`:1842` and "the production files are byte-identical at the head" hold at the code head 962e148eb7, not at ddaa547f28. The orchestrator's merge of main (7fcf481d31) moved `_observe` down two lines. At the head, vacuous_probe prints rule C UNMEASURED for `:1843`/`:1844` (`ev/vacuous_probe.txt`). At 962e148eb7 against 15612092bf it prints `PASS ... rule C 0` (`ev/vacuous_probe_codehead.txt`). Both reverts were applied by hand at the head and are killed (M20 `SyntaxError: keyword argument repeated: faulted`, M21 `TypeError: observe() missing ... 'faulted'`, `ev/mutants.txt`). Carry: dismissed: evidence, not a finding

## Evidence

- Head: PR head read by REST = ddaa547f289ce76f38c6fa9fe60150315fa2f95e (`ev/HEAD.txt`). Merge base with origin/main is 34f1196f9e. `git merge-tree --write-tree origin/main ddaa547f28` exits 0 (636f1b6d28), so the head merges cleanly.
- Policy currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Step 1 (mutation proof), on custom_components only. Restoring the merge base's production code fails `tests/block_duty.py` (rc 1; `TypeError: observe() got an unexpected keyword argument 'dhw_echo'`). I ran 22 targeted hand mutants at the head, covering the precedence's branches, `_actual`'s branches 2-4 and the planned-kind test, the `no-rise` branch and its `measured` term, the `dhw_echo`/`dhw_read`/`dhw_last` folds, the reader's availability, domain, `hvac_action` and `off` branches, the reads-back predicate, and the `_observe` wiring including the two line reverts. All 22 are killed by `tests/block_duty.py`, from 1 to 9 of 274 checks failed (`ev/mutants.txt`). No survivor.
- Step 2 (harnesses). The finder's `repro_echoed_mode.py` (sha1 29df849ae9, from b386d08b3d) prints `mode_alone_decides=yes` with rc 0 at the base and raises `TypeError ... 'dhw_echo'` at the head, so it is ported, as the body says. The ported `dev/audit/harnesses/dhw_echoed_mode.py` reproduces every arm the body quotes at both ends (`ev/harness_both_ends.txt`): default `yes`/`yes` (the null control), `--assumed` `yes`/`no`, `--climate off` `yes`/`no`, `--mode-heating` `no`/`no`, `--climate heating --mode-heating` `no`/`yes`.
- Step 3: `tests/block_duty.py` at the head prints `ALL 274 BLOCK DUTY CHECKS PASSED`.
- Step 4: no golden or claim file is in the three-dot diff. `env_drift.py --all` did not finish inside this seat's 120 s bound and was not re-taken; CI's golden lane is the authority.
- Step 5: VERSION, manifest.json and RELEASE_NOTES.md are absent from the three-dot diff.
- Step 14: `tests/structure.py` at the head prints `ok module_excess_loc 21577 <= 21577` and `STRUCTURE RATCHET PASSED`, with no budget file touched. The payment (the `_observed` state read hoisted out of three identical branches) is a real dedupe. The three deleted `killed_by` pins are anchors that the `_actual` rewrite and the `_observed` hoist made stale (7544910fca, 962e148eb7).
- D12 matrix: every row the body lists has a named `_dhw_evidence` check, and those checks pass at the head. The missing row is under `## Block`.
- CI: `merge_train.py classify ddaa547f28 --pr 4258` printed WAIT (`pending: gate red: none`) on every poll from 20:00 to 20:08 UTC (`ev/classify_poll.txt`). This verdict blocks on code, so it does not depend on CI. `owed-reds` set: `tests / mutation`, `tests / typing`, `validate / validate-hacs`. The body answers `tests / mutation` under `## Red checks`.
