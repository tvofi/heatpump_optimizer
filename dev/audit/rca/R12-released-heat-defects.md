# RCA: R12-released-heat-defects, three released defects

- **Defects**: F1 learning frozen too long after a held switch write; F2 the "why now" reason left out a later
  minimum; F3 the combi option left rooms cold on a layered tank
- **Date**: 2026-12-25
- **Trigger**: all three reached releases
- **Status**: F1 and F2 done, by the checks in their fixes. F3 has its cause, state and a demonstrated check; the
  check lands with the fix, which is in design
- **Measured at**: main 659aa761a9d8; F1's fix a9b977959cc3, F2's fix 8dd9bac60c14

| | entered main | first stamp | releases that carried it, to v11.2.0 | state | cheapest check that would have caught it | its cost |
|---|---|---|---|---|---|---|
| F1 | `4a615bccaa`, 2026-11-12 | v7.1.15 | 71 | (c) | the hold replayed to the second replan after it | 0.007 s |
| F2 | `6f34b3a778` (rows), 2026-11-07 | v7.1.6 | 80 | (c) | one house whose run serves only a later minimum | one solve, 3.6 s |
| F3 | `c2cb6262d4` (#3225), 2026-11-09 | v7.1.11 | 75 | (c) | 12 hours of a layered store under the option's plans | about 39 CPU s |

Releases are the stamp commits on main. In all three a check of the feature existed, ran and was green, and its
expected value came from the same assumption as the code.

## F1: learning frozen too long

### Cause

**The freeze was a length of time, when the fact it stands for is which intervals were touched.** `supply_hold`
set a deadline two plan intervals after the last held attempt. Its docstring gives the model it copied: "Two plan
intervals, as `early_cutoff.CutoffState.interval_cut` counts the open cycle and the one just closed: freezing one
too many is the fail-closed side." `interval_cut` is two marks that roll at each cycle, so it ends with the cycle.
Two intervals of time, counted from the hold, reach one replan further.

"One too many" was one per hold, not one per day. Reproduced with the tree's own functions, 8-minute holds
(`dev/audit/rca/R12-released-heat-defects/held_freeze.py`):

| cycle | holds a day | intervals overlapped | frozen on main | frozen on the fix |
|---|---|---|---|---|
| 30 min | 0 (null control) | 0 | 0 of 48 | 0 |
| 30 min | 4 | 4 | 8 of 48 | 4 |
| 30 min | 16 | 16 | 32 of 48 | 16 |
| 60 min | 12 | 12 | 24 of 24 | 12 |

At a 60-minute cycle and a hold every two hours, no learner takes a sample all day.

### Process state: (c), followed and did not produce the intended result

The change shipped with its checks and a null control, and they were green. They asserted the rule as written: "a
write held 59 minutes ago on a 30-minute interval is frozen", null control "60 minutes ago is not". The check
pinned the defect.

The nearest audit class, P5 ("a gate keyed on a quantity other than the bias it gates"), is barriered. Its barrier
sweeps the adoption of a heat-loss experiment, and has the liveness half this needed: a gate that refuses
everything is itself refused. Its unit is one experiment, so it never asked that of the freeze every learner reads
in each cycle. The dimension briefs ask whether a contaminated interval is learned from (`D7.md`), not whether a
clean one is lost.

### How far it reaches

`freeze_span` had one other caller, the frost hold's "the held pump may have run", with the same surplus; the fix
covers both. The search read the inputs of `_tail_freeze`, `learning_freeze.py`, `early_cutoff.py` and
`frost_hold.py`. No third freeze there ends on a length of time: the early cutoff rolls marks, and defrost and
external heat are read as they stand. The coordinator's outage recovery deadlines and the boost's
sample floor were not traced.

### Cost test, per 30 days

- **Standing cost**: 0.007 s a run for the replay rows, timed inside `tests/features_actuation.py`.
- **Cost of the defect**: 171 min of repair, first to last commit of the fix, review not counted, and the lost
  samples above on an affected installation.
- **P(recurrence)**: one in 71 releases, 0.014 a release. 60 releases were stamped in the last 30 days: 0.85.
- **Result**: 0.85 x 171 = 145 min against 0.007 s a run. It pays.

### Countermeasure: the fix's own rows, nothing more

The fix replaces the length with marks and adds rows that replay a hold minute by minute and state every replan
after it, the clean ones too. That widens P5's liveness half to the per-cycle freeze, which is the unit it missed.

Shown to detect, `tests/features_actuation.py` on the fix's tree:

| production code | result |
|---|---|
| the fix | 383 of 383 pass |
| the deadline put back | 3 of 383 fail: the 15:17 replan after a hold that ended at 14:25, a switch that never follows, a write that dies |

Refused: a rule in the briefs to count lost samples. The rows do it without a reader.

## F2: the "why now" reason left out a later minimum

### Cause

**The reason was worked out beside the plan instead of from it.** The solver heats because its objective, summed
over the horizon, is lower with the run. The rows compared the present step's price, room temperature, mould guard,
setback and weather with fixed scales, and the reason label ranked similar tests. Neither asked what the plan would
lose without the run, so a run for a minimum tomorrow had no term that could name it.

Reproduced with the fix's harness on the reported kind of house (two zones, a 500 L store, a minimum of 18 °C, the
dearest price now):

| | main | fix |
|---|---|---|
| reason of the 24 steps before the ranked labels take over | `scheduled` | `later_floor` |
| what the run is for | not published | the upper zone, 16.2 °C without the run against its 18 °C |
| the plan | the same bits | the same bits |

### Process state: (c), followed and did not produce the intended result

The feature had a brief, a design note reviewed over three rounds, and checks. Each held to the formula:

- The brief named five reasons and asked that they come "from the very inputs the solver used for that slot". Inputs
  of one step were used, as asked. The decision is made over the horizon.
- The design considered asking the solver, as "re-solve with each input neutralised", and refused it for five more
  solves a cycle. Playing the finished plan without the run needs no solve: 0.11 % of the solve time over 124 plans.
- Its null control was "flat prices, mid-band ...: all weights 0, all-neutral line". A run for a later minimum on
  such a day passes that control while it is explained by nothing.

The class is P2, one fact decided twice, and it is barriered. The barrier is a registry of named facts in
`tests/entities.py`. "Why this step heats" is not among them, and the two owners are a sum inside the solver and
five formulas in another module, which no shape in the source ties together. The unit did not reach it.

### How far it reaches

All 124 plans of the fix's harness (50 golden scenarios, the reported house, 73 configuration rows) were solved on
both trees. No plan moved. 80 have a space-heating run to judge, and 44 of those are for a minimum. On main 43 of
the 44 already had a specific reason, and only the reported house read `scheduled`. So before the report no fixture
held such a run, and any number of checks over the old fixtures would have stayed green.

That count is of the reason label. How often the old rows pointed to idle in the other 43 was not counted; the fix
deletes them.

### Cost test, per 30 days

- **Standing cost**: one solve of the reported house, 3.6 s, for each run of `tests/features_surface.py`.
- **Cost of the defect**: 138 min of repair, first to last commit, review not counted.
- **P(recurrence)**: one in 80 releases, 0.0125 a release, times 60: 0.75.
- **Result**: 0.75 x 138 = 104 min. The check pays up to about 1 700 runs in 30 days.

### Countermeasure: the fix's own checks, nothing more

The first rung, delete, is what the fix does: the heuristics go and the account is read from the objective's own
terms. Its checks hold the terms to the objective over the house kinds and pin the reported house.

Shown to detect, `tests/features_surface.py` on the fix's tree:

| production code | result |
|---|---|
| the fix | 1338 of 1338 pass |
| the reason put back to `scheduled` | 2 of 1338 fail, the reported house among them |

Refused: an entry in the P2 registry. With the heuristics gone there is one owner, and the registry matches source
shapes, which did not reveal this pair.

## F3: the combi option left rooms cold on a layered tank

### Cause

**The plan holds the whole tank as one temperature, so heat charged as hot water counts as heat for the rooms.** In
a layered tank it stays in the upper part. The plan then asks for hot water when the rooms need heat, the pump's hot
water probe at the top reads warm and the charge is refused, and nothing goes to the rooms.

The harness is a layered store with its own physics, on `handoff-wip/r12-d12-layered-e404079a`. Its 90 published
lives are on `ciproxy/job-d12-layered-e404079a`. This seat re-ran the deciding arms at main 659aa761, 36 hours,
start at midnight. Each arm ran at given and at slightly moved prices; the table shows the given prices.

| store | setup | K·h under the minimum | lowest room, °C | kWh planned as hot water and refused |
|---|---|---|---|---|
| layered, 21 K | the option | 47.69 | 18.90 | 38.38 |
| layered, 21 K | the option, a refused step heats the rooms | 0.00 | 22.52 | 0.00 |
| layered, 21 K | two tanks entered by hand | 0.53 | 21.75 | 9.85 |
| fully mixed (null control) | the option | 0.00 | 22.96 | 7.77 |

The plan shows the exchange directly: on the layered store the option's plan made at hour 6 puts 33.5 kWh in hot
water and none in the rooms; the two-tank plan at the same hour puts 2.1 and 22.3.

Over the four starts of the published run the option gives 151.95 K·h at 21 K and 140.63 at 10 K, against 2.88 and
0.49 for two tanks, and 0.00 when fully mixed.

The second row bounds the claim. A pump that turns a refused hot water step into room heating keeps the rooms warm,
though at a higher cost than two tanks (49.5 against 36.8, heat left in the store priced). The harness assumes the
pump does nothing; how many real pumps do so is not measured.

### Process state: (c), followed and did not produce the intended result

The brief asked for physically sound heat transfer for many kinds of combi tank, stratification included. The
design note, `archive/design/r10-combi-tank`, listed the "stratified multifunction store" as type 4, wrote that "a
DHW charge heats only the upper zone", and chose one node. It called the error bounded: "a cost error, never a cold
tap", and for a charge of the upper zone, "the space side sees heat that is physically there". The review approved
the note in its fourth version.

That last sentence is the defect, and it was argued, not measured. The bound was drawn for the tap; the rooms were
not considered. The checks could not object. Every combi check in `tests/` drives the production model as its own
plant, and no file there names a layered or stratified store. In such a plant the exchange is true.

The class is P11: the only oracle for an outside counterpart is a double written from what the code needed. It is
barriered, and its barrier, `tests/ha_contract.py`, checks Home Assistant's interface. Its mechanism names "a device
behind an integration" too; a tank is one, and nothing in the barrier reaches it.

### How far it reaches

The same harness ran two ordinary tanks beside each other: 2.91 K·h under over four starts, as good as the
two-tank arm on the layered store. The fault needs the one-node option. Layering inside an ordinary hot water tank
or buffer was not measured.

### Cost test, per 30 days

- **Standing cost**: two lives of 12 hours a night, the layered store and its fully mixed null, about 39 CPU s
  each: 78 s a night, 39 min in 30 nights.
- **Cost of the defect**: at least 53 min, the time between the two published revisions of the redesign. The fix is
  not written, so this is a floor. On an affected installation: rooms down to 18.9 °C within 36 hours.
- **P(recurrence)**: one in 75 releases, 0.0133 a release, times 60: 0.8.
- **Result**: 0.8 x 53 = 42 min against 39 min on the floor alone. It pays once any of the build is counted.

### Countermeasure: a layered store as a standing check

Proposed for the fix, R12-OWNER-COMBI-LAYERED: keep the harness's layered store as a fixture and live 12 hours of
the option in the slow nightly lane, with the rooms allowed at most 1 K·h under their minimum. It widens P11's unit from
Home Assistant to the tank. It is a product check, and the redesign names no permanent layered check today.

Shown to detect, at main 659aa761, 12 hours from midnight:

| store | setup | K·h under the minimum | at a bar of 1 K·h |
|---|---|---|---|
| layered, 21 K | the option as released | 15.20 | red |
| layered, 21 K | two tanks entered by hand, the shape the redesign plans | 0.00 | green |
| fully mixed (null control) | the option as released | 0.00 | green |

The second row stands in for the fix, which does not exist yet. The fixer owes the run on the real one.

To measure again: the 12-hour command under "Reproduce", at the merge base and at the head. The released option must
still read above 1 at the merge base, or the fixture has lost its subject.

Refused: a rule that a design must measure every error it calls bounded. It is one instance, a sentence would ask
a reader to notice what three rounds of reading did not, and the check above needs none.

## Induced work

`loop_ledger.py` was not read for this. The loop study's rate is 2.9 follow-up items an analysis; this one leaves
one, F3's check. F1 and F2 add nothing beyond their fixes.

## Limits

- Repair times are commit spans, so they leave out reading, review and the wait between.
- One instance each makes every P(recurrence) a rate from a single event.
- F3's store is a simulation. The redesign itself asks for a day of top and bottom readings from a real tank.

## Reproduce

- F1: `held_freeze.py` as its header says, from each tree's root.
- F2: `python3 dev/audit/harnesses/r12_outside_why_now.py run OUT.json --only outside_report` from each tree's root,
  then `compare`; the harness is on the fix's branch.
- F3: `HOURS=36 STARTS=0 HOUSES='0 2' ARMS='split top top+kind' bash d12_layered/layered.sh "main 659aa761a9d8" python3`
  on the harness branch; `HOURS=12` and `ARMS='split top'` for the check.

## Where it is recorded

The reports came from outside, with no issue found for F1 or F2, so this file is the record. F3 belongs to #3225;
the short section owed there is not posted by this seat. `bugclasses.json` is not edited: its rows come from
judged findings.
