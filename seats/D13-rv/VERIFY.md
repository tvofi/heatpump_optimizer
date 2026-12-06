# RV-D13 — round 11 schema re-intake, verifier for dimension D13

Main is c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 and the baseline is 92d38ecb640bd462f2e19c0814d0f0b7df1ee692. The kit is 55ace1b0. Each window was fetched once into a private cache under $HOME/rv-D13/tmp/, and every arm ran from that cache. The machine is a cloud container with 4 vCPU on Linux 6.18.44.

**D13-s1-01: weaken to low. Status at main: reproduced.** The comment side reproduces exactly at main and at the baseline: 420 comment verdicts over 206 PRs, rounds_mean 2.039, one_round_yield 0.476 and 9 relay duplicates over 8 PRs. Main and the baseline also agree with each other on the live bus read: 456 bus verdicts and 46 bus-only verdicts (25 blocked, 34 PRs, every head on the merged branch). The finder read 452 and 42. The four extra verdicts are on #3598 and #3602 and were relayed on 2026-11-17, after the finder's read on 2026-11-16. The mechanism is the same; the live state grew.

The perturbation dedup,bus-union moves the numbers as stated: 420 → 457 verdicts and 2.039 → 2.197 rounds.

My V2 matches any body line, not only the first. It finds 45 bus-only verdicts and 9 nonce duplicates. 38 of the 45 bus commits post-date their PR's merge. I tested whether that makes them post-merge writes rather than review rounds. It does not: #3461's 2026-11-14 verdicts carry VERDICT.md evidence polled at 2026-11-12T01:51Z, before the 16:35Z merge. The bus commit time is when the relay pushed the verdict, not when the review ran.

Production statsHistogram, with dedup and only the 7 bus-only verdicts committed before the merge, gives rounds_mean 2.019 and one_round_yield 0.483. That is a lower bound.

The reshape null holds: verdict_prs 206 → 205.

The finding is real. Severity is weakened because the effect is a ~7.7% misread of an internal report (2.039 against 2.197) that no gate reads. 34 of the 46 bus-only verdicts sit in one relay batch, 2026-11-14 09:45–10:45Z.

**D13-s3-01: weaken to low. Status at main: reproduced.** dora_by_job.py at main gives cfr_raw_excl_delta_merge = 0.0 and job-keyed 0.011 over 3 merges, an exact match. dora_keys.py and cfr_exclusions.json are unchanged since the baseline.

The perturbation `--exclude 'governance / record'` moves 0.808 → 0.797 (+0.011).

`--exclude record` is not a control. 'record' is already in the map, so that arm cannot move by construction.

My V2 drives the production cfr_keyings directly:
- One synthetic merge failing only 'governance / record' reads merge_keyed 1.0. A merge failing bare 'record' reads 0.0.
- Over the window, the shipped map gives 0.808, the same as an empty map.
- Adding the full name gives 0.797.
- My null arm adds a never-failing name and leaves the rate at 0.808.

The mechanism is exact. Severity is low because the impact is 1.1 pp on the merge-keyed rate only; the head-keyed rate is 0.439 both ways.

**D13-s3-02: verify, medium. Status at main: partially fixed.** Over the closed window the numbers reproduce exactly: 186 merges failed at the merge commit and passed at the head, from 200 merge failures and 18 head failures. TTR is 2 episodes, median 65.82 h, max 106.19 h, still open. My V2 keys the latest run by completed_at and reads the same 186. Its only-red count is 154 against the finder's 162, a definitional difference.

The finder stated no null. Mine runs the same count for every other job name: gate 33, tests / fast 19, every other name at most 1.

The stated perturbation moves cfr_raw_merge_keyed 0.808 → 0.24 and the only-excluded count 3 → 165. It does **not** move the finding's own number, which stays at 186.

The stated seam rule `grep 'head=0.0 (0)'` misses the job itself: IST reads head=0.066 (18) at the re-run.

At main the drift check is still push-only:
- governance.yml:331 sets `SELFTEST_TRACE` to `github.event_name == 'push' && inputs.light != 'true'`.
- The drift step at governance.yml:1756 runs only when `SELFTEST_TRACE` is set.

So a PR whose diff reaches tools/ still cannot see `selftest_scope.py check`. Since the baseline, three things changed:
- selftest_scope.py:1194-1225 passes absorbable refusals as `ABSORB OWED` (11212f8d48).
- selftest-absorb.yml lands the absorbed table (49cd6a5683).
- ci_predict.py:688 runs `precheck` on the seat's side before a handoff.

Refusals that absorbing cannot repair still turn main red, and no PR head sees them. I did not re-read the failure logs: they are outside the cached readers.

**D13-s3-03: verify, medium. Status at main: reproduced.** ci_seconds.py reproduces exactly: omitted_share 0.893 (3,100,885 s of 28,895,795 s), 37,189 hidden attempts (5,331,965 s), governance share 0.204 against 0.186, and a null of 0.492. Both perturbations move as stated: HEAD_ONLY takes omitted_share 0.893 → 0.0, and gov-drop takes the governance share 0.204 → 0.197.

My V2 looks at the final head only. The default listing hides 63.2% of that head's seconds. 37,166 of the 37,189 hidden runs share a (check_suite, name) with a run the listing shows, so they are re-run attempts of listed jobs. That contradicts d11lib.check_runs's docstring, which says the listing shows a re-run.

The stated null control (0.492) reproduces, but it rests on **one** merge. It is also not a vanishing null; it isolates the merge-commit push run.

The defect is the per-merge cost reading (9.3x under) and the false docstring. The governance share survives.
