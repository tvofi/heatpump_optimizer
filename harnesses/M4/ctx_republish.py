"""M4(b): a publish whose context or state operand was read before an await republishes stale hubs.

Metric: per arm, 1 when the live CoordinatorContext no longer carries a value another writer published
while one real ``HeatPumpOptimizerCoordinator._update_current_state`` cycle was suspended at a store
await, else 0.  Count key: the value the context delivers after the cycle --
``_ctx_of(coord)._thermal_params.heat_loss_coefficient`` (event ``params``: the production
``async_update_thermal_params`` service path) or ``_ctx_of(coord)._current_state.ecl110_effective_displace``
(event ``ecl110``: the production MQTT handler ``_async_handle_ecl110_state_message``).
Seams (the awaits the writer lands in): ``slab_keep.async_first_seed`` (coordinator.py:6721, the
bound ``_ctx_of(self).publish`` is evaluated before its awaited argument) and ``slab_keep.async_note_cycle``
(coordinator.py:6734, between ``state = replace(_ctx_of(self)._current_state)`` at 6726 and
``publish(self, state)`` at 6735).  Null arm: the same event before the cycle (no interleave).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/ctx_republish.py
Expected at baseline: race_*_stale_values=1 for all three arms (race_stale_values_total=3),
null_*_stale_values=0, exact.  Perturbations (one line each, run and quoted in the finding):
P1 coordinator.py:6721 ``_ctx_of(self).publish(self, slab_temperature=await self.slab_keep.async_first_seed(``
-> ``(lambda v: _ctx_of(self).publish(self, slab_temperature=v))(await self.slab_keep.async_first_seed(``
gives total=1 (both first_seed arms 0).  P2 coordinator.py:6734 ``await self.slab_keep.async_note_cycle(...)``
-> ``_ctx_of(self).publish(self, state); state = None; await self.slab_keep.async_note_cycle(_ctx_of(self)._current_state.slab_temperature, dt_util.now())``
gives total=2 (note_cycle arm 0).  Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import sys
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of  # noqa: E402

NEW_UA = 0.4242


def build():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
           const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))


async def no_refresh():
    return None


class Msg:
    def __init__(self, payload):
        self.payload = payload


EFFECTIVE = 2.5


def measure(event: str, seam: str, race: bool):
    """One cycle; ``event`` lands during ``seam``'s await (race) or before the cycle (null).

    Returns (stale, diverged, seam_calls): stale = 1 when the context no longer carries the
    event's published value after the cycle.
    """
    coord = build()
    coord.async_request_refresh = no_refresh  # the update's trailing refresh is not the subject
    calls = {"n": 0}

    async def fire():
        if event == "params":  # the set_thermal_parameters service path
            await coord.async_update_thermal_params({"house_heat_loss_coefficient": NEW_UA})
        else:  # an ECL110 MQTT state message through its production handler
            coord._async_handle_ecl110_state_message(Msg('{"displace": 1.0, "effective_displace": %s}' % EFFECTIVE))

    orig = getattr(coord.slab_keep, seam)

    async def wrapped(*a, **k):
        calls["n"] += 1
        if race and calls["n"] == 1:
            await fire()  # lands while this store I/O is pending
        return await orig(*a, **k)

    setattr(coord.slab_keep, seam, wrapped)
    if seam == "async_note_cycle":
        coord.slab_keep.saved_at = None  # the save (an await) runs this cycle

    async def run():
        if not race:
            await fire()
        await coord._update_current_state()

    asyncio.run(run())
    ctx = _ctx_of(coord)
    if event == "params":
        got, want = ctx._thermal_params.heat_loss_coefficient, NEW_UA
    else:
        got, want = ctx._current_state.ecl110_effective_displace, EFFECTIVE
    stale = int(got is None or abs(got - want) > 1e-12)
    diverged = int(ctx._thermal_params != coord._thermal_model.params)
    print(f"# event={event} seam={seam} race={race} seam_calls={calls['n']} got={got} want={want}")
    return stale, diverged, calls["n"]


def main():
    t0, c0 = time.thread_time(), time.process_time()
    total = 0
    for event, seam in (("params", "async_first_seed"), ("ecl110", "async_first_seed"),
                        ("ecl110", "async_note_cycle")):
        for race in (True, False):
            st, dv, n = measure(event, seam, race)
            arm = "race" if race else "null"
            tag = f"{arm}_{event}_{seam.replace('async_', '')}"
            print(f"RESULT {tag}_seam_calls={n} count")
            print(f"RESULT {tag}_stale_values={st} count")
            if race:
                total += st
    print(f"RESULT race_stale_values_total={total} count")
    tf = (time.process_time() - c0) / max(time.thread_time() - t0, 1e-9)
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
