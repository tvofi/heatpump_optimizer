"""A cold house over a restart in the whole integration: Home Assistant's own bootstrap, its config entry, the coordinator's
first refresh and first solve, the note's blueprint. Room 15, floor 20, cold 2 h before a stop of 2.5 h (the stored state).

usage: start.py <tree with the sketch> <seed.json of nightly_ha._seed_payload> <blueprint> <empty dir> <start> <rule> [automations]
start: normal | hung (an integration's start task never ends) | stopped (Home Assistant stops while it starts) | again (the
       next start, on what `stopped` left in the same directory) | reload (the entry set up anew, then reloaded, in a Home Assistant that runs)
rule: reviewed (the sync runs from the set-up on) | started (at the started event) | first (the same, its
      listener older than the automations') | note (ARMED_S after it, here 3 s; 60: as written)
"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import asyncio, dataclasses, datetime as dt, json, logging, os, shutil, sys, time

tree, seed, blueprint, root, start, rule = sys.argv[1:7]
many = int(sys.argv[7]) if len(sys.argv) > 7 else 1
EVENT, KEY = 'heatpump_optimizer_message', 'heatpump_optimizer_{}_notifier'
CONFIG = """
homeassistant: {name: T, latitude: 59.3, longitude: 18.1, elevation: 20, unit_system: metric, time_zone: Europe/Stockholm, currency: EUR}
http: {server_port: 18231}
automation: !include automations.yaml
"""


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f: f.write(data if isinstance(data, str) else json.dumps(data))


def prepare(keep=False):
    from homeassistant import config_entries as ce
    now = dt.datetime.now(dt.timezone.utc); s = json.load(open(seed)); eid = s['entry_id']
    use = {'price_source': 'entity', 'price_entity': 'sensor.ci_prices', 'min_temperature': 20.0, 'heat_pump_power_entity': None, 'dhw_temp_entity': None}
    first = now.replace(minute=0, second=0, microsecond=0)-dt.timedelta(hours=3)
    prices = [{'start': (first+dt.timedelta(hours=i)).isoformat(), 'end': (first+dt.timedelta(hours=i+1)).isoformat(), 'value': .1+.01*(i % 7)} for i in range(40)]
    PRICES[:] = prices
    if keep: return eid
    write(root+'/configuration.yaml', CONFIG)
    write(root+'/automations.yaml', json.dumps([{'id': f'a{i}', 'alias': f'a{i}', 'use_blueprint': {'path': 'hpo/n.yaml', 'input': {'notify_entity': f'notify.x{i}', 'quiet_start': '00:00:00', 'quiet_end': '00:00:00'}}} for i in range(many)]))
    os.makedirs(root+'/blueprints/automation/hpo', exist_ok=True); shutil.copy(blueprint, root+'/blueprints/automation/hpo/n.yaml')
    os.makedirs(root+'/custom_components', exist_ok=True); shutil.copytree(tree+'/custom_components/heatpump_optimizer', root+'/custom_components/heatpump_optimizer', dirs_exist_ok=True)
    entry = {'created_at': now.isoformat(), 'modified_at': now.isoformat(), 'data': s['data'] | use, 'options': s['options'] | use, 'disabled_by': None, 'discovery_keys': {}, 'domain': 'heatpump_optimizer',
             'entry_id': eid, 'minor_version': 1, 'pref_disable_new_entities': False, 'pref_disable_polling': False, 'source': 'user', 'subentries': [], 'title': 'Home', 'unique_id': s['unique_id'], 'version': s['version']}
    write(root+'/.storage/core.config_entries', {'version': ce.STORAGE_VERSION, 'minor_version': ce.STORAGE_VERSION_MINOR, 'key': 'core.config_entries', 'data': {'entries': [entry]}})
    return eid


def store(eid, told=None):
    """What the stop left: cold since 4.5 h ago, the last reading 2.5 h ago."""
    now = dt.datetime.now(dt.timezone.utc); ago = lambda h: (now-dt.timedelta(hours=h)).isoformat(); key = KEY.format(eid)
    write(f'{root}/.storage/{key}', {'version': 1, 'minor_version': 1, 'key': key, 'data': {'sent': {}, 'told': told or {},
          'cold': {'floors': [[ago(2.5), 20.0]], 'readings': [[ago(h), 15.0] for h in (4.5, 4, 3.5, 3, 2.5)], 'since': ago(4.5), 'standing': False}}})


async def boot():
    from homeassistant import bootstrap, core, runner
    names = {f.name for f in dataclasses.fields(runner.RuntimeConfig)}
    wanted = {'config_dir': root, 'skip_pip': not os.environ.get('PIP'), 'log_no_color': True, 'log_file': root+'/log'}
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(**{k: v for k, v in wanted.items() if k in names}))
    async def phone(call): PHONE.append(call.data['message'])
    hass.services.async_register('notify', 'send_message', phone)
    return hass


PHONE, FIRED, PRICES, TELL, T = [], [], [], [], {}


def patch():
    from homeassistant import core
    fire, state = core.EventBus.async_fire, core.HomeAssistant.set_state

    def async_fire(self, event_type, event_data=None, *a, **k):
        if event_type == EVENT: FIRED.append((event_data['id'], self._hass.state.value, round(time.monotonic()-T['running'], 1) if 'running' in T else None))
        return fire(self, event_type, event_data, *a, **k)

    def set_state(self, new):
        if new is core.CoreState.running: T['running'] = time.monotonic()
        return state(self, new)
    core.EventBus.async_fire, core.HomeAssistant.set_state = async_fire, set_state


def rules():
    import importlib; n = importlib.import_module('custom_components.heatpump_optimizer.notifier')
    if rule == 'reviewed': n.once_heard = lambda hass, entry, tell: tell()
    else: n.ARMED_S = {'started': 0.0, 'first': 0.0, 'note': 3.0, '60': 60.0}[rule]
    if rule == 'first': n.once_heard = lambda hass, entry, tell: TELL.append(tell)
    if rule == 'started':
        from homeassistant import core; from homeassistant.helpers.start import async_at_started
        n.once_heard = lambda hass, entry, tell: entry.async_on_unload(async_at_started(hass, core.callback(lambda _h: tell())))


def say(what, hass, eid):
    from homeassistant.helpers import issue_registry as ir
    told = '-'
    try: told = sorted(json.load(open(f'{root}/.storage/{KEY.format(eid)}'))['data']['told'])
    except (OSError, KeyError, ValueError): pass
    up = [i[1] for i, x in ir.async_get(hass).issues.items() if x.active and 'house_cold' in i[1]]
    cold = [f for f in FIRED if f[0] == 'house_cold']; rest = [f for f in FIRED if f[0] != 'house_cold']
    print(f"  {what}: house_cold in Repairs {bool(up)}, fired {cold}, on the phone {sum('house_cold' in m for m in PHONE)} of {many}, marked told {'house_cold' in told};"
          f" other messages {len(rest)}, on the phone {sum('house_cold' not in m for m in PHONE)}", flush=True)
    FIRED.clear(); PHONE.clear()


async def main():
    eid = prepare(start == 'again'); sys.path.insert(0, root); patch()
    if start != 'again': store(eid)
    wait = 75 if rule == '60' else 25
    from homeassistant import core
    from homeassistant.const import EVENT_HOMEASSISTANT_START
    print(f'{start}, rule {rule}, Home Assistant {__import__("homeassistant.const").const.__version__}')
    import homeassistant.loader as loader
    old = loader.async_setup
    def setup(h):
        old(h)
        if rule == 'first': h.bus.async_listen_once('homeassistant_started', core.callback(lambda _e: [tell() for tell in TELL]))
    loader.async_setup = setup
    import homeassistant.config_entries as ce
    first = ce.ConfigEntry.async_setup
    async def entry_setup(self, h, **k):
        if self.domain == 'heatpump_optimizer':
            rules()  # the house's sensors and prices are up before the entry, as after most starts
            for name, value, unit, more in (('indoor_temperature', 15.0, '°C', {}), ('outdoor_temperature', -5.0, '°C', {}), ('prices', .1, 'EUR/kWh', {'raw_today': PRICES, 'currency': 'EUR'})):
                h.states.async_set('sensor.ci_'+name, str(value), {'unit_of_measurement': unit, **more})
        r = await first(self, h, **k)
        if self.domain == 'heatpump_optimizer' and self.state.value == 'loaded':
            print('  entry set up while Home Assistant is', h.state.value, flush=True)
            from custom_components.heatpump_optimizer import issues; issues.set_issue(h, 'freq_watchdog', True, entry_id=self.entry_id)  # a look notice of the set-up
        return r
    ce.ConfigEntry.async_setup = entry_setup
    hass = await boot()
    # the first solve runs in the background: a slow start of the rest of Home Assistant gives it time
    await asyncio.sleep(20 if start != 'stopped' else 8)
    if start in ('hung', 'stopped'):
        async def hang(_event): await asyncio.sleep(3600)
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_START, hang)
    if start == 'stopped':
        task = asyncio.create_task(hass.async_start()); await asyncio.sleep(5); say('stopped while it starts', hass, eid)
        hass.set_state(core.CoreState.stopping); await asyncio.sleep(12); await task; say('state '+hass.state.value, hass, eid); sys.stdout.flush(); os._exit(0)
    await hass.async_start(); await asyncio.sleep(wait); say('after the start', hass, eid)
    if start == 'reload':
        await hass.config_entries.async_reload(eid); await asyncio.sleep(10); say('reloaded, already told', hass, eid)
        await hass.config_entries.async_unload(eid); store(eid); T['running'] = time.monotonic()
        await hass.config_entries.async_setup(eid); await asyncio.sleep(10); say('set up anew while it runs, not told', hass, eid)
    sys.stdout.flush(); os._exit(0)


if __name__ == '__main__':
    logging.disable(40 if not os.environ.get('LOG') else 0); asyncio.run(main())
