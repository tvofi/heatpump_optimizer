"""Does what is entered fit what was measured? One judgement per rule; it tells the user and changes nothing."""
from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass

import numpy as np

FITS, QUESTION, UNCHECKED = "fits", "question", "unchecked"
SAMPLE_H = 0.25                 # the plan's own step
MIN_HOURS = 5.0                 # hours of evidence a median needs
MIN_RUNS = 4                    # hot-water runs a response needs
ANSWER_K = 5.0                  # a sensor in the pump's circuit moves this much when hot water starts
HOT_TANK_K = 10.0               # tank this much above the loop before a run: the run must show
FLOOR_ABOVE_ROOM_K = 12.0       # SLAB_SEED_MAX_ABOVE_ROOM_K, today's bound
TANK_BELOW_MIN_K = 15.0         # hot water never held this far under the user's own minimum
POWER_TOLERANCE = 0.15          # draw_range.AGREE_TOLERANCE


@dataclass(frozen=True)
class Evidence:
    """History on the plan's grid, NaN where unread, newest last; and what is entered."""

    c: Mapping[str, np.ndarray]                      # role -> degrees
    entity: Mapping[str, str]                        # role -> entity id
    kw: np.ndarray | None = None                     # compressor meter
    hot_water: np.ndarray | None = None              # the pump's observed duty; None: not known
    cooling: np.ndarray | None = None                # as above
    heater: np.ndarray | None = None                 # an electric heater was on; None: no signal
    heater_metered: bool | None = None               # the user's one answer
    loop_apart: bool = False                         # a tank or valve between pump and loop
    one_tank: bool = False                           # rooms and hot water share one tank
    tank_kept: np.ndarray | None = None              # hot water was asked for (not away, not off); None: always
    floor_heating: bool = False
    may_cool: bool = False
    min_kw: float = 0.0
    max_kw: float = 0.0
    on_off: bool = False
    hot_water_min_c: float | None = None


@dataclass(frozen=True)
class Verdict:
    rule: str
    roles: tuple[str, ...]
    state: str
    why: str = ""
    value: float | None = None


def _latest(values: np.ndarray, mask: np.ndarray, hours: float = 4 * MIN_HOURS) -> np.ndarray:
    """The newest hours of evidence: a sensor given a new job is judged on the new job."""
    return values[mask & np.isfinite(values)][-int(hours / SAMPLE_H):]


def _running(e: Evidence) -> np.ndarray | None:
    return None if e.kw is None else np.nan_to_num(e.kw) > 0.5 * max(e.min_kw, 0.2)


def _median(e: Evidence, rule: str, roles: tuple[str, ...], values, mask, wrong: Callable[[float], bool]) -> Verdict:
    kept = _latest(values, mask)
    if len(kept) * SAMPLE_H < MIN_HOURS:
        return Verdict(rule, roles, UNCHECKED, "too_few_hours")
    mid = float(np.median(kept))
    return Verdict(rule, roles, QUESTION if wrong(mid) else FITS, value=mid)


def same_sensor(e: Evidence) -> Iterator[Verdict]:
    """One sensor cannot read two waters."""
    for a, b in (("pump_return", "loop_return"), ("pump_supply", "loop_supply"), ("buffer", "hot_water"), ("indoor", "outdoor")):
        if a in e.entity and b in e.entity:
            split = e.loop_apart if a.startswith("pump") else not (a == "buffer" and e.one_tank)
            if e.entity[a] != e.entity[b]:
                yield Verdict("same_sensor", (a, b), FITS)
            else:
                yield Verdict("same_sensor", (a, b), QUESTION if split else UNCHECKED, "" if split else "may_be_one_water")


def order(e: Evidence) -> Iterator[Verdict]:
    """The side heat comes from is the warmer one while the pump heats."""
    on = _running(e)
    for warm, cool in (("pump_supply", "pump_return"), ("loop_supply", "loop_return"), ("indoor", "outdoor")):
        if warm not in e.c or cool not in e.c:
            continue
        roles = (warm, cool)
        if on is None:
            yield Verdict("order", roles, UNCHECKED, "no_power_sensor")
        elif e.may_cool and e.cooling is None:
            yield Verdict("order", roles, UNCHECKED, "cooling_not_known")
        elif warm != "pump_supply" and e.hot_water is None and "hot_water" in e.c:
            yield Verdict("order", roles, UNCHECKED, "duty_not_known")
        else:
            mask = on if e.cooling is None else on & ~e.cooling
            if warm != "pump_supply" and e.hot_water is not None:
                mask = mask & ~e.hot_water
            yield _median(e, "order", roles, e.c[warm] - e.c[cool], mask, lambda m: m < 0)


def _starts(flag: np.ndarray) -> np.ndarray:
    return np.flatnonzero(flag[1:] & ~flag[:-1]) + 1


def hot_water_answer(e: Evidence) -> Iterator[Verdict]:
    """A hot-water run is a test signal: the pump's own water follows it, a loop behind a tank or valve does not, the tank warms."""
    if "hot_water" not in e.c:
        return
    wanted = {"pump_supply": True, "pump_return": True, "hot_water": True, "loop_supply": False, "loop_return": False, "buffer": False}
    for role, follows in wanted.items():
        if role not in e.c or (role == "buffer" and e.one_tank):
            continue
        name = ("hot_water_answer", (role,))
        if e.hot_water is None:
            yield Verdict(*name, UNCHECKED, "duty_not_known")
            continue
        if not follows and not e.loop_apart:
            yield Verdict(*name, UNCHECKED, "may_be_one_water")
            continue
        x, tank, moved = e.c[role], e.c["hot_water"], []
        for i in _starts(e.hot_water):
            before, during = x[max(0, i - 2):i], x[i:i + 4][e.hot_water[i:i + 4]]
            if len(before) < 2 or len(during) < 2 or not np.isfinite([*before, *during]).all():
                continue
            if role.startswith("pump") and tank[i - 1] - before[-1] < HOT_TANK_K:
                continue                             # nothing to see: the tank is no warmer
            moved.append(float(during.max() - before[-1]))
        if len(moved) < MIN_RUNS:
            yield Verdict(*name, UNCHECKED, "too_few_runs")
            continue
        mid = float(np.median(moved[-3 * MIN_RUNS:]))
        if role == "hot_water":
            wrong = mid <= 0.0
        else:
            wrong = mid < 1.0 if follows else mid > ANSWER_K
        yield Verdict(*name, QUESTION if wrong else FITS, value=mid)


def level(e: Evidence) -> Iterator[Verdict]:
    """Two levels physics or the user's own setting rule out."""
    calm = np.ones(len(next(iter(e.c.values()))), bool) if e.c else np.zeros(0, bool)
    if e.hot_water is not None:
        calm = calm & ~e.hot_water
    if "loop_return" in e.c and "indoor" in e.c:
        if not e.floor_heating:
            yield Verdict("level", ("loop_return", "indoor"), UNCHECKED, "no_floor_loop")
        elif e.hot_water is None and "hot_water" in e.c and not e.loop_apart:
            yield Verdict("level", ("loop_return", "indoor"), UNCHECKED, "duty_not_known")
        else:
            yield _median(e, "level", ("loop_return", "indoor"), e.c["loop_return"] - e.c["indoor"], calm, lambda m: m > FLOOR_ABOVE_ROOM_K)
    if "hot_water" in e.c and e.hot_water_min_c is not None:
        yield _median(e, "level", ("hot_water",), e.c["hot_water"] - e.hot_water_min_c, np.ones(len(calm), bool) if e.tank_kept is None else e.tank_kept, lambda m: m < -TANK_BELOW_MIN_K)


def power(e: Evidence) -> Iterator[Verdict]:
    """The compressor's draw against the entered highest power and the entered kind of compressor."""
    on = _running(e)
    if on is None:
        yield Verdict("power", ("power",), UNCHECKED, "no_power_sensor")
        return
    if e.heater is None and e.heater_metered is not False:
        yield Verdict("power", ("power",), UNCHECKED, "ask_heater" if e.heater_metered is None else "heater_on_meter")
        return
    mask = on if e.heater is None else on & ~e.heater
    drawn = _latest(e.kw, mask, 240.0)
    if len(drawn) * SAMPLE_H < MIN_HOURS:
        yield Verdict("power", ("power",), UNCHECKED, "too_few_hours")
        return
    top = float(np.percentile(drawn, 99))
    high = top > (1 + POWER_TOLERANCE) * e.max_kw
    yield Verdict("power", ("power",), QUESTION if high else FITS, value=top)
    if e.on_off and not high:                        # never concluded the other way round
        part = float(np.mean((drawn > 1.2 * e.min_kw) & (drawn < 0.75 * e.max_kw)))
        yield Verdict("part_power", ("power",), QUESTION if part > 0.3 else UNCHECKED, "" if part > 0.3 else "no_proof", part)


RULES: tuple[Callable[[Evidence], Iterator[Verdict]], ...] = (same_sensor, order, hot_water_answer, level, power)


def review(evidence: Evidence) -> tuple[Verdict, ...]:
    """Every rule's verdict, the page's and the repairs' one source."""
    return tuple(v for rule in RULES for v in rule(evidence))
