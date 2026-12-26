# R12: a stop logged as a fault, a layered combi tank, and a colder day, released in v11.2.0

Issues #4931, #4932 and #4934. All three were reproduced on the release `ab7f45c2ad`.
This record changes no product code. The last section answers a separate question, two
values for the roster row R12-OWNER-PROCESS-FLOW-OVERHAUL.

| issue | cause in one line | state | countermeasure |
|---|---|---|---|
| #4931 | #4919 made a stopped worker's job raise; the two replays log every raise since #4812 | (c) | one test over all callers of the worker, built with the repair |
| #4932 | the design argued that layers cost money only; it looked at the tap, not at the rooms | (c) | the nightly layered-tank check that F3 of `R12-released-heat-defects.md` proposes; a gate on every change is refused |
| #4934 | **not established** | (a), provisional | none yet; the run over the matrix comes first |

## #4931: a replay cut off by the stop is logged as a failure

**Cause.** Two changes, each right alone, met in v11.1.0.

1. #4812 (`2741276bde`, first in v11.0.1) closed #4500: a replay that fails now warns.
   #4500 gives the reason it was safe: worker faults "are already translated upstream", a
   lost worker by a rerun on a thread. So only the model's own error could reach the warning.
2. #4919 (`72c890a5b6`, first in v11.1.0) ended that. When Home Assistant is stopping,
   `_await_off_loop` now raises and reruns nothing. The replays above it were not changed.

So the fault is in v11.1.0, v11.1.1 and v11.2.0. The issue names v11.2.0 only.

Measured with the production functions and a worker that is gone. Each cell is the
result and the number of warnings, equal for `_replay_interval` and `_hybrid_replayed`:

| release | the stop | worker gone, no stop | model fails, no stop |
|---|---|---|---|
| v11.0.9 | value, 0 | value, 0 | none, 1 |
| v11.1.0 | **none, 1** | value, 0 | none, 1 |
| v11.2.0 | **none, 1** | value, 0 | none, 1 |

The last two columns are the null controls.

**Process state: (c).** This is class P2, a guard at one seam and missing at its sibling. P2
is barriered, and its barrier covers registered facts only; "is Home Assistant stopping" is not one.
Three checks ran and could not see it:

- #4919's own test (`tests/features_surface.py`, `_lc_stopping`) asserts that the job *raises*. It does not
  look at who catches it. The other two tests that set the mark drive the solve. No test replays under it.
- The test of #4500 (`tests/features_model.py`) replays, and never sets the mark.
- `log:no_worker_exit` in `tests/nightly_ha.py` names exactly this line. It depends on timing: the issue
  has it red in one run of two. It also came too late. #4919 reached main at 06:29 UTC on 25 December and v11.1.0 was
  stamped at 09:52. The scheduled run before that (51696732058) did not hold the change. The next one (51873101764), after
  v11.2.0, did hold it, and both of its Home Assistant lanes were green.

**Class search.** Every call of `_await_off_loop` and `_await_process` in `coordinator.py`, by syntax tree.

| caller | under the stop | how known |
|---|---|---|
| `_replay_interval`, `_hybrid_replayed` | warns: #4931 | measured |
| the room history's report in `_async_update_data`, through `_best_effort_cycle_step` | **warns, "Room history skipped"; no issue** | the fence measured, the call read |
| `async_simulate` (a what-if, and the price tiles) | **warns, "What-if simulation failed"; no issue** | read |
| `_await_optimize`, `async_run_optimization` | silent, asks the mark | read, and tested |
| `_with_sensor_advisor` | silent, DEBUG only | read |
| system identification, away recovery | raise to the cycle; their last handler was not followed | not measured |
| `async_diagnose_interval` | raises to the person who asked | read |

So a repair in `async_call_held` alone, the replays' shared helper, leaves two more warnings. The mark must be
asked where every caller passes. R12-CLASS-CLOSE-PRODUCT owns this; its row on the plan (`4474babf6c`) does not name #4931 or #4934.

**Cost test**, in minutes per 30 days.

- Standing cost: the test below takes 0.02 s. 556 merges in 30 days at an assumed 3 gate runs each: 1668 runs, 0.6 min.
- Cost of one defect: 313 min, the time #3640 took from opening to merge. It is the shortest repair near this one.
- P(recurrence): one release escape in the 38 days since the mark exists (18 November), 0.79 per 30 days. One event is a thin basis.
- 0.79 x 313 = 247 min against 0.6. It pays down to 0.002 events per 30 days.
- Induced work: one row in the test per new caller, and none if it reads the callers from the syntax tree.

**Countermeasure, built with the repair.** One test: each caller of the worker, with the mark set and the worker gone, logs
nothing at WARNING; without the mark, a failing model still warns. Reading the callers from the tree makes a new one a red test, not a new fault.
Deleting the warning would undo #4500, and no self-repair fits a product check, which `root-cause.md` exempts from the order.
Making the nightly check run before a release is refused: it finds the fault in one run of two.

**Shown to detect.** Red on v11.2.0. With the mark asked in `async_call_held` the replays turn green and the null controls
hold. The cycle fence stays red, as it should, until the repair reaches it:

```text
                                         as released    mark asked in async_call_held
stop                  _replay_interval   warnings=1     warnings=0
stop                  _hybrid_replayed   warnings=1     warnings=0
stop                  cycle fence        warnings=1     warnings=1
model fails, no stop  _replay_interval   warnings=1     warnings=1
worker gone, no stop  (all three)        warnings=0     warnings=0
```

## #4932: a clearly separated combi tank leaves the rooms cold

**This fault already has a record.** It is F3 of `dev/audit/rca/R12-released-heat-defects.md` (branch `handoff/rca-r12-released-heat-defects`), written before the issue was
filed. The first version of this file, `3b2136c255`, did not know it. Both reached the same cause and state apart from each other. That record is the one to cite;
this section adds a run at the release, the request's own warning and the price of a gate on every change.

**Cause.** The plan holds a combi tank as one mixed node, so heat at the top counts as heat for the rooms. The rooms' circuit takes
from the lower part. This is a decision of the design (`a605014bff`, "Stratification and mixing"), not a slip in the code. It kept one node
because the error's direction was "bounded": "a cost error, never a cold tap". That sentence is about the tap. For the rooms it says only that
"the space side sees heat that is physically there". The heat is there, and the circuit cannot reach it.

#3225, the request the option was built for, had named the point: the two zones are charged through different ports, so "a two-zone store
sharing one volume may fit better than a single mixed node". The design put that off until the house had two probes.

Reproduced on v11.2.0 with the plant of `ciproxy/job-layered-text-e404079a`: one start of its four, no price nulls, 8 of 8 lives.

| tank | median gap top to bottom, option on | under the minimum, option on | set up as two tanks |
|---|---|---|---|
| fully mixed (null control) | 0.0 K | 0.00 K·h | 0.00 K·h |
| "about 6 K" | 7.1 K | 0.00 K·h | 0.00 K·h |
| "layered 10 K" | 20.4 K | **29.62 K·h** | 0.00 K·h |
| "layered 21 K" | 21.7 K | **46.46 K·h** | 0.58 K·h |

Over the four starts the published run has 141.2 and 144.5 K·h against 0.5 and 2.4. With the option on, both the hot-water and the buffer reading come from the one probe in the general well.

**Process state: (c).** The process was there and was followed: a survey of tank types, a design, an independent
review, a harness. The survey lists the "stratified multifunction store" as type 4, and the review approved one node. The result was still wrong, because no
step could contradict the sentence. `dev/audit/harnesses/r10_combi_tank.py` uses the product's own `ThermalModel` as its plant, so its
tank is mixed by construction. The combination matrix (`fixer.md` step 17) dates from 5 December, after the option's release in v7.1.11 (merged 11 November).

**The texts knew part of it.** `docs/configuration.md` tells of a user's 600 L store with a median difference of 24.8 K, and warns that a top
probe reads high. It gives an average of two probes as the remedy. That corrects the *amount* of heat and not where the heat is. The setup help names
"a multifunction or hygiene store" as the case to turn the option on for.

**Class search.** The design's wordings ("cost error, never", "never a cold", "errs towards") have no hit in the product, its docs, `dev/governance` or `dev/programme` at v11.2.0.
That search finds wording, not reasoning. The class is P11, as F3 has it: the only oracle for an outside counterpart, here the tank, was written from what the code needed. P11 is barriered, and its barrier looks at Home Assistant's interface only. The first version of this file said that no class fits; that was wrong.
Not searched: the separate hot-water tank and the wood tank, which are also single nodes.

**Cost test**, in minutes per 30 days, for a standing gate that lives these tanks on every change of the tank model.

- Standing cost: 8 lives took 4 min 40 s on 4 cores. 29 merges in 30 days touched `thermal_model.py`, `valve_store.py` or `zone_physics.py`; at 3 runs each, 87 runs, 406 min.
- Cost of one defect: at least 313 min, as above. The repair here is far larger (R12-OWNER-COMBI-LAYERED is size XL) and has no measured time yet.
- P(recurrence): one instance in the 45 days since the option shipped, 0.67 per 30 days.
- 0.67 x 313 = 209 min against 406. It does not pay at that price. One run per merge would (135 min), before induced work.

**Countermeasure.** F3's nightly check, landing with the repair. The separated-tank run is also part of the repair's proof, as "Done when" of #4932 already asks. The two groups that own it are
R12-OWNER-COMBI-LAYERED-P0 and R12-OWNER-COMBI-LAYERED. **A gate on every change is refused** with the number above. F3's check is another shape and stands: 12 hours of the layered tank and its mixed null once a night, 39 min per 30 days. An instance of a barriered class owes such a barrier. **A rule** ("a design that calls an error
one-sided measures both sides") is refused too: each design would answer it, for one instance.

**For the plan.** #4932 names R12-SEAM-solver-tank-credit for "the plan". That row (`4474babf6c`) prices stored heat and repairs the savings reference. It does not mention
a separated store, and it cannot meet the second point of "Done when" by what it now says. The combi rows can.

## #4934: a day 2 K colder than the forecast

**Cause: not established, and none is offered here.** The issue gives a thought about it (a plan along the minimum has nothing left). It is a hypothesis, and nothing measured so far separates it from others.

**What is measured.** `probe/r12-slow-device-full-solve-v1120` at `93d988e21b`: matrix row 21 (50 L tank, 1.0 kW/K, 6 kW pump), v11.2.0 solved in full every half hour for one day,
in a plant that is not the planner's model. This seat ran the two arms without the null draws again. Every figure agrees:

| real day | arm | bill | under the minimum, K·h | hours under | the one number |
|---|---|---|---|---|---|
| as forecast | pump alone | 36.85 | 0.00 | 0.0 | 47.33 |
| as forecast | full solve | 20.92 | 0.00 | 0.0 | 42.83 |
| 2 K colder | pump alone | 47.19 | 0.00 | 0.0 | 61.27 |
| 2 K colder | full solve | 30.35 | 1.18 | 10.0 | 116.46 |

The probe's two null draws on the colder day give 1.41 and 1.14 K·h, so the miss is not one lucky price. The day that comes as forecast is the null control.
Two readings for whoever takes it:

- 1.18 K·h over 10.0 hours is 0.12 K on average. The rooms are a little under for long, not far under.
- Row 21 pairs a `summer_cool` climate with `winter_moderate` prices. It is one house, one day and one size of error.

**Not measured:** other houses, other days, an error of 1 K or in the other direction, and earlier releases. So it is not known whether v11.2.0 brought this or has always had it.

**First step: the run over the generality matrix, in R12-CLASS-CLOSE-PRODUCT, before any repair is chosen.** A solved day took 278 to 295 s of processor time here. The 73 matrix rows, both days, one solve arm,
are about 11.6 processor hours, 2.9 hours on 4 cores. The null draws triple that. All 1236 stored rows would need about 196 processor hours, so take the matrix rows first. Whether the share of losing houses is
large or small decides if this is one house's limit or a missing rule.

**Process state: (a), provisional.** Found: no gate test in `tests/*.py` that lives a plan on a day unlike its forecast (search below). An outdoor error is simulated only for system identification.
Decision 0018 puts the weather provider's error in the floor "which no code removes", outside `regret`. That is right for the bill. It also means that no measure of the programme asks what the error does to the
rooms. The state is provisional because the cause may show a check that existed and missed.

**Class search.** `git grep -iE "colder than (the )?forecast|forecast (is )?(wrong|error|bias)|real day|closed.loop|outdoor.{0,25}(offset|bias)"` over `tests/*.py`, read by hand. The matrix run is the real class search.

**Cost test.** A side of it can be given, the product cannot. 313 min or more for a defect. P(recurrence) is what the matrix run measures, and before it any number would be a guess.
Row 21 alone, both days with the solve, costs 9.5 processor minutes a run: 1668 runs would be 264 hours per 30 days, so that shape of gate is out whatever P is.

**Countermeasure: none now, recorded as a refusal.** Without a cause there is nothing for it to address. Once the cause is known, this section owes a final state and a cost test.

## Question 2: two values for R12-OWNER-PROCESS-FLOW-OVERHAUL

**`caused_by` cause: `#4359`. `family`: `P9`. Process state: (c).** The record is `dev/audit/rca/r11-process-flow-shipped-defect.md`. No roster field was set.

**Why #4359 and not #4331.** #4331 (`d04a1285ea`) changes `process_plant.py` and `topology.py` and adds data under one key. At its merge the card has none of the view: no `processGeometry`, `PROCESS_STROKES` or `pv-pipe`. No user
could see a defect. #4359 (`7cb371d3e1`) adds 1539 lines to the card, and with them the view.

| cause in the record | brought in by | evidence |
|---|---|---|
| 1. thick dashed pipes | #4359 | `PROCESS_STROKES` and `.pv-pipe.est` first appear there |
| 2. crossings, overflow | #4359 | `processGeometry` and `.pv-canvas` first appear there |
| 3. `pump_dhw` joined to nothing | both | #4331 registers the pump with no pipe; #4359 draws it, with `ports: {}` |
| 4. two-tank wiring | both | #4331 has the direct legs; #4359 joins the tanks, keeps the legs and pins them in tests (`f44e331146`) |
| 5. clipped labels, less telemetry | #4359 | `processLabelBoxes` and `processTilesHtml` first appear there |

Three of five are #4359's alone. The other two reached a user only through it, and it was the last place where each could be seen.

**Why P9.** P9 is "Card UI: a clipping ancestor, missing colour token or unfloored hit target". Labels cut by a vessel's edge and pipes outside the canvas are that. Its barrier, the P9 grid of
`tests/card_browser.mjs`, did run on this view and skipped every SVG element that is not text. So a class fits, and none is proposed. **Its limit:** causes 3 and 4 are wrong connections, not clipping, and P9's text does not
cover them. A new class for one view, with a repair that already owes a hydraulic check, would hold one instance.

**Why (c).** For an instance of a barriered class, `root-cause.md` rules out (a) and asks why the barrier's unit did not reach it. It reached text and not lines, circles or paths. The record's second
failure, that no one had to look at a rendered picture, keeps its own state (a). It is about the review, and a row holds one answer.

## What was not done

- No comment was written on the issues. The short **Root cause** section that `defect-root-cause.md` asks for on #4931, #4932 and #4934 is still owed.
- #4932 was run at one start and without null draws; the four starts and the nulls are the published run's.
- `loop_ledger.py` reads `loop unread`, so its kill criterion does not apply. Induced work is named above and not priced.

## The scripts

#4932: `HOURS=36 ARMS="split top" HOUSES="0 1 2 12" STARTS=0 NULLS=none bash d12_layered/layered.sh "v1120 ab7f45c2ad"` from `ciproxy/job-layered-text-e404079a`.
#4934: the command in `TABLE.md` of the probe, with the arms `alone,none`.
#4931: save the block below as `check.py` and run `PYTHONPATH=tests/hastub python3 check.py` from the root of a tree at the release. `--rule` asks the mark in `async_call_held`. It is this seat's own script; the issue names no finder's harness.

```python
"""A replay whose worker is gone, with and without Home Assistant's stop mark: warnings logged and result."""
import asyncio, inspect, logging, os, sys, time
sys.path[:0] = [os.getcwd() + "/tests", os.getcwd() + "/custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as C, const as K, solve_gate as G


class Cap(logging.Handler):
    def __init__(self):
        super().__init__()
        self.w = []

    def emit(self, r):
        if r.levelno >= logging.WARNING and "learning simulation failed" in r.getMessage():
            self.w.append(r.getMessage())


def gone(*a, **k):
    raise C.ProcessWorkerUnavailable("process worker exited rc=None: write to closed file")


def boom(*a, **k):
    raise TypeError("boom")


def call(fn, c, iv, step):
    """Older releases take the interval's fields one by one."""
    given = {"coord": c, "interval": iv, "label": "Slab estimate", "heat_kw": None, "step": step, "state": iv.state,
             "sample": iv.state, "opening": iv.state, "start": iv.start, "previous_state": iv.state, "previous_power": iv.power, "previous_time": iv.start, "end": iv.end, "power": iv.power, "dt_h": iv.dt_h}
    names = list(inspect.signature(fn).parameters)
    if lost := [n for n in names if n not in given]:
        raise SystemExit(f"unfilled {lost} of {names}")
    return fn(*[given[n] for n in names])


async def main():
    lg = logging.getLogger("heatpump_optimizer")
    lg.propagate = False
    for name, mark, broken in (("stop", True, False), ("worker gone, no stop", False, False), ("model fails, no stop", False, True)):
        for which, step in (("_replay_interval", None), ("_hybrid_replayed", object())):
            h = FakeHass({"sensor.i": FakeState("21.4"), "sensor.o": FakeState("-3.0")})
            c = C.HeatPumpOptimizerCoordinator(h, FakeEntry(entry_id="x", data={
                K.CONF_INDOOR_TEMP_ENTITY: "sensor.i", K.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"}))
            await c._update_current_state()
            now = dt_util.now()
            iv = C.FabricInterval(c._ctx._current_state, now, now, 0.25, 2.0)
            if mark:
                h.data[G.WORKER_STOPPING] = True
            cap = Cap()
            lg.addHandler(cap)
            old, C._run_in_process = C._run_in_process, gone
            T = type(c._thermal_model)
            real = T.simulate_step
            if broken:
                T.simulate_step = boom
            try:
                r = await call(getattr(C, which), c, iv, step)
            finally:
                C._run_in_process, T.simulate_step = old, real
                lg.removeHandler(cap)
            print(f"{name:21} {which:17} result={'none' if r is None else 'value'} warnings={len(cap.w)}")


async def fence():
    """The cycle's own fence around a worker job, as the room history's report goes through it."""
    lg = logging.getLogger("heatpump_optimizer")
    for mark in (True, False):
        h = FakeHass({})
        if mark:
            h.data[G.WORKER_STOPPING] = True
        got = []
        cap = Cap()
        cap.emit = lambda r: got.append(r.getMessage()) if r.levelno >= logging.WARNING else None
        lg.addHandler(cap)
        old, C._run_in_process = C._run_in_process, gone
        try:
            await C._best_effort_cycle_step(lambda: C._await_off_loop(h, len, ()), "Room history skipped: %s")
        finally:
            C._run_in_process = old
            lg.removeHandler(cap)
        print(f"{'stop' if mark else 'worker gone, no stop':21} {'cycle fence':17} warnings={len(got)}")


if "--rule" in sys.argv:  # the mark asked in the one shared helper: the detector's green end
    held = C.async_call_held

    async def ruled(owner, key, msg, call):
        async def asked():
            try:
                return await call()
            except C.ProcessWorkerUnavailable:
                if G.worker_stopping(owner.hass):
                    return None
                raise
        return await held(owner, key, msg, asked)
    C.async_call_held = ruled
t0 = time.perf_counter()
asyncio.run(main())
asyncio.run(fence())
print(f"{time.perf_counter() - t0:.3f} s")
```
