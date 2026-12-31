"""D16.M3 / D16-s2-02: a step write that did not reach its entity is not sent again until the next cycle or step.

Metric: minutes in which the entity is reachable again and holds another value than the plan books for the covering
        step (rig.wanted), after one missed write at a step boundary. Keyed on the value the entity holds.
Arms:   `refused`: the service call raises once, at the boundary, the entity stays readable (a cloud time-out);
        `away`: the entity reads unavailable from one minute before the boundary to two after, and a call to it
        returns and does nothing, as Home Assistant's service helper does for an unavailable entity.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/lost_write.py [--fix]
Expected: owed_minutes > 0 (exact); --fix (a supply write that did not land stays held for the tick, a skipped
        valve, frequency or circulation write is owed to the tick) moves it down.
Hooks: heatpump_optimizer.pump_arbiter:switch_supply, :_supply_half; coordinator:_command_valve_target.
Null controls: no outage; the same misses on the arbiter's own slots (mode, space set-point), which the tick re-reads.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403
from heatpump_optimizer.inputs import delivers_to  # noqa: E402

if "--fix" in sys.argv:
    real_switch, real_tail = arb.switch_supply, Coord._async_step_tail

    async def switch(hass, entry, config, entity_id, on, reason):
        await real_switch(hass, entry, config, entity_id, on, reason)
        s = hass.states.get(entity_id)
        if s is None or s.state != ("on" if on else "off"):
            arb.state_for(entry.runtime_data).supply_held = True

    async def tail(self, *a, **k):
        owed = await real_tail(self, *a, **k)
        return owed or any(not delivers_to(self.hass.states.get(e)) for e in (VALVE, FREQ, CIRC))
    arb.switch_supply, Coord._async_step_tail = switch, tail

c0, t0 = time.process_time(), time.thread_time()
X = {**ALL, "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
# The boundary at minute 45 changes every surface; the cycle runs `lag` minutes later at the earliest.
SEQS = {"start": ["idle", "idle", "idle", "partial", "partial", "full", "full", "full", "full", "full"],
        "stop": ["full", "full", "full", "idle", "idle", "idle", "idle", "idle", "idle", "idle"]}


def measure(entity, arm, way, every, duty):
    seq = SEQS[way]
    r = seed_freq(Rig(seq, unit="flow", tank=40, cycle_every=every, phase=30, duty=duty, extra=X,
                      on="on" if way == "stop" else "off"))
    p = r.coord._optimization_result
    if arm == "away":
        r.outage = lambda e, m: e == entity and 44 <= m < 47
    elif arm == "refused":
        real_call, failed = r.hass.services.async_call, []

        async def call(domain, service, data=None, **k):
            if (data or {}).get("entity_id") == entity and r.now >= T0 + 45 * MIN and not failed:
                failed.append(r.now)
                raise RuntimeError("cloud time-out")
            return await real_call(domain, service, data, **k)
        r.hass.services.async_call = call
    r.run(120)
    bad = 0
    for m, s in r.log:
        if m < 45 or s[entity] == "unavailable":
            continue
        w = wanted(seq[m // 15], m // 15, m % 15, p.optimal_setpoints, p.valve_target_schedule[m // 15], "flow", "fork")
        w[CIRC] = "on" if way == "start" else None  # its stop follows the store's own rule, not the step alone
        if entity in (MODE, SPACE) and s[SUP] != "on":
            continue  # a stopped pump is asked for nothing: the slot is written when it starts
        bad += not holds(w.get(entity), s[entity])
    return bad


tot, null, cells, by = 0, 0, [], {}
for every in (30, 60):
    for way in SEQS:
        for entity, duty in ((SUP, "off"), (SUP, "control"), (VALVE, "control"), (FREQ, "control"), (CIRC, "control"), (MODE, "control"), (SPACE, "control")):
            for arm in ("none", "refused", "away"):
                n = measure(entity, arm, way, every, duty)
                print(f"CELL every={every} way={way} entity={entity} duty={duty} arm={arm} owed_minutes={n}")
                if arm == "none" or entity in (MODE, SPACE):
                    null += n
                else:
                    tot += n
                    cells.append(n)
                    by[(entity, arm)] = by.get((entity, arm), 0) + n
for (e, a), n in by.items():
    print(f"RESULT owed_{e.replace('.', '_')}_{a}={n} min")
print(f"RESULT owed_minutes={tot} min\nRESULT null_owed_minutes={null} min")
print(f"RESULT cells={len(cells)} count\nRESULT cell_min={min(cells)} min\nRESULT cell_max={max(cells)} min")
print(f"RESULT mean_drop_worst={(tot - max(cells)) / (len(cells) - 1):.2f} min")
tail_results(c0, t0)
