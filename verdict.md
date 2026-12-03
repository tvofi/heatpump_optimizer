Fix review: merge 5c455e6cfd0f10b7a9db301b52bd948ec5ee262e

bus-nonce: b2feb1d5d46750ac8224dec5e3b49433

Round: third, a delta review (fix-review.md step 12; owner ruling 2026-11-09). The prior `merge` verdict was at 97fa90c9f2cb45a6bf46fdacd80a3f8db5ea4311. `review_carry.py` printed FRESH-REVIEW because e69a97d03d12 is not the automatic merge of its parents. This verdict covers `git diff 97fa90c9f2cb 5c455e6cfd0f`: three merge commits of origin/main and their resolutions. It also covers how the prior finding was resolved, and the live checks at this head. No named reason calls for a full re-review: the delta changes no line of the PR's own diff.

## Findings

None.

## Evidence

- RESULT: the merge resolutions were checked against both parents (ev/merge-resolutions.txt). `git merge-tree --write-tree 97fa90c9 9efc2320` (e69a97d0's parents) conflicts only in `dev/governance/decisions/0011-app-authored-identity.md`. `tests/closures.json` was resolved by the LEDGER-MERGE driver. `.github/workflows/nightly.yml`, `tests/closure.py`, `tests/entities.py` and `tests/mutation_table.py` auto-merged.
- RESULT: e69a97d0's tree differs from the automatic merge tree (58da79103f87) in exactly one file, 0011, by 4 deleted lines. Those lines are the conflict markers and the main side's version of the line `excludes).`. `.github/workflows/nightly.yml` is byte-identical to git's automatic merge.
- RESULT: the 0011 resolution is the union of both sides. Against the branch parent (97fa90c9), it adds only main's section `## Exemption: a security advisory's private fork (2026-12-02)`, unchanged. Against the main parent (9efc2320), it adds only the branch's write-set clause (`tests/mutation_survivors.json` modified in place) and the clause `and the survivor record is read by drain_pool alone`. The resolution's commit message describes it accurately.
- RESULT: f2e8494d's tree equals e69a97d0's: `git diff --stat` between them is empty. 5c455e6c's tree equals `git merge-tree --write-tree f2e8494d e5428f39`, so it is the automatic merge of main.
- RESULT: the PR's own diff is unchanged (ev/own-diff-compare.txt). The three-dot diff at 97fa90c9 and at 5c455e6c both change 9 files, +470/-32. With index lines and hunk offsets stripped, the two differ only in 0011's trailing context, where main's exemption section now sits after the branch's line.
- RESULT: VERSION, `manifest.json`, `RELEASE_NOTES.md` and both claim files change in the two-dot delta. All of those changes come from main's stamps. The PR's three-dot diff touches none of them (step 5 holds). The PR's three-dot diff touches no `custom_components/` path, so step 12 does not widen the review.
- RESULT: the head merges with main. `git merge-tree --write-tree origin/main 5c455e6c` exits 0, with origin/main at 69c36b4448 (ev/merge-tree-main.txt).
- RESULT: one targeted mutant was run at this head (ev/mutant-summary.txt, ev/mutant-measured-false.log). I replaced the body of `drain_pool`'s `measured()` in `tests/mutation_table.py` with `return False`, which takes the survivor ordering out. Running `PYTHONPATH=tests/hastub python3 tests/entities.py` then printed `1 of 2860 ENTITY CHECKS FAILED`. The one failure is the PR's check `--drain draws every unmeasured anchor before a recorded survivor on unchanged line text`. So after the merges the PR's pin still binds its mechanism. The file was restored afterwards. The other `FAIL` lines in the log are harness self-test controls; none counts in the total.
- RESULT: CI. `merge_train.py classify 5c455e6cfd0f --pr 4039` printed `GREEN 5c455e6cfd0f10b7a9db301b52bd948ec5ee262e pending: none red: none` and exited 0 (ev/classify.txt). The one red check-run at this head is `tests / nightly-status`, which is outside the set `merge_train.py owed-reds` prints (ev/owed-reds.txt), so no answer is owed. The intermediate heads e69a97d0 and f2e8494d have no check-runs, so the range has no red history of its own.
- RESULT: the prior finding is resolved. Its Note was `root-cause-detectable: tests / fast (3.14, 3/4)`. The PR body's `## Red checks` now names the cheaper detector: `python3 tests/doc_claims.py`, 24 s, which `prepr.sh` does not run. It states the process state and the standing cost (one 24 s run per handoff), and it records that this PR builds no countermeasure. That answers the trigger's question; per step 11 I checked that the trigger was answered, not the answer.
- RESULT: `carry_audit` at the head printed `0 finding item(s)`. The review packet's Refusals and Advisories sections are both `none`.
