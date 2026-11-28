# BLOCKED: r11-repair-3933 (fixer-r11-repair-3933)

Question: body_push.sh exited 4 (REFUSED CARRY-LANDED) on the PR body's inherited Carry 5, routed to R11-OUTSIDE-HONEST-DHW-RUNS, which is not in that group's brief or carries on the round's roster; the relay folds the carry and re-runs body_push.sh.

Code head: refs/heads/handoff/r11-repair-3933 at 86b067aff91fffab57f027cc1f9537e4c9e08be8 (clean `tools/pr/prepr.sh`, PREPR_SKIP_CLOSURES=1; the last full code run, at the identical tree 72d00505bf, was clean apart from the body's `## Unpinned sites` keys, fixed text-only).
Refused body: refs/heads/handoff-wip/r11-repair-3933-body at 010e80b11c60d533e86a7c7fc7fa0386bc67941a.

Open for the orchestrator (in the body's `## Red checks`): `tests / fast (3.14)` stays red on the features.py freeze (`dev/audit/harnesses/features_freeze.py --check`: the part B span is not in tests/features_frozen_budgets.json, and the file is over its `lines`). Not repaired here: the answer is a move to the first seam script, `tests/features_surface.py`, or a `lines` raise; both re-shape this PR beyond a mutation repair.

body_push.sh output (refusal lines):
fill-red: `## Red checks` already names mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 86b067aff91f, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HONEST-DHW-RUNS body item 988e6b41: not in its brief or carries: "- Carry 5 (D2-s3-08's unflagged-charge arm): measured, not built. On the harness's 10-minute trace t"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-repair-3933-body 010e80b11c60d533e86a7c7fc7fa0386bc67941a
