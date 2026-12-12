An optional input role for the duty the heat pump really serves, so a hot-water charge the pump started on its own after a restart is no longer cut by the first plan's heating write. Outside report #3529 by Bankaifan, whose replay found it: at 12:51 local on 2026-12-07 the pump's operating-state sensor read `hot_water` from 11:51:45Z, and the first plan's heating write at 11:54:13Z ended the charge after 3.0 min. Approved design `073fa554da` (design/r11-outside-dhw-restart-heating-cut, verdict `789eb6eea9`), size L, option A.

Refs #3529

## Head

`b05612fb3eb9435f993df68ebcb8ac284b9bf524` merges origin/main `dc0facbae7` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1ba02eed5194507caf504bb07e45f015cf86caca` merges the authored code head `3c72c25b6acf5fa421b94d0f2ea8cac2e30061f2` and then merges origin/main `edae518476` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`3c72c25b6acf5fa421b94d0f2ea8cac2e30061f2` is four commits on the previous head `cae10994d559d79d11dffd9613bb206a30b2656d`. `630c644adf` merges origin/main `1a856f0080` (#4238). `f2899beac7` and `237f6f02e5` follow it. `3c72c25b6a` then merges origin/main `e6591256e9` (#4219), per the dispatch seat's inbox note 2: `git merge-tree --write-tree origin/main` read clean through the drivers, and the ledger driver resolved `tests/structure_budgets.json`. Review delta from `cae10994`. Origin/main tip at the last merge: `e6591256e96d350973bd435bed1cd99465754a54`, measured 2026-12-11T10:23Z. `git merge-tree --write-tree origin/main HEAD` at this head prints a tree and no conflict.

Hand-resolved hunks (the delta reviewer reads exactly these):
- `tests/features_plan.py`, in `630c644adf`, the one textual conflict across both merges (`git merge-tree --write-tree origin/main cae10994` listed only this file; the `e6591256` merge had none): both sides appended a block after the `_orr_best_calls` check. Kept both in full, this branch's `R11-OUTSIDE-DHW-RESTART-HEATING-CUT` block first, then main's `R11-OUTSIDE-HYBRID-SOURCE-P2 part 2` section. The two sides shared the trailing `)` that closes the last check of each, so a `)` is added after this branch's final `R.check(` (the `#3529: the arbiter's share reads the role each pass` check). No line of either side was changed. `git diff HEAD^1 HEAD -- tests/features_plan.py` on the merge commit is 290 insertions, 0 deletions, which is main's block plus that `)`.
- `tests/features.py`, commit `f2899beac7`, per the dispatch seat's inbox note 1 (verdict/4223 `6c4209b5`, frozen-growth). The `_r10st_same` hunk closes `dict.fromkeys((...), "fails safe")` on its last name line instead of its own line. `git diff --numstat $(git merge-base origin/main HEAD)...HEAD -- tests/features.py` goes from `15 14` at `cae10994` to `14 14` at this head, so the net is zero. Same keys, same value. `tests/features_frozen_budgets.json` is untouched.
- `tests/closures.json`, commit `237f6f02e5`: main's file taken byte for byte (`git diff --quiet origin/main -- tests/closures.json` rc 0). This branch's only delta in it had been recorded `seconds` fields (features.py, features_inputs.py, features_model.py, optimality.py, typing_ruler.py), with no closure-membership change, so no `derive_closures.sh --single` was owed for membership. None was run.
- Resolved by the drivers and re-measured, not hand-edited: `tests/structure_budgets.json` `module_excess_loc` 21583 (main `e6591256`'s 21578 plus this branch's recorded +5, the raise under `## Raise justification`; it read 21594 over main `1a856f00`'s 21589 after the first merge). `python3 tests/structure.py` measures exactly 21583 at this head, `STRUCTURE RATCHET PASSED` rc 0.; `tests/golden/claimed_drift.txt` keeps this branch's one `config_flow` claim line over main's file.

The merge was done with `git merge origin/main` in a local worktree with the repo's drivers installed (`python3 tests/env_drift.py --install-merge-driver`: `already-installed`), not `tools/audit/seat/remerge_main.sh`, because that script pushes the PR branch as the App and this seat writes only its return refs.

Run at this head (`PYTHONPATH=tests/hastub`, 2026-12-11T10:23Z): `tests/entities.py` `ALL 3073 ENTITY CHECKS PASSED` rc 0 (the `tests/features.py` freeze check and its three null controls among them); `python3 tests/structure.py` `STRUCTURE RATCHET PASSED` rc 0; `python3 tests/comment_ratchet.py --base origin/main` `comment_ratchet: OK` rc 0 (no new over-40-word sentence); `python3 tests/mutation_table.py --pin-killed --base origin/main` `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against 1a856f0080`); the round's vacuous probe `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`; `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` `MODE: SCOPED -- 38 script(s) run, 3 scoped out`, and each of the 38 `scope.run` scripts run alone at this head reads rc 0, among them `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`, `tests/features_plan.py` `ALL 228 FEATURE CHECKS (PLAN SEAM) PASSED`, `tests/golden.py` `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `tests/stress.py`. A first `GATE_SCOPE=auto ./tests/run.sh` at `237f6f02e5` was stopped by this environment's 30-min background limit. Before that it printed `FAILED python3 tests/golden.py (157s)`, and it was killed before printing that script's output. `tests/golden.py` run alone at that tree and again at this head reads rc 0, so the in-gate red is unexplained and not reproduced; CI is the authority; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` (the owner's scoped ruling): `PRE-PR: 3c72c25b6acf5fa421b94d0f2ea8cac2e30061f2 ... rc=0`, `CI PREDICT: no closures, fast, governance or instrument red predicted against e6591256e96d`.

## Round 2 block, answered

1. `_current_leg`'s future-start disjunct (`duty_switch.py` `_current_leg`, `utc_elapsed_seconds(now, since) < 0.0`) is now killed. The `#3529 m3/m8` check gains the row round 1 named: `"future start, short hot water"`, heating observed from 11:58:00Z judged at 11:52:00Z against `_rc_short` with `duty="dhw"`, expecting `dhw`. Unguarded, the observed heating leg keeps the 8-min hot-water rest out and the row reads `space`, as the `"short hot water"` row with a past start does. Spec mutant `M7_future_start_disabled` (`< 0.0:` -> `< -1e9:`), `python3 tools/audit/seat/mutant_run.py --spec m7.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`: `SURVIVED NULL`, `KILLED M7_future_start_disabled`; at the head `ALL 188 FEATURE CHECKS (PLAN SEAM) PASSED`, with the disjunct disabled `1 of 188 FEATURE CHECKS (PLAN SEAM) FAILED` (the m3/m8 check, the new row reading `space`). Under `bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/mutant_run.py --spec m7.json --cmd ...`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, `KILLED M7_future_start_disabled` under each.
2. The rule C line revert the verdict named at `coordinator.py:6185` (6190 at this head, after this delta's main merge) is measured at both heads: at 9a417e05fb's tree plus this delta's tests, `PROOF custom_components/heatpump_optimizer/coordinator.py:6185 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`; at this head, `PROOF custom_components/heatpump_optimizer/coordinator.py:6190 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the `#3529: the coordinator hands a scheduled solve the observed charge` check reads `False` for `charge observed`).

3. Found while pinning: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `MUTATION TABLE INCONCLUSIVE` with `baseline tests/features.py: rc=1 failed=5`. The scoped gate selects that script (`tests/closure.py select`: `MODE: SCOPED -- 37 script(s) run`, `tests/features.py` among them), so `tests / fast` would read it red at 9a417e05fb. The four named failures and the crash were this diff's new key or its new `_share` read meeting a test that predates it; each repair is a test edit:
   - the age census (`_r10st_same`) names `heat_pump_duty_entity` `fails safe`: its on-change bound equals its 30-min polling one (`const.py` `INPUT_MAX_AGE_MINUTES`), and a stale role reads as no duty, under which a kept leg holds to its age (the `unread holds` row of `#3529 m2/m5/s4`); this cleared the declared-equal check and the D14-s3-02 staleness check;
   - the commandable-slot census (`_P6_READ_ONLY`) names it a reading: its picker offers `select`/`input_select`, and `pump_signals.read_duty` only reads it; this cleared the classification check and the census's own refusal check;
   - the R10-PROD-RESIDUE-PINS and duty-split-planner-price fixtures hand `_share` the `hass` and `params` `ArbiterInputs` carries (each crashed the script with `AttributeError` on `inp.hass`, then `inp.params`); `dhw_enabled=False` there reads no duty, the base's input to `served_leg`;
   - the what-if source pin reads `_solve_record`'s `solve_fields` call with its observed-duty argument (it pinned the base text; the script reached it only once the two crashes were repaired, `1 of 6462 FEATURE CHECKS FAILED` before this edit); it also fails on the `coordinator.py:6185` line revert.
   `env PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6462 FEATURE CHECKS PASSED` rc=0 at this head; at 9a417e05fb it stopped with a traceback after the census failures above.

## What changed

- `pump_mode.served_duty` and `_DUTY_WORDS`: the role's vocabulary, folded by the module's own `_fold` beside the mode aliases (note r3): `dhw`, `space`, `defrost`, `idle`, `None` for any other word.
- `pump_signals.read_duty`: reads the role through `InputReader.read_state` (unknown word lands in input health as `unknown_value`; stale or unmapped reads `(None, None)`); `PumpSignals.duty`, `duty_since` (the state's `last_changed`); `as_dict` shows both only when a reading exists, so diagnostics of installs without the role are byte-identical.
- `pump_signals.observed_duty`: the one gate, `None` where `dhw_enabled` is False (revise 1) or nothing was read.
- Consumer 1, `pump_signals.with_dhw_under_way`: an observed `dhw`/`space`/`idle` decides the charge flag alone; `defrost` or no reading keeps today's inference (note s3). The coordinator hands it to `duty_switch.solve_fields`.
- Consumer 2, `duty_switch._kept_leg` through `_current_leg`: where no single duty is written (record empty or Heating + DHW), the observed `space`/`dhw` is the current leg from its observed start, with no mode before it (note s2: heating keeps 0); keep/need arithmetic unchanged. A start ahead of now is no observation.
- Observed-leg bound (revise 2, note s4): a leg kept from the role (`_Record.leg_observed`) ends at once when the role reads the other duty or idle; a defrost or no reading leaves it to the age rule, which still runs from the observed start. A leg the integration wrote for its plan keeps today's rule (m5).
- Origin mark (note s1): only a `_kept_leg` that returned something other than `wanted` from the observation marks the record (`observed_keep`, keyed by the pass time); `note_mode_write` reads it only for a write in that same pass of that duty, starts the leg at the observed start with no previous mode, and passes `opens=False` so `DutySwitchLearner.mode_write` opens no episode (note r2).
- `pump_arbiter._share` reads the role itself each pass through its `_reader`, gated on `params.dhw_enabled`.
- Wiring: `CONF_HEAT_PUMP_DUTY_ENTITY` and its 30-min horizon in `const.py`, the `entities_pump` picker (`sensor`/`select`/`input_select`), label and description in `strings.json` and the three translations, the card's input-health label in three languages, `docs/configuration.md`'s telemetry table, `payload.HeatPumpSignals`.
- `_leased` (note r1): unchanged; it counts the integration's own DHW-only write from the pass that writes it.

## Brief carries

- Carry 0: the brief's `Carry 0:` line is empty, so nothing was carried into this group; nothing built for it.

## Alternatives, and why each lost

- The design's data flow carries the duty on a new `ArbiterInputs` field filled by the coordinator. Built that way first; it added a coordinator-class line (`max_class_loc` and `class_excess_loc` +1) and a field. The arbiter already reads flag entities through its own `_reader` (`_lit`), so it reads the role the same way: one fewer seam, coordinator class flat, and a reading fresh at every one-minute pass. Departure raised here for the reviewer.
- The design's fourth tuple element for the origin: existing tests and the ledger unpack `rec.leg` as a 3-tuple (`features_plan.py`, `features_actuation.py`); a separate `leg_observed` field set at the one assignment site keeps every reader unchanged.
- The arbiter carrying the origin to `_report_write` (note s1's wording): the mark lives in duty_switch's own record and is keyed by the pass time, so no signature in the arbiter's write path changes and a mark from another pass is never read (tested).
- B (restart hold), C (baseline leg counted as hot water), `both` from the kept leg, bounding every DHW leg, keeping on a DHW-absent install, inferring from power or supply temperature: lost for the reasons in the design's section 4.

## D12 combination matrix

Rows from the approved design's section 5, each tested in `tests/features_plan.py` under the R11-OUTSIDE-RUNS-RESIDUE span's `#3529` checks:

| row | role / hot water | select | result at the head | check |
|---|---|---|---|---|
| m0 null | unmapped | any | heating passes at 11:54:13Z as at the base | `#3529 m0/m4 null control`, `the arbiter's share ... unmapped` |
| m1a | `hot_water` from 11:51:45Z | Heating, Heating + DHW | 11:54:13Z keeps `dhw`, Heating + DHW stays (no write); Heating at 11:55:13Z | `#3529 m1a` |
| m1b | same | with DHW only | 11:54:13Z writes DHW only, leg from 11:51:45Z; Heating at 11:55:13Z, not 12:01:45Z | `#3529 m1b` |
| m2 | `hot_water` then `defrost` | DHW only | kept leg holds; charge flag keeps today's inference (s3) | `#3529 m2/m5/s4`, `consumer 1` |
| m3 | `heating` | Heating + DHW, step wants `dhw` | 15-min hot-water step entered; an 8-min rest keeps heating (need rule) | `#3529 m3/m8` |
| m4 | idle / unknown / stale | any | no keep; flag False for idle; unknown and stale read as unmapped | `m0/m4`, `the role reads hot_water ...` |
| m5 | mapped, any | integration's own single leg | today's rule; observation neither keeps nor releases; s1 sub-row: planned DHW step under an observed charge is the plan's leg, unmarked | `m2/m5/s4`, `m5/s1`, `a written Heating leg ...` |
| m6 | mapped | no mode select | `_mode_for` writes nothing (unchanged code path); flag only | flag rows of `consumer 1` |
| m7 | mapped | cooling | `_mode_for` returns `None` before reading the duty (unchanged); flag only | not separately driven: `_mode_for`'s cooling return precedes the duty |
| m8 | `hot_water`, `dhw_min` 0 | any | nothing kept | `m3/m8` |
| m9 | `hot_water`, `dhw_enabled` False | any | gate hands `None`: arbiter, solve flag, coordinator identical to m0 | `the role reads ... m9`, `the arbiter's share ... m9`, `the coordinator hands ... m9` |

Not reached: buffer, secondary heat, mixing valve, emitters, zones, cooling circuit read neither the kept leg nor the flag. `tools/audit/enumerate.py d12-cells` derives the role's two levels from `config_flow.py` (`level CONF_HEAT_PUMP_DUTY_ENTITY=absent|present`).

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff <base>...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`, each line the vacuous probe's rule C named:

- `PROOF custom_components/heatpump_optimizer/duty_switch.py:616 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (served_leg drops the observation: m1a/m1b and the arbiter-share check read `space` at 11:54:13Z)
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:599 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:320 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the learner opens an episode mid-charge: note r2 check)
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:541 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_switch.py:714 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the solve's charge flag ignores the observation)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:6184 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the coordinator hands no observation to the scheduled solve; re-run at this head, where the two main merges moved the line from 6190 to 6184)

- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:169 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (the arbiter cannot read the role)

Each of the seven reads green on the head and on an inert edit, and red with the line reverted to its base text. `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`.

## Null control

- Unmapped role: every path is the base's. `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` moved only `config_flow` (3 leaves: the new picker's schema and seed), re-recorded with `--record --only config_flow`; the other 55 scenarios, every `coord_*` and solver fixture among them, byte-identical to origin/main. Claimed in `tests/golden/claimed_drift.txt` as `config_flow` with its direction (3 leaves ADDED, present on one side only), as the `no_cooling_circuit` and `plant_room` options were; `claims-for:` stays 10.2.6, the live `VERSION`.
- m0 and m9 rows above assert the base's `space` at 11:54:13Z and the base's charge flag.
- Each `#3529` check's own control row is named in its message (an unmapped role, a reading from another pass, a planned step).

## Finder's harness at both ends

`dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json`, run at the merge base from `git archive d3121653ff` (#4205, unmerged then) and at the head in the tree (#4205 merged since; same files), harness sha1 9fbb072adc547d8fcb671cbce9fb87a7550cc9a0, fixture sha1 157920d1909fa63b43c490d36526a117d959955f. It reads recordings only, so it prints the same at both ends (note r4): `2026-12-07 12:51  running heating  3.0  30.2  48.9  never`. The fixed-end figure is the companion applying the tree's own rule to the replay's inputs, the m1a/m1b checks: at the base `served_leg` returns `space` at 11:54:13Z (the cut; `#3529 m0/m4 null control`); at the head `dhw` at 11:54:13Z on both select shapes and Heating at the first pass at or after 11:54:45Z (11:55:13Z).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 188 FEATURE CHECKS (PLAN SEAM) PASSED` at this head (the new row joins an existing check's dict, so the count is round 2's).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 462 checks PASSED`, the 40-word comment ratchet among them.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2933 ENTITY CHECKS PASSED` (the `state_age` P2 registry gains the `pump_signals.py::read_duty` disposition: the role's `last_changed` is when its value changed, which `state_stamp` does not answer).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 770 checks PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` after the raise above.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `config_flow` CLAIMED (3 leaves); `tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s)`, `NO STALE FIXTURE`.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/audit/enumerate.py d12-cells | wc -l`: 207 at the merge base, 209 at the head (`level CONF_HEAT_PUMP_DUTY_ENTITY=absent`, `=present`).
- `vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body <this body>` (from `proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` at this head (null control: with the coordinator line still cited at 6185 it printed `C 1`, `coordinator.py:6190`).
- Scoped gate, `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED`; locally green: features_plan, features_actuation, features_inputs, features_surface, features_model, config_flow_steps, entities, structure, typing_ruler, doc_claims, card.mjs, card_drift.mjs, frontend, debug_collect, validate, md_tables.mjs, arch_score_head, harness_headers, edge, finite_boundary, deployment_shape, env_drift, plan_view, block_duty, cycle_lane; `guard_pins` red here at the base too (Friction).

## Unpinned sites

None at this head. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 17 pinned, 0 left unpinned` (rc 0), each with its killing driver, committed under `tests/mutation_ledger/killed_by/`:

- `custom_components/heatpump_optimizer/duty_switch.py:616 RETURN_DEL -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:634 GUARD_OFF -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:642 RETURN_DEL -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:659 BOOLOP -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:659 GUARD_OFF -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:660 BOOLOP -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:661 RETURN_DEL -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:662 CMP_BOUND -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:662 GUARD_OFF -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/duty_switch.py:664 RETURN_DEL -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/pump_mode.py:274 RETURN_DEL -- killed by tests/structure.py`
- `custom_components/heatpump_optimizer/pump_signals.py:392 GUARD_OFF -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/pump_signals.py:406 BOOLOP -- killed by tests/typing_ruler.py`
- `custom_components/heatpump_optimizer/pump_signals.py:406 RETURN_DEL -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/pump_signals.py:416 BOOLOP -- killed by tests/features_plan.py`
- `custom_components/heatpump_optimizer/pump_signals.py:416 GUARD_OFF -- killed by tests/block_duty.py`
- `custom_components/heatpump_optimizer/pump_signals.py:419 RETURN_DEL -- killed by tests/typing_ruler.py`

## Raise justification

`module_excess_loc` 21578 -> 21583 (+5 over origin/main e6591256e9; the ledger driver merged main's value with this branch's recorded +5, and `tests/structure.py` measures 21583 at this head), recorded by `python3 tests/structure.py --record --allow-regression=...` in the branch's first commit, reason in its message. The 5 lines land in modules already past `MODULE_LOC_LIMIT` (2000), per `git diff --numstat $(git merge-base origin/main HEAD)`: `const.py` +2 (the key, its horizon), `config_flow.py` +2 (the import, the picker), `pump_arbiter.py` +1 (the `_share` call's role read).

Payments tried: (1) the added prose in `const.py`, `config_flow.py` and `pump_arbiter.py` cut to inline comments (-5, taken); (2) the coordinator's `ArbiterInputs` field replaced by the arbiter's own per-pass read (-3, taken; coordinator class flat, `max_class_loc`/`class_excess_loc` unchanged); (3) dead code in the modules: an AST scan of every top-level name in `const.py`, `pump_arbiter.py`, `payload.py`, `config_flow.py` against `git grep -w` over the tracked tree found none used only at its definition (1035 names); not available; (4) moving the role's wiring to a small new module: the key belongs in `const.py` (shared by four modules), the picker in `config_flow.py`'s field table, and the arbiter's read beside its other reads; moving any of them is a mechanical split the ratchet forbids.
Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`).
Raised under mandate 6893738184 (scope all, 2026-11-15T11:38Z until 2026-12-15T12:00Z).

## Red checks

Reds at the previous head `cae10994d559d79d11dffd9613bb206a30b2656d` among `merge_train.py owed-reds`:

- `tests / fast (3.14, 2/4)` (check 149801873669): `FAILED python3 tests/case_select.py run tests/entities.py --sample`. Verdict/4223 `6c4209b5` names the cause, frozen-growth: the PR's own three-dot diff netted +1 line in `tests/features.py` (15 added, 14 removed), which puts the file over the freeze manifest, read by `tests/entities.py`'s freeze check. Fixed in `f2899beac7` (the hunk now nets `14 14`; `tests/features_frozen_budgets.json` untouched, no check moved). At this head `PYTHONPATH=tests/hastub python3 tests/entities.py` reads `ALL 3073 ENTITY CHECKS PASSED` rc 0, and that run includes the freeze check and its three null controls. Cheaper detector: `tests/entities.py` at the merged head, the check CI ran. The previous body records a pass at `bd3d6ac238` but none at the merge `cae10994`. Recorded finding, nothing built: this seat ran it at each merged head before handoff.
- `gate` (check 149840184976): its step prints `FAIL tests / fast (3.14, 2/4): failure (this run)` and `budget-raise-gate / budget-raise-gate: failure (this run)`. It is the aggregate of the two items around it, with no cause of its own.
- `budget-raise-gate / budget-raise-gate` (checks 149801379450, 149801361610): red by design while `tests/structure_budgets.json` carries the `module_excess_loc` raise under `## Raise justification`, until an approving review at the head. Cheaper detector: none, because the gate is the approval step itself.

Outside the owed set, for the reviewer only: `tests / replay` (check 149801873698), `tests / nightly-status` (check 149801379648).

Reds at the head before that, `8d9c0cb2600bcdaba88037cbc1ca95cc83e439e3` among `merge_train.py owed-reds`, read from ciproxy/4223-8d9c0cb2 (RESULT.md commit `8592fe36c1`, `VERDICT: FAIL`, `failed scripts in run.sh: tests/entities.py, node tests/card.mjs, tests/harness_headers.py`):

- `tests / fast (3.14)` (shards 2/4, 3/4, 4/4: checks 149589641630, 149589641550, 149589641517): the three scripts above, one cause. The bot's `ci: merge main` brought #4192's da, fi and nb translation files, which lack this branch's `heat_pump_duty_entity` key. Fixed in `bd3d6ac238`, which adds the key to all three.
  - `tests/entities.py`: `da/fi/nb.json has exactly strings.json's keys` and the six `every flow field has a label/description where the frontend looks` rows. At this head it reads `ALL 3073 ENTITY CHECKS PASSED`. The `FAIL a3:orjson [... orjson rejects non-finite floats]` line ciproxy printed is a negative control's own output inside a passing check: it prints identically at this head, where the script passes, and at origin/main `faedc1c7cf`. Not a failure, nothing changed.
  - `node tests/card.mjs`: `every card language is key-for-key with en and keeps en's placeholders` and its null-control row. At this head it reads `ALL CARD CHECKS PASSED`. With the card file restored to `8d9c0cb2`, those two rows fail, along with `UX-HEALTH A` for fi, nb and da.
  - `tests/harness_headers.py`: at `8d9c0cb2`, `dev/audit/rounds/round4/D6/claims.py` printed claims_true 122 / claims_false 1 against header 123 / 0 and left claims.json and claims.md modified. The claim that flipped is C112, `every translation file carries exactly the keys strings.json declares`, with `missing={'da': 2, ..., 'fi': 2, 'nb': 2, ...}`, which is the same missing key. At this head it reads `ALL 112 HARNESS HEADER CHECKS PASSED` with a clean `git status`. At origin/main `faedc1c7cf` it also passes, so this red was this PR's, not main's, and the translation fix repairs it. The doc and the claim are unchanged.
  - Cheaper detector: `tests/entities.py`'s key-parity check, run at the merged tree. The merge was the bot's, after this branch's last fixer run, and no seat runs the gate on a bot merge before CI. Recorded finding, nothing built: CI is the detector for a bot merge, and ciproxy read it within the round.
- `tests / coverage-ratchet`: red at 9a417e05fb, `COVERAGE RATCHET BREACHED` on `room_history.py`, `slab_seed.py`, `comfort_floor.py` and `room_record.py` (job 149106487033); green at the merge base 6ece58f66e (check 149058179865). This diff touches none of the four. `tests/features.py` exercises all four only past its line 95182 (lines 101064-105998), and at 9a417e05fb it died with a traceback at that line (`R10-PROD-RESIDUE-PINS`, `AttributeError` on `inp.hass`), so the coverage that run reported stopped there. The `fast` repair above removes the cause. Cheaper detector: the same as `fast`'s, none further. Green since: 10cce3c1f5's run reads success (check 149403411932).
- `budget-raise-gate / budget-raise-gate` (check 149575163124): red by design while `tests/structure_budgets.json` carries the `module_excess_loc` raise under `## Raise justification`, until an approving review at the head. Cheaper detector: none, because the gate is the approval step itself.
- `tests / closures`, `tests / coverage`, `tests / mutation`: did not complete at `8d9c0cb2` (conclusion null). Nothing to answer at that head; CI re-runs them at this one.
- `pr-contract / pr-contract`: this body is re-pushed through `body_push.sh` and passes `prepr.sh`'s body check at this head.

Outside the owed set, for the reviewer only: `tests / nightly-status` (check 149575162499).

## Forward-carry

- The contributor's mode-select history before 11:42:17Z decides one thing: a mode other than Heating + DHW there means the restart's baseline write itself changed the duty, a separate D16 write-without-target defect (option B); Heating + DHW means this PR is the whole fix. Lands in `dev/programme/rosters/wave-r11-groups.json` (this group's brief), pending the orchestrator's outside-answer ruling; #3529 is a pull request live groups cover, and R11-OUTSIDE-RUNS-RESIDUE, where this item came from, is done. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT
- D12 gap outside this scope: on an install with `dhw_enabled` False whose pump charges hot water itself, the integration's Heating write may still cut that charge; m9 keeps today's behaviour. Lands in `dev/programme/rosters/wave-r11-groups.json` (this group's brief), pending the orchestrator's outside-answer ruling; #3529 is a pull request live groups cover, and R11-OUTSIDE-RUNS-RESIDUE, where this item came from, is done. Carry: R11-OUTSIDE-DHW-RESTART-HEATING-CUT
- `duty_switch.note_mode_write` and `_kept_leg` are shared with the approach learner: whichever merges second makes an entry into a duty observed under way open no approach episode, pinned by a test, and rebases on `_current_leg` (note r2). Lands in `dev/programme/rosters/wave-r11-groups.json` (that group's brief). Carry: R11-OUTSIDE-DHW-APPROACH-LEARNER

## Friction

- guard_pins: unenforced: `tests/guard_pins.py` raises `KeyError: 'Buffer tank: 35 L'` in `_topology_pins` at origin/main 44bcd60824 as at this head, in this environment; not caused by this diff. Carry: dismissed: red at the base, outside this diff's reach

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none






