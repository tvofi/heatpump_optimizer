Design review: approve 7c608c8851e74c05e4c6416b3d94b25afd60220e

Base 44bcd608243a2333aecde2f6be61460c67f2bc58. Round 3, against 41a6f32921 (class-open, comfort_band prose). Steps 1-6 hold.

Decision still open at approve (not a revise point):
- decision: owner. The note's "Owner decision" (A recommended, B, C) is unchanged and still unruled. Dispatch no fixer until the owner's ruling is quoted on this verdict or a later one. Under B the comfort rows stay as today and #3798 stays open on them, as the note's answer 4 states.

Round-2 point checked at base:
- comfort refusal sites: coordinator.py:4256 (`set_temperature_comfort_band_violation`) and services.py:1281 (`apply_schedule_comfort_band_violation`) each pass `comfort_band.describe(...)` as `{violations}`. The third site the note adds is real: coordinator.py:7437-7439 `_audit_comfort_band` passes `describe(found)` as `{problem}` through the positional dict of `ConfigNotices.report` (setpoint_check.py:59-74) into comfort_band_contradiction, whose sv and de descriptions splice `{problem}` into translated prose.
- Six variants: comfort_band.py has codes min_above_target, max_below_target, night_above_day, day_window_empty and comfort_outside_band. comfort_outside_band is emitted for both the day field and the night field, which makes six. The 14-violation ceiling (6 weekday + 4 + 4 pair) matches `violations` and `_pair_violations`.
- Second barrier arm: the regex walk over translations/{sv,de}.json `exceptions`/`issues` prints exactly the two `*_comfort_band_violation` messages in each file (en matches the same two), as the note states.
- Pins named exist at base: tests/features.py:42759 and :42780 (`{"violations"}`), :42785 (update_failed / tibber_fetch_failed `{error}`), :42974 and :43225 (the two raise checks); tests/entities.py:17506-17526 (comfort_band_contradiction key and `"23" in ... ["problem"]`, which the variant's digit placeholders must still satisfy or the pin is updated, as the note says); tests/entities.py:12195 reads `describe`, unchanged.
- Residue for non-exception producers is stated, with the behavioural no-letter assertion covering the three comfort sites.

Step 3, sibling sweep of the positional `report(...)` route the round-2 grep missed: the other `ConfigNotices.report` call sites at base are grid_fee_magnitude and grid_fee_sign (coordinator.py:7395-7399), valve_target_above_comfort (mixing_valve.py:136) and floor_return_implausible (slab_seed.py:83). Each passes digits or an entity id, except `{source}` (below), which is a fixed code and not prose.

Step 5: I fetched all 97 design/* refs and grepped them for comfort_band, setpoint_check, ConfigNotices and the two comfort keys. No other design claims this seam. R11-SEAM-actuation-writes touches setpoint_check.py:169 (`write_setpoint`, not `ConfigNotices`). R11-SEAM-comments-production edits one bullet of comfort_band.py's module docstring. Both share hot files only.

Step 6: 13 production and translation files plus 3 test files. The p1/p2 split, which now puts the comfort band in p1, keeps it within L.

Round-note vacuous probe: not run, because there is no code at this SHA (design-review.md: "Rerun nothing").

Notes for the fixer:
- grid_fee_magnitude and grid_fee_sign put `{source}` = "fixed" | "rules" | "entity" (grid_fee.py:385-427) into sv/de prose ("från källan {source}", "aus der Eingabe {source}"). It is a code, not an exception string, so the barrier does not see it. Confirm whether it renders through a translated label or stays as is, and record which. Carry: R11-D12-CAUSE-LANGUAGE-POLICY (item e1337980)
- The ConfigNotices docstring (setpoint_check.py:42, "translation key is its issue id") becomes false once `report` gains the optional key argument. Change it in the same commit as the issues.py:41 docstring. Carry: R11-D12-CAUSE-LANGUAGE-POLICY (item acc2eb62)
- "Owning seams" says no interface crosses modules, but `set_issue` and `ConfigNotices.report` each gain an optional key argument that other modules call. Each is additive with a default, so no current caller changes. Keep the defaults so that the grid-fee, valve and slab callers stay byte-identical. Carry: R11-D12-CAUSE-LANGUAGE-POLICY (item acc2eb62)
- comfort_band.py is also edited by design/R11-SEAM-comments-production (module docstring), and setpoint_check.py by design/R11-SEAM-actuation-writes (:169). Rebase onto whichever merges first. Do not reflow those regions. Carry: R11-D12-CAUSE-LANGUAGE-POLICY (item acc2eb62)

Seat token count: not reported by this harness.
