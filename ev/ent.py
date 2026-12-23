import sys,os,asyncio,ast
sys.path[:0]=["tests","custom_components"]
from pathlib import Path
from datetime import datetime,timedelta,timezone
from harness import *
from harness import FakeEntry,FakeHass,FakeState,Results,UTC
R=Results("probe")
from heatpump_optimizer import const
from heatpump_optimizer.entry_config import EntryConfig as _MigEC
# #4710 (D7-k3-15): pull_prices reads price_vat and price_surcharge through EntryConfig.
from heatpump_optimizer import price_model as _ec_pm  # noqa: E402
_pm_seen = []
_pm_orig = _ec_pm.prices_from_entity_state
_ec_pm.prices_from_entity_state = lambda st, vat, extra, *_a, **_kw: (_pm_seen.append((vat, extra)) or [])
try:
    for _pv in (0, 0.0, "", "abc", None, True, 1.25):
        asyncio.run(_ec_pm.pull_prices(None, {
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.p",
            const.CONF_PRICE_VAT: _pv,
            const.CONF_PRICE_SURCHARGE: _pv,
        }))
finally:
    _ec_pm.prices_from_entity_state = _pm_orig
_pm_want = [
    (_MigEC.from_mapping({const.CONF_PRICE_VAT: _pv, const.CONF_PRICE_SURCHARGE: _pv}).price_vat,
     _MigEC.from_mapping({const.CONF_PRICE_VAT: _pv, const.CONF_PRICE_SURCHARGE: _pv}).price_surcharge)
    for _pv in (0, 0.0, "", "abc", None, True, 1.25)
]
R.check(
    "pull_prices agrees with EntryConfig on every price_vat and price_surcharge probe (#4710)",
    _pm_seen == _pm_want and _pm_want[0][0] == 1.0,
    f"seen={_pm_seen} want={_pm_want}",
)


_egb3_pkg = Path("custom_components/heatpump_optimizer")
_egb3_src = {p.stem: ast.parse(p.read_text()) for p in _egb3_pkg.glob("*.py")}


def _egb3_fn(mod, name, cls=None):
    for n in ast.walk(_egb3_src[mod]):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n
    raise KeyError((mod, name))


def _egb3_lit(d):
    return {k.value for k in d.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}


def _egb3_top(fn, names=("data", "out")):
    """String keys fn writes at its dict's top level: displays that are returned,
    assigned or passed to update, plus ``data["k"] =`` stores (tuple targets too)."""
    keys, merges, parent = set(), [], {}
    for p in ast.walk(fn):
        for c in ast.iter_child_nodes(p):
            parent[c] = p
    carried = set(names)  # local names whose dict is what the function publishes
    for n in ast.walk(fn):
        if isinstance(n, ast.Return) and isinstance(n.value, ast.Name):
            carried.add(n.value.id)
        if isinstance(n, ast.Dict):
            carried |= {v.id for k, v in zip(n.keys, n.values) if k is None and isinstance(v, ast.Name)}
    for n in ast.walk(fn):
        if isinstance(n, ast.Dict):
            par = parent.get(n)
            if (isinstance(par, ast.Return)
                    or (isinstance(par, ast.Call) and getattr(par.func, "attr", "") == "update")
                    or (isinstance(par, (ast.Assign, ast.AnnAssign))
                        and any(isinstance(t, ast.Name) and t.id in carried
                                for t in (par.targets if isinstance(par, ast.Assign) else [par.target])))):
                keys |= _egb3_lit(n)
                merges += [v for k, v in zip(n.keys, n.values) if k is None]
        if isinstance(n, ast.Assign):
            for t in n.targets:
                for s in (t.elts if isinstance(t, ast.Tuple) else [t]):
                    if (isinstance(s, ast.Subscript) and isinstance(s.slice, ast.Constant)
                            and isinstance(s.slice.value, str)
                            and isinstance(s.value, ast.Name) and s.value.id in names):
                        keys.add(s.slice.value)
        if (isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "update"
                and n.args and not isinstance(n.args[0], ast.Dict)):
            merges.append(n.args[0])
    return keys, merges


# How each merge source in a producer resolves: the one hand-written part, and it
# is checked: an unlisted source fails, so a new spread cannot slip past.
_egb3_resolve = {
    "self._legionella.disinfect.view()": ("disinfection", "view"),
    "self._away_state.as_dict()": ("away", "as_dict"),
    "state.as_dict()": ("away", "as_dict"),
    "_fold_away(self._away_state, data)": ("coordinator", "_fold_away"),
    "rooms.published(rooms.readings_of(self), rooms.lift_of(self))": ("rooms", "published"),
    "_plan_settings_view(ctx._opt_config)": ("coordinator", "_plan_settings_view"),
    # #3862: a producer that returns its owner's view whole (a listed source only).
    "extheat.view(self._external_heat, boost.extheat_block_ignored(self))": ("external_heat", "view"),
    # R11-OWNER-WOOD-COST-SAVING: the price the saving charges firewood at, on a wood house.
    "wood_fuel_price(ctx._config)": ("wood_fuel", "wood_fuel_price"),
    "cop_law.basis_view(ctx._thermal_params.cop_map)": ("cop_law", "basis_view"),  # #4002
    "scenario_offer.grid_view_bundle(self.hass, _ctx_of(self)._config, self._ledger, self._current_spot_price(), dt_util.now(), owner=self.entry)": ("scenario_offer", "grid_view_bundle"),
    "hybrid_source.coordinator_payload(ctx._config, flags=hybrid_source.flags_of(self), observed_state=hybrid_source.observed(self), reader_of=lambda: _live_reader(self), thermal_params=ctx._thermal_params, result=result, cooling=cooling, dt_hours=ctx._opt_config.dt_hours)": ("hybrid_source", "coordinator_payload"),
}
_egb3_inline = {"two_tank", "view()", "data", "payload"}  # "payload": mark_first_solve_pending spreads _build_data_dict's dict


def _egb3_energy():
    for n in ast.walk(_egb3_src["coordinator"]):
        if (isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Attribute)
                and n.target.attr == "_energy_totals" and isinstance(n.value, ast.Dict)):
            return _egb3_lit(n.value)
    raise KeyError("_energy_totals")


def _egb3_enumerate(fn, unresolved):
    keys, merges = _egb3_top(fn)
    merges += [n.value for n in ast.walk(fn) if isinstance(n, ast.Return)
               and isinstance(n.value, ast.Call) and ast.unparse(n.value) in _egb3_resolve]
    for m in merges:
        src = ast.unparse(m)
        if src in _egb3_resolve:
            keys |= _egb3_enumerate(_egb3_fn(*_egb3_resolve[src]), unresolved)
        elif "_energy_totals" in src:
            keys |= _egb3_energy()
        elif src not in _egb3_inline:
            unresolved.add(src)
    return keys


def _egb3_published():
    build = _egb3_fn("coordinator", "_build_data_dict")
    roots = [build] + [_egb3_fn("coordinator", n) for n in (
        "_apply_result_payload", "_apply_unsolved_payload", "_with_sensor_advisor")]
    for n in ast.walk(build):  # the views the assembler loops over
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Tuple):
            roots += [_egb3_fn("coordinator", e.attr) for e in n.iter.elts]
    roots.append(_egb3_fn("solve_gate", "mark_first_solve_pending"))  # the light first refresh returns payload plus two literal keys
    unresolved, keys = set(), set()
    for r in roots:
        keys |= _egb3_enumerate(r, unresolved)
    return keys, unresolved


def _egb3_bases(name, _seen=None):
    seen = set() if _seen is None else _seen
    cls = next((n for n in _egb3_src["payload"].body
                if isinstance(n, ast.ClassDef) and n.name == name), None)
    if cls is not None and name not in seen:
        seen.add(name)
        for b in cls.bases:
            if isinstance(b, ast.Name):
                _egb3_bases(b.id, seen)
    return seen


def _egb3_fields(name):
    cls = next(n for n in _egb3_src["payload"].body
               if isinstance(n, ast.ClassDef) and n.name == name)
    out = {}
    for b in cls.bases:
        if isinstance(b, ast.Name) and any(
                isinstance(n, ast.ClassDef) and n.name == b.id for n in _egb3_src["payload"].body):
            out.update(_egb3_fields(b.id))
    out.update({a.target.id: a.annotation for a in cls.body if isinstance(a, ast.AnnAssign)})
    return out


def _egb3_payload_keys():
    return set(_egb3_fields("Payload"))  # its own, plus every slice it inherits

def _egb3_class(name):
    cls = next(n for n in _egb3_src["payload"].body
               if isinstance(n, ast.ClassDef) and n.name == name)
    return {a.target.id for a in cls.body if isinstance(a, ast.AnnAssign)}


def _egb3_insight():
    ret = next(n for n in ast.walk(_egb3_fn("coordinator", "_insight_view"))
               if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict))
    nested = {k.value: v for k, v in zip(ret.value.keys, ret.value.values)
              if isinstance(k, ast.Constant)}["compressor_starts"]
    return _egb3_lit(ret.value), _egb3_lit(nested)


_egb3_pub, _egb3_unres = _egb3_published()
_egb3_pk = _egb3_payload_keys()
R.check(
    "EG-B3: every merge source in the payload producers is resolved",
    not _egb3_unres,
    repr(sorted(_egb3_unres)),
)
R.check(
    "EG-B3: Payload declares exactly the keys the producers publish",
    _egb3_pub == _egb3_pk,
    f"published-not-declared={sorted(_egb3_pub - _egb3_pk)} "
    f"declared-not-published={sorted(_egb3_pk - _egb3_pub)}",
)

sys.exit(R.close("ent probe"))
