"""D17-k1-D3: the silent-mode schedule's shortfall is published as "Capped by the fuse".

Run (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/silent_cap_reason.py [--no-silent]

Documented effect: with an on/off compressor whose minimum power is above the
silent-mode ceiling "the pump stays off inside those hours: the plan reports the
shortfall" (docs/configuration.md, Fuse and peak guards, "Power kept in silent
mode"); the main fuse at 0 "keeps ... the fuse guard dormant"
(strings.json options.step.grid_connection.data_description.main_fuse_amperes).
Metric: on an entry with no main fuse configured (main_fuse_amperes absent = 0),
compressor_modulation on_off, min power 4 kW of 5 kW, silent window 15:00-19:00
at 0.6, the count of published space-plan and hot-water-plan steps
(payload `space_plan.forecast[].reason`, `dhw_plan.forecast[].reason`) whose
reason is `idle_fuse` -- strings.json's "Capped by the fuse" -- (`fuse_blamed`).
Count key: the reason the production payload publishes per step.
Null control: the same entry without the silent window (expected 0), and the
same entry with a real 16 A single-phase fuse guard and no silent window,
where the label is right (reported as `fuse_true`, expected > 0).
Instrumented: heatpump_optimizer.optimizer:_idle_codes (REASON_IDLE_FUSE from the
combined per-step power caps), published by HeatPumpOptimizerCoordinator._build_data_dict.
Perturbation (--no-silent): the silent window cleared (config change); expected
fuse_blamed=0.
Expected at baseline 20d2f3a9: fuse_blamed=32 steps (16 space + 16 hot water), null 0, fuse_true=192 (exact counts).
Machine: the audit sandbox (Linux x86_64), Python 3.14.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

NO_SILENT = "--no-silent" in sys.argv
ON_OFF = {"heat_pump_min_power": 4.0, "compressor_modulation": "on_off"}
SILENT = {"silent_mode_windows": "15:00-19:00", "silent_mode_power_fraction": 0.6}


def fuse_reasons(opts, tag):
    _h, _e, coord = C.coordinator(opts, entry_id=tag)
    reason, res = C.solve(coord)
    assert reason is None, reason
    data = coord._build_data_dict()
    steps = list(data["space_plan"]["forecast"]) + list(data["dhw_plan"]["forecast"])
    return sum(1 for s in steps if s.get("reason") == "idle_fuse"), len(steps)


arm = ON_OFF if NO_SILENT else {**ON_OFF, **SILENT}
blamed, n = fuse_reasons(arm, "silent")
null, _ = fuse_reasons(ON_OFF, "nosilent")
true_fuse, _ = fuse_reasons({**ON_OFF, "main_fuse_amperes": 16, "main_fuse_phases": 1, "fuse_guard_enabled": True}, "fuse")
print(f"RESULT fuse_blamed={blamed} steps (of {n} published; main fuse unconfigured)")
print(f"RESULT null_no_silent={null} steps")
print(f"RESULT fuse_true={true_fuse} steps (real fuse guard, label correct)")
print(f"RESULT perturbation={'no-silent' if NO_SILENT else 'none'}")
C.footer()
