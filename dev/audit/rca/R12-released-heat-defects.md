# RCA: R12-released-heat-defects, three released defects

- **Defects**: F1 learning frozen too long after a held switch write; F2 the "why now" reason left out a later
  minimum; F3 the combi option left rooms cold on a layered tank
- **Date**: 2026-12-25
- **Trigger**: all three reached releases
- **Status**: F1's and F2's fixes are accepted in review, by the checks in them, and neither is on main yet. F1's first
  two heads were refused. F3 has its cause, state and a demonstrated check; the check lands with the fix, which is in design
- **Measured at**: main 659aa761a9d8; F1's fix 72f45c779084, F2's fix 9a1f74428cbc, the heads the reviews accepted

| | entered main | first stamp | releases that carried it, to v11.2.0 | state | cheapest check that would have caught it | its cost |
|---|---|---|---|---|---|---|
| F1 | `4a615bccaa`, 2026-11-12 | v7.1.15 | 71 | (c) | a day of holds through a real learner, each sample judged by its own span | 0.5 s |
| F2 | `6f34b3a778` (rows), 2026-11-07 | v7.1.6 | 80 | (c) | one house whose run serves only a later minimum | one solve, 3.6 s |
| F3 | `c2cb6262d4` (#3225), 2026-11-09 | v7.1.11 | 75 | (c) | 12 hours of a layered store under the option's plans | about 39 CPU s |

Releases are the stamp commits on main. In all three a check of the feature existed, ran and was green, and its
expected value came from the same assumption as the code.

## F1: learning frozen too long

### Cause

**The freeze asked how long ago a write was held. What matters is whether a held write falls inside the sample.** A
learner's sample runs from its last reading to this one. Most samples are one cycle long. A missed reading makes the
next one two cycles or more. So neither a length of time nor a count of cycles can stand for it.

`supply_hold` set a deadline two plan intervals after the last held attempt. For a sample of one cycle that reaches one
replan too far, so clean samples were thrown away. Its docstring calls it "the fail-closed side", and it was: it learned
nothing wrong. It was one sample too many per hold, not one per day.

Measured with `dev/audit/rca/R12-released-heat-defects/held_freeze.py`. It drives a real learner, the buffer tank's
standby loss, over a day of 8-minute holds, and judges each sample by its own span. Each cell reads: clean samples refused /
touched samples learned. Right is 0 / 0.

| cycle | holds a day | readings | samples (touched) | main | first fix, a9b97795 | accepted fix, 72f45c77 |
|---|---|---|---|---|---|---|
| 30 min | 0 (null) | all | 48 (0) | 0 / 0 | 0 / 0 | 0 / 0 |
| 30 min | 0 (null) | 8 missed | 40 (0) | 0 / 0 | 0 / 0 | 0 / 0 |
| 30 min | 4 | all | 48 (4) | **4** / 0 | 0 / 0 | 0 / 0 |
| 30 min | 4 | one missed after each hold | 44 (4) | 0 / 0 | 0 / **4** | 0 / 0 |
| 30 min | 16 | all | 48 (16) | **16** / 0 | 0 / 0 | 0 / 0 |
| 30 min | 16 | one missed after each hold | 32 (16) | 0 / 0 | 0 / **16** | 0 / 0 |
| 60 min | 12 | all | 24 (12) | **12** / 0 | 0 / 0 | 0 / 0 |
| 60 min | 12 | one missed after each hold | 12 (12) | 0 / 0 | 0 / **12** | 0 / 0 |

At a 60-minute cycle and a hold every two hours, main lets this learner take no sample all day. With the freeze emptied
(`--perturb`) every touched sample is learned, so the second number can move.

### The first two fixes were refused, the first for this record's own finding

| head | rule | review | what it got wrong |
|---|---|---|---|
| a9b977959cc3 | two marks that roll at each cycle | blocked | a count of cycles: after one missed reading a learner takes the sample with the held write in it |
| a31ceba5b731 | the sample's own start, for predictions too | blocked | a hold that recurs daily emptied the long buckets of the lead error, which the comfort margin reads |
| 72f45c779084 | the sample's own start, for every learner of a plant parameter | accepted, its gate still to run | nothing found; the lead error is scored as on main |

The first fix's checks were green because they shared its assumption that a sample is one cycle. The first version of this record
made the same mistake: its harness counted cycles, found the two counts equal at a9b97795 and called F1 done. The harness above
replaces it, and enters through the learner, which every head keeps.

**Its limit:** it reads the second head as right too. It asks about one learner and not about the lead error. The fix's own test holds that
("one held write a day leaves the room's/tank's 24 h lead bucket what it is with none").

### Process state: (c), followed and did not produce the intended result

The change shipped with its checks and a null control, and they were green. They asserted the rule as written: "a
write held 59 minutes ago on a 30-minute interval is frozen", null control "60 minutes ago is not" (`tests/features.py:91030`). The check
pinned the defect.

The nearest audit class, P5 ("a gate keyed on a quantity other than the bias it gates"), is barriered. Its barrier
sweeps the adoption of a heat-loss experiment, and has the liveness half this needed: a gate that refuses
everything is itself refused. Its unit is one experiment, so it never asked that of the freeze every learner reads
in each cycle. The dimension briefs ask whether a contaminated interval is learned from (`D7.md`), not whether a
clean one is lost.

### How far it reaches

`freeze_span` had one other caller, the frost hold's "the held pump may have run", with the same surplus. The early
cutoff's two rolling marks had the opposite gap, the first fix's: a sample over a missed reading passes. The accepted fix judges all three with one comparison, `drift.departed`.
The search read the inputs of `_tail_freeze`, `learning_freeze.py`, `early_cutoff.py` and
`frost_hold.py`. No third freeze there ends on a length of time: defrost and external heat are read as they stand. The coordinator's outage recovery deadlines and the boost's
sample floor were not traced.

### Cost test, per 30 days

- **Standing cost**: 0.5 s a run for the 20 days of `held_freeze.py`, taken as the cost of the fix's rows. 556 merges in 30
  days at an assumed 3 gate runs each: 1668 runs, 14 min.
- **Cost of the defect**: 483 min, first to last commit of the fix through its two refusals. It is a floor: it ends at the accepted
  head and leaves out the last review and the merge. The lost samples on an affected installation come on top.
- **P(recurrence)**: one in 71 releases, 0.014 a release. 60 releases were stamped in the last 30 days: 0.85.
- **Result**: 0.85 x 483 = 410 min against 14. It pays.

### Countermeasure: the fix's own rows, nothing more

The accepted fix judges by where each sample opened, and its rows cover a missed reading with and without a hold. That widens P5's
liveness half to the freeze every learner reads, and asks the other direction too.

Shown to detect, on the accepted fix's tree:

| production code | `features_actuation.py` | `features_model.py` |
|---|---|---|
| the fix | 387 of 387 pass | 701 of 701 pass |
| the released defect: two intervals of time after a hold | 5 fail | 9 fail |
| the first fix's defect: the tank learner's sample taken as one cycle long | not run | 1 fails, "buffer sensor" with a missed reading |

Refused: a rule in the briefs to count lost samples. The rows do it without a reader.

## F2: the "why now" reason left out a later minimum

### Cause

**The reason was worked out beside the plan instead of from it.** The solver heats because its objective, summed
over the horizon, is lower with the run. The rows compared the present step's price, room temperature, mould guard,
setback and weather with fixed scales, and the reason label ranked similar tests. Neither asked what the plan would
lose without the run, so a run for a minimum tomorrow had no term that could name it.

Reproduced with the fix's harness on the reported kind of house (two zones, a 500 L store, a minimum of 18 °C, the
dearest price now):

| | main | fix, 9a1f7442 |
|---|---|---|
| reason of the 24 steps before the ranked labels take over | `scheduled` | `later_floor` |
| what the run is for | not published | the upper zone, 16.2 °C without the run against its 18 °C |
| the plan | the same bits | the same bits |

### Process state: (c), followed and did not produce the intended result

The feature had a brief, a design note reviewed over three rounds, and checks. Each held to the formula:

- The brief named five reasons and asked that they come "from the very inputs the solver used for that slot". Inputs
  of one step were used, as asked. The decision is made over the horizon.
- The design considered asking the solver, as "re-solve with each input neutralised", and refused it for five more
  solves a cycle. Playing the finished plan without the run needs no solve: 0.11 % of the solve time over 124 plans at 8dd9bac6.
- Its null control was "flat prices, mid-band ...: all weights 0, all-neutral line". A run for a later minimum on
  such a day passes that control while it is explained by nothing.

The class is P2, one fact decided twice, and it is barriered. The barrier is a registry of named facts in
`tests/entities.py`. "Why this step heats" is not among them, and the two owners are a sum inside the solver and
five formulas in another module, which no shape in the source ties together. The unit did not reach it.

### How far it reaches

The first measured head, 8dd9bac60c14, was refused for card texts; the cause is untouched. The counts here are from that
head and were not taken again. The reported house was, at the accepted head: same bits, `later_floor`, 0.04 % of the solve.

All 124 plans of the fix's harness (50 golden scenarios, the reported house, 73 configuration rows) were solved on
both trees. No plan moved. 80 have a space-heating run to judge, and 44 of those are for a minimum. On main 43 of
the 44 already had a specific reason, and only the reported house read `scheduled`. So before the report no fixture
held such a run, and any number of checks over the old fixtures would have stayed green.

That count is of the reason label. How often the old rows pointed to idle in the other 43 was not counted; the fix
deletes them.

### Cost test, per 30 days

- **Standing cost**: one solve of the reported house, 3.6 s, for each run of `tests/features_surface.py`.
- **Cost of the defect**: 383 min, first to last commit of the fix. A floor, as for F1.
- **P(recurrence)**: one in 80 releases, 0.0125 a release, times 60: 0.75.
- **Result**: 0.75 x 383 = 287 min against 100 min for 1668 runs. The check pays up to about 4 800 runs in 30 days.

### Countermeasure: the fix's own checks, nothing more

The first rung, delete, is what the fix does: the heuristics go and the account is read from the objective's own
terms. Its checks hold the terms to the objective over the house kinds and pin the reported house.

Shown to detect, `tests/features_surface.py` on the fix's tree:

| production code | result |
|---|---|
| the fix | 1340 of 1340 pass |
| the reason put back to `scheduled` | 2 of 1340 fail, the reported house among them |

Refused: an entry in the P2 registry. With the heuristics gone there is one owner, and the registry matches source
shapes, which did not reveal this pair.

**The class barrier.** P2 is barriered, so an instance owes the class an answer too. The fault is that the registry sees only the facts
somebody entered. `R12-learned-setting-faults.md` (branch `handoff/rca-r12-learned-setting-faults`) finds the same for #4926 and #4927,
and proposes the countermeasure: a census that takes its settings from the options pages, so a new one needs no entry
(R12-OWNER-LEARNED-EDITS). This record adds none. F2's shape still escapes that census: an explanation worked out beside a decision is not
a setting, and nothing lists such pairs. It is one instance, and the fix deletes it.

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

The simplification was also a recorded carry with a condition: the two-node store "stays dismissed until the install has top and
bottom probes (carry two-node-store)". So it waited for a house to add probes, and no one had cause to return to it before a report.

The sentence about the rooms is the defect, and it was argued, not measured. The bound was drawn for the tap; the rooms were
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
- **Induced work**: the loop study gives 0.3 to 0.5 follow-up items for a small patch. At 313 min for the shortest repair nearby
  (#3640) that is 94 to 157 min, once.
- **Cost of the defect**: at least 167 min, from the first design seat's start to the third's (claims of 18:35 and 21:22 UTC on 25 December). The
  fix is not written and is sized XL, so this is a floor. On an affected installation: rooms down to 18.9 °C within 36 hours.
- **P(recurrence)**: one in 75 releases, 0.0133 a release, times 60: 0.8.
- **Result**: 0.8 x 167 = 134 min against 39 min in a normal month. In the first month the induced work makes it 133 to 196 min,
  which the floor does not clearly cover; it does from 245 min of repair on. The outcome does not hang on it: P11 is barriered and owes a barrier
  in some form, and the cost test only picks the form.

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

## One fault behind all three: a check that shares the code's assumption

F1's check pinned "59 minutes ago is frozen", and the first fix's checks took a sample to be one cycle. F2's null control passes on a run explained by nothing.
F3's plant was the production model. #4930, in `R12-learned-setting-faults.md`, tested a hot-water run at 26 °C, where its notice cannot be raised
in any mode. That record refused a rule on choosing test values because it had one instance. Counted across both records there are four, so the number is taken again.

- **Frequency**: four, all brought in between 7 and 16 November, 49 days before this count at most: 2.4 per 30 days.
- **Cost of one**: 483, 383, 167 (design only) and 313 min (#3640's repair time, as that record uses): 337 on average. 2.4 x 337 = 809 min per 30 days.
- **Cost of a rule**: 174 merges in 30 days touched `custom_components/`. At an assumed 2 min each for author and reviewer: 348 min.
- **What reading catches**: each of the four went through an independent review, and it caught none. The first fix of F1 did fail in review, by a reviewer who *ran* another
  sample length. So one in five, and by a run. At a share of 0.2 the rule saves 162 min.

**A rule is refused again**, now on 348 against 162 min, and the share is a guess from five cases. `tests/README.md` already forbids the nearest shape, a test with its own copy of a production
formula. What works is a check whose expected value comes from outside the code: a sample's own span (F1), the plan played without the run (F2), a tank with its own physics (F3).

## Induced work

`loop_ledger.py` reads `loop unread`, so its kill criterion does not apply. The loop study's rate is 2.9 follow-up items an analysis; this one leaves
one, F3's check, priced there. F1 and F2 add nothing beyond their fixes.

## Limits

- Repair times are spans from commit to commit, or from claim to claim for F3. They hold the waits between and leave out what follows the last commit.
- F1 is measured on one learner. The hot-water learner's case is in the review of a9b97795 and in the fix's own rows.
- F1's and F2's fixes are accepted by review and not merged. If either head changes, its rows here are to be run again.
- One instance each makes every P(recurrence) a rate from a single event.
- F3's store is a simulation. The redesign itself asks for a day of top and bottom readings from a real tank.

## Reproduce

- F1: `held_freeze.py` as its header says, from each tree's root; `--perturb` for the control.
- F2: `python3 dev/audit/harnesses/r12_outside_why_now.py run OUT.json --only outside_report` from each tree's root,
  then `compare`; the harness is on the fix's branch.
- F3: `HOURS=36 STARTS=0 HOUSES='0 2' ARMS='split top top+kind' bash d12_layered/layered.sh "main 659aa761a9d8" python3`
  on the harness branch; `HOURS=12` and `ARMS='split top'` for the check.

## Where it is recorded

The reports came from outside, with no issue found for F1 or F2, so this file is the record. F3 is #4932, and the option came with #3225;
the short section owed on #4932 is not posted by this seat. `bugclasses.json` is not edited: its rows come from
judged findings.
