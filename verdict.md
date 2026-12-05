Fix review: merge b366971f450a8f50ce1675ecb0497610a6d88467

bus-nonce: 426efaece3749ec90b62cbb953b7045a

Round 5 (the delta, under --past-three, mandate 6893738184). Reviewed only `git diff efb14342 b366971f`: commit 6b6330c7 (beatd fix and self-test arm), 4f7bab2f (the selftest_closures re-record for step beatd), and merge b366971f, whose tree equals 4f7bab2f's (`git diff 4f7bab2f b366971f` is empty).

## Prior block

- Round-4 block (verdict/4079 431a4319): `run_one`'s `t0` was taken before the class wait, and `supervise` measured `timeout_s` from that `t0`. **Resolved.** `_run_one` now calls `self.supervise(job, time.time())` after `cl.take(...)` succeeds, so `timeout_s` (and the heartbeat's `elapsed`) start once the lock is held. The `PASS` line's `start=`/`dur=` still count from the pre-wait `t0`, and the docstring now says so. The round-4 follow-up about the docstring not saying how the wait relates to `timeout_s` is also resolved by the added sentence.
- The fix adds the block's requested self-test arm: case 5 runs two class jobs of `sleep 3` under `timeout_s` 5 and `class_wait_s` 10, and expects both `outcome=ok`. Mutant `m5_wait_charged_to_run` restores the old accounting as the null control.

## Evidence

- Full self-test at this head: `beatd self-test: 162 checks, 0 failed`, rc 0 (`ev/selftest-full.txt`). Case 5 alone: 8 checks, 0 failed, including `mutant m5_wait_charged_to_run turns (5) 'a job that waited out a class peer keeps its full timeout_s' red` (`ev/selftest-case5.txt`).
- I also reverted the fix by hand (`supervise(job, time.time())` back to `supervise(job, t0)`) and ran `--self-test 5 --no-mutants`: `FAIL (5) a job that waited out a class peer keeps its full timeout_s`, and the null arm `null: class-less jobs overlap` stayed ok. The case fails for the reason the fix states. My sed also hit the MUTANTS anchor string, so the anchor check failed too, as expected. Restored, and `git status` was clean (`ev/manual-revert.txt`).
- vacuous_probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`).
- CI: `merge_train.py classify b366971f450a8f50ce1675ecb0497610a6d88467 --pr 4079` printed `GREEN b366971f450a8f50ce1675ecb0497610a6d88467 pending: none red: none` (rc 0), both before and after the review (`ev/classify.txt`, `ev/classify-2.txt`).
- `git merge-tree --write-tree origin/main b366971f…`: rc 0, so no conflict (`ev/merge-tree.txt`).
- The whole PR diff has no `custom_components/` or `www/` path, so the D12 matrix and the kernel run do not apply. VERSION, the manifest version, RELEASE_NOTES and the claim files are untouched.
- Role-contract drift since the merge base touches fix-review.md and fixer.md. The role pack I read was rendered from the current text (it carries the step-6 D12 clause), so I reviewed under the live contract.
- `tools/ci/selftest_closures.json` re-record (4f7bab2f, by `selftest_scope.py record --step beatd`, answering a ci_predict UNDER-SCOPED for step beatd): I could not re-derive it. My own `record --step beatd` ran past its 230 s bound (rc 124, `ev/rerecord.log`). I rely on CI's `instrument-self-tests` being GREEN at this head. The change is an absorb-type closure re-record (ci-autofix.md), not a figure the body quotes.
- review packet rendered at this head (`ev/review-packet.md`): no refusals. `CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted`.
- Timing margin of the new case-5 arm, observed and not blocking: it has a 2 s margin (3 s of work under `timeout_s` 5) after a ~3 s class wait. A heavily loaded runner could make it flaky. It passed in both of my runs and in CI.
