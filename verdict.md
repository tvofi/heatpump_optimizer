Fix review: merge 13ead2cb94a44866507366b886ec07976e6ca74c

bus-nonce: 9e3c22612dd346105a467b8f95ee0989
pending-ci: gate

## Evidence

- RESULT scope: delta over reviewed head `15636000`, the packet's `## Review scope: delta`. `8c1d5df9` changes only `tests/features_surface.py`, and `13ead2cb` is its merge. No production delta, so the review does not widen. This is round 4 of review for this PR.
- RESULT previous block resolved: at `15636000`, deleting the fi/nb/da lower-floor layout-catalog entries survived the tests. At this head the same mutant is killed. With all 15 entries removed by `ev/mut.py` (27 lines), the run prints `2 of 617 FEATURE CHECKS (surface) FAILED`. The two failing checks are "layout catalog: each emitter-named layout is named by the answers (192 rows)" and "... every language's label, description and requirement is translated" (ev/mutants_delta.txt).
- RESULT single mutants (5 phrases x fi, nb, da; ev/mutants_delta.txt): every one is red.
  - Each label deleted: `2 of 617` failed.
  - Each description, note or requirement deleted: `1 of 617` failed, on the new "translated" check.
  - These match the body's figures, and they include the nb "Separate lower floor shunt" mutant that survived last round.
- RESULT revert control (ev/revert_control.txt): the head's `tests/features_surface.py` was run over production at `3e201b0d`, which is before `7b478413`'s fi/nb/da strings. It prints `3 of 617 FEATURE CHECKS (surface) FAILED`, and both new layout checks are among them. So no pinned check passes with the fix reverted.
- RESULT head: `ALL 617 FEATURE CHECKS (surface) PASSED`. The null-control check "agreeing or absent answers keep the catalog byte-identical" passes over all 192 rows.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 13ead2cb` exits 0 at origin/main `d30c3c1c` (ev/merge_tree.txt).
- The delta does not touch VERSION, the manifest version, the RELEASE_NOTES heading, the claim files or any budget file.
- D12: the delta is test-only and extends the existing two-zone lower-floor emitter rows to fi, nb and da. It adds no axis and leaves no reachable row untested.
- Previous finding (instrument-self-tests red inherited from main's check_scopes D5 s10 cap): the body names #4209 as main's cure, merged at `d30c3c1c`. The live state is under CI below.
- RESULT CI: `merge_train.py classify 13ead2cb94a44866507366b886ec07976e6ca74c --pr 4192` polled 23 times over about 30 minutes; every run printed `WAIT 13ead2cb94a44866507366b886ec07976e6ca74c pending: gate red: none`.
  - Live check-runs (ev/checks_pending.txt): arch-score, budget-raise-gate, closures, coverage, the fast lanes, typing and others are still queued, and instrument-self-tests is in progress.
  - `tests / nightly-status` is red. It is not in the set `merge_train.py owed-reds` prints, so it is not owed an answer, and the body names it main's nightly anyway.
  - Verdict returned with `pending-ci: gate`, per the brief.

## Friction

- reviewer: instrument: during review_packet or classify, a 3-byte `{}` file `hpo-unread.json` appeared in an untracked directory literally named `.git` plus a trailing newline, at the root of the checkout. It looks like an absolute-git-dir path written without stripping its newline. It tripped the session's untracked-files stop hook; I deleted it and did not commit it. Carry: dismissed: one seat's observation, not measured with a control; re-observe before routing
