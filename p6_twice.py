"""What two idle reloads in a row change in each store, leaf by leaf; then a stop in place of the unload, and a kill."""
import sys
from lv import *
from p4_house import CONF, cycle, T0
import p5_stores as P5
PRE = P5.PRE
def leaves(d, at=()):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from leaves(v, (*at, k))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            yield from leaves(v, (*at, i))
    else:
        yield "/".join(map(str, at)), d
def diff(a, b):
    a, b = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
    return {k: (a.get(k, "-"), b.get(k, "-")) for k in sorted({*a, *b}) if repr(a.get(k, "-")) not in (repr(b.get(k, "-")),)}
async def main():
    logging.disable(logging.CRITICAL); inline_model_work()
    with no_refresh():
        good, h, e = await P5.seed()
        for how in ("twice", "stop"):
            DISK.clear(); DISK.update(good)
            for turn in range(2):
                dt_util.freeze(T0 + timedelta(hours=3, minutes=1 + turn))
                await H.ha_setup_entry(integration, h, e)
                if how in ("twice",):
                    await H.ha_unload_entry(integration, h, e)
                else:
                    await H.ha_stop_event(h); await settle(h)
                    h, e = House(), Entry(data=dict(CONF))
            await settle(h)
            for k in sorted(good):
                d = diff(good[k], DISK[k])
                if d:
                    print(how, k.replace(PRE, ""), len(d), list(d.items())[:12])
asyncio.run(main())
