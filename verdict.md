Fix review: blocked 00a1fbe7fdb88571458b5b8e23247a99d4a99219 ci-red: required gate red at this head from the inherited tests / closures UNDER-SCOPED (tests/entities.py reads tools/audit/seat/verify_eight.py), repaired on main by #4230; the code, tests and mutation proof pass review, so a main merge that greens the head is a merge on its delta

bus-nonce: b7ccc377a7add9277e8de1db314ce229

Round 1 (first round, review scope full; packet `## Review scope: full`).

## Block

`merge_train.py classify 00a1fbe7 --pr 4231` exits 1: `RED 00a1fbe7fdb88571458b5b8e23247a99d4a99219 pending: none red: gate`. A head still red takes no merge verdict (C8), so this is not `merge`. The red is not this diff's: `tests / closures` printed `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`, a closure the diff does not touch, and main repaired it with #4230 (41b8feb2ae) after this head's merge base 3fe682eb. Every code, test and harness step below passed; nothing in the diff needs to change. Clearing it: merge current origin/main into the branch (`git merge-tree` is clean); a re-review is then only that merge's delta (`review_carry.py`).

## Findings

- Note: root-cause-unanswered: `tests / closures` and `gate` concluded failure at this head while the body's `## Red checks` reads `none`. The red is `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py` (job 149596879265), a closure this diff does not touch, inherited from main at the merge base 3fe682eb and repaired on main by #4230 (41b8feb2ae, after this head's merge base); `tests / closures-autofix` printed `AUTOFIX: skip-merge-failed`. By `ci-autofix.md` an UNDER-SCOPED red is answered by naming it, which the body does not. The missing answer is paperwork (C5); the red itself is the `## Block` above. Carry: dismissed: inherited main closure defect already repaired on main by #4230; the train re-proves the head on current main.

## Evidence

- Step 1, mutation proof (my own driver, `ev/mutant_driver.py`, cmd `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, one copy per mutant): at the head NULL SURVIVED and all 13 named mutants KILLED (139_CMP, 148_CMP, 157_CMP_lo, 157_CMP_hi, 167_CMP_lo, 167_CMP_top, 169_CMP, 169_GUARD, 215_GUARD, 246_CMP_lo, 246_CMP_hi, 255_CMP_lo, 255_CMP_top), `ev/mutants_head.txt`. Each failing check is a `comfort band edge:` probe whose name states the rule the mutant moves (e.g. 148_CMP fails `weekend day starting at its end refused`, 167_CMP_top fails `weekend night below a minimum at the selector top refused`), so each kill is for the reason the fix states. With the base's `tests/config_flow_steps.py` (3fe682eb) on the same tree: 11 SURVIVED and 215_GUARD, 255_CMP_lo KILLED, `ev/mutants_base_tests.txt`, matching the body's base table exactly; no pinned test passes with the new checks reverted except those two, which the body discloses.
- Extra mutants beyond the 13: X215_CMP (`night >= day`) killed at head; X226_CMP killed at both; X256_CMP (`night >= maximum`) survives `config_flow_steps.py` at both ends but is already pinned at the base to `tests/entities.py` (`violations.CMP_BOUND.22253aaf.json`), not in this PR's scope.
- Null control: unmutated head `config_flow_steps.py` rc=0, `ALL 794 checks PASSED`, 15 `comfort band edge:` checks ok (`ev/null_control_head.txt`).
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Figures re-derived under the body's rule: `mutation_table.py --list` UNPINNED comfort_band.py lines at a5dbe3d3: CMP_BOUND 11, GUARD_OFF 2 (13); at the head 0 across all 7 kinds (CLAMP_DROP, GUARD_OFF, RAISE_DEL, RETURN_DEL, BOOLOP, CONST, CMP_BOUND). `--pin-killed --base origin/main`: `538 unpinned site(s) of 9138 candidate sites, 551 at the ratchet base`, `0 new unpinned site(s)`. `--routing` rc=0, `0 gap unowned, 0 gap past due`.
- Step 4/5: the diff touches no golden, claim file, `closures.json`, budget, `VERSION`, manifest or notes heading.
- Step 6/D12: tests-only diff (`tests/config_flow_steps.py`, 9 ledger rows, a delivery row); no `custom_components/` or `www/` change, so no D12 axis reached; one-seam class (the module's unpinned inventory, enumerated by `--list`).
- Step 13: `git merge-tree --write-tree origin/main 00a1fbe7` rc=0 (tree 73c414bd), no conflict.
- Step 14: ledger rows are earned — removing the new checks (base tests) leaves 11 of the 13 surviving.
- Roles diff merge-base...origin/main under `dev/governance/roles/`: empty.
- CI: `merge_train.py classify` polled at >=60 s intervals; last line in `ev/classify.log`. Heavy runs cited, not re-run.
- Finder's harness: none named (mutation-debt group; the harness is the inventory plus the mutant runs above).
