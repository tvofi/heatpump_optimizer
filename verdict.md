Fix review: merge 3bb4a36d0c308cde42165d47d2da674ab90e85e4

bus-nonce: rev4017-1796238629
pending-ci: gate

## Evidence

Round: first (review scope full, no prior reviewed head).

- RESULT: mutation proof re-run: `python3 -I tools/audit/seat/loop_ledger.py --self-test` at the head exits 0 (`loop_ledger self-test: 0 failed`), its two new in-file mutants (merged stage, machinery only) are killed (ev/selftest.txt).
- RESULT: reviewer mutants, 9, each run under `--self-test --no-mutants` on the head's `loop_ledger.py`, restored after each: the hotfix_share line dropped from the loop-unread branch, the same at the final return, the denominator changed to all groups, `MERGED` without `carries-open`, `MERGED` plus `refused`, the no-merged-group branch forced, the percent format changed, `is_hotfix` dropped. All 9 killed (rc=1), none survived (ev/reviewer-mutants.txt).
- RESULT: figures re-derived at the head with `--repo . --roster-ref 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`. Hotfix share: W42 0/221, W43 0/129, W44 2/100 (2%), W45 19/84 (23%), W46 43/139 (31%), W47 9/79 (11%), W48 0/10, round 10 64/497 (13%). All match the body (ev/ledger-base.txt). The L7 null control's W45 then W46 above 15%, W44 and W47 below, and k `unread`/`none` all reproduce.
- RESULT: round-10 RCA groups: the body's inline command prints `42 38 [R10-FEEDS, R10-NIGHT-FOLDS, R10-INPUT-STALENESS, R10-LIVESTATE]`, matching the body (ev/r10-rca.txt).
- RESULT: `policy_lint.mjs --budgets` (row: measured, cap): defect-root-cause 151/151 lines, 1865/1865 tokens; root-cause 81/81, 985/985; proposal-triage 43/43, 616/616. The raise is set to the measured size (ev/budgets.txt). `rules_sync.mjs --check`: RULES-SYNC ok, so the `.claude/` and `.cursor/` copies are the generated form.
- RESULT: archscore `--diff origin/main` prints `dS +0.0000 NULL`. `closure.py select` prints MODE: SCOPED, 1 script run (ev/archscore.txt, ev/scope.txt).
- RESULT: raise payments (step 14): each listed payment checked against `proposal-triage.md` at the head. I found no missed payment that improves the text. The two added clauses are not in the triage seat's own contract elsewhere, and the file's remaining sentences each carry a ruling, a bar or an output shape. A cut there would delete an instruction, which a cap does not justify. The cuts in `defect-root-cause.md` and `root-cause.md` remove restatements: the owner-approval rule stays in CLAUDE.md ("The owner approves a change to any of it before merging"), and the `fixer.md`/body answers stay in the Enforcement section.
- RESULT: `git merge-tree --write-tree origin/main 3bb4a36d0c308cde42165d47d2da674ab90e85e4` exits 0, no conflict (ev/merge-tree.txt).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched three-dot (ev/version.txt). No golden or claim file is in the diff (step 4 not applicable).
- RESULT: the roles diff between the merge base and origin/main is empty, so the contract read is current.
- Red checks (owed set, ev/owed-reds.txt): `budget-raise-gate` is answered in the body (red by design until approval). `governance / policy-docs` is answered as inherited: `machinery_ratchet.py --check --base origin/main --head origin/main` fails at main itself with `FAIL target nonproduction_merges 453 <= 430 + band 5` (the body quoted 454 at its measurement time; main's merge history moves it) (ev/ratchet-main.txt).
- Harness: the PR is a policy carry with no audit finding's harness; the instrument's self-test is its check, built by the fixer. Class rule: each carry is one card in one policy file, a one-seam class.
- Policy approval: the diff changes code-owned policy and raises a cap. It merges only on the owner's approving review or under mandate 6893738184, as the body states. This verdict is not that approval.
- CI: `merge_train.py classify 3bb4a36d0c308cde42165d47d2da674ab90e85e4 --pr 4017` polled about every 77 s from 19:18 to 19:46 UTC. Every run printed `WAIT ... pending: gate red: none` (ev/classify.log). I stopped waiting after about 30 minutes, per the brief; the live check-runs listing is in ev/checks.txt.
