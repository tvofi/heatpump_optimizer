"""The houses, as the entry states them (config) and as they are built (plant). No figure of an installation but its set-up."""
BASE = {"target_temperature": 21., "min_temperature": 20., "max_temperature": 23., "heat_pump_max_power": 3.5, "heat_pump_min_power": 1.,
        "dhw_setpoint": 45., "dhw_min_temperature": 40., "dhw_daily_consumption": 160., "dhw_windows": "06:00-08:30, 17:00-22:00", "dhw_inlet_temp": 10.,
        "buffer_tank_volume": 572., "window_area": 18., "topology_layout": "single_tank_valve", "mixing_valve_mode": "smart_write", "dhw_enabled": True,
        "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "internal_coil", "dhw_legionella_enabled": False}
ONE = {"house_heat_loss_coefficient": .15, "house_thermal_mass": 10., "slab_thermal_mass": 5., "slab_heat_transfer": .8}
TWO = {"two_zone_mode": "on", "slab_thermal_mass": 5., "slab_heat_transfer": .8, "upper_floor_thermal_mass": 3., "lower_floor_thermal_mass": 8.,
       "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "inter_zone_transfer": .5, "radiator_power_fraction": .4}
SMALL = {**TWO, "slab_thermal_mass": 1., "slab_heat_transfer": .15, "upper_floor_thermal_mass": 8., "lower_floor_thermal_mass": 2., "upper_floor_heat_loss": .13,
         "lower_floor_heat_loss": .02, "inter_zone_transfer": .1, "radiator_power_fraction": .85, "topology_layout": "valve_upper_direct_slab"}
STORE = {"litres": 602., "height": 1.57, "hot_return": .765, "mix_w_k": 6., "coil_kw_k": 3., "loss_w_k": 2.9}
# a zone: air mass, loss, slab mass (0: radiators), slab to room, emitter to water kW/K, fed around the valve
Z1 = {"air": 10., "ua": .15, "slab": 5., "kr": .8, "ke": .6, "direct": False}
UP = {"air": 3., "ua": .08, "slab": 0., "kr": 0., "ke": .16, "direct": False}
LO = {"air": 8., "ua": .07, "slab": 5., "kr": .8, "ke": .35, "direct": False}
UPB = {"air": 8., "ua": .13, "slab": 0., "kr": 0., "ke": .30, "direct": False}
LOS = {"air": 2., "ua": .02, "slab": 1., "kr": .15, "ke": .035, "direct": True}
MAX = {"buffer_max_temperature": 55.}
HOUSES = {
    "field": ({**BASE, **ONE, "heat_pump_min_power": 3.}, {"store": STORE, "zones": [Z1], "loop": 0., "iz": 0.}),
    "one": ({**BASE, **ONE, **MAX}, {"store": STORE, "zones": [Z1], "loop": 0., "iz": 0.}),
    "one+direct": ({**BASE, **ONE, **MAX}, {"store": STORE, "zones": [Z1], "loop": .02, "iz": 0.}),
    "two": ({**BASE, **TWO, **MAX}, {"store": STORE, "zones": [UP, LO], "loop": 0., "iz": .5}),
    "two+direct": ({**BASE, **SMALL, **MAX}, {"store": STORE, "zones": [UPB, LOS], "loop": 0., "iz": .1}),
    "no-combi": ({**{k: v for k, v in BASE.items() if "combi" not in k}, **ONE, "buffer_tank_volume": 300., "dhw_tank_volume": 200.},
                 {"store": {"kind": "two", "hot_litres": 200., "room_litres": 300.}, "zones": [Z1], "loop": 0., "iz": 0.}),
}
TAPS = [[6.5, 50, 8], [7.25, 30, 6], [17.5, 30, 6], [19, 50, 8]]  # hour, litres at 45 C, minutes: the 160 l a day the entry states
DAYS = {"-10": (-10., 2.), "2": (2., 2.5), "7": (7., 2.5)}  # mean, half swing (coldest at 05, warmest at 15); 2 C added by the brc4 early reading
PRICES = {"typical": "winter_typical", "moderate": "winter_moderate"}

# brc3: the field house on two other stores, the plant built so and the owner's answer given
HOUSES["field-uniform"] = (HOUSES["field"][0], {**HOUSES["field"][1], "store": {**STORE, "stir": 1.0, "one_pair": True}})
HOUSES["field-tank"] = ({**HOUSES["field"][0], "dhw_combi_tank_type": "tank_in_tank"}, {**HOUSES["field"][1], "store": {k: v for k, v in STORE.items() if k != "coil_kw_k"} | {"kind": "inner", "inner": 150.0}})
ANSWER = {"field-uniform": {"combi_store": "uniform", "combi_charge_below": 0.7}}

# brc4 engine: no hot water at all; the same with next to no water between pump and floor
NO_TAPS = ("no-dhw", "no-tank")
_DRY = {k: v for k, v in BASE.items() if "combi" not in k and not k.startswith("dhw")}
HOUSES["no-dhw"] = ({**_DRY, **ONE, "dhw_enabled": False, "buffer_tank_volume": 300.}, {"store": {"kind": "two", "hot_litres": 200., "room_litres": 300.}, "zones": [Z1], "loop": 0., "iz": 0.})
HOUSES["no-tank"] = ({**{k: v for k, v in _DRY.items() if k not in ("topology_layout", "mixing_valve_mode")}, **ONE, "dhw_enabled": False, "buffer_tank_volume": 50.},
                     {"store": {"kind": "two", "hot_litres": 200., "room_litres": 50.}, "zones": [{**Z1, "direct": True}], "loop": 0., "iz": 0.})

# two zones behind a valve, a hot-water tank of its own (the shape of tests/stress.py's 2z/dhw)
HOUSES["two-tank"] = ({**{k: v for k, v in BASE.items() if "combi" not in k}, **TWO, "buffer_tank_volume": 300., "dhw_tank_volume": 200.},
                      {"store": {"kind": "two", "hot_litres": 200., "room_litres": 300.}, "zones": [UP, LO], "loop": 0., "iz": .5})
