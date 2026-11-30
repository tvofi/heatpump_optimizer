# BLOCKED: R11-CI-CASE-SELECT-P3 -- the approved note builds on #3956's `plan`, which main does not hold

Question: the roster row's `next_step` says P3 is "built once #3956 merges", and design/R11-CI-CASE-SELECT-P3
708c6fc73c reads its code at #3956's head and puts part A's `at` fail-safe inside `case_select.plan`. #3956 is open,
draft and unmerged at this seat's base origin/main da9dee363d, so does the orchestrator re-dispatch P3 once #3956
merges (or closes, the note's section 8 last case), or rule a base of #3956's head ce7aa7ceb0 instead of origin/main?
And, per the note's own `Carry: #3885 (item writer-decision)`, has the owner been asked whether section 3 (the
table out of `GATE_FILES`) is accepted, which the note says is asked before the build?

No code was written. This commit only adds this file on da9dee363d.

## Measured at da9dee363d (origin/main, 2026-11-30 UTC)

- `grep -nE '^def (plan|draw|sampled)' tests/case_select.py` at da9dee363d prints nothing; the same command on
  `git show ce7aa7ceb0:tests/case_select.py` (#3956's head) prints `draw` 890, `plan` 910, `sampled` 1015. So the
  fail-safe the note adds to `plan` (section 2) has no function to live in on main. Control: the same grep finds
  `def record` (841) and `def union_entry` (711) on main, so the file read is the right one.
- #3956 (GitHub API, read this run): `state open`, `draft true`, `merged false`, `mergeable_state blocked`, head
  ce7aa7ceb0e3a391aeb5590e266e2403c3782b71.
- `tests/closure.py` line 534 lists `tests/case_closures.json` in `GATE_FILES` on main, unchanged from the note's read.
- `grep -niE 'case_closures|GATE_FILES|writer-decision|case.select' dev/programme/RULINGS.md` prints nothing, and
  no #3885 comment answers section 3 or W, so the writer-decision carry reads unanswered (W unanswered means P, by
  the note; section 3 has no stated default).

## What a fixer could build on main alone, and why this seat did not

Of part A, items 1-3 (`stale`, `underscoped`, replace-not-union with the off-Linux refusal and the recorder-rc keep)
touch no `plan` code and could land on main. Building them alone departs from the approved note's part A, which
ships the `at` fail-safe with them; the fixer contract (`fixer.md` step 17, last bullet) says a departure is raised,
not made. A split into P3a (items 1-3) and P3b (the `at` check, section 3, part B) is the orchestrator's to rule.
