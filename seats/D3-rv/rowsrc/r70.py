import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-70", probe="probe_5e8d48ef.py", status="fixed-at-main",
 v1_main="caseB_enabled_factor0 baseline=(5.0, 10.0) suppressing=False, mutant=(0.0, 3.0) False; caseA_disabled_factor1 baseline=(5.0, 10.0) False, mutant=(5.0, 3.0) True; null_moved=0 (identical; line at main coordinator.py:8571)",
 v1_outcome="probe reproduced; the survival half does not hold at main (see V2)",
 pert="`and` -> `or` in `if tariff.enabled and factor > 0.0:`, in memory", pert_got="caseA guard engages (False -> True); caseB threshold 10 -> 3", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="KILLED D3-s1-70_5e8d48ef at main in stage 1 by tests/guard_pins.py (7 s, load1 1.10): 1 of 444 checks fails, 'R11-D3-PINS-fabric 25fb4eaf factor-0 window never guards' (tests/guard_pins.py:3709, added by 6a370cbdcc 'R11-D3-PINS-fabric pins for 34 learners-seam survivors', 2026-11-30; absent from the baseline's guard_pins.py, grep 0). It pins the enabled/factor-0 arm (the finder's caseB); this one kill is enough to close the and->or gap. Own probe (16 kW fuse, 7 kW meter, 4 kW stale peak): moved=2/2 -- disabled tariff ((7,16) False -> (7,4) True, the guard engages on a disabled tariff), masked-month enabled ((7,16) -> (0,4)); null=0 (enabled, factor 1)",
 v2_load=1.10, v2_diff="fixed since the baseline: the killing pin postdates the baseline",
 attacks=attacks("KILLED", "KILLED there in stage 1 by tests/guard_pins.py",
   "_on_power_event is the real meter listener; a disabled tariff with peaks restored by PeakTracker.from_dict and an enabled tariff whose months mask excludes the month are both real states -- reachable. The probe and mine call the method on a SimpleNamespace with real PeakTracker/GuardState, which is a stub-level drive but does not touch the FakeHass executor trap",
   "at the baseline the mutant would have let a disabled capacity tariff's stale peak engage the peak guard and suppress heating silently (wrong comfort if it shipped); as a test gap, low; at main nil"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-70", "got": "null=0; gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/coordinator.py:8571 (main; baseline :8806) `and` -> `or`; at main tests/guard_pins.py:3709 fails on it",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: (projection, threshold) handed to GuardState.update and its suppressing flag")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
