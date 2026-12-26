Fix review: merge 8d5cf276192e1cd5f33f6e20123b0363ed91727f
pending-ci: gate

Round 1. Spec: plan group R12-SIMPLIFY-P16 (ADR-R12-054; "card lists held once, two rows of the fuse advisor; a user loses: nothing"). The branch's own diff was isolated by merging batch F's c19f3a29a94d with main fa4cebecc8 (the "base" below) and comparing it with the head. Every instrument marked (reviewer) was built for this review and is not the finder's; the group names no finder harness.

## Verified

- Scope: the judge's table holds 47 rows for this group. The body accounts for all 47: 17 done, 30 left in, each with a reason.
- Fuse question, old watch against new (reviewer): random traces with restarts, failures, blocked modes and refused solves, 48000 steps each, through each tree's own module and stored-verdict reader. UTC and Asia/Tokyo: 0 differing steps. Europe/Stockholm: 53 differing steps, the daylight-saving case in finding 1; total asks 11685 on both sides.
- Stored due instant: an instant too far ahead is bounded to a week, not dropped, so a clock set back behaves as before. An older file's stamp reads as due a week after it.
- Card opt-in rows (reviewer): 1000 combinations of store, frequency slot, sensors and price tiles, 36 distinct outputs, 0 differing. Idle order and family are equal to the base's.
- Null-root guard: the only caller runs behind the dialog's own null check.
- Mutants (reviewer), fuse watch, its reader, saver and domain: 9 of 9 killed by tests/features_cycle.py; the unmutated copy passes.
- Mutants (reviewer), card: 6 of 7 killed by tests/card.mjs (idle family, one opt-in step, two `on` rules, both `configured` rules); the unmutated copy passes. The survivor is finding 5.
- Null control: tests/env_drift.py --all against the base: 57 scenarios, no drift. tests/card_drift.mjs against main fa4cebecc8: 48 states identical, 2 moved and claimed, both batch F's claims. Claims hygiene passes.
- Passed at the head: tests/features.py, features_cycle.py, finite_boundary.py, card.mjs, structure.py, harness_headers.py (119 of 119, so the body's one failure is gone).
- Architecture score, metric by metric, base to head: card_clone_copies 47 to 45, every other measured metric and all four tripwires unchanged. It is earned: the merged code is gone. hub_solve_writes and shared_inplace_writes were not measured (the box ran out of memory), so no total dS is stated.
- Structure ratchet: three rows move down, none up.
- VERSION, manifest and notes heading are untouched.
- Combinations: no plan input, solver or plant model is touched, so no plant replay was run. The rows this change can reach are those of the card differential and the fuse cases (no fuse, smallest fuse, fresh, old, failed, blocked, not admitted), each tested.
- Generality: no gate or threshold is added; one constant (a week) replaces two, and the one-day retry is stated directly.

## Not verified here

- tests/entities.py was ended for memory in this box after 20 minutes. The only FAIL lines before that are its planted cases. tests/stress.py, tests/arch_score.py and the full gate were not run. These rest on the gate, hence pending-ci.

## Findings

1. Note: undisclosed-change: after a failed what-if the old stamp was `now - 6 days` in wall-clock time, so across a daylight-saving change the retry came an hour early or late; it now comes 24 real hours later. This is more correct, but the body does not name it.
   Carry: dismissed: the new behaviour is right and has no user-visible cost
2. Note: merge-conflict: main moved to 5b44b10d95 during this review. The head now conflicts with it in tests/entities.py, tests/features_cycle.py and tests/features_frozen_budgets.json. Batch F's c19f3a29a94d conflicts in the same three files without this branch, and the conflict hunks compared in the first two are the same, so batch F owes the resolution.
   Carry: dismissed: resolved where batch F merges main
3. Note: carry-missing: the body leaves eight process-view rows (J0372, J0373, J0380, J0660, J0701-J0703, J0803) to P17 while its forward-carry section says none.
   Carry: R12-SIMPLIFY-P17
4. Note: stale-body: the body lists tests/harness_headers.py as failing and the architecture score as not measured; both are answered above.
   Carry: dismissed: answered by this verdict
5. Note: test-gap: swapping the first two idle sub-codes in `IDLE_SUB_LINE`, which now also sets the order a small card keeps them in, passes tests/card.mjs. The same swap in the base's `IDLE_SUB_ORDER` passes too, so the gap is older than this branch, and the order itself is unchanged here. One check on the order of two sub-codes would close it.
   Carry: R12-SIMPLIFY-P17

RESULT verdict=merge head=8d5cf276192e1cd5f33f6e20123b0363ed91727f blocking=0 notes=5
