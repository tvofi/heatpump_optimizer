import sys, pathlib
root = pathlib.Path.cwd()
sys.path[:0] = [str(root / "tests"), str(root / "custom_components"), str(root / "tests" / "hastub")]
import numpy as np
import golden as _hdr_golden
import heatpump_optimizer.optimizer as _hdr_om
from heatpump_optimizer.thermal_model import MIN_RUNNING_DRAW_KW as _HDR_RUNS_AT
from dataclasses import replace as _hdr_with
def _hdr_p0_capture(under_way):
    kept, kept_runs, runs = _hdr_om.HeatPumpOptimizer.optimize, _hdr_om._charge_runs, []

    def solve(self, *, inputs):
        state = _hdr_with(
            inputs.state, dhw_charge_under_way=under_way, dhw_start_hysteresis_k=3.0, dhw_temperature=52.0)
        return kept(self, inputs=_hdr_with(inputs, state=state, compressor_running=True))

    _hdr_om.HeatPumpOptimizer.optimize = solve
    _hdr_om._charge_runs = lambda opt, running: (runs.append(kept_runs(opt, running)), runs[-1])[1]
    try:
        got = _hdr_golden.capture("everything_on", _hdr_golden.SCENARIOS["everything_on"])
    finally:
        _hdr_om.HeatPumpOptimizer.optimize, _hdr_om._charge_runs = kept, kept_runs
    return float(np.asarray(got["dhw_power_schedule"], dtype=float)[0]), runs

_hdr_p0 = {under_way: _hdr_p0_capture(under_way) for under_way in (False, True)}
ok = (_hdr_p0[False][0] == 0.0 and _hdr_p0[True][0] > _HDR_RUNS_AT
      and all(runs and all(r is not None and r.running for r in runs) for _p, runs in _hdr_p0.values()))
print("RESULT check_2c_step0=" + ("PASS" if ok else "FAIL"), {k: round(p, 3) for k, (p, _r) in _hdr_p0.items()})
