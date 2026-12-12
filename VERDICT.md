Fix review: merge 3c93ce3c61a6594f79f002226f33bf55c6341181

bus-nonce: 1f7b5925466ce289b0c6acb1b9734f0d

Round 1, full scope (no reviewed head). Test-only PR: `tests/config_flow_steps.py` (`comfort_band_edges()`), 9 `killed_by` ledger rows, one delivery row. No line under `custom_components/` or `www/`, so the per-kernel rerun and the D12 matrix do not apply. Merge base e6591256e96d350973bd435bed1cd99465754a54.

## Evidence

- RESULT mutation-proof: I wrote my own spec of 13 one-line mutants from the ledger rows' `old` lines (`ev/spec.json`) and ran it with `tools/audit/seat/mutant_run.py --spec ev/spec.json --cmd 'python3 tests/config_flow_steps.py'` (`PYTHONPATH=tests/hastub`). At the head: `SURVIVED NULL`, then all 13 KILLED, rc 0 (`ev/mutant_run_head.txt`). At the merge base: `SURVIVED NULL`, 11 SURVIVED, and 2 KILLED (215_GUARD, 255_CMP_lo) (`ev/mutant_run_base.txt`). This matches the body's per-mutant table exactly.
- RESULT kill-reason: I ran each mutant alone at the head and kept its FAIL lines (`ev/reason_*.txt`). Every mutant fails at least one `comfort band edge:` check sitting on the boundary that mutant moves. Examples: 139_CMP fails "weekend night equal to weekend day passes", 148_CMP fails "weekend day starting at its end refused", and 167_CMP_top and 255_CMP_top each fail only their "night below a minimum at the selector top refused" probe. 215_GUARD and 255_CMP_lo also fail the new edge checks the body names, in addition to main's older checks. The failure counts match the `failed=N` in the ledger reasons (139:3, 148:1, 157_hi:3, 169_CMP:1, 169_GUARD:2, 215:3, 255_top:1).
- RESULT null-control: the unmutated head gives `ALL 837 checks PASSED` with 15 `comfort band edge` checks (`ev/head_null_run.txt`). The SURVIVED NULL runs at both ends confirm it.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT unpinned-inventory: `tests/mutation_table.py --list <KIND>` over the 7 LISTED kinds. For comfort_band.py the base has CMP_BOUND 11 and GUARD_OFF 2 (13 in all) and the head has 0 (`ev/unpinned_counts.txt`), which re-derives the body's 13 → 0.
- RESULT package-total: the body's `551 → 538` was taken at its earlier merge base a5dbe3d3. At this merge base, `mutation_table.py --pin-killed --base origin/main` prints `497 unpinned site(s) of 9176 candidate sites, 510 at the ratchet base e6591256…` and `0 new unpinned site(s)`. The delta is the same 13; the absolute numbers moved with main.
- RESULT metric-earned (step 14): the only instrument that moved is the mutation ledger. Its 9 rows are earned by the change: removing `comfort_band_edges()` (= the base run) brings back 11 survivors, and each kill is that test's own failure.
- RESULT untouched: VERSION, the manifest, RELEASE_NOTES, the golden and claim files, every `*budgets.json`, and `tests/closures.json`. `git diff --name-only e6591256...HEAD` over them is empty.
- RESULT merge: `git merge-tree --write-tree origin/main 3c93ce3c…` rc 0 (`ev/merge_tree.txt`).
- RESULT CI: `merge_train.py classify 3c93ce3c61a6594f79f002226f33bf55c6341181 --pr 4231` printed `GREEN … pending: none red: none`, rc 0 (`ev/classify.txt`). The live PR head is the reviewed head.
- RESULT red-history (step 11): the earlier owed reds `tests / closures`, `gate` and `tests / fast (3.14, 1/4)` are each answered under the body's `## Red checks`. The closures red is inherited and repaired by #4230; gate and fast are inherited features-freeze reds repaired by #4238. Both repairs are merged into the head.
- RESULT review_packet: it refused `head-ready` because classify could not read the head over GraphQL (HTTP 403 in this session). I re-read the live checks with classify over REST, as above. The packet's carry_audit (2 routed) and figure_lint (4 resolved) are clean.
