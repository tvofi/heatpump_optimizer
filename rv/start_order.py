"""The designer's spike/start.py with four starts it does not have; the rule is the sketch's own, 60 s, never patched.

late N   the automations themselves are loaded N s after Home Assistant runs (none before)
stop N   Home Assistant is ended N s after it runs, then started again on the same directory (`again60`)
retry    the entry's first set-up is refused (ConfigEntryNotReady), so Home Assistant repeats it on the started event itself
usage: start_order.py <spike dir> <tree> <seed> <empty dir> <late|stop|again60|retry|plain> <N> [automations]
"""
import asyncio, os, sys
spike, tree, seed, root, mode, n = sys.argv[1:7]; n = float(n); many = sys.argv[7] if len(sys.argv) > 7 else '1'
src = open(spike+'/start.py').read().split("async def main():")[0]
sys.argv = ['start.py', tree, seed, spike+'/notifications.yaml', root, mode, '60', many]
exec(compile(src, 'start.py', 'exec'))
logging.disable(40 if not os.environ.get('LOG') else 0)


async def main():
    eid = prepare(mode == 'again60'); sys.path.insert(0, root); patch()
    if mode != 'again60': store(eid)
    import homeassistant.config_entries as ce, homeassistant.bootstrap as bs
    from homeassistant.exceptions import ConfigEntryNotReady
    print(f'{mode} {n:g}, {many} automation(s), Home Assistant {__import__("homeassistant.const").const.__version__}', flush=True)
    if mode == 'late':
        conf = bs.conf_util.async_hass_config_yaml
        async def without(h):
            c = await conf(h)
            if 'running' not in T: c['automation'] = []
            return c
        bs.conf_util.async_hass_config_yaml = without
    first, tries = ce.ConfigEntry.async_setup, [0]

    async def entry_setup(self, h, **k):
        if self.domain == 'heatpump_optimizer':
            for name, value, unit, more in (('indoor_temperature', 15.0, '°C', {}), ('outdoor_temperature', -5.0, '°C', {}), ('prices', .1, 'EUR/kWh', {'raw_today': PRICES, 'currency': 'EUR'})):
                h.states.async_set('sensor.ci_'+name, str(value), {'unit_of_measurement': unit, **more})
            import custom_components.heatpump_optimizer as mine
            if mode == 'retry' and not tries[0]:
                tries[0] = 1; was = mine.async_setup_entry
                async def refuse(*a): mine.async_setup_entry = was; raise ConfigEntryNotReady('first try')
                mine.async_setup_entry = refuse
        r = await first(self, h, **k)
        if self.domain == 'heatpump_optimizer':
            print('  entry', self.state.value, 'while', h.state.value, round(time.monotonic()-T['running'], 2) if 'running' in T else '-', flush=True)
        return r
    ce.ConfigEntry.async_setup = entry_setup
    hass = await boot(); await asyncio.sleep(15); await hass.async_start()
    if mode == 'late':
        await asyncio.sleep(n); await hass.services.async_call('automation', 'reload', blocking=True); print('  automation up at', round(time.monotonic()-T['running'], 1), 'with', hass.states.async_entity_ids('automation'))
        await asyncio.sleep(max(5, 75-n))
    elif mode == 'stop':
        await asyncio.sleep(n); say(f'ended {n:g} s after the start', hass, eid); sys.stdout.flush(); os._exit(0)
    else: await asyncio.sleep(75)
    say('75 s or more after the start', hass, eid); sys.stdout.flush(); os._exit(0)
asyncio.run(main())
