"""Feature checks of the inputs seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_inputs.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the inputs seam's runs here instead, in its own process.

The first span is R11-OWNER-FLOW-METER-HEAT part 1 (owner report, tvofi
2026-12-04): a flow meter with both of the heat pump's water probes is a
measured heat beside any electrical signal (``flow_meter.read_heat_output_kw``,
``probe_install``'s ``flow_heat``), its run guard (``flow_meter.metered_run``,
the reader's ``no_flow`` class), and the options flow's probe rule.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

from harness import FakeHass, FakeState, Results, minutes_ago

from heatpump_optimizer import const as _in_const
from heatpump_optimizer import flow_meter as _in
from heatpump_optimizer.inputs import InputReader as _InReader

#: The instant every planted reading is aged from.
_IN_NOW = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)

R = Results("Feature modules: the inputs seam")

R.section("flow heat is measured heat, placed in the heat-pump loop and guarded by the run (R11-OWNER-FLOW-METER-HEAT)")


def _in_reader(cfg, flow, unit="kg/s", sup="45.0", ret="40.0", extra=None):
    """A reader over a flow meter and the heat pump's two probes, all read a minute ago."""
    fresh = minutes_ago(1, _IN_NOW)
    states = {
        "sensor.flow": FakeState(flow, last_updated=fresh, unit=unit),
        "sensor.sup": FakeState(sup, last_updated=fresh, unit="°C"),
        "sensor.ret": FakeState(ret, last_updated=fresh, unit="°C"),
        **(extra or {}),
    }
    config = {
        _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
        _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
        _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret",
        **cfg,
    }
    return _InReader(FakeHass(states), config, now=lambda: _IN_NOW), config


# R11-OWNER-FLOW-METER-HEAT (a): flow heat is a measured heat, ranked above the
# electrical signals rather than beneath them. 0.2 kg/s over 40 -> 35 degC is
# the production ``thermal_output_kw``'s figure on every arm; the base read
# ``None`` on the power and frequency arms.
_in_ah = _in.thermal_output_kw(0.2, 40.0, 35.0)


def _in_a(extra, run=None):
    r, cfg = _in_reader(extra, "0.2", unit="kg/s", sup="40.0", ret="35.0")
    return _in.read_heat_output_kw(r, cfg, run=run), _in_probe(cfg)


from heatpump_optimizer.thermal_model import probe_install as _in_probe  # noqa: E402

_in_a_arms = {
    "power": _in_a({_in_const.CONF_POWER_ENTITY: "sensor.p"}),
    "frequency": _in_a({_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}),
    "neither": _in_a({}),
}
R.check(
    "a flow meter with both probes reads its heat beside a power or frequency signal, "
    "and the install measures heat (flow_heat), on every arm",
    _in_ah is not None
    and all(kw == _in_ah and cap.measured_heat and cap.flow_heat for kw, cap in _in_a_arms.values()),
    f"{_in_ah} {_in_a_arms}",
)
_in_a_thermal = _in_a({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"})
_in_a_counter = _in_a({_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh"})
_in_a_noret = _in_reader({}, "0.2", unit="kg/s")
_in_a_noret[1].pop(_in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
_in_a_both = _in_reader(
    {_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh", _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"},
    "0.2", unit="kg/s", extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
_in_a_th = _in_reader({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"}, "0.2", unit="kg/s",
                      extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
R.check(
    "the thermal entity and the counter each outrank the flow meter and answer alone "
    "(an unread thermal entity is None, never the flow's figure); one probe is no flow heat",
    _in_a_thermal[0] is None and not _in_a_thermal[1].flow_heat and _in_a_thermal[1].measured_heat
    and _in_a_counter[0] is None and not _in_a_counter[1].flow_heat
    and _in.read_heat_output_kw(*_in_a_noret) is None
    and _in_const.CONF_FLOW_METER_ENTITY not in _in_a_noret[0].health.readings
    and _in.read_heat_output_kw(*_in_a_both) is None and _in.read_heat_output_kw(*_in_a_th) == 4.0
    and not _in_probe(_in_a_noret[1]).flow_heat and not _in_probe(_in_a_noret[1]).measured_heat,
    f"{_in_a_thermal} {_in_a_counter}",
)

# n2: an install whose measured heat is the flow meter's now gets the measured
# heat's three readings; the same config without the return probe keeps today's.
from heatpump_optimizer.thermal_model import UNMETERED_POWER_FREEZE as _IN_UPF  # noqa: E402

_in_n2 = _in_reader({}, "0.2")[1]
_in_n2_null = {k: v for k, v in _in_n2.items() if k != _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
R.check(
    "n2: flow heat lifts the unmetered-power freeze for a measured interval and refuses a "
    "cop_sample with no reading; one probe short, the freeze stands and the sample is False",
    _in.replay_freeze(_IN_UPF, _in_n2, 3.0) is None
    and _in.replay_freeze(_IN_UPF, _in_n2, None) == _IN_UPF
    and _in_probe(_in_n2).cop_sample(None, False) is None
    and _in.replay_freeze(_IN_UPF, _in_n2_null, 3.0) == _IN_UPF
    and _in_probe(_in_n2_null).cop_sample(None, False) is False,
)

# (c) the run guard. ``metered_run``'s rule, every cell, and the reading table:
# stopped is 0.0 at any flow, a hot-water run past a space-side meter None with
# no problem, a metered run under 0.02 kg/s None with the ``no_flow`` problem.
_IN_SP, _IN_DHW = "space", "dhw"
_in_runs = {
    (r_, d_, s_): _in.metered_run(r_, d_, s_)
    for r_ in (None, False, True) for d_ in (None, _IN_SP, _IN_DHW) for s_ in (False, True)
}
_in_runs_want = {
    k: (None if k[0] is None else _in.RUN_STOPPED if not k[0]
        else _in.RUN_METERED if k[2] or k[1] == _IN_SP
        else None if k[1] is None else _in.RUN_UNSEEN)
    for k in _in_runs
}
R.check(
    "metered_run: unknown compressor None; stopped; running on a seen duty metered; "
    "running on hot water past a space-side meter unseen; an unknown duty there None",
    _in_runs == _in_runs_want
    and _in.metered_run(True, _IN_DHW, False) == _in.RUN_UNSEEN
    and _in.metered_run(True, _IN_DHW, True) == _in.RUN_METERED
    and _in.metered_run(False, _IN_SP, True) == _in.RUN_STOPPED,
    f"{_in_runs}",
)


def _in_c(flow, run, sees=False):
    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
    if sees:
        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
    r, cfg = _in_reader(extra, flow, unit="kg/s")
    kw = _in.read_heat_output_kw(r, cfg, run=run)
    return kw, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem


_in_hi = _in.thermal_output_kw(0.3, 45.0, 40.0)
_in_cells = {
    ("metered", "0.0"): _in_c("0.0", _in.RUN_METERED),
    ("metered", "0.019"): _in_c("0.019", _in.RUN_METERED),
    ("metered", "0.02"): _in_c("0.02", _in.RUN_METERED),
    ("metered", "0.3"): _in_c("0.3", _in.RUN_METERED),
    ("stopped", "0.0"): _in_c("0.0", _in.RUN_STOPPED),
    ("stopped", "0.3"): _in_c("0.3", _in.RUN_STOPPED),
    ("unseen", "0.0"): _in_c("0.0", _in.RUN_UNSEEN),
    ("unseen", "0.3"): _in_c("0.3", _in.RUN_UNSEEN),
    ("none", "0.0"): _in_c("0.0", None),
    ("none", "0.3"): _in_c("0.3", None),
}
R.check(
    "the guard table: metered under 0.02 kg/s is None and no_flow, at or over it the drop "
    "rule; stopped is 0.0 at any flow (n3: idle at 0.3 reads 0.0); unseen is None with no "
    "problem; an unknown run is today's rule (0 flow a measured 0.0)",
    _in_cells[("metered", "0.0")] == (None, "no_flow")
    and _in_cells[("metered", "0.019")] == (None, "no_flow")
    and _in_cells[("metered", "0.02")] == (_in.thermal_output_kw(0.02, 45.0, 40.0), None)
    and _in_cells[("metered", "0.3")] == (_in_hi, None)
    and _in_cells[("stopped", "0.0")] == (0.0, None)
    and _in_cells[("stopped", "0.3")] == (0.0, None)
    and _in_cells[("unseen", "0.0")] == (None, None)
    and _in_cells[("unseen", "0.3")] == (None, None)
    and _in_cells[("none", "0.0")] == (0.0, None)
    and _in_cells[("none", "0.3")] == (_in_hi, None),
    f"{_in_cells}",
)
from types import SimpleNamespace as _InNs  # noqa: E402
from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa: E402


class _InBias:
    def observe_temps(self, supply, heat_output_kw=None):
        self.seen = (supply, heat_output_kw)


def _in_obs(flow, running, mode_key, live=True, sees=False):
    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
    if sees:
        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
    r, cfg = _in_reader(extra, flow, unit="kg/s")
    bias = _InBias()
    sig = _InNs(mode=_InNs(key=mode_key), mode_live=live)
    _in.observe_water(bias, r, cfg, running, sig)
    return bias.seen, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem


from heatpump_optimizer.pump_mode import MODE_DHW as _IN_DHWM, MODE_HEAT as _IN_HEAT  # noqa: E402
R.check(
    "observe_water resolves the run from the compressor's class, this cycle's mode read and the "
    "meter's side: running on heat at 0 flow is no_flow, stopped is 0.0, a hot-water run on a "
    "space-side meter None and no problem, a mode not read live today's rule; the supply is folded",
    _in_obs("0.0", True, _IN_HEAT) == ((45.0, None), "no_flow")
    and _in_obs("0.3", False, _IN_HEAT) == ((45.0, 0.0), None)
    and _in_obs("0.3", True, _IN_DHWM) == ((45.0, None), None)
    and _in_obs("0.0", True, _IN_DHWM, sees=True) == ((45.0, None), "no_flow")
    and _in_obs("0.0", True, _IN_HEAT, live=False) == ((45.0, 0.0), None)
    and _in_obs("0.3", None, _IN_HEAT) == ((45.0, _in_hi), None),
    f"{_in_obs('0.3', True, _IN_DHWM)}",
)
R.check(
    "an InstallCapability built without flow_heat reads none (the default every direct caller gets)",
    _InCap(writes=frozenset(), measured_power=False, frequency=False).flow_heat is False,
)
_in_dhw_space = _in_c("0.0", _in.metered_run(True, _IN_DHW, False))
_in_dhw_seen = _in_c("0.0", _in.metered_run(True, _IN_DHW, True), sees=True)
R.check(
    "a hot-water run on a space-side meter at zero flow reads None and no problem; "
    "with the meter declared to see hot water the same flow is the no_flow problem",
    _in_dhw_space == (None, None) and _in_dhw_seen == (None, "no_flow"),
    f"{_in_dhw_space} {_in_dhw_seen}",
)
_in_dr, _in_dcfg = _in_reader({_in_const.CONF_POWER_ENTITY: "sensor.p"}, "0.3", unit="kg/s", sup="38.0")
R.check(
    "a metered run whose supply is no warmer than the return (defrost) stays None, no problem",
    _in.read_heat_output_kw(_in_dr, _in_dcfg, run=_in.RUN_METERED) is None
    and _in_dr.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem is None,
)

from heatpump_optimizer.flow_meter import needs_probes as _in_probes_rule  # noqa: E402

_IN_K = (_in_const.CONF_FLOW_METER_ENTITY, _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
         _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
_in_full = dict(zip(_IN_K, ("sensor.flow", "sensor.sup", "sensor.ret")))
_IN_REFUSED = {"base": "flow_meter_needs_probes"}
R.check(
    "the options flow refuses a save that sets or clears one of the three keys into a flow sensor "
    "without both water probes; a cleared flow sensor saves; a save leaving all three as stored "
    "is not refused for a stored one (null control: all three save)",
    _in_probes_rule({_IN_K[0]: "sensor.flow"}, dict(_in_full)) == {}
    and _in_probes_rule({_IN_K[2]: None}, dict(_in_full)) == _IN_REFUSED
    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[1]: "sensor.sup"}) == _IN_REFUSED
    and _in_probes_rule({_IN_K[0]: None}, {_IN_K[0]: "sensor.flow"}) == {}
    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[0]: "sensor.flow"}) == {}
    and _in_probes_rule({"solar_radiation_entity": None}, {_IN_K[0]: "sensor.flow"}) == {},
)
from pathlib import Path as _in_Path  # noqa: E402

_in_src = _in_Path(__file__).resolve().parent.parent.joinpath(
    "custom_components/heatpump_optimizer/coordinator.py").read_text()
R.check(
    "observe_water runs after this cycle's mode read and heat-energy observation, so its run "
    "state reads this cycle's duty",
    _in_src.count("observe_water(self._flow_bias") == 1
    and _in_src.index("_observe_heat_energy(self, reader, _mode_now)")
    < _in_src.index("observe_water(self._flow_bias")
    and _in_src.index("self._pump_signals = pump_arbiter.own(") < _in_src.index("observe_water(self._flow_bias"),
)

sys.exit(R.close("FEATURE CHECKS (INPUTS SEAM)"))
