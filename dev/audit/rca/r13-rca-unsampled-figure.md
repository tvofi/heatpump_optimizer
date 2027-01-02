# r13-rca-unsampled-figure: a learned figure was taken without asking how much stands behind it (#5067, #5070)

**Cause, shared.** The sample count is stored beside each learned figure, and the code that puts the figure into the plan did not weigh it.

- #5067: with one sample, `emitters._raw_uas_and_bends` leaves the nameplate for another base, `emitter_ends(p)[1]`. The base changes in one step, whatever the sample said.
- #5070: with no sample, `_buffer_load_key` keeps the stored rate. `_anchor_moved` takes the count as optional (`samples=None`), the buffer's two calls leave it out, and a missing count reads as "something was learned".

**Process state.** (c), for both.
**Countermeasure.** None new. R13-EMITTER-KNOWN already plans the rule "a value with no samples gives way", and R13-SEAM-LEARN-EVIDENCE one row per learner with its count. Two facts below are for them.

## Reproduction

#5067: `dev/audit/harnesses/emitter_first_sample.py --truth 1 --samples 1 --no-plan --tree <tree>`. The sample agrees with the plan, so the output should stay. kW at 31 °C water:

| house | no sample | one, v12.0.0 | one, fix 4989674191 |
|---|---|---|---|
| radiators above, floor heating below | 10.93 | 4.59 | 10.84 |
| two floors of radiators | 13.33 | 1.45 | 13.76 |
| one zone, radiators | 13.33 | 1.56 | 13.87 |
| one zone, floor heating | 9.33 | 8.48 | 9.10 |
| no valve (null) | 13.33 | 13.33 | 13.33 |

v11.3.4 gives 4.59 in the first house, as v12.0.0. With `--samples 0` both trees print the nameplate everywhere.

#5070: `probes/p5070.py` and `probes/reach.py` on `refs/heads/probe/pre-t-rca-r13-hotfixes`, a 750 l tank. A rate 8 times the default with 0 samples is kept on v12.0.0, with and without the volume anchor, and gives way to the default at the fix. Null: with 1 or 200 samples both trees keep it.

## Which change brought it

- #5067: #5016 (`d18153d741`, v11.3.4), which brought the learned strengths with their own base.
- #5070: #27 (v3.6.1) for the value. Its loader reads the old flat 6.0 °C/h and clips it to the new bounds (read, not run). #5033 (v12.0.0) had half the repair and took it back: `382a0517a3` passed the count, so a store without an anchor gave way at 0 samples, and seven hours later `84d8744ef7` removed it to keep a rate the owner had set. The save then writes the anchor beside the unlearned value.

## Process state: (c)

Both had tests, and the tests agreed with the code.

- #5016 asserted that with `count > 0` the learned figure reaches the model. It had no check that a sample which agrees leaves the plan alone.
- `84d8744ef7` also added the checks in `tests/guard_pins.py` (`_r12_late4997_buffer_pins`, cases 1 to 3) that require a stored rate with 0 samples to be kept, as "owner-set". The store holds nothing that tells such a rate from an old default, so the fault was the expected result.

D2's step 5 was in force: "every learner driven together under error in another's covariate". It asks for bias, not for the step at the first sample. D1's step 2 mutates stores and loads the previous release's record, but its marks are a completed cycle and a quarantined part. A plausible value that nobody learned passes.

Found by: a live installation, both, and the round's D15 (D15-s2-78, D15-s2-79). Owners: D2 for #5067, D1 for #5070.

## Reach

Each learned figure with a count, loaded with 0 samples at the fix (`probes/reach.py`, `probes/dhw.py`):

| figure | gives way at 0 samples? |
|---|---|
| buffer rate, COP scale | yes |
| solar aperture | yes, by the code |
| lower floor's loss ratio | yes, 1.4 reads as 1.0 |
| hot-water standby rate, without its anchors | yes |
| **hot-water standby rate, with its anchors** | **no, 4 times the setting is kept** |
| **house heat-loss scale** | **no, 1.4 is kept** |

The two rows in bold have #5070's shape. That an installation holds such a value was not shown. Whether re-anchoring (`_reanchor`) can write a house scale with no count on purpose was not settled. R13-EMITTER-KNOWN's list names hot water and not the house heat-loss scale: that row has to be added or ruled out there.

Class: `N-confounded-learner` and `P2` in the round's table. Both are audit classes with planned work, so no second barrier is proposed.

## Cost test

Minutes of wall-clock per release, chances estimated from one escape each.

| | open | releases since it began | cost per release | check | over 42 runs |
|---|---|---|---|---|---|
| #5067 | 10.3 h | 3 | 205 min | 16 s, 11 houses | 11 min |
| #5070 | 5.3 h | 227 | 1.4 min | 0.7 s, 8 loads | 0.5 min |

Both shipped checks pay.
