Fix review: merge c49d43d02195ae016f9a3d0675a4a64aa84bce57
pending-ci: gate

Round 2 of R12-TEXT-tools-stable, a review of the delta `git diff ad26e30f7e c49d43d021` (12 files). The four sentences that blocked round 1 are corrected and match the code. The delta changes no code. What is left is imprecise wording, listed as notes; none of it blocks.

## The four blocked sentences

1. `n_silent_zero.py`, D2: resolved. It now says `tools/replay` and the two-operand form. Planted: a two-operand `.get(...) or {}` in `tools/replay` is flagged (D2 25 to 26), a three-operand one is not, and neither is flagged in `tools/plan` or `tools/audit/seat` (25).
Carry: dismissed: resolved at this head
2. `review_packet.py.md`, introduced-red: resolved. A running job goes to `intro_adv`; an unreadable one refuses through `unread.escalated`, `ESCALATE_AFTER = 3`.
Carry: dismissed: resolved at this head
3. `ci_predict.py`, SELFTEST SCOPE: resolved. It is out of the list of arms that run what CI runs, and `precheck` is named.
Carry: dismissed: resolved at this head
4. `plan_page.py.md`, round phases: resolved. `render` passes `axis=time_axis(plan)`; only `plan_phases.py --html` passes none.
Carry: dismissed: resolved at this head

Six of round 1's seven notes are resolved too: `ci_predict.py` scope, `replan.py` working groups, `cloud_relay.sh.md` ledger line, C1's `_n` (planted, matched), the empty `orch-checkout`, and the `roster_lib.py.md` slip. The seventh, the unpublished body, stands below.

## Checks

- Syntax trees of the six changed `.py` files, docstrings set aside, equal those of ad26e30f.
- Mutation: with the printed word back to "below", `plan_page.py --self-test` reads 170 checks, 1 failed, the new check. Unmutated it reads 170 and 0.
- Finders' harnesses, base to head: `stale_rows.py` 8, 2, 2 and six times 1, all to 0; `run_ledger.py` false 8 and 4 to 0, over 40 words 3 and 3 to 0, with 11 and 7 units unchecked at the head; `stages.py` 13 at both ends. `claims.py` and `page_order.py` read 5, 4, 1, 8 and 6, 1 at the base and stop at the head on wording that is gone, as the body says. `ev/results.txt`.
- Green at this head: self-tests of `replan.py`, `ci_predict.py`, `cloud_relay.sh` (591) and `plan_page.py`; `check-wave-script.mjs` (310), `doc_claims.py` (485), `class_ratchet.py` (0 failed), `structure.py`.
- Every sentence the delta adds was read against the code by three read-only checkers of this review. I read again the code behind three of the points they raised on `ci_predict.py` (WIRING's repair line, the stale-pin scope, `left_inert`); the other notes rest on their reading.
- Main at 638ef80f has touched none of the 18 files, and `git merge-tree` leaves no conflict. No policy file, budget, claim file, golden file, `VERSION` or notes in the diff, and no added local path.

Not run: `behaviour.py`, `entities.py` and the mutation table; the last two are CI's. The structure refusal of the packet on an export was not re-measured this round; round 1 measured it as main's own. No check runs or red history were read: there is no pull request.

## Notes

- Note: imprecise, `ci_predict.py` module docstring: the list of arms that can charge a red main already carries leaves out the pin checks. `stale_pin_preds` charges any stale pin whose file is in the diff, also one main already had.
Carry: R12-TEXT-verify-dev
- Note: imprecise, `ci_predict.py` module docstring: "any file out of INERT that a closure omits" is only a file the table lists under that script's `inert_reads` (`left_inert`).
Carry: R12-TEXT-verify-dev
- Note: imprecise, `ci_predict.py` `plant_self_test`: WIRING now stands under "each arm's repair line beside its red", but has no line of its own; its red prints the REF PRIVACY one. The body's last forward-carry describes the same `repairs()` fault for SELFTEST SCOPE; it covers WIRING as well.
Carry: R12-TEXT-verify-dev
- Note: imprecise, `ci_predict.py`, smaller: a base replay that times out also suppresses a STEP REPLAY red; CLASS RATCHET also takes an entry whose enumerator changed or that declares no `reads`; GRADER also leaves out `GRADER_EXEMPT_PROGS`; CI's `check --traces` runs on a push to main, not on a pull request.
Carry: R12-TEXT-verify-dev
- Note: imprecise, `replan.py`: the priority comes "never from a stored list", but `work_class` asks `roster_lane`, which holds lists of group names. Also `TIER_LEGEND` still says "instruments" where the rule takes any work saving enough.
Carry: R12-TEXT-verify-dev
- Note: imprecise, `review_packet.py.md`: the job-step read is made for a job that ended `failure` or `timed_out`; another red conclusion counts as unreadable. `SIGNALS` also lacks the `independence` refusal.
Carry: R12-TEXT-verify-dev
- Note: imprecise, `cloud_relay.sh.md`: an APPROVAL-OWED read also resets the pending red clock.
Carry: R12-TEXT-verify-dev
- Note: body-unpublished: the body is on `handoff-wip/text-tools-stable-r2-body` only, held by the packet, and its five forward-carries wait for the orchestrator to land them on the roster.
Carry: dismissed: the orchestrator lands them, as the body states
