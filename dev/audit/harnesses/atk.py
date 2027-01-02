"""Closed loops of the designer's r13_power_loop.py on my own rows: houses it did not run with a slow solve, each rule taken out alone,
late meters, a limit over the level. One JSON line a job. Put into dev/audit/harnesses/ of design/r13-power-loop-wip, run from the root:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/atk.py OUT.jsonl PROCESSES ARMS HOURS SETTLE  < jobs
A job line: house[:series] lead_s phase [METER_MIN=n|CAP=kw|MIN=kw|CYCLING=x|ENTRY=key:value ...]. Arms, comma separated:
  rule  the note's three rules        asked    round 2's shape
  nocount / noreach / nomean  the note's without that one rule
  drop  no level at all where the solve takes a minute or more (the simplest rule there is)
  price0.5  the note's, and on a level a compressor start costs at least that much in the solve (today 0.1 where none is set)
ARMS=a+b on a job line takes the place of ARMS there.
"""
import dataclasses
import json
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402

lead = h.solve_lead
KW, RECORD, LANDED = lead.held_kw, lead.held_record, h.landed
SHORT = {"winter": "winter_moderate", "cold": "winter_typical", "shoulder": "shoulder"}


def arm():
    return h.PLANNER[0]


def held_kw(limits, in_force, start, over, level_kw=None):
    return KW(limits, in_force, start, over, None if "nocount" in arm() else level_kw)


def held_record(record, in_force, now, lead_s):
    if "drop" in arm() and lead_s > 0.0:
        record = dataclasses.replace(record, band=dataclasses.replace(record.band, held_kw=None))
    if "noreach" in arm() and record.band.held_kw is not None:
        over = lead.steps_over(now, lead_s)
        held = lead.held_kw(record.inputs.limits, in_force, lead.plan_step_start(now), over, record.band.held_kw)
        return record if held is None else dataclasses.replace(record, inputs=dataclasses.replace(
            record.inputs, limits=dataclasses.replace(record.inputs.limits, held_kw=held)))
    return RECORD(record, in_force, now, lead_s)


def landed(plan, limits, optimizer, asked):
    return LANDED(plan, limits, optimizer, asked or "nomean" in arm())


def on_level(config, params, level_kw):
    config, params = ON_LEVEL(config, params, level_kw)
    if level_kw is not None and "price" in arm():
        config = dataclasses.replace(config, cycling_cost=max(config.cycling_cost, float(arm().partition("price")[2])))
    return config, params


ON_LEVEL, h.solve_record.on_level = h.solve_record.on_level, on_level
lead.held_kw, lead.held_record, h.landed = held_kw, held_record, landed

h.SETUPS["rad_2zone"] = (dict(h._derived(emitter=h.EMITTER_RADIATORS), two_zone=True), False, "radiators", {"two_zone_enabled": True})
h.SETUPS["rad_valve"] = (dict(h._derived(emitter=h.EMITTER_RADIATORS), buffer_tank_volume=500.0, mixing_valve_mode="smart_write"), False, "buffer",
                         {"buffer_is_store": True})
h.SETUPS["rad_onoff_wrongmin"] = (dict(h._derived(emitter=h.EMITTER_RADIATORS), compressor_modulation="on_off"), False, "radiators", {})
for name in list(h.SETUPS):
    for i, (price, wx) in enumerate(h.SERIES):
        h.ROWS.setdefault(f"{name}/{price}", {"setup": name, "price": price, "weather": wx, "cell": h.CELLS[i]})

OPT = {}
plain_inputs, plain_entry = h.solve_inputs, h.entry


def solve_inputs(**k):
    got = plain_inputs(**k)
    if "CAP" not in OPT:
        return got
    return dataclasses.replace(got, limits=dataclasses.replace(got.limits, power_caps_extra=np.full(len(k["prices"]), float(OPT["CAP"]))))


def entry(setup):
    cfg = plain_entry(setup)
    if "MIN" in OPT:
        cfg["heat_pump_min_power"] = float(OPT["MIN"])
    if "CYCLING" in OPT:
        cfg["compressor_cycling_cost"] = float(OPT["CYCLING"])
    return cfg


def power(self, kw):
    """The meter's last report: every METER_MIN minutes; with METER_MIN=0 never while the pump runs."""
    n = int(OPT.get("METER_MIN", "1"))
    self._minutes = getattr(self, "_minutes", -1) + 1
    self._told = kw if n and self._minutes % n == 0 or getattr(self, "_told", None) is None else None if n == 0 else self._told


h.solve_inputs, h.entry = solve_inputs, entry
h.Coord.power = property(lambda self: self._told, power)


def job(args):
    line, arms, hours, settle = args
    house, lead_s, phase, *opts = line.split()
    OPT.clear()
    OPT.update(o.split("=") for o in opts)
    h.LEAD_S, h.UNIT[0], h.m4.UNIT[0] = float(lead_s), "flow", "flow"
    arms = OPT["ARMS"].split("+") if "ARMS" in OPT else arms
    name, _, series = house.partition(":")
    key = f"{name}/{SHORT[series or 'winter']}"
    tags = {"main": "main", **{a: a if a.startswith("rule") or a == "main" else f"rule {a}" for a in arms}}
    try:
        got = {tag: word for tag, _n, _p, word in h.one((tags, key, int(phase), hours, settle, "flow", 30))}
    except Exception as err:  # the row is then named as failed, never left out
        return {"job": line, "error": repr(err)[:300]}
    base, out = got["main"], {"job": line, "arms": {}}
    for tag, x in got.items():
        end = -(x["heat"] - base["heat"]) * base["heat_price"]
        over = float(sum(max(0.0, d - b) for d, b in zip(x["drawn"], x["booked"]))) / 4
        on = [r for r in x["landings"] if r["level"]]
        out["arms"][tag] = {
            "cost": x["bill"] + x["comfort"] + end, "bill": x["bill"], "kwh": x["kwh"], "over": over, "starts": x["starts"], "gate": x["gate_starts"],
            "coldest": x["coldest"], "below": x["below"], "under_h": x["under_h"], "tank": x["dhw_min"], "tank_h": x["dhw_under_h"],
            "held": sum(t[1] is not None for t in x["told"]), "level": len(on),
            "push": [round(r["asked"] - max(r["booked"], r["level"]), 2) for r in on if r["asked"] > max(r["booked"], r["level"]) + 0.01],
            "landings": x["landings"], "drawn": x["drawn"], "booked": x["booked"], "room": x["room"], "told": x["told"], "solve_s": x["solve_s"]}
    return out


def main():
    path, procs, arms, hours, settle = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","), float(sys.argv[4]), float(sys.argv[5])
    jobs = [(s.strip(), arms, hours, settle) for s in sys.stdin if s.strip() and not s.startswith("#")]
    with mp.get_context("fork").Pool(procs, maxtasksperchild=1) as pool, open(path, "a") as f:
        for got in pool.imap_unordered(job, jobs, chunksize=1):
            f.write(json.dumps(got) + "\n")
            f.flush()
            line = got.get("error") or " | ".join(
                f"{t} over {a['over']:.1f}/{a['kwh']:.1f} cost {a['cost']:.2f} st {a['starts']} cold {a['coldest']:.2f} uh {a['under_h']:.1f} lv {a['level']} push {max(a['push'], default=0)}"
                for t, a in got["arms"].items())
            print(got["job"], "::", line, flush=True)


if __name__ == "__main__":
    main()
