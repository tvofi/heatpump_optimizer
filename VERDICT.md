Fix review: merge 4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa

bus-nonce: da7bf3cfb2b493912151e4c1764261c0

Round 1 (first review of #4198; no earlier verdict). Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT head: measured at 4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa, the live head read back from the pulls API before writing this verdict (ev/HEAD.txt).
- RESULT scope: the three-dot diff from merge base 14c9247afee4d13e9444d694b70cf3480c39948b changes description strings only under custom_components/ (buffer_tank_temp_entity at 3 places and valve_outlet_temp_entity at 1, in strings.json, en, sv and de), adds check_wood_mix_probe_text to tests/doc_claims.py, and adds dev/programme/delivery/4198.md. No Python line under custom_components/ changes. VERSION, manifest.json, RELEASE_NOTES.md, tests/golden and tests/features.py are unchanged against the merge base.
- RESULT text against code: coordinator.py tank_levels (line 2569) and its caller (line 5188) pass the plan result only when two_tank_modelled. Without it, hp_tank_temp is the buffer reading via _seed_store, or combi_tank_seed over the buffer and hot-water probes on a combi tank, else None. external_heat.py lines 384-410 then leave wood_energy_kwh None and displacement and free_heat_kw 0. The new descriptions state this correctly in all four catalogues.
- RESULT mutation: line-level revert mutants (each of the 16 changed description lines taken back to its base text, one at a time) give 16 of 16 KILLED by check_wood_mix_probe_text run alone (ev/mutants.txt; driver ev/mut.py and check runner ev/run_check.py, both built by this reviewer). The body's 8 of 8 counts file by key; the line-level count agrees.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT killing check at the head: `ALL 1 wood mix probe text PASSED` (ev/killcheck-head.txt). Under every kernel: `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT D12: the change alters no behaviour. The body's matrix rows (layout, combi, buffer probe, hot-water probe, plan seed, wood gating) are the cells of the existing R11-D12-wood-hp-tank-probe block (tests/features.py lines 2244-2279 at the head), run by CI's tests / fast at this head (green). Null control holds: no solver input, constant or schema changes, so goldens cannot move.
- RESULT merge: `git merge-tree --write-tree origin/main 4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa` exits 0 (tree 8c4a641fdd149f2b6ce497ead3610703497c3287).
- RESULT CI: `GREEN 4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa pending: none red: none` (merge_train.py classify, exit 0, ev/classify-1.txt). tests / nightly-status is red in the packet digest; it is not in the `merge_train.py owed-reds` set (ev/owed-reds.txt), so it is neither answered nor a block.
- RESULT not re-derived: the body's `doc_claims.py ALL 462 PASSED`, `entities.py ALL 2926 PASSED` and the scoped-gate figure `13 script(s) run` are not re-taken here. A local whole doc_claims.py run exceeded a 200 s bound; CI's gate and tests / fast at this head are green and are cited in place of them.

## Findings

- Residual: the killing check pins keywords (the two-tank term plus the wood term, or plus the buffer-tank term), not the outcome clause. Truncating each of the 16 new descriptions at its last colon removes the "without it a fire earns no credit ... unless ... combi tank" clause and all 16 such mutants SURVIVE (ev/mutants.txt, DROP-COMBI rows). The PR's named mutants (full revert) are all killed, so this is not mutation-vacuous. The combi row's behaviour is pinned by R11-D12-wood-hp-tank-probe's D cells. Carry: dismissed: a keyword check over prose cannot pin every clause; the clause sits on the same lines the revert mutants kill, and its behaviour is pinned by the existing matrix.
