Fix review: merge 6cb92c0abbad46b3cdaf426a1237eed110c483ff

bus-nonce: rev4026-1796241175
pending-ci: governance / instrument-self-tests, tests / arch-instrument, tests / closures, tests / coverage, tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 4/4)

Round 1 (full scope: first round, no reviewed head).

## Findings

- Follow-up: my targeted mutant `grade = 1 + i` (count every newer run in the window, not only the completed ones) at `tests/ci_ratchet.py` `_unread_left_out` survives both self-tests (ev/mutants.txt M6): no fixture puts an in-progress run newer than the unreadable one. The mutant fails closed (it escalates sooner), so no unread pass is widened. Carry: dismissed: test gap whose mutant errs only toward fail-closed; no behaviour this PR claims is unguarded
- Follow-up: dropping `state=unread_state()` from `gather`'s `ci_facts` call (M10) and dropping the probe shas from `previous_verdict`'s live ls-remote path (M9) survive the self-test, which drives both through injected readers only. M10's revert falls back to the pre-PR refusal at once (fail closed). M9's live path is measured end to end by the census harness (head 20 found, base 0 found, ev/census-*.txt). Carry: dismissed: wiring covered by the census run (M9) or failing only toward the old fail-closed refusal (M10)
- Follow-up: removing `main()`'s `print(f"::warning::{u}")` loop in `tests/ci_ratchet.py` (M11) survives: the unread line reaches the self-test's list but its printing is unchecked. The grade's value and its escalation are both killed (M12, M13). Carry: dismissed: output-only line, the counted behaviour is pinned
- Note: M15 (keeping a zero entry instead of `counts.pop(key)` in `unread.tally`) is an equivalent mutant: `counts.get(key, 0)` reads the same. Carry: dismissed: equivalent mutant

## Evidence

- RESULT mutation: the body's four named mutants re-run at the head, all KILLED with the failing checks the body names (M1-M4 in ev/mutants.txt). Of my own eleven mutants (M5-M15), six were killed (M5, M7, M8, M12, M13, M14), four survived (M6, M9, M10, M11, above) and one is equivalent (M15). Nothing names a production line that survives: not mutation-vacuous.
- RESULT self-tests at the head: ci-ratchet 78 checks, 0 failed; review_packet 140 checks, 0 failed (ev/selftests-head.txt): matches the body.
- RESULT census (`probe_verdict_census.py --max 20`, blob sha1 matches the body's 78b8a398c7): base 95e30c6d40 probe_refs=501 probe_only=55 found=0 missed=20 verdict_ref_found=20 verdict_ref_missed=0; head probe_refs=501 probe_only=55 found=20 missed=0 verdict_ref_found=20 verdict_ref_missed=0. Every figure in the body re-derived. The harness is the fixer's (packet: no finder's harness named); its null control (verdict/<pr> tips) is flat at both ends, as required.
- RESULT claims: env_drift --all clean (56 scenarios); no claim file, golden, budget, VERSION, manifest or notes heading touched (ev/checks.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 6cb92c0abb` exits 0.
- RESULT structure: STRUCTURE RATCHET PASSED at the head.
- Design reads: `_walk` returns None (no raise) for a non-completed run, so `_unread_left_out` adds no unread line for a run in progress; a grade now spans the window less its unreadable runs (no older run refills it), and an all-unread window still refuses (null check passes). `previous_verdict` reads verdict/<pr> commits first, then probe tips in `git log --no-walk` (commit-date) order.
- Red checks named in the body (`machinery ratchet` target arm from main; `ci predict` UNDER-SCOPED for unread.py) are prepr predictions, not head check runs; UNDER-SCOPED is answered by naming it (ci-autofix.md), and neither `tests / closures` nor prepr is in the owed-reds set.
- CI: `merge_train.py classify 6cb92c0abb --pr 4026` printed `WAIT 6cb92c0abbad46b3cdaf426a1237eed110c483ff pending: gate red: none` on every run from 19:59:55 to 20:29:52 UTC, and again at 20:30 (ev/classify-poll.log). The review is complete, so I stopped waiting as the brief directs. The pending-ci line lists the check runs not yet completed at 20:30.
- Red checks: `governance / policy-docs` (owed set) is red at job 143738356791 on `machinery_ratchet` `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca ...)` (ev/policy-docs-tail.txt). The body's `## Red checks` names this refusal: it comes from main's merge window, not from this diff, and the body cites #4012's re-anchor. That answers the trigger. `gate` is red twice, as the aggregate. `tests / nightly-status` is red, but it is outside the owed set and owes no answer. I leave it to the relay to refuse this merge verdict while a required red stands at this head (C8). classify read none of these as a gate red at 20:30.
