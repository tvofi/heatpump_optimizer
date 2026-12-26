Fix review: blocked b96f5e294d8bea139954fb0131403f4e6604c4ec class-open: axis d12 unenumerated (e.g. a tank probe polled every 5 minutes, no running signal, no set-point entity)
pending-ci: gate

Round 1. Measured at the head and at `c19f3a29a94d`, batch F's candidate, its second parent: the group's own diff is between the two. The body names this head.

## Blocking

### 1. A charge whose set-point the probe never shows does not end, and the house loses heat for it

`duty_switch.note_charge`: with no report from the pump, `rec.charge` stays true while the tank reads under `top_c`. The set-point is now its only end short of a report. The removed 1 K fall was the other. A probe that misses the set-point by a little (read every 5 minutes, or a few tenths low) leaves the flag true until the tank is under its start again, and there the next charge begins. So the flag never ends. The next planned run then counts as open on a tank the pump will not charge: Control writes the hot-water mode and the pump makes neither hot water nor heat.

864 rows in the same plant (`m4_effect.Pump`): 4 selects x 6 probes x 3 evidence x 2 set-point entity x 3 days x 2 draws. Same tree twice: 0 rows move.

| arm | rows with a higher cost, over 0.005 kWh | all with less space heat | largest rise |
|---|---|---|---|
| head | 57 | 57 | 0.030 |
| head with only the 1 K fall put back | 39 | 39 | 0.011 |

- In 18 rows the cause is that removal alone: with it put back, each reads exactly as the base. All 18 have no running signal, no duty role and no set-point entity, on the selects `no_heating`, `both_only` and `none`, at a draw of 0.25 kW.
- `none/poll5/unsettled/unwritten/next_run/0.25`: space heat 7.23 to 5.97 kWh, lowest circuit water 27.6 to 22.1 °C (the room is 21), cost 0.584 to 0.606 kWh, hot water equal at 1.17 kWh, wrong flags 5 to 19.
- With no running signal and the probe read every 5 minutes, wrong flags go from 120 to 237 over the 48 rows; with a running signal they fall, 80 to 9.

Why the evidence did not show it: the body's `coarse` probe is read every 5 minutes too, but rounded to 0.5 K, so 47.8 reads as 48.0 and the charge ends. The judge's 130 cells have no such probe either, so its ruling on F-049 and F-053 was not measured here. The harness's `cost` does not price lost space heat, and only `short` counts comfort, for hot water alone.

Binding rule: no row of the matrix may get worse (tvofi, 25 December). To clear it: the probe axis gets a row that can miss the set-point, a test pins the end of such a charge, and no row reads worse. How is the fixer's choice; it should be one physical end for every install, not a branch for this probe. The harness should also report space heat or circuit water, so that a row like this one shows.
Carry: R12-SIMPLIFY-P03

## Notes

### 2. Note: probe-axis: 39 further rows cost up to 0.011 kWh more
Probes read every 5 minutes or 0.5 K low, with and without a running signal. These stay with the 1 K fall put back. They fit a run that now opens inside its step on a reading under the start while the pump's own tank is not yet there; I did not isolate that cause. The re-measured matrix has to settle them as better or worse on the owner's one number.
Carry: R12-SIMPLIFY-P03

### 3. Note: body-claim: "No single row reads more wrong flags than before"
True of the body's 480 rows, not of the rows above.
Carry: R12-SIMPLIFY-P03

## What holds

- Finder's harness (`eff_charge.py` of the audit, not the fixer's): wrong flags 172 to 18 of 476, without `later_both` 10 to 10, hot water 27.24 to 27.12 kWh. The judge's bar (68 and 10) is met.
- Fixer's harness: 480 rows, 30 moved, 0 worse, wrong flags 771 to 459. As the body says.
- Exact probe and a probe reading high: no row costs more.
- Mutants, by my own hand: `mean_kw` returning the reading is killed by `features_inputs.py`; the set-point reading dropped from `_dhw_start_below_c` and the thermostat rule without its set-point end are killed by `features_actuation.py`. The body's full mutant list was not re-run.
- `mean_kw` without the reading comparison is sound: `coordinator.py` closes the cycle on the line after it reads the meter, and a lost meter closes to `None`.
- `VERSION`, manifest, notes and golden fixtures untouched. `module_excess_loc` falls by 1; no budget raised.
- The simplification adds no constant, threshold or option.
- Green at the head: `features_actuation`, `features_inputs`, `features_plan`, `block_duty`, `structure`, `comment_ratchet`, `harness_headers`.
- `features.py` had not finished when this was published: I ended it after about 15 minutes. No result.

Not checked here: `env_drift.py`, the architecture score, the D12 generality matrix, the gate, and the branch's red history. A re-cut needs them.

## Reviewer's instrument

Mine, not the finder's; it lands with the fix if it is of use. Run in a tree that has `r12_charge_flag.py`: `PYTHONPATH=tests/hastub python3 probe_gap.py`.

```python
"""Reviewer's cells: a tank probe that never shows the set-point (polled every 5 min at 0.1 K, or reading low), at the tree in the cwd."""
import os, sys, itertools, re
sys.path[:0] = [os.path.join(os.getcwd(), "dev/audit/harnesses"), "tests"]
import r12_charge_flag as r
from harness import FakeState
import multiprocessing as mp
d, m4 = r.d, r.m4
LAG = {"exact": (0.0, 1), "poll5": (0.0, 5), "low_0.3": (0.3, 1), "low_0.5": (0.5, 1), "low_1": (1.0, 1), "high_0.5": (-0.5, 1)}
DAYS = {"two_runs": ([1.5]*28, [2]*3+[0]*13+[2]*6+[0]*6, 41.0), "next_run": ([1.5]*24, [2]*3+[0]*5+[2]*6+[0]*10, 41.0),
        "one_long": ([1.5]*20, [2]*12+[0]*8, 41.0)}
oi, om = r.install, m4.Pump.minute
CUR = {}
def install(pump, more):
    oi(pump, more); c = dict(pump.c.config); c[d.const.CONF_DHW_TEMP_ENTITY] = "sensor.rv"
    pump.c.config = d.EntryConfig.from_mapping(c)
r.install = install
def minute(self, m):
    off, every = CUR["p"]
    if m % every == 0: self.c.hass.states.set("sensor.rv", FakeState(f"{self.tank-off:.1f}", unit="°C"))
    CUR["pump"] = self; om(self, m)
    CUR["twmin"] = min(CUR.get("twmin", 99), self.tw) if m > 60 else 99
m4.Pump.minute = minute
def job(t):
    CUR["p"] = LAG[t[0].split("/")[1]]
    line = r.job(t); p = CUR["pump"]
    return f"{line} tw_min={CUR['twmin']:.1f} tw_end={p.tw:.1f}"
def rows():
    for sel, pr, ev, sp, day, draw in itertools.product(r.SELECTS, LAG, r.EVIDENCE, r.SETPOINTS, DAYS, (0.05, 0.25)):
        s, h, t = DAYS[day]
        mode = r.B if sel in ("both_only", "none") else r.D if sel == "no_heating" else r.H
        yield (f"{sel}/{pr}/{ev}/{sp}/{day}/{draw}", (s, h, t, mode, False, None, {"draw": draw, "evidence": ev, "setpoint": sp, "probe": True, **r.SELECTS[sel]}), "follows" if ev == "follows" else "unsettled")
if __name__ == "__main__":
    with mp.get_context("fork").Pool(4, maxtasksperchild=1) as p: print("\n".join(p.map(job, list(rows()), chunksize=1)))
```
