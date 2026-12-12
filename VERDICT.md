Fix review: blocked 751b441b8fb8fc353c0f822e2b55f35096576b9c mutant-survives: two production lines the diff adds survive a one-token mutant under the named killing check tests/features_model.py: switch.py HybridSourceSwitch.is_on reading manual instead of enabled, and coordinator.py _freeze_facts passing cooling=False; each changes behaviour (switch state shown; TANK_DRAW and space freeze rows in cooling)

bus-nonce: 40eafa10ff1509b890beff6e67677c05

Round: first review of this PR.

## Block

1. `custom_components/heatpump_optimizer/switch.py`, `HybridSourceSwitch.is_on`: mutant `return hybrid_source.flags_of(self.coordinator).manual` survives `tests/features_model.py` (ev/mutants_2.txt, rerun ev/mutants_3.txt). The check "each hybrid switch writes its own flag ... and reads it back" reads the source switch only at flag states where `enabled == manual` ((F,F) after turn_off, (T,T) after turn_on), so it cannot tell the two flags apart. The converse (manual switch reading `enabled`) is killed, as the body's switch-manual-read says. Repair: read both switches' `is_on` at a state where the flags differ (e.g. after the last step, (T,F)).
2. `custom_components/heatpump_optimizer/coordinator.py` `_freeze_facts`: mutant `cooling=False` in place of `cooling=bool(signals.mode.cooling)` survives. The body's D12 row "climate: cooling" is cited to the availability and facts checks, which call `freeze_fields`/`availability_reason` directly; no check drives cooling through a real coordinator. The wiring decides the rows: ev/cooling_probe.txt shows an unmapped owner install yields `hybrid_owns_dhw` False in cooling and True without (TANK_DRAW refused), and a mapped, unread install yields `hybrid_source` False in cooling and True without (every space kind frozen). Repair: a coordinator check with cooling mode on (e.g. the existing `_hy_ask` rows with the pump signals' mode cooling) asserting no hybrid row.

Not `mutation-vacuous`: every line the body names, deleted, is killed (below); these are operand mutants on added lines whose claimed checks do not pin them.

## Findings

- Note: metric-paid-undisclosed: the class/module span budgets (`max_class_loc`, `class_excess_loc`, `module_excess_loc`) are paid by condensing two history comments in `coordinator.py` (capacity-tariff free-kW branch; the what-if's mode block), 16 lines; the body names only "a blank line too many". Restoring the two comments at the head reads `FAIL max_class_loc 7574 > 7558 (+16)`, i.e. 7574 against the base's 7568 too (ev/structure_comments_restored.txt). The condensed comments keep each rationale and drop version history, so I judge the payment sound; the body should name it. Carry: dismissed: paperwork on a sound payment; the span metrics count comment lines by design (tests/structure.py), so this is no instrument defect
- Residual: equivalent mutants at this part: `availability_reason` checking stale after unknown, `freeze_fields` passing `stale=False`, and `restore_session` adopting with the mode unconfigured each survive, but every `InputReading` with `stale` has `problem` set and so `ok` False (inputs.py), making stale and unknown the same `_UNMODELLED` outcome, and an unconfigured adopt is read by nothing. They stop being equivalent when P3B consumes the reason string. Carry: R11-OUTSIDE-HYBRID-SOURCE-P3

## Evidence

- Head measured: 751b441b8fb8fc353c0f822e2b55f35096576b9c (ev/HEAD.txt); body names this head; merge base dc0facbae733e874449a7733d8f349964c8c68a0.
- `git merge-tree --write-tree origin/main 751b441b8fb8fc353c0f822e2b55f35096576b9c`: rc=0, no conflict (ev/merge-tree.txt).
- VERSION, manifest, RELEASE_NOTES.md, both claim files: untouched in the three-dot diff.
- Role files: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- `tests/features_model.py` at head: rc=0, 12 s (ev/features_model_head.txt). Kernels: `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none` (ev/kernels_features_model.txt).
- My mutants, killed: restore-adopt, set-no-wait (the restore-race check), unmodelled-manual-only, unmodelled-unknown-out, cooling-before-manual, row-no-roomair, row-no-occupancy, row-no-spaceheat, row-no-metered, storecharge-row-del, storecharge-wrong-kind, manual-default-true, owns-dhw-no-config, payload-swap, changed-bool-cast, coord-refresh-inverted, store-manual-field-del (by tests/finite_boundary.py). Survived: switch-is-on-manual, facts-cooling-false (blocks), stale-after-unknown, reading-stale-ignored, restore-unconfigured (equivalent at this part). Driver: hand script, the builder is this reviewer (ev/mutants_*.txt).
- Restore race: `spawn_restore_session` opens the gate in the task's done callback, after the hybrid adopt, so `set_hybrid_source`'s `session_restored` wait orders the toggle after the restore; the race check kills set-no-wait.
- `python3 tests/structure.py` at head: STRUCTURE RATCHET PASSED; budgets only moved down.
- D12 matrix: rows present for flags, store, availability, cooling (unit level only, see Block 2), indoor key, DHW owner, unusable key, CEILING/DELIVERED_RATIO, languages; P3B/P3C rows carried to the group's split.
- CI: classify WAIT at last read (ev/classify_tail.txt); check-runs at read had no red (ev/check_runs.txt). Not waited to completion, the block being on tests.
- Finder's harness: none named for this part (feature request); `r11_outside_hybrid_source.py` measures part 2's priced arm, flat here by the body's account; not re-run.
