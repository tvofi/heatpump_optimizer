Ready: 28f429e4aed8779f65a6396aca262b8f8c3f88e7

VERDICT: the head is prepared; the repair commit 28f429e4ae goes to review before the pull request opens (orchestrator note).

## For the owner or orchestrator to decide
The repair follows the note literally: a carry moved to a finished group does not settle its source. So each group that moved a carry reads `carries-open` again when the receiver finishes, also where the receiver implemented it. `mark-carry` refuses to replace a `[moved: ...]` mark, so the only repair is `drop-carry`, and the "To repair" list in `instruments/roster_lib.py.md` does not name this case. The other reading is that a carry the last group marked implemented or dismissed is no longer "remaining" and settles its source. Not measured: how many groups of the live round-13 roster this turns (no such roster on this branch).

## What differs from the reviewed head 3e6bf8bd32, beyond main's own files
- 7792c74f68: merge of origin/main d04c3bef18, no conflict. The one file both sides changed, `tools/audit/seat/closeout.py`, auto-merged; read back: main's living-document checks and the branch's `load_roster_file` are both there. Nothing on main made a part of the change wrong or superfluous.
- b7083ea6d1: `plan_audit.py`, the one self-test row of review round 4. Green, and 1 FAIL line without the condition at that commit.
- 28f429e4ae: `roster_lib.py` (`_held` requires `carry_receivable` at the last group; the refusal text; the comment; 8 self-test rows) and one line of `instruments/roster_lib.py.md`. Without the condition 4 rows fail.

At 28f429e4ae the round-4 row no longer pins anything: with `{g["group"]}` replaced by `set()` the plan_audit self-test has 0 FAIL, because a merged group cannot receive. The code is left as it was.

## Checks at 28f429e4ae (scoped)
Gate: 6 scripts run, 39 scoped out; one red, `tests/harness_headers.py`, 1 of 120 checks: `sysid_estimator_frontier.py` CPU 305.8 s against 240 s. The harness alone at origin/main on this box: 294.0 CPU-s, so over the limit at main too (the whole `harness_headers` was not run at main). structure, policy_lint, policy_lint --budgets, brief_lint, the 13 self-tests: pass. prepr.sh with BODY.md: rc 0, code and closures steps skipped, red history UNCHECKED.

Not run: beat_jobs' own mutants, the 113 plants of `r10_roster_ops_mutants.py`, `carry_audit.py check` on its own.

The contribution-licence box in BODY.md is ticked by this seat (the body lint refuses it unticked; no third-party work).
