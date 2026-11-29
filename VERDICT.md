Fix review: merge ca91cc87a1b67d1c3070676f08a12dc1234ba56f

bus-nonce: 757403833b28053863fb3cd66f194515

## Round

Round 2. Round 1 (c7b613d98872, comment 7259255557) blocked `class-open` on `_R11AR_T0` (the D16-s3-02 null controls off/unload/remove). This round reviews the delta `git diff c7b613d98872 ca91cc87a1b6` (`ev/round2_delta.diff`): one line in `tests/features.py:66835` that pins `_R11AR_T0` in `_r11ar_dt.DEFAULT_TIME_ZONE`. That is the remedy round 1 asked for. I also re-ran the whole PR in full under the finder's zone harness.

## Notes

- Note: body-stale: the body still says the Nightly slow step is red on the #3862 null alone, and its Null control and Figures sections cover only `_X62_AT`. The second seam, `_R11AR_T0` (the three D16-s3-02 null controls, commit f2c602d69c), appears only in that commit's message. The Head section also still lists the superseded heads d65becce73 and abbc423704.
- Note: figure-unverified: the body's driver `features_slice.py` is a scratch script that is not committed. I did not use it. I re-derived the figures with the committed `dev/audit/harnesses/host_zone_features.py`, running the full `tests/features.py`.

## Findings

- Out of scope: under `America/Chicago`, `tests/features.py` has one red at both the merge base and this head: `the scheduled solve is given the lift: held at the 1.0 K cap for room A, starting from the house's own margin over the 19.0 floor and never above 1.0  [escaped=None house=21.0 held=HeldLift(lift_c=1.0, entity_id='climate.a', gate=None, anchor_c=2.5) ...]` (`tests/features.py:102237`). The held anchor is 2.5 K, but the check expects house - 19.0 = 2.0 K. The red is the same before and after this diff, so the PR does not cause it. It is in the room-lift section, which the diff does not touch. No CI lane runs Chicago: Nightly's zone step is Kolkata only. It probably belongs to the same local-hour class (a T5 instant read against a day/night comfort target), but I have not diagnosed the cause. Carry: dismissed: pre-existing at the merge base and outside this diff; no live round-11 group owns the room-lift or zone seam (carry_audit refuses R11-CLOSEOUT-CLEANUP, carries-open, and lists no valid target), so it is raised here for the orchestrator to triage

## Evidence

- RESULT head=ca91cc87a1b67d1c3070676f08a12dc1234ba56f, base=456613c0cfa0b800cc1f82488e13e28901cadc49 (merge base). The three-dot diff is `tests/features.py` (2 lines: `_R11AR_T0`, `_X62_AT`) plus the delivery row `dev/programme/delivery/3969.md`.
- RESULT finder's harness, the full `tests/features.py` from detached worktrees (`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/host_zone_features.py --zones <zone>`):
  - base, Asia/Kolkata: `null.Asia_Kolkata=fail:4/6396`. The four reds are D16-s3-02 null control off/unload/remove and `null: ... (#3862) [fire 15.923 kW-steps, no fire 15.923]`, the nightly's own figure (`ev/zone_base_Asia_Kolkata.txt`).
  - head, Asia/Kolkata: `null.Asia_Kolkata=pass:6396` (`ev/zone_head_Kolkata_UTC_Chicago.txt`). All four nightly reds are gone and the zone adds none.
  - head, UTC: `null.UTC=pass:6396`. Gate environment is unchanged: with `HASTUB_TZ` unset, `DEFAULT_TIME_ZONE` is UTC, so both instants are byte-identical to the base's.
  - America/Chicago: base `fail:5/6396` (the same four plus the room-lift check), head `fail:1/6396` (the room-lift check only), in two separate head runs (`ev/zone_base_America_Chicago.txt`, `ev/zone_head_America_Chicago_rerun.txt`).
- RESULT mutation proof: there is no production line. The revert of both test lines (the base) is the kill: 4 reds under Kolkata, 5 under Chicago. The single-line revert of `_R11AR_T0` is round 1's head c7b613d98872, where the round-1 reviewer measured the three D16-s3-02 reds under Kolkata.
- RESULT class enumeration: the rule the body names is the Kolkata Nightly step's `tests/features.py` run. It returns nothing at this head (6396/6396), so no seam of that set is open.
- RESULT freeze: `wc -l tests/features.py` is 105810 at base and head, and `tests/features_frozen_budgets.json` `lines` is 105810.
- RESULT scope: `python3 tests/closure.py select --files tests/features.py` prints `MODE: SCOPED -- 3 script(s) run, 32 scoped out.`
- RESULT `tests/doc_claims.py`: `ALL 445 checks PASSED` at the head. `tests/structure.py` rc 0, `STRUCTURE RATCHET PASSED` (`ev/structure_tail.txt`).
- RESULT VERSION, manifest, RELEASE_NOTES.md, golden fixtures and claim files are untouched (empty diff). No claim is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main ca91cc87a1b6` rc 0, no conflict (`ev/merge-tree.txt`).
- RESULT forward-carry: the body states none, and there is no carry to check.
- RESULT CI: `merge_train.py classify ca91cc87a1b67d1c3070676f08a12dc1234ba56f --pr 3969` exited 0 at 20:03:31Z: `GREEN ca91cc87a1b67d1c3070676f08a12dc1234ba56f pending: none red: none` (`ev/classify.log`). `governance / instrument-self-tests` concluded success.
- Red checks: `tests / nightly-status` is red at the head. It grades main's Nightly, which is the red this PR repairs. It is not in `merge_train.py owed-reds`, so no answer is owed.
