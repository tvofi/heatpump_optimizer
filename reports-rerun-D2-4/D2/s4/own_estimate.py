"""D2.M5 power-entity-own-estimate: what a power entity that is the pump's own estimate teaches, beside a real heat meter.

Metric: learned evidence after 200 folded 30 min intervals: COP scale samples, measured-COP baseline samples, capacity buckets.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/own_estimate.py
Expected: exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: ThermalLearning._learn_cop, thermal_model.probe_install, thermal_model.heat_loss_basis.
Perturbation: --meter declares heat_pump_power_source=meter on the estimated entity; its baseline and capacity counts must rise.
"""
import _pin
from _pin import result, close
import sys
from datetime import datetime, timedelta, timezone
import _coord
from harness import learners_of
from heatpump_optimizer import thermal_model as tm
def arm(name, ent, **kw):
    c = _coord.coord(indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out", dhw_enabled=False, capacity_curve_enabled=True,
                     heat_pump_power_entity=ent, heat_pump_thermal_power_entity="sensor.heat_meter", **kw)
    L = learners_of(c); t = datetime(2026, 1, 5, tzinfo=timezone.utc); p = c._thermal_params
    for i in range(200):
        t += timedelta(minutes=30); _coord.freeze(t)
        c._current_state = tm.ThermalState(room_temperature=21.0, outdoor_temperature=8.0)
        c._pipeline.hub.run_action({"power": p.max_electrical_power, "dhw_power": 0.0}); c._measured_power = p.max_electrical_power * .75
        L.flow_bias.heat_output_kw = p.max_electrical_power * tm.ThermalModel(tm.ThermalParameters()).compute_cop(8.0)
        L._learn_cop(c._accuracy.draw)
    _coord.freeze(None); cap = tm.probe_install(c._config)
    result(f"{name}.cop_scale", round(L.cop_scale, 3), f"samples={L.cop_samples} last_refusal={L.measured_cop.refusal}")
    result(f"{name}.measured_baseline_samples", sum(int(v[1]) for v in L.cop_baseline.values())); result(f"{name}.capacity_buckets", len(L.capacity_envelope))
    result(f"{name}.cop_estimated", cap.cop_estimated); result(f"{name}.heat_loss_basis", tm.heat_loss_basis(c._config, True))
arm("metered", "sensor.pump_meter")
arm("pump_estimate", "sensor.pump_estimated_power", **({"heat_pump_power_source": "meter"} if "--meter" in sys.argv else {}))
close()
