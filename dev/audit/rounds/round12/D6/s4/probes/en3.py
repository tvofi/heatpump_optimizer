# Measures: nine English card strings (batch 3) shown where executed code contradicts them, each with a control arm.
# Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en3.py
# Expected: 18 PROBE lines; every arm=false misleads=1 (9), every arm=control misleads=0 (9). Needs node (renders via en3.mjs).
# Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import json
import logging
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

sys.dont_write_bytecode = True
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
logging.disable(logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (accuracy as A, assistant as S, const as c, coordinator as C, heat_price as H,  # noqa: E402
                                hybrid_source as HY, learning_freeze, ledger as L, thermal_model as T, wood_fuel as W)

F = {}
UTC = timezone.utc
T0 = datetime(2026, 6, 1, tzinfo=UTC)


def arms(key, false, control):
    F[key] = {"false": false, "control": control}


# refit_wait_detail: the advice the sensor publishes while the drift alarm is up.
def refit(days, outdoor):
    tr = A.AccuracyTracker()
    for i in range(int(days * 48)):
        tr.record(A.AccuracySample(when=T0 + timedelta(minutes=30 * i), predicted_temp=21.0,
                                   actual_temp=21.3, outdoor_temp=outdoor))
    ring = NS(alarmed=True, best_restore=lambda: None)
    return C.restart_advice(ring, 1.0, T.ThermalParameters(), tr, 0.5)


arms("advisor.refit_wait_detail", refit(6.0, 18.0), refit(1.0, 0.0))


# feedback_title / feedback_detail: follow the row's advice, then read what the coordinator sees.
def draw_after(key, value, unit):
    base = {"tibber_token": "x", "weather_entity": "weather.home"}
    cfg = {**base, key: "sensor.added"}
    hass = FakeHass({"sensor.added": FakeState(value, unit=unit)})
    coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    return {"offered": T.feedback_gaps(base), "left": T.feedback_gaps(cfg), "added": key,
            "draw_kw": coord._measured_power, "energy_read": coord._measured_energy,
            "heat_measured": T.probe_install(cfg).measured_heat}


for k in ("advisor.feedback_title", "advisor.feedback_detail"):
    arms(k, draw_after(c.CONF_ENERGY_ENTITY, "1234", "kWh"), draw_after(c.CONF_POWER_ENTITY, "2.0", "kW"))


# none_usable: the production reply parser.
def parsed(n_unchanged):
    items = {f"k{i}": S._CatalogItem(key=f"k{i}", page="p", label=f"k{i}", section=None, kind="number",
                                     minimum=0.0, maximum=10.0) for i in range(3)}
    cat = S.CatalogSnapshot(items=items, marked_keys=frozenset(items), all_option_keys=frozenset(items), owning_pages={})
    sent = [{"key": "nope1", "value": 1, "reason": "r"}, {"key": "nope2", "value": 1, "reason": "r"}]
    sent += [{"key": f"k{i}", "value": 5, "reason": "r"} for i in range(n_unchanged)]
    res = S.parse_tuning_answer(json.dumps({"format": S.ANSWER_FORMAT_VERSION, "items": sent}), cat,
                                {f"k{i}": 5 for i in range(3)}, lambda _s: (1,))
    return {"sent": len(sent), "out": {"accepted": list(res.accepted), "refused": [r.key for r in res.refused],
                                       "unchanged": list(res.unchanged)}}


arms("setup.assistant_none_usable", parsed(3), parsed(0))


# wood_note / hybrid_note: a source added after the month's first interval, against a missing price.
def month(pendings, **flags):
    led = L.MonthlyLedger()
    for i, pending in enumerate(pendings):
        led.observe_spot_and_settle_savings(datetime(2026, 1, 1 + 10 * i, 12, tzinfo=UTC), actual_kwh=20.0, spot=1.0,
                                            dt=200.0, pending={"baseline_kw": 0.2, **pending})
    return L.build_savings_row(led, "2026-01", datetime(2026, 2, 2, tzinfo=UTC), **flags)


WOOD = {c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_WOOD_PRICE_SEK_M3: 900.0, c.CONF_WOOD_TYPE: "birch",
        c.CONF_WOOD_PACKING: next(iter(W.WOOD_KWH_M3["birch"])), c.CONF_WOOD_FURNACE_EFFICIENCY: 75.0, c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.v",
        c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t", c.CONF_EXTERNAL_HEAT_ENABLED: True}


def wood(cfg, added_mid_month):
    burn = W.wood_settlement(cfg, True, 1.0)
    first = W.wood_settlement({c.CONF_WOOD_FURNACE_ENABLED: False}, False, 0.0) if added_mid_month else burn
    return {"row": month([first, burn], wood_configured=True), "price": W.wood_fuel_sek_per_kwh(cfg)}


arms("savings.wood_note", wood(WOOD, True),
     wood({k: v for k, v in WOOD.items() if k != c.CONF_WOOD_PRICE_SEK_M3}, False))


def hybrid(cost, added_mid_month):
    cfg = {c.CONF_HYBRID_SOURCE_ENABLED: True}
    run = HY.settled_snapshot(cfg, {"hybrid_reason": None, "hybrid_cost": cost}, (0.5, 0.0), 0.5)
    first = {} if added_mid_month else run
    return {"row": month([first, run], hybrid_configured=True), "price": cost}


arms("savings.hybrid_note", hybrid(0.8, True), hybrid(None, False))


# replay: a midnight promise, then a day in which the indoor sensor is unusable for some hours.
def replay(bad_hours, metered):
    tr = A.AccuracyTracker()
    start = datetime(2026, 1, 1, 0, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)
    tr.note_promise(start, 0.25, [21.0] * 97, [1.0] * 96, [], [1.0] * 96)
    cfg = {"indoor_temp_entity": "sensor.indoor"}
    reasons = {}
    for good in (True, False):
        hass = FakeHass({"sensor.indoor": FakeState("21.0" if good else "unavailable", unit="°C")})
        coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        asyncio.run(coord._update_current_state())
        reasons[good] = coord._learning_frozen(c.CONF_INDOOR_TEMP_ENTITY, evidence=learning_freeze.ACCOUNTED_ROOM_EVIDENCE)
    for i in range(1, 97):
        if C._accuracy_freeze_allows_sample(reasons[(i - 1) // 4 not in bad_hours]):
            tr.record(A.AccuracySample(when=start + timedelta(minutes=15 * i), actual_temp=21.0,
                                       actual_cost=0.25 if metered else None))
    view = tr.replay(start + timedelta(days=1, hours=1))
    return {"replay": view, "metered": metered, "drawn_cost": 24.0 if metered else None,
            "reason": reasons[False], "skipped": 96 - len(view["measured"]["t"])}


arms("replay.summary_cost", replay(range(4, 20), True), replay(range(0, 0), True))
arms("replay.no_meter", replay(range(0, 24), True), replay(range(0, 0), False))


# heat_note: the published heat price against electricity price over the planned COP.
def heat(derate):
    p = T.ThermalParameters(cop_partload_derate=derate)
    res = NS(space_cop=[3.0], power_schedule=[p.max_electrical_power])
    used = H.space_heat_cops(res, p, T.partload_factor)
    return {"planned_cop": 3.0, "price": H.heat_prices([1.2], used, 1, False)[0], "before_losses": round(1.2 / 3.0, 3)}


arms("series.heat_note", heat(0.2), heat(0.0))

r = subprocess.run(["node", "dev/audit/rounds/round12/D6/s4/probes/en3.mjs"], input=json.dumps(F, default=str),
                   text=True, capture_output=True)
sys.stdout.write(r.stdout)
sys.stderr.write(r.stderr)
sys.exit(r.returncode)
