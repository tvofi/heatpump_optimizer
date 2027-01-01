"""At its time and after: the wish is taken out once the measured tank has it, held one hour at most if not; the timer wakes at the time itself."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as R
from cycle import SEP, WIN, at, doc
from datetime import timedelta
from heatpump_optimizer import hot_water_by as H, boost


def short(w):
    return None if w is None else f"{w.by:%H:%M}-{w.until:%H:%M} {w.tap_c}"


async def main():
    BY = R.T0.replace(hour=13, minute=0)
    for name, cfg, drop, temp in (("hot at its time", SEP, (), "48"), ("cold at its time", SEP, (), "38"), ("no probe", WIN, ("dhw_temp_entity",), "42")):
        R.fresh(); r = R.Rig(cfg, drop=drop); r.entry.entry_id = name.replace(" ", ""); r.vals["sensor.tank"] = ("42", "°C")
        await r.start()
        armed = []; end = boost.held_for(r.c).end; real = end.arm
        end.arm = lambda until, *a, **k: (armed.append(f"{until:%H:%M}"), real(until, *a, **k))[1]
        await r.call("set_hot_water_by", {"by": BY.isoformat(), "temperature": 48.0}); await r.settle()
        print(name, "| ahead", short(H.window(r.c)), "| timer", armed[-1:])
        r.vals["sensor.tank"] = (temp, "°C"); r.now = BY; r.touch(); await r.settle()
        print("   at its time", short(H.window(r.c)), "| store", doc(), "| timer", armed[-1:])
        r.vals["sensor.tank"] = ("36", "°C"); r.now = BY + timedelta(minutes=30); r.touch(); await r.settle()
        print("   30 min on, water used", short(H.window(r.c)), "| plan 45 min later", at(r, r.now + timedelta(minutes=45)))
        r.now = BY + timedelta(minutes=61); r.touch(); await r.settle()
        print("   61 min on", short(H.window(r.c)), "| errors", r.errors)


if __name__ == "__main__":
    asyncio.run(main())
