Fix review: blocked 25b5054fed87f56cd2e60e9752ad46ba96759db1 class-open: axis d12 unenumerated (e.g. peak tariff on, guard on, meter present, no lever: the listener gate drops the capacity-tariff tracker's meter feed)

bus-nonce: 306970a2add69539457404138e320df0

## Block

- `GuardState.dormant_reason` now refuses registration of the meter listener on a lever-less install, but `_on_power_event` is also the capacity-tariff `PeakTracker`'s only time-weighted feed (`coordinator.py:8562-8563`, `self._peak_tracker.observe(now, kw, tariff, dt_hours=dt_h)`, the #7 fold). On an install with `peak_tariff_enabled`, `peak_guard_enabled` and a power meter but no lever, the head leaves the tracker fed only by the per-cycle `_track_realised_peak` tick (default every 30 min, unweighted). The tracker's window mean feeds `billed_peak_kw`, `threshold_kw` in the price build (`coordinator.py:6092`) and `_power_headroom` (`coordinator.py:8649`), so a solver input changes on that row; the body neither discloses nor tests it.
- Measured with the reviewer's probe `ev/tracker_probe.py` (built by this reviewer, not the finder's; it feeds a meter event only when the listener is registered, as live HA does), `PYTHONPATH=tests/hastub python3 tracker_probe.py`: merge base c9ec8f16b5 `ARM nolever registered=True ... before=(1, 1.5) after_3_meter_events=(4, 5.697) event_samples_fed=3`; head `ARM nolever registered=False ... after_3_meter_events=(1, 1.5) event_samples_fed=0`. Null: the `ecl` arm (one lever added) is fed 3 samples at both ends (5.568 / 5.64 kW).
- The D12 matrix (DHW x curve surface x meter, 20 rows) does not enumerate the peak-tariff axis, which this change reaches through registration. The suppression defect is already closed without the registration gate: `GuardState.update` returns False for a lever-less guard (`update_lever_check_deleted` below shows that check carries the handler tests). A repair keeps the listener registered where a meter exists and the tariff (or fuse) needs the fold, refusing only the suppression, or else states and tests that dropping the fold on that row is intended, with that row in the matrix.

## Evidence

- RESULT classify: `merge_train.py classify 25b5054fed87f56cd2e60e9752ad46ba96759db1 --pr 4155`: `GREEN 25b5054fed87f56cd2e60e9752ad46ba96759db1 pending: none red: none`, rc 0 (ev/classify1.txt). The reds `tests / replay` and `tests / nightly-status` are outside `merge_train.py owed-reds` (ev/owed.txt), so no Red checks answer is owed.
- RESULT merge: `git merge-tree --write-tree origin/main 25b5054fed87f56cd2e60e9752ad46ba96759db1` rc 0; `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`, `LEDGER-MERGE: resolved tests/closures.json`.
- RESULT VERSION, manifest and RELEASE_NOTES.md: untouched (three-dot diff empty).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT targeted mutants, each run against `tests/features_actuation.py` and then restored (ev/mutants.txt): `update_lever_check_deleted`, `coord_GuardState_no_lever` (the fix reverted), `dormant_reason_ignores_lever`, `curve_keys_only_ecl_set` (the legacy topic and the curve entity dropped from `CURVE_SURFACE_KEYS`) and `has_lever_ignores_dhw` were all KILLED, each by the check its fault names.
- RESULT finder's harness `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py`: base c9ec8f16b5 `RESULT suppressing_published_with_no_effect=1 count`; head `=0`. The `ecl` (3), `number` (1) and `dhw` (1) arms are identical at both ends. The body quotes `effect_dhw=2` at its older base 4ef23b9b35. I re-derived 1 at both ends of this merge base, so the lever-arm-unchanged null holds and the body's figure is stale.
- RESULT at head: `tests/features_actuation.py` `ALL 118 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `tests/config_flow_steps.py` `ALL 768 checks PASSED`. The body's 112 and 766 are from older heads, before the main merges.
- Not re-derived: `env_drift.py --all` against the merge base timed out at 220 s here (rc 124), so the claim check rests on CI's green `tests / fast` and `gate`. I did not re-run the `config_flow.py` `when=` LINE_REVERT proofs, the archscore or the structure figures.
- Round: first review of this PR.

## Findings

## Friction

- seat_comms heartbeat ran; `review_packet.py` reported `classify unreadable` because GraphQL is unavailable in cloud sessions, while `merge_train.py classify` read the head directly. Carry: dismissed: instrument noise already known to the packet's REFUSE path, no change owed by this PR
