"""Producer half of health_texts.mjs: the reason codes production emits for four installs, as JSON on stdout.
Run by health_texts.mjs. Hooks thermal_model:probe_install, accuracy:cop_observability, InstallCapability.cop_sample,
accuracy:MeasuredCop.judge_floor, learner_progress:learner_progress."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, json; sys.path.insert(0, "."); sys.path.insert(0, "tests"); import harness  # noqa: F401,E402
from custom_components.heatpump_optimizer import accuracy as ac, const, learner_progress as lp, thermal_model as tm  # noqa: E402
P = "--perturb" in sys.argv
flow = {k: f"sensor.{i}" for i, k in enumerate(tm.FLOW_HEAT_KEYS)} | {const.CONF_POWER_ENTITY: "sensor.p"}
if P: flow[const.CONF_THERMAL_POWER_ENTITY] = "sensor.heat_meter"
cap = tm.probe_install(flow)
obs = ac.cop_observability(electric=cap.cop_electric(), measured_heat=cap.measured_heat, estimated=cap.cop_estimated, sensor=cap.cop_sensor)
inputs = lp.LearnerInputs(enabled=True, samples=10, **{k: None for k in lp.LearnerInputs.__dataclass_fields__ if k not in ("enabled", "samples")})
frozen = lp.learner_progress(inputs, ("stale:indoor_temp_entity" if P else "ventilation", None))
json.dump({"flow_heat": cap.flow_heat, "has_heat_meter": bool(flow.get(const.CONF_THERMAL_POWER_ENTITY) or flow.get(const.CONF_HEAT_ENERGY_ENTITY)),
  "observability": obs, "no_heat": None if cap.cop_sample(None, False) is not None else ac.COP_REFUSED_NO_HEAT if hasattr(ac, "COP_REFUSED_NO_HEAT") else "no_heat_reading",
  "experiment": ac.MeasuredCop.judge_floor(2.0, 1.0 if P else 2.0, tm.ThermalParameters(), None, True), "asked": 2.0, "drawn": 1.0 if P else 2.0, "frozen": frozen}, sys.stdout, default=str)
