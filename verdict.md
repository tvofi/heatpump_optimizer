Fix review: blocked 6cb92c0abbad46b3cdaf426a1237eed110c483ff inherited-red: gate is red only on governance / policy-docs, machinery_ratchet target nonproduction_merges 453 <= 430 + band 5, the same refusal at origin/main b622014654; code, tests and harness verified sound, re-dispatch once main's target clears (PR #4012)

bus-nonce: rev4026-1796245985

## Round

First round (packet review scope: full, no --reviewed-head). Reviewed from detached worktrees at the head 6cb92c0abbad46b3cdaf426a1237eed110c483ff and at the merge base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66. Roles drift since the merge base: none (`git diff <mb>...origin/main -- dev/governance/roles/` empty).

## Evidence

- RESULT selftest_ci_ratchet_head: 78 checks, 0 failed (ev/ci_ratchet_selftest_head.txt), matching the body.
- RESULT selftest_review_packet_head: 140 checks, 0 failed (ev/review_packet_selftest_head.txt), matching the body.
- RESULT mutants_run=13 killed=10 survived=3 (ev/mutants.txt, driver ev/mutant_driver.py). The body's four mutants reproduce with its counts: fix reverted in the grade 4 failed; `>=` to `>` 2 failed in review_packet (and 1 more in ci_ratchet); running read as unreadable 1 failed; no verdict.md fallback 2 failed. My own mutants also killed: tally never resets, build never escalates, grade fixed at 1, escalation raise removed from the ratchet, probe_tips regex loosened, unreadable state file no longer restarting.
- RESULT census_base: probe_refs=501 probe_only=55 found=0 missed=20 verdict_ref_found=20 verdict_ref_missed=0 (ev/census_base.txt, seat dir at the merge base 5b5d86ff38).
- RESULT census_head: probe_refs=501 probe_only=55 found=20 missed=0 verdict_ref_found=20 verdict_ref_missed=0 (ev/census_head.txt). Every figure in the body reproduces. The body measured its base at 95e30c6d40, but `previous_verdict` is the same at both.
- RESULT census_M11: the head with the live `previous_verdict` probe-sha line deleted gives found=0 missed=20, with its null control unchanged at 20/0 (ev/census_M11.txt). That mutant survives the self-test, but the committed harness kills it.
- Harness: no finder's harness is named, because this is a carry-built machinery change. `probe_verdict_census.py` was built by the fixer and lands in this PR, and I ran it at both ends myself. The census harness sha1sum is 78b8a398c720178e7e99bd27ea6db4b72e057b72, as the body states.
- Merge with main: `git merge-tree --write-tree origin/main 6cb92c0abbad46b3cdaf426a1237eed110c483ff` exits 0, with no conflict.
- `VERSION`, the manifest and `RELEASE_NOTES.md`: untouched. No golden fixture or claim file is in the diff.
- Body head: the body names 6cb92c0abbad46b3cdaf426a1237eed110c483ff, which is the head measured here.
- Class: the body names its two in-scope instruments and dispositions the remaining L3 candidates (figure block, self-test scope drift) in Carry 1. The diff touches no `custom_components/` and no actuator path.
- Numbers moved: closures.json and selftest_closures.json add only the new file entries. No budget file moves.
- CI: `merge_train.py classify 6cb92c0abbad46b3cdaf426a1237eed110c483ff --pr 4026` exited 1: `RED 6cb92c0abbad46b3cdaf426a1237eed110c483ff pending: none red: gate` (ev/classify.txt, poll ev/classify_poll.log). The gate job 143793117455 prints `FAIL governance / policy-docs: failure (run 46956988074)` and no other failed context.

## Block

- The review's code, test and harness checks all pass (see Evidence). The only obstacle to `merge` is the red `gate`, which the relay and `bus.sh post` refuse a `merge` verdict over (C8). The gate is red on one context only, `governance / policy-docs`, whose `machinery_ratchet.py` target arm refuses on `nonproduction_merges 453 <= 430 + band 5`. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` at origin/main b622014654 prints the identical FAIL line (ev/machinery_ratchet_main_b622014654.txt), so the refusal belongs to main's window, not this diff. Re-dispatch this head, unchanged, once the target clears (the body names PR #4012's re-anchor). A re-review needs only the live checks re-read.

## Red checks

- `governance / policy-docs` is in the owed-reds set. The body's `## Red checks` answers it: the `machinery_ratchet` target arm (`FAIL target nonproduction_merges 453 <= 430 + band 5`) comes from main's window, not this diff, and prepr.sh's `machinery ratchet` step predicts it. The job log at this head shows that same line (job 143738356791). The trigger is answered.
- `tests / nightly-status` is red but is not in the owed-reds set. It is neither answered nor a block.

## Findings

- Surviving mutant M10: deleting `print(f"::warning::{u}")` in `tests/ci_ratchet.py` main() leaves the self-test at 78/0. The `unread` line on a push grade is therefore driven by no test, so an unreadable run at grades 1 and 2 could be left out silently. Carry: dismissed: the list it prints is pinned by the self-test through `critical_path_minutes(unread=...)` and escalation at grade 3 still fails closed, so the loss is visibility of two advisory grades, not a silent pass
- Surviving mutant M9: reverting `gather`'s `ci_facts(..., state=unread_state())` to no state leaves the self-test at 140/0. The direction is safe: with no state, an unreadable introduced read refuses at once, the pre-PR behaviour. Carry: dismissed: the mutant fails closed, so no wrong verdict can follow from the untested wiring
- `unread.tally` state lives in the clone's git directory. A cloud reviewer seat renders its packet in a fresh clone, so its count starts at 1 every session and never escalates there. Also, a `pending` read passes `unread=False` and resets the count. Both weaken only the packet's advisory copy. Carry: dismissed: `merge_train.py classify --pr` reads the same INTRODUCED rule and stays fail closed (WAIT/RED), and that is what gates the merge verdict
