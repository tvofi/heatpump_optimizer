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

The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
Markus8510): a priced second heat source lifting the valve's flow in series,
through thermal_model's step, trajectories and batch.
"""
from __future__ import annotations

import ast
import asyncio
import io
import sys
import tokenize
from dataclasses import astuple, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np

from harness import FakeEntry, FakeHass, FakeState, Results, minutes_ago

from heatpump_optimizer import const as _tr_const
from heatpump_optimizer import config_flow as _tr_cf
from heatpump_optimizer import cop_law as _cm_law
from heatpump_optimizer import entry_config as _tr_ec
from heatpump_optimizer import dhw_planner as _tr_dp
from heatpump_optimizer import mixing_valve as _tr_mv
from heatpump_optimizer import optimizer as _tr_opt
from heatpump_optimizer import sysid as _tr_sysid
from heatpump_optimizer import thermal_model as _tr_tm
from heatpump_optimizer import valve_store as _tr_vs
from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
from heatpump_optimizer import sensor as _cm_sensor
from heatpump_optimizer import flow_meter as _in
from heatpump_optimizer import heat_energy
from heatpump_optimizer import accuracy as _in_acc
from plants import _IN_NOW, _InNs, _InReader, _in_const, _in_cop, _in_cop_end, _in_flat, _in_n2_null
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.coordinator import _publish_params as _cm_publish, _watch_lift as _cm_watch_lift
from heatpump_optimizer.drift import Cusum
from homeassistant.helpers import storage as _cm_storage
from homeassistant.util import dt as _tr_dt
from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState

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


from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

# R11-OUTSIDE-HYBRID-SOURCE part 1 (#4001, Markus8510): a priced second source in
# series on the valve's flow. The store gives its share of each emitter
# circuit's heat, (min(tank, lift) - return) / (lift - return), the source the
# rest. The expected figures below come from the water-side balance written
# out here (mass flow from the design point), never from the kernel's own
# expression.
import math as _hy_math  # noqa: E402
from dataclasses import replace as _hy_replace  # noqa: E402

from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries as _hy_WS  # noqa: E402


def _hy_water_side(flow, zone, tank, spread_k, design_dt_k, q_kw, hold=None):
    """(return degC, store kW, source kW) from the circulating water: its
    capacity rate is the emitters' design output over the design spread."""
    w_kw_per_k = q_kw / (flow - zone) * design_dt_k / spread_k
    ret = flow - q_kw / w_kw_per_k
    lift = flow if hold is None else max(flow, hold)
    leaves_store = min(tank, lift)
    store = w_kw_per_k * (leaves_store - ret) * (flow - ret) / (lift - ret)
    return ret, store, q_kw - store


def _hy_lift(flow, zone, tank, spread_k, design_dt_k, q_kw, cap=_hy_math.inf, hold=None):
    (st,), (src,) = _hy_vs.series_lift(
        [(q_kw, zone)], flow, tank, lambda d: d,
        _hy_vs.SourceStep(cap, hold, spread_k), design_dt_k)
    return float(st), float(src)


_hy_rows = {
    "11K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 11.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0)),
    "15K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 15.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0)),
}
R.check(
    "hybrid source: curve 35, spread 5 K, slab 24, tank 30 at a design flow-to-zone of 11 K "
    "returns at 30, so the store gives nothing and the source the whole delivery; at 15 K the "
    "return is 31.33, the store's share near -0.36 (the source warms it) and the source's "
    "near 1.36 of the delivery, each as the water-side balance gives it",
    abs(_hy_rows["11K"][0][0] - 30.0) < 1e-9
    and abs(_hy_rows["11K"][1][0]) < 1e-9 and abs(_hy_rows["11K"][1][1] - 2.0) < 1e-9
    and abs(_hy_rows["15K"][0][0] - 31.0 - 1.0 / 3.0) < 1e-9
    and abs(_hy_rows["15K"][1][0] / 2.0 + 4.0 / 11.0) < 1e-9
    and abs(_hy_rows["15K"][1][1] / 2.0 - 15.0 / 11.0) < 1e-9
    and all(abs(_hy_rows[k][1][0] - _hy_rows[k][0][1]) < 1e-9 for k in _hy_rows),
    str(_hy_rows),
)
_hy_hold = (_hy_water_side(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0),
            _hy_lift(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0))
_hy_top = [_hy_lift(35.0, 24.0, t, 5.0, 15.0, 2.0, hold=h) for t, h in ((35.0, None), (60.0, None), (50.0, 50.0))]
_hy_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0, cap=0.5)
R.check(
    "hybrid source: a source holding its section at 50 lowers the store's share at a 40 tank as "
    "the water side has it; a tank at or above the lift-to temperature books no source heat; a "
    "0.5 kW capacity clips the source and the emitters get less",
    abs(_hy_hold[1][0] - _hy_hold[0][1]) < 1e-9 and 0.0 < _hy_hold[1][0] < 2.0
    and all(src == 0.0 and st == 2.0 for st, src in _hy_top)
    and _hy_cap == (0.0, 0.5),
    f"hold {_hy_hold}; at the lift {_hy_top}; capped {_hy_cap}",
)

# A tank under the return with a 1 kW source: the store would take 2.909 kW
# and the source give 4.909. Clipped to 1 kW, the emitters would go negative.
# So they get nothing, and the store takes the source's 1 kW. A tank above the
# lift draws 2 kW from the store, which a 0.5 kW energy bound scales down.
_hy_floor = _hy_lift(35.0, 24.0, 26.0, 5.0, 15.0, 2.0, cap=1.0)
(_hy_bst,), (_hy_bsrc,) = _hy_vs.series_lift(
    [(2.0, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.5),
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
R.check(
    "hybrid source: a capacity clip never sends the emitters below zero (the store then takes "
    "only the source's heat), and the tank's energy bound caps the store's draw",
    _hy_floor == (-1.0, 1.0) and (float(_hy_bst), float(_hy_bsrc)) == (0.5, 0.0),
    f"floor {_hy_floor}; bound {float(_hy_bst)}, {float(_hy_bsrc)}",
)


def _hy_params(two_zone, design_dt=15.0, litres=750.0):
    p = ThermalParameters()
    p.mixing_valve_mode = _mv.MODE_MANUAL
    p.mixing_valve_target = 21.0
    p.buffer_tank_volume = litres
    p.emitter_design_delta_t = design_dt
    p.two_zone_enabled = two_zone
    return p


def _hy_run(two_zone, cap, tank=30.0, n=24, power=1.5, litres=750.0):
    m = ThermalModel(_hy_params(two_zone, litres=litres))
    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                      lower_floor_temperature=20.0, buffer_tank_temperature=tank,
                      outdoor_temperature=-5.0)
    src = None if cap is None else _hy_vs.SecondSource(
        capacity_kw=np.full(n, cap), design_spread_k=5.0)
    w = _hy_WS(outdoor_temps=np.full(n, -5.0), second_source=src)
    sc = m.simulate_trajectory(st, np.full(n, power), w)
    ba = m.simulate_trajectory_batch(st, np.full((2, n), power), w)
    return sc, ba


_hy_res = {}
for _hy_tz in (False, True):
    _hy_off, _hy_offb = _hy_run(_hy_tz, None)
    _hy_zero, _hy_zerob = _hy_run(_hy_tz, 0.0)
    _hy_on, _hy_onb = _hy_run(_hy_tz, _hy_math.inf)
    _hy_capd, _ = _hy_run(_hy_tz, 0.3)
    _hy_hot, _ = _hy_run(_hy_tz, _hy_math.inf, tank=58.0, n=1, power=0.0)
    # 35 L subdivides each step eightfold: the source's kW is averaged over
    # the sub-steps in the scalar step as in the batch twin.
    _hy_sub, _hy_subb = _hy_run(_hy_tz, 0.8, litres=35.0)
    _hy_res[_hy_tz] = {
        "zero is off": all(np.array_equal(a, b) for a, b in zip(_hy_off[:7], _hy_zero[:7]))
        and all(np.array_equal(_hy_offb[k], _hy_zerob[k]) for k in _hy_offb if _hy_offb[k] is not None)
        and _hy_off[7] is None and not _hy_zero[7].any(),
        "source books": float(_hy_on[7].sum()) > 1.0,
        "room warmer": float(_hy_on[0][-1]) > float(_hy_off[0][-1]),
        "batch parity": all(np.array_equal(_hy_onb[k][r], np.asarray(_hy_on[i]))
                            for r in (0, 1)
                            for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3),
                                         ("buffer", 4), ("refused", 5), ("source", 7))),
        "sub-step parity": all(np.array_equal(_hy_subb[k][1], np.asarray(_hy_sub[i]))
                               for k, i in (("room", 0), ("buffer", 4), ("source", 7)))
        and float(_hy_sub[7].sum()) > 0.0,
        "cap clips": float(_hy_capd[7].max()) <= 0.3 + 1e-12 and float(_hy_capd[0][-1]) < float(_hy_on[0][-1]),
        "tank at lift": float(_hy_hot[7][0]) == 0.0,
        "off parity": all(np.array_equal(_hy_offb[k][0], np.asarray(_hy_off[i]))
                          for k, i in (("room", 0), ("upper", 2), ("buffer", 4))),
    }
    # Free heat behind the valve (no wood tank): the scalar step and the batch
    # twin take it into the single tank alike.
    _hy_xm = ThermalModel(_hy_params(_hy_tz))
    _hy_xs = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
                          outdoor_temperature=-5.0)
    _hy_xw = _hy_WS(outdoor_temps=np.full(8, -5.0), external_heat_kw=np.full(8, 3.0))
    _hy_xt = _hy_xm.simulate_trajectory(_hy_xs, np.full(8, 1.5), _hy_xw)
    _hy_xb = _hy_xm.simulate_trajectory_batch(_hy_xs, np.full((1, 8), 1.5), _hy_xw)
    _hy_res[_hy_tz]["free heat parity"] = all(
        np.array_equal(_hy_xb[k][0], np.asarray(_hy_xt[i])) for k, i in (("room", 0), ("buffer", 4)))
# No valve, no store to lift past: the source is read as absent in the scalar
# walk and the batch twin, and the hot-water trajectory's space side carries
# the source as the space-only one does.
for _hy_tz in (False, True):
    _hy_np = _hy_params(_hy_tz)
    _hy_np.mixing_valve_mode = _mv.MODE_NONE
    _hy_nm = ThermalModel(_hy_np)
    _hy_ns = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
                          outdoor_temperature=-5.0)
    _hy_nw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
    _hy_nt = [_hy_nm.simulate_trajectory(_hy_ns, np.full(8, 1.5), w) for w in _hy_nw]
    _hy_nb = _hy_nm.simulate_trajectory_batch(_hy_ns, np.full((1, 8), 1.5), _hy_nw[1])
    _hy_res[f"no valve {_hy_tz}"] = {
        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_nt[0][:5], _hy_nt[1][:5])),
        "nothing booked": not _hy_nt[1][7].any() and not _hy_nb["source"].any(),
    }
    _hy_dm = ThermalModel(_hy_params(_hy_tz))
    _hy_dw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
        capacity_kw=np.full(8, 0.8), design_spread_k=5.0))
    _hy_cool = _hy_replace(_hy_ns, buffer_tank_temperature=23.0)  # under the curve: the source works
    _hy_dt = _hy_dm.simulate_trajectory_with_dhw(
        _hy_cool, np.full(8, 1.5), np.zeros(8), _hy_dw, step_hours=7.0 + 0.25 * np.arange(8))
    _hy_ds = _hy_dm.simulate_trajectory(_hy_cool, np.full(8, 1.5), _hy_dw)
    _hy_res[f"hot-water walk {_hy_tz}"] = {
        "same space": all(np.array_equal(_hy_dt[j], _hy_ds[i]) for j, i in ((0, 0), (5, 4), (7, 7)))
        and float(_hy_ds[7].sum()) > 0.0,
    }
# The layouts the mode refuses read as no source: a slab on raw tank water
# (no curve to lift to) and the wood tank's own store.
for _hy_lay, _hy_wood in (("valve_upper_direct_slab", None), ("two_tank_4way", 40.0)):
    _hy_lp = _hy_params(True)
    _hy_lp.wood_tank_configured = _hy_wood is not None
    _hy_lp.topology_layout_override = _hy_lay
    _hy_lm = ThermalModel(_hy_lp)
    _hy_ls = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
                          wood_tank_temperature=_hy_wood, outdoor_temperature=-5.0)
    _hy_lw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
    _hy_lt = [_hy_lm.simulate_trajectory(_hy_ls, np.full(8, 1.5), w) for w in _hy_lw]
    _hy_lb = _hy_lm.simulate_trajectory_batch(_hy_ls, np.full((1, 8), 1.5), _hy_lw[1])
    _hy_res[_hy_lay] = {
        "layout": _hy_lp.topology_layout == _hy_lay,
        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_lt[0][:5], _hy_lt[1][:5])),
        "nothing booked": not _hy_lt[1][7].any() and not _hy_lb["source"].any(),
    }
R.check(
    "hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for "
    "bit; an uncapped source books heat and warms the house; the batch twin matches the scalar "
    "walk to the bit, source track included; a 0.3 kW capacity clips the track and the room "
    "sags; a tank above the curve books none",
    all(all(v.values()) for v in _hy_res.values()),
    str(_hy_res),
)

# Edges of the law, each against the water side or plain arithmetic. A
# circuit half a kelvin under the curve has its return and span under 1 K. A
# zone above the curve has no delivery and a zero span. A capacity and a
# store draw sit under 1 kW.
_hy_thin = (_hy_water_side(35.0, 34.5, 30.0, 5.0, 15.0, 0.5), _hy_lift(35.0, 34.5, 30.0, 5.0, 15.0, 0.5))
_hy_cold = _hy_lift(35.0, 36.0, 30.0, 5.0, 15.0, 0.0)
_hy_small_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 0.8, cap=0.3)
(_hy_sb,), _ = _hy_vs.series_lift(
    [(0.8, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.4),
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
R.check(
    "hybrid source at the law's edges: a circuit half a kelvin under the curve splits as the "
    "water side has it; a zone above the curve books nothing; a 0.3 kW capacity under a 0.8 kW "
    "source clips it to 0.3; a 0.4 kW energy bound scales a 0.8 kW store draw to 0.4",
    abs(_hy_thin[1][0] - _hy_thin[0][1]) < 1e-9 and abs(_hy_thin[1][1] - _hy_thin[0][2]) < 1e-9
    and _hy_cold == (0.0, 0.0) and _hy_small_cap == (0.0, 0.3) and float(_hy_sb) == 0.4,
    f"thin {_hy_thin}; cold {_hy_cold}; capped {_hy_small_cap}; bounded {float(_hy_sb)}",
)

# Each circuit's emitter heat is its store share plus its source share
# (invariant iii), with the zones just under the curve, in both valve laws;
# a zero-capacity step source is the step without one.
_hy_p2 = _hy_params(True)
_hy_ua2 = _hy_vs.two_zone_uas(_hy_p2)
_hy_f2 = 30.0
_hy_c2 = _hy_vs.two_zone_lift(
    _hy_p2, (29.9, 29.8, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_p1 = _hy_params(False)
_hy_fl1 = _hy_vs.valve_flow_set(_hy_p1, None, -5.0, _hy_p1.heat_loss_coefficient, _hy_vs.valve_ua(_hy_p1))
_hy_c1 = _hy_vs.single_valve_rates(
    _hy_p1, 26.0, _hy_fl1 - 0.1, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25,
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_z1 = [_hy_vs.single_valve_rates(
    _hy_p1, 26.0, 22.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25, src)
    for src in (None, _hy_vs.SourceStep(0.0, None, 5.0))]
R.check(
    "hybrid source: each circuit's emitter heat is its store plus its source share, a tenth of "
    "a kelvin under the curve too, in the two-zone and single-zone laws; a zero-capacity step "
    "source is the step without one",
    abs(float(_hy_c2[0] + _hy_c2[2]) - _hy_ua2[0] * (_hy_f2 - 29.9)) < 1e-12
    and abs(float(_hy_c2[1] + _hy_c2[3]) - _hy_ua2[1] * (_hy_f2 - 29.8)) < 1e-12
    and abs(float(_hy_c1[0]) - _hy_vs.valve_ua(_hy_p1) * 0.1) < 1e-9
    and all(float(a) == float(b) for a, b in zip(*_hy_z1)),
    f"two-zone {[float(x) for x in _hy_c2]}; single {float(_hy_c1[0])}; zero cap {_hy_z1}",
)

# A hold under the curve lifts to the curve, the larger of the two. A zone
# above the curve draws nothing from either side, in both valve laws. A small
# tank's energy bound is taken above the coldest zone the circuits feed. A
# wood reading on a single-tank valve is no second store.
_hy_low_hold = (_hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0, hold=30.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0))
_hy_hot2 = _hy_vs.two_zone_lift(
    _hy_p2, (31.0, 29.8, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_hot1 = _hy_vs.single_valve_rates(
    _hy_p1, 26.0, _hy_fl1 + 1.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25,
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_hold_src = _hy_vs.SourceStep(_hy_math.inf, 40.0, 5.0)
_hy_hot2h = _hy_vs.two_zone_lift(_hy_p2, (31.0, 31.0, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_hold_src)
_hy_hot1h = _hy_vs.single_valve_rates(
    _hy_p1, 26.0, _hy_fl1 + 1.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25, _hy_hold_src)
_hy_tiny = _hy_params(True, litres=2.0)
_hy_tb = _hy_vs.two_zone_lift(
    _hy_tiny, (25.0, 20.0, 40.0), 30.0, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_tb_want = _hy_vs.buffer_capacity(_hy_tiny) * (40.0 - 20.0) / 0.25
_hy_wood_st = ThermalState(buffer_tank_temperature=40.0, wood_tank_temperature=60.0)
_hy_wood_p = _hy_params(True)
_hy_wood_p.wood_tank_configured = True
_hy_wood_p.topology_layout_override = "two_tank_4way"
R.check(
    "hybrid source: a hold under the curve lifts to the curve; a zone above the curve gets "
    "nothing from the store or the source in either valve law; a 2 l tank's draw is bounded "
    "above the colder zone (20 C, not 25 C); a wood reading behind a single-tank valve is no "
    "second store, behind the two-tank layout it is",
    _hy_low_hold[0] == _hy_low_hold[1]
    and float(_hy_hot2[0]) == 0.0 and float(_hy_hot2[2]) == 0.0
    and float(_hy_hot1[0]) == 0.0 and float(_hy_hot1[3]) == 0.0
    and all(float(x) == 0.0 for x in _hy_hot2h) and float(_hy_hot1h[0]) == 0.0
    and float(_hy_hot1h[3]) == 0.0
    and abs(float(_hy_tb[0] + _hy_tb[1]) - _hy_tb_want) < 1e-12 and float(_hy_tb[2] + _hy_tb[3]) == 0.0
    and _hy_vs.two_tank_active(_hy_params(True), _hy_wood_st) is False
    and _hy_vs.two_tank_active(_hy_wood_p, _hy_wood_st) is True,
    f"hold {_hy_low_hold}; zone above {[float(x) for x in _hy_hot2]} / {float(_hy_hot1[0])}; "
    f"bounded {float(_hy_tb[0] + _hy_tb[1])} want {_hy_tb_want}",
)

# The single-zone step's balance: emitter heat is the store's share plus the
# source's (invariant iii), and the tank pays only its share.
_hy_p = _hy_params(False)
_hy_flow = _hy_vs.valve_flow_set(_hy_p, None, -5.0, _hy_p.heat_loss_coefficient, _hy_vs.valve_ua(_hy_p))
_hy_ret = _hy_water_side(_hy_flow, 22.0, 30.0, 5.0, 15.0, 1.0)[0]
_hy_q, _hy_dT, _, _hy_src = _hy_vs.single_valve_rates(
    _hy_p, _hy_ret, 22.0, 3.0, -5.0, _hy_p.heat_loss_coefficient, None, 0.25,
    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
_hy_loss = _hy_p.buffer_tank_heat_loss_coefficient * (_hy_ret - 20.0)
_hy_emit = _hy_vs.valve_ua(_hy_p) * (_hy_flow - 22.0)
R.check(
    "hybrid source, single-zone step: with the tank at the return the slab gets the whole curve "
    "delivery from the source and the tank keeps the pump's heat less its loss",
    abs(float(_hy_q) - _hy_emit) < 1e-9 and abs(float(_hy_src) - _hy_emit) < 1e-9
    and abs(float(_hy_dT) * _hy_vs.buffer_capacity(_hy_p) - (3.0 - _hy_loss)) < 1e-9,
    f"emitters {float(_hy_q):.6f} want {_hy_emit:.6f}, source {float(_hy_src):.6f}, "
    f"tank {float(_hy_dT) * _hy_vs.buffer_capacity(_hy_p):.6f} want {3.0 - _hy_loss:.6f}",
)

# D12 rows the kernel's source argument reaches beyond the arms above (owner
# order 2026-12-04/05; the matrix is the PR body's). Each row runs the source
# on, single- and two-zone, at one step (750 l) and at two sub-steps (100 l),
# against its null: the row's own feature off reads as the feature absent.
# Combi store: the hot-water side's net flux rides into the space step as
# buffer_exo_kw beside the source. The walk, the space trajectory fed the
# walk's own flux series and the batch twin agree to the bit, source track
# included, and the warmer store takes over source heat. Free heat: the same
# with external_heat_kw. Separate tank: a hot-water charge leaves the space
# side and its source track as the space-only walk has them.
from heatpump_optimizer.thermal_model import combi_dhw_net_series as _hy_combi_net  # noqa: E402

_hy_d12 = {}
_hy_hrs = 7.0 + 0.25 * np.arange(8)
for _hy_tz in (False, True):
    for _hy_l in (750.0, 100.0):
        _hy_cp = _hy_params(_hy_tz, litres=_hy_l)
        _hy_cp.dhw_enabled = True
        _hy_cp.dhw_combi_tank_enabled = True
        _hy_cm = ThermalModel(_hy_cp)
        _hy_cs = ThermalState(room_temperature=20.0, slab_temperature=22.0,
                              upper_floor_temperature=20.0, lower_floor_temperature=20.0,
                              buffer_tank_temperature=23.0, dhw_temperature=23.0,
                              outdoor_temperature=-5.0)
        _hy_cw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
            capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))
        _hy_ct = _hy_cm.simulate_trajectory_with_dhw(
            _hy_cs, np.full(8, 1.5), np.full(8, 1.0), _hy_cw, step_hours=_hy_hrs)
        _hy_cx = _hy_combi_net(_hy_cm, _hy_ct[5], np.full(8, 1.0),
                               _hy_cm.dhw_draw_rates(_hy_hrs % 24.0), np.full(8, -5.0))
        _hy_ce = _hy_replace(_hy_cw, buffer_exo_kw=_hy_cx)
        _hy_csc = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_ce)
        _hy_cb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_ce)
        _hy_c0 = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_cw)
        _hy_cz = _hy_cm.simulate_trajectory(
            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, buffer_exo_kw=np.zeros(8)))
        _hy_fw = _hy_replace(_hy_cw, external_heat_kw=np.full(8, 3.0))
        _hy_ft = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_fw)
        _hy_fb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_fw)
        _hy_fz = _hy_cm.simulate_trajectory(
            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, external_heat_kw=np.zeros(8)))
        _hy_d12[f"tz {_hy_tz} {_hy_l:g} l"] = {
            "combi active": _hy_cp.combi_tank_active
            and _hy_cm._substeps_and_loss(0.0, 0.0, 0.25)[0] == (1 if _hy_l == 750.0 else 2),
            "combi walk is the space step fed its flux": all(
                np.array_equal(_hy_ct[j], _hy_csc[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7))),
            "combi batch twin": all(np.array_equal(_hy_cb[k][0], np.asarray(_hy_ct[j]))
                                    for k, j in (("room", 0), ("buffer", 5), ("source", 7))),
            "combi flux takes source heat": float(_hy_cx.min()) > 0.0
            and float(_hy_ct[7].sum()) < float(_hy_c0[7].sum()),
            "combi null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_cz[:6]))
            and np.array_equal(_hy_c0[7], _hy_cz[7]),
            "free heat batch twin": all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
                                        for k, i in (("room", 0), ("slab", 1), ("buffer", 4), ("source", 7))),
            "free heat takes source heat": float(_hy_ft[7].sum()) < float(_hy_c0[7].sum()),
            "free heat null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_fz[:6]))
            and np.array_equal(_hy_c0[7], _hy_fz[7]),
        }
    _hy_sp = _hy_params(_hy_tz)
    _hy_sp.dhw_enabled = True
    _hy_sm = ThermalModel(_hy_sp)
    _hy_ss = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
                          dhw_temperature=40.0, outdoor_temperature=-5.0)
    _hy_sw = [_hy_sm.simulate_trajectory_with_dhw(
        _hy_ss, np.full(8, 1.5), np.full(8, d), _hy_cw, step_hours=_hy_hrs) for d in (0.0, 1.0)]
    _hy_so = _hy_sm.simulate_trajectory(_hy_ss, np.full(8, 1.5), _hy_cw)
    _hy_d12[f"tz {_hy_tz} separate tank"] = {
        "space side as the space-only walk": all(
            np.array_equal(_hy_sw[1][j], _hy_so[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7)))
        and float(_hy_so[7].sum()) > 0.0,
        "the charge is live": float(_hy_sw[1][4][-1]) > float(_hy_sw[0][4][-1]),
    }
# A wood probe on a single-zone valve: the layout stays single_tank_valve, so
# the probe's reading is no second store and the source lifts as without one;
# the null is the same with the source off.
_hy_wd = {}
for _hy_on in (False, True):
    _hy_ww = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
        capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0) if _hy_on else None)
    _hy_wr = []
    for _hy_cfg, _hy_wt in ((False, None), (True, None), (True, 60.0)):
        _hy_wp = _hy_params(False)
        _hy_wp.wood_tank_configured = _hy_cfg
        _hy_wr.append((_hy_wp.topology_layout, ThermalModel(_hy_wp).simulate_trajectory(
            ThermalState(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=23.0,
                         wood_tank_temperature=_hy_wt, outdoor_temperature=-5.0),
            np.full(8, 1.5), _hy_ww)))
    _hy_wd[_hy_on] = {
        "layout": all(lay == "single_tank_valve" for lay, _ in _hy_wr),
        "as without a probe": all(
            all(np.array_equal(a, b) for a, b in zip(_hy_wr[0][1][:6], r[1][:6]))
            and ((r[1][7] is None) if not _hy_on else np.array_equal(_hy_wr[0][1][7], r[1][7]))
            for r in _hy_wr[1:]),
        "source books": (not _hy_on) or float(_hy_wr[2][1][7].sum()) > 1.0,
    }
R.check(
    "hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the "
    "scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, "
    "and takes over source heat; free heat with the source alike; a separate tank's charge leaves "
    "the space side as the space-only walk; a wood probe on a single-zone valve is no second store "
    "and the source lifts as without one; each feature at zero reads as absent",
    all(all(v.values()) for v in _hy_d12.values()) and all(all(v.values()) for v in _hy_wd.values()),
    f"{_hy_d12} {_hy_wd}",
)

# The batch twin's store law at its floor: `_valve_two_zone_batch`, lifted
# out of `simulate_trajectory_batch` by this part. A store a tenth of a
# millikelvin above the coldest zone, the pump off, has less to give than its
# own loss, so the scalar step zeroes the emitters. The batch twin must too,
# to the bit, not keep the trickle the warm sliver would draw.
_hy_fp = _hy_params(True)
_hy_fm = ThermalModel(_hy_fp)
_hy_fs = ThermalState(room_temperature=25.0, slab_temperature=26.0, upper_floor_temperature=25.0,
                      lower_floor_temperature=25.0, buffer_tank_temperature=25.0001,
                      outdoor_temperature=-5.0)
_hy_fw = _hy_WS(outdoor_temps=np.full(4, -5.0))
_hy_ft = _hy_fm.simulate_trajectory(_hy_fs, np.zeros(4), _hy_fw)
_hy_fb = _hy_fm.simulate_trajectory_batch(_hy_fs, np.zeros((1, 4)), _hy_fw)
R.check(
    "two-zone valve batch twin at the store's floor: a store just above the coldest zone with the "
    "pump off gives the emitters nothing, bit for bit as the scalar step",
    all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
        for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3), ("buffer", 4))),
    f"upper scalar {np.asarray(_hy_ft[2]).tolist()} batch {_hy_fb['upper'][0].tolist()}",
)

R.section("the CUSUM latch edges and its starvation release (R11-MUTPIN-drift)")

_CU_T = datetime(2026, 1, 15, 7, 0, tzinfo=UTC)
# Both latch edges are inclusive. Dyadic inputs make each total exact:
# 1.75 - 0.25 lands ON the 1.5 trip line, then 1.5 - 0.875 - 0.25 lands ON
# the default release line 1.5 / 4 = 0.375.
_cu_edge = Cusum(threshold=1.5, drift=0.25, side=-1)
_cu_trip = _cu_edge.update(_CU_T, -1.75)
R.check("a statistic landing exactly on the threshold trips the detector",
        _cu_trip and _cu_edge.tripped and _cu_edge.stat == 1.5,
        f"stat {_cu_edge.stat!r}; the trip line is `stat >= threshold`")
_cu_rel = _cu_edge.update(_CU_T + timedelta(minutes=30), 0.875)
R.check("a statistic decaying exactly onto the release level releases it",
        _cu_rel and not _cu_edge.tripped and _cu_edge.stat == 0.375,
        f"stat {_cu_edge.stat!r}; the release line is `stat <= threshold / 4`")

_cu_quiet = Cusum(threshold=1.2, drift=0.08, side=-1)
_cu_quiet.update(_CU_T, -0.4)
_cu_quiet_evidence = list(_cu_quiet.evidence)
R.check("an untripped detector is never 'released as stale', however long unfed",
        not _cu_quiet.release_if_starved(_CU_T + timedelta(hours=10), 6.0)
        and not _cu_quiet.tripped and _cu_quiet.stat > 0.0
        and _cu_quiet.evidence == _cu_quiet_evidence,
        "starvation releases a latch; a quiet detector keeps its statistic")

_cu_blind = Cusum(threshold=1.2, drift=0.08, side=-1)
_cu_blind.load({"stat": 2.0, "tripped": True})  # a pre-cap payload, no last_fed
R.check("an unknown feed history is never released on first sight, even at a zero-hour window",
        not _cu_blind.release_if_starved(_CU_T, 0.0)
        and _cu_blind.tripped and _cu_blind.last_fed == _CU_T,
        "the clock starts now; releasing needs an observed gap")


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


R.section("every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)")

# One option, ``tank_room_temperature``, names the air around every storage
# tank. The census drives each production reader of it at three rooms: the
# option unset, set to the 20 °C default (the null control: bitwise equal to
# unset), and an 8 °C cellar, where each reader must lose more heat. Its
# precondition is an AST enumeration of the readers, so a new one the census
# does not drive refuses here rather than reading the default silently.
_TR_ROOMS = (None, 20.0, 8.0)
_TR_PKG = Path(_cm_law.__file__).parent


def _tr_params(room, **fields):
    config = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
    return replace(_CmTP.from_config(config), **fields)


def _tr_readers():
    """``{(module, qualname)}`` of every production function reading the tank's room."""
    found = set()
    for path in sorted(_TR_PKG.glob("*.py")):
        tree = ast.parse(path.read_text())

        def walk(node, scope):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    walk(child, scope + (child.name,))
                    continue
                if isinstance(child, ast.Attribute) and child.attr in ("tank_room_temp", "ambient_c") \
                        and isinstance(child.ctx, ast.Load):
                    found.add((path.stem, ".".join(s for s in scope if not s.startswith("<"))))
                walk(child, scope)
        walk(tree, ())
    return found


def _tr_fixed_ambients():
    """``{(module, NAME): count}`` of every upper-case *AMBIENT* name a production module's code holds."""
    counts = {}
    for path in sorted(_TR_PKG.glob("*.py")):
        for tok in tokenize.generate_tokens(io.StringIO(path.read_text()).readline):
            if tok.type == tokenize.NAME and "AMBIENT" in tok.string and tok.string.isupper():
                counts[(path.stem, tok.string)] = counts.get((path.stem, tok.string), 0) + 1
    return counts


R.check("the fixed ambient names survive only as the default's definition and the two dataclass defaults",
        _tr_fixed_ambients() == {("const", "DHW_COOLING_REFERENCE_AMBIENT_TEMP"): 3,
                                 ("thermal_model", "TANK_ROOM_AMBIENT_TEMP"): 3},
        f"{_tr_fixed_ambients()}")

_tr_p = {r: _tr_params(r) for r in _TR_ROOMS}
R.check("the option reads into the parameters and the hot-water store; unset is the 20 °C reference room",
        [(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]
        == [(20.0, 20.0), (20.0, 20.0), (8.0, 8.0)]
        and _tr_const.DEFAULT_TANK_ROOM_TEMP == _tr_const.DHW_COOLING_REFERENCE_AMBIENT_TEMP,
        f"{[(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]}")

_tr_field = [f for f in _tr_cf._OPTION_FIELDS if f.key == _tr_const.CONF_TANK_ROOM_TEMP]
R.check("the options flow asks for the room once, on the heat-storage page, -10..35 °C, default the reference room",
        [(f.step, f.group, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _tr_field]
        == [("building", "plant_room", 20.0, -10, 35)], f"{_tr_field}")
R.check("a stored non-number repairs to its number, or to the reference room when it is none",
        _tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "12.5", "x": 1})
        == {_tr_const.CONF_TANK_ROOM_TEMP: 12.5}
        and _tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "cellar"})
        == {_tr_const.CONF_TANK_ROOM_TEMP: 20.0},
        f"{_tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: '12.5'})}")
_TR_W = 8
_tr_weather = _tr_tm.WeatherSeries(outdoor_temps=np.full(_TR_W, -5.0), wind_speeds=np.zeros(_TR_W),
                                   precipitation=np.zeros(_TR_W), solar_radiation=np.zeros(_TR_W),
                                   humidity=np.full(_TR_W, 80.0), external_heat_kw=np.zeros(_TR_W))
_TR_PLANTS = {
    # The D12 axes this change reaches: zones x valve x wood x hot water x combi.
    "one zone, no valve": {},
    "one zone, valve": {"mixing_valve_mode": _tr_mv.MODE_MANUAL, "buffer_tank_volume": 300.0},
    "two zones, no valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0},
    "two zones, valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
                         "mixing_valve_mode": _tr_mv.MODE_MANUAL},
    "two zones, valve, wood tank": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
                                    "mixing_valve_mode": _tr_mv.MODE_MANUAL, "wood_tank_configured": True,
                                    "wood_tank_volume": 1000.0},
    "two zones, valve, combi": {"two_zone_enabled": True, "buffer_tank_volume": 300.0, "dhw_enabled": True,
                                "mixing_valve_mode": _tr_mv.MODE_MANUAL, "dhw_combi_tank_enabled": True},
}

_tr_combi_flags = (_tr_p[8.0].dhw_store.combi, _tr_params(8.0, **_TR_PLANTS["two zones, valve, combi"]).dhw_store.combi)
R.check("the room rides the store without moving its combi flag (separate tank: no; combi: yes)",
        _tr_combi_flags == (False, True), f"{_tr_combi_flags}")


def _tr_state(wood):
    return ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-5.0,
                        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                        buffer_tank_temperature=50.0, dhw_temperature=55.0,
                        wood_tank_temperature=70.0 if wood else None)


def _tr_walk(room, plant):
    """(scalar trajectory, batch row, hot-water trajectory) of one plant at one room, pump off."""
    fields = _TR_PLANTS[plant]
    model = _CmTM(_tr_params(room, **fields))
    state = _tr_state(fields.get("wood_tank_configured", False))
    hours = np.arange(_TR_W) * 0.25
    scalar = model.simulate_trajectory(state, np.zeros(_TR_W), _tr_weather, step_hours=hours)
    batch = model.simulate_trajectory_batch(state, np.zeros((1, _TR_W)), _tr_weather, step_hours=hours)
    dhw = model.simulate_trajectory_with_dhw(state, np.zeros(_TR_W), np.zeros(_TR_W), _tr_weather,
                                             step_hours=hours, dhw_draw_rates=np.zeros(_TR_W))
    return scalar, batch, dhw


_tr_walks = {(r, k): _tr_walk(r, k) for r in _TR_ROOMS for k in _TR_PLANTS}


def _tr_same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_tr_same(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(_tr_same(x, y) for x, y in zip(a, b))
    if a is None or b is None:
        return a is b
    return np.array_equal(np.asarray(a), np.asarray(b))


_tr_null = [k for k in _TR_PLANTS if not _tr_same(_tr_walks[(None, k)], _tr_walks[(20.0, k)])]
R.check("null control: every plant's trajectories at an explicit 20 °C room equal the option unset, bit for bit",
        not _tr_null, f"{_tr_null}")
_tr_parity = [k for k in _TR_PLANTS
              if not np.array_equal(_tr_walks[(8.0, k)][0][4], _tr_walks[(8.0, k)][1]["buffer"][0])
              or (_tr_walks[(8.0, k)][0][6] is not None
                  and not np.array_equal(_tr_walks[(8.0, k)][0][6], _tr_walks[(8.0, k)][1]["wood"][0]))]
R.check("in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank, bit for bit",
        not _tr_parity, f"{_tr_parity}")
# The buffer is modelled as a store everywhere but a one-zone plant with no
# valve; the separate hot-water tank everywhere but combi, where the buffer is it.
_tr_buf_cold = {k: float(_tr_walks[(20.0, k)][0][4][-1] - _tr_walks[(8.0, k)][0][4][-1]) for k in _TR_PLANTS}
_tr_dhw_cold = {k: float(_tr_walks[(20.0, k)][2][4][-1] - _tr_walks[(8.0, k)][2][4][-1]) for k in _TR_PLANTS}
R.check("a colder room ends every modelled buffer colder; the unmodelled one-zone tank is untouched",
        all((v > 1e-6) == (k != "one zone, no valve") for k, v in _tr_buf_cold.items())
        and _tr_buf_cold["one zone, no valve"] == 0.0, f"{_tr_buf_cold}")
R.check("a colder room ends every hot-water store colder, combi's shared one included",
        all(v > 1e-6 for v in _tr_dhw_cold.values()), f"{_tr_dhw_cold}")
_tr_wood = {r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1] for r in (20.0, 8.0)}
R.check("a colder room ends the wood tank colder", _tr_wood[8.0] < _tr_wood[20.0] - 1e-6, f"{_tr_wood}")

# Decay depends on the height above the room alone: the coast from 55 to 45 °C
# in an 8 °C room is the coast from 67 to 57 °C in a 20 °C one.
_tr_coast = (_CmTM(_tr_p[8.0]).dhw_coast_hours(55.0, 45.0), _CmTM(_tr_p[None]).dhw_coast_hours(67.0, 57.0))
R.check("a tank's coast between two temperatures depends only on their height above its room",
        _tr_coast[0] == _tr_coast[1] and 0.0 < _tr_coast[0] < 168.0, f"{_tr_coast}")

# Each remaining reader, one driver each: (option unset, 20 °C, 8 °C) and the
# direction a colder room must move it.
_tr_store = _tr_p[8.0].dhw_store
_tr_combi = {r: _tr_tm.dhw_store_of(_tr_params(r, **_TR_PLANTS["two zones, valve, combi"])) for r in _TR_ROOMS}


def _tr_tm_model(room, plant="two zones, valve"):
    return _CmTM(_tr_params(room, **_TR_PLANTS[plant]))


def _tr_optimizer(room, plant="two zones, valve", **fields):
    return _tr_opt.HeatPumpOptimizer(
        _CmTM(_tr_params(room, **{**_TR_PLANTS[plant], **fields})),
        _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0,
                                   min_temp=19.0, max_temp=23.0))


def _tr_learner(room):
    learner = _TrLearner(FakeHass(), f"tr{room}", lambda: _tr_params(room, dhw_enabled=True),
                         publish=lambda *a, **k: None, frozen=lambda *a, **k: None,
                         heating_active=lambda: False, external_heat_active=lambda: False)
    asyncio.run(learner.standby.async_learn(50.0, 49.0, 2.0))
    return learner.standby.rate, learner.standby.at(50.0)


# Standing loss is a function of the tank's height above its room alone: half a
# kelvin above it, the modelled standby rate is half a kelvin's share of the
# reference difference, in either room.
_tr_half = [_TrLearner(FakeHass(), f"trh{r}", lambda r=r: _tr_params(r, dhw_enabled=True),
                       publish=lambda *a, **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False,
                       external_heat_active=lambda: False).standby.at(r + 0.5) for r in (20.0, 8.0)]
R.check("half a kelvin above its room, a tank's standby rate is the rate x 0.5 / 25 in a 20 and an 8 °C room",
        _tr_half == [_tr_params(None).dhw_cooling_rate * 0.5 / _tr_const.DHW_COOLING_REFERENCE_DELTA] * 2,
        f"{_tr_half}")
_tr_below = _TrLearner(FakeHass(), "trb8", lambda: _tr_params(8.0, dhw_enabled=True), publish=None, frozen=None,
                       heating_active=None, external_heat_active=None).standby.at(7.0)
R.check("a tank below its room is modelled with no standby cooling, never a negative one", _tr_below == 0.0,
        f"{_tr_below}")

# The learner's standby seam: a snapshot's cooling rate restores into it, and
# both draw readers take the beyond-standby share of a fall from it.
_tr_sb = _TrLearner(FakeHass(), "trsb", lambda: _tr_params(20.0, dhw_enabled=True),
                    publish=lambda *a, **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False,
                    external_heat_active=lambda: False)
_tr_sb.apply_payload({"cooling_rate": 0.9})
_tr_sb_folds = []
with mock.patch.object(_tr_sb.draw_stats, "fold", lambda now, label, kwh, **k: _tr_sb_folds.append(kwh)):
    asyncio.run(_tr_sb.async_fold_draw_stats(datetime(2026, 1, 5, 7, tzinfo=UTC), 45.0, 2.0, 1.0))
asyncio.run(_tr_sb.async_learn_usage(45.0, 1.0, 1.0, 7, False))
_tr_sb_cap = _tr_params(20.0, dhw_enabled=True).dhw_store.capacity_kwh_per_c
R.check("a snapshot's cooling rate restores into the standby model, and a draw folds the fall beyond it",
        _tr_sb.standby.rate == 0.9 and len(_tr_sb_folds) == 1
        and abs(_tr_sb_folds[0] - (2.0 - _tr_sb.standby.at(45.0)) * _tr_sb_cap) < 1e-9
        and _tr_sb.hourly_profile[7] > _tr_sb.hourly_profile[3],
        f"{_tr_sb.standby.rate} {_tr_sb_folds} {_tr_sb.hourly_profile[7]}")
_tr_sb_coord = _cm_coord(False, "trsbc")
asyncio.run(_tr_sb_coord.async_update_thermal_params({_tr_const.CONF_DHW_COOLING_RATE: 2.5}))
R.check("an explicit DHW cooling rate resets the coordinator's standby model to it",
        (_tr_sb_coord._dhw_learner.standby.rate, _tr_sb_coord._dhw_learner.standby.samples) == (2.5, 0),
        f"{_tr_sb_coord._dhw_learner.standby.rate}")


def _tr_ceiling(room):
    """The charge ceiling with no house draw (25 °C out) and a COP falling to 0 at 90 °C."""
    opt = _tr_optimizer(room, buffer_tank_volume=750.0, buffer_max_temp=90.0)
    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **k: 0.002 * (90.0 - store_temp)):
        return opt._buffer_charge_ceiling(25.0)


def _tr_planner(room, **fields):
    planner = _tr_dp.DhwPlanner(_CmTM(_tr_params(room, dhw_enabled=True, **fields)),
                                _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    return planner


def _tr_floors(room):
    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0)
    windows, _ = planner._effective_dhw_windows()
    n = 96
    return planner._dhw_window_floors(planner.model.params, windows, np.arange(n) * 0.25 % 24.0,
                                      None, 0.25, n, None)[6]


def _tr_clamp(room):
    planner = _tr_planner(room)
    n = 8
    return planner._clamp_dhw_to_capacity(np.full(n, 3.0), 59.0, np.full(n, 0.0), np.zeros(n), 0.25,
                                          np.full(n, 60.0))


def _tr_baseline(room):
    planner = _tr_planner(room)
    n = 8
    return planner._baseline_dhw_economics(np.zeros(n), n, 55.0, lambda x: float(np.sum(x)),
                                           np.zeros(n), np.zeros(n), np.zeros(n))[0]


def _tr_sweep(room):
    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                              "outdoor_temp_entity": "sensor.outdoor"},
                                        options=opts, entry_id=f"trs{room}"))
    coord._thermal_params.dhw_enabled = True
    coord._prices = [{"total": 1.0}] * 24
    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]


def _tr_buffer_learn(room):
    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
                                              "outdoor_temp_entity": "sensor.outdoor"},
                                        options=opts, entry_id=f"trb{room}"))
    rates = []
    coord._buffer_cooling_bounds = lambda: (0.0, 1e9)
    coord._apply_buffer_cooling_rate = rates.append

    async def no_save():
        return None

    coord._async_save_thermal_learning = no_save
    coord._learning_frozen = lambda *a, **k: None
    coord._current_action = {"power": 0.0}
    base = _tr_dt.now()
    coord._last_buffer_temp_sample, coord._last_buffer_sample_time = 50.0, base - timedelta(hours=1)
    coord._buffer_heating_since_sample = False
    _tr_dt.freeze(base)
    try:
        asyncio.run(coord._async_learn_buffer_cooling(48.0))
    finally:
        _tr_dt.freeze(None)
    return rates[0] if rates else float("nan")


_TR_DRIVERS = {
    # (module, reader): (driver(room), "colder must": "less" | "more" | "differ")
    ("thermal_model", "dhw_store_of"): (lambda r: _tr_tm.dhw_store_of(_tr_params(r)).ambient_c, "less"),
    ("thermal_model", "combi_space_net_kw"): (
        lambda r: _tr_tm.combi_space_net_kw(_tr_combi[r], [50.0, 50.0], [0.0], 0.25)[0], "more"),
    ("valve_store", "single_valve_rates"): (
        lambda r: _tr_vs.single_valve_rates(_tr_tm_model(r, "one zone, valve").params, 50.0, 24.0, 0.0,
                                            -5.0, 0.1, None, 0.25)[1], "less"),
    ("valve_store", "valve_charge_demand"): (
        lambda r: _tr_vs.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
        "more"),
    ("thermal_model", "_valve_two_zone_delivery"): (
        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1], "less"),
    ("thermal_model", "ThermalModel.dhw_coast_hours"): (
        lambda r: _tr_tm_model(r).dhw_coast_hours(55.0, 45.0), "less"),
    ("thermal_model", "ThermalModel.simulate_dhw_step"): (
        lambda r: _tr_tm_model(r).simulate_dhw_step(55.0, 0.0, 0.0, draw_power=0.0), "less"),
    ("thermal_model", "ThermalModel._simulate_step_two_zone"): (
        lambda r: _tr_walks[(r, "two zones, no valve")][0][4][-1], "less"),
    ("thermal_model", "ThermalModel.simulate_trajectory_batch"): (
        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["buffer"][0][-1], "less"),
    ("thermal_model", "_valve_two_zone_batch"): (
        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["wood"][0][-1], "less"),
    ("optimizer", "_thermostat_demand"): (
        lambda r: _tr_opt._thermostat_demand(_tr_tm_model(r, "two zones, no valve"), _tr_state(False), 21.0,
                                             -5.0, 0.0, 0.0, 0.0, 0.25, 1.0), "more"),
    ("optimizer", "HeatPumpOptimizer._buffer_survival"): (
        lambda r: _tr_optimizer(r, buffer_tank_volume=750.0)._buffer_survival(np.full(96, 15.0), None, 70.0),
        "less"),
    ("optimizer", "HeatPumpOptimizer._buffer_charge_ceiling.net"): (_tr_ceiling, "less"),
    ("dhw_planner", "_tank_decay"): (lambda r: _tr_dp._tank_decay(_tr_p[r].dhw_store, 0.25)[1], "less"),
    ("dhw_planner", "DhwPlanner._baseline_dhw_economics"): (lambda r: float(_tr_baseline(r)[0]), "more"),
    ("dhw_planner", "DhwPlanner._dhw_window_floors"): (lambda r: float(np.max(_tr_floors(r))), "more"),
    # Held on its ceiling, the clamp buys exactly the standing loss at 60 °C:
    # the 8 °C room's (60 - 8) over the 20 °C room's (60 - 20), at one COP.
    ("dhw_planner", "DhwPlanner._clamp_dhw_to_capacity"): (lambda r: float(_tr_clamp(r)[1]), "more"),
    ("dhw_learning", "StandbyCooling.at"): (lambda r: _tr_learner(r)[1], "more"),
    ("dhw_learning", "StandbyCooling.async_learn"): (lambda r: _tr_learner(r)[0], "less"),
    # The tank's room enters the held balance's tank row only, which fixes the
    # hold power Q -- a value _held_state discards -- so its state is inert to it.
    ("sysid", "_held_state"): (
        lambda r: astuple(_tr_sysid._held_state(_tr_tm_model(r), 21.0, -5.0))[:6], "inert"),
    ("coordinator", "HeatPumpOptimizerCoordinator._dhw_setpoint_sweep"): (lambda r: _tr_sweep(r)[-1], "more"),
    ("coordinator", "HeatPumpOptimizerCoordinator._async_learn_buffer_cooling"): (
        lambda r: _tr_buffer_learn(r), "less"),
}
# No hot-water tank: the sweep reads no room (it answers nothing). Stored or
# seeded learner state reads none either: a rate learned before the option was
# set is kept as stored, unconverted, in every room.
_tr_nodhw = []
for _tr_r in _TR_ROOMS:
    _tr_c = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                                        options={} if _tr_r is None else {_tr_const.CONF_TANK_ROOM_TEMP: _tr_r},
                                        entry_id=f"trn{_tr_r}"))
    _tr_c._prices = [{"total": 1.0}] * 24
    _tr_nodhw.append((_tr_c._dhw_setpoint_sweep(), _tr_c._buffer_cooling_rate,
                      _TrLearner(FakeHass(), f"trl{_tr_r}", lambda r=_tr_r: _tr_params(r, dhw_cooling_rate=0.7),
                                 publish=None, frozen=None, heating_active=None, external_heat_active=None).standby.rate))
R.check("no hot-water tank: no sweep in any room; the buffer and hot-water rates seed the same in every room",
        _tr_nodhw[0] == _tr_nodhw[1] == _tr_nodhw[2] and _tr_nodhw[0][0] == {} and _tr_nodhw[0][2] == 0.7,
        f"{_tr_nodhw}")
_tr_hold = (_tr_clamp(8.0)[1], _tr_clamp(None)[1])
R.check("on its ceiling the clamp buys the standing loss: 8 °C room / 20 °C room = (60 - 8) / (60 - 20)",
        abs(_tr_hold[0] / _tr_hold[1] - 52.0 / 40.0) < 1e-9, f"{_tr_hold}")


def _tr_sweep_at(room, dhw_min):
    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                                        options={_tr_const.CONF_TANK_ROOM_TEMP: room, _tr_const.CONF_DHW_MIN_TEMP: dhw_min},
                                        entry_id=f"trw{room}{dhw_min}"))
    coord._thermal_params.dhw_enabled = True
    coord._prices = [{"total": 1.0}] * 24
    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]


# The sweep's standby is taken at the band's mean, 0.5 x (setpoint + minimum),
# above the room: a 12 K colder room with a 24 K lower minimum prices the same.
_tr_sweeps = (_tr_sweep_at(8.0, 16.0), _tr_sweep_at(20.0, 40.0))
R.check("the setpoint sweep's standby depends on the band's mean height above the room alone",
        _tr_sweeps[0] == _tr_sweeps[1], f"{_tr_sweeps}")


def _tr_base_at(room, setpoint):
    planner = _tr_planner(room)
    return float(planner._baseline_dhw_economics(np.zeros(4), 4, setpoint, lambda x: float(np.sum(x)),
                                                 np.zeros(4), np.zeros(4), np.zeros(4))[0][0])


# A 30 °C setpoint (the services' minimum) in a 29.5, 30 and 35 °C room: half a
# kelvin of standby, then none, and none again -- never a gain from the room.
_tr_bases = [_tr_base_at(r, 30.0) for r in (29.5, 30.0, 35.0)]
R.check("the always-hot baseline's standby stops at the room: a setpoint at or below it loses nothing",
        _tr_bases[0] > _tr_bases[1] == _tr_bases[2], f"{_tr_bases}")


def _tr_edge_ceiling():
    """The charge ceiling in a 35 °C room, the pump's heat falling to the standing loss half a kelvin above it."""
    opt = _tr_optimizer(35.0, buffer_tank_volume=750.0, buffer_max_temp=90.0)
    p = opt.model.params
    k = p.buffer_tank_heat_loss_coefficient / (9.0 * p.max_electrical_power)
    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **kw: k * (40.0 - store_temp)):
        return opt._buffer_charge_ceiling(25.0)


R.check("in a 35 °C room the charge ceiling closes where the heat meets the loss, 35.5 °C, not at the floor",
        abs(_tr_edge_ceiling() - 35.5) < 1e-6, f"{_tr_edge_ceiling()!r}")
_tr_decay = _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25)
R.check("the planner's decay keeps less than all of a lossy store's heat per step",
        0.0 < _tr_decay[0] < 1.0, f"{_tr_decay}")


def _tr_runup(room):
    """The legionella run-up floor the step before a noon cycle needs, the tank idle and undrawn."""
    params = _tr_params(room, dhw_enabled=True)
    planner = _tr_dp.DhwPlanner(_CmTM(params), _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    horizon = SimpleNamespace(n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
    return planner._dhw_legionella_ceilings(
        horizon, params=params, draw_rates=np.zeros(96), floor_temps=np.full(96, 40.0), p_dhw_run=2.0,
        legionella_due=True, legionella_hour=12.0, legionella_step=48).runup_temps[47]


_tr_runups = (_tr_runup(None), _tr_runup(20.0), _tr_runup(8.0))
R.check("the legionella run-up must start hotter in a colder room, and reads the reference room unset",
        _tr_runups[0] == _tr_runups[1] < _tr_runups[2], f"{_tr_runups}")
_tr_ctx = _tr_dp._DhwPlanContext(prices=np.zeros(4), import_prices=np.zeros(4), outdoor_temps=np.zeros(4),
                                 humidity=None, n_steps=4, dt=0.25, store=_tr_p[8.0].dhw_store, p_dhw_max=2.0,
                                 min_run_power=0.5, max_lead_steps=4)
R.check("the planners' shared context decays its store toward the store's own room",
        _tr_ctx.tank_decay == _tr_dp._tank_decay(_tr_p[8.0].dhw_store, 0.25) != _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25),
        f"{_tr_ctx.tank_decay}")
_tr_thermo_m = _tr_tm_model(None, "two zones, no valve")
_tr_thermo = [_tr_opt._thermostat_demand(_tr_thermo_m, replace(_tr_state(False), buffer_tank_temperature=b), 21.0,
                                         -5.0, 0.0, 0.0, 0.0, 0.25, 1.0) for b in (20.0, 20.5, 19.0)]
R.check("the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing",
        _tr_thermo[0] == _tr_thermo[2]
        and abs((_tr_thermo[1] - _tr_thermo[0]) - 0.5 * _tr_thermo_m.params.buffer_tank_heat_loss_coefficient) < 1e-12,
        f"{_tr_thermo}")


def _tr_ready_at(room, dhw_min):
    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0, dhw_min_temp=dhw_min)
    windows, _ = planner._effective_dhw_windows()
    ready = planner._dhw_window_floors(planner.model.params, windows, np.arange(96) * 0.25 % 24.0,
                                       None, 0.25, 96, None)[6]
    return ready[ready > 0.0] - dhw_min


# The ready floor's standby is taken at the band's mean above the room, like the
# sweep's: a 12 K colder room with a 24 K lower minimum asks the same rise.
_tr_readies = (_tr_ready_at(8.0, 16.0), _tr_ready_at(20.0, 40.0))
R.check("the ready floor's standby depends on the band's mean height above the room alone",
        len(_tr_readies[0]) > 0 and np.allclose(_tr_readies[0], _tr_readies[1], rtol=0.0, atol=1e-9),
        f"{_tr_readies}")
_tr_unread = sorted(set(_tr_readers()) ^ set(_TR_DRIVERS))
R.check("the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)",
        not _tr_unread, f"{_tr_unread}")
_tr_got = {k: [d(r) for r in _TR_ROOMS] for k, (d, _w) in _TR_DRIVERS.items()}
_tr_bad = {}
for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
    _tr_unset, _tr_20, _tr_8 = _tr_got[_tr_k]
    _tr_moved = {"less": lambda: _tr_8 < _tr_20, "more": lambda: _tr_8 > _tr_20,
                 "inert": lambda: np.allclose(_tr_8, _tr_20, rtol=1e-12, atol=0.0)}[_tr_way]()
    if not (_tr_unset == _tr_20 and _tr_moved):
        _tr_bad[_tr_k] = _tr_got[_tr_k]
R.check("every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)",
        not _tr_bad, f"{_tr_bad}")

R.section("the diagnosis's finite, no-op and threshold guards (R11-MUTPIN-diagnosis)")

# diagnosis.attribute re-runs one interval through the thermal model, one
# realised input swapped in at a time. Three guards decide which swaps run
# and which shifts publish; each case drives one at its edge.
from heatpump_optimizer import diagnosis as _dg_mod  # noqa: E402

_dg_model = _tr_tm.ThermalModel(_tr_tm.ThermalParameters())
_dg_state = _tr_tm.ThermalState(room_temperature=20.0, slab_temperature=25.0, outdoor_temperature=0.0)
_dg_planned = {"electrical_power": 2.0, "outdoor_temp": 0.0, "wind_speed": 2.0, "solar_radiation": 0.0,
               "external_heat_kw": 0.0, "dt_hours": 1.0, "humidity": None, "hour_of_day": None}
_dg_base = _dg_mod._room_after(_dg_model, _dg_state, _dg_planned)

# An infinite realised outdoor reading drives the real model's room to +-inf:
# swapped in, it would publish an infinite contribution and an infinite
# unexplained term. The finite guard skips it, as it skips nan.
_dg_inf = [_dg_mod.attribute(_dg_model, _dg_state, _dg_planned, {"outdoor_temp": _v}, _dg_base)
           for _v in (float("inf"), float("-inf"))]
R.check(
    "an infinite realised value is skipped: no contribution, a finite unexplained term",
    all(r is not None and r["contributions"] == {} and np.isfinite(r["unexplained"]) for r in _dg_inf),
    f"{_dg_inf}",
)


class _DgEchoModel:
    """Duck model whose room after a step IS the outdoor input, counting its
    simulate_step calls: a swap's room shift equals the outdoor difference
    exactly, so both thresholds in ``attribute`` are driven at their bounds."""

    params = SimpleNamespace(two_zone_enabled=False)

    def __init__(self) -> None:
        self.calls = 0

    def simulate_step(self, *args, outdoor_temp, **kwargs):
        self.calls += 1
        return SimpleNamespace(room_temperature=outdoor_temp)


def _dg_echo(realised_outdoor):
    model = _DgEchoModel()
    report = _dg_mod.attribute(model, _dg_state, {"outdoor_temp": 0.0}, {"outdoor_temp": realised_outdoor}, 0.0)
    return model.calls, report["contributions"]


_dg_rows = {v: _dg_echo(v) for v in (0.0, 1e-9, 0.005)}
R.check(
    "a realised value equal to the planned one costs no swap simulation, and one differing by "
    "exactly the 1e-9 tolerance is swapped",
    _dg_rows[0.0] == (1, {}) and _dg_rows[1e-9][0] == 2,
    f"{_dg_rows}",
)
R.check(
    "a room shift of exactly 0.005 K (half the published 0.01 K step) is attributed, not dropped",
    _dg_rows[0.005] == (2, {"outdoor_temp": 0.005}),
    f"{_dg_rows}",
)

_in_cop_runs = {"one probe": _in_cop_end(_in_cop(_in_n2_null))}  # the one cell this span reads of the inputs seam's three


R.section("a COP sensor answers alone for COP evidence, and the COP learner can be turned off (R11-OUTSIDE-COP-SOURCE part 2, #4002)")

# R11-OUTSIDE-COP-SOURCE part 2 (outside request #4002 by Markus8510): a COP
# sensor the user chooses (``flow_meter.read_cop``) is the COP evidence alone
# where configured, read once per cycle; on a heat-counter install its readings
# fold once per span as their electric-weighted mean. The switch
# ``cop_learning_enabled`` (Markus8510's comment on #4002) stops the learner.
# Null control throughout: an install without the keys folds as before (the
# heat-metered and inference arms below, and the unchanged checks above).

from heatpump_optimizer import coordinator as _cs_cm  # noqa: E402
from heatpump_optimizer.flow_lift import FlowCurveBias as _CsBias  # noqa: E402
from heatpump_optimizer.thermal_model import InstallCapability as _CsCap, probe_install as _cs_probe  # noqa: E402

_CS_COP = _in_const.CONF_COP_ENTITY
_CS_POWER = {_in_const.CONF_POWER_ENTITY: "sensor.hp_power"}
_CS_SENSOR = {**_CS_POWER, _CS_COP: "sensor.cop"}
_CS_BOUNDS = (_cs_cm.HOUSE_LOSS_MIN_SAMPLE_HOURS, _cs_cm.HOUSE_LOSS_MAX_SAMPLE_HOURS)


class _CsReader:
    """A reader holding one COP reading and no other slot; records each key asked."""

    def __init__(self, cop):
        self.cop, self.asked = cop, []

    def read(self, key):
        self.asked.append(key)
        value = self.cop if key == _CS_COP else None
        return _InNs(ok=value is not None, value=value)


_cs_cfg = {_CS_COP: "sensor.cop"}
_cs_reads = {v: _in.read_cop(_CsReader(v), _cs_cfg) for v in (0.49, 0.5, 3.4, 10.0, 10.01)}
_cs_unset = _CsReader(3.4)
R.check(
    "read_cop takes a reading inside 0.5..10 inclusive and none just outside; an unset slot is not read",
    _cs_reads == {0.49: None, 0.5: 0.5, 3.4: 3.4, 10.0: 10.0, 10.01: None}
    and _in.read_cop(_cs_unset, {}) is None and _cs_unset.asked == []
    and _in.read_cop(_CsReader(None), _cs_cfg) is None,
    f"{_cs_reads} asked {_cs_unset.asked}",
)
_cs_real = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
_cs_dead = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW),
                                                       last_reported=minutes_ago(45, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
_cs_idle = _InReader(FakeHass({"sensor.cop": FakeState("0", last_updated=minutes_ago(1, _IN_NOW))}),
                     _cs_cfg, now=lambda: _IN_NOW)
R.check(
    "through the input reader a unitless COP state reads as itself; one re-reported and then silent "
    "past 30 min, and an idle 0, are no reading",
    _in.read_cop(_cs_real, _cs_cfg) == 3.4 and _in.read_cop(_cs_dead, _cs_cfg) is None
    and _in.read_cop(_cs_idle, _cs_cfg) is None,
    f"{_in.read_cop(_cs_real, _cs_cfg)!r} {_in.read_cop(_cs_dead, _cs_cfg)!r}",
)


def _cs_p(**cfg):
    return _cs_probe({**_CS_SENSOR, **cfg})


R.check(
    "probe_install: a COP sensor's ratio is measured unless marked an estimate, whatever the power "
    "meter's class; its hot-water flag is its own and falls back to the heat reading's",
    _cs_p().cop_measured(False) and not _cs_p().cop_measured(True)
    and not _cs_p(heat_pump_cop_source="estimate").cop_measured(False)
    and not _cs_probe({**_CS_POWER, _CS_COP: "sensor.pump_estimated_cop"}).cop_measured(False)
    and _cs_probe({"heat_pump_power_entity": "sensor.pump_estimated_power_draw", _CS_COP: "sensor.cop"}).cop_measured(False)
    and _cs_p(heat_meter_sees_dhw=True).cop_measured(True)
    and not _cs_p(heat_meter_sees_dhw=True, heat_pump_cop_sees_dhw=False).cop_measured(True)
    and _cs_p(heat_pump_cop_sees_dhw=True).cop_measured(True) and not _cs_p(heat_pump_cop_sees_dhw=True).heat_sees_dhw
    and not _cs_probe(_CS_POWER).cop_sensor and not _cs_probe({_CS_COP: ""}).cop_sensor,
)
_cs_bare = _CsCap(frozenset(), True, False)
_cs_health = _t2_coord(**_CS_SENSOR)
_cs_health._current_state.outdoor_temperature = 8.0
_cs_health._observe_cop_health(3.0, sensor=True)
R.check(
    "a capability built without the probe claims no COP sensor, no estimate and no hot-water cover; a "
    "sensor's health sample on the default curve keys the sensor's space baseline",
    (_cs_bare.cop_sensor, _cs_bare.cop_estimated, _cs_bare.cop_sees_dhw) == (False, False, False)
    and list(_cs_health._cop_baseline) == [(2, "sensor")],
    f"{_cs_bare} {dict(_cs_health._cop_baseline)}",
)
R.check(
    "the options flow refuses a COP sensor with neither a power meter nor a heat counter, judged only "
    "on a save that touches one of the three keys",
    _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {}) == {"base": "cop_entity_needs_power"}
    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, _CS_POWER) == {}
    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {"heat_pump_heat_energy_entity": "sensor.he"}) == {}
    and _in.cop_entity_needs_power({"heat_pump_cop_sees_dhw": True}, {_CS_COP: "sensor.cop"}) == {}
    and _in.cop_entity_needs_power({_in_const.CONF_POWER_ENTITY: None}, _CS_SENSOR) == {"base": "cop_entity_needs_power"},
)


def _cs_fold(ratio, heat=None, dhw=False, **cfg):
    """One interval through the fold's tail, the sensor reading ``ratio`` x the modelled COP (``None``: no reading).

    ``heat`` is a measured heat in units of the modelled COP x the 2 kW drawn.
    ``(refusal, scale before, scale after, samples, baseline, measured COP)``.
    """
    c = _t2_coord(**cfg)
    c._current_state.outdoor_temperature = 8.0
    model = c._thermal_model.compute_cop_dhw(8.0, 48.0) if dhw else c._thermal_model.compute_cop(8.0)
    before = c._cop_scale
    refusal = c._fold_cop_evidence(2.0, 2.0, None if heat is None else heat * model * 2.0, (model, dhw, 48.0 if dhw else None),
                                   observed_cop=None if ratio is None else ratio * model)
    return refusal, before, c._cop_scale, c._cop_samples, dict(c._cop_baseline), c._measured_cop.cop


_cs_up, _cs_null = _cs_fold(1.2, **_CS_SENSOR), _cs_fold(1.0, **_CS_SENSOR)
_CS_THERMAL = {**_CS_POWER, _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"}
_cs_rank = _cs_fold(1.2, heat=0.8, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
_cs_heat = _cs_fold(None, heat=0.8, **_CS_THERMAL)
R.check(
    "a sensor reading 1.2 x the modelled COP targets 1.2 x the scale, and one reading the model leaves it "
    "(null control); over a heat meter reading 0.8 x the sensor answers, while the meter alone lowers it",
    abs(_in.cop_evidence(2.5, 2.0, 2.0, None, 1.0, 1.2 * 2.5)[1] - 1.2) < 1e-12
    and _in.cop_evidence(2.5, 2.0, 2.0, 4.0, 1.0, 3.0) == (3.0, 1.0 * 3.0 / 2.5)
    and _cs_up[0] is None and _cs_up[2] > _cs_up[1] and _cs_up[3] == 1
    and _cs_null[0] is None and abs(_cs_null[2] - _cs_null[1]) < 1e-12 and _cs_null[3] == 1
    and _cs_rank[0] is None and _cs_rank[2] == _cs_up[2]
    and _cs_heat[0] is None and _cs_heat[2] < _cs_heat[1],
    f"up {_cs_up[:4]} null {_cs_null[:4]} rank {_cs_rank[:4]} heat {_cs_heat[:4]}",
)
_CS_FLOW = {**_CS_POWER, _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
            _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"}
_CS_MAP = {"heat_pump_cop_map": "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"}
_cs_flow_rank = _cs_fold(1.2, heat=0.8, **_CS_FLOW, **{_CS_COP: "sensor.cop"})
_cs_map_up, _cs_map_null = _cs_fold(1.2, **_CS_SENSOR, **_CS_MAP), _cs_fold(1.0, **_CS_SENSOR, **_CS_MAP)
R.check(
    "over flow-meter heat the sensor answers as over a thermal meter; under a performance map it trains "
    "the map's scale alike, and a reading equal to the map's COP leaves it (null)",
    _cs_flow_rank[0] is None and _cs_flow_rank[2] == _cs_up[2]
    and _cs_map_up[0] is None and _cs_map_up[2] == _cs_up[2]
    and _cs_map_null[0] is None and abs(_cs_map_null[2] - _cs_map_null[1]) < 1e-12,
    f"flow {_cs_flow_rank[:4]} map {_cs_map_up[:4]} null {_cs_map_null[:4]}",
)
# A sensor's COP carries the lift of the supply the machine ran at, as a heat
# reading's does, so the space reference is the law at that supply; without a
# reading (null) it is the plan's own price.
_cs_ref = _t2_coord(**_CS_SENSOR)
_cs_ref._current_state.outdoor_temperature = 8.0
_cs_ref._flow_bias.last_supply_c = 45.0
_cs_ref_null = _cs_ref._cop_reference_curve()[0]
_cs_ref._flow_bias.cop_reading = 3.0
_cs_ref_read = _cs_ref._cop_reference_curve()[0]
R.check(
    "a COP sensor's reading is judged at the supply it ran at, as a heat reading is; with no reading the "
    "reference is the plan's price (null)",
    _cs_ref_read == _cs_ref._thermal_model.compute_cop_dhw(8.0, 45.0) != _cs_ref_null
    and _cs_ref_null == _cs_ref._thermal_model.compute_cop(8.0)
    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, True, 45.0) == _cs_ref_read
    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, False, 45.0) == _cs_ref_null,
    f"read {_cs_ref_read!r} null {_cs_ref_null!r}",
)
_cs_dead_fold = _cs_fold(None, heat=1.1, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
_cs_infer = _cs_fold(None, **_CS_POWER)
R.check(
    "a configured sensor with no reading refuses no_cop_reading with a heat reading present, never "
    "falling back to the heat or the inference; with no sensor the inference still folds (null)",
    _cs_dead_fold[0] == "no_cop_reading" == _in_acc.COP_REFUSED_NO_COP
    and _cs_dead_fold[2] == _cs_dead_fold[1] and _cs_dead_fold[3] == 0
    and _cs_infer[0] is None and _cs_infer[3] == 1,
    f"dead {_cs_dead_fold[:4]} inference {_cs_infer[:4]}",
)
_cs_est = _cs_fold(1.2, **_CS_SENSOR, heat_pump_cop_source="estimate")
R.check(
    "an estimate-class sensor trains the scale but records no measured COP and no health-watch sample; "
    "a meter-class one records both, under the sensor's own baseline, apart from a heat meter's",
    _cs_est[0] is None and _cs_est[2] == _cs_up[2] and _cs_est[3] == 1 and _cs_est[4] == {} and _cs_est[5] is None
    and list(_cs_up[4]) == [(2, "sensor")] and _cs_up[5] is not None
    and list(_cs_fold(None, heat=1.2, **_CS_THERMAL)[4]) == [(2, False)],
    f"estimate {_cs_est} meter {_cs_up[4]} {_cs_up[5]}",
)
_cs_bands = {(b["outdoor_c"], b["hot_water"]) for b in _cs_cm.machine_evidence(
    {(2, "sensor:dhw"): [3.0, 6], (1, "sensor"): [3.0, 6], (0, True): [3.0, 6], (-1, False): [3.0, 6]}, 0)["bands"]}
R.check(
    "the grade's evidence reads a COP sensor's hot-water baseline as hot water and its space one as space, "
    "as it reads a heat meter's",
    _cs_bands == {(6, True), (3, False), (0, True), (-3, False)}, f"{sorted(_cs_bands)}",
)
_cs_dhw = {f: _cs_fold(1.0, dhw=True, **_CS_SENSOR, **cfg)[4] for f, cfg in (
    ("own on", {"heat_pump_cop_sees_dhw": True}), ("falls back", {"heat_meter_sees_dhw": True}),
    ("own off", {"heat_meter_sees_dhw": True, "heat_pump_cop_sees_dhw": False}), ("unset", {}))}
R.check(
    "a hot-water interval records the sensor's hot-water baseline only where its own flag, or the heat "
    "reading's it falls back to, says it sees that circuit",
    {k: list(v) for k, v in _cs_dhw.items()} == {
        "own on": [(2, "sensor:dhw")], "falls back": [(2, "sensor:dhw")], "own off": [], "unset": []},
    f"{_cs_dhw}",
)
_cs_obs = {k: _t2_coord(**cfg)._learning_view()["cop_observability"] for k, cfg in (
    ("sensor", _CS_SENSOR), ("sensor estimate", {**_CS_SENSOR, "heat_pump_cop_source": "estimate"}),
    ("sensor, no electric figure", {_CS_COP: "sensor.cop"}), ("power alone", _CS_POWER), ("thermal power", _CS_THERMAL))}
R.check(
    "the published observability names a COP sensor, metered or an estimate; without an electric figure "
    "it still needs a meter; an install without one reads as before (null control)",
    _cs_obs == {"sensor": "sensor", "sensor estimate": "sensor_estimate", "sensor, no electric figure": "no_electric_meter",
                "power alone": "not_measurable", "thermal power": "heat_metered"},
    f"{_cs_obs}",
)
_cs_off = _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
_cs_nopower = _t2_coord()
_cs_on, _cs_onoff = _t2_coord(**_CS_SENSOR), _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
_cs_map_off = _t2_coord(**_CS_SENSOR, **_CS_MAP, cop_learning_enabled=False)


def _cs_learn(c):
    c._learn_measured_cop(None)
    return c._measured_cop.refusal


_cs_on._load_scalar_learners({"cop_scale": 1.3, "cop_samples": 40})
_cs_onoff._load_scalar_learners({"cop_scale": 1.3, "cop_samples": 40})
R.check(
    "the COP learner turned off refuses every interval, before the power check, and loads no learned "
    "scale: the plan prices the configured one; on, the stored scale loads (null)",
    _cs_learn(_cs_off) == "cop_learning_off" == _in_acc.COP_REFUSED_LEARNING_OFF
    and _cs_learn(_cs_nopower) == "no_measured_power"
    and (_cs_on._cop_scale, _cs_on._cop_samples) == (1.3, 40)
    and (_cs_onoff._cop_scale, _cs_onoff._cop_samples) == (_cs_onoff._config.cop_scale, 0)
    and _cs_onoff._thermal_params.cop_scale == _cs_onoff._config.cop_scale
    and _cs_learn(_cs_map_off) == "cop_learning_off" and _cs_map_off._thermal_params.cop_map is not None
    and _cs_map_off._thermal_params.cop_scale == _cs_map_off._config.cop_scale,
    f"loads on {(_cs_on._cop_scale, _cs_on._cop_samples)} off {(_cs_onoff._cop_scale, _cs_onoff._cop_samples)}",
)

# The fold before the tail: on a COP-sensor install no interval is judged on
# draw tracking and the ask probe never runs, read or not (InstallCapability.reads_cop,
# FlowCurveBias.observed). The null is the same one-probe-short install without the
# sensor, whose 672 flat cycles probe and latch draw_off_ask (the check above).
_CS_N2 = dict(_in_n2_null, **{_CS_COP: "sensor.cop"})
_cs_dead_run = _in_cop_end(_in_cop(_CS_N2))
_cs_live_c = _in_cop(_CS_N2, pairs=[])
_cs_live_c._flow_bias.cop_reading = 3.0
_cs_live_run = _in_cop_end(_in_cop(_cs_live_c, pairs=_in_flat[:40]))
R.check(
    "a COP-sensor install never judges draw tracking or probes the ask: 672 flat cycles off the ask with "
    "a dead sensor refuse no_cop_reading at the configured scale, the probe idle; with a reading each "
    "cycle folds it; without the sensor the same cycles probe and latch draw_off_ask (null)",
    _cs_dead_run == (1.0, _in_acc.ASK_PENDING, "no_cop_reading", None, False)
    and _cs_live_c._cop_samples == 40 and _cs_live_run[2] is None and _cs_live_run[0] != 1.0
    and _in_cop_runs["one probe"][1:3] == (_in_acc.ASK_IGNORED, _in_acc.COP_REFUSED_OFF_ASK),
    f"dead {_cs_dead_run} live {_cs_live_run} samples {_cs_live_c._cop_samples}",
)
# n6: a held interval released later folds at its own scale and never takes the
# cycle's sensor reading: the tail reads none itself.
_cs_held = _t2_coord(**_CS_SENSOR)
_cs_held._flow_bias.cop_reading = 3.0
_cs_held_model = _cs_held._thermal_model.compute_cop(8.0)
R.check(
    "a released held interval on a COP-sensor install never folds the cycle's reading: it refuses no_cop_reading",
    _cs_held._fold_cop_evidence(2.0, 2.0, None, (_cs_held_model, False, None), 1.0) == "no_cop_reading"
    and _cs_held._cop_samples == 0,
)


def _cs_unusable(state):
    """One interval whose COP sensor state ``state`` (``None``: no reading) is read through the InputReader
    into the fold. Returns ``(refusal, frozen tally, freeze reason, steps run)``, the steps the held-interval
    release and the probe's owed scale, spied: a frozen cycle runs neither."""
    reader = _InReader(FakeHass({"sensor.cop": state} if state else {}), _CS_SENSOR, now=lambda: _IN_NOW)
    c = _t2_coord(**_CS_SENSOR)
    c._current_state.outdoor_temperature = 8.0
    c._current_action, c._measured_power = {"power": 2.0}, 2.0
    _in.observe_water(c._flow_bias, reader, c.effective_config, None, None, heat_energy.meter_of(c), 2.0)
    c._input_health, steps, mc = reader.health, [], c._measured_cop
    release, owed = mc.release, mc.owed_scale
    mc.release = lambda *a, **k: steps.append("release") or release(*a, **k)
    mc.owed_scale = lambda *a, **k: steps.append("probe") or owed(*a, **k)
    refusal = c._fold_measured_cop(None)
    return refusal, mc.frozen_refusals, c._learning_frozen(_CS_COP), steps


# An unavailable, stale or missing COP sensor is an unusable input: the shared learning freeze
# refuses the cycle (CONF_COP_ENTITY among the fold's keys) before any held interval is
# released or the probe steps. A reading that reads but is out of 0.5..10 (an idle 0)
# is no freeze: it refuses no_cop_reading in the tail.
_cs_unus = {k: _cs_unusable(s) for k, s in (
    ("unavailable", FakeState("unavailable", last_updated=minutes_ago(1, _IN_NOW))), ("missing", None),
    ("stale", FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW), last_reported=minutes_ago(45, _IN_NOW))),
    ("idle 0", FakeState("0", last_updated=minutes_ago(1, _IN_NOW))),
    ("live", FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))))}
R.check(
    "an unavailable, stale or missing COP sensor read through the input reader freezes the COP fold on its own key "
    "(learners_frozen, the reason naming heat_pump_cop_entity, the frozen tally counted) and runs no held "
    "release nor probe step; an idle 0 refuses no_cop_reading unfrozen, and a live reading folds (null)",
    all(_cs_unus[k][0] == _in_acc.COP_REFUSED_FROZEN and _cs_unus[k][1] == 1 and _cs_unus[k][3] == []
        and (_cs_unus[k][2] or "").endswith(":" + _CS_COP) for k in ("unavailable", "stale", "missing"))
    and _cs_unus["stale"][2] == "stale:" + _CS_COP
    and _cs_unus["idle 0"][:3] == ("no_cop_reading", 0, None) and _cs_unus["idle 0"][3] == ["release", "probe"]
    and _cs_unus["live"][:3] == (None, 0, None) and _cs_unus["live"][3] == ["release", "probe"],
    f"{_cs_unus}",
)

# The span's figure: readings 3, 4, 5 at 1, 1, 2 kWh read 4.25, where an
# unweighted mean reads 4.0 and the last reading 5.0 (the design's null 5).
_cs_b = _CsBias()
_cs_open = []
for _cs_cop, _cs_kwh in ((3.0, 1.0), (4.0, 1.0), (5.0, 2.0), (9.0, None), (9.0, 0.0)):
    _cs_b.observe_cop(_cs_cop, _cs_kwh)
    _cs_open.append(_cs_b.span_cop)
_cs_b.observe_cop(None, 3.0, turned=True)
_cs_span = _cs_b.span_cop
_cs_b.observe_cop(6.0, 1.0, turned=True)
R.check(
    "the span's sensor COP is the electric-weighted mean, read only at its turn; a reading without "
    "electricity weighs nothing; the next span starts empty, and the persisted flow bias carries none of it",
    _cs_span == 4.25 and _cs_open == [None] * 5 and _cs_b.span_cop == 6.0 and _CsBias().span_cop is None
    and _cs_b.as_dict() == {"bias_k": 0.0, "samples": 0},
    f"{_cs_span!r} open {_cs_open} next {_cs_b.span_cop!r}",
)
_cs_m = heat_energy.HeatEnergyMeter()
for _cs_h, _cs_e in ((0.0, 100.0), (0.5, 100.8), (1.0, 100.5)):
    _cs_m.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0 + _cs_h, _cs_e, configured=True,
                           cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
    if _cs_h == 0.5:
        _cs_cyc = (_cs_m.cycle_elec_kwh(3.0), _cs_m.cycle_elec_kwh(None))
_cs_still = heat_energy.HeatEnergyMeter()
for _cs_h in (0.0, 0.5):
    _cs_still.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0, 100.0, configured=True,
                               cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
R.check(
    "a cycle's electricity is the power reading over the cycle, else the electric counter's step (0 kWh "
    "for a counter that held); a counter running backwards, or no figure at all, is none",
    _cs_cyc[0] == 1.5 and abs(_cs_cyc[1] - 0.8) < 1e-9 and _cs_m.cycle_elec_kwh(None) is None
    and _cs_still.cycle_elec_kwh(None) == 0.0
    and heat_energy.HeatEnergyMeter().cycle_elec_kwh(2.0) is None,
    f"{_cs_cyc} backwards {_cs_m.cycle_elec_kwh(None)!r} held {_cs_still.cycle_elec_kwh(None)!r}",
)


def _cs_counter(cycles, power=True, energy=True, first=None, **cfg):
    """Counter spans with a COP sensor through ``observe_water`` and the span close, as a cycle runs them.

    ``cycles``: ``(COP reading, kW drawn)`` per cycle, from the opening read; a
    span closes every second cycle after it. ``first``: ``"frozen"`` makes the
    first span an unplanned charge, ``"refused"`` resets its heat counter.
    Returns the coordinator and each cycle's ``(refusal, measured COP)``.
    """
    c = _t2_coord(**(_CS_POWER if power else {}), **({"heat_pump_energy_entity": "sensor.e"} if energy else {}),
                  heat_pump_heat_energy_entity="sensor.he", heat_pump_cop_entity="sensor.cop", **cfg)
    c._current_state.outdoor_temperature = 8.0
    c._current_action = {"power": 2.0}
    m, heat, elec, out = heat_energy.meter_of(c), 100.0, 50.0, []
    for i, (cop, kw) in enumerate(cycles):
        at = _IN_NOW + timedelta(hours=0.5 * i)
        heat += 3.0 * kw * 0.5  # the counter's own heat: the sensor answers for the COP
        elec += kw * 0.5
        if first == "refused" and i == 2:
            heat -= 50.0
        m.observe_counters(at, heat, elec if energy else None, configured=True, cadence_h=0.5,
                           bounds_h=_CS_BOUNDS, max_heat_kw=60.0)
        m.tank_c = (m.tank_c[1], 40.0 + (10.0 if first == "frozen" and i == 2 else 0.0))
        c._measured_power = kw if power else None
        _in.observe_water(c._flow_bias, _CsReader(cop), c.effective_config, None, None, m, c._measured_power)
        c._last_house_sample, c._last_house_sample_time = replace(c._current_state), at
        c._learn_measured_cop()
        asyncio.run(_cs_cm._async_learn_heat_span(c, {"cop": c._measured_cop.refusal == _in_acc.COP_REFUSED_SPAN_OPEN}))
        out.append((c._measured_cop.refusal, c._measured_cop.cop))
    return c, out


# The opening read's reading is before the span; then 3.0 at 2 kW and 5.0 at
# 6 kW: (3 x 1 + 5 x 3) / 4 = 4.5 (unweighted 4.0, last 5.0).
_CS_ONE = [(7.0, 2.0), (3.0, 2.0), (5.0, 6.0)]
_cs_w = {k: _cs_counter(_CS_ONE, **kw)[1][-1] for k, kw in (("power", {}), ("counter only", {"power": False}))}
_cs_dead_span = _cs_counter([(None, 2.0)] * 3)[1][-1]
R.check(
    "a counter span folds the sensor's electric-weighted mean once, at its close, weighed by the power "
    "reading or, without one, the electric counter's step; a span with no reading refuses no_cop_reading",
    _cs_w == {"power": (None, 4.5), "counter only": (None, 4.5)}
    and _cs_dead_span[0] == "no_cop_reading",
    f"{_cs_w} dead {_cs_dead_span}",
)
# A first span frozen (an unplanned charge) or refused (its counter reset) still
# takes its readings, 9.0 each, so the next span reads its own 3.0 alone.
_CS_TWO = [(7.0, 2.0), (9.0, 2.0), (9.0, 2.0), (3.0, 2.0), (3.0, 2.0)]
_cs_next = {k: _cs_counter(_CS_TWO, first=k)[1] for k in ("frozen", "refused", None)}
_cs_span_off = _cs_counter(_CS_TWO, cop_learning_enabled=False)
R.check(
    "with the COP learner off no counter span folds: every cycle and every span close reads cop_learning_off",
    _cs_span_off[1] == [("cop_learning_off", None)] * 5 and _cs_span_off[0]._cop_samples == 0,
    f"{_cs_span_off[1]}",
)
R.check(
    "a span frozen or refused at its close still drops its readings, so the next span folds its own alone",
    _cs_next["frozen"][2][0] == "learners_frozen" and _cs_next["frozen"][4] == (None, 3.0)
    and _cs_next["refused"][2][0] == "counter_reset" and _cs_next["refused"][4] == (None, 3.0)
    and _cs_next[None][2] == (None, 9.0) and _cs_next[None][4] == (None, 3.0),
    f"{_cs_next}",
)


sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
