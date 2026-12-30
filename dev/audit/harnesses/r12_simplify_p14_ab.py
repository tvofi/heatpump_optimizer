#!/usr/bin/env python3
"""R12-SIMPLIFY-P14: every rule the group folded, driven with the same inputs in a base tree and in this one.

The config, form and service rules decide by the stored settings alone, so the
inputs are enumerated, not sampled: each parsed option with each kind of wrong
value, every price source and entity against every other, every scenario
against every other, each heat-curve output on and off, and each pair of
values a form can compare. Rows that differ are printed.

Metrics, per rule:
  RESULT <rule>_rows=<n>
  RESULT <rule>_differ=<n>

Command:
  python3 dev/audit/harnesses/r12_simplify_p14_ab.py --base <ref>
``--base HEAD`` is the null control: every ``_differ`` reads 0.
"""
from __future__ import annotations

import argparse
import asyncio
import dataclasses
import itertools
import json
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)


def measure(tree: Path) -> dict:
    """Every rule's answers in ``tree``, by input."""
    sys.path[:0] = [str(tree / p) for p in ("tests/hastub", "custom_components", "tests")]
    from harness import FakeHass, FakeState
    from heatpump_optimizer import assistant as a, config_flow as cf, const as c, draw_range as dr, drift
    from heatpump_optimizer import entry_config as ec, heat_curve as hc, inputs as inp, scenario_offer as so
    from heatpump_optimizer import services as sv

    out = {}
    bad=("abc",None,[12],{"v":12},"12",12,1.5,True,"")
    names=[f.name for f in dataclasses.fields(ec.EntryConfig) if f.metadata]
    def rep(s):
        if hasattr(ec,"stored_repairs"): r=ec.stored_repairs(s); return r, ec.repaired(s,r)
        r={**ec.number_repairs(s),**ec.choice_repairs(s)}; return r, ec.repaired_numbers(s,r)
    out["repairs"]={f"{n}|{b!r}":repr(rep({n:b})) for n in names for b in bad}
    slots=[c.CONF_ECL110_DISPLACE_SET_TOPIC,c.CONF_ECL110_COMMAND_TOPIC,c.CONF_HEAT_CURVE_DISPLACE_ENTITY,c.CONF_ECL110_STATE_TOPIC]
    out["commanded"]={repr(m):hc.commanded({s:"number.x" for s,b in zip(slots,m) if b}) for m in itertools.product((0,1),repeat=4)}
    rows=[{"start":f"2026-12-19T{h:02d}:00:00+00:00","value":1.0} for h in range(24)]
    hass=FakeHass({"sensor.ok":FakeState("1.0",attributes={"unit_of_measurement":"SEK/kWh","raw_today":rows}),"sensor.bad":FakeState("1.0",attributes={"unit_of_measurement":"SEK/kWh"})})
    ents=(None,"sensor.ok","sensor.bad","sensor.gone")
    pc={}
    for src0,e0,src1,e1 in itertools.product(("tibber","entity",None),ents,("tibber","entity",None),ents):
        cur={k:v for k,v in ((c.CONF_PRICE_SOURCE,src0),(c.CONF_PRICE_ENTITY,e0)) if v}
        view={**cur,**({c.CONF_PRICE_SOURCE:src1} if src1 else {}),c.CONF_PRICE_ENTITY:e1}
        f = types.SimpleNamespace(hass=hass)
        pc[repr((src0,e0,src1,e1))]=asyncio.run(cf.HeatPumpOptimizerOptionsFlow._entities_errors(f,view,cur))
    out["price"]=pc
    sc={}
    for on0,s0,t0,e0,s1,t1,e1 in itertools.product((0,1),(c.SCENARIO_SOURCE_EXTERNAL,c.SCENARIO_SOURCE_TEMPLATE),(c.SCENARIO_TEMPLATE_ENTITY,c.SCENARIO_TEMPLATE_FLAT),ents,(c.SCENARIO_SOURCE_EXTERNAL,c.SCENARIO_SOURCE_TEMPLATE),(c.SCENARIO_TEMPLATE_ENTITY,c.SCENARIO_TEMPLATE_FLAT),ents):
        mk=lambda on,s,t,e:{c.CONF_SCENARIO_SAVINGS_ENABLED:bool(on),c.CONF_SCENARIO_SOURCE:s,c.CONF_SCENARIO_TEMPLATE:t,c.CONF_SCENARIO_ENTITY:e,c.CONF_SCENARIO_FLAT_PRICE:1.0,c.CONF_SCENARIO_CURRENCY_FACTOR:1.0}
        sc[repr((on0,s0,t0,e0,s1,t1,e1))]=so.validate_scenario_input(hass,mk(1,s1,t1,e1),mk(on0,s0,t0,e0))
    out["scenario"]=sc
    out["live"]={repr((r0,e0,r1,e1)):inp.live_price_errors(hass,{"r":r1,c.CONF_GRID_FEE_ENTITY:e1},{"r":r0,c.CONF_GRID_FEE_ENTITY:e0},c.CONF_GRID_FEE_ENTITY,lambda m:bool(m.get("r"))) for r0,r1 in itertools.product((0,1),repeat=2) for e0 in ents for e1 in ents}
    vals=(None,True,False,0,1,2,0.0,1.0,1.5,1.0+1e-10,"1","1.0","1.5","01","x","",[1],{"a":1},float("inf"),"sensor.x",10**400)
    def g(fn,*x):
        try: return fn(*x)
        except Exception as e: return "RAISES "+type(e).__name__
    ss=getattr(c,"same_setting",None)
    out["same_flow"]={f"{x!r:.20}|{y!r:.20}":g(ss or cf._same_setting,x,y) for x in vals for y in vals}
    out["same_assistant"]={f"{x!r:.20}|{y!r:.20}":g(ss or a._same_value,x,y) for x in vals for y in vals}
    nums=(1,2.5,True,"1",None,float("nan"),float("inf"),10**400,0,-3.0)
    out["drift"]={f"{x!r:.12}{y!r:.12}":repr(g(drift._finite_floats,[x,y]))[:60] for x in nums for y in nums}
    out["floor"]={f"{x!r:.12}":repr(g(dr._stored_floor,{"floor_kw":x,"floor_since":3},0.5,5)) for x in nums}
    def item(mn, mx, st):
        return types.SimpleNamespace(key="k", minimum=mn, maximum=mx, step=st)
    out["number"]={f"{x!r:.12}|{t}":g(a._validate_number,item(*t),x) for x in nums for t in ((0,10,1),(None,None,None),(None,None,0.5))}
    codes=("no_plan","no_prices","boom","","wood_fuel_not_ready","sign_in_refused","solve_failed")
    out["whatif"]={repr(p):sv._simulate_refused({str(i):{"error":x} for i,x in enumerate(p)}).translation_key for n in (1,2,3) for p in itertools.product(codes,repeat=n)}
    out["notrun"]={repr(p):sv.not_run_error({str(i):x for i,x in enumerate(p)}).translation_key for n in (1,2,3) for p in itertools.product(codes,repeat=n)}
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--measure", type=Path)
    args = parser.parse_args()
    if args.measure:
        print(json.dumps(measure(args.measure), default=repr))
        return 0
    if not args.base:
        parser.error("--base is required")
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(
            ["git", "-C", str(ROOT), "archive", args.base, "custom_components", "tests"], check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", tmp], input=archive.stdout, check=True)
        runs = [subprocess.Popen([sys.executable, __file__, "--measure", str(tree)], stdout=subprocess.PIPE, text=True)
                for tree in (Path(tmp), ROOT)]
        texts = [run.communicate()[0] for run in runs]
    base, head = (json.loads(text.splitlines()[-1]) for text in texts)
    for rule, rows in base.items():
        moved = [(key, was, head[rule].get(key)) for key, was in rows.items() if was != head[rule].get(key)]
        for row in moved:
            print("  ", rule, *row, sep=" | ")
        print(f"RESULT {rule}_rows={len(rows)}")
        print(f"RESULT {rule}_differ={len(moved)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
