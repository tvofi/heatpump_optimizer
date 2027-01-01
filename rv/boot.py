"""A cold house over a restart, told by the note's own blueprint in a real core that starts as Home Assistant does:
set-up first, then started. usage: boot.py <tree with the sketch> <blueprint> <empty dir>"""
import asyncio, datetime as dt, logging, os, shutil, sys
sys.path.insert(0, sys.argv[1]+"/custom_components")
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as du
REC = {'mode': 'auto', 'min_temperature': 20., 'insight': {}, 'savings_months': [], 'currency': 'SEK', 'input_problems': [], 'plan_stale': False}
ROOM = lambda c: REC | {'reading_ok': {'upper_floor_temperature': c is not None}, 'indoor_temperature': c}


async def main(root):
    from heatpump_optimizer import issues, notifier
    clock = [dt.datetime(2026, 1, 20, 12, tzinfo=du.UTC)]
    notifier.dt_util = type('T', (), {'utcnow': staticmethod(lambda: clock[0])})

    class Home:
        def __init__(self, name, hold=False):
            self.dir = os.path.join(root, name); self.hass = None; self.hold = hold; self.sent = []; self.fired = []
            os.makedirs(self.dir+'/blueprints/automation/hpo'); shutil.copy(sys.argv[2], self.dir+'/blueprints/automation/hpo/n.yaml')
        async def boot(self, started=True):
            if self.hass:
                await self.hass.async_block_till_done(); reg = ir.async_get(self.hass); await reg._store.async_save(reg._data_to_save())
            self.hass = h = core.HomeAssistant(self.dir); loader.async_setup(h); h.config_entries = config_entries.ConfigEntries(h, {})
            await bootstrap.async_load_base_functionality(h)
            async def phone(call): self.sent.append(call.data['message'].splitlines())
            h.services.async_register('notify', 'send_message', phone)
            h.bus.async_listen('heatpump_optimizer_message', core.callback(lambda e: self.fired.append(e.data['message'])))
            self.n = notifier.Notifier(h, 'e1', h.async_create_task); await self.n.async_load(); self.n._born = 0.; self.born = clock[0]
            now = du.now(); f = lambda m: (now+dt.timedelta(minutes=m)).strftime('%H:%M:%S')
            assert await async_setup_component(h, 'automation', {'automation': [{'id': 'a', 'alias': 'a', 'use_blueprint': {'path': 'hpo/n.yaml',
                'input': {'notify_entity': 'notify.x', 'quiet_start': f(60), 'quiet_end': f(90)}}}]})
            if started: await self.start()
        async def start(self): await self.hass.async_start(); await self.hass.async_block_till_done()
        async def cycle(self, data, *up):
            self.n._born = self.hass.loop.time()-(clock[0]-self.born).total_seconds()
            for i in up: issues.set_issue(self.hass, i, True, entry_id='e1')
            self.n.handle(data); self.n.watch_cold(data, True)
            if self.hass.state is core.CoreState.running or not self.hold: self.n.tell()
            await asyncio.sleep(.02); await self.hass.async_block_till_done()
        async def run(self, hours, data, *up):
            for _ in range(round(hours*6)): await self.cycle(data, *up); clock[0] += dt.timedelta(minutes=10)
        def up(self): return 'house_cold' in issues.standing(self.hass, 'e1')

    print('HOUSE AT 15, FLOOR 20: cold 2 h, Home Assistant down 2.5 h, then 48 h more')
    for name, early, hold in (('first cycle before "started"', True, False), ('null: first cycle after "started"', False, False), ('first cycle before, telling waits for "started"', True, True)):
        h = Home(f'a{early}{hold}', hold); await h.boot(); await h.run(2, ROOM(15.)); clock[0] += dt.timedelta(hours=2.5)
        await h.boot(started=not early); await h.cycle(ROOM(15.), 'price_feed_stale')
        if early: await h.start()
        clock[0] += dt.timedelta(minutes=10); await h.run(48, ROOM(15.), 'price_feed_stale')
        print(f'  {name:50s} in Repairs {h.up()}, events {h.fired}, on the phone {h.sent}')
    print('ALARM STANDS AND WAS TOLD; restart, the sensor silent for so many hours, then it reads 15 again')
    for silent in (0, 1, 2.5, 3.5, 12):
        h = Home(f's{silent}'); await h.boot(); await h.run(5, ROOM(15.)); before = len(h.sent); await h.boot(); await h.run(silent, ROOM(None)); mid = h.up(); await h.run(6, ROOM(15.))
        print(f'  silent {silent:4} h: told before {before}, in Repairs while silent {mid}, after {h.up()}, told in all {len(h.sent)}')
    print('ALARM STANDS AND WAS TOLD; no restart, silent 12 h, reads 15 again')
    h = Home('n'); await h.boot(); await h.run(5, ROOM(15.)); await h.run(12, ROOM(None)); mid = h.up(); await h.run(6, ROOM(15.)); print('  in Repairs while silent', mid, 'told in all', len(h.sent))
    sys.stdout.flush(); os._exit(0)
logging.disable(50); asyncio.run(main(sys.argv[3]))
