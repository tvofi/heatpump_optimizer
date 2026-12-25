Design review: revise 8a1f58553afa592c80ae38068fc0f450c5bd6301 class-open

Group R12-MOVE-M8-LEARNER-STATE, size L, first note. Read against ab7f45c2ad69, the base it names. Main is at 659aa761a9d8 and differs from that base in `dev/programme/RULINGS.md` only.

The seam is right and the move itself is sound. The seat re-ran the note's ten installs and added twelve: every learner bit is the same. It is `revise` because the prototype empties part of the diagnostics download without the note saying so, because one ownership claim is false, and because the setup matrix the owner ordered is missing. All three are small; no re-cut of the shape is asked for.

## Revise points

**1. `class-open`: readers that name a moved field as a string are missed, and diagnostics goes empty.** Five places in `coordinator.py` (base lines) still look on the coordinator for a field that has left it: line 2579 (`LEARNERS`, `"_curve_learner"`), lines 2606 to 2608 (`getattr(coord, "_cop_scale", None)`, `"_cop_samples"`, `"_house_heat_loss_scale"`) and line 3340 (`_view("_measured_cop")`). Measured with the note's `flags` install at 200 cycles, through `async_get_config_entry_diagnostics` on both trees:

| diagnostics key | base | prototype |
|---|---|---|
| `cop_scale` | 0.8844 | null |
| `cop_samples` | 100 | null |
| `house_heat_loss_scale` | 0.9414 | null |
| `curve_learner` | its summary | absent |
| `cop_learner` | its view | "unavailable" |

- Nothing raises, because the defaults and the diagnostics guard hide it. The note says the logger name is the "one visible change"; `proto/bits.py` never builds the diagnostics, so its "same" does not cover this.
- Existing checks do not close it: `tests/entities.py:31173` asks for a `cop_samples` value on a real coordinator. The seat found no such check for `cop_scale`, `house_heat_loss_scale`, `cop_learner` or the curve learner's summary.
- Fix wanted: name these five sites in the shape as readers to re-point; put the whole diagnostics payload in the bit comparison; add a check on a real coordinator that each of the five keys has a value.
- The same class in tests: `tests/nightly_ha.py:1837` and `:1838`, `tests/features.py:78735` and `:79058` name moved fields as strings. `proto/tests_map.py` rewrites dotted names only, so it leaves them, and three of the four have a default that hides the loss. List them in part 1.
- Shown to be cheap: re-pointing the five sites on the prototype makes the diagnostics payload byte-identical to the base again, and the score stays at +0.6118.
- Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR1)

**2. `architecture-unsound`: "no learner field has a second writer" is false as written.** The coordinator still changes four learner objects through their methods (base lines): `_flow_bias` through `observe_water` (6019) and `advance_coupling` (8968), `_vent_cusum` through `release_if_starved` (8630, which clears `tripped` and `stat`), and `_freq_map` through `observe` (9708). On the prototype these are calls such as `self._learned.freq_map.observe(...)`. The planned boundary check looks for a field being set, so it cannot see them.
- Fix wanted, either one: give each a named method on `ThermalLearning`, as the note does for `reset_house` and `adopt_house`; or state the four as the remaining outside folds with the reason each stays, correct the claim, and have the boundary check hold exactly that list.
- Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR2)

**3. `class-open`: the combination matrix is missing.** The owner's order of 25 December blocks a design whose matrix leaves out a supported combination. The note has ten installs and a list of what is not shown. Neither names a wood tank, a room source, frequency control or the no-cooling setting. The matrix can be short, because one rule serves every row: the learners' document, the diagnostics and the plan are bit-identical, so no row can be worse.
- Fix wanted: a table with a row per kind of setup (zones, emitters, valve modes, stores, heat sources, actuators, heating and cooling, optional sensors), each naming its install in `proto/bits.py` or the reason it stays as today.
- The table below gives most of the rows. Two are still open: a hybrid source and zone groups that learn their own split. The seat's runs of both were the same, but nothing folded there, so they prove nothing about those folds.
- Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR3)

## Decision, not a revise point

`decision: orchestrator`: the start order against R12-OWNER-CIRCULATION-PLANNING. The note asks for this and is right to: head 0d93479e41e9 is not in main, it changes learner functions this move takes, and M8's `after` list in PLAN.json does not name it. Recommendation: add the edge and start on its merge, because the move is scripted and a moved base costs a re-run. No fixer starts before the ruling is quoted.
- Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR4)

## What was measured

**Architecture score.** `vector.py` on the base and on the base with `proto/shape.patch` applied, then `score.py --delta`: dS +0.6118, IMPROVES, no rise. Terms: `coord_footprint` +0.2645, `coordinator_multiassigned_attrs` +0.3145, `literal_clone_copies` +0.0328. "After" is measured on the prototype, not estimated, and equals the note's figures. With point 1 repaired it is the same. Point 2 is not in that figure. `tests/structure.py` on the prototype reports 7 budgets improved and no refusal, as the note says.

**Bits, the note's ten installs:** all the same, 385 lines each.

**Bits, twelve more installs.** The note's script, extended: 384 cycles, the drift watch and the frequency observer called every cycle, two real solves per install with the plan compared. All the same, 389 lines each.

| install | what it exercised |
|---|---|
| one zone, `smart_read` valve, buffer, heat meter | house 126, COP 174, baseline and capacity; buffer 0, as a throttling valve intends |
| two zones, `manual` valve, both read | splits 150, aperture |
| wood tank with coil and hot water | house 126, COP 168 |
| combi store with valve | house 126, COP 168 |
| heat curve entity commanded | 2 comfortable days, flow bias 85 |
| frequency control | 2 entries in the frequency map's saved form |
| external heat with a flag | house 79 against 97 without it |
| room source (stove with a power reading) | house 97, COP 156; no fold of its own coefficient shown |
| no cooling circuit | house 97, COP 156 |
| two zones, every fifth replay fails | splits 104, house 85 |
| hybrid source | same, but **no fold happened** |
| zone groups, no indoor sensor | same, COP 168, but **no house fold and no split** |

**Not run by this seat:** the test suites on the prototype (part 1 does not exist yet), an independent plant, the note's two fault controls, and the scripts on the circulation head. An independent plant would add nothing where the plan and every parameter are bit-identical.

## Checked and accepted

- Owner and seam: no other module of the package reads a moved field from the coordinator, and no sibling design read here (zone learner, learners-sysid, emitter conductance, M2, cycle lifecycle) claims this store.
- Simplicity: no gate, threshold, constant or branch on the kind of house is added.
- Size: one new module, one hot file, tests first. It fits an L, and the note says when part 1 becomes its own pull request.
- Goldens and claims: none move, which the bits support for learner state and plan.

## Notes for the fixer

- `LearningPorts` has 34 callables, several typed `Any`. Type them while the three typing errors are closed, and drop any port with a single reader that can take the value as an argument.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR5)
- `accuracy.py:845` and `:938` and `sysid.py:2271` cite moved functions by their old coordinator names in comments; update them with the move.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR6)
- The group's plan entry waits for the handoff of R12-SIMPLIFY-P06, for which no handoff ref exists yet. Re-read the three functions the note names once it does.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR7)

Seat token count: not reported by the harness.
