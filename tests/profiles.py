"""Realistic Swedish weather and Nord Pool SE3 price profiles for the test suite."""
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

DT = 0.25
N = 96

def _h(start):
    return np.array([(start + timedelta(hours=i*DT)).hour +
                     (start + timedelta(hours=i*DT)).minute/60.0 for i in range(N)])

def prices(profile, start):
    """Nord Pool SE3 style day-ahead curves, SEK/kWh incl. grid+tax."""
    h = _h(start)
    if profile == "winter_typical":
        # Jan 2025 SE3: cheap night, sharp 07-09 and 17-20 peaks
        p = np.full(N, 1.05)
        p[(h >= 0) & (h < 5)] = 0.62
        p[(h >= 5) & (h < 7)] = 0.95
        p[(h >= 7) & (h < 10)] = 2.35
        p[(h >= 10) & (h < 16)] = 1.15
        p[(h >= 16) & (h < 20)] = 2.85
        p[(h >= 20) & (h < 23)] = 1.30
        p[h >= 23] = 0.78
    elif profile == "winter_extreme":
        # Cold snap with low wind: severe evening scarcity pricing
        p = np.full(N, 1.80)
        p[(h >= 0) & (h < 5)] = 0.90
        p[(h >= 7) & (h < 10)] = 4.80
        p[(h >= 16) & (h < 20)] = 7.40
        p[h >= 22] = 1.20
    elif profile == "summer_typical":
        # Jul SE3: low and flat, midday dip from solar+hydro
        p = np.full(N, 0.45)
        p[(h >= 0) & (h < 6)] = 0.28
        p[(h >= 6) & (h < 9)] = 0.62
        p[(h >= 10) & (h < 15)] = 0.18
        p[(h >= 17) & (h < 21)] = 0.72
    elif profile == "summer_negative":
        # Windy/sunny summer day: negative midday prices happen in SE3
        p = np.full(N, 0.30)
        p[(h >= 11) & (h < 15)] = -0.12
        p[(h >= 18) & (h < 21)] = 0.55
    elif profile == "shoulder":
        p = np.full(N, 0.80)
        p[(h >= 1) & (h < 5)] = 0.40
        p[(h >= 7) & (h < 9)] = 1.60
        p[(h >= 17) & (h < 20)] = 1.90
    elif profile == "winter_narrow":
        # The case the existing profiles miss entirely.
        #
        # Every other curve here has a cheap:dear ratio of 0.12-0.25, which is
        # far inside the break-even a thermal store needs (a 20 K lift at 2 %/K
        # needs the cheap hour at or below 0.60 of the dear one). Measuring
        # storage only against those profiles concludes "storage always pays"
        # without ever touching the marginal case that actually decides it.
        # Ratio here is 0.70.
        p = np.full(N, 1.55)
        p[(h >= 0) & (h < 5)] = 1.40
        p[(h >= 7) & (h < 10)] = 1.95
        p[(h >= 16) & (h < 20)] = 2.00
        p[h >= 22] = 1.45
    elif profile == "winter_moderate":
        # Between narrow and typical: ratio 0.52, i.e. either side of break-even
        # depending on how hard the tank is charged. This is where a storage
        # feature has to make a genuinely correct call rather than a lucky one.
        p = np.full(N, 1.30)
        p[(h >= 0) & (h < 5)] = 0.95
        p[(h >= 7) & (h < 10)] = 1.75
        p[(h >= 16) & (h < 20)] = 1.85
        p[h >= 22] = 1.05
    elif profile == "flat":
        p = np.full(N, 1.20)
    else:
        raise ValueError(profile)
    return p

def weather(profile, start):
    """Returns (outdoor_temp, wind, precipitation, solar W/m2)."""
    h = _h(start)
    if profile == "winter_cold":       # Stockholm mid-Jan cold spell
        t = -12.0 + 4.0*np.sin((h-14)/24*2*np.pi)
        wind = np.full(N, 2.0); rain = np.zeros(N)
        solar = np.clip(45*np.sin((h-8.5)/7.0*np.pi), 0, None)
    elif profile == "winter_mild":     # Jan thaw, wet and windy
        t = 1.5 + 2.0*np.sin((h-14)/24*2*np.pi)
        wind = np.full(N, 9.0); rain = np.full(N, 1.0)
        solar = np.clip(30*np.sin((h-9)/6.0*np.pi), 0, None)
    elif profile == "summer_warm":     # Jul, no space heating needed
        t = 19.0 + 6.0*np.sin((h-15)/24*2*np.pi)
        wind = np.full(N, 3.0); rain = np.zeros(N)
        solar = np.clip(780*np.sin((h-4.0)/16.0*np.pi), 0, None)
    elif profile == "summer_cool":     # Rainy Swedish July
        t = 13.0 + 3.0*np.sin((h-15)/24*2*np.pi)
        wind = np.full(N, 6.0); rain = np.full(N, 2.0)
        solar = np.clip(220*np.sin((h-5)/15.0*np.pi), 0, None)
    elif profile == "shoulder":        # April
        t = 6.0 + 5.0*np.sin((h-15)/24*2*np.pi)
        wind = np.full(N, 4.0); rain = np.zeros(N)
        solar = np.clip(420*np.sin((h-6)/13.0*np.pi), 0, None)
    else:
        raise ValueError(profile)
    return t, wind, rain, solar

def house(two_zone=False, dhw=True, **over):
    cfg = {
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0,
        "heat_pump_max_power": 6.0, "heat_pump_min_power": 1.0,
        "dhw_tank_volume": 300.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0,
        "dhw_daily_consumption": 200.0,
        "dhw_windows": "06:00-08:30, 17:00-22:00",
        "buffer_tank_volume": 200.0, "window_area": 18.0,
    }
    if two_zone:
        cfg.update({"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5,
                    "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.09,
                    "inter_zone_heat_transfer": 0.6, "radiator_power_fraction": 0.4})
    cfg.update(over)
    return cfg



def replay_install(name="install-away.json", **over):
    """A replay fixture's own install configuration (its entry's data with its
    options over it), the parameters a real house was solved with."""
    import json
    entry = json.loads((Path(__file__).resolve().parent / "replay" / name).read_text())["entry"]
    return {**entry["data"], **entry["options"], **over}


def solve_inputs(
    *,
    initial_state,
    prices,
    outdoor_temps,
    wind_speeds=None,
    precipitation=None,
    solar_radiation=None,
    start_time=None,
    price_known=None,
    pv_surplus=None,
    space_pins=None,
    dhw_pins=None,
    external_heat_kw=None,
    price_sigma=None,
    power_caps_extra=None,
    humidity=None,
    min_temp_margins=None,
    min_temp_floors=None,
    space_blocked=False,
    dhw_blocked=False,
    off_steps=None,
    quiet_actions=None,
    room_lifts=None,
    room_heat_kw=None,
    second_source=None,
    source_cost=None,
    work_budget=None,
):
    """``HeatPumpOptimizer.optimize``'s record from its pre-#1736 argument
    names, every one by keyword: a test states the inputs it varies and
    leaves the rest at the record's own defaults."""
    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs, SolveLimits

    return SolveInputs(
        state=initial_state,
        start_time=start_time,
        forecast=ForecastSeries(
            prices=prices,
            outdoor_temps=outdoor_temps,
            wind_speeds=wind_speeds,
            precipitation=precipitation,
            solar_radiation=solar_radiation,
            price_known=price_known,
            pv_surplus=pv_surplus,
            price_sigma=price_sigma,
            humidity=humidity,
            external_heat_kw=external_heat_kw,
            room_heat_kw=room_heat_kw,
            second_source=second_source,
            source_cost=source_cost,
        ),
        limits=SolveLimits(
            work_budget=work_budget,
            space_pins=space_pins,
            dhw_pins=dhw_pins,
            power_caps_extra=power_caps_extra,
            min_temp_margins=min_temp_margins,
            min_temp_floors=min_temp_floors,
            space_blocked=space_blocked,
            dhw_blocked=dhw_blocked,
            off_steps=off_steps,
            quiet_actions=quiet_actions,
            room_lifts=room_lifts,
        ),
    )


def one_row(batch):
    """``batch``, which takes plans a row each, on one plan: its row 0 as a float."""
    return lambda plan, *args, **more: float(batch(np.asarray(plan, dtype=float)[None], *args, **more)[0])


def comfort_rows(opt, room, upper, lower, *band):
    """``opt``'s comfort penalty and pull per row of [B, n + 1] tracks, on the zones a walk hands it: the room, or the two floors."""
    air = np.stack([upper, lower], axis=1) if opt.model.params.several_zones else np.asarray(room)[:, None, :]
    return opt._comfort_terms_batch(air, *band)


def comfort_row(opt, room, upper, lower, *band):
    """:func:`comfort_rows` on one walk, as two floats."""
    penalty, pull = comfort_rows(opt, *(np.asarray(track, dtype=float)[None] for track in (room, upper, lower)), *band)
    return float(penalty[0]), float(pull[0])


def end_cost(opt, *args, **more):
    """``opt._terminal_cost`` on one walk's tracks, by position: room, slab, upper, lower, buffer, upper slab."""
    price = opt._terminal_cost(*args, **more)
    names = ("room", "slab", "upper", "lower", "buffer", "upper_slab")
    return lambda *tracks: float(price({name: np.asarray(track, dtype=float)[None] for name, track in zip(names, tracks)})[0])


def plan_record(space, dhw, status="optimal", score=0.0, avail=None, requirement=None):
    """The record a solve's stages hand on (``optimizer._PlanRecord``)."""
    from heatpump_optimizer.optimizer import _PlanRecord
    return _PlanRecord(space=space, dhw=dhw, status=status, objective_value=score, avail=avail, requirement=requirement)


def make_sample(
    p, hour: float, *, tank_c: float | None, outlet_c: float | None,
    rooms_c: tuple[float | None, ...], outdoor_c: float, pump_heat_kw: float | None,
    pump_on: bool, has_heat_meter: bool, has_outlet: bool,
    water_moves: tuple[bool, ...] | None = None,
    thermostat_open: tuple[float | None, ...] | None = None,
    separable: tuple[bool, ...] | None = None,
    refused: bool = False, room_frozen: bool = False, reading_valid: bool = True,
    unmetered_heat: bool = False, store_stopped_reason: str | None = None,
):
    """An emitter learner's ``Sample`` at ``p``'s tank capacity, standing loss and exchange, as ``build_cycle_sample`` fills it."""
    from heatpump_optimizer.emitter_learning import Sample, _exchange_matrix, buffer_capacity, buffer_loss_kw, zone_specs
    k = len(zone_specs(p))
    return Sample(
        hour=hour, tank_c=tank_c, outlet_c=outlet_c, rooms_c=rooms_c, outdoor_c=outdoor_c,
        pump_heat_kw=pump_heat_kw, pump_on=pump_on, has_heat_meter=has_heat_meter, has_outlet=has_outlet,
        tank_capacity_kwh_per_k=buffer_capacity(p),
        tank_loss_kw=float(buffer_loss_kw(p, tank_c)) if tank_c is not None else 0.0,
        house_loss_scale=float(p.house_heat_loss_scale),
        exchange_kw_per_k=_exchange_matrix(p),
        water_moves=(True,) * k if water_moves is None else water_moves,
        thermostat_open=(None,) * k if thermostat_open is None else thermostat_open,
        separable=(True,) * k if separable is None else separable,
        refused=refused, room_frozen=room_frozen, reading_valid=reading_valid,
        unmetered_heat=unmetered_heat, store_stopped_reason=store_stopped_reason,
    )


#: What house_kind may name: each of these zones with each of these stores. The one list of kinds of house: the speed sweep
#: (``stress.py``) solves each of them, and the setup tests (``setup_outcomes.py``) run a whole house of each.
HOUSE_ZONES = ("one zone", "two zones", "zone groups")
HOUSE_STORES = ("no tank", "a tank", "a small tank behind a valve", "a wood tank", "a coil in the wood tank", "a tank for both")
#: Kinds nobody can set up, with the reason.
UNBUILT_KINDS = dict.fromkeys(
    ("one zone, a wood tank", "one zone, a coil in the wood tank"),
    "the model plans a wood tank only beside two heating circuits: in one zone the same house is 'one zone, a tank'",
)


def house_kind(params) -> str:
    """The kind of house a plant is, by what its heat passes: its zones and its stores."""
    from heatpump_optimizer import mixing_valve

    zones = HOUSE_ZONES[2 if params.nzone_active else 1 if params.two_zone_enabled else 0]
    store = HOUSE_STORES[
        5 if params.one_store
        else 4 if params.dhw_coil_active
        else 3 if params.two_tank_modelled
        else 1 if params.buffer_is_store
        else 2 if mixing_valve.is_throttling(params.mixing_valve_mode)
        else 0]
    return f"{zones}, {store}"


def unswept_kinds(swept) -> list[str]:
    """The kinds of house that neither stand in ``swept`` nor in ``UNBUILT_KINDS``."""
    every = {f"{zones}, {store}" for zones in HOUSE_ZONES for store in HOUSE_STORES}
    return sorted(every - set(swept) - set(UNBUILT_KINDS))


_STORE = {"buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0, "topology_layout": "single_tank_valve"}

#: One house per shape of solve that no plain house reaches: what it adds to ``house()``, and how it starts. The setup matrix
#: (``generality_matrix.py``) puts each through the options forms and checks that it is planned as its name says; the speed check
#: (``stress.py``) solves each. They stand here because ``stress.py`` may not read the config flow the matrix loads.
SOLVE_SHAPES = {
    "zone-groups": {
        "two_zone": False,
        "config": {"zone_groups": [
            {"group_id": "a", "label": "Ground", "emitter_share": 0.6, "emitter_kind": "slab", "slab_mass_kwh_per_k": 6.0, "slab_transfer_kw_per_k": 1.0},
            {"group_id": "b", "label": "Bedrooms", "emitter_share": 0.4, "comfort_day_c": 19.0, "comfort_night_c": 18.0, "comfort_min_c": 17.0, "comfort_max_c": 22.0},
        ]},
        "state": {"zone_temperatures": [21.0, 19.0], "zone_slab_temperatures": [26.0, 19.0]},
    },
    "valve-hold": {
        "two_zone": False,
        "config": {**_STORE, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve"},
        "state": {"buffer_tank_temperature": 32.0},
    },
    "wood-coil": {
        "two_zone": True,
        "config": {**_STORE, "topology_layout": "two_tank_4way", "mixing_valve_mode": "manual", "wood_furnace_enabled": True,
                   "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0, "dhw_enabled": True, "dhw_wood_coil_enabled": True},
        "state": {"buffer_tank_temperature": 45.0, "wood_tank_temperature": 75.0},
    },
    "one-store": {
        "two_zone": False,
        "config": {**_STORE, "mixing_valve_mode": "manual", "dhw_enabled": True, "combi_store": "layered"},
        "state": {"buffer_tank_temperature": 32.0},
    },
}
