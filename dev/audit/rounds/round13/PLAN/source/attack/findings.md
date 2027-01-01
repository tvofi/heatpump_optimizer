# Attack: findings (112 bugs of medium or higher, 15 merges)

`~` is `custom_components/heatpump_optimizer/`. Line numbers are main 080843615d9. Nothing was run.

1. **D5-s3-01 looks false, and its fix would create the bug.** The finding says the Finnish note swaps tap and tank. `~comfort_band.py:157` reads "hanaan noin {tap} °C ... vaatii varaajaan {needed} °C", which is right, and it is the same at baseline 9b111749abb. By its own text the finder's harness should count 0; the judge records 1. D2-s2-01 has the same contradiction. As planned, a fixer swaps two correct figures. *Change:* re-run `fi_note.py` at the baseline first, and return it to the judge if it gives 0. Name it beside D2-s2-01 in PLAN.md section 4. If it is real, move it out of R12-TEXT-comments-production (wave 4): it is text users see, not a comment.

2. **D17-s2-01 sits in a group that touches none of its files.** The fault is `read_fields` in `~emitters.py` (returns the only slab, whichever floor it is on), with `slab_seed.py` and `thermal_model.py`. R13-LEARNER-LAWS lists none of the three and its note does not mention it. Planned heating goes from 16.54 to 0 kWh in that house. *Change:* move it to R13-EMITTER-KNOWN, which owns emitters.py; add `slab_seed.py`, `thermal_model.py` and the sentence "a return reading goes to the store of its own loop, or to none".

3. **D16-s2-72 needs two repairs; R13-SEAM-STEP-PASS names neither.** `step_supply` (`~pump_arbiter.py:1942`) does not use `_effective`, and `_effective` (1824) zeroes the hot-water power but leaves `heat_pump_on_schedule`, which `plan_step_runs` (`~thermal_model.py:1499`) obeys. The finding measured that one half alone still switches on wrongly. *Change:* add to the note "supply reads the effective plan, and a closed run clears its on flag too".

4. **D2-s1-71 is absent from the note of R13-SEAM-STEP-KERNEL.** `series_lift` (`~valve_store.py`, capped branch) still ends in `max(0, st + src) - src`, which can be negative. The group is described as a refactor, proved by held and top states equal to the last bit, so this behaviour change can be lost or can blur that proof. *Change:* add "a capped source never gives less than no source; own commit, outside the equality proof".

5. **D17-s1-01: R13-HYBRID-SOURCE cannot reach the readers it promises.** The note says planner, arbiter and comparison read one answer. The files are only hybrid_source, wood_fuel and topology. Today `hybrid_owns_dhw` reaches only learning_freeze. The group has no edge and is missing from the hot-file rows of `dhw_planner.py` and `pump_arbiter.py`. *Change:* add `dhw_planner.py`, `optimizer.py`, `pump_arbiter.py`, `coordinator.py`, `sensor.py`; add edges from R13-HOT-WATER-STEP and R13-SEAM-STEP-PASS. D8-s1-03 may ship first, alone.

6. **D2-s1-72: R13-HOT-WATER-STEP omits `optimizer.py`, the finding's only file.** `_with_dhw_power` (`~optimizer.py:1697`) holds the fixed tank temperature without the outlet bound. HOT-FILES orders optimizer.py without this group, so it meets R13-SEAM-OBJECTIVE and R13-SEAM-PINS there unannounced. *Change:* add the file, and place the group after R13-SEAM-SPEED and before R13-SEAM-OBJECTIVE in that row.

7. **Merge D16-s3-75 into D16-s3-04 loses a fault.** Shared: the register is not restored. Not shared: three differing readings during a latched fault trip the permanent stand-down, because `watch_active` (`~coordinator.py`, `_observe_frequency`) excludes defrost but not `fault_hold`. The survey said to carry this; the plan does not, and R13-SEAM-HOLD-LEDGER lists neither `coordinator.py` nor `freq_control.py`. *Change:* keep D16-s3-75 as its own row, add both files and "the watchdog rests under a fault hold".

8. **D12-s2-78 "ships first" but waits for a large group.** R13-SEAM-READINGS starts after R13-REPLAY-HOME (L). The fault is one missing `dhw_enabled` in `~setpoint_check.py` `_dhw`, offering a wrong write to the tank. *Change:* move it to R13-SEAM-NOTICES, which owns that file and has no edge.

9. **Three cures exist only in the surveys.**
   - D17-s3-04: `_resolve_away` runs only as a solve's prepare step (`~coordinator.py:4119`). R13-TIMED-WISH never says away.
   - D17-s1-03: `read_groups` gives None for later zones (`~inputs.py:1550`). R13-SEAM-READINGS does not mention the lift.
   - D1-s3-75: `_pv_value` has no upper limit. No group lists `pv_forecast.py`.

   *Change:* one sentence each, and add `pv_forecast.py` to R13-SEAM-READINGS.

10. **D15-s2-80 and D12-s2-02 stay uncured in houses already set up.** R13-SETTINGS-TABLE judges only the pair a save touches. A stored duplicate sensor or empty fee slot is never judged. *Change:* run the same judge at setup and raise a notice; add `setup_check.py`.

11. **"None is deferred, none is refused" is not true for D11-s4-05, D11-s5-01 and D11-s5-02.** They count existing untested refusals and exits (381, 67, 74). R13-CHECKS-SAY-RED checks only sites a diff touches, and about 950 old ones are not backfilled. *Change:* say so in section 4, with the closing condition.

12. **D11-s2-08 and D11-s2-02: the notes cure something else.** "Done is read from main" does not repair `critical-path.json`, still four round 11 groups; the survey says "not in its design". "A reviewer is not a writer" does not stop a merge without a verdict. *Change:* add "the path is derived from open edges" with `gate_priority.py`, and "no merge without a standing verdict" with `merge_pr.sh`.

**Merges.** All 15 read in full. Besides point 7: D11-s4-02, D11-s4-06, D11-s5-04 and D11-s5-05 do not share a root with "no self-test"; they are cured only because their tools are deleted, so close them on deletion. D9-s3-71 also covers one slow scenario, which timing per kind of house may miss. The other nine hold.

**Not looked at:** for most of the 112 I read title, first 450 characters of claim and mechanism, and judge's line, not the whole record; code only where a mismatch showed; low findings only as duplicates by shared names; no harness run.
