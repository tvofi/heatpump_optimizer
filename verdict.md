Fix review: merge 88cf00a595fc2ac08505f393c20ae7de1972f918

bus-nonce: bc05f25ccbd3548518d8aadd003f10a1

Round 2 of review. Round 1 blocked 8a3b2bf1455a412ac09465f31c95cc58d30e6455 (code-defect: a cursor from before the window crashed with KeyError 'window' when resumed under --full). This round reviews the delta 8a3b2bf1..88cf00a5 (fix-review.md step 12) and re-runs the tool self-tests at the head.

## Evidence

- RESULT head: the PR head read from the API at verdict time is 88cf00a595fc2ac08505f393c20ae7de1972f918, the head reviewed (`ev/HEAD.txt`).
- RESULT ci: `merge_train.py classify 88cf00a5... --pr 4096` printed `GREEN 88cf00a595fc2ac08505f393c20ae7de1972f918 pending: none red: none` (rc=0), on its first run and again just before the verdict (`ev/classify.txt`). No red, so no `## Red checks` answer is owed at this head.
- RESULT merge: `git merge-tree --write-tree origin/main 88cf00a5` rc=0, no conflict (`ev/merge-tree.txt`).
- RESULT roles current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- RESULT delta: `git diff 8a3b2bf1 88cf00a5` touches only `tools/audit/seat/corpus_mirror.py`. It has three parts. (1) `Mirror.scan`: `self.cur.get("window", ...)` becomes `self.cur.setdefault("window", ...)`, so a cursor with no window key keeps a `full` window, and the read `self.cur["window"]["since"]` after the new-pass block no longer raises. (2) A new self-test arm, `window cursor legacy`. (3) A new mutant, `window: a cursor from before the window`. The docstring was also narrowed: only the issue list drops rows from before the cutoff, which matches `s3`.
- RESULT prior block resolved: I re-ran round 1's reviewer probes from `verdict/4096` (`ev/legacy_resume.py` sha1 da67732438df3829380243b526a9364193848221 and `ev/null_resume.py` sha1 87b4a562e1eb728fa7d42424826b8d84e72672e4) at both ends (`ev/probes.txt`). At 8a3b2bf1: `window=full -> KeyError: 'window'`, and `days:30 -> rc=0 state=complete`. At 88cf00a5: `rc=0 state=complete` under both windows. The null probe (window key kept) gives `rc=0 state=complete` under both windows at both ends. These match the body's Figures.
- RESULT mutation (fix reverted): in a copy of the tree I reverted line 794 from `setdefault` to `get` (`ev/mutant_revert.diff`). `corpus_mirror.py --self-test --no-mutants` then exits rc=1 with `FAIL window cursor legacy: ... resumes under --full as a full pass` (`ev/mutant_revert_run.txt`). The arm catches the KeyError and reports a FAIL, so it fails for the reason the fix states. This revert also equals the round-1 head on this line, so the pinned test does not pass with the fix reverted.
- RESULT self-test at head: `python3 -I tools/audit/seat/corpus_mirror.py --self-test` gives `ok (with mutants)`, with 171 `ok` lines: 76 arms plus 95 `mutant killed:` lines, 21 of them `window:`. That includes `mutant killed: window: a cursor from before the window (by 'resumes under --full as a full pass')`. It ran 4m52s (`ev/corpus_mirror_selftest_head.txt`). The figures match the body's (76 arms, 95 killed, 21 window).
- RESULT owner_only: `python3 -I tools/audit/seat/owner_only.py --self-test` gives `ok (with mutants)` with 145 `ok` lines, which is the body's 72 arms plus 73 mutants (`ev/owner_only_selftest_head.txt`). The delta does not touch this file.
- RESULT class (step 6): the defect class is a cursor key this PR added being read from a cursor written before it. The rule I used: list every `self.cur[...]`, `self.man[...]` and `st[...]` subscript on an added line of the three-dot diff. That gives `state`, `window` and `pages`, plus `man["window"]`, which is only written. `pages` and `state` exist in the merge base's `corpus_mirror.py` (`"pages"` appears 4 times there). So `window` is the only new cursor key, and `setdefault` now covers it. I found no other seam. I built this rule; neither the finder nor the body names one.
- RESULT edge reading: a legacy cursor whose state is `complete` or `new` takes the new-pass path. The window becomes `full` with `since None`, so under the default window `since != saved.get("since")` and pages reset. That is correct: another cutoff lists other rows.
- RESULT step 5: the three-dot diff leaves `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` untouched, and neither claim file is touched.
- RESULT D12 (owner order 2026-12-04/05): the diff touches no `custom_components/**` or `www/**`, so no D12 combination matrix is owed and none is reached. `cloud-setup.sh --kernels` does not apply: there is no solver diff.
- RESULT harness: no finder's harness is named. The round-1 probes are a reviewer's instrument, not the finder's, and are disclosed as such. They live on `verdict/4096`, not in the tree. The body's in-tree self-test arm `window cursor legacy` pins the same case, so no out-of-tree copy is load-bearing.
- RESULT policy: the diff changes `dev/governance/dimensions/DX0.md`, which is policy. Its merge needs the owner's approving review (CLAUDE.md, main-protect-checks code-owner rule). The body says so under `## Approval`. This verdict does not stand in for that review.

## Findings

none
