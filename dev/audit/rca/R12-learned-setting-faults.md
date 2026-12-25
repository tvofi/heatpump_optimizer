# R12: three learned settings and one notice, released in v11.2.0

Issues #4926, #4927, #4928 (an edited setting that a learner owns) and #4929, #4930
(the floor return notice). All five were reproduced with the production code at the
release `ab7f45c2ad` and at main `659aa761a9`, with equal results. The repairs belong to
R12-OWNER-LEARNED-EDITS (the first three) and R12-CLASS-CLOSE-PRODUCT part 4 (the last
two). This record changes no product code.

| issue | cause in one line | state | countermeasure |
|---|---|---|---|
| #4926 | the store's rate is restored without asking which configured rate it started from | (c) | the census below, built with the repair |
| #4927 | one edit has two rules, one on the page and one in the action, and no text says so | (c) | the same census |
| #4928 | the learned share is restored onto settings it was not learned against | (a) | the same census |
| #4929 | the field was opened to radiators in its text; the limit behind it stayed a floor's | (c) | one table test with the repair; no new rule |
| #4930 | the notice asks for the level alone, the use of the reading asks for the pump's mode too | (c) | the same table test; no new rule |

**Answer to the decision.** One check, under a second long, would have caught #4926, #4927
and #4928 together before release: for every field of an options page, edit it with
everything learned, load, and compare what the model runs on with what the edit asked
for. Build it with the repair, not as a new lane. It also finds a fourth fault of the same
kind that has no issue, the nominal COP.

## #4926: an edited tank heat loss is ignored

**Cause.** `StandbyCooling.load` (`dhw_learning.py`) applies the stored `cooling_rate`
whenever there is one. The store does not hold the configured rate it started from, so the
loader cannot see that the option has changed. The rate is stored with no sample learned
too, so an edit is lost as soon as the store was written once. So since `4a4058299b`
(2026-08-21), which brought both the learner and the field.

Reproduced: stored 0.3, option set to 0.9, new coordinator: 0.3 at 0, 1 and 300 samples.
Null control: with the option unchanged a learned 0.42 is kept.

**Process state: (c).** What an edit does to a learned value is decided twice: the action
`set_thermal_parameters` calls `standby.reset`, the loader does not. That is class P2, "One
fact decided twice by divergent predicates", which is barriered. The barrier ran and was
green, because its registry in `tests/entities.py` "covers the registered facts only: a new
fact is a new entry", and this fact was never entered. The tests of the action
(`tests/features.py`) read the reset; no test found changes the option between a save and a load
of the hot-water store.

**Cost test and countermeasure.** Shared with the next two, below.

## #4927: an edited heat loss is taken back, and nothing says so

**Cause.** Two rules for one edit. The page goes through `_reanchor_heat_loss`, which keeps
the measured loss in force. The action sets the correction to 1.0 and the samples to 0.
Neither the page nor its help says that a learned value is in use.

| samples | page: 0.15 to 0.30 | action |
|---|---|---|
| 0 | 0.300 | 0.300 |
| 10 | 0.281 | 0.300 |
| 25 | 0.258 | 0.300 |
| 300 | 0.195 | 0.300 |

Both columns are measured, with a learned correction of 1.3.

**Process state: (c).** The same class P2 and the same gap in its registry. #110, which
closed #86, touched both paths in one commit (`cca2b115f7`) and made each correct by itself.
The checks of written claims could not see it either: the help text makes no false claim,
it leaves the learning out.

**For the repair: this law was a decision.** `dev/archive/backlog.md`, "Decisions recorded
so they are not re-litigated", says that resetting on an edit was built and compared with
the re-anchoring on 26 scenarios. The reset made 116.4 points of error where it did harm,
the re-anchoring 27.1. It names the reachable harm: a value changed and changed back
destroys a converged winter. The issue proposes the reset. If the repair takes it, it owes
an answer to that case, and tvofi should see the two numbers first. The census does not
decide this: it holds either rule, as long as page and action give one result.

## #4928: an edited window or solar setting keeps the old learned share

**Cause.** `_load_t4b_learners` restores `solar_aperture` without what it was learned
against. The share is a factor on `window_area` x `solar_heat_gain_coefficient` x
`solar_orientation_factor`, so it lands on the edited product. This is the fault of #86 on
the factor beside it. The aperture learner came on 2026-08-26 (`2c16470184`), the repair of
#86 on 2026-08-31, so the second seam was in the tree when the first was closed.

Reproduced: share 0.6 at 300 samples, 10 m² read as 6.0 m². The user corrects the setting to
6 m² and the model takes 3.6 m². The action gives the same wrong result, so here the two
paths agree and P2 does not apply.

**Process state: (a).** When #86 was repaired no rule asked for the other seams of a class.
`fixer.md` step 8, which does, dates from 2026-09-22 (`6bc932db7e`, #1414), and nothing ran it over
earlier repairs. #4915 (2026-12-24, in v11.2.0) did enumerate the learners at these same
loaders, for a changed *sensor*: its table `SENSOR_LEARNERS` was complete for that question
and did not ask about a changed setting.

## Class search

**Rule.** Every numeric field of an options page, taken from `strings.json`, in a one-zone and
a two-zone house with the heat loss, COP, solar and tank learners at 300 samples. Each is
raised by 20 %; where the edit moves a number the model runs on, the page must land on it.
The script is at the end.

```text
one zone: 40 settings reach the model, 10 readings are learned, 8 edits do not land: dhw_cooling_rate, heat_pump_cop_nominal, house_heat_loss_coefficient, lower_floor_heat_loss, solar_heat_gain_coefficient, solar_orientation_factor, upper_floor_heat_loss, window_area
two zones: 40 settings reach the model, 10 readings are learned, 8 edits do not land: dhw_cooling_rate, heat_pump_cop_nominal, house_heat_loss_coefficient, lower_floor_heat_loss, solar_heat_gain_coefficient, solar_orientation_factor, upper_floor_heat_loss, window_area
```

| setting | disposition |
|---|---|
| `dhw_cooling_rate` | #4926 |
| `house_heat_loss_coefficient`, `upper_floor_heat_loss`, `lower_floor_heat_loss` | #4927 |
| `window_area`, `solar_heat_gain_coefficient`, `solar_orientation_factor` | #4928 |
| `heat_pump_cop_nominal` | **no issue.** The learned COP correction is kept on an edited nominal COP |
| `buffer_cooling_rate` | not a fault on a page: no page has the field, and the action resets it |

The nominal COP, measured: 3.5 with a learned correction of 1.15 gives a COP of 3.321 at
0 °C. A user who corrects the setting to what was learned (4.025) gets 3.819, 15 % too
high. The page and the action do the same. `cop_law` drops the correction when the law
changes, and the nominal COP is not part of the law.

Not searched: settings that are not numbers, zone groups (their re-anchoring has tests in
`tests/features_model.py`), the store of hot-water habits against the tank's size, and the
stores of price, accuracy, comfort, defrost and duty.

## Cost test for the census

Both sides in minutes per 30 days.

- **Standing cost.** 0.6 to 0.9 s a run for both houses, taken as 0.9. 559 merges to main in the last 30 days, at
  an assumed 3 gate runs each: 1677 runs, 25 min.
- **Cost of one defect.** The shortest repair near this one, #3640, took 5 h 13 min from opening
  to merge: 313 min. #86 took five attempts and 58 h from issue to merge.
- **P(recurrence).** Five seams of this shape have shipped (#86, the three here, the nominal
  COP), all brought in between 2026-08-21 and 2026-08-26, and none found that came later. Counted by
  introduction that is 0 in the last 120 days. Taking half an event for none gives 0.125 per
  30 days.
- **Result.** 0.125 x 313 = 39 min against 25 min. It pays, narrowly, on repair time alone;
  the break-even is 0.08 per 30 days. The field cost is left out: a plan with a wrong tank loss, solar
  gain or COP for as long as the learner needs. Counted by what was found instead (four in
  this round), it pays many times over.
- **Induced work.** One table row per new learner. The repair owes a test over all learned
  settings in any case ("Done when" of #4926), so what is added is taking the list from the
  pages instead of by hand.

## Countermeasure: a P2 census, built with the repair

**What.** The search above as a check in the gate, in the script where the repair's tests are.
It is what `fixer.md` step 8 asks of a P2 finding with no syntactic shape: a census that drives
every sibling it enumerates. It holds that

1. the page and the action give the same result, for each setting the action also has;
2. that result is the one the repair's rule states;
3. an unchanged option keeps what was learned;
4. it really looked: at least one setting reached the model and at least one reading was learned.

**Who.** R12-OWNER-LEARNED-EDITS. It cannot land before the repair, because it is red on main.
Until all parts are in, the settings not yet repaired stand in it by name with their issue.

**Why not an earlier rung.** Deleting the learned state on every edit is a product decision (see
#4927). It is a product check, which `root-cause.md` exempts.

**Shown to detect.** Red on the release and on main, once for each of the eight settings. With the rule
"what was learned against the old value is not restored" put in front of the production loader
it is green in both houses:

```text
one zone: 40 settings reach the model, 10 readings are learned, 0 edits do not land:
two zones: 40 settings reach the model, 10 readings are learned, 0 edits do not land:
```

Point 4 is there for a reason: the first version of this script looked the settings up the
wrong way, reached 1 setting instead of 40, and was green.

**Limits.** The four learned factors are planted, not taught. A new learned factor needs its
product added to `reads`; until then only a field that is replaced outright is seen.

## #4929: a radiator loop's return is judged by a floor's limit

**Cause.** `SLAB_SEED_MAX_ABOVE_ROOM_K` (12 K) follows from floor surface limits, and #3640
(2026-11-16) put it behind a field that then named floor heating only. #4196 (2026-12-09)
rightly saw that a radiator house uses the same field, and widened its label and help to "in
the radiator loop". The same help text went on to state the 12 K limit. `judge` is not told
the emitter, so it could not follow.

Reproduced: room 21 °C. A radiator return of 38 °C: notice raised, reading not used. Null
control: a floor return of 26 °C is used and raises nothing.

**Process state: (c).** The rule was in force and was followed. The combination matrix for a
product change (`fixer.md` step 17) dates from 2026-12-05, and the body of #4196 has one. Its
rows for this field are "lower answer (floor, radiators, none, invalid) x topology", and
they test the *label*. The matrix covers "the axes it reaches", and a change of text was
read as reaching texts. What it reached was the set of houses told to use the field, and so
the code that reads it.

**Class.** A limit used outside what it was derived for has no entry in `bugclasses.json`.
Of the notices that `ConfigNotices` raises, two compare a temperature read from an entity
with a limit: this one and `valve_target_above_comfort`, whose limit is the comfort ceiling
and depends on no emitter. (`comfort_band_contradiction` compares settings with each other.) No second instance.

**Cost test.** The table test of the next section: 0.1 ms a run, under a second per 30
days. Against it 313 min for a repair and one instance in the 39 days since the limit
shipped. A test pays. A *rule* ("a text that widens who may use a field carries a row for the
code that reads it") does not: every pull request that touches a text would read and answer it,
for one instance.

**Countermeasure.** The repair's table test, no more. **The rule is refused**, with the number above;
a second instance reopens it.

## #4930: the notice is raised during a hot-water run

**Cause.** `judge` decides two things from one reading. Whether to use it asks `refusal`: level,
hot-water run, defrost, stopped pump. Whether the sensor is wrong asks `above_room` alone. Its docstring
says why: a hot-water run "is the plant working, not a wrong sensor". The conclusion is
backwards: the *refusal* for hot water raises nothing, but the level read during that run does.

Reproduced: hot water only, 48 °C: notice raised, reading not used.

**Process state: (c).** A test for exactly this was there and green. `tests/features.py`, section
#3616, says of a hot-water run "it seeds nothing, and raises nothing" and checks both, with a
reading of 26 °C. At 26 °C the notice cannot be raised in any mode, so the second half held nothing.
A hot-water circuit reads far above that, and only there do the two halves differ. The
mutation proof of #3640 could not show it: it removed lines that were there, and the
missing condition is not a line.

**Class.** Within `refusal`, by reading only: a defrost draws heat out of the water, so its
return should not pass the limit. A stopped pump leaves standing water, and `judge` does not ask for it
before raising either. Whether such water passes the limit was not measured; #4930 lists it, and part 4
owns it.

**Cost test.** The same table: under a second per 30 days against 313 min and one instance in 39 days.

**Countermeasure.** One table in the repair's test: emitter x pump mode x a reading *normal for that
row*, and one row with a wrongly placed sensor. As shipped, two rows of five are wrong:

```text
notice rows wrong: ['radiator loop, heating', 'direct floor loop, hot-water run']
with a hot-water run saying nothing:
notice rows wrong: ['radiator loop, heating']
```

With `judge` not asked during a hot-water run, the row of #4930 turns right and the wrongly placed sensor still
raises the notice. The radiator row stays wrong until `judge` knows the emitter, so
the green end of that row is owed by the repair. **No new rule** on choosing test values: one instance.

## The script

From the root of the tree: `sed -n '/^```python$/,/^```$/p' dev/audit/rca/R12-learned-setting-faults.md | sed '1d;$d' > check.py`,
then `PYTHONPATH=tests/hastub python3 check.py`. It is this seat's own; no finder's harness was named in the issues.

```python
import asyncio, dataclasses, json, logging, math, os, sys, time
from types import SimpleNamespace as NS
logging.disable(50)
sys.path[:0] = [os.getcwd() + "/tests", os.getcwd() + "/custom_components"]
from harness import FakeEntry, FakeHass
from homeassistant.helpers import storage
from heatpump_optimizer import const as C, slab_seed as S
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.entry_config import EntryConfig

ONE = {"dhw_enabled": True, "solar_aperture_learning_enabled": True, C.CONF_INDOOR_TEMP_ENTITY: "sensor.i",
       C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o", "heat_pump_power_entity": "sensor.p",
       "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}
HOUSES = {"one zone": ONE, "two zones": {**ONE, "two_zone_enabled": True, "lower_floor_temp_entity": "sensor.l"}}
STORE = {"dhw_cooling_rate": "cooling_", "house_heat_loss_coefficient": "house_heat_loss_", "upper_floor_heat_loss": "house_heat_loss_",
         "lower_floor_heat_loss": "house_heat_loss_", "heat_pump_cop_nominal": "cop_s", "window_area": "solar_aperture",
         "solar_heat_gain_coefficient": "solar_aperture", "solar_orientation_factor": "solar_aperture"}

def make(house, options, entry):
    return Coord(FakeHass({}), FakeEntry(data=dict(house), options=dict(options), entry_id=entry))

def reads(c):
    """Every number the model runs on, and the products a learned factor enters."""
    p = c._thermal_params
    out = {f.name: float(v) for f in dataclasses.fields(p)
           if isinstance(v := getattr(p, f.name), (int, float)) and not isinstance(v, bool) and math.isfinite(v)}
    out["UA in use"] = p.heat_loss_coefficient * p.house_heat_loss_scale
    out["upper UA in use"] = p.upper_floor_heat_loss * p.house_heat_loss_scale
    out["lower UA in use"] = p.lower_floor_heat_loss * p.house_heat_loss_scale * p.lower_floor_loss_ratio
    out["solar in use"] = p.window_area * p.solar_heat_gain_coefficient * p.solar_orientation_factor * p.solar_aperture_scale
    out["COP at 0 C"] = float(c._thermal_model.compute_cop(0.0))
    return out

def learn(house, entry, samples):
    a = make(house, {}, entry)
    a._apply_house_heat_loss_scale(1.3); a._apply_cop_scale(1.15); a._solar_aperture.update(n=float(samples), scale=0.6)
    a._house_heat_loss_samples = a._cop_samples = samples
    tank = a._dhw_learner.standby; tank.apply(tank.rate * 1.5); tank.samples = samples
    async def save():
        await a._async_save_thermal_learning(); await a._dhw_learner.async_save_profile()
    asyncio.run(save()); return dict(storage._DISK)

def load(house, options, entry, disk, drop=""):
    storage._DISK.clear(); storage._DISK.update(disk)
    if drop:  # the rule put in front of the loader: what was learned against the old value is not restored
        def cut(o): return {k: cut(v) for k, v in o.items() if not k.startswith(drop)} if isinstance(o, dict) else o
        storage._DISK.update({k: json.dumps(cut(json.loads(v))) for k, v in disk.items()})
    c = make(house, options, entry)
    async def read():
        await c._async_load_thermal_learning(); await c._dhw_learner.async_load_profile()
    asyncio.run(read()); return reads(c)

def page_keys():
    """Every field of an options page, from the page texts."""
    def walk(o, inside=False):
        for k, v in o.items():
            if isinstance(v, dict): yield from walk(v, k == "data")
            elif inside: yield k
    with open("custom_components/heatpump_optimizer/strings.json", encoding="utf-8") as f:
        return sorted(set(walk(json.load(f)["options"])))

def edits(samples=300, rule=False):
    for name, house in HOUSES.items():
        storage._DISK.clear(); fresh = reads(make(house, {}, "a")); disk = learn(house, "b", samples)
        kept = load(house, {}, "b", disk); parsed = EntryConfig.from_mapping(house); reached, red = 0, []
        for key in page_keys():
            v = getattr(parsed, key, None)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not v:
                continue
            storage._DISK.clear(); want = reads(make(house, {key: v * 1.2}, "c"))
            moved = [f for f in want if f in kept and abs(want[f] - fresh.get(f, want[f])) > 1e-9]
            reached += bool(moved)
            if moved:
                got = load(house, {key: v * 1.2}, "b", disk, STORE.get(key, "") if rule else "")
                off = [f for f in moved if f in got and abs(got[f] - want[f]) > 1e-6]
                if off: red.append(key)
        learned = sum(abs(kept[f] - fresh.get(f, kept[f])) > 1e-9 for f in kept)
        print(f"{name}: {reached} settings reach the model, {learned} readings are learned, {len(red)} edits do not land: {', '.join(red)}")

def notices(rule=False):
    def mode(dhw, space): return NS(mode=NS(dhw=dhw, space_heat=space), mode_observed=True, defrosting=None)
    rows = [("floor loop, heating", 26.0, mode(False, True), False), ("radiator loop, heating", 38.0, mode(False, True), False),
            ("direct floor loop, hot-water run", 48.0, mode(True, False), False),
            ("direct floor loop, hot-water run, 26 C", 26.0, mode(True, False), False),
            ("buffer return in a floor loop's field, heating", 38.0, mode(False, True), True)]
    red = []
    for name, value, signals, wrong_sensor in rows:
        raised = []
        if not (rule and S.hot_water_run(signals)):
            S.judge(NS(report=lambda h, i, e, p: raised.append(e)), None, NS(ok=True, value=value, entity_id="s"), 21.0, signals)
        if bool(raised and raised[0]) != wrong_sensor: red.append(name)
    print("notice rows wrong:", red)

if __name__ == "__main__":
    t = time.perf_counter(); edits(); print(f"{time.perf_counter() - t:.2f} s")
    print("with the rule in front of the loader:"); edits(rule=True)
    notices(); print("with a hot-water run saying nothing:"); notices(rule=True)
```
