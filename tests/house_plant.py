#!/usr/bin/env python3
"""Shared independent thermal plant for whole-house setup and closed-loop checks.

Taken from ``853350e6f2b362047bb14d9a3379c612daa2a6e6:proto/loop.py``
(``class Plant``) with the ``House`` repairs of
``r12_slow_device_cycles.py`` (``handoff/r12-owner-slow-device-fallback``,
``019f403f1567e6a8eb37391b40ba30e9f9c1cb52``) and the wood-coil / direct-slab
/ 4-way return options of ``dev/audit/harnesses/r12_circulation_tank_stop.py``
(``handoff/r12-owner-circulation-planning``, ``430315d20859764198ad6fdb3a10942b1e1a1c5b``;
verdict ``55079a21`` cited ``c1ed98e9`` before the branch merged ``60032bc8``).

Designed to be imported (not copied) by ``tests/setup_outcomes.py``,
``R12-OWNER-SLOW-DEVICE-FALLBACK``, and
``dev/audit/harnesses/r12_circulation_tank_stop.py``.

Usage:
    PYTHONPATH=tests/hastub python3 tests/house_plant.py --self-test
"""
from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from heatpump_optimizer import const as C, tank_memory, thermal_model as TM, valve_store  # noqa: E402

WATER_KWH_PER_L_K = 1.163e-3
DEFAULT_START_DATE = datetime(2026, 1, 15)


def household_draw_profile(
    cfg: Mapping[str, Any],
    p: TM.ThermalParameters,
    seed: int = 1,
) -> tuple[np.ndarray, np.ndarray]:
    """Build a household's 96-step (15 min) DHW draw table (kW) and demand mask.

    Replaces the fixed ``2.2 kW`` draw block from ``proto/loop.py`` with the
    household's own pattern from ``ThermalModel(p).dhw_draw_rates``, scaled to
    ``dhw_daily_consumption`` with up to ±15 % seed jitter.
    """
    if not bool(p.dhw_enabled):
        zeros = np.zeros(96, dtype=float)
        return zeros, zeros > 0
    d = np.asarray(TM.ThermalModel(p).dhw_draw_rates(np.arange(96) / 4.0), dtype=float)
    total = float(d.sum())
    if total > 0.0:
        daily_litres = float(cfg.get(C.CONF_DHW_DAILY_CONSUMPTION, C.DEFAULT_DHW_DAILY_CONSUMPTION))
        jitter = 1.0 + float(np.random.default_rng(seed + 50).uniform(-0.15, 0.15))
        d = d * (daily_litres * WATER_KWH_PER_L_K * 35.0 * 4.0 / total) * jitter
    max_d = float(d.max())
    wants = (d > 0.5 * max_d) if max_d > 0.0 else (d > 0.0)
    return d, wants


class Plant:
    """Two-node stores, a mixing valve, one or two zones, and a slab.

    Parameters are jittered up to ±15 % relative to the planner's
    ``ThermalParameters`` so tests do not grade the planner against itself.
    ``balance_mode="excess"`` (default, slow-device repair) draws mixing-return
    heat from stores proportionally to ``max(0, T_bottom - min(zone))``;
    ``balance_mode="equal_back"`` (circulation-harness option) sends equal flow
    through every store bottom so a cold bottom is warmed instead of drawn on.

    A combi store is the two parts ``ThermalParameters`` reads the setup as:
    taps empty the upper part, the rooms' circuit reaches only the lower one,
    and a hot-water charge warms the lower one by ``dhw_charge_below``.
    """

    def __init__(
        self,
        c: Mapping[str, Any],
        p: TM.ThermalParameters,
        four_way: bool,
        real_emitters: bool,
        seed: int,
        tank: float,
        *,
        coil: bool = True,
        balance_mode: str = "excess",
        draw: np.ndarray | None = None,
    ) -> None:
        if balance_mode not in ("excess", "equal_back"):
            raise ValueError(f"unknown balance_mode: {balance_mode!r}")
        rng = np.random.default_rng(seed)

        def j(x: float) -> float:
            return float(x) * (1.0 + float(rng.uniform(-0.15, 0.15)))

        self.p = p
        self.four = bool(four_way)
        self.two = bool(p.two_zone_enabled)
        self.n = 2 if self.two else 1
        self.balance_mode = balance_mode
        self.wood_on = bool(c.get(C.CONF_WOOD_FURNACE_ENABLED) or p.wood_tank_configured)
        self.combi = bool(p.one_store)
        self.has_dhw = bool(p.dhw_enabled)
        self.direct = bool(p.slab_fed_direct)
        if self.two:
            self.ua_out = [j(p.upper_floor_heat_loss), j(p.lower_floor_heat_loss)]
            self.c_air = [j(p.upper_floor_thermal_mass), j(p.lower_floor_thermal_mass)]
        else:
            self.ua_out = [j(p.heat_loss_coefficient)]
            self.c_air = [j(p.room_thermal_mass)]
        ua = tuple(c.ua for c in valve_store.emitter_circuits(p)[:2]) if self.two else (0.0, valve_store.valve_ua(p))
        loss = sum(self.ua_out)
        if real_emitters:
            ua = (
                (self.ua_out[0] * 36.0 / 34.0 * 1.2, self.ua_out[1] * 36.0 / 14.0 * 1.2)
                if self.two
                else (0.0, loss * 36.0 / 14.0 * 1.2)
            )
        self.ua = [j(u) for u in ua]
        self.k_slab = j(p.slab_heat_transfer)
        self.c_slab = j(p.slab_thermal_mass)
        self.k_z = 0.25
        self.mcp = max(0.2, loss * 36.0 / 8.0)  # circuit water, kW/K
        vol = [p.buffer_tank_volume] + ([p.wood_tank_volume] if p.wood_tank_configured else [])
        self.c = [max(v, 1.0) * WATER_KWH_PER_L_K / 2.0 for v in vol]
        self.c_hot_part = p.dhw_tank_thermal_mass
        if self.combi:
            self.c[0] = p.buffer_tank_thermal_mass
        self.hot_store = p.dhw_store
        self.S = [[float(tank), float(tank) - 5.0] for _ in vol]
        self.T = [21.0] * self.n
        self.slab = 22.0
        self.dhw = 50.0
        self.c_dhw = max(p.dhw_tank_volume, 50.0) * WATER_KWH_PER_L_K
        self.area = float(c.get(C.CONF_WINDOW_AREA, C.DEFAULT_WINDOW_AREA))
        self.missed = 0.0
        self.top_max = float(p.buffer_max_temp)
        # Drawn last so earlier RNG draws stay aligned with proto/loop.py.
        self.coil = (
            min(1.0, j(TM.DHW_WOOD_COIL_EFFECTIVENESS))
            if (coil and p.dhw_coil_active)
            else 0.0
        )
        if draw is None:
            self.draw, self.wants = household_draw_profile(c, p, seed)
        else:
            self.draw = np.asarray(draw, dtype=float)
            max_d = float(self.draw.max()) if self.draw.size else 0.0
            self.wants = (self.draw > 0.5 * max_d) if max_d > 0.0 else (self.draw > 0.0)

    def caps(self, k: int) -> tuple[float, float]:
        """Heat capacity of store ``k``'s upper and lower part, kWh/K."""
        return (self.c_hot_part if self.combi and k == 0 else self.c[k]), self.c[k]

    def hot_water_ask(self, p_max: float) -> float:
        """What the pump's own thermostat puts into hot water, kW."""
        t, want = (self.S[0][0], self.p.dhw_tank_setpoint) if self.combi else (self.dhw, 50.0)
        return min(p_max, 2.0) if self.has_dhw and t < want else 0.0

    def cop(self, out: float, t: float) -> float:
        return float(np.clip(3.4 + 0.05 * out - 0.03 * (t - 40.0), 1.6, 5.5))

    def step(
        self,
        on: bool,
        q_el: float,
        q_dhw: float,
        out: float,
        so: float,
        hour: float,
        set_t: float,
        dt: float,
    ) -> float:
        """Advance the plant by ``dt`` hours. ``set_t`` is the valve's indoor target."""
        reach = [x[1] if self.combi and k == 0 else x[0] for k, x in enumerate(self.S)]
        top = max(reach)
        hot = int(np.argmax(reach))
        part = 1 if self.combi and hot == 0 else 0
        q = [0.0, 0.0]
        warm = max(self.T)
        ask = warm + 12.0 * (set_t - warm) + 2.0
        if on:
            low = float(np.mean([x[1] for x in self.S]))
            flow = min(top, ask)
            node = 0
            if self.four and low > flow:
                flow, node = low, 1
            zone = [self.T[0], self.slab]
            q = [
                self.ua[0] * max(0.0, flow - zone[0]) if self.two else 0.0,
                self.ua[1] * max(0.0, (top if self.direct else flow) - zone[1]),
            ]
            cap = self.mcp * max(0.0, flow - min(zone)) * 0.9 if not self.direct else 1e9
            tot = sum(q)
            if tot > cap > 0.0:
                q = [x * cap / tot for x in q]
                tot = cap
            if tot > 1e-9:
                ret = max(flow - tot / self.mcp, min(zone))
                if node == 0:
                    x, c = self.S[hot], self.c[hot]
                    m = min(tot / max(x[part] - ret, 1.0), 0.8 * c / dt)
                    got = m * (x[part] - ret)
                    if part == 0:
                        x[0] = x[0] + m * (x[1] - x[0]) * dt / c
                    x[1] = x[1] + m * (ret - x[1]) * dt / c
                    q = [y * got / tot for y in q]
                elif self.balance_mode == "equal_back":
                    if self.direct:
                        self.S[hot][part] -= q[1] * dt / self.c[hot]
                        tot = q[0]
                    back = flow - tot / self.mcp
                    for x, c in zip(self.S, self.c):
                        x[1] += self.mcp / len(self.S) * (back - x[1]) * dt / c
                else:
                    if self.direct:
                        self.S[hot][part] -= q[1] * dt / self.c[hot]
                        tot = q[0]
                    ex = [max(0.0, x[1] - min(zone)) for x in self.S]
                    denom = max(sum(ex), 1e-9)
                    for x, c, e in zip(self.S, self.c, ex):
                        x[1] -= tot * e / denom * dt / c
        heat = q_el * self.cop(out, self.S[0][1])
        self.S[0][1] += heat * dt / self.c[0]
        if self.wood_on and 17.0 <= hour < 21.0:
            self.S[-1][1] += 7.0 * dt / self.c[-1]
        draw = float(self.draw[int(hour * 4.0) % len(self.draw)]) if (self.has_dhw and len(self.draw)) else 0.0
        if self.combi:
            x, below = self.S[0], self.p.dhw_charge_below
            if draw > 0.0:
                self.missed += dt * float(self.hot_store.tap_temp_for_store(x[0]) < self.p.dhw_min_temp)
            charge = q_dhw * self.cop(out, x[0])
            x[0] += (charge * (1.0 - below) - draw) * dt / self.c_hot_part
            x[1] += charge * below * dt / self.c[0]
        elif self.has_dhw:
            if draw > 0.0:
                self.missed += dt * float(self.dhw < 43.0)
            if self.coil and draw > 0.0:
                w = self.S[-1]
                got = draw * min(1.0, self.coil * max(0.0, sum(w) / 2.0 - 10.0) / 45.0)
                w[0] -= got / 2.0 * dt / self.c[-1]
                w[1] -= got / 2.0 * dt / self.c[-1]
                draw -= got
            self.dhw += (q_dhw * self.cop(out, self.dhw) - draw - 0.002 * (self.dhw - 20.0)) * dt / self.c_dhw
        for k, x in enumerate(self.S):
            up, low = self.caps(k)
            x[0] -= 0.0015 * (x[0] - 18.0) * dt / up
            x[1] -= 0.0015 * (x[1] - 18.0) * dt / low
            if x[1] > x[0]:
                x[0] = x[1] = (up * x[0] + low * x[1]) / (up + low)
            x[0], x[1] = min(x[0], 95.0), min(x[1], 95.0)
        q_s = self.k_slab * (self.slab - self.T[-1])
        self.slab += (q[1] - q_s) * dt / self.c_slab
        prev_t = list(self.T)
        for z in range(self.n):
            g = (
                (q[0] if z == 0 and self.two else 0.0)
                + (q_s if z == self.n - 1 else 0.0)
                + (0.3 + so * self.area * 2.5e-4) / self.n
                + (self.k_z * (prev_t[1 - z] - prev_t[z]) if self.two else 0.0)
            )
            self.T[z] += (g - self.ua_out[z] * (prev_t[z] - out)) * dt / self.c_air[z]
        return heat

    def held(self) -> float:
        """Total thermal energy held above 0 °C across stores, slab, rooms, and DHW tank (kWh)."""
        return (
            sum(c * t for k, x in enumerate(self.S) for c, t in zip(self.caps(k), x))
            + self.c_slab * self.slab
            + sum(c * t for c, t in zip(self.c_air, self.T))
            + (self.c_dhw * self.dhw if self.has_dhw and not self.combi else 0.0)
        )


class House(Plant):
    """Shared plant extended for storeless houses and direct secondary heat."""

    def __init__(
        self,
        c: Mapping[str, Any],
        p: TM.ThermalParameters,
        seed: int,
        tank: float,
        *,
        coil: bool = True,
        balance_mode: str = "excess",
    ) -> None:
        super().__init__(
            c,
            p,
            p.topology_layout == C.TOPOLOGY_TWO_TANK_4WAY,
            False,
            seed,
            tank,
            coil=coil,
            balance_mode=balance_mode,
        )
        self.store = bool(p.buffer_is_store or p.one_store)
        self.share = float(p.radiator_power_fraction) if self.two else 0.0
        if not self.store:
            self.c = [0.05] + self.c[1:]
            self.S[0] = [30.0, 30.0]

    def minute(
        self,
        q_el: float,
        q_dhw: float,
        extra: float,
        out: float,
        so: float,
        hour: float,
        set_t: float,
    ) -> None:
        """Advance one minute, handling both store-buffered and direct houses."""
        dt = 1.0 / 60.0
        extra_kwh = extra * dt
        if self.store:
            self.S[0][1 if self.combi else 0] += extra_kwh / self.c[0]
            self.step(True, q_el, q_dhw, out, so, hour, set_t, dt)
        else:
            heat = q_el * self.cop(out, 35.0) * dt + extra_kwh
            self.T[0] += self.share * heat / self.c_air[0]
            self.slab += (1.0 - self.share) * heat / self.c_slab
            self.step(bool(self.wood_on), 0.0, q_dhw, out, so, hour, set_t, dt)


def settle(s: House, p_max: float, ot: np.ndarray, so: np.ndarray, target: float) -> None:
    """A day on the pump's own thermostat."""
    for q in range(96):
        q_el = p_max if min(s.T) < target - 0.3 else (0.4 * p_max if min(s.T) < target else 0.0)
        q_dhw = s.hot_water_ask(p_max)
        for mn in range(15):
            q_el_m = 0.0 if (s.store and max(x[0] for x in s.S) >= s.top_max) else q_el
            s.minute(q_el_m, q_dhw, 0.0, float(ot[q % len(ot)]), float(so[q % len(so)]), q / 4.0 + mn / 60.0, target)


class FollowedDay:
    """A house that lives a day with what its devices ask of the pump, and is measured by its own sensors.

    The plant is not the planner's (``Plant``): what comes of a plan is read off this house, not off the plan.
    """

    def __init__(self, cfg: Mapping[str, Any], p: TM.ThermalParameters, climate: str, target: float, *, seed: int = 1) -> None:
        from profiles import weather

        self.cfg, self.p, self.target = cfg, p, target
        self.ot, _, _, self.so = (np.asarray(x, dtype=float) for x in weather(climate, DEFAULT_START_DATE))
        tank = float(min(max(38.0, 21.0 + 0.8 * max(0.0, target - self.ot[0])), p.buffer_max_temp - 5.0))
        self.house = House(cfg, p, seed, tank)
        settle(self.house, float(p.max_electrical_power), self.ot, self.so, target)
        self.house.missed = 0.0
        #: The store's share of the heat there is at the start, and each quarter's kW for the rooms and the tank.
        self.found = self.house.held()
        self.space: list[float] = []
        self.dhw: list[float] = []
        self.tracks = [list(self.house.T)]
        self.top = 0.0
        self._minutes: list[tuple[float, float]] = []
        #: The day's first solve, as (optimizer, inputs, result): its bill and its comfort bands.
        self.solved: tuple[Any, Any, Any] | None = None

    def readings(self) -> dict[str, str]:
        """Each temperature setting and what its sensor reads now."""
        s, p = self.house, self.p
        probes = tank_memory.store_probes(
            s.combi, self.cfg.get(C.CONF_DHW_TEMP_ENTITY), self.cfg.get(C.CONF_BUFFER_TANK_TEMP_ENTITY),
            read_lower=p.combi_read_lower_probe)
        buffer = s.S[0][0 if probes.direct_dhw == "buffer" else 1] if s.combi else float(np.mean(s.S[0]))
        return {key: f"{float(value):.2f}" for key, value in (
            (C.CONF_INDOOR_TEMP_ENTITY, s.T[0]), (C.CONF_LOWER_FLOOR_TEMP_ENTITY, s.T[-1]),
            (C.CONF_BUFFER_TANK_TEMP_ENTITY, buffer), (C.CONF_DHW_TEMP_ENTITY, s.S[0][0] if s.combi else s.dhw),
            (C.CONF_WOOD_TANK_TOP_ENTITY, s.S[-1][0]), (C.CONF_WOOD_TANK_BOTTOM_ENTITY, s.S[-1][1]),
            (C.CONF_FLOOR_RETURN_TEMP_ENTITY, s.slab))}

    def minute(self, at: datetime, drawn: tuple[float, float]) -> None:
        """One minute with the pump drawing ``drawn``, kW for the rooms and for the tank; a store at its limit takes no more."""
        hour = at.hour + at.minute / 60.0
        space, dhw = drawn
        if self.house.store and max(x[0] for x in self.house.S) >= self.house.top_max:
            space = 0.0
        quarter = int(hour * 4)
        self.house.minute(space, dhw, 0.0, float(self.ot[quarter % len(self.ot)]), float(self.so[quarter % len(self.so)]), hour, self.target)
        self.top = max(self.top, *(x[0] for x in self.house.S))
        self._minutes.append((space, dhw))
        if len(self._minutes) == 15:
            for kept, kw in zip((self.space, self.dhw), np.mean(self._minutes, axis=0)):
                kept.append(float(kw))
            self.tracks.append(list(self.house.T))
            self._minutes.clear()


def measured(s: Plant, out: float) -> TM.ThermalState:
    """Build a planner ``ThermalState`` snapshot from the plant's current state."""
    b = float(s.S[0][1] if s.combi else np.mean(s.S[0]))
    return TM.ThermalState(
        room_temperature=float(np.mean(s.T)),
        slab_temperature=s.slab,
        outdoor_temperature=float(out),
        dhw_temperature=s.S[0][0] if s.combi else s.dhw,
        dhw_hours_since_legionella=20.0,
        upper_floor_temperature=s.T[0],
        lower_floor_temperature=s.T[-1],
        buffer_tank_temperature=b,
        wood_tank_temperature=float(np.mean(s.S[1])) if len(s.S) > 1 else None,
    )


def settled_states(
    cfg: Mapping[str, Any],
    p: TM.ThermalParameters,
    climate: str,
    *,
    seed: int = 1,
    start_date: datetime = DEFAULT_START_DATE,
    coil: bool = True,
    balance_mode: str = "excess",
) -> tuple[dict[str, str], str, float]:
    """Run ``Plant`` for 24 h on the pump's own thermostat to derive a settled start."""
    from profiles import weather

    t0 = time.process_time()
    ot, _, _, so = (np.asarray(x, dtype=float) for x in weather(climate, start_date))
    target = float(cfg.get(C.CONF_TARGET_TEMP, 21.0))
    try:
        tank0 = float(min(max(38.0, 21.0 + 0.8 * max(0.0, target - ot[0])), p.buffer_max_temp - 5.0))
        s = Plant(
            cfg,
            p,
            p.topology_layout == C.TOPOLOGY_TWO_TANK_4WAY,
            False,
            seed,
            tank0,
            coil=coil,
            balance_mode=balance_mode,
        )
        p_max = float(p.max_electrical_power)
        for q in range(96):
            h = (q / 4.0) % 24.0
            o = float(ot[q % len(ot)])
            sol = float(so[q % len(so)])
            q_el = p_max if min(s.T) < target - 0.3 else (0.4 * p_max if min(s.T) < target else 0.0)
            q_dhw = s.hot_water_ask(p_max)
            for mn in range(15):
                q_el_m = 0.0 if max(x[0] for x in s.S) >= s.top_max else q_el
                s.step(True, q_el_m, q_dhw, o, sol, h + mn / 60.0, target, 1.0 / 60.0)
        # A combi store's buffer probe stands where the product reads it.
        probes = tank_memory.store_probes(
            s.combi, cfg.get(C.CONF_DHW_TEMP_ENTITY), cfg.get(C.CONF_BUFFER_TANK_TEMP_ENTITY),
            read_lower=p.combi_read_lower_probe,
        )
        buffer = s.S[0][0 if probes.direct_dhw == "buffer" else 1] if s.combi else np.mean(s.S[0])
        states = {
            C.CONF_INDOOR_TEMP_ENTITY: f"{float(np.mean(s.T) if not s.two else s.T[0]):.2f}",
            C.CONF_LOWER_FLOOR_TEMP_ENTITY: f"{float(s.T[-1]):.2f}",
            C.CONF_BUFFER_TANK_TEMP_ENTITY: f"{float(buffer):.2f}",
            C.CONF_DHW_TEMP_ENTITY: f"{float(s.S[0][0] if s.combi else s.dhw):.2f}",
            C.CONF_WOOD_TANK_TOP_ENTITY: f"{float(s.S[-1][0]):.2f}",
            C.CONF_WOOD_TANK_BOTTOM_ENTITY: f"{float(s.S[-1][1]):.2f}",
            C.CONF_FLOOR_RETURN_TEMP_ENTITY: f"{float(s.slab):.2f}",
        }
        return states, "plant", time.process_time() - t0
    except Exception as err:  # noqa: BLE001 - callers inspect settle_src explicitly
        states = {
            C.CONF_INDOOR_TEMP_ENTITY: f"{target:.2f}",
            C.CONF_LOWER_FLOOR_TEMP_ENTITY: f"{target:.2f}",
            C.CONF_BUFFER_TANK_TEMP_ENTITY: f"{min(42.0, p.buffer_max_temp - 5.0):.2f}",
            C.CONF_DHW_TEMP_ENTITY: "50.0",
        }
        return states, f"fallback:{type(err).__name__}", time.process_time() - t0


def run_self_test() -> int:
    """Verify Plant, House, coil/balance modes, settled_states, and null controls."""
    from profiles import house

    arms = 0
    fails: list[str] = []

    def arm(name: str, ok: bool, detail: str = "") -> None:
        nonlocal arms
        arms += 1
        if not ok:
            fails.append(f"{name}: {detail}")

    # 1. Single-zone settled start + determinism (null control).
    cfg_base = {
        **house(two_zone=False, dhw=True),
        C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_NO_VALVE,
        C.CONF_BUFFER_TANK_VOLUME: 60.0,
        C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.25,
        C.CONF_TARGET_TEMP: 21.0,
    }
    p_base = TM.ThermalParameters.from_config(cfg_base)
    st1, src1, _ = settled_states(cfg_base, p_base, "winter_cold", seed=1)
    st2, src2, _ = settled_states(cfg_base, p_base, "winter_cold", seed=1)
    arm("settled_states uses plant", src1 == "plant", f"src={src1}")
    arm("settled_states deterministic (null control)", st1 == st2 and src1 == src2, f"{st1} vs {st2}")
    arm(
        "settled_states all finite",
        all(np.isfinite(float(v)) for v in st1.values()),
        str(st1),
    )

    # 2. Two-tank 4-way wood coil house: coil reduces wood tank temp relative to no-coil.
    cfg_wood = {
        **house(two_zone=True, dhw=True),
        C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_TWO_TANK_4WAY,
        C.CONF_MIXING_VALVE_MODE: "smart_read",
        C.CONF_BUFFER_TANK_VOLUME: 500.0,
        C.CONF_WOOD_TANK_VOLUME: 750.0,
        C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        C.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
        C.CONF_WOOD_FURNACE_ENABLED: True,
        C.CONF_DHW_WOOD_COIL_ENABLED: True,
        C.CONF_HEAT_PUMP_MAX_POWER: 8.0,
        C.CONF_TARGET_TEMP: 21.0,
    }
    p_wood = TM.ThermalParameters.from_config(cfg_wood)
    s_coil = Plant(cfg_wood, p_wood, True, False, 1, 55.0, coil=True, balance_mode="excess")
    s_nocoil = Plant(cfg_wood, p_wood, True, False, 1, 55.0, coil=False, balance_mode="excess")
    s_eq = Plant(cfg_wood, p_wood, True, False, 1, 55.0, coil=True, balance_mode="equal_back")
    for q in range(48):
        h = (q / 4.0) % 24.0
        for mn in range(15):
            s_coil.step(True, 3.0, 0.5, -5.0, 0.0, h + mn / 60.0, 21.0, 1.0 / 60.0)
            s_nocoil.step(True, 3.0, 0.5, -5.0, 0.0, h + mn / 60.0, 21.0, 1.0 / 60.0)
            s_eq.step(True, 3.0, 0.5, -5.0, 0.0, h + mn / 60.0, 21.0, 1.0 / 60.0)
    arm("wood coil active when configured", s_coil.coil > 0.0 and s_nocoil.coil == 0.0)
    arm("wood coil transfers heat into DHW vs no-coil", s_coil.dhw != s_nocoil.dhw, f"{s_coil.dhw:.3f} vs {s_nocoil.dhw:.3f}")
    arm("measured returns wood tank state", measured(s_coil, -5.0).wood_tank_temperature is not None)
    arm("equal_back mode produces finite state", np.isfinite(s_eq.held()))

    # 3. Storeless House.minute works and heats indoor air.
    h_direct = House(cfg_base, p_base, 1, 40.0)
    t0 = h_direct.T[0]
    for _ in range(30):
        h_direct.minute(4.0, 0.0, 0.0, -5.0, 0.0, 12.0, 21.0)
    arm("storeless House.minute updates room temperature", h_direct.T[0] != t0 and np.isfinite(h_direct.T[0]))

    # 4. A combi store is the two parts the product reads from the setup.
    cfg_combi = {
        **cfg_base, C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_SINGLE_TANK_VALVE, C.CONF_MIXING_VALVE_MODE: "manual",
        C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_DHW_TANK_VOLUME: 200.0,
        C.CONF_COMBI_STORE: C.COMBI_STORE_LAYERED, C.CONF_COMBI_DHW_EFFECTIVENESS: 0.85,
    }
    p_combi = TM.ThermalParameters.from_config(cfg_combi)

    def combi(top: float, low: float, room: float, minutes: int, *, draw: bool, **kw: float) -> House:
        h = House(cfg_combi, p_combi, 1, 40.0)
        h.S[0], h.T, h.slab = [top, low], [room], room
        h.draw = np.full(96, 1.0 if draw else 0.0)
        for _ in range(minutes):
            h.minute(kw.get("q_el", 0.0), kw.get("q_dhw", 0.0), 0.0, -5.0, 0.0, 12.0, 21.0)
        return h

    h_combi = combi(60.0, 35.0, 19.0, 0, draw=False)
    arm(
        "combi parts hold the product's litres",
        h_combi.caps(0) == (p_combi.dhw_tank_thermal_mass, p_combi.buffer_tank_thermal_mass)
        and abs(sum(h_combi.caps(0)) - 700.0 * TM.WATER_SPECIFIC_HEAT) < 1e-9,
        str(h_combi.caps(0)),
    )
    h_rooms = combi(60.0, 35.0, 19.0, 60, draw=False)
    arm("the rooms' circuit empties the lower part only", h_rooms.S[0][0] > 59.5 and h_rooms.S[0][1] < 33.0, str(h_rooms.S[0]))
    h_tap = combi(60.0, 20.0, 21.5, 30, draw=True)
    arm("taps empty the upper part only", h_tap.S[0][0] < 58.5 and abs(h_tap.S[0][1] - 20.0) < 0.2, str(h_tap.S[0]))
    h_charge = combi(45.0, 20.0, 21.5, 30, draw=False, q_dhw=1.0)
    arm("a layered store's hot-water charge warms the upper part", h_charge.S[0][0] > 49.0 and abs(h_charge.S[0][1] - 20.0) < 0.2, str(h_charge.S[0]))
    h_short, h_enough = (combi(t, 20.0, 21.5, 1, draw=True) for t in (50.5, 52.0))
    arm(
        "a missed hour is counted at the tap, behind the exchanger",
        h_short.missed > 0.0 and h_enough.missed == 0.0,
        f"{h_short.missed} {h_enough.missed}",
    )

    # 5. Invalid balance_mode refused.
    try:
        Plant(cfg_base, p_base, False, False, 1, 40.0, balance_mode="bogus")
        arm("invalid balance_mode refused", False, "did not raise ValueError")
    except ValueError:
        arm("invalid balance_mode refused", True)

    if fails:
        for f in fails:
            print(f"FAIL {f}", file=sys.stderr)
        print(f"SELF-TEST failed ({len(fails)}/{arms} arms)")
        return 1
    print(f"SELF-TEST passed ({arms} arms)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Shared thermal plant for setup and closed-loop tests.")
    parser.add_argument("--self-test", action="store_true", help="Run plant self-tests.")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    return run_self_test()


if __name__ == "__main__":
    sys.exit(main())
