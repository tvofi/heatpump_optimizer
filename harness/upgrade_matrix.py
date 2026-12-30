"""usage: upgrade_matrix.py dump|migrate|back <file>; cwd = tree. dump (old tree): what an old release plans per stored config.
migrate (head): real async_migrate_entry, twice; back (old tree): what the old release makes of the migrated entry."""
import sys, asyncio, json, itertools, types, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
logging.disable(logging.CRITICAL)
from heatpump_optimizer import thermal_model as tm, const as c
mode, path = sys.argv[1], sys.argv[2]
def cases():
    for flag, valve, buf, dhw, typ, extra in itertools.product((None, False, True), (None, 'smart_write', 'smart_read', 'passive'), (None, 120.0, 500.0),
        (None, True, False), (None, 'internal_coil', 'tank_in_tank', 'custom'),
        ({}, {'wood_furnace_enabled': True, 'wood_tank_volume': 750.0, 'dhw_heated_by_wood_tank': True, 'dhw_wood_coil_enabled': True}, {'two_zone_enabled': True}, {'buffer_max_temperature': 55.0, 'combi_dhw_effectiveness': 0.6}, {'dhw_tank_volume': 300.0, 'dhw_cooling_rate': 0.4, 'buffer_cooling_rate': 0.3, 'dhw_setpoint': 55.0}, {'combi_dhw_effectiveness': '0.7', 'buffer_max_temperature': None})):
        d = dict(extra)
        for k, v in (('dhw_combi_tank_enabled', flag), ('mixing_valve_mode', valve), ('buffer_tank_volume', buf), ('dhw_enabled', dhw), ('dhw_combi_tank_type', typ)):
            if v is not None: d[k] = v
        yield d
def look(cfg):
    p = tm.ThermalParameters.from_config(cfg)
    act = p.one_store if hasattr(p, 'one_store') else getattr(p, 'combi_tank_active', False)
    return dict(combi=bool(act), dhw=bool(p.dhw_enabled), store=bool(p.buffer_is_store), vb=p.buffer_tank_volume, vd=p.dhw_tank_volume,
        ub=p.buffer_tank_heat_loss_coefficient, ud=p.dhw_tank_heat_loss_coefficient, sp=p.dhw_setpoint, mx=p.buffer_max_temp, layout=p.topology_layout, two=bool(p.two_zone_enabled), leg=getattr(p,'legionella_cycle_active',None))
class H:
    def __init__(s):
        s.config_entries = types.SimpleNamespace(async_update_entry=s.upd)
        s.data = {}
    def upd(s, e, **k):
        for a, b in k.items(): setattr(e, a, b)
    async def async_add_import_executor_job(s, f, *a): return f(*a)
    async def async_add_executor_job(s, f, *a): return f(*a)
if mode == 'dump':
    json.dump([dict(cfg=x, old=look(x)) for x in cases()], open(path, 'w'))
elif mode == 'migrate':
    import heatpump_optimizer as pkg
    async def mig(cfg, minor, side):
        e = types.SimpleNamespace(version=7 if minor else 5, minor_version=minor or 1, data=dict(cfg) if side == 'data' else {}, options=dict(cfg) if side == 'options' else {}, entry_id='x', title='t')
        ok = await pkg.async_migrate_entry(H(), e); return ok, e
    rows = json.load(open(path)); bad = {}
    def b(k, r): bad.setdefault(k, []).append(r['cfg'])
    for r in rows:
        eff = {}
        for minor, side in ((3, 'options'), (3, 'data'), (2, 'options'), (0, 'data')):
            ok, e = asyncio.run(mig(r['cfg'], minor, side)); m = {**e.data, **e.options}
            if not ok or e.minor_version != 4: b('migrate refused', r)
            eff[(minor, side)] = m
        m = eff[(3, 'options')]
        if any(v != m for v in eff.values()): b('path-dependent', r)
        n = look(m); o = r['old']; r['new'] = m; r['newlook'] = n
        if n['combi'] != o['combi']: b(f"combi {o['combi']}->{n['combi']}", r)
        keep = {k: v for k, v in r['cfg'].items() if k not in ('dhw_combi_tank_enabled',)}
        if not o['combi']:
            lost = {k for k, v in keep.items() if v is not None and m.get(k) != v and k != 'combi_dhw_effectiveness'}
            if lost: b(f'plain house lost {sorted(lost)}', r)
            if any(n[k] != o[k] for k in ('dhw', 'store', 'vb', 'vd', 'ub', 'ud', 'sp', 'mx', 'layout', 'two')): b('plain house plans differently: ' + str([k for k in ('dhw','store','vb','vd','ub','ud','sp','mx','layout','two') if n[k] != o[k]]), r)
        else:
            for k in ('dhw', 'store', 'sp', 'mx', 'layout', 'two', 'leg'):
                if n[k] != o[k]: b(f'combi {k} {o[k]}->{n[k]}', r)
            lost = {k for k, v in keep.items() if v is not None and k not in m}
            if lost: b(f'combi lost keys {sorted(lost)}', r)
    json.dump(rows, open(path, 'w'))
    print(len(rows), 'configs; combi before', sum(r['old']['combi'] for r in rows), 'after', sum(r['newlook']['combi'] for r in rows))
    for k, v in sorted(bad.items()): print(f'{len(v):5d} {k}   e.g. {v[0]}')
else:
    rows = json.load(open(path)); n = {}
    for r in rows:
        if not r['old']['combi']:
            x = look(r['new']); k = 'plain house same after downgrade' if x == r['old'] else 'plain house DIFFERS after downgrade'
        else:
            x = look(r['new']); k = f"combi house after downgrade: combi={x['combi']} store={x['store']} dhw={x['dhw']}"
        n.setdefault(k, []).append((r['cfg'], x))
    for k, v in n.items(): print(len(v), k, '  e.g.', v[-1])
