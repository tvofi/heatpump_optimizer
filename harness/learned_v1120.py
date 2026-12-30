"""learned_v1120.py write|read|again <file>; cwd = tree. As learned_upgrade.py, for the release that kept its learning on the coordinator itself.
write (v11.2.0): learned state set and saved by the release's own savers. read (head): real migration, stores loaded, saved. again (v11.2.0): after a downgrade."""
import sys, asyncio, json, logging, types, dataclasses as dc, math
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
logging.disable(logging.CRITICAL)
mode, path = sys.argv[1:3]
import homeassistant.helpers.storage as st
from harness import FakeEntry, FakeHass
import heatpump_optimizer as pkg
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
B = {"dhw_enabled": True, "solar_aperture_learning_enabled": True, "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o", "heat_pump_power_entity": "sensor.p",
     "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "dhw_tank_temp_entity": "sensor.d", "buffer_tank_temp_entity": "sensor.b"}
Z = {"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.l"}
T3 = {"zone_groups": [{"group_id": g, "label": g.upper(), "rooms": []} for g in "abc"]}
K = {"dhw_combi_tank_enabled": True}
H = {"plain": B, "plain, three zones": {**B, **T3}, "no valve, two zones": {**B, "mixing_valve_mode": "none", **Z}}
for t in ("internal_coil", "tank_in_tank", "custom"): H["combi " + t] = {**B, **K, "dhw_combi_tank_type": t}; H["combi " + t + ", two zones"] = {**B, **K, **Z, "dhw_combi_tank_type": t}
H["combi, type unset, three zones"] = {**B, **K, **T3}
def own(c): return getattr(c, '_learned', None) or c
def get(o, *names):
    for n in names:
        if hasattr(o, n): return getattr(o, n)
def reads(c):
    l = own(c); p = c._thermal_params; d = c._dhw_learner
    ap = get(l, 'solar_aperture', '_solar_aperture')
    return {'house UA': p.heat_loss_coefficient, 'house scale': get(l, 'house_heat_loss_scale', '_house_heat_loss_scale'), 'cop scale': get(l, 'cop_scale', '_cop_scale'), 'cop nominal': p.cop_nominal, 'aperture': (ap['n'], ap['scale']), 'house n': get(l, 'house_heat_loss_samples', '_house_heat_loss_samples'),
            'cop n': get(l, 'cop_samples', '_cop_samples'), 'buffer n': get(l, 'buffer_cooling_samples', '_buffer_cooling_samples'), 'buffer UA per kWh': p.buffer_tank_heat_loss_coefficient / max(p.buffer_tank_thermal_mass, 1e-9),
            'dhw n': d.standby.samples if hasattr(d, 'standby') else None, 'one_store': getattr(p, 'one_store', getattr(p, 'combi_tank_active', None)), 'zones': len(getattr(p, 'zone_groups', ()) or ())}
async def stores(c, op):
    names = {'save': ('_async_save_thermal_learning', 'async_save', 'async_save_profile'), 'load': ('_async_load_thermal_learning', 'async_load', 'async_load_profile')}[op]
    for o in {id(x): x for x in (own(c), c._dhw_learner)}.values():
        for n in names:
            if callable(f := getattr(o, n, None)): await f()
def flat(x, p=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, p + '/' + str(k))
    else: yield p, x
disk = lambda: {k: dict(flat(json.loads(v) if isinstance(v, (str, bytes)) else v)) for k, v in st._DISK.items()}
rnd = lambda r: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}
if mode == 'write':
    out = {}
    for n, h in H.items():
        st._DISK.clear(); c = Coord(FakeHass({}), FakeEntry(data=dict(h), options={}, entry_id='u')); l = own(c)
        c._house_heat_loss_scale = 1.3; c._apply_cop_scale(1.15); c._solar_aperture.update(n=300.0, scale=0.6)
        c._house_heat_loss_samples = c._cop_samples = c._buffer_cooling_samples = 300
        s = getattr(c._dhw_learner, 'standby', None)
        if s is not None: s.apply(s.rate * 1.5); s.samples = 300
        asyncio.run(stores(c, 'save')); out[n] = dict(cfg=h, disk=dict(st._DISK), reads=reads(c)); print(n, sorted(st._DISK), rnd(out[n]['reads']))
    json.dump(out, open(path, 'w'))
else:
    D = json.load(open(path)); crash = 0
    for n, r in D.items():
        st._DISK.clear(); st._DISK.update(r['disk'] if mode == 'read' else r['disk2'])
        if mode == 'read':
            h = types.SimpleNamespace(config_entries=types.SimpleNamespace(async_update_entry=lambda e, **k: [setattr(e, a, b) for a, b in k.items()]), data={})
            async def job(f, *a): return f(*a)
            h.async_add_import_executor_job = h.async_add_executor_job = job
            e = types.SimpleNamespace(version=7, minor_version=3, data=dict(r['cfg']), options={}, entry_id='u', title='t'); assert asyncio.run(pkg.async_migrate_entry(h, e)); r['cfg2'] = {**e.data, **e.options}
        before = disk()
        try:
            c = Coord(FakeHass({}), FakeEntry(data=dict(r['cfg2']), options={}, entry_id='u')); asyncio.run(stores(c, 'load')); now = reads(c); asyncio.run(stores(c, 'save'))
        except Exception as x: crash += 1; print('CRASH', n, repr(x)[:300]); continue
        r['disk2'] = dict(st._DISK); after = disk()
        print('##', n, '\n  was', rnd(r['reads']), '\n  now', rnd(now))
        for k in before:
            print('  store', k, 'gone or changed', {q: (v, after.get(k, {}).get(q, '<gone>')) for q, v in before[k].items() if 'updated_at' not in q and after.get(k, {}).get(q, '<gone>') != v})
    json.dump(D, open(path, 'w')); print('crashes', crash)
