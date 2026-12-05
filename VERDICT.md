Fix review: merge 8d52b1305118f1f8c276167b83b011e9c4a53650

bus-nonce: d1d6a0de77ec622bbf0667986b4bbe00

## Summary

Round 1 of the review of #4098 (R11-DISPATCH-STOP-TEXT): the per-role stop channels in the cloud_dispatch seat text, plus the two design routes that read the design roles' stops (`design_blocked` and `design_rounds`). The review ran from a detached worktree at 8d52b1305118f1f8c276167b83b011e9c4a53650, and the scope is full.

## Evidence

- RESULT self-test: `python3 tools/audit/seat/cloud_dispatch.py --self-test` at the head printed `226 checks, 0 failed`, which matches the body.
- RESULT mutation (step 1): `r10_seat_selftests_mutants.py cloud_dispatch-11 cloud_dispatch-24 … cloud_dispatch-32` at the head killed all 10 with `RESULT survivors=0` (ev/mutants.txt). The roster_lib line on stderr is a clone-state notice: the unmutated self-test passes in the same clone.
- RESULT own mutants (ev/own-mutants.txt): I wrote three that the PR's rows do not cover, and every one is killed. In `design_rounds` I keyed the filter on the wrong suffix (2 FAIL). In `design_blocked` I matched `Design blocked:` anywhere in the note (the null-control arm raises a Refusal over a note with the phrase mid-body). In `verdict_first` I returned the whole file instead of line 1 (3 FAIL).
- RESULT grammar: `bus.sh push-design-verdict` accepts `^Design review: revise <40hex> [a-z-]+$`, so the design reviewer's `seat-refused` stop pushes cleanly. `push-design` places no limit on line 1, so `Design blocked:` lands. Outside cloud_dispatch.py, no reader in tools/ counts design-verdict rounds, so `design_rounds` is the only counter.
- RESULT class (step 6): the class is the set of roles `_prompt` renders. The self-test arms quantify over `prompts.values()`, so each role is enumerated. The body names no further seat-text writer, so this is a one-seam class.
- RESULT claims/version (steps 4, 5): the three-dot diff touches only cloud_dispatch.py, the mutant harness and delivery/4098.md. Claim files, VERSION, the manifest and the notes heading are untouched.
- RESULT merge (step 13): `git merge-tree --write-tree origin/main <head>` exits 0 against origin/main 9c5cb56925 (ev/merge-tree.txt).
- RESULT CI: `merge_train.py classify` printed `GREEN 8d52b1305118f1f8c276167b83b011e9c4a53650 pending: none red: none` (ev/classify.txt). `tests / nightly-status` is red, inherited from main's nightly, and it is not in the `owed-reds` set, so no answer is owed.
- RESULT roles: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Finder's harness: the review packet names none. This is seat text, and the self-test arms plus the mutant rows are its harness.
- Figures: I re-took the self-test count, the mutant survivors and the merge cleanliness. I did not re-take the git-grep counts or the `closure.py select` mode line, and carry 2's re-measure was stated as not taken.
- Carries 4–6 route to R11-CARRY-TICK-OWED-P2 (carry_audit: 2 routed, 0 unrouted).

## Findings

none
