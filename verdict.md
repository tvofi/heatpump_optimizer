Fix review: blocked 14c1a0713f64da37cd68525c1dbd6a13e470028b mutation-vacuous: tools/audit/seat/merge_train.py:2590 (ci_merge's sha==head guard; its named null arm passes without it), tools/audit/seat/merge_train.py:5048, tools/audit/seat/merge_train.py:2300

bus-nonce: 9757e77b276356187d0da97f7260bbf7

Round 1 (first review of #4103). Reviewed at head 14c1a0713f64da37cd68525c1dbd6a13e470028b, which is the body's named head.

## Block

674dc389's guard in `Train.ci_merge`, `if code or not sha or sha.group(1) == head:` (tools/audit/seat/merge_train.py:2590), survives deletion. With the clause `or sha.group(1) == head` removed, `merge_train.py --self-test` still prints `919 checks, 0 failed` (ev/mut-cimerge-headguard.txt). The body names this guard's behaviour as a null control: "a run whose `sha=` is the head itself ... fall[s] back to `git merge-base` and the head's table". The self-test arm that claims to check it (merge_train.py:7816, "674dc389 null: a run of the head itself (sha= the head) ...") passes for a different reason. The fake world answers `git rev-parse` only for `{MC}^1` (merge_train.py:7798), so `rev-parse {H}^1` fails, and `ci_merge` returns None whether or not the guard is there.

The mutant is not equivalent. ci.yml's run-name puts `sha={github.sha}` in every run title (.github/workflows/ci.yml:22-33). A `workflow_dispatch` run on a bot head ("PR this ref heads") has `github.sha` equal to the head. Without the guard, `ci_merge` would return (head^1, head). `introduced` would then scope the SELFTESTS diff to `head^1...head`, which is only the last commit. A step red that an earlier commit of the PR reached would be read as unreached, so `classify --pr` would call an introduced red inherited. That fails open on the instrument-self-tests barrier.

The repair is to make the null arm's fake answer `rev-parse {H}^1` with a sha, so that only the guard produces the fall-back, and then show that this mutant fails.

The two other survivors from this review's driver run are listed in the first line, as survivor_list.py requires. Neither is reachable as a defect at this head:
- merge_train.py:5048, `rec.pop("head", None)` in `seen_mark`, deleted: `919 checks, 0 failed` (ev/mut-seenmark-pophead.txt). The only writer that keeps a record across a re-admission replaces it with a fresh dict (merge_train.py:5227), and the pre-flight park (merge_train.py:4320) writes no head. A stale head could only carry over between two `seen_mark` calls on one record. No path at this head marks a skipped record again before it is re-admitted. The line is defensive and unpinned. The repair may answer it as equivalent, or pin it.
- merge_train.py:2300, `return h if is_sha(h or "") else None` changed to `return h` in `Train.live_head`: `919 checks, 0 failed` (ev/mut-livehead-shacheck.txt). This is equivalent: `already_held` checks `is_sha(now or "")` again before it admits.

## Findings

- Follow-up: `dev/audit/harnesses/merge_collision_names.py`'s `repo_root` re-imports `Path` inside the function and has three blank lines before it. The body calls it "the harnesses' shared byte-identical copy". This is cosmetic, and changing it would break the byte-identity the commit cites. Carry: dismissed: cosmetic, byte-identical shared copy by design
- Residual: dd8248c8 reads only module-level names in .py files that both sides changed. A cross-file collision, where one side removes `X` from m.py and the other adds `from m import X` in n.py, is not read. The body names this residue category ("An attribute removed from another module (`mod.X`) is outside this read"). The merged tree's CI import catches that shape at the next run. Carry: dismissed: named residue category in the body; CI's import of the merged tree catches it

## Evidence

- Head: ev/HEAD.txt. CI: `merge_train.py classify 14c1a0713f64da37cd68525c1dbd6a13e470028b --pr 4103` prints `GREEN 14c1a0713f64da37cd68525c1dbd6a13e470028b pending: none red: none`, rc 0 (ev/classify.txt). No red, so no owed-red answer is due.
- Merge: `git merge-tree --write-tree origin/main 14c1a0713f64da37cd68525c1dbd6a13e470028b` rc 0, clean (ev/merge-tree.txt).
- Self-test at head: `merge_train self-test: 919 checks, 0 failed` (ev/selftest-head.txt). This matches the body. `train.sh self-test: ok` (ev/train-sh-selftest.txt).
- Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- My mutants, driver ev/mut-driver.sh (one replacement, then the full self-test in a detached worktree at the head). KILLED: `is_declared_global()` changed to False (1 failed: dd8248c8 bound-names arm); `- MODULE_DUNDERS` dropped (1 failed: same arm). SURVIVED: the three in ## Block. I did not re-run the body's eight hand mutants or prepr.sh's MUTANT_MAX=8 run. My survivors are in lines the body's mutants did not touch.
- Figures re-derived. `merge_collision_names.py pair 1f7c59ebc4 333aba9074` prints `tools/audit/seat/orchestrator_tick.py ['SEAT_WINDOW_MIN']`, the other two files `[]`, and `files changed on both sides: 3` (ev/harness-pair.txt), as the body says. `corpus 60 659e9bd5d7` prints `merges read: 60; .py files changed on both sides: 24; findings: 0` (ev/harness-corpus60-at-659e9bd5d7.txt), as the body says. At today's origin/main the same command reads 22 files with 0 findings (ev/harness-corpus60.txt), because main's window moved. `closure.py select --diff 659e9bd5d7` at 05e6703cf5 prints `SCOPED -- 2 script(s) run, 36 scoped out`, as the body says. At 14c1a0713f64da37cd68525c1dbd6a13e470028b against its own merge base 37086c73d8 it prints `2 run, 37 scoped out` (ev/closure-select.txt). The merge_train.py, train.sh and harness files are identical between 05e6703cf5 and 14c1a0713f64da37cd68525c1dbd6a13e470028b, and `tools/audit/seat/` is identical between 95c1492d9f and 05e6703cf5.
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched: an empty three-dot diff (ev/version-untouched.txt). No claim file moved.
- tests/closures.json: the one added line classifies the new harness, which the new file needs. It is not a gamed movement.
- Not re-run: the gate, the mutation table and the doc_claims/entities/structure/archscore figures. These are CI's heavy runs and CI is green at this head, per fix-review.md step 11.
