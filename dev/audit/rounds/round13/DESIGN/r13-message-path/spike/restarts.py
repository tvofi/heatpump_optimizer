"""What is told over an update and over restarts: the sketch's Notifier in a real Home Assistant core (after the reviewer's restart.py).

usage: restarts.py <tree with the sketch> <empty config dir> [SETTLE_S to try, 0 = none]
"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import asyncio, datetime as dt, json, logging, os, sys
sys.path.insert(0, sys.argv[1]+"/custom_components")
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as du
REC = {'mode': 'auto', 'min_temperature': 20., 'insight': {'monthly_report': {'month': '2026-01', 'total_sek': 9.}}, 'savings_months': [],
       'currency': 'SEK', 'input_problems': [], 'plan_stale': False}
COLD = REC | {'horizon': {'t': ['a'], 'room': [19.], 'space_reason': ['idle']}}
WARM = REC | {'horizon': {'t': ['a'], 'room': [21.], 'space_reason': ['idle']}}
DEAD = REC | {'input_problems': [{'input': i, 'problem': 'stale', 'age_minutes': 9, 'max_age_minutes': 5} for i in ('outdoor', 'tank')]}


async def main(root):
    from heatpump_optimizer import issues, notifier
    if len(sys.argv) > 3: notifier.SETTLE_S = float(sys.argv[3])
    clock = [dt.datetime(2026, 1, 20, tzinfo=du.UTC)]; notifier.dt_util = type('T', (), {'utcnow': staticmethod(lambda: clock[0])})

    class Home:
        def __init__(self, name): self.dir = os.path.join(root, name); os.makedirs(self.dir); self.hass = None; self.got = []
        async def start(self, old=False):
            """A (re)start of Home Assistant; ``old``: what v12.0.1 left, a store without ``told``."""
            if self.hass:
                await self.hass.async_block_till_done(); reg = ir.async_get(self.hass); await reg._store.async_save(reg._data_to_save())
            if old:
                f = os.path.join(self.dir, '.storage', 'heatpump_optimizer_e1_notifier'); raw = json.load(open(f))
                raw['data'] = {'sent': raw['data']['sent']}; json.dump(raw, open(f, 'w'))
            self.hass = h = core.HomeAssistant(self.dir); loader.async_setup(h); h.config_entries = config_entries.ConfigEntries(h, {})
            await bootstrap.async_load_base_functionality(h); self.got = []
            h.bus.async_listen('heatpump_optimizer_message', core.callback(lambda e: self.got.append(e.data['message'].replace('\n', ' + '))))
            self.n = notifier.Notifier(h, 'e1', h.async_create_task); await self.n.async_load(); self.n._born = 0.; self.n.heard = True; self.t = 0.; self.born = clock[0]
        async def cycle(self, minutes, data, *up, down=()):
            """``minutes`` into the run: a payload (None: only a registry event) and the notices its checks raise or clear."""
            clock[0] = self.born+dt.timedelta(minutes=minutes); self.n._born = self.hass.loop.time()-minutes*60
            for i in up: issues.set_issue(self.hass, i, True, entry_id='e1')
            for i in down: issues.clear_issue(self.hass, i, 'e1')
            if data: self.n.handle(data)
            if data and 'indoor_temperature' in data: self.n.watch_cold(data['indoor_temperature'], data['min_temperature'], True)
            self.n.tell(); await self.hass.async_block_till_done()
        def told(self): out, self.got = self.got, []; return out

    async def old_home(name):
        h = Home(name); await h.start(); await h.cycle(0, REC); await h.cycle(30, COLD, 'plan_below_comfort_floor', 'floor_return_silent', 'pump_fault_hold'); return h
    print('UPDATE, store without told; three notices and a predicted cold stood before it')
    h = await old_home('u'); await h.start(old=True)
    await h.cycle(0, None, 'price_feed_stale'); print('  a registry event before the first payload, a new notice        ', h.told())
    await h.cycle(1, REC, 'cold_unwatched', down=['plan_below_comfort_floor', 'floor_return_silent']); print('  first payload: last month\'s receipt, no plan yet               ', h.told())
    await h.cycle(12, COLD, 'pump_fault_hold', 'plan_below_comfort_floor'); print('  first plan: the predicted cold, and the fault latched again     ', h.told())
    await h.cycle(90, COLD, 'floor_return_silent'); print('  the floor sensor\'s 60 minutes are over                          ', h.told())
    await h.cycle(400, WARM, down=['plan_below_comfort_floor', 'pump_fault_hold']); await h.cycle(430, COLD, 'pump_fault_hold', 'plan_below_comfort_floor'); print('  the fault and the cold ended, and come anew                     ', h.told())
    print('RESTARTS of a home that has the sketch')
    h = await old_home('r'); print('  told before                                                     ', h.told())
    for k in (1, 2):
        await h.start(); await h.cycle(0, None); await h.cycle(1, REC, down=['plan_below_comfort_floor', 'floor_return_silent'])
        await h.cycle(12, COLD, 'pump_fault_hold', 'plan_below_comfort_floor'); await h.cycle(90, COLD, 'floor_return_silent'); print(f'  restart {k}: each up again after its own time                     ', h.told())
    await h.start(); await h.cycle(1, REC); await h.cycle(100, REC, 'pump_fault_hold'); print('  COST: fault repaired while down, a new one after 100 min        ', h.told())
    await h.start(); await h.cycle(1, REC); await h.cycle(185, REC); await h.cycle(190, REC, 'pump_fault_hold'); print('  the same, the new one after 190 min                             ', h.told())
    print('FRESH install'); h = Home('f'); await h.start(); await h.cycle(0, None); await h.cycle(1, REC); print('  a month closed before the install                               ', h.told())
    await h.cycle(30, DEAD, 'cold_unwatched'); print('  two inputs and a notice of one group at once                    ', h.told())
    await h.cycle(60, DEAD, 'floor_return_silent'); print('  one more of that group while they stand                         ', h.told())
    print('COLD house at 16, floor 20, 10 min cycles; restart after the hours given; alarm up at, told')
    room = REC | {'reading_ok': {'upper_floor_temperature': True}, 'indoor_temperature': 16.}
    for at in (None, 1, 3, 4, 13):
        h = Home(f'c{at}'); await h.start(); up = []; told = []; m0 = 0
        for i in range(120):
            if at and i == at*6: told += h.told(); clock[0] += dt.timedelta(minutes=10); await h.start(); m0 = i
            await h.cycle((i-m0)*10, room); on = 'house_cold' in issues.standing(h.hass, 'e1')
            if not up or up[-1][0] != on: up.append((on, round(i/6, 1)))
        print(f'  {str(at):5s}', up, told+h.told())
    sys.stdout.flush(); os._exit(0)
logging.disable(50); asyncio.run(main(sys.argv[2]))
