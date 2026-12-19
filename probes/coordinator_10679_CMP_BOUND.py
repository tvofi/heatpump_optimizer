"""Probe: coordinator.py:10679 CMP_BOUND (record_setpoint_override, 'mean_price > 1e-6' -> '>= 1e-6').

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/coordinator_10679_CMP_BOUND.py
Instrumented: HeatPumpOptimizerCoordinator.record_setpoint_override on a duck-typed coordinator
  whose published price rows are [{"total": 1e-6}] (mean exactly 1e-6, the one value where the arms
  differ), current spot 0.30, plan setpoint 21.0, the user requesting 22.0; the learner is the real
  comfort_learning.ComfortLearner. Metric keys: relative = OverrideEvent.relative_price recorded;
  evidence / learned_weight / overrides = the learner after one override (learned_weight feeds the
  optimizer's comfort_weight via _apply_comfort_weight, stubbed here).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer.comfort_learning import ComfortLearner  # noqa: E402

F = "custom_components/heatpump_optimizer/coordinator.py"
L = 10679
OLD = "        relative = spot / mean_price if spot is not None and mean_price > 1e-6 else 1.0"
ARMS = {"orig": None, "mutant": OLD.replace("mean_price > 1e-6", "mean_price >= 1e-6"), "null": OLD + "  # probe-null"}

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    learner = ComfortLearner()
    seen = []
    real = learner.record_override

    def rec(ev, real=real):
        seen.append(ev.relative_price)
        return real(ev)
    learner.record_override = rec
    fake = types.SimpleNamespace(
        _config=types.SimpleNamespace(comfort_learning_enabled=True),
        _current_action={"setpoint": 21.0},
        _prices=[{"total": 1e-6}],
        _current_spot_price=lambda: 0.30,
        _comfort_learner=learner,
        _current_state=types.SimpleNamespace(room_temperature=20.5),
        _apply_comfort_weight=lambda: None,
    )
    mod.HeatPumpOptimizerCoordinator.record_setpoint_override(fake, 22.0)
    print(f"RESULT {arm}.relative={seen[0]!r}")
    print(f"RESULT {arm}.evidence={learner.evidence!r} learned_weight={learner.learned_weight!r} overrides={learner.overrides}")
