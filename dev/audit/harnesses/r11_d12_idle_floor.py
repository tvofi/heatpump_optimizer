"""R11-D12-idle-floor: an idle meter reading above ``RUNNING_FLOOR_KW`` through
``draw_range``'s classifier on each control surface, measured on one tree.

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/r11_d12_idle_floor.py

Synthetic; no private data. Survey gap G5 of the round-11 D12 survey. One
install per row of the combination matrix: control surface x idle draw x
power meter. Each folds a day of 48 half-hour intervals through
``draw_range.fold``: 24 the plan asked nothing of, metered at the idle draw,
then 24 the plan asked 1.5 kW of space whose meter still read the idle draw
(the pump's own controller holding the compressor off). The flow-set-point
surface holds its command at the gate while nothing is asked and at mid range
while space is asked; every other surface has no flow command. Each surface is
an entry configuration, and where ``fold`` takes ``plan_idle`` it is the
coordinator's own reading, ``not thermal_model.flow_setpoint_driven(config)``;
a tree without it takes the gate rule alone. ``power``: a flow set-point the
arbiter only observes (duty mode ``observe``), so no write commands the draw.

Printed per row: the learned idle draw (``DrawRange.idle_kw``), the space draw
booked for one idle reading (``space_draw_kw``, ``-`` with no meter), and the window's running samples
and how many of them ``_evidence`` keeps. A row whose idle reading is classed
running books the idle draw and keeps its samples. Null controls: an idle draw
of 0.15 kW books 0.0 and keeps nothing on every surface, and with no meter
nothing is learned or kept anywhere. Exits 1 where a null control fails.
"""
from __future__ import annotations

import inspect
import sys
from types import SimpleNamespace

from heatpump_optimizer import const as c
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.pump_arbiter import FlowCommand
from heatpump_optimizer.thermal_model import flow_setpoint_driven

PARAMS = SimpleNamespace(min_electrical_power=0.8, max_electrical_power=3.0)
GATE = FlowCommand(25.0, 25.0, 55.0)
MID = FlowCommand(40.0, 25.0, 55.0)
_CONTROL = {c.CONF_PUMP_DUTY_MODE: "control"}
SURFACES = {
    "switch": {**_CONTROL, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"},
    "space_setpoint": {**_CONTROL, c.CONF_SPACE_SETPOINT_ENTITY: "climate.hp", c.CONF_SPACE_SETPOINT_UNIT: "indoor"},
    "heat_curve": {**_CONTROL, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"},
    "frequency": {**_CONTROL, c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: "control",
                  c.CONF_SPACE_SETPOINT_ENTITY: "number.flow", c.CONF_SPACE_SETPOINT_UNIT: "flow"},
    "power": {c.CONF_PUMP_DUTY_MODE: "observe", c.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
              c.CONF_SPACE_SETPOINT_UNIT: "flow"},
    "flow_setpoint": {**_CONTROL, c.CONF_SPACE_SETPOINT_ENTITY: "number.flow", c.CONF_SPACE_SETPOINT_UNIT: "flow"},
}
HALF_HOUR_S = 1800.0


def run(surface: str, idle_kw: float, metered: bool) -> tuple:
    draw = dr.DrawRange()
    flow = flow_setpoint_driven(SURFACES[surface])
    extra = {"plan_idle": not flow} if "plan_idle" in inspect.signature(dr.fold).parameters else {}
    for i in range(48):
        asked = 0.0 if i < 24 else 1.5
        command = (GATE if asked == 0.0 else MID) if flow else None
        dr.fold(
            draw, idle_kw if metered else None, (asked, 0.0), PARAMS,
            frozen=False, distorted=False, defrost=False, command=command,
            span=dr.Span(i * HALF_HOUR_S, (i + 1) * HALF_HOUR_S), **extra,
        )
    booked = dr.space_draw_kw(draw, idle_kw if metered else None, (1.0, 0.0), shared=False, space_served=True)
    return draw.idle_kw(), booked, len(draw.samples), len(draw._evidence())


def main() -> int:
    print("surface         idle_kw meter  learned_idle  booked_kw  samples  evidence")
    ok = True
    for surface in SURFACES:
        for idle_kw in (0.15, 0.40):
            for metered in (True, False):
                learned, booked, samples, evidence = run(surface, idle_kw, metered)
                print(f"{surface:15s} {idle_kw:7.2f} {str(metered):6s} {str(learned):13s} "
                      f"{'-' if booked is None else f'{booked:.2f}':>9s} {samples:8d} {evidence:9d}")
                if idle_kw == 0.15 and metered and (booked != 0.0 or evidence):
                    ok = False
                if not metered and (learned is not None or samples or booked is not None):
                    ok = False
    print("null controls: PASS" if ok else "null controls: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
