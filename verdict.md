Fix review: merge 34d04081de0b7742f500926df6c9cb9ed73ddbd6

bus-nonce: 0cf50bc6d7341b8addebf1c5e29432ee
pending-ci: gate

## Evidence

- Round 2 over this PR (round 1 for this seat), a delta review over the reviewed head 72390eed4829a132586aa1f0c901f0d9cd72f9eb (fix-review.md step 12). `review_carry.py 72390eed4 34d04081d` prints FRESH-REVIEW because b2d694180e is a hand-resolved merge. The delta is that merge plus two clean merges of main, with no non-merge commit (ev/delta.txt).
- Previous finding resolved: the merge-conflict block. `git show --remerge-diff b2d694180e` shows the one hand resolution, tests/closure.py `INERT_EXCEPT`. It keeps both entry sets: the PR's dhw_short_charge fixture and #4130's three entries. `git merge-tree --write-tree origin/main 34d04081de` (main 3fe682eb28) exits 0. The REST PR head is 34d04081de0b7742f500926df6c9cb9ed73ddbd6 (ev/HEAD.txt).
- PR's own diff is unchanged. The three-dot diff is 70 files, 1193+/50- at both heads. The only differing lines are tests/structure_budgets.json `module_excess_loc` (base value moved with main, branch's own -5 kept; LEDGER-MERGE 21559 + both deltas = 21552) and its `recorded_at`.
- The scope is not widened. Main's custom_components changes between the two bases share no file with the PR's six production files, so no reviewed code is put at non-obvious risk.
- At the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ALL 221 FEATURE CHECKS (PLAN SEAM) PASSED`. The same check under `cloud-setup.sh --kernels` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt). The round-note vacuous probe (base 3fe682eb28) printed `PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (ev/checks.txt).
- Not re-run: the step 1 mutation proof. The production lines are unchanged since round 1's LINE_REVERT kills at duty_legs.py:115, duty_switch.py:552/:665/:802 and optimizer.py:167. Round 1's figures, step 4/5/14/16 and the D12 matrix also carry, since the PR's own diff is unchanged.
- CI: `merge_train.py classify 34d04081de --pr 4224` read `WAIT 34d04081de0b7742f500926df6c9cb9ed73ddbd6 pending: gate red: none` on every poll from 20:50 to 21:21 UTC, with no red. It is returned with `pending-ci: gate` as the brief directs.
