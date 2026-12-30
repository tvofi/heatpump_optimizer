"""learned_upgrade.py write|read|again <file>; cwd = tree. write (old release): four houses with learned state, saved by the release itself.
read (head): the real entry migration, the stores loaded, learned values in force, then a save. again (old release): the same stores after a downgrade."""
import sys, asyncio, json, math, logging, types, dataclasses as dc
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
logging.disable(logging.CRITICAL)
mode, path = sys.argv[1:3]
import homeassistant.helpers.storage as st
from harness import FakeEntry, FakeHass
import heatpump_optimizer as pkg
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
B = {"dhw_enabled": True, "solar_aperture_learning_enabled": True, "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o", "heat_pump_power_entity": "sensor.p",
     "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "dhw_tank_temp_entity": "sensor.d", "buffer_tank_temp_entity": "sensor.b"}
HOUSES = {"plain": B, "plain, no valve, two zones": {**B, "mixing_valve_mode": "none", "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.l"},
          "combi coil": {**B, "dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "internal_coil", "combi_potable_volume_l": 40.0},
          "combi, rate entered": {**B, "dhw_combi_tank_enabled": True, "buffer_cooling_rate": 0.3},
          "combi, two zones": {**B, "dhw_combi_tank_enabled": True, "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.l"}}
def L(c): return c._learned
def reads(c):
    p = c._ctx._thermal_params; o = {f.name: round(float(v), 6) for f in dc.fields(p) if isinstance(v := getattr(p, f.name), (int, float)) and not isinstance(v, bool) and math.isfinite(v)}
    l = L(c); o['house samples'] = l.house_heat_loss_samples; o['cop samples'] = l.cop_samples
    d = c._dhw_learner.standby; o['dhw standby rate'] = round(d.rate, 6); o['dhw standby samples'] = d.samples
    for n in ('buffer_cooling_samples', 'buffer_samples'):
        if hasattr(l, n): o[n] = getattr(l, n)
    b = getattr(l, 'buffer_standby', None) or getattr(l, 'buffer_cooling', None)
    if b is not None: o['buffer learner'] = str({k: round(v, 5) if isinstance(v, float) else v for k, v in vars(b).items() if isinstance(v, (int, float))})
    return o
async def stores(c, op):
    l = L(c)
    for obj in (l, c._dhw_learner):
        for n in dir(obj):
            if n in (('async_save', 'async_save_profile') if op == 'save' else ('async_load', 'async_load_profile')): await getattr(obj, n)()
def flat(x, p=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, p + '/' + str(k))
    else: yield p, x if not isinstance(x, str) or not x.startswith(('{', '[')) else x
def disk(): return {k: (json.loads(v) if isinstance(v, (str, bytes)) else v) for k, v in st._DISK.items()}
if mode == 'write':
    out = {}
    for n, h in HOUSES.items():
        st._DISK.clear(); c = Coord(FakeHass({}), FakeEntry(data=dict(h), options={}, entry_id='u')); l = L(c)
        l._apply_house_scale(1.3); l._apply_cop_scale(1.15); l.solar_aperture.update(n=300.0, scale=0.6); l.house_heat_loss_samples = l.cop_samples = 300
        t = c._dhw_learner.standby; t.apply(t.rate * 1.5); t.samples = 300
        extra = []
        for k in ('buffer_cooling', 'buffer_standby', '_buffer_learner', 'buffer'):
            if hasattr(l, k): extra.append(k)
        r = c._ctx._thermal_params.buffer_tank_heat_loss_coefficient
        asyncio.run(stores(c, 'save')); out[n] = dict(cfg=h, disk={k: v for k, v in st._DISK.items()}, reads=reads(c)); print(n, 'learned; buffer names', extra, 'stores', sorted(st._DISK))
    json.dump(out, open(path, 'w'))
else:
    D = json.load(open(path))
    for n, r in D.items():
        st._DISK.clear(); st._DISK.update(r['disk'] if mode == 'read' else r['disk2'])
        if mode == 'read':
            h = types.SimpleNamespace(config_entries=types.SimpleNamespace(async_update_entry=lambda e, **k: [setattr(e, a, b) for a, b in k.items()]), data={})
            async def job(f, *a): return f(*a)
            h.async_add_import_executor_job = job; h.async_add_executor_job = job
            e = types.SimpleNamespace(version=7, minor_version=3, data=dict(r['cfg']), options={}, entry_id='u', title='t'); assert asyncio.run(pkg.async_migrate_entry(h, e)); cfg = {**e.data, **e.options}; r['cfg2'] = cfg
        else: cfg = r['cfg2']
        before = {k: dict(flat(v)) for k, v in disk().items()}
        try:
            c = Coord(FakeHass({}), FakeEntry(data=dict(cfg), options={}, entry_id='u')); asyncio.run(stores(c, 'load')); now = reads(c); asyncio.run(stores(c, 'save'))
        except Exception as x: print('CRASH', n, repr(x)); raise
        r['disk2'] = dict(st._DISK); after = {k: dict(flat(v)) for k, v in disk().items()}
        print('##', n); print('  in force:', {k: (v, now.get(k)) for k, v in r['reads'].items() if now.get(k) != v})
        for k in before:
            a = after.get(k, {}); ch = {q: (v, a.get(q, '<gone>')) for q, v in before[k].items() if a.get(q, '<gone>') != v}
            print('  store', k, 'changed', dict(list(ch.items())[:14]), 'new', sorted(set(a) - set(before[k]))[:10])
    json.dump(D, open(path, 'w'))
