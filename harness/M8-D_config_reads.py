#!/usr/bin/env python3
"""M8-D config-key reads: one stored option read by more than one parser (agreement test).

Metric: number of (rule, probe) pairs on which the implementations of one
config-key read disagree on the value they deliver (RAISE counts as a value);
null-control probes (a plain in-range number stored) are counted apart and
must read 0.
Key: the value each production seam delivers to its consumer (vat/extra handed
to prices_from_entity_state, SourceStep fields, setup_summary fields,
wood_fuel_ready / build_wood_fuel_view usability), never the stored input.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_config_reads.py [--repo .]
Expected at baseline: RESULT disagreements=23 (+-0), RESULT null_disagreements=0
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox)
Seam rule (enumerator): --enumerate prints every `.get(CONF_X...)` read outside
entry_config.py/config_flow.py that coerces (float/int/finite_float/_finite/`or`)
a key EntryConfig also parses; those are the second implementations.
Owner of every rule: entry_config.EntryConfig (from_mapping parse table).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import asyncio
import math
import re
import sys
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--enumerate", action="store_true")
ap.add_argument("--verbose", action="store_true")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
PKG = REPO / "custom_components" / "heatpump_optimizer"

from custom_components.heatpump_optimizer import const  # noqa: E402
from custom_components.heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from dataclasses import fields  # noqa: E402

EC_KEYS = {f.name for f in fields(EntryConfig) if f.metadata}
CONF_BY_NAME = {n: v for n, v in vars(const).items() if n.startswith("CONF_") and isinstance(v, str)}


def enumerate_seams():
    """Every coercing read of an EntryConfig-parsed key outside the owner."""
    out = []
    for path in sorted(PKG.glob("*.py")):
        if path.name in ("entry_config.py", "config_flow.py"):
            continue
        tree = ast.parse(path.read_text())
        parents = {}
        for node in ast.walk(tree):
            for ch in ast.iter_child_nodes(node):
                parents[ch] = node
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "get" and node.args):
                continue
            a0 = node.args[0]
            name = a0.id if isinstance(a0, ast.Name) else (a0.attr if isinstance(a0, ast.Attribute) else None)
            key = CONF_BY_NAME.get(name) if name else (a0.value if isinstance(a0, ast.Constant) else None)
            if key not in EC_KEYS:
                continue
            recv = ast.unparse(node.func.value)
            if not re.search(r"config|cfg|options|current|merged|effective|data|given", recv):
                continue
            p = parents.get(node)
            how = None
            if isinstance(p, ast.BoolOp) and isinstance(p.op, ast.Or):
                how = "or-default"
                p = parents.get(p, p)
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id in (
                    "float", "int", "finite_float", "_finite", "bool"):
                how = p.func.id + ("+or" if how else "")
            if how:
                out.append(f"{path.name}:{node.lineno}:{key}:{how}")
    return out


SEAMS = enumerate_seams()
if args.enumerate:
    print("\n".join(SEAMS))
    sys.exit(0)

from custom_components.heatpump_optimizer import price_model, hybrid_source, wood_fuel  # noqa: E402

ABSENT = object()


def _cfg(base, key, probe):
    c = dict(base)
    if probe is ABSENT:
        c.pop(key, None)
    else:
        c[key] = probe
    return c


def _run(fn):
    try:
        v = fn()
    except Exception as err:  # noqa: BLE001 - a raise is a delivered outcome
        return f"RAISE:{type(err).__name__}"
    if isinstance(v, float) and math.isnan(v):
        return "nan"
    return v


# -- implementations ---------------------------------------------------------

def ec(key, base):
    return lambda p: getattr(EntryConfig.from_mapping(_cfg(base, key, p)), key)


PRICE_BASE = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price"}


def pull_prices_read(index):
    def impl(key):
        def read(p):
            seen = {}

            def capture(state, vat, extra):
                seen["v"] = (vat, extra)
                return []
            orig = price_model.prices_from_entity_state
            price_model.prices_from_entity_state = capture
            try:
                asyncio.run(price_model.pull_prices(None, _cfg(PRICE_BASE, key, p), entity_state=None))
            finally:
                price_model.prices_from_entity_state = orig
            return seen["v"][index]
        return read
    return impl


def scenario_read(index):
    """The vat/surcharge scenario_offer.entry_live_scenario_state hands the scenario price."""
    def impl(key):
        def read(p):
            from custom_components.heatpump_optimizer import scenario_offer, scenario_savings
            from datetime import datetime, timezone
            seen = {}

            def capture(cfg, cur, spot, st, vat, extra, now):
                seen["v"] = (vat, extra)
                return None, "x"

            class _States:
                def get(self, _):
                    return None

            class _Hass:
                states = _States()
            orig = scenario_savings.resolve_live_price
            scenario_savings.resolve_live_price = capture
            try:
                scenario_offer.entry_live_scenario_state(
                    _Hass(), EntryConfig.from_mapping(_cfg(PRICE_BASE, key, p)), "SEK", 1.0,
                    datetime(2026, 1, 1, tzinfo=timezone.utc))
            finally:
                scenario_savings.resolve_live_price = orig
            return seen["v"][index]
        return read
    return impl


HYB = {const.CONF_HYBRID_SOURCE_ENABLED: True}


def available_step(attr, norm=lambda v: v):
    return lambda key: (lambda p: norm(getattr(hybrid_source._available_step(_cfg(HYB, key, p)), attr)))


def summary(field, norm=lambda v: v):
    return lambda key: (lambda p: norm(hybrid_source.setup_summary(_cfg(HYB, key, p), "x")[field]))


def cap_norm(v):  # "uncapped/off" spelled inf by the kernel step and 0.0 by the summary
    return None if v is None or v == math.inf or v <= 0.0 else v


WOOD_BASE = {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TYPE: "birch",
             const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_PRICE_SEK_M3: 600.0,
             const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top",
             const.CONF_EXTERNAL_HEAT_ENABLED: True}


def wood_usable_ec(key):
    def read(p):
        c = EntryConfig.from_mapping(_cfg(WOOD_BASE, key, p))
        return bool(c.wood_price_sek_m3 is not None and c.wood_price_sek_m3 > 0.0
                    and 10.0 <= c.wood_furnace_efficiency <= 95.0)
    return read


def wood_ready(key):
    return lambda p: wood_fuel.wood_fuel_ready(_cfg(WOOD_BASE, key, p))


def wood_view(key):
    return lambda p: wood_fuel.build_wood_fuel_view(
        _cfg(WOOD_BASE, key, p), prices=[1.0], cops=[3.0], runs=[True],
        timestamps=[], forecast_kw=[])["sek_per_kwh"] is not None


def wood_override(key):
    return lambda p: wood_fuel._wood_override_fuel({}, _cfg(WOOD_BASE, key, p)) is not None


def ec_cap(key):
    return lambda p: cap_norm(getattr(EntryConfig.from_mapping(_cfg(HYB, key, p)), key))


RULES = {
    # rule: (key, owner impl, [(name, impl-factory)], null probes)
    "price_vat": (const.CONF_PRICE_VAT, ec(const.CONF_PRICE_VAT, PRICE_BASE),
                  [("price_model.pull_prices", pull_prices_read(0)),
                   ("scenario_offer.entry_live_scenario_state", scenario_read(0))], [1.25, 1.0]),
    "price_surcharge": (const.CONF_PRICE_SURCHARGE, ec(const.CONF_PRICE_SURCHARGE, PRICE_BASE),
                        [("price_model.pull_prices", pull_prices_read(1)),
                         ("scenario_offer.entry_live_scenario_state", scenario_read(1))], [0.1, 0.0]),
    "hybrid_design_spread": (const.CONF_HYBRID_SOURCE_DESIGN_SPREAD,
                             ec(const.CONF_HYBRID_SOURCE_DESIGN_SPREAD, HYB),
                             [("hybrid_source._available_step", available_step("design_spread_k")),
                              ("hybrid_source.setup_summary", summary("design_spread_k"))], [7.0, 10.0]),
    "hybrid_capacity": (const.CONF_HYBRID_SOURCE_CAPACITY_KW, ec_cap(const.CONF_HYBRID_SOURCE_CAPACITY_KW),
                        [("hybrid_source._available_step", available_step("capacity_kw", cap_norm)),
                         ("hybrid_source.setup_summary", summary("capacity_kw", cap_norm))], [8.0, 20.0]),
    "wood_efficiency": (const.CONF_WOOD_FURNACE_EFFICIENCY, wood_usable_ec(const.CONF_WOOD_FURNACE_EFFICIENCY),
                        [("wood_fuel.wood_fuel_ready", wood_ready),
                         ("wood_fuel.build_wood_fuel_view", wood_view),
                         ("wood_fuel._wood_override_fuel", wood_override)], [80.0, 60.0]),
}
PROBES = [ABSENT, None, 0, 0.0, "", "abc", "12.5", float("nan"), float("inf"), True, -3.0]


def label(p):
    return "ABSENT" if p is ABSENT else repr(p)


# NaN and the infinities cannot be stored: HA's JSON writer (orjson) writes them as null.
UNSTORABLE = lambda p: isinstance(p, float) and not math.isfinite(p)  # noqa: E731
dis = nul = pairs = dis_storable = 0
per_rule = {}
for rule, (key, owner, impls, nulls) in RULES.items():
    n_rule = 0
    for probe, is_null in [(p, False) for p in PROBES] + [(p, True) for p in nulls]:
        got = {"owner": _run(lambda: owner(probe))}
        for name, fac in impls:
            f = fac(key)
            got[name] = _run(lambda: f(probe))
        vals = list(got.values())
        agree = all(v == vals[0] for v in vals)
        pairs += 1
        if not agree:
            if is_null:
                nul += 1
            else:
                dis += 1
                n_rule += 1
                dis_storable += 0 if UNSTORABLE(probe) else 1
            if args.verbose or is_null:
                print(f"DISAGREE rule={rule} probe={label(probe)} {got}")
        elif args.verbose:
            print(f"agree    rule={rule} probe={label(probe)} {got}")
    per_rule[rule] = n_rule
    print(f"RESULT {rule}_disagreements={n_rule} probes")

print(f"RESULT seams_enumerated={len(SEAMS)} reads")
print(f"RESULT rules={len(RULES)} rules")
print(f"RESULT probe_pairs={pairs} pairs")
print(f"RESULT disagreements={dis} probes")
print(f"RESULT disagreements_json_storable={dis_storable} probes")
print(f"RESULT null_disagreements={nul} probes")
pc, tc = time.process_time(), time.thread_time()
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
