Fix review: approve e6494df9f1ae41f006d10eac922fbf4f9bd0d47b

The difference is sound and the exemption is as narrow as it should be. No code change is needed. Its written reason holds two false statements (findings 1 and 2); they decide nothing in the gate, so under the reviewer's contract they are notes.

Base 897ad68493c99734f24491af63b52992f74ad281 (approved), main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. One commit, four files: tests/env_drift.py, tests/entities.py, tests/features_surface.py, tests/golden/claimed_drift.txt. No production file, no budget, no VERSION, manifest or release notes.

## Findings, worst first

1. Note: tests/env_drift.py, the comment and the printed text of RUNNER_CONDITIONAL_5030, say the +0.124 % lies "within" main's spread between the kernels, 0.116 %. It does not: 0.1237 is more than 0.1158.
   - The head's SkylakeX plan costs 68.689075. Main's two values are 68.604245 and 68.683662, so the head is 0.008 % above the dearer of them.
   - True wording: "about the size of main's own spread between the kernels, 0.116 %".
   Carry: #5030

2. Note: the same text blames "the revert of #5026". The revert of its search is not the cause; removing `_start_anchor` is.
   - Main on SkylakeX with only `_start_anchor` made inert gives the head's result exactly: 68.689075, no key differs (harness/cause.txt).
   - The tree before #5026 carried `_start_anchor` too. This commit corrects the same mistake in claimed_drift.txt and repeats it here.
   Carry: #5030

3. Note: the new check in tests/entities.py plants two of the four judged keys, prices and baseline_cost. Dropping outdoor_temps or price_known from the judged set leaves this check green. An older check (tests/entities.py:30696) pins all four names, so nothing is open.
   Carry: dismissed: covered by the older pin of the whole set

## 1. The house patch
- Identical to patch.diff of 0091aa9afe: same diff text, same resulting blob (0608b22906).
- That ref's three mutants of slot_drivers.judge_runs each turn features_surface.py red (rc 1) on SkylakeX, in the check "the reported house heats at the dearest price ...". Without a mutant: rc 0, 1460 checks.
- I ran these on 897ad68493 plus the patch, before the head arrived. The production code and that test file are the same there as at the head. Each mutant run stops at `KeyError: 'floor'`, so later checks did not run in them.

## 2. The exemption
- Reach: one fixture, valve_storage_low_target. Nothing else is added or removed, and the judged-key set is unchanged (harness/probe_exempt.py).
- All four judged keys still fail on it, planted one at a time through judge_drift. predicted_cost alone is exempt on it and fails on another fixture (harness/probe_judged.py).
- The new check turns red for a second fixture in the constant, for an emptied constant, for prices or baseline_cost dropped, and for a silenced refusal (harness/selftest_mutants.txt).
- Numbers, captured again here: SkylakeX 68.604245 to 68.689075, +0.124 %; main across kernels 0.116 %; the four Haswell figures of the comment. All true; what the text says about them is findings 1 and 2.
- It names mandate 7995383668 (a real comment on #3394, scope all, in force until 2027-01-15), "pending owner confirmation", and its removal condition. It does not say jitter or noise.
- I did not open CI run 52753276721, which the comment cites.

## The claim sentence
- True: removing `_start_anchor` moves both claimed fixtures by itself, and taking back the start doubling moves neither. This rests on the arms of 5aa9abccdd (harness/claims.txt there), which I read and did not run again.
- Both claimed fixtures move at the head on both kernels, with 834 and 648 leaves on Haswell as written.

## 3. Runs at the head
4 cores with avx512f; threadpoolctl confirms SkylakeX for NumPy and SciPy. One BLAS thread each, drift cache off.

| command | rc | result |
|---|---|---|
| env_drift.py --all 5f85c2f174, SkylakeX | 0 | no unclaimed drift, 57 scenarios; valve_storage_low_target MAY-DRIFT, 547 leaves |
| env_drift.py --all 5f85c2f174, Haswell | 0 | no unclaimed drift, 57 scenarios; valve_storage_low_target does not move |
| features_surface.py, SkylakeX and Haswell | 0, 0 | 1460 checks each |
| guard_pins.py | 0 | 1029 checks |
| structure.py | 0 | passed |
| comment_ratchet.py | 0 | OK |
| closure.py no-copies | 0 | no copies |
| tools/audit/seat/tmp_paths.py --check | 0 | 0 refused |
| entities.py | 0 | 3498 checks |
| harness_headers.py, first run | **1** | 1 of 120: sysid_estimator_frontier.py used 246.3 s of processor time, limit 240 s |
| harness_headers.py, second run, same head | 0 | all passed |

The one red is this box's speed, not the difference. Harness, stub and production files are the same at the base and the head. The same harness alone took 204.1 s on 897ad68493 and 215.1 s on main. It runs close to its limit, so it can go red again on a slow machine.

## CI at this head, read at 16:29 UTC
- Failed: gate, tests / nightly-status. At 15:54 `gate` was red only because the head's main run (52781482073) was still going. `nightly-status` reports the last scheduled run's conclusion, not this difference.
- Cancelled: tests / setup-outcomes, governance / instrument-self-tests. setup-outcomes was cancelled after 13 minutes in "Select and run diff-reached houses"; its log does not say by whom. It has given no answer at this head.
- Still running: tests / closures, tests / coverage.
- This approval does not stand in for those checks: read them before the merge. The red history of the range was not read in this box.
