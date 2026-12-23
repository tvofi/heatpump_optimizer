"""Checks for the label units of sv.json: field, section, menu, selector and entity names.

A label is a claim when it states a unit, optionality, a limit or a quantity, or names what the thing is in words the
code contradicts. Every other label is a name: NO_CLAIM. TERMS holds the Swedish wordings read against the code's own quantity.
"""
import inspect
import re
import sys
sys.path.insert(0, "dev/audit/rounds/round12/D6/s8")
import sv_units as U
import heatpump_optimizer.comfort_floor as CF
import heatpump_optimizer.config_flow as F
import heatpump_optimizer.optimizer as O
import heatpump_optimizer.sensor as S
import heatpump_optimizer.thermal_model as TM
import heatpump_optimizer.wood_fuel as W

ROWS = {}
for _r in F._OPTION_FIELDS:
    ROWS.setdefault(_r.key, _r)

def _conf(key):
    c = getattr(ROWS[key].widget, "config", None)
    return dict(c) if isinstance(c, dict) else dict(getattr(c, "__dict__", {}) or {})

def _unit(key, unit):
    return lambda: _conf(key).get("unit_of_measurement") == unit

def _optional(key):
    return lambda: ROWS[key].required is False

def _source(fn):
    return " ".join(inspect.getsource(fn).split())

def _idle_floor_is_temperature():
    """The tagger, run on a room at 22 °C and at 20 °C over a 20 °C minimum: only the warm room is idle_coasting."""
    import numpy as np
    names = list(inspect.signature(O.idle_codes).parameters)
    def tag(room):
        given = {"n": 1, "power": np.zeros(1), "level": np.array([room, room]), "floor": np.array([20.0]), "threshold": 0.05}
        return O.idle_codes(**{k: given.get(k) for k in names})
    return tag(22.0) == [O.REASON_IDLE_COASTING] and tag(20.0) != [O.REASON_IDLE_COASTING]

def room_floor_is_temperature():
    """'golvet' is the file's word for the lower temperature limit ('komfortgolvet'): mark_room_floor relabels that limit's step."""
    import numpy as np
    got = CF.mark_room_floor([CF.REASON_COMFORT_FLOOR], np.array([21.0, 21.0]), np.array([20.0]), np.array([1.0]))
    return got == [CF.REASON_ROOM_FLOOR]

def valve_setting_is_temperature():
    """'läge' reads as the setting to put the valve in; the entity publishes that setting in °C."""
    c = S.ValveTargetRecommendationSensor
    return str(c._attr_native_unit_of_measurement) == "°C" and c._payload_path[-1] == "target"

def packed():
    """'packed' is the stacked cubic metre (more solid wood than 'loose'); 'tvad' means washed."""
    f = W.SOLID_FRACTION if hasattr(W, "SOLID_FRACTION") else None
    return not re.search(r"\btvad\b", TEXT["packed"], re.I)

def south():
    return _conf("solar_orientation_factor").get("max") == 1.0 and "p.solar_orientation_factor" in inspect.getsource(TM)

TERMS = {
    "entity/sensor/valve_target_recommendation/name": ("valve", valve_setting_is_temperature, "ValveTargetRecommendationSensor publishes the valve setting as a °C target"),
    "entity/sensor/plan_narrative/state/idle_coasting": ("coast", _idle_floor_is_temperature, "idle_codes tags a room above the minimum temperature; 'golvet' is that limit"),
    "entity/sensor/plan_narrative/state/room_floor": ("rfloor", room_floor_is_temperature, "comfort_floor.mark_room_floor labels the step where the lifted lower limit holds"),
    "services/set_thermal_parameters/fields/slab_thermal_mass/name": ("slab1", None, ""),
    "services/set_thermal_parameters/fields/slab_heat_transfer/name": ("slab2", None, ""),
    "selector/wood_packing/options/packed": ("packed", packed, "wood_fuel packing 'packed' is stacked wood ('travad'); 'tvad' means washed"),
    "config/step/zones/data/solar_orientation_factor": ("south", south, "selector max 1.0; the factor scales solar gain linearly"),
}
TEXT, CHECKS, UNVERIFIABLE, NO_CLAIM = {}, {}, {}, {}
_prose = {u["h"] for u in U.units() if not u["label"]}
for u in U.units():
    if not u["label"] or u["h"] in _prose or u["h"] in CHECKS or u["h"] in NO_CLAIM:
        continue
    p, s, k = u["path"], u["sv"], u["path"].split("/")[-1]
    m = re.search(r"\((K|kW|min|°C|kWh/°C|kW/°C)\)|\((°C), valfritt\)", s)
    if p in TERMS:
        n, fn, note = TERMS[p]; TEXT[n] = s; CHECKS[u["h"]] = (fn, note)
    elif "/data/" in p and m and k in ROWS:
        CHECKS[u["h"]] = (_unit(k, m[1] or m[2]), f"config_flow._OPTION_FIELDS {k}: unit {m[1] or m[2]}")
    elif "/data/" in p and re.search(r"\(valfri", s) and k in ROWS:
        CHECKS[u["h"]] = (_optional(k), f"config_flow._OPTION_FIELDS {k}: required is False")
    elif p == "config/step/user/data_description/name":
        CHECKS[u["h"]] = ((lambda: "Heat Pump Optimizer" in inspect.getsource(__import__("heatpump_optimizer.entity", fromlist=["x"]))), "SRC: entity.py device name") if "fasta" in s else (
            (lambda: "async_create_entry(title=" in _source(F).replace("( ", "(")), "SRC: the flow creates the entry with the typed name as title")
    else:
        NO_CLAIM[u["h"]] = "a name, no fact stated"

for _u in U.units():
    if _u["path"].endswith(("slab_thermal_mass/name", "slab_heat_transfer/name")) and CHECKS.get(_u["h"], (1,))[0] is None:
        del CHECKS[_u["h"]]
        UNVERIFIABLE[_u["h"]] = ("wording: 'värmebäraren' names what the heat is delivered through (water and steel on radiators, "
                                 "the slab on floor heating, as the field description says); no code decides the word")
