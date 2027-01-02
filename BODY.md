Closes #5090, closes #5180, closes #5185, closes #5189, closes #5219, closes #5220, closes #5248, closes #5258, closes #5262, closes #5263, closes #5264, closes #5272, closes #5395, closes #5436.

Prices, the weather forecast and the event detectors each get one owner. Until now the coordinator held their state and wrote it from several places, and each reader chose for itself what to use when the data was missing. Two of those readers fell back on an invented 5 °C.

- `price_feed.py`: the price rows, how long they have been stale, whose token fetched them. `tibber.py`: one client and one reading of a reply for setup, reauthentication and the cycle.
- `weather_feed.py`: the forecast rows, how long they have been stale, what the entity shows now, and the one answer to "how cold is it". The order is thermometer, forecast for now, the entity's own temperature, the last day of an ended forecast, and the newest stored interval of the last seven days. Only a house that never knew a temperature gets the model's default, and the log says so.
- `event_watch.py`: roof snow, the immersion heater, the power cut and a feed's outage. Nothing outside the module writes a detector's field; a check finds each of three planted writes.

What changes for a house, by finding:

| issue | before | now |
|---|---|---|
| #5090, #5262 | a first forecast that is empty or has no temperatures: planned on 5 °C, 20.0 K off at -15 °C | 0.0 K off; the plan stands on what the entity shows |
| #5262 | such a reply replaced a good forecast and counted as fresh | the good one is kept and marked stale; after six hours a notice says so |
| #5180 | a held fault logged on every cycle (12 and 7 lines in six cycles) | once a pump, once for the fee rules |
| #5185 | a price in `¢/kWh` read 100 times too high | read as cents |
| #5189 | a last timestamp that came twice dropped one to four price steps | none dropped |
| #5219 | a failed ECL110 subscription was never tried again and said only at debug level | said once, tried each cycle |
| #5220 | one failing roof plane never counted as a failed source | each source has its own count |
| #5248, #5263, #5264 | a token refused inside an HTTP 200 or 400 never asked for a new one; odd replies raised | asks once an outage; no reply raises |
| #5258 | a negative price level gave a negative spread | never negative |
| #5272 | reauthentication took another account's token, and could change another entry | a form error; only the entry the flow is for |
| #5395 | constants written in two modules | the ones that are one rule live in one |
| #5436 | the irradiance mean scanned the series | a bisection |

Release note: The optimizer no longer plans on an assumed 5 °C when the weather forecast is missing; it uses the weather entity's own temperature or the last known one, and shows a notice after six hours without a forecast. A Tibber token that stops working now always asks for a new one, and a token from another account is refused.

## Head

3964a994e2f81138dda558ebde94f7f15356d5df, on `handoff-wip/r13-seam-feeds-2`: two commits on eae08981da66b897a69132b48eed30cd6302ea13, which is on `handoff-wip/r13-repairs-joined` at c30f79a4c5020cd7af2eb1f7c7b33f1435351133.

Since eae08981da66:

- The stored account mark belongs to its config entry.
- A repeated day of an ended forecast is planned on, and not read as current: the frost hold, the tank stop, the Outdoor Temperature sensor and the stored sample take the row that covers now, else what the entity shows, else nothing.
- `tests/mutation_table.py --scope changed --max 0`: 0 unpinned; `tests/structure.py` passes with no budget raised.

## The join must keep

- R13-SEAM-READINGS: conflicts in coordinator.py. Its `_current_humidity` (rows with a humidity, covering now) belongs in `WeatherFeed.humidity`; `record_secondary` has no `live_fee` there: drop the argument.
- R13-DAY-RECORD: conflicts in coordinator.py and docs/architecture.md; an added line reads `_immersion_active`, now `_immersion.active`.
- R13-SEAM-NOTICES: conflicts in coordinator.py and pump_signals.py. Its `record_immersion` and `_weather_stale_since` rules live in `event_watch.py` now; the start of an outage has to survive a reload.
- R13-SOLVE-INPUTS: conflicts in tests/features.py alone; its coordinator.py merges as text, so search it for the old names.

## Mutation proof

Every mutable site on the changed lines is pinned: `python3 tests/mutation_table.py --scope changed --max 0` passes with nothing unpinned and nothing stale. Each new ledger row was driven in a copy of the tree that passed before the mutant and after it was taken out. Five sites are triaged as equivalent, each with its reason.

By hand, in `tests/features_inputs.py`, one break at a time:

- the entity's temperature before the forecast, or on a fresh forecast, or kept when the entity is silent: "a forecast that covers now outranks what the entity shows, and an entity that went silent shows nothing" goes red;
- the store not waited for, or the level never noted: "the stored level is read once its store has been, once; ..." goes red;
- an uncoded Tibber error read as no refusal: "an error without a code is the token's to the form, ..." goes red;
- a refused token tried with the second query: "a refused token is not asked with twice" goes red.

## Null control

`dev/audit/harnesses/r13_seam_feeds_null.py --before <tree at the base>` runs two whole cycles of sixteen houses in both trees and compares the payload, the plan, the service calls and the stores. The sixteen hold every pair of: one floor with a slab or radiators, two floors, named zones; valve none, manual, read, written; 500 l tank, none, combi store; hot water on and off.

- Houses with a thermometer: 14 of 16 are identical. The other two have hot water and no tank; the base tree compared with itself moves the same two (57.45 and 56.64 kWh in one of them), so their solve does not repeat on a busy machine. In a second run one of them was identical.
- Houses without a thermometer: all 16 move, and in each the base's first cycle stood on 5.0 °C (`moved_unexplained=0`). That is #5090.
- Weather entity answering with no rows at -15 °C: every house was planned 8 to 12 kWh for the day ahead and is now planned 64 to 80 kWh. No house gets less heat (`colder_silent=0`).

In the unmodified tree the audit's harnesses give the "before" column above. The table of all of them at both ends is on the result ref, `ev/HARNESSES.md`. One reads flat there: the other-account arm of `bronze_silver_checks.py` replaces the token check by "ok", so no account is ever named; the check "reauthentication takes a new token of the same account" asks it through the session instead.

`tests/golden.py`: no unclaimed drift in 57 scenarios; neither claim file is touched.

## Figures

none

## Architecture score

`python3 tools/audit/archscore/score.py --diff c30f79a4c5`:

Architecture score: dS +0.4560 IMPROVES

coord_footprint 2070 to 1948, coordinator_multiassigned_attrs 70 to 54.

No budget is raised. Lower: class_excess_loc, coordinator_attrs, coordinator_module_reach, coordinator_multiassigned_attrs, max_class_loc, module_excess_loc, seam_cut_total (`python3 tests/structure.py`).

## Red checks

- `check scopes` (prepr 3f10) refuses D6 s6 at 4508 units and D6 s8 at 4517, of 4500. s8 is the Swedish strings and the card's guide; it stands at exactly 4500 on the base, so any new text a user reads goes over it. This change adds two notices and two form messages in six languages. Nothing of it can be left out without leaving a user without an answer, and the scope file is not edited here: the two seats want a re-cut by its owner. Finding: no cheaper detector exists; prepr names it before the pull request.
- The red history was not read: the lint that reads it needs a service this box does not reach.
- `tests/stress.py`, one check of 139 in the scoped gate at this head: "no scenario exceeds its own recorded cost by the budget factor", `summer/1z/space/valve` at a median of 4.6 times its reference against 4.6. It is a clock on a shared machine, not this change: no solver file is in the diff, and timed by turns in both trees the scenario gives the same plan in 173 to 290 ms of CPU at the base and 173 to 299 ms here (18 solves each). The same script passed on an earlier commit of this branch. Finding: the check is its own cheapest detector; CI's run of it decides.
- The other 42 scripts of that gate are green (`GATE_SCOPE=auto`, `MODE: SCOPED -- 43 script(s) run, 2 scoped out`).

Root cause (for the two 5 °C findings): several owners of one fact. The state's default, the fetch's fallback and the plan's fallback each answered "what if nothing is known" alone, and no check asked that the state and the plan agree. The state is that no check asked the question; the detector is now the section "One owner per feed" in `tests/features_inputs.py`: it asks the state and the plan for the same hour at every rank. Its standing cost is a few seconds in a suite that runs anyway.

## Forward-carry

- `wave-r13-groups.json`, R13-SEAM-NOTICES and ADR-R13-011: when an outage started should survive a reload. Today a reload takes the weather notice down and starts its six hours again, and stale hours restart at 0. After the join use `issues.keep`: the first fetch passes raise_it False, which clears the notice. Carry: R13-SEAM-NOTICES
- From the roster's carry of 2 January: {}, {"data": null} and {"errors": []} are read as no prices and as no wrong token, and odd price shapes raise nothing (fixed here, checked in "One owner per feed"). The flat plan past a forecast's end, wind and rain of now, the notice that named no way out for an entity with daily forecasts only, and the repeated window warnings of the thermal model and the hot-water schedule in the solve worker: fixed here. Carry: dismissed: fixed here
- `wave-r13-groups.json`, R13-COMFORT-MONEY, R13-LEARN-EVIDENCE and R13-SEAM-READINGS read names that moved here; the group's result ref holds the table of old and new names. `_async_restate_comfort` has no textual conflict and must be renamed by hand. Carry: R13-COMFORT-MONEY
- One live Tibber price query before the release: both price queries now also ask for `userId`, the field the public client asks for. It was not tried against the live service here. Carry: dismissed: release step

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
