#!/usr/bin/env python3
"""Build rows_c_py_b.tsv: one row per chunk unit; claims run their check from the worktree."""
import subprocess
from pathlib import Path

S = Path("/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad")
W = S / "wt"
CHK = "PYTHONPATH=tests/hastub:. python3 ../tmp_c_py_b/check.py"

# row number (1-based, chunk order) -> (check id or raw shell command, verdict, truth)
R = {}


def add(rows, cid, verdict="true", truth=""):
    for r in rows:
        R[r] = (cid, verdict, truth)


add([2], "init_downgrade")
add(range(26, 32), "boost_release")
add(range(232, 238), "problem_words")
add([406, 407], "quiet_reason")
add([5], "init_number_repairs")
add([9], "accuracy_samples")
add([13], "assistant_utc")
add([16], "assistant_nochange")
add([36], "button_four")
add([37], "button_solvefailed")
add([38], "button_sysid")
add(range(46, 56), "comfort_band")
add([59], "cop_law")
add([61], "curve_bias_reset")
add([71], "debugger_192")
add([77, 78], "defrost_clamp")
add(range(94, 100), "dhw_schedule")
add([100], "dhw_perday")
add([108, 110, 112], "disinfection")
add([114, 115, 116], "drift")
add([122], "early_cutoff_cycle")
add([124], "combi_fraction")
add([131], "solar_sensor_read", "false",
    "the radiation sensor is read every cycle whatever the solar source (coordinator.py:6598 is not gated by solar_forecast_source); the source only decides whether Open-Meteo fills in, so no default leaves an assigned radiation sensor unread")
add([150], "fuse_default", "false",
    "DEFAULT_MAIN_FUSE_A is 0 and fuse_kw() is None at 0 A: a defaulted fuse disarms the fuse guard (no fuse line), it does not arm it against a fuse the house lacks")
add([152], "two_zone")
add([153], "presence")
add([154], "presence")
add([156, 158], "external_heat")
add([166, 167], "fabric")
add([169], "fault_hold")
add([176], "flow_meter")
add([181, 182, 184], "frontend_module")
add(range(190, 197), "grid_fee")
add([197, 198], "grid_catalog")
add([202], "grid_invalid")
add([203, 204, 205], "heat_curve_offset")
add([210, 223], "heat_curve_caps")
add([213, 216, 219], "heat_curve_misc")
add([239, 240, 241], "inputs_stale")
add([244], "issues_bridge")
add([250, 251], "ledger_quarantine")
add([254, 255, 256, 257, 260, 261], "legionella")
add([258], "legionella_overdue")
add([263, 265, 266, 267, 268, 271], "manual_plan")
add([264, 269], "manual_expiry")
add([273, 274, 275], "mixing_valve")
add([285, 287, 288], "off_restore")
add([294], "open_meteo")
add([92, 93], "optimizer_greedy")
add([316], "optimizer_manual")
add([320, 321, 325, 326], "power_guard_release")
add([322, 323, 324], "power_guard")
add([330, 332], "tibber_reauth")
add([347], "tibber_fail")
add([336, 349], "price_store")
add([355], "arbiter_limit")
add([356], "flow_unit_label")
add([358, 359], "arbiter_rebaseline")
add(range(387, 398), "pump_schedule")
add([400, 401], "pump_signals")
add([403], "pv_forecast")
add([405], "quiet")
add([409], "replay_flag")
add(range(432, 438), "scenario_repo", "unverifiable",
    "what ha-nuclear-whatif publishes is decided by that external repository, not this tree; the named repo matches EXTERNAL_REPO (tvofi/ha-nuclear-whatif)")
add([440], "sensor_projection")
add([447], "sensor_split")
add([448], "sensor_month", "false",
    "the period text is on all six accumulators, but TotalEnergySensor and TotalCostSensor have no _ledger_line and never carry this_month_kwh / this_month_cost; only the space and DHW accumulators do")
add([465, 466, 467], "tariff")
add([468], "thermal_dhw_fallback")
add([472, 473, 474], "wood")
add([44], "PYTHONPATH=tests/hastub:. python3 ../tmp_c_py_b/h_climate.py", "false",
    "the INFO line is logged before coordinator.async_set_target_temperature runs, and that call can refuse (the comfort band's rules); a refused set-point still logs 'Target temperature set to'")
add([309], "buffer_cap_count", "unverifiable",
    "the count is of every refused step (refused > 1e-9) while a step is tightened only when its new cap is below its current cap; whether the two ever differ was not exercised")


def run(cid):
    cmd = cid if " " in cid else f"{CHK} {cid}"
    p = subprocess.run(cmd, shell=True, cwd=W, capture_output=True, text=True, timeout=300)
    out = (p.stdout.strip().splitlines() or [""])[-1] or (p.stderr.strip().splitlines() or ["(no output)"])[-1]
    return cmd, " ".join(out.split())[:400]


cache = {}
rows = []
for n, line in enumerate((S / "ledger/c_py_b").read_text().splitlines(), 1):
    unit, ln, kind, _text = line.split("\t", 3)
    if n in R:
        cid, verdict, truth = R[n]
        if cid not in cache:
            cache[cid] = run(cid)
        cmd, res = cache[cid]
        rows.append([unit, ln, "claim", cmd, res, verdict, truth])
    else:
        rows.append([unit, ln, "no-claim", "", "", "-", ""])
for r in rows:
    assert all("\t" not in f and "\n" not in f for f in r), r
(S / "ledger/rows_c_py_b.tsv").write_text("".join("\t".join(r) + "\n" for r in rows))
print("rows", len(rows), "claims", sum(r[2] == "claim" for r in rows))
for r in rows:
    if r[2] == "claim" and ("CHECK ERROR" in r[4] or "NO MATCH" in r[4]):
        print("BAD", r[0], r[4][:150])
