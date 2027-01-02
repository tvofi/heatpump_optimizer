"""A pause as the note says a later group adds one: a kind in the record, and the mode in force. Off is the control.

The note: "R13-PAUSE ... add their kind ... with their first reader", "raw _mode may remain only for Off". Here the pause is laid on exactly those two: kind "pause" in the book, and away.mode_in_force answers Off while it stands. Nothing else is touched.
"""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, wishes, away as am, off_restore, coordinator as cmod
from heatpump_optimizer.const import MODE_OFF
M, H = timedelta(minutes=1), timedelta(hours=1)
real = am.mode_in_force
ALL = len(sys.argv) > 1


def install():
    def prop(self):
        if wishes.book_of(self).live("pause", "house", dt_util.now()):
            return MODE_OFF
        return real(self._mode, self._away_state)
    cmod.HeatPumpOptimizerCoordinator.plan_mode = property(prop)


def view(r):
    d = r.c.data or {}
    a = d.get("current_action") or {}
    return dict(mode=d.get("mode"), a=a.get("mode"), set=a.get("setpoint"), kw=a.get("power"), dhw=a.get("dhw_power"), kwh=round(d["total_energy_kwh"], 2),
                armed=sorted(off_restore.diagnostics(r.entry).get("armed", [])))


async def one(how, press):
    fresh()
    r = Rig(drop=("heat_pump_power_entity",), price=lambda t: 1.0); await r.start(); await r.cycle(30, 2)
    if how in "pause":
        wishes.book_of(r.c).put(wishes.Wish("pause", "house", None, r.now + 6 * H)); await r.c.async_request_refresh(); await r.settle()
    else:
        await r.call("set_mode", {"mode": "off"}); await r.settle()
    first = r.writes()
    if press:
        await r.call("set_boost", {"channel": "space", "duration": 120}); await r.drain()
    e0 = r.c.data["total_energy_kwh"]
    w = []
    for _ in range(4):
        await r.cycle(30); w += r.writes()
    print(f"RESULT {how}, boost pressed={press}: pump after {({k: v[0] for k, v in r.act.items()})} writes on entry {len(first)}, in two hours {len(w)} {[(x[0], x[1], x[2].get('value', x[2].get('option'))) for x in w][:6]} booked {r.c.data['total_energy_kwh'] - e0:.2f} kWh {view(r)} err={r.errors[:2]}", flush=True)


async def main():
    for press in (False, True):
        for how in ("off", "pause"):
            try:
                await one(how, press)
            except Exception:
                import traceback; traceback.print_exc()


async def again():
    fresh()
    k = dict(drop=("heat_pump_power_entity",), price=lambda t: 1.0)
    r = Rig(**k); await r.start(); await r.cycle(30, 2); t = r.now
    wishes.book_of(r.c).put(wishes.Wish("pause", "house", None, t + 2 * H)); await r.c.async_request_refresh(); await r.settle()
    await boost.persist(r.c); disk = dict(storage._DISK)
    print("RESULT pause stored", {n.rsplit("_", 1)[1]: v for n, v in disk.items() if n.endswith("_boost")}, flush=True)
    await r.cycle(30, 5)
    print("RESULT up across the end: mode in force", r.c.plan_mode, view(r), flush=True)
    for h in (1, 3):
        storage._DISK.clear(); storage._DISK.update(disk)
        r2 = Rig(t0=t + h * H, **k); await r2.start(); await r2.cycle(30)
        print("RESULT start", h, "h after the press: mode in force", r2.c.plan_mode, view(r2), r2.errors[:1], flush=True)


asyncio.run(main()); asyncio.run(again())
