A buffer cooling rate that no sample ever moved was loaded as if it had been learned, with or without the volume anchor. An old flat 6.0 °C/h, clamped to the tank's upper bound, then stood for good on a house with a throttling valve, where the learner does not run. Every save wrote the anchor beside it, so from v12.0.0 on it looked confirmed.

One rule, `_gives_way` in `thermal_learning.py`, now answers for the buffer rate, the COP scale and the solar aperture: a stored ratio yields when its setting was edited or when its count is 0. No threshold, and no case for a value at a bound. `_anchor_moved` keeps the one question of whether the setting was edited, which is all `_needs_anchor_save` asks. The prior it yields to is the rate in the entry's options, else the tank's own; before, it was read from the live parameters, which carry the learned rate, so a volume edit and a snapshot restore restarted from the learned value.

Closes #5070.

**What the owner should know before merging.** Three checks from #4997 (`_r12_late4997_buffer_pins`, cases 1 to 3) kept a 0-sample rate found only in the store, as set by the owner. They contradict #5070, because the store holds nothing that tells such a rate from the old default. They now put the rate in the entry's options, where `set_thermal_parameters` has written it since v6.7.10, and it is kept there. **A rate set through that action on v2.6.0 to v6.7.9, never set again and never followed by a sample, is lost** and has to be set once more.

- COP scale: a 0-sample scale is the configured one or a probe's dither step; every measured step raises the count. It now restarts at the configured scale. Under a COP map it loads as before.
- Solar aperture: the fold raises `n` before it can move the scale, so no learned aperture has `n` 0.
- A store with no count at all: no release tag wrote a rate without its count. The rate is kept at that load; the save that follows records the count as 0, as before, so a later start gives it the default.

## Head

9ab077303b3c4a4d65b30f790e700b61d1b0b491

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe` on the line of the 0-sample rule, at 2687ea4cd61 (the production code of this head):

```
PROOF custom_components/heatpump_optimizer/thermal_learning.py:125 RETURN_DEL: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

The diff's `LINE_REVERT` mutants call a helper whose arguments changed and would die of a `TypeError`, so the rule's own line is the proof.

Ten mutants by hand on the added lines, each red by name in `_r12_late4997_buffer_pins`: the 0-sample test removed, limited to stores without an anchor (the old rule), widened to a missing count, widened to every count; the count not passed for the buffer; the prior read from the live parameters; the configured rate ignored; the anchor comparison off, and true for an unreadable anchor; the edit branch not yielding.

`python3 tests/mutation_table.py --scope changed --base origin/main --pin-killed`: 8 new sites, 8 pinned, 0 left unpinned; the same with `--max 0` accepts. Five pins of lines this diff rewrote are removed.

## Null control

With `thermal_learning.py` at the merge base and the tests of this diff, 4 of the 14 checks are red: the unlearned rate, the snapshot restore, the volume edit, and the COP scale with the aperture. Green on both trees: learned rates with 1, 10 and 400 samples at two values, with and without the anchor; a changed tank volume starting again; a house without a buffer; no write at a start for a store with every anchor.

Combination matrix, driven through `async_load` in the same function: no valve, throttling valve, two stores, combi; each with a store without the anchor and with it, and a second start from what the first one saved.

Golden drift: none, so no claim. Three fixtures changed in the tests, none by weakening a check: two stores held a learned ratio with a count of 0, which no learner writes (`_la_teach`'s aperture in `features_model.py`, `_a6_enrich` in `finite_boundary.py`), and now hold a count. With counts behind it, the boundary sweep showed that a refused or superseded ratio takes its count along, as the loader did before; `store_schema.py` declares that with `whole=`.

## Figures

- every golden scenario matches main: `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`
- 1214 guard pins pass: `python3 tests/guard_pins.py`
- 1199 model checks pass: `python3 tests/features_model.py`
- 167 boundary checks pass: `python3 tests/finite_boundary.py`
- which scripts the diff reaches: `python3 tests/closure.py select --diff origin/main --workdir .`
- no structure budget raised, `class_excess_loc` lowered: `python3 tests/structure.py`

The scoped gate's 34 scripts were run one by one at 2687ea4cd61: 33 pass. `python3 tests/typing_ruler.py` is red in this box with the same error counts on main, in four modules this diff does not touch; with `HPO_TYPING_PYTHON` unset it passes without the census, so **the census is left to CI**. The plan figures of #5070 were not measured again. No real heat pump or Home Assistant was used.

## Architecture score

Architecture score: dS +0.0000 NULL

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
