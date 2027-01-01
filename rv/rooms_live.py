"""The sketch's measured_beside_floor on a live coordinator in a real core: a room list over two zone groups, no indoor sensor.

usage: rooms_live.py <spike dir> <tree> <seed> <empty dir>
"""
import asyncio, json, os, sys
spike, tree, seed, root = sys.argv[1:5]
src = open(spike+'/start.py').read().split("async def main():")[0]
sys.argv = ['start.py', tree, seed, spike+'/notifications.yaml', root, 'normal', '60', '1']
exec(compile(src, 'start.py', 'exec'))
ROOMS = {'sensor.ci_kitchen': 20.6, 'sensor.ci_hall': 20.1, 'sensor.ci_cellar': 12.4}


async def main():
    eid = prepare(); sys.path.insert(0, root); patch(); logging.disable(40)
    path = root+'/.storage/core.config_entries'; doc = json.load(open(path)); e = doc['data']['entries'][0]
    zones = [{'group_id': 'up', 'label': 'Up', 'rooms': ['sensor.ci_kitchen'], 'comfort_day_c': 21.0, 'comfort_night_c': 20.5, 'comfort_min_c': 20.0, 'comfort_max_c': 23.0},
             {'group_id': 'cellar', 'label': 'Cellar', 'rooms': ['sensor.ci_cellar'], 'comfort_day_c': 12.5, 'comfort_night_c': 12.5, 'comfort_min_c': 12.0, 'comfort_max_c': 16.0}]
    for part in ('data', 'options'):
        e[part] |= {'indoor_temp_entity': None, 'room_temperature_entities': list(ROOMS), 'zone_groups': zones, 'zone_editor': True, 'two_zone': False}
    json.dump(doc, open(path, 'w'))
    import homeassistant.config_entries as ce
    first = ce.ConfigEntry.async_setup

    async def entry_setup(self, h, **k):
        if self.domain == 'heatpump_optimizer':
            for name, v in ROOMS.items(): h.states.async_set(name, str(v), {'unit_of_measurement': '°C', 'device_class': 'temperature'})
            h.states.async_set('sensor.ci_outdoor_temperature', '-5.0', {'unit_of_measurement': '°C'})
            h.states.async_set('sensor.ci_prices', '.1', {'unit_of_measurement': 'EUR/kWh', 'raw_today': PRICES, 'currency': 'EUR'})
        return await first(self, h, **k)
    ce.ConfigEntry.async_setup = entry_setup
    hass = await boot(); await asyncio.sleep(5); await hass.async_start(); await asyncio.sleep(10)
    from custom_components.heatpump_optimizer import notifier as n
    from homeassistant.util import dt as dt_util
    entry = hass.config_entries.async_get_entry(eid); coord = entry.runtime_data
    coord = getattr(coord, 'coordinator', coord)
    p = coord._ctx._thermal_params
    print('entry', entry.state.value, type(coord).__name__, 'two_floors', p.two_floors, 'groups', [(g.group_id, g.rooms) for g in p.zone_groups])

    def show(what): print(f"  {what:48s} floors {coord.comfort_floors_c(dt_util.now())}  reading, floor beside it {n.measured_beside_floor(coord, coord.data, dt_util.now())}", flush=True)

    async def heard(what, **now):
        for room, value in now.items():
            hass.states.async_set('sensor.ci_'+room, str(value), {'unit_of_measurement': '°C'} if value != 'unavailable' else {})
        await coord.async_refresh(); await asyncio.sleep(2); show(what)
    show('kitchen 20.6, hall 20.1 (no zone), cellar 12.4')
    await heard('cellar silent', cellar='unavailable')
    await heard('kitchen silent', cellar=12.4, kitchen='unavailable')
    await heard('kitchen and hall silent (under the quorum)', hall='unavailable')
    sys.stdout.flush(); os._exit(0)
asyncio.run(main())
