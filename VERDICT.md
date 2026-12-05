Fix review: blocked 0ba97e6861286fc2e341cd9642c88ce729d9fc0a class-open: axis d12 unenumerated (e.g. dhw_probe_non_combi: a separate hot-water tank with its probe mapped and no buffer probe)

bus-nonce: fbad6c217f000297920a4f99f5949864

## Block

- The diff routes the hot-water reading into `tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer, ...)[1]`, so the DHW axis is reached, but the D12 matrix in `tests/features.py` enumerates the hot-water probe only on combi rows (`combi_dhw_probe`, `combi_buffer_probe`). It has no non-combi row with a hot-water probe mapped and no buffer probe, which is the common separate-DHW-tank install.
- Mutant `combi_true`: `tank_levels(ctx._thermal_params.combi_tank_active, dhw` becomes `tank_levels(True, dhw` in `custom_components/heatpump_optimizer/coordinator.py:5162`. It **survives** the killing block (`ALL 8 FEATURES BLOCK PASSED`, ev/mutants.txt). On that row it changes behaviour: the reviewer-built probe `ev/dhw_noncombi_probe.py` (non-combi, `dhw_temp_entity` 60 degC, no buffer probe, wood 75/55, outlet 50) prints `combi_active=False hp_tank_temp=None ... wood_energy_kwh=None` at head and `hp_tank_temp=60.0 ... wood_energy_kwh=1.74` under the mutant. The hot-water probe is fed in as the buffer level and a wood energy gets published from it.
- The production code at head is correct on that row. What is missing is a tested row. To clear: add a matrix row such as `("dhw_probe_non_combi", dict(dhw_probe=47.0), [None] * 2, False, False)` (plus a two-tank twin with the seed) and show it kills `combi_true`.

## Evidence

- RESULT classify: `GREEN 0ba97e6861286fc2e341cd9642c88ce729d9fc0a pending: none red: none` (rc 0, ev/classify.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 0ba97e6861286fc2e341cd9642c88ce729d9fc0a` rc 0, no conflict. Roles drift since merge base: empty.
- RESULT review_carry 5af3fc5e52 -> head: `CARRY`. The body's figures were taken at 5af3fc5e52; between that and the head there is only a clean main merge plus the delivery row. Three-dot diff: 5 files, no VERSION, manifest or notes heading touched, no claim files.
- RESULT killing block at head: `ALL 8 FEATURES BLOCK PASSED`.
- RESULT the body's mutants (re-run by hand at head): revert 2 of 8 failed, combi_off 1 of 8, two_tank_gate_off 1 of 8, two_tank_gate_always 2 of 8, dhw_index 2 of 8. All killed, with the red rows the body names.
- RESULT vacuous_probe: `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT carried harness at head (ev/harness_head.txt) matches the body's head figures exactly: `cycle:unmapped hp_tank_temp=None free_heat_kw=0.000`, `cycle:probe 45.0/0.400/10.44`, detector arms 1.000/10.44, 0.000/None, 1.714/13.34, 2.667/19.14. Base-end figures were not re-taken.
- Not run: the scoped gate and the mutation table (CI's heavy runs are cited, and CI is green). `cloud-setup.sh --kernels` was not run: this block does not turn on a solve float.
- `ev/dhw_noncombi_probe.py` is the reviewer's own instrument, not the finder's.
