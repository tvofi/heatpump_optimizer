Fix review: merge 9252fb31973bae4b628aa8c8b675b095be241f3d
Seat: b99b6e3016f5

Both issues are fixed; no blocking finding. Merge base 33fe6194ce, origin/main c28f5f7ed9. 4 cores, Linux. The diff touches self-tests and one instrument page only; no line a live train or beat runs has changed.

**Finders' harnesses.** #5358 `beat_checkout.py` (its `SHA` set, git maintenance off): moved_behind 1 at the base, 0 at the head; null and dirty 0 at both. #5422 `train_guard.py`, unedited at 9b111749ab: self-test rc 0 with the guard deleted. It cannot run later (it asserts an arm #5038 removed); by my own mutant the same deletion gives rc 2 at the head. The builder's port was not run.
**Seen unplanned:** my merge-base worktree was itself moved to origin/main by its own self-test. My clone one commit behind: base moved, head unmoved with every case run.
**Self-tests, quiet:** train.sh rc 0 at both ends, output identical. beatd.py head 170 checks, 0 failed; base 166, 1 failed, the row #5358 describes.
**Self-tests, loaded** (8 busy loops, all four runs and three of case 10 together, load near 10): all rc 0, case 10 green 3 of 3. The base worktree was at origin/main by then; its two files equal the base's.
**Whole at the head:** entities.py 3533 passed (the builder's count); doc_claims.py rc 0. selftest_scope static 146 steps, 0 problems; selftest_wiring, shell_hazard, layout clean.
**Joined with origin/main:** no conflict; train.sh self-test rc 0, beatd.py cases 2, 6b, 10 rc 0.

**What the loops do** (own probes on fixtures, same at both ends): a run whose work is done ends, rc 0. Second start beside a living one: train rc 2, beat rc 75, the first lives on. Dead pid in the file: both start. Lease watcher whose train was SIGKILLed: ends. Missing queue, repo or state dir, and an unknown argument: rc 2, no child. A correct call: same output and child arguments at both ends. Another program's pid: the beat starts, the train refuses (note 1).

**Mutants.** The body's 1647 LINE_REVERT: killed. Mine, all killed at the head: `_copy` ignores the plant; `usage` exits 0; `fresh` returns at once (case 10's null goes red). Also killed: the live-train refusal deleted; `_subject` returns the original.
The seven alive: I ran six (not 1655 LINE_REVERT, a label) and all survive. 1460, 1462, 1463, 1481 are equivalent: marker and anchors occur once, and 1481 reads only the first part. 1447 and 1655 STMT_DEL delete a reporting row: no gap in what is tested.

Note: pid-reuse: `train.pid` naming another program's living pid refuses a train (`kill -0` only), so one brief item does not hold for train.sh. Not in this diff or its claims. Carry: dismissed: fails closed, and train.sh's page documents the operator step
Note: orphan: after SIGKILL of train.sh a stub child lived on. By reading, the real child still holds the repository lock, which refuses a second train. Carry: dismissed: older behaviour behind a second guard, unchanged here
Note: carry-missing: the group's roster carry (RENEW line on a full disk; lone surrogate in `head_ref`) asks this part to settle both or say why not; the body does neither. Carry: dismissed: already recorded in the group's roster entry, which the lead must route

Docs: self-test runs a copy, case 10 added, refusals matched by text | self-test, cases (a)1, pidfile, one train | none
Not read here: red history (the body lint skips it in a box) and CI, which has no run at this head. The body's count of 54 mutants was not re-derived.
