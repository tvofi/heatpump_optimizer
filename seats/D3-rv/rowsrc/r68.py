import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-68", probe="probe_22b5ec87.py", status="fixed-at-main",
 v1_cmd_note="  (at main the unmodified probe raises TypeError: _valve_two_zone_delivery's 8th parameter changed from scalar u_eff to the tuple zone_loss since the baseline; re-run with only that argument re-shaped, 0.2 -> (0.2, 0.0): $HOME/rv-D3/seat/probe_22b5ec87_mainsig.py, placed temporarily at the harness_path's directory of a clean main worktree)",
 v1_main="unmodified: rc=1 TypeError ('float' object is not subscriptable, thermal_model.py:2548). Signature-adapted: delivered_baseline=0.278400 kW delivered_mutant=2.800000 delta=2.521600 null_delta=0.0 reach_valve_calls=64 single_tank=64 (identical to the finder's)",
 v1_outcome="probe reproduced after an API-only adaptation; the survival half does not hold at main (see V2)",
 pert="`) / max(dt_hours, 1e-6)` -> `) / min(dt_hours, 1e-6)` on the single-tank `available =` statement, in memory", pert_got="0.2784 -> 2.8 kW", pert_got_base="same",
 v1_base="unmodified probe at the baseline: identical to the finder's",
 v2_got="KILLED D3-s1-68_22b5ec87 at main in stage 1 by tests/guard_pins.py (8 s, load1 1.32): 2 of 444 checks fail -- 'a valved single tank's delivery is bounded by the coldest zone it feeds (D3-wave-19404e3632806509)' (tests/guard_pins.py:1238, added by 71d5f65e98 #3755, 2026-11-27) and 'a zero or sub-microsecond step keeps the buffer-ceiling cap finite and below the ceiling (D3-wave-c5e678a5d1812e40)' (:1261, d8c1e8b01b, 2026-11-27). Neither check exists in the baseline's guard_pins.py (grep 0). The ledger CLAMP_DROP 11808d14 entries on the same text are a different operator; this max->min mutant is killed too. Own probe: moved=3/3 tanks (30 L@23 C, 15 L@26 C, 50 L@22 C; e.g. 0.4176 -> 2.8 kW), null=0 (500 L at 70 C)",
 v2_load=1.32, v2_diff="fixed since the baseline: the killing checks postdate the baseline",
 attacks=attacks("KILLED", "KILLED there in stage 1 by tests/guard_pins.py (no golden mode needed)",
   "_valve_two_zone_delivery runs inside ThermalModel.simulate_step on every two-zone throttled-valve plan (the probe's spy counts 64 single-tank calls on 8 public steps) -- reachable",
   "at the baseline a valve could have drawn heat a near-empty tank does not hold, unseen (a physics error in the plan model): low as a test gap is the floor; at main nil"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-68", "got": "null=0; gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/thermal_model.py:2628 (main; baseline :2593) `) / max(dt_hours, 1e-6)` -> `) / min(dt_hours, 1e-6)` in the single-tank branch; at main tests/guard_pins.py:1238 and :1261 fail on it",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: kW the single-tank valve delivers from a near-empty tank on one step")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
