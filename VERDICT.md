Fix review: blocked c7b613d98872b18459df94aecc511ba348aefaec class-open: tests/features.py _R11AR_T0 (D16-s3-02 null control off/unload/remove) pins a UTC instant read by a local dhw_windows hour, red in the same Nightly Kolkata step

bus-nonce: 5fd56bc21dab0e75739347d0f5b35222

## Block

Round 1 (first review of this PR; full scope).

- The PR repairs the Nightly `slow` step "Zone-sensitive scripts under Asia/Kolkata" for one check of a class it names itself: a block that pins a UTC instant while the property under test reads the configured zone's local hour. That step's own output (run 46208530028, job 141176700025, `ev/nightly_46208530028_slow_kolkata_fails.txt`) is the enumeration: `4 of 6328 FEATURE CHECKS FAILED`, three of them `D16-s3-02 null control (off|unload|remove)`. Those three are neither in the diff nor dispositioned in the body, which reads as if the #3862 null were the step's only red.
- Same class, measured: `_R11AR_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)` (`tests/features.py:66835`); the null arm starts the plan at `_R11AR_T0 + 2h` = 08:00 UTC and relies on `dhw_windows: "08:00-09:00"` covering the clock so the circulation pump stays on. Under Kolkata 08:00 UTC is 13:30 local, the window does not cover it, and `switch.vvc` is written. At this head under Asia/Kolkata the three checks FAIL; with only `_R11AR_T0`'s tzinfo set to `homeassistant.util.dt.DEFAULT_TIME_ZONE` all three pass (`ev/run_d16_asis.Kolkata.txt`, `ev/run_d16_pinned.Kolkata.txt`, `ev/d16_pin_experiment.diff`). After this PR merges, the Kolkata step stays red with `3 of 6328`.
- Remedy within this PR's scope: pin `_R11AR_T0` in the configured zone the same way (line-neutral under the features.py freeze, e.g. by reusing an existing `homeassistant.util.dt` alias already imported above line 66835 rather than adding an import line), or disposition the seam in the body.

## Findings

- Out of scope: the fixer's driver `features_slice.py` (the body's Figures section) is a scratch, uncommitted harness; the committed instrument for this class is `dev/audit/harnesses/host_zone_features.py --suite`, which the body names. Carry: dismissed: the committed zone sweep covers the check; the slice is only a speed-up and figure_lint marks its command unverified

## Evidence

- RESULT head=c7b613d98872b18459df94aecc511ba348aefaec base=456613c0cfa0b800cc1f82488e13e28901cadc49 (merge base; base diff is the one `_X62_AT` line plus the delivery row).
- RESULT merge-tree: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (`ev/merge-tree.txt`).
- RESULT null control (my own prefix driver, `ev/DRIVERS.txt`: features.py lines 1..77512 at each SHA, run from detached worktrees): base under Asia/Kolkata `FAIL null: with the switch off a fire suppresses discretionary hot water (#3862)  [fire 15.923 kW-steps, no fire 15.923]` -- the body's and the nightly's figure, reproduced; head under Asia/Kolkata, America/Chicago and UTC: both #3862 DHW checks `ok` (`ev/run_*.txt`).
- RESULT the change is inert in the gate's own environment: with `HASTUB_TZ` unset `DEFAULT_TIME_ZONE is timezone.utc`, so `_X62_AT` is byte-identical to the base's there; `ZoneInfo` tzinfo is used (not pytz), so `datetime(..., tzinfo=zone)` carries the right offset.
- RESULT mutation proof: n/a, no production line; the revert (the base) is the kill, shown red above.
- RESULT freeze: `wc -l tests/features.py` = 105810 at base and head; `tests/features_frozen_budgets.json` `lines` = 105810.
- RESULT scope: `python3 tests/closure.py select --files tests/features.py` in a clean checkout: `MODE: SCOPED -- 3 script(s) run, 32 scoped out`, as the body states.
- RESULT VERSION, manifest, RELEASE_NOTES.md, golden and claim files untouched by the three-dot diff.
- CI: `merge_train.py classify` still WAIT at the last poll (`WAIT c7b613d98872b18459df94aecc511ba348aefaec pending: gate red: none`, `ev/classify.log`); not waited out, since the block is on the tests, not on CI.
- Not re-derived: `tests/doc_claims.py` `ALL 445 checks PASSED` and `tests/structure.py` rc 0 at this head (CI's).
- Note: body-stale: the body states Nightly slow "has been red on" the #3862 null; the step reads 4 reds, 3 of them D16-s3-02.
- Red checks: live at 16:33Z `tests / nightly-status` failure (grades main's Nightly, the red this PR partly repairs) and the rollup `gate` failure, in-progress lanes still running; neither is in `merge_train.py owed-reds`, so no answer is owed; the Nightly red the PR repairs is outside `merge_train.py owed-reds` (coverage-ratchet, fast (3.14), mutation, typing, validate-hacs).
