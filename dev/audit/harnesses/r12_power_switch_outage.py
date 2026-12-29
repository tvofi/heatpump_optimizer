#!/usr/bin/env python3
"""R12-OWNER-POWER-SWITCH-ON-STOP: a pump left off against one handed back, over the D12 rows.

Home Assistant stops while the optimizer holds the heat pump's power switch off.
Arm ``left``: the pump stays off for as long as Home Assistant is down. Arm
``back``: the stop turns it on, so the pump's own thermostats run it. Both arms
end the day on the pump's own thermostats. Every row of the covering array of
``tests/generality_matrix.py`` is run for four hours of the stop and four
lengths of the outage.

The plant is this file's own: a room and a slab as two lumped masses, a stirred
hot-water tank, a COP linear in the outdoor and the flow temperature, 5-minute
explicit steps. It takes the house's numbers from the row and no physics from
``thermal_model``. The pump's own control is a heat curve that ends the slab's
charge at the temperature carrying the loss, and heats no rooms on a day whose
mean outdoors is 15 °C or more. It has one heated room: zones, valves, a buffer, a wood tank
and a second heat source are not in it, and each adds heat to both arms alike.

One number per run: the bill, plus the comfort terms with the product's weights
(``optimizer._COMFORT_FLOOR_L1``, ``_COMFORT_PULL_SINGLE_ZONE``, ``comfort_weight``), less
the stores' end heat at what it costs to make again. Hot water is not bought
with money: the hours a tap runs below the row's minimum are counted apart, and
``nothing_missed`` counts the dearer rows where the pump left off missed neither
hot water nor the room's minimum.

``--null`` runs arm ``back`` against itself. Every difference is then 0.

RESULT rows=73 count
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import sys
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(Path(__file__))
sys.path[:0] = [str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT)]

import generality_matrix as gm  # noqa: E402

from heatpump_optimizer import optimizer as product  # noqa: E402

DT_H = 1.0 / 12.0
STARTS_H = (0, 6, 12, 18)
OUTAGES_H = (0.25, 2.0, 8.0, 24.0)
WATER_KWH_PER_L_K = 0.001163


class House:
    """One row's numbers, and its day of weather and prices repeated."""

    def __init__(self, row, spec) -> None:
        cfg = gm.row_to_config(row, spec)
        p = gm.ThermalParameters.from_config(cfg)
        oc = gm.OptimizationConfig.from_mapping(cfg)
        self.ua, self.c_room, self.c_slab, self.k_slab = (
            p.house_heat_loss_base, p.room_thermal_mass, p.slab_thermal_mass, p.slab_heat_transfer)
        # Emitters that carry the house's own loss at 35 K of frost with the slab 20 K over the room.
        self.k_slab = max(self.k_slab, self.ua * 35.0 / 20.0)
        self.p_max, self.gains = p.max_electrical_power, p.internal_gains
        self.c_tank = p.dhw_tank_volume * WATER_KWH_PER_L_K
        self.tank_set, self.tank_min, self.inlet = p.dhw_setpoint, p.dhw_min_temp, p.dhw_inlet_temp
        self.draw = [v * WATER_KWH_PER_L_K * p.dhw_daily_consumption / sum(p.dhw_hourly_draw_pattern)
                     for v in p.dhw_hourly_draw_pattern]
        self.low, self.high, self.target, self.weight = oc.min_temp, oc.max_temp, oc.target_temp, oc.comfort_weight
        self.price = [float(v) for v in gm.prices(row["price_shape"], gm.SMOKE_START)]
        self.out = [float(v) for v in gm.weather(row["climate"], gm.SMOKE_START)[0]]
        self.season = sum(self.out) / len(self.out) < 15.0  # a pump's own heating stop, by the day's mean outdoors

    def cop(self, outdoor: float, flow: float) -> float:
        return min(6.0, max(1.2, 3.4 + 0.08 * (outdoor - 7.0) - 0.06 * (flow - 35.0)))

    def run(self, start_h: int, outage_h: float, back: bool) -> tuple[float, float, float]:
        """(bill + comfort - end heat, hours a tap ran cold, hours under the minimum) over 24 h from the stop."""
        room, slab, tank = self.target - 0.5, self.target + 0.5, self.tank_set - 5.0
        bill = comfort = cold = under = 0.0
        heating_water = False
        for n in range(round(24.0 / DT_H)):
            hour = (start_h + n * DT_H) % 24.0
            outdoor, price = self.out[int(hour * 4)], self.price[int(hour * 4)]
            on = back or n * DT_H >= outage_h
            heating_water = on and (tank < self.tank_set - 7.0 or (heating_water and tank < self.tank_set))
            power, heat_room, heat_tank = 0.0, 0.0, 0.0
            if heating_water:
                power = self.p_max
                heat_tank = power * self.cop(outdoor, self.tank_set)
            elif on and self.season:  # the pump's own heat curve: the slab held where it carries the loss
                want = max(0.0, self.ua * (self.target - outdoor) - self.gains + 2.0 * (self.target - room))
                want = max(0.0, min(want, (self.target + want / self.k_slab - slab) * self.c_slab / DT_H + want))
                cop = self.cop(outdoor, 35.0 + max(0.0, 7.0 - outdoor) * 0.5)
                heat_room = min(want, self.p_max * cop)
                power = heat_room / cop
            drawn = self.draw[int(hour)] * (tank - self.inlet) / (self.tank_set - self.inlet)
            flux = self.k_slab * (slab - room)
            slab += DT_H * (heat_room - flux) / self.c_slab
            room += DT_H * (flux + self.gains - self.ua * (room - outdoor)) / self.c_room
            tank = max(self.inlet, tank + (DT_H * heat_tank - DT_H * drawn - DT_H * 0.003 * (tank - 20.0)) / self.c_tank)
            bill += price * power * DT_H
            below, above = max(0.0, self.low - room), max(0.0, room - self.high)
            step = 10.0 * (below ** 2 + above ** 2) + product._COMFORT_FLOOR_L1 * (below + above)
            step += product._COMFORT_PULL_SINGLE_ZONE * (room - self.target) ** 2
            comfort += self.weight * step * DT_H / gm.DT  # the product's terms are per 15-minute step
            cold += DT_H * (tank < self.tank_min and self.draw[int(hour)] > 0.0)
            under += DT_H * (below > 0.0)
        again = sorted(self.price)[len(self.price) // 4]  # what the heat costs to make again: the cheap quarter
        mean_out = sum(self.out) / len(self.out)
        stored = (self.c_room * room + self.c_slab * slab) / self.cop(mean_out, 35.0)
        stored += self.c_tank * tank / self.cop(mean_out, self.tank_set)
        return bill + comfort - again * stored, cold, under


def main(argv: list[str]) -> int:
    null = "--null" in argv
    axes, _totals, spec = gm.load_population()
    rows = gm.generate_covering_array(axes)
    houses = [House(row, spec) for row in rows]
    print(f"RESULT rows={len(rows)} count")
    for outage in OUTAGES_H:
        diffs, cold, under, dry = [], 0, 0, set()
        for i, house in enumerate(houses):
            runs = [(house.run(h, outage, null), house.run(h, outage, True)) for h in STARTS_H]
            diffs.append((sum(b[0] - a[0] for a, b in runs) / len(runs), i))
            if any(a[1] > b[1] + 1e-9 or a[2] > b[2] + 1e-9 for a, b in runs):
                dry.add(i)  # arm ``left`` misses hot water, or the minimum, that arm ``back`` keeps
            cold += sum(b[1] > a[1] + 1e-9 for a, b in runs)
            under += sum(b[2] > a[2] + 1e-9 for a, b in runs)
        worse = [(round(d, 2), i, rows[i]["climate"], rows[i]["price_shape"], rows[i]["house_size"])
                 for d, i in sorted(diffs, reverse=True) if d > 1e-9]
        paid = [item for item in worse if item[1] not in dry]
        mid = sorted(d for d, _i in diffs)[len(diffs) // 2]
        tag = f"{outage:g}h".replace(".", "_")
        print(f"RESULT worse_{tag}={len(worse)} count")
        print(f"RESULT worse_{tag}_nothing_missed={len(paid)} count")
        print(f"RESULT median_{tag}={mid:.3f} currency")
        print(f"RESULT more_cold_tap_{tag}={cold} runs")
        print(f"RESULT more_under_minimum_{tag}={under} runs")
        for item in paid[:12]:
            print("  worse, nothing missed:", *item)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
