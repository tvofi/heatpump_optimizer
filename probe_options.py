"""The three findings' counters over the real options flow. Run: PYTHONPATH=tests/hastub:. python probe_options.py"""
import asyncio, sys, types
sys.path.insert(0, "."); sys.path.insert(0, "tests"); sys.path.insert(0, "tests/hastub")
import voluptuous as vol
from homeassistant.helpers import selector
from custom_components.heatpump_optimizer import config_flow as cf, const as c
MONEY = tuple(getattr(c,"CONF_"+n) for n in "PRICE_SURCHARGE WOOD_PRICE_SEK_M3 HYBRID_SOURCE_COST CYCLING_COST COMPRESSOR_REPLACEMENT_COST PEAK_TARIFF_PRICE GRID_FEE_FIXED CONTRACT_FIXED_PRICE SCENARIO_FLAT_PRICE SCENARIO_OFFSET PV_EXPORT_PRICE".split())
rows = {r.key: r for r in cf._OPTION_FIELDS}
def hass(cur):
    h = types.SimpleNamespace(); h.config = types.SimpleNamespace(currency=cur, latitude=60., longitude=15.)
    h.states = types.SimpleNamespace(get=lambda e: None, async_all=lambda *a: []); h.data = {}
    return h
def widget(r, h, cur):
    w = r.widget
    return w.of(h, cur) if hasattr(w, "of") else w
def money(cur):
    h = hass(cur); bad = []; ranges = {}
    for k in MONEY:
        cfg = widget(rows[k], h, {}).config
        ranges[k] = (cfg["min"], cfg["max"], cfg.get("unit_of_measurement"))
        if cur not in str(cfg.get("unit_of_measurement")): bad.append(k)
    return bad, ranges
def is_text(r):
    return r.widget is str or isinstance(r.widget, selector.TextSelector)
import logging; logging.disable(50)
MAP = "-7 7\n35 2.5 4.5\n50 2.0 3.5"
SEED = {c.CONF_DHW_WINDOWS_DAY[i]: "06:00-08:00" for i in range(7)}
SEED |= {c.CONF_DHW_WINDOWS:"05:00-07:00",c.CONF_HOLIDAY_DHW_WINDOWS:"08:00-10:00",c.CONF_COP_MAP:"",c.CONF_PEAK_TARIFF_MONTHS:"nov-mar",c.CONF_PEAK_TARIFF_HOURS:"07:00-19:00",
 c.CONF_SILENT_MODE_WINDOWS:"22:00-06:00",c.CONF_SILENT_MODE_FRACTION:0.6,c.CONF_GRID_FEE_RULES:""}
_emptied = getattr(cf, "_store_emptied", lambda f, s, c, r: f)
_blank = lambda f, s, c: _emptied(f, s, c, c)
def flat(schema):
    for m, v in schema.schema.items():
        inner = getattr(v, "schema", None)
        if isinstance(inner, vol.Schema): yield from flat(inner)
        else: yield m
def submit(step, stored, drop, h):
    """What Home Assistant hands the step: the browser's post through the page's own schema."""
    sch = cf._page_schema(step, stored, h, include_after_save=False)
    def fill(s):
        out = {}
        for m, v in s.schema.items():
            inner = getattr(v, "schema", None)
            if isinstance(inner, vol.Schema): out[str(m)] = fill(inner); continue
            if str(m) == drop: continue
            d = m.default() if m.default is not vol.UNDEFINED else (m.description or {}).get("suggested_value")
            if d not in (None, ""): out[str(m)] = d      # a browser leaves an empty box out
        return out
    post = fill(sch)
    def through(s, p):
        out = dict(p)
        for m, v in s.schema.items():
            k = str(m); inner = getattr(v, "schema", None)
            if isinstance(inner, vol.Schema): out[k] = through(inner, p.get(k, {}))
            elif k not in p and m.default is not vol.UNDEFINED: out[k] = m.default()
        return out
    return through(sch, post)
async def after(step, stored, drop, h):
    entry = types.SimpleNamespace(options=dict(stored), data={}, entry_id="e", unique_id=None, title="t")
    flow = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow); flow._entry = entry; flow.hass = h
    posted = submit(step, stored, drop, h)
    errs, saved = await cf._SAVES[step](flow, step, _blank(cf._flatten_section_input(posted), step, stored), stored)
    if errs: return errs, None
    saved = cf._omit_unstored_defaults(cf._omit_unstored_computed(saved, stored, h), stored)
    return {}, {**stored, **saved}
async def text():
    h = hass("SEK"); stuck = []; keys = []; errs = {}; moved = []
    for r in cf._OPTION_FIELDS:
        if not is_text(r) or r.step == "modbus_prefill": continue
        keys.append(r.key)
        stored = {**SEED, r.key: SEED.get(r.key) or {c.CONF_COP_MAP: MAP, c.CONF_GRID_FEE_RULES: "06:00-22:00 = 0.5"}.get(r.key, "topic/x")}
        e, got = await after(r.step, stored, r.key, h)
        if e: errs[r.key] = e
        if e or got.get(r.key): stuck.append(r.key)
        e, got = await after(r.step, stored, None, h)       # untouched page
        if e or got != stored: moved.append((r.key, e or {k: v for k, v in got.items() if stored.get(k, 0) != v}))
    return keys, stuck, errs, moved
def noop():
    """An entry that stores nothing: an untouched page writes nothing."""
    out = {}
    h = hass("SEK")
    for s in cf._SAVES:
        e, got = asyncio.run(after(s, {}, None, h))
        if e or got: out[s] = e or got
    return out
def split():
    bad = []
    for s in cf._SAVES:
        seen, last = [], None
        for r in (r for r in cf._OPTION_FIELDS if r.step == s):
            if r.group != last:
                if r.group in seen: bad.append((s, r.group, r.key))
                seen.append(r.group); last = r.group
    return bad
for cur in ("SEK", "HUF"):
    b, rg = money(cur); print(cur, "without unit", len(b), b)
    if cur == "HUF": print(rg)
k, s, e, m = asyncio.run(text())
print("text", len(k), "not clearable", len(s), "clears:", [x for x in k if x not in s], "errs", e); print("untouched moves", m)
print("noop", noop()); print("table-split groups", split())

async def reveal():
    """Null: turning the per-day switch on keeps day texts the form never showed."""
    h=hass("SEK"); st={**SEED, c.CONF_DHW_WINDOWS_BY_DAY: False}
    p=cf._flatten_section_input(submit("hot_water", st, None, h)); p[c.CONF_DHW_WINDOWS_BY_DAY]=True
    fl=cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow); fl._entry=types.SimpleNamespace(options=st,data={}); fl.hass=h
    e,sv=await cf._SAVES["hot_water"](fl,"hot_water",_blank(p,"hot_water",st),st); g={**st,**sv}
    return e, sum(bool(g[k]) for k in c.CONF_DHW_WINDOWS_DAY)
print("reveal keeps days (want 7)", asyncio.run(reveal()))
print("no hot water, windows cleared, stores", asyncio.run(after("hot_water", {}, c.CONF_DHW_WINDOWS, hass("SEK"))))
print("unit-less number rows", [r.key for r in cf._OPTION_FIELDS if isinstance(r.widget, selector.NumberSelector) and not r.widget.config.get("unit_of_measurement")])
def runs():
    out=[]
    for s in ("entities","entities_metering","hot_water_tank"):
        cur={c.CONF_SPACE_SETPOINT_ENTITY:"number.x",c.CONF_SPACE_SETPOINT_UNIT:"flow",c.CONF_HEAT_PUMP_SWITCH_ENTITY:"switch.x"}
        out.append((s,{g:[r.key for r in cf._page_rows(s,cur) if r.group==g] for g in dict.fromkeys(r.group for r in cf._page_rows(s,cur))}))
    return out
for s,g in runs(): print(s, {k:len(v) for k,v in g.items()})

def fill(s, change):
    """The browser on a shown form: its values with ``change`` typed (None empties), then the schema."""
    out = {}
    for m, v in s.schema.items():
        inner = getattr(v, "schema", None); k = str(m)
        if isinstance(inner, vol.Schema): out[k] = fill(inner, change); continue
        d = m.default() if m.default is not vol.UNDEFINED else (m.description or {}).get("suggested_value")
        d = change.get(k, d)
        if d not in (None, ""): out[k] = d
        elif m.default is not vol.UNDEFINED: out[k] = m.default()
    return out
async def walk(step, stored, *changes):
    """Forms and submits through the real ``_page``; the options after the last save, or its errors."""
    flow = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
    flow._entry = types.SimpleNamespace(options=dict(stored), data={}, entry_id="e", unique_id=None, title="t")
    flow.hass = hass("SEK"); got = {}
    flow.async_show_form = lambda **k: k
    async def save(saved, step_id): got.update(saved); return "saved"
    flow._save_or_menu = save
    r = await flow._page(step, None)
    for ch in changes: r = await flow._page(step, fill(r["data_schema"], ch))
    return {**stored, **cf._omit_unstored_defaults(got, stored)} if r == "saved" else r["errors"]
W, BY, HOL, DAYS = c.CONF_DHW_WINDOWS, c.CONF_DHW_WINDOWS_BY_DAY, c.CONF_HOLIDAY_DHW_WINDOWS, c.CONF_DHW_WINDOWS_DAY
on, off = {**SEED, BY: True}, {**SEED, BY: False}
days = lambda g: sum(bool(g[k]) for k in DAYS)
go = lambda *a: asyncio.run(walk(*a))
print("refused: off, then on again, days kept (want 7):", days(go("hot_water", on, {BY: False, W: "junk"}, {BY: True, W: "05:00-07:00"})))
print("refused: on, then Monday emptied (want ''):", repr(go("hot_water", off, {BY: True, W: "junk"}, {W: "05:00-07:00", DAYS[0]: None})[DAYS[0]]))
print("refused: windows emptied, other field fixed (want ''):", repr(go("hot_water", on, {W: None, HOL: "junk"}, {HOL: "08:00-10:00"})[W]))
def numbers():
    """Every number row that is only suggested: stored, emptied, read back."""
    wood = {c.CONF_WOOD_FURNACE_ENABLED: True}; out = {}
    room = lambda kind: {f"room_source_{s}_{k}": v for s in "ab" for k, v in (("kind", kind), ("surface_entity", f"sensor.{s}"), ("power_entity", f"sensor.p{s}"), ("flag_entity", f"binary_sensor.{s}"))}
    seeds = [{**wood, **room("masonry")}, room("air-to-air"), {c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_HYBRID_SOURCE_CAPACITY_KW: 10.0}]
    for r in cf._OPTION_FIELDS:
        if not (r.default is cf._SUGGESTED or isinstance(r.default, cf._Suggested)): continue
        cfg = getattr(widget(r, hass("SEK"), {}), "config", {}) or {}
        if "min" not in cfg: continue
        v = (cfg["min"] + cfg["max"]) / 2
        st = next(({**s, r.key: v} for s in seeds if r in cf._page_rows(r.step, {**s, r.key: v})), None)
        got = go(r.step, st, {r.key: None}) if st else {}
        same = go(r.step, st, {}) if st else {}
        state = "not shown" if not st else f"refused {got}" if r.key not in got else "kept" if got[r.key] == v else "emptied"
        if st and same.get(r.key) != v: state += " UNTOUCHED MOVED"
        out.setdefault((r.step, state), []).append(r.key)
    return out
for k, v in numbers().items(): print("number", *k, len(v), v if k[0] == "building" else "")
st = {c.CONF_WOOD_FURNACE_ENABLED: False, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top"}
print("entity slot under a switch turned on (stored sensor.top):", go("building", st, {c.CONF_WOOD_FURNACE_ENABLED: True}).get(c.CONF_WOOD_TANK_TOP_ENTITY))
