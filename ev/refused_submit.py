"""Refused submit, then a second submit on the re-rendered form, through the real _page."""
import asyncio, io, contextlib, types, sys
sys.path.insert(0, "."); sys.path.insert(0, "tests"); sys.path.insert(0, "tests/hastub")
with contextlib.redirect_stdout(io.StringIO()):
    import probe_options as p
import voluptuous as vol
cf, c = p.cf, p.c


def fill(s, change):
    """The browser: shown values, with ``change`` typed (None empties the field), then the schema."""
    out = {}
    for m, v in s.schema.items():
        inner = getattr(v, "schema", None); k = str(m)
        if isinstance(inner, vol.Schema):
            out[k] = fill(inner, change); continue
        d = m.default() if m.default is not vol.UNDEFINED else (m.description or {}).get("suggested_value")
        if k in change: d = change[k]
        if d is not None and d != "": out[k] = d
        elif m.default is not vol.UNDEFINED: out[k] = m.default()
    return out


async def walk(step, stored, *changes):
    flow = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
    flow._entry = types.SimpleNamespace(options=dict(stored), data={}, entry_id="e", unique_id=None, title="t")
    flow.hass = p.hass("SEK"); got = {}
    flow.async_show_form = lambda **k: k
    async def save(saved, step_id): got.update(saved); return "saved"
    flow._save_or_menu = save
    r = await flow._page(step, None)
    for ch in changes:
        shown = [str(m) for m in p.flat(r["data_schema"])]
        days = sum(k in shown for k in c.CONF_DHW_WINDOWS_DAY)
        r = await flow._page(step, fill(r["data_schema"], ch))
        print("   form showed", days, "day rows ->", r if r == "saved" else r["errors"])
        if r == "saved": break
    return {**stored, **cf._omit_unstored_defaults(got, stored)}

DAYS = c.CONF_DHW_WINDOWS_DAY; W = c.CONF_DHW_WINDOWS; BY = c.CONF_DHW_WINDOWS_BY_DAY
on = {**p.SEED, BY: True}; off = {**p.SEED, BY: False}
def days(g): return sum(bool(g.get(k)) for k in DAYS)
print("A stored on; refused submit turns it off, second turns it on again")
print("   days kept:", days(asyncio.run(walk("hot_water", on, {BY: False, W: "junk"}, {BY: True, W: "05:00-07:00"}))), "of 7")
print("B stored off; refused submit turns it on, second empties Monday")
g = asyncio.run(walk("hot_water", off, {BY: True, W: "junk"}, {W: "05:00-07:00", DAYS[0]: None}))
print("   Monday stored:", repr(g[DAYS[0]]), "(wanted '')")
print("C clear windows, other field refused, then fixed without retyping")
g = asyncio.run(walk("hot_water", on, {W: None, c.CONF_HOLIDAY_DHW_WINDOWS: "junk"}, {c.CONF_HOLIDAY_DHW_WINDOWS: "08:00-10:00"}))
print("   windows stored:", repr(g[W]), "(wanted '')")
