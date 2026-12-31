"""D16-s3-02 and D16-s3-03. Metrics: (02) sibling_left = answering entities of the arbiter's row still reading the
optimizer's value after the let-go while ANOTHER of its entities is unavailable, summed over the grid; (03)
retry_left = answering row entities left after a disable while a not-held mode write waits for its retry.
Key: the entity's delivered state against its reading before the first write.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h2_row_release.py [--perturb-order | --perturb-retry]
Expected: sibling_left=27, null_sibling_left=0, retry_left=2, null_retry_left=0; exact.
--perturb-order: sibling_left=0. --perturb-retry: retry_left=0.
Hooks heatpump_optimizer.pump_arbiter:_release_row, _return_own, _held_back through the real Off, unload and remove.
Perturbations, in memory: order, _return_own runs for every slot whatever failed before it; retry, a release
ignores a step's pending retry. off runs 12 more cycles, so what is left there is left for as long as the sibling is out."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *


def perturb_order():
    real_command = pump_arbiter._command

    async def every(coord, inp, now):
        held, done = pump_arbiter.state_for(coord), True
        for slot, before in list(held.night_before.items()):
            if await pump_arbiter._write(coord, inp, slot, before, now, release=True):
                held.returned(slot)
            else:
                done = False
        return done

    async def command(coord, inp, row, now, *, release=False):
        done = await real_command(coord, inp, row, now, release=release)
        return (await every(coord, inp, now) and done) if release else done
    pump_arbiter._return_own, pump_arbiter._command = every, command


def perturb_retry():
    real = pump_arbiter._held_back

    async def held_back(inp, entry, held, slot, entity, now, release=False):
        if release:
            held.retry.pop(slot, None)
        return await real(inp, entry, held, slot, entity, now, release)
    pump_arbiter._held_back = held_back


ROW = ("select.pump_mode", "number.dhw_set", SILENT, *NIGHT)


def left(hass, base, held, skip=()):
    return [e for e in ROW if e not in skip and norm(held[e]) != norm(base[e])
            and norm(hass.states.get(e).state) != norm(base[e])]


async def let_go(hass, entry, how):
    if how == "off":
        await off(hass, entry)
        for m in range(35, 95, 5):
            await P._r11ar_cycle(entry.runtime_data, m, post=True)
            P._r11ar_settle(hass)
        return
    entry.disabled_by = "user"
    await ha_unload_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    if how == "remove":
        await integ.async_remove_entry(hass, entry)
        P._r11ar_settle(hass)


async def sibling(night, dead, duties, how):
    hass, entry = plant(night)
    base = read(hass, ROW)
    await start(hass, entry, duties, duties[0] == "s")
    held = read(hass, ROW)
    if dead:
        hass.states.get(dead).state = "unavailable"
    await let_go(hass, entry, how)
    return left(hass, base, held, (dead,))


async def retry(waiting):
    """The pump falls back to its own mode twice, so the arbiter waits five minutes before the third write;
    then the select takes the mode (the pump is back in Heating) and the user disables the integration."""
    hass, entry = plant("switch")
    base = read(hass, ROW)
    c = await start(hass, entry)
    for m in (4, 6) if waiting else ():
        hass.states.get("select.pump_mode").state = base["select.pump_mode"]
        await run_pass(c, minute=m)
        hass.services.calls.clear()  # the pump drops the write
    hass.states.get("select.pump_mode").state = "Heating"
    pending = sorted(pump_arbiter.state_for(c).retry)
    held = read(hass, ROW)
    await let_go(hass, entry, "disable")
    return pending, left(hass, base, held)


if __name__ == "__main__":
    t = clocks()
    if "--perturb-order" in sys.argv:
        perturb_order()
    if "--perturb-retry" in sys.argv:
        perturb_retry()
    grid = {}
    for night, deads in (("switch", ("select.pump_mode", "number.dhw_set")),
                         ("modbus", ("select.pump_mode", "number.hp_night_mode_start_hour"))):
        for dead in deads:
            for duties in ("ssssssss", "--------"):
                for how in ("off", "disable", "remove"):
                    grid[night, dead, duties[0], how] = run(sibling(night, dead, duties, how))
    for k, v in grid.items():
        print("  ", *k, "left", v)
    null = [len(run(sibling(night, None, d, how))) for night in ("switch", "modbus")
            for d in ("ssssssss", "--------") for how in ("off", "disable", "remove")]
    per = sorted(map(len, grid.values()))
    pend, wait_left = run(retry(True))
    npend, null_left = run(retry(False))
    print("  retry pending", pend, "left", wait_left, "/ null pending", npend, "left", null_left)
    print(f"RESULT sibling_left={sum(per)} entities")
    print(f"RESULT sibling_cells={len(per)} cells")
    print(f"RESULT sibling_cell_min={per[0]} entities")
    print(f"RESULT sibling_cell_max={per[-1]} entities")
    print(f"RESULT sibling_left_drop_most_favourable={sum(per[:-1])} entities")
    print(f"RESULT null_sibling_left={sum(null)} entities")
    print(f"RESULT retry_left={len(wait_left)} entities")
    print(f"RESULT null_retry_left={len(null_left)} entities")
    tail(t)
