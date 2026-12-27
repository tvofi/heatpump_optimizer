#!/usr/bin/env python3
"""The wood plant's detector over the D12 matrix rows Part A reaches (R11-D12-wood-plant).

Design 3047aee6 (approved at 7a6cec5d) section 8, Part A:

    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_plant.py [--perturb outlet|backup]

Instrumented symbols: ``external_heat.ExternalHeatDetector.update`` and, where
the tree has it, ``external_heat.refused_rises``, which turns the pump's own
electric heat, a disinfection program and an observed cooling mode into the
observation's two refusal flags. Without it (the merge base) every row is
built with no flag, as the coordinator built it there.

Synthetic observations, no coordinator: the detector's law reads no layout,
so a folded layout's row is the 4-way row's observation with the level its
layout supplies. ``mix`` rows hold a fire by the entity override and print
the share. Rows under ``rise`` run three samples 20 minutes apart with no override,
no meter and nothing commanded (the compressor reads off), a tank rising
3 degC/h, and print whether the third activates. Wood tank 1000 L.

Rows: ``RESULT row=<n>:<name> active= displacement= free_heat_kw=
wood_energy_kwh= no_mix=`` (``no_mix`` counts evidence lines that name no mix).

Perturbations, each moving one row alone: ``outlet`` steps row 9's outlet from
80.0 to 77.0, inside wood top 75 + WOOD_TANK_MIN_MARGIN, so its share returns;
``backup`` reads row 18's backup heater False, so its buffer rise activates.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components"]

from heatpump_optimizer import external_heat as eh  # noqa: E402
from heatpump_optimizer import pump_mode  # noqa: E402
from heatpump_optimizer.pump_signals import PumpElectricHeat, PumpSignals  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
T0 = datetime(2026, 12, 6, 6, 0, tzinfo=timezone.utc)
REFUSED_RISES = getattr(eh, "refused_rises", None)


def _flags(signals, disinfecting=None):
    return {} if REFUSED_RISES is None else REFUSED_RISES(signals, disinfecting)


def mix(outlet=55.0, hp=45.0, top=70.0, bottom=58.0):
    det = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0))
    return det.update(eh.ExternalHeatObservation(now=T0, override=True, outlet_temp=outlet, wood_top=top,
                                                 wood_bottom=bottom, hp_tank_temp=hp, space_demand_kw=4.0))


def rise(dhw=0.0, buffer=0.0, signals=None, disinfecting=None, dhw_probe=True):
    det = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0))
    for i in range(3):
        st = det.update(eh.ExternalHeatObservation(
            now=T0 + timedelta(minutes=20 * i), dhw_temp=45.0 + dhw * i / 3.0 if dhw_probe else None,
            buffer_temp=35.0 + buffer * i / 3.0, **_flags(signals or PumpSignals(), disinfecting)))
    return st


def row(name, st):
    energy = "None" if st.wood_energy_kwh is None else f"{st.wood_energy_kwh:.2f}"
    no_mix = sum("no mix" in e for e in st.evidence)
    print(f"RESULT row={name} active={st.active} displacement={st.displacement:.3f} "
          f"free_heat_kw={st.free_heat_kw:.3f} wood_energy_kwh={energy} no_mix={no_mix}")


cool = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_COOL], mode_observed=True)
row("1:4way-model-buffer-outlet-pair-dhw", mix())
row("2:as1-hp-from-model", mix(hp=43.0))
row("3:as1-top-only", mix(bottom=None))
row("4:folded-buffer-outlet-pair", mix())
row("5:folded-no-buffer-probe", mix(hp=None))
row("6:no-outlet", mix(outlet=None))
row("7:no-wood-probes", mix(top=None, bottom=None))
row("8:wood-top-is-buffer-probe", mix(hp=70.0))
row("9:outlet-above-top-margin", mix(outlet=77.0 if PERTURB == "outlet" else 80.0, hp=45.0, top=75.0, bottom=None))
row("10:coil-only-dhw-no-outlet", rise(dhw=3.0))
row("11:no-dhw-buffer-only", rise(buffer=3.0, dhw_probe=False))
row("14a:booster-dhw-rise", rise(dhw=3.0, signals=PumpSignals(electric_heat=PumpElectricHeat(dhw_booster=True))))
row("14b:disinfection-dhw-rise", rise(dhw=3.0, disinfecting=True))
row("14c:booster-buffer-rise", rise(buffer=3.0, signals=PumpSignals(electric_heat=PumpElectricHeat(dhw_booster=True))))
row("18a:backup-buffer-rise", rise(buffer=3.0, signals=PumpSignals(
    electric_heat=PumpElectricHeat(backup_heater=PERTURB != "backup"))))
row("18b:backup-dhw-rise", rise(dhw=3.0, signals=PumpSignals(electric_heat=PumpElectricHeat(backup_heater=True))))
row("19a:cooling-buffer-rise", rise(buffer=3.0, signals=cool))
row("19b:cooling-dhw-rise", rise(dhw=3.0, signals=cool))
