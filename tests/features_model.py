"""Feature checks of the model seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_model.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the model seam's runs here instead, in its own process.

The first span is R11-OUTSIDE-COP-SOURCE part 1 (outside request #4002 by
Markus8510). It prices a user performance map, outdoor x supply -> COP, through
``thermal_model``'s COP law and its batch twin. It also covers the options
flow's refusal of a malformed map, and the learned COP scale's restart when
the law moves.
"""
from __future__ import annotations

import asyncio
import sys
from dataclasses import replace

import numpy as np

from harness import FakeEntry, FakeHass, Results

from heatpump_optimizer import cop_law as _cm_law
from heatpump_optimizer import sensor as _cm_sensor
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.coordinator import _publish_params as _cm_publish, _watch_lift as _cm_watch_lift
from homeassistant.helpers import storage as _cm_storage
from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP

R = Results("Feature modules: the model seam")

R.section("a user performance map prices COP (R11-OUTSIDE-COP-SOURCE, #4002)")

# Outdoor -7, 2, 7 °C; supply 35 and 55 °C. The (-7, 35) node is 2.0.
_CM_TEXT = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"


def _cm_model(text=_CM_TEXT, defrost=True, **fields):
    params = _CmTP.from_config({"heat_pump_cop_map": text, "heat_pump_cop_map_includes_defrost": defrost})
    return _CmTM(replace(params, **fields))


class _CmDerate:
    """A learned defrost derate of 0.8 in the frosting band (-5..5 °C), 1.0 outside it."""

    @staticmethod
    def factor(outdoor, _humidity):
        return 0.8 if -5.0 <= outdoor <= 5.0 else 1.0


_cm = _cm_model(cop_scale=1.1)
R.check("a map node prices map x the learned scale: (-7, 35) = 2.0 x 1.1",
        abs(_cm.compute_cop(-7.0) - 2.2) < 1e-12, f"{_cm.compute_cop(-7.0)!r}")
# Off the nodes: outdoor 0 is 7/9 of the way from -7 to 2, supply 45 half way
# from 35 to 55: (2.0*2 + 3.0*7)/9 = 25/9 and (1.5*2 + 2.2*7)/9 = 18.4/9,
# averaged = 43.4/18. The hot-water tank at 45 °C is the supply.
_cm1 = _cm_model()
R.check("bilinear between nodes: (0 °C, 45 °C) = 43.4/18",
        abs(_cm1.compute_cop_dhw(0.0, 45.0) - 43.4 / 18) < 1e-12, f"{_cm1.compute_cop_dhw(0.0, 45.0)!r}")
R.check("bilinear in the second outdoor interval: (4.5 °C, 35 °C) = (3.0 + 4.0) / 2",
        _cm1.compute_cop(4.5) == 3.5, f"{_cm1.compute_cop(4.5)!r}")
R.check("the resistive floor holds under a map: 1.5 x a scale of 0.6 prices 1.0",
        _cm_model(cop_scale=0.6).compute_cop_dhw(-7.0, 55.0) == 1.0
        and _cm_model(cop_scale=0.7).compute_cop_dhw(-7.0, 55.0) == 1.5 * 0.7)
# An 80 °C tank over a top row at 25 °C: the Carnot ratio at 7 °C outdoor is
# (353.15/73) / (298.15/18) = 0.292. Over a top row at 21 °C it is
# (353.15/73) / (294.15/14) = 0.230, under the floor, so 8.0 prices 8.0 x 0.25.
R.check("the lift ratio above the top row is floored at 0.25",
        abs(_cm_model("-7 7\n20 8.0 8.0\n25 8.0 8.0\n").compute_cop_dhw(0.0, 80.0)
            - 8.0 * (353.15 / 73.0) / (298.15 / 18.0)) < 1e-12
        and _cm_model("-7 7\n20 8.0 8.0\n21 8.0 8.0\n").compute_cop_dhw(0.0, 80.0) == 2.0)
R.check("outdoor outside the axis holds the edge column",
        _cm1.compute_cop(-20.0) == 2.0 and _cm1.compute_cop(20.0) == 4.0,
        f"{_cm1.compute_cop(-20.0)!r} {_cm1.compute_cop(20.0)!r}")
# Above the top row: the top row's COP x the Carnot ratio of 65 to 55 °C at
# the rating outdoor (7 °C = 280.15 K): (338.15/58) / (328.15/48).
_cm_dhw65 = 1.5 * (338.15 / 58.0) / (328.15 / 48.0)
R.check("a tank above the top row pays the Carnot lift from it",
        abs(_cm1.compute_cop_dhw(-7.0, 65.0) - _cm_dhw65) < 1e-12
        and _cm1.compute_cop_dhw(-7.0, 65.0) == float(1.5 * _cm_law.carnot_ratio(7.0, 7.0, 65.0, 55.0)),
        f"{_cm1.compute_cop_dhw(-7.0, 65.0)!r} vs {_cm_dhw65!r}")
_cm_flat = _cm_model("-20 0 20\n35 3 3.5 4\n55 2.5 2.5 2.5\n")
_cm_rows = [[_cm_flat.compute_cop_dhw(o, s) for o in np.arange(-25.0, 31.0, 1.0)] for s in (65.0, 70.0, 75.0)]
R.check("a flat top row stays non-decreasing in outdoor for a 65-75 °C tank",
        all(b >= a for row in _cm_rows for a, b in zip(row, row[1:])), f"{[r[:3] for r in _cm_rows]}")

# The lower floor by supply source. Rows 25 and 35 °C, the 25 row 20 % higher:
# a store's water colder than the 35 °C reference prices the reference row, a
# direct plant's curve at 25 °C prices its own row.
_cm_low_text = "-7 7\n25 2.4 3.6\n35 2.0 3.0\n"
_cm_tank = _cm_model(_cm_low_text, cop_flow_carnot=True)
_cm_curve = _cm_model(_cm_low_text, flow_curve_cop=True)
_cm_curve.curve_flow_temp = lambda _o: 25.0
R.check("a throttled tank at 25 °C prices the 35 °C reference row",
        _cm_tank.compute_cop(-7.0, flow_temp=25.0) == 2.0, f"{_cm_tank.compute_cop(-7.0, flow_temp=25.0)!r}")
R.check("a hot-water tank at 25 °C prices the 35 °C reference row",
        _cm_tank.compute_cop_dhw(-7.0, 25.0) == 2.0, f"{_cm_tank.compute_cop_dhw(-7.0, 25.0)!r}")
R.check("a direct plant whose curve reads 25 °C prices the 25 °C row",
        _cm_curve.compute_cop(-7.0) == 2.4, f"{_cm_curve.compute_cop(-7.0)!r}")

# The declared defrost property: a derate of 0.8 in the band multiplies only a
# map declared without defrost, and nothing outside the band.
_cm_with = _cm_model(defrost=True, defrost_derate=_CmDerate())
_cm_wo = _cm_model(defrost=False, defrost_derate=_CmDerate())
R.check("a map declared with defrost takes no learned derate on top",
        _cm_with.compute_cop(2.0) == 3.0, f"{_cm_with.compute_cop(2.0)!r}")
R.check("a map declared without defrost takes it, in the band only",
        _cm_wo.compute_cop(2.0) == 3.0 * 0.8 and _cm_wo.compute_cop(7.0) == _cm_with.compute_cop(7.0),
        f"{_cm_wo.compute_cop(2.0)!r} {_cm_wo.compute_cop(7.0)!r}")
_cm_np0 = _CmTM(_CmTP.from_config({}))
_cm_npd = _CmTM(replace(_CmTP.from_config({}), defrost_derate=_CmDerate()))
R.check("with no map the nameplate law still takes the learned derate, in the band only",
        _cm_npd.compute_cop(2.0) == _cm_np0.compute_cop(2.0) * 0.8
        and _cm_npd.compute_cop(12.0) == _cm_np0.compute_cop(12.0),
        f"{_cm_npd.compute_cop(2.0)!r} vs {_cm_np0.compute_cop(2.0)!r}")
R.check("the defrost property is part of the fingerprint",
        _cm_with.params.cop_map.fingerprint != _cm_wo.params.cop_map.fingerprint)

# Batch/scalar parity, bitwise, per row: the batch twin's row against the
# scalar law on the same tank, a throttled plant, derate on, map without defrost.
_cm_par = _cm_model(defrost=False, defrost_derate=_CmDerate(), cop_flow_carnot=True, cop_scale=0.93)
_cm_tanks = np.array([20.0, 34.9, 35.0, 41.3, 55.0, 61.7, 72.0, float("nan")])
_cm_bad = [(o, t) for o in (-25.0, -7.0, -3.3, 0.0, 4.4, 7.0, 15.0)
           for t, b in zip(_cm_tanks, _cm_par._batch_cop(o, None, _cm_tanks, True))
           if b != _cm_par.compute_cop(o, flow_temp=float(t))]
R.check("the batch twin equals the scalar law bitwise on every tank", not _cm_bad, f"{_cm_bad[:4]}")

# A map sampled from the nameplate law at its own nodes equals that law there
# (flow_curve_cop off, no derate), and differs between them: a wrong axis order
# or weight breaks the node identity.
_cm_np = _CmTM(_CmTP.from_config({}))
_cm_o, _cm_s = (-15.0, -5.0, 5.0, 15.0), (35.0, 45.0, 55.0)
_cm_np_text = " ".join(map(repr, _cm_o)) + "\n" + "\n".join(
    repr(s) + " " + " ".join(repr(_cm_np.compute_cop_dhw(o, s)) for o in _cm_o) for s in _cm_s)
_cm_sampled = _cm_model(_cm_np_text)
_cm_node_err = max(abs(_cm_sampled.compute_cop_dhw(o, s) - _cm_np.compute_cop_dhw(o, s)) for o in _cm_o for s in _cm_s)
R.check("a map sampled from the nameplate law equals it at every node",
        _cm_node_err < 1e-12, f"max error {_cm_node_err!r}")
R.check("... and differs between the nodes",
        abs(_cm_sampled.compute_cop_dhw(0.0, 50.0) - _cm_np.compute_cop_dhw(0.0, 50.0)) > 1e-6)

R.check("the health watch's lift factor under a map is the map's own ratio",
        _cm1.lift_factor(-7.0, 35.0) == 1.0 and _cm1.lift_factor(-7.0, 55.0) == 1.5 / 2.0,
        f"{_cm1.lift_factor(-7.0, 55.0)!r}")

# The options flow names each refusal on the field.
_cm_refusals = {
    "": None,
    "35 2 3\n": "cop_map_points",
    "-7 x\n35 2 3\n55 1 2\n": "cop_map_invalid",
    "-7 2\n35 2 3 4\n55 1 2\n": "cop_map_ragged",
    "-7\n35 2\n55 1\n": "cop_map_points",
    "2 -7\n35 2 3\n55 1 2\n": "cop_map_axis_order",
    "-50 2\n35 2 3\n55 1 2\n": "cop_map_outdoor_range",
    "-7 2\n35 2 3\n95 1 2\n": "cop_map_supply_range",
    "-7 2\n35 2 3\n55 0.5 2\n": "cop_map_cop_range",
    "-7;2\n35;2,0;3,0\n55;1,5;2,2\n": None,
}
_cm_got = {t: _cm_law.map_errors(t, "heat_pump_cop_map").get("heat_pump_cop_map") for t in _cm_refusals}
R.check("the options flow refuses each malformed map with its own key",
        _cm_got == _cm_refusals, f"{_cm_got}")
R.check("the learning view names the map basis only under a map",
        _cm_law.basis_view(None) == {} and _cm_law.basis_view(_cm1.params.cop_map) == {"cop_basis": "map"})
# The example map docs/configuration.md "Performance map" prints, verbatim,
# comment line included: the page must accept what the guide tells a user to paste.
_CM_DOC_EXAMPLE = """# outdoor:  -15   -7    2    7
-15 -7 2 7
35  2.3  2.8  3.4  4.1
45  1.9  2.3  2.8  3.4
55  1.6  1.9  2.3  2.7
"""
_cm_doc = _cm_law.map_from_config(_CM_DOC_EXAMPLE, True)
R.check("the guide's example map, its # comment line included, parses as a 4 x 3 map",
        _cm_law.map_errors(_CM_DOC_EXAMPLE, "heat_pump_cop_map") == {} and _cm_doc is not None
        and _cm_doc.outdoor_c == (-15.0, -7.0, 2.0, 7.0) and _cm_doc.supply_c == (35.0, 45.0, 55.0)
        and _cm_doc.cop[0] == (2.3, 2.8, 3.4, 4.1),
        f"{_cm_law.map_errors(_CM_DOC_EXAMPLE, 'heat_pump_cop_map')}")
R.check("an unparseable stored map prices the nameplate, never a guess",
        _CmTP.from_config({"heat_pump_cop_map": "-7 2\n35 2 3 4\n"}).cop_map is None)


# The learned scale re-anchors when the law moves, read through the real loader.
def _cm_load(stored, with_map, entry_id):
    opts = {"heat_pump_cop_map": _CM_TEXT} if with_map else {}
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                              "outdoor_temp_entity": "sensor.outdoor"},
                                        options=opts, entry_id=entry_id))
    asyncio.run(coord._thermal_learning_store.async_save(stored))
    asyncio.run(coord._async_load_thermal_learning())
    return coord


_cm_learned = {"cop_scale": 1.3, "cop_samples": 40}
_cm_fp = _cm_law.parse_map(_CM_TEXT).fingerprint
_cm_cases = {
    "nameplate store, map on": (_cm_load(dict(_cm_learned), True, "cm1"), 1.0, 0),
    "nameplate store, map off": (_cm_load(dict(_cm_learned), False, "cm2"), 1.3, 40),
    "same map's store, map on": (_cm_load({**_cm_learned, "cop_law_anchor": _cm_fp}, True, "cm3"), 1.3, 40),
    "map store, map off": (_cm_load({**_cm_learned, "cop_law_anchor": _cm_fp}, False, "cm4"), 1.0, 0),
}
_cm_load_bad = {k: (c._cop_scale, c._cop_samples) for k, (c, scale, n) in _cm_cases.items()
                if (c._cop_scale, c._cop_samples) != (scale, n)}
R.check("the COP scale restarts only where the stored law differs", not _cm_load_bad, f"{_cm_load_bad}")
_cm_saved = {k: c._thermal_learning_payload().get("cop_law_anchor") for k, (c, _s, _n) in _cm_cases.items()}
R.check("the anchor is written only while a map is in force",
        _cm_saved == {"nameplate store, map on": _cm_fp, "nameplate store, map off": None,
                      "same map's store, map on": _cm_fp, "map store, map off": None}
        and "cop_law_anchor" not in _cm_cases["nameplate store, map off"][0]._thermal_learning_payload(),
        f"{_cm_saved}")



def _cm_coord(with_map, entry_id, **data):
    opts = {"heat_pump_cop_map": _CM_TEXT} if with_map else {}
    return Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                             "outdoor_temp_entity": "sensor.outdoor", **data},
                                       options=opts, entry_id=entry_id))


# The COP health watch on a priced-lift install with a supply sensor, at -7 °C
# outdoor and a 55 °C supply. Under the map it divides by the map's own ratio
# (1.5 / 2.0, its 55 and 35 °C rows), not the nameplate Carnot factor. It files
# the sample under its own "maplift" baseline.
def _cm_watch(with_map, entry_id):
    coord = _cm_coord(with_map, entry_id, heat_pump_supply_temp_entity="sensor.supply")
    _cm_publish(coord, flow_curve_cop=True)
    coord._flow_bias.last_supply_c = 55.0
    coord._ctx._current_state.outdoor_temperature = -7.0
    return coord, _cm_watch_lift(coord, False)


_cm_wmap, _cm_wjudged = _cm_watch(True, "cm5")
_cm_wnp, _cm_wnp_judged = _cm_watch(False, "cm6")
R.check("a map install's COP watch divides by the map's ratio, into the maplift baseline",
        _cm_wjudged == (0.75, "maplift"), f"{_cm_wjudged!r}")
R.check("... and a nameplate install's by the Carnot lift factor, into the lift baseline",
        _cm_wnp_judged == (_cm_wnp._thermal_model.flow_lift_factor(-7.0, 55.0), "lift")
        and _cm_wnp_judged[0] != 0.75, f"{_cm_wnp_judged!r}")

# The map's baseline survives a restart beside the nameplate one.
_cm_wmap._cop_baseline[(4, "maplift")] = (3.1, 12)
_cm_wmap._cop_baseline[(4, "lift")] = (2.9, 7)
asyncio.run(_cm_wmap._async_save_thermal_learning())
_cm_back = _cm_coord(True, "cm5")
asyncio.run(_cm_back._async_load_thermal_learning())
R.check("a map's COP baseline survives a store round-trip under its own tag",
        {k: tuple(v) for k, v in _cm_back._cop_baseline.items()} == {(4, "maplift"): (3.1, 12), (4, "lift"): (2.9, 7)},
        f"{dict(_cm_back._cop_baseline)}")

# A law change writes the store at load: a complete payload a nameplate install
# wrote, loaded under a map, is saved again with the map's anchor; the same
# payload reloaded under the same map writes nothing (the control).
asyncio.run(_cm_wnp._async_save_thermal_learning())
_cm_key = _cm_wnp._thermal_learning_store._key
_cm_moved = _cm_coord(True, "cm6")
_cm_n0 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
asyncio.run(_cm_moved._async_load_thermal_learning())
_cm_n1 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
_cm_anchor = asyncio.run(_cm_moved._thermal_learning_store.async_load()).get("cop_law_anchor")
asyncio.run(_cm_moved._async_load_thermal_learning())
_cm_n2 = _cm_storage.SAVE_COUNTS.get(_cm_key, 0)
R.check("a moved COP law writes the store once at load, under the map's anchor",
        (_cm_n1 - _cm_n0, _cm_anchor, _cm_n2 - _cm_n1) == (1, _cm_fp, 0),
        f"writes {_cm_n1 - _cm_n0}, anchor {_cm_anchor!r}, reload writes {_cm_n2 - _cm_n1}")

# The published learning view and the model-status sensor name the basis only under a map.
_cm_wmap.data = _cm_wmap._learning_view()
_cm_wnp.data = _cm_wnp._learning_view()
_cm_cop_attr = {k: _cm_sensor.ModelStatusSensor(c, FakeEntry(data={})).extra_state_attributes["cop"]
                for k, c in (("map", _cm_wmap), ("nameplate", _cm_wnp))}
R.check("the learning view publishes cop_basis map under a map, nothing on the nameplate",
        _cm_wmap.data.get("cop_basis") == "map" and "cop_basis" not in _cm_wnp.data,
        f"{_cm_wmap.data.get('cop_basis')!r} {_cm_wnp.data.get('cop_basis')!r}")
R.check("the model-status sensor's cop attribute carries basis map only under a map",
        _cm_cop_attr["map"].get("basis") == "map" and "basis" not in _cm_cop_attr["nameplate"],
        f"{_cm_cop_attr}")

# One Carnot kernel serves the scalar law, the batch twin and the map. Its
# outdoor is capped at the rating (7 degC) and floored at the nameplate factor's
# pinned band (7 - 28 = -21 degC). The expected values are the Carnot arithmetic
# written out, at a 55 degC flow against the 35 degC reference.
_cm_at = {o: (328.15 / (328.15 - (o + 273.15))) / (308.15 / (308.15 - (o + 273.15))) for o in (7.0, 0.0, -21.0)}
_cm_np_tm = _cm_wnp._thermal_model
_cm_lift = {o: _cm_np_tm.flow_lift_factor(o, 55.0) for o in (20.0, 7.0, 0.0, -21.0, -40.0)}
R.check("the nameplate lift is the Carnot ratio, capped at the rating outdoor and floored at the pinned band's edge",
        _cm_lift == {20.0: _cm_at[7.0], 7.0: _cm_at[7.0], 0.0: _cm_at[0.0], -21.0: _cm_at[-21.0], -40.0: _cm_at[-21.0]}
        and _cm_at[7.0] < _cm_at[0.0] < _cm_at[-21.0] < 1.0 and _cm_np_tm.flow_lift_factor(0.0, 35.0) == 1.0,
        f"{_cm_lift} against {_cm_at}")
_cm_rows = _cm_law.carnot_ratio(7.0, 0.0, np.array([30.0, 55.0, 2000.0]), 35.0)
R.check("the kernel is elementwise for the batch twin, bitwise the scalar's, and floored at 0.25",
        _cm_rows[1] == _cm_lift[0.0] and _cm_rows[2] == 0.25 and _cm_rows[0] > 1.0
        and _cm_law.carnot_ratio(7.0, 0.0, 2000.0, 35.0, max) == 0.25, f"{_cm_rows!r}")

R.check("the kernel keeps a 1 K minimum lift on the flow and on the reference",
        _cm_law.carnot_ratio(40.0, 40.0, 40.5, 35.0, max) == 313.65 / 308.15, f"{_cm_law.carnot_ratio(40.0, 40.0, 40.5, 35.0, max)!r}")
# The nameplate law through the same kernel: a tank at or below the reference
# flow pays no lift and earns no boost, on the scalar law and on the batch twin.
# The twin's rows are the scalar's bitwise at the live outdoor.
_cm_npl = _cm_model(text="", defrost_derate=_CmDerate(), cop_flow_carnot=True, cop_scale=0.93)
_cm_np_bad = [(o, t) for o in (-25.0, -7.0, -3.3, 0.0, 4.4, 7.0, 15.0)
              for t, b in zip(_cm_tanks, _cm_npl._batch_cop(o, None, _cm_tanks, True))
              if b != _cm_npl.compute_cop(o, flow_temp=float(t))]
R.check("on the nameplate law the batch twin equals the scalar law bitwise on every tank", not _cm_np_bad, f"{_cm_np_bad[:4]}")
R.check("... a tank below the reference flow prices the reference, a 55 degC one the Carnot ratio below it",
        _cm_npl.compute_cop(0.0, flow_temp=20.0) == _cm_npl.compute_cop(0.0, flow_temp=35.0)
        and _cm_npl._batch_cop(0.0, None, np.array([20.0]), True)[0] == _cm_npl.compute_cop(0.0, flow_temp=35.0)
        and abs(_cm_npl.compute_cop(0.0, flow_temp=55.0) / _cm_npl.compute_cop(0.0, flow_temp=35.0) - _cm_at[0.0]) < 1e-12,
        f"{_cm_npl.compute_cop(0.0, flow_temp=20.0)!r} {_cm_npl.compute_cop(0.0, flow_temp=35.0)!r} {_cm_npl.compute_cop(0.0, flow_temp=55.0)!r}")

# The map's batch dispatch: only a throttled plant (a valve and the Carnot flag)
# passes the tank, and only a curve plant without that flag passes its curve.
_cm_unthrottled = _cm_model(cop_flow_carnot=False)
_cm_flagged = _cm_model(flow_curve_cop=True, cop_flow_carnot=True)
_cm_flagged.curve_flow_temp = lambda _o: 55.0
R.check("under a map the batch twin prices the 35 degC reference for a plant that does not throttle",
        float(_cm_unthrottled._batch_cop(-7.0, None, np.array([55.0]), True)) == 2.0
        and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)) == 2.0
        and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), True)[0]) == 1.5,
        f"{_cm_unthrottled._batch_cop(-7.0, None, np.array([55.0]), True)!r} {_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)!r}")


class _CmHumidity:
    """A derate that records the humidity each law hands it."""

    def __init__(self):
        self.seen = []

    def factor(self, _outdoor, humidity):
        self.seen.append(humidity)
        return 0.9


_cm_hum = _CmHumidity()
_cm_hum_tm = _cm_model(text="", defrost_derate=_cm_hum, ambient_humidity=61.0)
_cm_hum_tm.compute_cop(0.0, humidity=float("nan"))
_cm_hum_tm._batch_cop(0.0, float("nan"), np.array([40.0]), False)
_cm_hum_tm.compute_cop(0.0, humidity=72.0)
R.check("an unknown (NaN) forecast humidity reaches the derate as the ambient one, a known one as itself",
        _cm_hum.seen == [61.0, 61.0, 72.0], f"{_cm_hum.seen}")

# The grid rules' edges: 16 points are a map and 17 are not, a repeated axis
# value is out of order, and a nan or inf token is not a number.
_cm_axis16 = " ".join(str(-20 + 2 * i) for i in range(16))
_cm_edge = {
    f"{_cm_axis16}\n35 {'3 ' * 16}\n55 {'2 ' * 16}\n": None,
    f"{_cm_axis16} 12\n35 {'3 ' * 17}\n55 {'2 ' * 17}\n": "cop_map_points",
    "-7 -7 2\n35 2 2 3\n55 1 1 2\n": "cop_map_axis_order",
    "-7 2\n35 2 3\n35 1 2\n": "cop_map_axis_order",
    "-7 nan\n35 2 3\n55 1 2\n": "cop_map_invalid",
    "-7 2\n35 2 inf\n55 1 2\n": "cop_map_invalid",
}
_cm_edge_got = {t: _cm_law.map_errors(t, "f").get("f") for t in _cm_edge}
R.check("a map's point cap, strict axis order and finite tokens are each refused at their edge",
        _cm_edge_got == _cm_edge, f"{list(_cm_edge_got.values())}")

_cm_bare = _cm_law.CopMap((0.0, 1.0), (35.0, 55.0), ((2.0, 2.0), (1.0, 1.0)))
R.check("a map carries defrost unless told otherwise, a 12-hex fingerprint, and a refusal that reads as its key",
        _cm_bare.includes_defrost is True and len(_cm_bare.fingerprint) == 12
        and str(_cm_law.CopMapError("cop_map_ragged")) == "cop_map_ragged",
        f"{_cm_bare.includes_defrost!r} {_cm_bare.fingerprint!r} {str(_cm_law.CopMapError('cop_map_ragged'))!r}")

# The COP-health baseline's store key has one codec: its curve by suffix, and back.
_CM_KEYS = {"4": (4, False), "4:dhw": (4, True), "-3:lift": (-3, "lift"), "4:maplift": (4, "maplift")}
_cm_unknown = []
for _cm_bad in ("4:other", "x:lift"):
    try:
        _cm_unknown.append(_cm_law.baseline_bucket(_cm_bad))
    except (KeyError, ValueError) as _cm_err:
        _cm_unknown.append(type(_cm_err).__name__)
R.check("a baseline key reads as its bucket and curve, writes back as itself, and an unknown one is refused",
        {k: _cm_law.baseline_bucket(k) for k in _CM_KEYS} == _CM_KEYS
        and {_cm_law.baseline_key(b): b for b in _CM_KEYS.values()} == _CM_KEYS
        and _cm_unknown == ["KeyError", "ValueError"]
        and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
        f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")


# --- R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor --
# Design ec9e6994aa: with no indoor entity, a single-zone model and a room list,
# the house learner, curve comfort, the one-step and lead-time accuracy, and the
# drift watch's input health read the whole list's mean. They do so only while
# every room reads usably at both ends of the interval (``rooms.whole_since``).
# Else the rooms-partial freeze; no list or two-zone keeps not_configured.
R.section("R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor")
import asyncio as _nl_aio  # noqa: E402
from datetime import datetime as _NlDatetime, timedelta  # noqa: E402

from harness import UTC as _NL_UTC  # noqa: E402
from plants import _t2_coord  # noqa: E402
from homeassistant.util import dt as _nl_dt  # noqa: E402
from heatpump_optimizer import coordinator as _nl_cm  # noqa: E402
from heatpump_optimizer import rooms as _nl_rooms  # noqa: E402
from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NL_KEY  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _NlResult  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _NlState  # noqa: E402
from heatpump_optimizer import sysid as _nl_sysid  # noqa: E402
from heatpump_optimizer import thermal_model as _nl_tm  # noqa: E402
from heatpump_optimizer.snapshots import BIAS_TRIP_DAYS as _NL_TRIP  # noqa: E402


def _nl_plan(room, start):
    """A plan whose room trajectory is ``room`` from ``start``, 15 min steps."""
    n = len(room)
    return _NlResult(
        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(room), status="optimal",
    )


_NL_PARTIAL, _NL_UNCONF = _nl_tm.ROOMS_PARTIAL_FREEZE, _nl_tm.INDOOR_UNCONFIGURED_FREEZE


def _nl_list(temps):
    """A room list: a float reads, None is a stale room."""
    return tuple(_nl_rooms.RoomReading(entity_id=f"climate.r{i}", temperature_c=t, target_c=22.0, hvac_mode="heat",
                                 problem=None if t is not None else "stale")
                 for i, t in enumerate(temps))


# The list cases, at the design's two ends: one room and twenty.
_NL_ONE, _NL_ONE_OFF = _nl_list([20.9]), _nl_list([None])
_NL_20 = _nl_list([20.4, 21.4] * 10)
_NL_20_11 = _nl_list([20.4, 21.4] * 5 + [20.9] + [None] * 9)
_NL_20_9 = _nl_list([20.4, 21.4] * 4 + [20.9] + [None] * 11)
_nl_whole = {
    "one read": _nl_rooms.whole_c(_NL_ONE, False), "one unread": _nl_rooms.whole_c(_NL_ONE_OFF, False),
    "20 whole": _nl_rooms.whole_c(_NL_20, False), "11 of 20 (quorum)": _nl_rooms.whole_c(_NL_20_11, False),
    "9 of 20": _nl_rooms.whole_c(_NL_20_9, False), "20 whole, two-zone": _nl_rooms.whole_c(_NL_20, True),
    "no list": _nl_rooms.whole_c((), False),
}
R.check(
    "R11-D12-no-indoor-learners: rooms.whole_c is the whole list's mean, and rooms.house_c's "
    "when whole; None with one room unusable, quorum met or not, on a two-zone model, or no list",
    {k: None if v is None else round(v, 9) for k, v in _nl_whole.items()} == {
        "one read": 20.9, "one unread": None, "20 whole": 20.9, "11 of 20 (quorum)": None,
        "9 of 20": None, "20 whole, two-zone": None, "no list": None,
    } and _nl_whole["20 whole"] == _nl_rooms.house_c(_NL_20, False, 0.0)
    and _nl_rooms.house_c(_NL_20_11, False, 0.0) is not None,
    str(_nl_whole),
)
_nl_pred = {
    (indoor, whole): _nl_tm.learner_room_unread({"indoor_temp_entity": "sensor.indoor"} if indoor else {}, whole)
    for indoor in (True, False) for whole in (None, True, False)
}
R.check(
    "R11-D12-no-indoor-learners: learner_room_unread: an indoor entity answers None whatever the "
    "list; without one, no list evidence (None) is not_configured, whole None, partial rooms_partial; "
    "config None invents nothing",
    _nl_pred == {(True, None): None, (True, True): None, (True, False): None,
                 (False, None): _NL_UNCONF, (False, True): None, (False, False): _NL_PARTIAL}
    and _nl_tm.learner_room_unread(None, False) is None,
    str(_nl_pred),
)

_NL_T1 = _NlDatetime(2026, 2, 1, 3, 0, 0, tzinfo=_NL_UTC)  # dark: the house learner replays only dark intervals
_NL_STATE = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
                         slab_temperature=27.0, outdoor_temperature=-5.0)
_NL_TWO_ZONE = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                "lower_floor_temp_entity": "sensor.lower"}


def _nl_coord(opening, now, *, indoor=False, two_zone=False, **config):
    """A coordinator one interval (0.5 h to _NL_T1) after a baseline at which the list
    read ``opening``; it reads ``now`` at _NL_T1. The house is the whole mean, as
    ``house_level`` writes it, else 20.9 (the indoor reading, or a stand-in)."""
    cfg = {"outdoor_temp_entity": "sensor.outdoor", "curve_learning_enabled": True, **(_NL_TWO_ZONE if two_zone else {}), **config}
    if indoor:
        cfg["indoor_temp_entity"] = "sensor.indoor"
    if now:
        cfg[_NL_KEY] = [r.entity_id for r in now]
    c = _t2_coord(**cfg)
    c._current_state = replace(_NL_STATE)
    _nl_rooms.record(c, opening or ())
    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
    try:
        c._close_fabric_interval()  # the baseline, and the list's bit beside it (F1)
    finally:
        _nl_dt.freeze(None)
    _nl_rooms.record(c, now or ())
    house = _nl_rooms.whole_c(now or (), two_zone)
    observed = 20.9 if house is None else house
    c._current_state = replace(_NL_STATE, room_temperature=observed, upper_floor_temperature=observed)
    c._current_action = {"power": 2.0}
    c._mode = _nl_cm.MODE_AUTO
    return c


def _nl_at(c, call):
    _nl_dt.freeze(_NL_T1)
    try:
        return call()
    finally:
        _nl_dt.freeze(None)


def _nl_outputs(c):
    """Every output the design names, for one coordinator, at _NL_T1."""
    ctx = getattr(c, "_ctx", c)
    out = {"health": c._inputs_unhealthy()}
    # Curve comfort: a day's margin recorded or not (before the close, as the cycle runs it).
    _nl_at(c, lambda: c._track_curve_comfort(_NL_T1))
    out["curve"] = c._curve_day_worst is not None
    # One-step sample and lead score: a promise 0.6 K warm settles now.
    c._accuracy.note_lead_prediction(_NL_T1, 3.0, ctx._current_state.room_temperature + 0.6)
    c._pending_prediction = {"when": _NL_T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
    _nl_at(c, c._record_accuracy)
    sample = c._accuracy.samples[-1] if c._accuracy.samples else None
    out["sample"] = None if sample is None or sample.actual_temp is None else round(sample.actual_temp, 6)
    out["lead scored"] = not c._accuracy.lead_pending
    # The house learner, last: its interval is the one the rig closed.
    interval = _nl_at(c, c._close_fabric_interval)
    clean = _nl_at(c, lambda: _nl_aio.run(c._async_learn_house_heat_loss(interval)))
    out["house"] = (c._house_heat_loss_samples, c._learner_freezes.last, clean)
    out["sysid"] = _nl_sysid.hold_reason(getattr(c, "_pump_signals", None), None, ctx._config, _NL_T1)
    return out


_NL_ROWS = {  # the design's D12 matrix rows 1-10
    "1 indoor, no list": dict(opening=None, now=None, indoor=True),
    "2 indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True),
    "2 indoor, list partial": dict(opening=_NL_20_11, now=_NL_20_11, indoor=True),
    "3 no indoor, no list": dict(opening=None, now=None),
    "4 one room read": dict(opening=_NL_ONE, now=_NL_ONE),
    "5 one room unread": dict(opening=_NL_ONE, now=_NL_ONE_OFF),
    "6 20 rooms whole": dict(opening=_NL_20, now=_NL_20),
    "7 11 of 20 (quorum)": dict(opening=_NL_20_11, now=_NL_20_11),
    "8 9 of 20": dict(opening=_NL_20_9, now=_NL_20_9),
    "9 whole now, partial at baseline": dict(opening=_NL_20_11, now=_NL_20),
    "10 two-zone, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
}
_nl_rows = {k: _nl_outputs(_nl_coord(**v)) for k, v in _NL_ROWS.items()}
_NL_LEARNS = {"health": None, "curve": True, "sample": 20.9, "lead scored": True, "house": (1, None, True)}
_NL_HELD = {"health": _NL_PARTIAL, "curve": False, "sample": None, "lead scored": False,
            "house": (0, _NL_PARTIAL, False), "sysid": _NL_UNCONF}
_NL_UNSET = {"health": None, "curve": False, "sample": None, "lead scored": False,
             "house": (0, _NL_UNCONF, False), "sysid": _NL_UNCONF}
R.check(
    "R11-D12-no-indoor-learners: the D12 matrix (indoor x list x quorum x zones), each output: "
    "an indoor install learns from its sensor whatever the list (rows 1-2); no indoor and no "
    "list, or two-zone, stays not_configured with healthy inputs (3, 10); one room or twenty "
    "whole at both ends learn from the mean -- house fold, curve day, one-step sample 20.9, lead "
    "scored, span clean (4, 6); one room unusable, quorum met or not, or partial at the baseline "
    "learn nothing and the day is unhealthy (5, 7-9; 9 leaves the counter span unclean, F2); the "
    "experiment holds as not_configured on every no-indoor row (R2)",
    _nl_rows == {
        "1 indoor, no list": {**_NL_LEARNS, "sysid": None},
        "2 indoor, list whole": {**_NL_LEARNS, "sysid": None},
        "2 indoor, list partial": {**_NL_LEARNS, "sysid": None},
        "3 no indoor, no list": _NL_UNSET,
        "4 one room read": {**_NL_LEARNS, "sysid": _NL_UNCONF},
        "5 one room unread": _NL_HELD,
        "6 20 rooms whole": {**_NL_LEARNS, "sysid": _NL_UNCONF},
        "7 11 of 20 (quorum)": _NL_HELD,
        "8 9 of 20": _NL_HELD,
        "9 whole now, partial at baseline": _NL_HELD,
        "10 two-zone, list whole": _NL_UNSET,
    },
    "\n".join(f"{k}: {v}" for k, v in _nl_rows.items()),
)


# F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
# and nowhere else: a refresh that reads the list between two closes moves neither.
def _nl_f1():
    c = _nl_coord(_NL_20, _NL_20)  # a whole baseline
    seen = {"baseline whole": (_nl_rooms.whole_since(c, False), c._last_house_sample_time)}
    _nl_rooms.record(c, _NL_20_11)  # a refresh reads a room unusable, no close
    seen["refresh, partial"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
    _nl_rooms.record(c, _NL_20)  # the next refresh, whole again: the baseline was not moved
    seen["refresh, whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
    _nl_rooms.record(c, _NL_20_11)
    _nl_at(c, c._close_fabric_interval)  # a close on a partial list
    _nl_rooms.record(c, _NL_20)
    seen["closed partial, now whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
    _nl_at(c, c._close_fabric_interval)  # the interval closing now opened partial
    seen["one more close"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
    _nl_dt.freeze(_NL_T1 + timedelta(hours=0.5))
    try:
        c._close_fabric_interval()
    finally:
        _nl_dt.freeze(None)
    seen["two closes whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
    return seen


_nl_f1_seen = _nl_f1()
_NL_T0 = _NL_T1 - timedelta(hours=0.5)
R.check(
    "R11-D12-no-indoor-learners F1: the list's baseline bit and the house sample advance "
    "together, at a close only: a refresh reading a room unusable and then whole again leaves "
    "the baseline whole; a close on a partial list makes the next interval partial until a "
    "close on a whole one opens the interval after it",
    _nl_f1_seen == {
        "baseline whole": (True, _NL_T0), "refresh, partial": (False, _NL_T0),
        "refresh, whole": (True, _NL_T0), "closed partial, now whole": (True, _NL_T1),
        "one more close": (False, _NL_T1),
        "two closes whole": (True, _NL_T1 + timedelta(hours=0.5)),
    },
    str(_nl_f1_seen),
)


# Row 11: lead filing (design-verdict 326001f137, fixer note 1). At rooms partial the
# solve files no room lead promise; the tank's lead record and the day-ahead
# replay's promise are filed as on every other install (the replay's measured
# line is the one-step sample, which the gate above already withholds).
def _nl_file(opening, now, **kw):
    c = _nl_coord(opening, now, **kw)
    c._dhw_probe_temperature = lambda: 50.0
    mid = _NL_T1.replace(hour=0)  # PROMISE_HOUR: the solve that files the day's promise
    plan = replace(_nl_plan([20.9] * 100, mid), dhw_temp_trajectory=[50.0 + 0.01 * i for i in range(100)])
    _nl_at(c, lambda: c._file_lead_predictions(plan, mid))
    return (len(c._accuracy.lead_pending), list(c._dhw_accuracy.lead_pending), sorted(c._accuracy.promises))


_nl_files = {k: _nl_file(**_NL_ROWS[k]) for k in (
    "1 indoor, no list", "3 no indoor, no list", "6 20 rooms whole", "7 11 of 20 (quorum)",
    "9 whole now, partial at baseline")}
_nl_tank, _nl_promise = _nl_files["1 indoor, no list"][1], _nl_files["1 indoor, no list"][2]
R.check(
    "R11-D12-no-indoor-learners row 11: at rooms partial no room lead promise is filed; an "
    "indoor install, a no-list install and a whole list file every bucket; the tank's lead "
    "record and the replay's promise are identical on every row",
    {k: v[0] for k, v in _nl_files.items()} == {
        "1 indoor, no list": 5, "3 no indoor, no list": 5, "6 20 rooms whole": 5,
        "7 11 of 20 (quorum)": 0, "9 whole now, partial at baseline": 0}
    and len(_nl_tank) == 5 and len(_nl_promise) == 1
    and all(v[1] == _nl_tank and v[2] == _nl_promise for v in _nl_files.values()),
    str({k: (v[0], len(v[1]), v[2]) for k, v in _nl_files.items()}),
)


# Row 12 (R1): the drift watch. A model 0.6 K warm against a whole list for six
# days alarms and justifies the rollback. One partial heartbeat (the first,
# before any sample, which takes the weekly snapshot) still alarms. The snapshot
# is then tagged unhealthy, which best_restore skips, and no rollback is
# justified (fixer note 2: indoor parity). The indoor install is
# the null control; no list and no indoor is today's: no sample, no alarm.
def _nl_drift(opening, now, partial_first=False, **kw):
    c = _nl_coord(opening, now, **kw)
    c._snapshots_loaded = True
    alarm_day = None
    for d in range(6):
        for k in range(12):
            at = _NL_T1 + timedelta(days=d, hours=2 * k)
            c._pending_prediction = {"when": at - timedelta(minutes=30), "predicted_temp": 21.5, "power": 2.0}
            _nl_dt.freeze(at)
            try:
                if partial_first and d == 0 and k == 0:
                    _nl_rooms.record(c, _NL_20_11)
                if k in (0, 11):  # two heartbeats a day: the day's health is worst-of-day
                    _nl_aio.run(c._async_watch_learning_drift())
                    _nl_rooms.record(c, now or ())
                c._record_accuracy()
            finally:
                _nl_dt.freeze(None)
        if alarm_day is None and c._snapshot_ring.alarmed:
            alarm_day = d + 1
    ring = c._snapshot_ring
    bias = c._accuracy.temperature_bias()
    return (None if bias is None else round(bias, 6), alarm_day, ring.auto_rollback_justified,
            [(snap["healthy"], snap["unhealthy_input"]) for snap in ring.snapshots])


_nl_drifts = {
    "indoor (null control)": _nl_drift(None, None, indoor=True),
    "no indoor, no list (today)": _nl_drift(None, None),
    "20 rooms whole": _nl_drift(_NL_20, _NL_20),
    "20 rooms, one partial heartbeat": _nl_drift(_NL_20, _NL_20, partial_first=True),
}
R.check(
    "R11-D12-no-indoor-learners row 12: the drift watch alarms on day "
    f"{_NL_TRIP} on a whole list as on an indoor sensor, rollback justified, snapshot healthy; "
    "a partial heartbeat alarms with the snapshot tagged rooms_partial and no rollback; no "
    "list and no indoor never alarms",
    _nl_drifts == {
        "indoor (null control)": (0.6, _NL_TRIP, True, [(True, None)]),
        "no indoor, no list (today)": (None, None, False, [(True, None)]),
        "20 rooms whole": (0.6, _NL_TRIP, True, [(True, None)]),
        "20 rooms, one partial heartbeat": (0.6, _NL_TRIP, False, [(False, _NL_PARTIAL)]),
    },
    str(_nl_drifts),
)


sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
