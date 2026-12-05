Mutation-test debt for `custom_components/heatpump_optimizer/climate.py` (R11-MUTPIN-climate): lands the one pin the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/climate` of c9b20323bd), applied with `mutation_table.apply_drained` against this tree, which re-keyed it unchanged (`changed`). Kill rate 1/1 sites in scope killed and pinned; 0 equivalent, 0 gap. The module's survivor register (`tests/mutation_survivors.json`) and `survivor_triage/` hold no climate.py row at base or head, so nothing else is in scope. No site moved and no other PR pinned it between the measured head and the merge base: they are the same commit.

The site: `HeatPumpOptimizerClimate.hvac_action RETURN_DEL d7923b87`, the trailing `return None` of a property typed `-> HVACAction | None`. At runtime `pass` falls through to the same `None`; the kill is static: `tests/typing_ruler.py` counts one new mypy `return` error (`errors` and `by_code[return]` grow 0 -> 1) on the mutated tree, which is the property it pins (every path of a typed function returns explicitly). The same disposition is already recorded for the identical `return None` site in `native_current_temperature` (`... RETURN_DEL d7923b87`, killed_by `tests/typing_ruler.py`).

D12 combination matrix: n/a, the diff is one ledger file under `tests/mutation_ledger/killed_by/`; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction.

## Head

2bdf91992b084e06572b1b4b892e9527789b2f64, merge base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (= origin/main at 2026-12-05T21:48Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/typing_ruler.py'` (PYTHONPATH=tests/hastub), the spec one mutant replacing the `return None` between `return HVACAction.IDLE` and `def preset_mode` with `pass` (context included so `old` occurs once):

```
mutant_run: per-mutant timeout 66s = max(60, 3 x max(tests/typing_ruler.py recorded 1s, this host's baseline 22.1s))
SURVIVED NULL
KILLED hvac_action_return_del
```

Reason, from `tests/typing_ruler.py` on the mutated archive: `climate.py 1`, `FAIL errors did not grow [recorded 0, measured 1 (+1)]`, `FAIL by_code[return] did not grow [recorded 0, measured 1 (+1)]`.

## Null control

The NULL mutant (no edit) SURVIVED the same command above, so the kill is the edit's. Unmutated head: `tests/typing_ruler.py` passes (the drain's baseline `rc=0 failed=0`, and the NULL run here). The drain's own null control, `climate.py:41 NULL_COMMENT`, survived every driver in play (`seats/climate/drain.log`).

## Figures

- climate.py unpinned sites, base 1 -> head 0: `python3 tests/mutation_table.py --list RETURN_DEL | grep 'heatpump_optimizer/climate.py' | grep -c UNPINNED` (base 1, head 0); CONST (1 site) and GUARD_OFF (13 sites) read 0 at both ends; BOOLOP, CLAMP_DROP, CMP_BOUND, RAISE_DEL draw no climate.py site. The null control for the count is the base reading of 1, which a rule that missed the site would read as 0.
- Kill rate: 1 killed / 1 in scope; equivalent 0; gap 0 (sites in scope = the base's UNPINNED climate.py rows of `--list` over every LISTED operator).
- Survivor rows for climate.py: `grep -c heatpump_optimizer/climate.py tests/mutation_survivors.json` reads 0; `ls tests/mutation_ledger/survivor_triage/ | grep -c climate` reads 0.
- Scope: `python3 tests/closure.py select --diff 004f30d3f5` prints `MODE: SCOPED -- 1 script(s) run, 39 scoped out`, running `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED`, rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
