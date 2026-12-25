"""Spike: building page offers the valve outlet probe without wood. PYTHONPATH=tests/hastub:tests:custom_components:proto"""
import asyncio, itertools, sys, types; from datetime import datetime, timezone; sys.dont_write_bytecode = True
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const as c, external_heat as eh, flow_anchor as fa, pump_arbiter as pa, wood_fuel as wf
K, M, W, H = c.CONF_VALVE_OUTLET_TEMP_ENTITY, c.CONF_MIXING_VALVE_MODE, c.CONF_WOOD_FURNACE_ENABLED, c.CONF_HOUSE_SUPPLY_TEMP_ENTITY; AS_IS = cf._OPTION_FIELDS; row = next(r for r in AS_IS if r.key == K); thr = lambda x: cf.mixing_valve.is_throttling(x.get(M)); one = lambda r, **kw: r._replace(**kw)  # _F is a NamedTuple
MOVED = tuple(one(r, group="valve", when=lambda x: wf.wood_furnace_on(x) or thr(x)) if r is row else r for r in AS_IS)
at = max(i for i, r in enumerate(AS_IS) if r.step == "building" and r.group == "valve") + 1; TWO = AS_IS[:at] + (one(row, group="valve", when=lambda x: thr(x) and not wf.wood_furnace_on(x)),) + AS_IS[at:]
def flow(opts):
    hass, e = FakeHass(), FakeEntry(data={"name": "x"}, options=dict(opts), entry_id="e"); hass.config_entries.entries.append(e)
    f = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass = hass; return f, e
async def page(f, step="building"):  # {key: (section, shown value)}
    out = {}
    for k, v in (await getattr(f, "async_step_" + step)(None))["data_schema"].schema.items():
        inner = getattr(v, "schema", None)
        for m, sec in ([(m, str(k)) for m in inner.schema] if hasattr(inner, "schema") else [(k, None)]):
            d = getattr(m, "default", None); d = d() if callable(d) else None
            out.setdefault(str(m), []).append((sec, (getattr(m, "description", None) or {}).get("suggested_value", d)))
    assert all(len(v) == 1 for v in out.values()), "a key rendered twice"
    return {k: v[0] for k, v in out.items()}
async def accepts(opts, ans):  # would the real flow manager's schema validation take this submit?
    s = (await flow(opts)[0].async_step_building(None))["data_schema"]; where = {str(m): str(k) for k, v in s.schema.items() if hasattr(getattr(v, "schema", None), "schema") for m in v.schema.schema}
    nest = {sec: {} for sec in where.values()}; [(nest[where[k]] if k in where else nest).__setitem__(k, v) for k, v in ans.items()]
    try: return bool(s(nest))
    except cf.vol.Invalid as err: return f"no ({err})"
async def save(opts, ans, step="building"):
    f, e = flow(opts); await page(f, step); r = await getattr(f, "async_step_" + step)(dict(ans))
    assert not r.get("errors"), r["errors"]; return dict(e.options), f
async def checks(label, rows):
    cf._OPTION_FIELDS = rows; say, V, out = lambda n, t: print(f"[{n}] {label}: {t}"), {M: "manual"}, {K: "sensor.outlet"}
    shown = K in await page(flow(V)[0]); got, f = await save(V, {**V, **out})
    say(1, f"valve house shown={shown} saved={got.get(K)!r} reopened={(await page(f)).get(K)}"); say(1, f"shown schema accepts that submit={await accepts(V, {**V, **out})}")
    got, _ = await save(V, {H: "sensor.house_supply"}, "entities_metering")
    say(2, f"house supply without flow meter: key in options={H in got} value={got.get(H)!r}")
    res = {}
    for n, name, cfg in ((3, "no valve no wood", {M: "none"}), (4, "wood no valve", {M: "none", W: True}), (4, "wood with valve", {**V, W: True})):
        p = await page(flow(cfg)[0]); ans = {k: v for k, (_, v) in p.items() if v is not None}
        res[name] = (await save(cfg, ans))[0]; say(n, f"{name} shown={K in p} saved={sorted(res[name].items())}")
        if n == 4: say(7, f"{name} section={p[K][0]}")
    f, e = flow({}); first = K in await page(f); await f.async_step_building({**V}); later = K in await page(f)
    say(5, f"mode first chosen: shown on that display={first} on next opening={later} stored={dict(e.options).get(K, 'absent')!r}")
    got, _ = await save({**V, **out}, V); say(6, f"submit without the field: stored={got.get(K, 'absent')!r}"); return res
async def main():
    a = await checks("AS IS", AS_IS); cf._OPTION_FIELDS = MOVED; print("[7] one moved row: wood house section=", (await page(flow({W: True})[0]))[K][0], "-> rejected, using TWO ROWS", sep="")
    b = await checks("PROPOSED (two rows)", TWO)
    print("[3/4] saved options equal before/after:", {n: a[n] == b[n] for n in a}); base, cfg = {M: "manual"}, {M: "manual", K: "sensor.outlet"}
    print(f"[8] wood_fuel_sek_per_kwh without={wf.wood_fuel_sek_per_kwh(base)} with={wf.wood_fuel_sek_per_kwh(cfg)}")
    def run(outlet, top):
        d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
        return vars(d.update(eh.ExternalHeatObservation(now=datetime(2026, 1, 1, tzinfo=timezone.utc), override=True, outlet_temp=outlet, hp_tank_temp=30.0, wood_top=top, space_demand_kw=3.0)))
    print(f"[8] detector wood_top=None, outlet set vs unset equal={run(40.0, None) == run(None, None)}; control wood_top=60 equal={run(40.0, 60.0) == run(None, 60.0)}")
    keys, bad, n = fa.FLOW_INLET_KEYS, [], 0
    for unit, read in itertools.product(("flow", "return"), itertools.product((0, 1), repeat=len(keys))):
        conf = {k: f"sensor.s{i}" for i, k in enumerate(keys)} | {c.CONF_SPACE_SETPOINT_UNIT: unit}
        hass = FakeHass({f"sensor.s{i}": FakeState(str(31 + i), attributes={"unit_of_measurement": "°C"}) for i in range(len(keys)) if read[i]})
        val = pa._flow_inlet_c(types.SimpleNamespace(hass=hass, config=conf)); n += 1
        if (val == 31 + keys.index(K)) != (unit == "flow" and read[keys.index(K)] == 1 and not any(read[:keys.index(K)])): bad.append((unit, read, val))
    print(f"[8] FLOW_INLET_KEYS={list(keys)}\n[8] {n} combinations: outlet rung used only when HP return, buffer tank, floor return all unread (never for a return target): {not bad} {bad[:3]}")
asyncio.run(main())
