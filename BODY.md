Mutation-test debt for `custom_components/heatpump_optimizer/ledger.py` (R11-MUTPIN-ledger): lands the three pins the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/ledger` of db4aa9f4f4), applied with `mutation_table.apply_drained` against this tree (`changed`), which re-keyed each one unchanged. Kill rate 3/3 sites in scope killed and pinned; 0 equivalent, 0 gap. The drain left 0 survivors (`survived.json` `{}`), and `tests/mutation_survivors.json` holds no ledger.py row at base or head. `git log 004f30d3f5..0718b3c629 -- custom_components/heatpump_optimizer/ledger.py` prints nothing, so no site moved between the measured head and the merge base, and no other PR pinned one (all three read UNPINNED at the merge base).

The sites, each killed by an existing `tests/features.py` check in the ledger block (`# --- #23 + ledger arithmetic`):

- `_clean_month CMP_BOUND 06dc2fd2` (`>= 1` -> `> 1` on the meta filter): the mutant drops a first-fold meta entry (count 1) before its `sum` leaf is validated, so a month whose meta `sum` is a bad leaf (`"12,5"`, `[1.0]`, NaN, `True`) is kept instead of quarantined; the four #1518 checks fail with `months kept: ['2025-06', '2025-07']`.
- `MonthlyLedger.meta_mean RETURN_DEL efa7bc31`: `meta_mean` returns None; "the ledger's month adds up to the hand-computed bill" raises `TypeError: unsupported operand type(s) for -: 'NoneType' and 'float'`.
- `MonthlyLedger.from_dict GUARD_OFF 102ddcc3` (`if isinstance(months, dict):` -> `if False:`): every load comes back empty; the wrong-shape quarantine and #1518 checks fail with `months kept: []` (8 of 14 block checks).

D12 combination matrix: n/a, the diff is three ledger files under `tests/mutation_ledger/killed_by/`; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction.

## Head

fda2213fe9dfd4a7d1820f8943140e7de7000194, merge base 0718b3c629e8df7da8167fb20d604ccd7ca593e5 (= origin/main at 2026-12-06T13:55Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py '# --- #23 + ledger arithmetic' '# --- #34 at the solver' --prelude \"exec(open('<prelude>').read())\""`, the prelude written by `features_block.py --emit-prelude <prelude> '# --- #23 + ledger arithmetic' '# --- #34 at the solver'` (one statement, the `MonthlyLedger as _Ledger` import), the spec the three drained mutants with their `old` lines verbatim:

```
mutant_run: per-mutant timeout 6705s = max(60, 3 x max(tests/features.py recorded 2235s, this host's baseline 1.0s))
SURVIVED NULL
KILLED clean_month_CMP_BOUND
KILLED meta_mean_RETURN_DEL
KILLED from_dict_GUARD_OFF
```

The failing checks per mutant (the same block run on each mutated tree) are the ones named in the site list above.

## Null control

The NULL mutant (no edit) SURVIVED the same command, so each kill is its edit's. Unmutated head: the block prints `ALL 14 FEATURES BLOCK PASSED`. The drain's own null control, `ledger.py:41 NULL_COMMENT`, survived every driver (`seats/ledger/drain.log`).

## Figures

- ledger.py unpinned sites, base 3 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/ledger.py' | grep -c UNPINNED` per LISTED operator, base -> head: CMP_BOUND 1 -> 0 (16 sites), GUARD_OFF 1 -> 0 (40), RETURN_DEL 1 -> 0 (22), BOOLOP 0 -> 0 (8), CLAMP_DROP 0 -> 0 (6), CONST 0 -> 0 (6), RAISE_DEL draws no site; 98 sites in all. The null control for the count is the base reading of 3, which a rule that missed the sites would read as 0.
- Kill rate: 3 killed / 3 in scope; equivalent 0; gap 0 (sites in scope = the base's UNPINNED ledger.py rows of `--list` over every LISTED operator).
- Survivor rows for ledger.py: `grep -c heatpump_optimizer/ledger.py tests/mutation_survivors.json` reads 0; `ls tests/mutation_ledger/survivor_triage/ledger.py | wc -l` reads 4 at base and head (earlier verdicts on other sites, not touched).
- Scope: `python3 tests/closure.py select --diff 0718b3c629` prints `MODE: SCOPED -- 1 script(s) run, 39 scoped out`, running `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED`, rc=0.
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
