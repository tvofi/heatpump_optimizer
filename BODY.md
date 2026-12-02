Issue #3789's closing condition (D7-s1-06, ADR-002 part 2, the reader's clock) already holds at main: #3930 left `inputs.py` with no Home Assistant import, and the finding's harness prints only the two carriers ADR-002 keeps, `setpoint_check` (edge `issues`) and `snapshots` (edge `store`). No production line is left to remove. Nothing in the tree pinned the closure: `tests/ci_budgets.json` capped `archscore.layer_violations` at 22, so a regressed layering passed, and `doc_claims.py`'s `check_ha_free_imports` imports modules, which executes no function-scope import. This PR re-records that one row down to 2, the value `vector.measure` derives, so the ci-ratchet refuses a new carrier. It also corrects `doc_claims.py`'s comment on `_HA_REACHED_THROUGH_GLUE`, which still said part 2's four modules rode on `inputs.py`'s clock import. No new test, so `tests/features.py` and its seam scripts are untouched (carry item 3d3d23cb: nothing to move). The body carries no closing keyword. The R11 roster lists 3789 in this group's `issues` and in no group's `fixes`, so pr-contract's derived intended list refuses one. Closing the issue on these figures is a roster disposition, and this seat may not write the roster.

Carry 0 (issue 3789, D7-s1-06): delivered as above. At the merge base, the CARRIER lines left are setpoint_check and snapshots only (## Figures), and the lowered ratchet row now pins that.

Carry 1 (item 3d3d23cb, features freeze): this diff adds no span to tests/features.py and no new script, so no span moves, `script_runs_per_push` and `script_runs_full_case_pr` stay unraised, and nothing is re-pinned.

Alternatives considered: a new seam-script check that walks the import graph for HA edges would duplicate the archscore layering metric (`tools/audit/archscore/metrics/layering.py`), a parallel mechanism (`fixer.md` step 17). It would also raise `script_runs_per_push`. The ratchet row is the existing owner of this number.

## Head

afe21b67d137cabf199b861acff1cd4ffb9448aa, merge base 42d4b33cf33334bf79fdf5f6e1486221d948430e (origin/main at 2026-12-02T04:42Z).

## Mutation proof

Planted a function-scope `from homeassistant.util import dt as dt_util` in a new `_planted_clock` in `custom_components/heatpump_optimizer/inputs.py`, the shape #3930 removed. `vector.measure` then reads `layer_violations` 6 (the 698eeeb2ab count). Fed through `tests/ci_ratchet.py`'s `compare` it prints `GREW  archscore.layer_violations: 6 (budget 2)` at the new cap, and `ok    archscore.layer_violations: 6 (budget 22)` at the old one. The harness under the mutant prints 6 CARRIER lines. Restored with `git checkout -- custom_components`.

## Null control

The unmodified tree at the merge base: `vector.measure` gives `layer_violations` 2, and `compare` prints `ok` at both caps, 22 and 2, so the lowered row grades the clean tree green. The harness at 698eeeb2ab (the carry's measuring ref) prints 6 CARRIER lines: disinfection, price_model, quiet_windows, setpoint_check, snapshots and sysid. At the merge base it prints 2. The instrument does move under the defect.

## Figures

- harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s1/m7_layer_edges.py` (sha1 2ef176ccc0188e832569b5280a0184e1a3b80855, from the tree at 42d4b33cf3), run at 698eeeb2ab: CARRIER disinfection, price_model, quiet_windows, setpoint_check, snapshots, sysid; `RESULT layer_violations=6`
- same harness at 42d4b33cf3 (merge base, equal to this head's production tree): `CARRIER setpoint_check (0 -> 2): edges issues`, `CARRIER snapshots (0 -> 2): edges store`; `RESULT layer_violations=2`. Each remaining line is a module ADR-002 keeps.
- `archscore.layer_violations`: `python3 -c "import sys; sys.path.insert(0,'tools/audit'); from archscore import vector; from pathlib import Path; print(vector.measure(Path('.'), None)['layer_violations'])"` gives 2 at the merge base and 6 under the mutant above
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` gives `MODE: SCOPED`, running tests/doc_claims.py and tests/entities.py. Both ran with `PYTHONPATH=tests/hastub`, along with `tests/ci_ratchet.py --self-test`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED

## Red checks

none

## Forward-carry

none

## Friction

none
