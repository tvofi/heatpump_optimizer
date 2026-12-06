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

# ---------------------------------------------------------------------------
# R11 D12 P2-G4: each drawn zone's emitter is published, so the card types the
# box from the answer the model derives its slab store from rather than from
# the box's position. The single-zone house is modelled from the lower answer
# (`presets.derive`'s loop emitter), so the house's emitter is that answer,
# pinned here against the model's own slab mass. An answer not given, or not
# one of `presets.EMITTERS`, is None. With no answer at all the field is
# absent. That is the null control: an install that never answered describes
# itself, and so renders its goldens, as before, and the card draws the
# positional picture.
# ---------------------------------------------------------------------------
R.section("R11 D12 P2-G4: the setup description publishes each zone's emitter")

from heatpump_optimizer import const as _ze_const  # noqa: E402
from heatpump_optimizer import presets as _ze_presets  # noqa: E402
from heatpump_optimizer import topology as _ze_topo  # noqa: E402


def _ze(two_zone, **answers):
    cfg = {"two_zone_mode": "on" if two_zone else "off"}
    for k, v in answers.items():
        cfg[{"upper": _ze_const.CONF_UPPER_EMITTER, "lower": _ze_const.CONF_LOWER_EMITTER}[k]] = v
    return _ze_topo.describe_setup(cfg).get("zone_emitters")


_ze_rows = {
    (two, up, lo): _ze(two, **{k: v for k, v in (("upper", up), ("lower", lo)) if v is not None})
    for two in (False, True)
    for up in (*_ze_presets.EMITTERS, None, "steam")
    for lo in (*_ze_presets.EMITTERS, None, "steam")
}


def _ze_want(two, up, lo):
    def ok(a):
        return a if a in _ze_presets.EMITTERS else None
    want = {"upper_zone": ok(up), "lower_zone": ok(lo)} if two else {"upper_zone": ok(lo), "lower_zone": None}
    return want if any(want.values()) else None


R.check(
    f"zone emitters: every row of the matrix publishes each drawn zone's answer ({len(_ze_rows)} rows)",
    len(_ze_rows) == 32 and all(v == _ze_want(*k) for k, v in _ze_rows.items()),
    str([(k, v) for k, v in _ze_rows.items() if v != _ze_want(*k)][:4]),
)


def _ze_slab(up, lo):
    return _ze_presets.derive(_ze_presets.BuildingPreset(upper_emitter=up, lower_emitter=lo).validate())[
        "slab_thermal_mass"]


R.check(
    "zone emitters: the single-zone house is drawn from the answer the model reads "
    "(the slab follows the lower answer, never the upper)",
    _ze(False, upper="floor", lower="radiators")["upper_zone"] == "radiators"
    and _ze_slab("floor", "radiators") == _ze_slab("radiators", "radiators")
    and _ze_slab("floor", "radiators") != _ze_slab("floor", "floor"),
    f"{_ze(False, upper='floor', lower='radiators')} "
    f"{_ze_slab('floor', 'radiators')} {_ze_slab('radiators', 'radiators')} {_ze_slab('floor', 'floor')}",
)


# The floor-loop return probe is drawn in the lower-zone box and sits on that
# zone's emitter loop, so its label names the lower answer. A radiator lower
# floor's probe is a radiator-loop return, never a "floor loop" inside a box
# titled "Lower floor (radiators)". Null control: floor, not given or invalid
# keep the label every install had; one zone draws no such slot.
def _ze_loop_labels(two, up, lo, language):
    cfg = {"two_zone_mode": "on" if two else "off"}
    if up is not None:
        cfg[_ze_const.CONF_UPPER_EMITTER] = up
    if lo is not None:
        cfg[_ze_const.CONF_LOWER_EMITTER] = lo
    return [s["label"] for s in _ze_topo.describe_setup(cfg, language)["slots"]
            if s["key"] == _ze_const.CONF_FLOOR_RETURN_TEMP_ENTITY]


_ze_loop_want = {
    "en": ("Floor loop return", "Radiator loop return"),
    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
}
_ze_loop_rows = {
    (two, up, lo, lang): _ze_loop_labels(two, up, lo, lang)
    for (two, up, lo) in _ze_rows for lang in _ze_loop_want
}


def _ze_loop_expect(two, up, lo, lang):
    return [_ze_loop_want[lang][lo == "radiators"]] if two else []


R.check(
    f"zone emitters: the floor-loop return slot is named by the lower answer ({len(_ze_loop_rows)} rows)",
    len(_ze_loop_rows) == 96
    and all(v == _ze_loop_expect(*k) for k, v in _ze_loop_rows.items()),
    str([(k, v) for k, v in _ze_loop_rows.items() if v != _ze_loop_expect(*k)][:4]),
)


sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
