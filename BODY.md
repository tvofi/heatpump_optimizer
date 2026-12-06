R11-MUTPIN-diagnosis: classifies every mutation site in `custom_components/heatpump_optimizer/diagnosis.py`. It lands the two `killed_by` pins the mutpin box drained at 004f30d3f5 (`seats/diagnosis` at f7748d81fa). It also adds three checks to `tests/features_model.py`, which kill the four sites no closure driver killed. No production line changes.

Kill rate: **6 killed / 6 sites in scope**, 0 equivalent, 0 gap. Whole module: 14 of 14 RATCHETED sites disposed, 0 unpinned.

| site (triage_key) | state | killing check |
|---|---|---|
| `diagnosis.py:100 GUARD_OFF` (`attribute GUARD_OFF 6b5b232a`) | killed, drained pin | `tests/typing_ruler.py` |
| `diagnosis.py:142 GUARD_OFF` (`diagnose_record GUARD_OFF 6f3e5c55`, the register row) | killed, drained pin | `tests/typing_ruler.py` |
| `diagnosis.py:106 GUARD_OFF` (`attribute GUARD_OFF 2967de67`) | killed | features_model.py "an infinite realised value is skipped: no contribution, a finite unexplained term" |
| `diagnosis.py:109 GUARD_OFF` (`attribute GUARD_OFF 9b83418c`) | killed | features_model.py "a realised value equal to the planned one costs no swap simulation, and one differing by exactly the 1e-9 tolerance is swapped" |
| `diagnosis.py:109 CMP_BOUND` (`attribute CMP_BOUND 9b83418c`) | killed | same check, its 1e-9 row |
| `diagnosis.py:119 CMP_BOUND` (`attribute CMP_BOUND 660e749a`) | killed | features_model.py "a room shift of exactly 0.005 K (half the published 0.01 K step) is attributed, not dropped" |

How each new check reaches its site:
- **106**: the existing nan check could not kill `if False:`. A nan swap yields a nan delta, which `abs(delta) >= 0.005` already drops. The real `ThermalModel` turns a realised outdoor of +-inf into a room of +-inf, so the mutant publishes `contributions {'outdoor_temp': +-inf}` and an infinite `unexplained`.
- **109 and 119**: `_DiagEchoModel` is a duck model whose room after a step is the outdoor input, and it counts its `simulate_step` calls. A swap's room shift therefore equals the input difference exactly, so each bound is driven at its edge. Each case is planned 0.0 against realised 0.0, 1e-9 and 0.005.
- **109**: the guard's only observable effect is the skipped simulation: one call instead of two on a Raspberry-Pi-class target. The report is identical either way, so the check counts calls, not contributions.

Where the checks live: `tests/features.py` is frozen (`dev/audit/harnesses/features_freeze.py`). A first cut that added 49 lines there was refused by entities.py: `tests/features.py has 106501 lines, above the 106452 tests/features_frozen_budgets.json records`. The span's production modules are `diagnosis` (no seam row, so `surface`) and `thermal_model` (`model`). The tie goes to `model`, first in ORDER, so the span goes to `features_model.py`, whose recorded closure already holds both modules. `features_freeze.tree_refusals` reads `[]` at the head. The duck model is new code there (`_DgEchoModel`), not a copy of features.py's `_DiagFakeModel`.

Register: the row `custom_components/heatpump_optimizer/diagnosis.py:diagnose_record GUARD_OFF 6f3e5c55` in `tests/mutation_survivors.json` is now covered by its `killed_by` pin. `record_survivors` keeps only unpinned rows, so the next ledger write retires it. This diff leaves the file to that writer.

Re-measured at the merge base 8a9c9a5e54: every one of the six sites is on the line the box drew, and no other PR pinned any of them. Nothing is out of scope.

D12: no `custom_components/` or `www/` line changes, so no combination matrix is owed. Goldens: untouched.

## Head

9860abfc804266531c46fee722fa24b425af462e (merge base and origin/main 8a9c9a5e54, 2026-12-06T10:48:20Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 8a9c9a5e54...HEAD --spec <spec> --cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py"`. The spec holds the four mutants exactly as `mutation_table.inventory()` draws them:

```
PROOF 106_GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF 109_GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF 109_CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF 119_CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

The `--spec` run of the same command printed `SURVIVED NULL` and then `KILLED` for each mutant. Applied one at a time, each mutant fails only its own check:
- 106: `[{... 'contributions': {'outdoor_temp': inf}, 'unexplained': -inf}, {... {'outdoor_temp': -inf}, 'unexplained': inf}]`
- 109 GUARD_OFF: `{0.0: (2, {}), ...}`
- 109 CMP_BOUND: `{1e-09: (1, {}), ...}`
- 119: `{0.005: (2, {})}`

Each run prints `1 of 69 FEATURE CHECKS (MODEL SEAM) FAILED`.

Rule C printed `ADVISORY ... the mutant edits no line the diff added` for all four. That is this group's shape: the pins are for production lines the diff does not change.

Drained pins, re-verified here: `mutant_run.py --spec <100 and 142 GUARD_OFF> --cmd "env PYTHONPATH=tests/hastub python3 tests/typing_ruler.py"` printed `SURVIVED NULL`, `KILLED 100_GUARD_OFF` and `KILLED 142_GUARD_OFF`.

## Null control

On the unmutated head, `PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 69 FEATURE CHECKS (MODEL SEAM) PASSED`, including the three new checks. Production is byte-identical to main, so this is main's behaviour. The probe's inert edit (a comment line appended to `diagnosis.py`) also stays green, so no check kills an arbitrary change.

## Figures

- unpinned GUARD_OFF sites in diagnosis.py: base 4, head 0 -- `python3 tests/mutation_table.py --list GUARD_OFF | grep -c 'UNPINNED custom_components/heatpump_optimizer/diagnosis.py:'`
- unpinned CMP_BOUND sites in diagnosis.py: base 2, head 0 -- `python3 tests/mutation_table.py --list CMP_BOUND | grep -c 'UNPINNED custom_components/heatpump_optimizer/diagnosis.py:'`
- every other RATCHETED operator (CLAMP_DROP, RAISE_DEL, RETURN_DEL, BOOLOP, CONST): 0 unpinned at base and head, by the same `--list <KIND>` command
- all diagnosis.py sites: 14 at base and head (GUARD_OFF 8, RETURN_DEL 4, CMP_BOUND 2) -- `python3 tests/mutation_table.py --list <KIND> | grep -c ' custom_components/heatpump_optimizer/diagnosis.py:'`
- gate scope: `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (doc_claims, entities, features_model) -- `python3 tests/closure.py select --diff 8a9c9a5e54 --workdir "$D"`
- scoped scripts at the head: doc_claims `ALL 449 checks PASSED`, entities `ALL 2896 ENTITY CHECKS PASSED`, features_model `ALL 69 FEATURE CHECKS (MODEL SEAM) PASSED` -- `PYTHONPATH=tests/hastub python3 tests/<script>.py`
- structure ratchet: `STRUCTURE RATCHET PASSED` -- `python3 tests/structure.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
