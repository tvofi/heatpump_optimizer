Fix review: merge 42e33f08d39603088805bd5be9967bca1f83b5cd

bus-nonce: 132430282e8bb0d96546f1043815bc27

Round 1 review of #4133 at 42e33f08d39603088805bd5be9967bca1f83b5cd (merge base 8a9c9a5e54). No earlier verdict exists on the PR or on a probe ref, so this was a full review. The diff is tests only: `tests/features_plan.py`, 8 ledger pins, one survivor-register row removed, and one delivery row. It touches no `custom_components/`, `www/`, VERSION, manifest, notes heading, golden or claim file.

## Evidence

- RESULT mutation proof (reviewer's own spec, `mutant_run.py --spec` with `python3 tests/features_plan.py` at the head, four batches): KILLED battery.py:67 CMP_BOUND, 112 CMP_BOUND, 112 GUARD_OFF, 136 CMP_BOUND, 136 GUARD_OFF, 148 CMP_BOUND, 316 CLAMP_DROP; NULL SURVIVED in every batch (ev/mut0-3.log, ev/spec0-3.json).
- RESULT kill reason: I ran the new section alone under each mutant (ev/reason_driver.py, ev/reasons.txt). Each kill fails the check that names its site, with the value the body states. 136 GUARD_OFF raises ZeroDivisionError single- and two-zone. 112 GUARD_OFF raises ZeroDivisionError. 67 CMP_BOUND gives component SOC 1.0. 112 CMP_BOUND gives battery SOC 1.0. 148 CMP_BOUND gives round trip 1.0. 136 CMP_BOUND gives autonomy 1e6 h. 316 CLAMP_DROP gives 531 °C. With no mutant, every check passes. The fix is the test, and the production module is byte-identical at base and head, so reverting the fix is the base. The base register row confirms that 136 GUARD_OFF survived there (nightly run 47454846151).
- RESULT vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT unpinned battery.py sites (`mutation_table.py --list <OP> | grep battery.py | grep -c UNPINNED`), merge base 8a9c9a5e to head: CMP_BOUND 4 to 0, GUARD_OFF 2 to 0, CLAMP_DROP 3 to 0, every other operator 0 to 0. That is 9 to 0 (ev/unpinned.txt). See the Note below on the body's figure of 10.
- RESULT survivor register: 1 battery.py row at the base and 0 at the head. The JSON key diff removes exactly `battery.py:VirtualBattery.hours_of_autonomy GUARD_OFF e40d56fc`, adds nothing and changes nothing. That anchor is now pinned (`killed_by/.../VirtualBattery.hours_of_autonomy.GUARD_OFF.e40d56fc.json`).
- RESULT drained pin: round_trip_efficiency CLAMP_DROP 3a097bff (env_drift.py) is the box's drain, and I accepted it as recorded. CI's `tests / mutation` is green at this head. I did not re-run env_drift under that mutant.
- RESULT cheap checks at head: `STRUCTURE RATCHET PASSED`; `FEATURES FREEZE: HOLDS (0 refusal(s))`; `closure.py select --diff 8a9c9a5e` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`; `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56` (ev/env_drift_tail.txt). No claim file was touched.
- RESULT merge: `git merge-tree --write-tree origin/main 42e33f08d39603088805bd5be9967bca1f83b5cd` exits 0 (tree 3bc75a2d91). No conflict.
- RESULT CI: `merge_train.py classify 42e33f08d39603088805bd5be9967bca1f83b5cd --pr 4133` prints `GREEN 42e33f08d39603088805bd5be9967bca1f83b5cd pending: none red: none`, rc 0 (ev/classify.txt). The only failing check run is `tests / nightly-status`. It is not in `merge_train.py owed-reds` (ev/owed-reds.txt), so it is not answered here. The three reds in the body's Red checks were at a8e9b788 and are answered there.
- RESULT D12: the owner order binds only a diff touching `custom_components/**` or `www/**`, and this one touches neither, so no axis's behaviour moves. The body still enumerates the axes the pinned lines read. My kill-reason run confirms that the single- and two-zone rows are both driven on every guard, and that the tank (DHW, 750 L buffer) and wide-band null rows hold.
- RESULT kernels: no `custom_components/` diff, so `--kernels` is not owed.
- RESULT head: the live head at verdict time is 42e33f08d39603088805bd5be9967bca1f83b5cd, unchanged. review_packet rendered with a `head-ready` refusal because GraphQL is unreadable from this session. I re-read the checks through REST, and classify read GREEN.

Note: stale-figure: the body states "kill rate 10/10", "GUARD_OFF 3 → 0" and "no other PR pinned one between the measured head and the merge base". At the stated merge base 8a9c9a5e, main's own `ci: record nightly kills` commit had already added the `VirtualBattery.round_trip_efficiency GUARD_OFF 0e07e8fd` pin, so the base reads 9 unpinned, with GUARD_OFF 2. The PR's identical copy of that pin merged away, which is why it is absent from the three-dot diff. The head figure of 0 is correct, and so is the code.

## Findings

- The comment above `battery.build`'s slab `max_temperature` says the optimizer "settles against the unclamped cap exactly as before" and that the unboundedness is still open. `optimizer.slab_settlement_cap` is now bounded by `buffer_max_temp`, so the comment is stale. It is comment-only, with no behaviour, and is routed as the body routes it. Carry: dismissed: comment-only staleness with no behaviour; the clamp is pinned by this PR and the optimizer-side bound by tests/features.py

## Friction

- review_packet.py refused `head-ready` because its live-head read uses GraphQL, which a cloud session cannot reach. classify, which uses REST, read the head fine.
- My first mutant batch was refused because I listed `NULL` in the spec, and mutant_run adds its own NULL. I re-ran that batch without it.
