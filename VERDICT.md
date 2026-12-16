Fix review: merge 40eb3de48c7a767ae3e8344c9848829a5c6f4852

bus-nonce: 29cf381f40752f02b1c70e8e25468606
pending-ci: gate

Round: second verdict on #4153, a delta review over the reviewed head 0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403 (packet `## Review scope: delta`). `review_carry.py 0f48fb0c 40eb3de4` printed `FRESH-REVIEW`, because the PR's own diff changed: #4152 was folded in and commit 153c4c855c ported two pins.

## Evidence

- RESULT head: measured 40eb3de48c7a767ae3e8344c9848829a5c6f4852, the PR's live head (REST `pulls/4153` `.head.sha`), in a detached worktree; `ev/HEAD.txt`. Its merge base with origin/main is 44bcd60824, origin/main's tip.
- RESULT own-diff delta: I compared the three-dot diffs at both heads. Four paths are new: `tests/features_surface.py` (the R11-MUTPIN-repairs section), the `repairs.py` BOOLOP e2b4d39d `killed_by` row, `tests/closures.json` (+ `tests/hastub/homeassistant/components/repairs.py`, which the new section imports) and `dev/programme/delivery/4152.md`. One shared path changed: `tests/guard_pins.py` (153c4c855c). The production diff is unchanged: one line in coordinator.py, `_contract_comparison`, which the previous verdict judged behaviour-identical. The delta is all tests and records, so step 12 does not widen the review.
- RESULT mutation proof (step 1, delta), using `mutant_run.py --spec` at the head:
  - `ev/spec_repairs.json` (`if entity_id and value is not None:` becomes `or`), run with `tests/features_surface.py`, gives `SURVIVED NULL` and `KILLED repairs_BOOLOP_e2b4d39d` (`ev/mutants_repairs.txt`). Applied by hand, the mutant fails exactly the pin `a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow`, on `TypeError: float() argument ... 'NoneType'` for both no-value notices, which is the failure the fix states. `1 of 616 FEATURE CHECKS (surface) FAILED`; `ev/repairs_mutant_reason.txt`.
  - `ev/spec_guard_pins.json`, run with `tests/guard_pins.py`, gives `SURVIVED NULL` and KILLED for all three mutants (`ev/mutants_guard_pins.txt`):
    - `_file_lead_predictions` 8a040c32 CMP_BOUND, first `<` to `<=`;
    - the same line, second `<` to `<=`;
    - topology.py:924 `if valve:` GUARD_OFF, the pin re-keyed to `System water: 35 L`.
  - The two ported pins still kill across main's semantic moves.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, `ALL 601 GUARD PIN CHECKS PASSED`. The same command over `tests/features_surface.py` printed `red on none`, `ALL 616 FEATURE CHECKS (surface) PASSED`. Files: `ev/kernels_guard_pins.txt`, `ev/kernels_features_surface.txt`. The body's 601 re-derives.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)` at the head over base 44bcd60824 (`ev/vacuous_probe.txt`).
- RESULT body figure: repairs.py unpinned sites at the head, from `mutation_table.py --list <K> | grep repairs.py | grep -c UNPINNED` over the seven operators, read `0 0 0 0 0 0 0` (`ev/repairs_unpinned.txt`). That matches the body's `base 1 -> head 0`. `grep -c heatpump_optimizer/repairs.py tests/mutation_survivors.json` reads 1, as the body states.
- RESULT merge: `git merge-tree --write-tree origin/main 40eb3de4` gives rc 0, no conflict; `ev/merge_tree.txt`.
- RESULT steps 4/5/14: the three-dot diff at the head does not touch `VERSION`, the manifest, `RELEASE_NOTES.md`, `tests/golden/`, `tests/structure_budgets.json` or `tests/closure.py`. The `VERSION` and `RELEASE_NOTES.md` lines in the two-dot delta are main's v10.2.5 stamp, carried in by the merge. The one `closures.json` line is earned by the new import of the repairs stub. The ledger row is earned by the kill above.
- RESULT D12 (owner order): the delta adds no `custom_components/` or `www/` line, so no axis is reached. The body's repairs matrix reads n/a on that ground, and the coordinator matrix from the previous verdict stands because the production diff is unchanged.
- RESULT previous verdict's findings: its one Note, a paperwork figure (ledger row count 29 + 7 against 34 killed_by files), is still in the body unchanged (`29 killed_by + 12 survivor_triage rows added, 7 drained`). It was dismissed then as paperwork and stays so. Carry: dismissed: evidence, not a finding
- RESULT CI: `merge_train.py classify 40eb3de4... --pr 4153` was polled every ~90 s from 23:58 to 00:29 UTC. Every run printed `WAIT 40eb3de48c7a767ae3e8344c9848829a5c6f4852 pending: gate red: none`, so the head is not yet GREEN, and the line `pending-ci: gate` above is for the relay. At 00:29 UTC, `tests / fast (3.14, 2/4, 3/4)`, `tests / closures`, `tests / coverage`, `tests / replay`, `tests / mutation` and `governance / instrument-self-tests` were in progress, and no check was red. The owed-reds set is `tests / mutation`, `tests / typing`, `validate / validate-hacs`. Log: `ev/classify.log`.

## Notes

- Note: figure: the body's coordinator ledger count (29 + 7 drained killed_by rows) still does not re-derive against the killed_by files the three-dot diff adds. It is unchanged from the previous verdict, and no code or test depends on it. Carry: dismissed: paperwork figure, no code or test consequence
