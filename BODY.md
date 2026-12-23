Implements `R12-RATCHET-LOCAL-ROWS` (`dev/programme/triage/r11-roundend.md` P808, plus P826's budget-table census for `R11-RATCHET-NEW-ROW-OWN-PR`, `dev/audit/rca/R11-RCA-MODEX.md`).

A number in `tests/structure_budgets.json` is a cap only where main sat at it when it was recorded. `tests/structure.py`'s `unsettled_caps()` finds the rows where that is false and gives each the cap main's own measured trees imply; `ratchet()` and `record_budgets()` then compare as before:

- **PR-local** (main has not landed the row at the merge base): the cap is main's measure at the merge base. A gain owes nothing.
- **Landed, not re-recorded since**: the cap is the lower of the landed tree and its first parent, so main is green at the landing and the next growth is red.
- **Settled** (the table at the `recorded_at` commit already has the row): the recorded number, as today, with no extra measurement. Every row on main is settled now.

An unreadable base table, `recorded_at` or tree fails the check; it never passes by skipping. A table outside the repository, a clone with no upstream and a base with no table keep the absolute check.

**P808's "allowed delta" is zero here, and the owner's review decides that.** The first cut read it as `budget - measure(recorded_at)`. That let a recorded number carry a pull request's own growth, unpriced, because a new row is not a raise to `budget_raise_gate`. Now a pull request that adds a row may not also grow it: land the row first (P826), then raise it under `CLAUDE.md` rule 2. `--record --allow-regression` does not lift this for a PR-local row.

**The landed table still shows the recorded number** until the next `--record` on a base that carries the row. The check prints both, for example `21779 <= 21779 [landed at f43b9619a7d0, not re-recorded since; the table says 21718]`. No merge step has to re-record. Until then each run costs up to two more `measure()` calls.

Alternatives not taken: a per-row recorded SHA in the table (a format change for its readers and the merge driver, and it still leaves the landing red), and a re-record at merge (it writes a budget table and moves the head, refused in R11-RCA-MODEX section 6).

Review note: this changes what `CLAUDE.md` rule 2's ratchet reads for a row main never recorded, so it merges only on the owner's approving review (P808). No budget value, cap, claim file, version or `custom_components/` file changes.

## Head

`5f83b4b901ece5d91fded20ac347a1835b1a1c42`

Base (`git merge-base origin/main HEAD`): `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`
Answers the review at `d064bb503b5a3cdc1dc68390fdf8aa4287b664ac`, round 1:

1. Own growth passing through `recorded_at`: closed. No cap reads `recorded_at`'s tree; `hidden-growth`, `main-fell` and `false-red` are checks in `unsettled_row_self_check()`, merged by the real `ledger_merge.py` in a scratch repository.
2. The landing: closed. `landing`, `touched`, `gains`, `forced` and `stacked` drive the merge commit on main, an unrelated pull request after it, later growth, a later gain and its `--record`.
3. The two surviving mutants: `breached=` and the `origin/main` before `main` order are both pinned (`## Mutation proof`).

## Mutation proof

`mutant_run.py` draws nothing under `tests/`, so each predicate was mutated by hand in a scratch copy and judged by `structure.unsettled_row_self_check()`. The unmutated control passes all 47 checks; 40 of 40 mutants are killed. Mutant, then the first checks that failed:

```
settle: ignore recorded table  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
settle: drop absent  =>  retired: a row main dropped and a branch re-adds is PR-local
settle: everything unsettled  =>  landing: a gain beside the landed row is offered --record | landing: a settled row is absolute again
min->max  =>  gains: the landing is green, past a main that moved again | forced: growth the PR check refused is red on main as well
landing only the landed tree  =>  forced: growth the PR check refused is red on main as well
landing only the parent  =>  gains: the landing is green, past a main that moved again
ancestor test off  =>  stacked: a branch cut from the landed branch is judged at its base
always PR-local  =>  landing: main is green at the merge that lands the row | landing: the next PR's growth is refused
local not marked  =>  gains: a PR-local gain owes nothing
ref order  =>  origin/main is the base, not a local main that differs
ref only origin  =>  a local main is the base when origin/main is absent
outside-root guard  =>  a table outside the repository has no unsettled rows
no-upstream guard  =>  TypeError: expected str, bytes or os.PathLike object, not NoneType
merge-base guard  =>  an unrelated origin/main fails rather than skips
base err ignored  =>  a base table that is invalid JSON fails | a base table that is not a JSON object fails
base table absent  =>  with no table on main every row is absolute
recorded err ignored  =>  an unresolvable recorded_at fails, and the PR-local row is still judged
first-parent off  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
landing: no stop  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
landing: newest only  =>  touched: the landing is where the row came in, not the last edit | broken: a landing that cannot be traced fails the row
landing err dropped  =>  broken: a landing that cannot be traced fails the row
landing table err  =>  broken: a landing that cannot be traced fails the row
unmeasured cap passes  =>  a PR-local row whose base cannot be measured fails
metric missing  =>  KeyError: 'no_such_metric'
dict guard  =>  a base table that is not a JSON object fails
ls-tree err  =>  AttributeError: 'NoneType' object has no attribute 'strip'
absent file  =>  with no table on main every row is absolute
json err  =>  json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
ratchet: caps not applied  =>  main-fell: own growth back up to the recorded number is refused | false-red: main's own growth does not redden a PR that moves nothing
ratchet: table error not counted  =>  a base table that is invalid JSON fails | a base table that is not a JSON object fails
ratchet: row error not counted  =>  broken: a landing that cannot be traced fails the row
ratchet: local gains owed  =>  gains: a PR-local gain owes nothing
ratchet: breached False  =>  a PR-local breach withholds the --record offer from a gain beside it | an absolute breach withholds the --record offer too
ratchet: breached recorded numbers  =>  landing: a gain beside the landed row is offered --record
ratchet: breached drops local  =>  a PR-local breach withholds the --record offer from a gain beside it
ratchet: breached only local  =>  an absolute breach withholds the --record offer too
record: recorded numbers  =>  main-fell: --record refuses that growth too
rev: archive err  =>  a revision without the package is not measured
rev: no restore  =>  KeyError: ('coordinator', 'HeatPumpOptimizerCoordinator')
rev: PACKAGE_DIR  =>  a PR-local row nobody moved passes | hidden-growth: a PR's own growth is refused after main re-records
```

The fix's own revert is `ratchet: caps not applied`. At the reviewed head the reviewer's `recorded_at_sim.sh` reads `hidden-growth` rc 0 and `false-red` rc 1, the two wrong answers.

Guards that no input could reach (`rev-list` failing on a ref just verified, an extracted archive with no package directory, a dash-leading revision) are deleted instead of pinned.

## Null control

The reviewer's own scripts, re-run at this head on `#3735`'s commits:

| run | result |
|---|---|
| `recorded_at_sim.sh hidden-growth` | rc 1, `FAIL module_excess_loc 21599 > 21559 (+40) [PR-local row` |
| `recorded_at_sim.sh false-red` | rc 0, `21599 <= 21599` |
| `landing_sim.sh`, PR head | rc 0, `21779 <= 21779 [PR-local row` |
| `landing_sim.sh`, main after landing | rc 0, `21779 <= 21779 [landed at` |
| `landing_sim.sh`, unrelated pull request | rc 0, same line |
| Run A, `d4bd8ed29e` | rc 0 (absolute rule: rc 1, 21779 > 21718) |
| Run B, A plus ten own lines | rc 1, `FAIL module_excess_loc 21789 > 21779 (+10)` and `FAIL dead_top_level_symbols 11 > 1 (+10)` |
| Run E, A with an absent `recorded_at` | rc 1, `FAIL structure_budgets.json: revision '111111111111' could not be resolved` |
| Run F, `382df86816`, main's gain | rc 0 (absolute rule: rc 2) |

The absolute-rule figure for Run A is the reviewer's `controls.log`; F's was re-run. Run B's plant writes a newline first: `optimizer.py` ends without one at that commit, and without it the plant is a syntax error whose rc 1 proves nothing.

## Figures

- `git ls-files '*_budgets.json'`: 11 budget tables in the repository.
- P826 open question (whether the other budget-table checkers compare absolutely): of the 10 other tables, **9 compare strictly absolutely** (no merge-base delta), **1 is mixed**, and **1 (`tests/structure_budgets.json`) is changed here**:
  1. `dev/governance/config/machinery_budgets.json` — `tools/audit/machinery_ratchet.py` `check()`: absolute (`m[c] <= cap + band`)
  2. `dev/governance/config/machinery_target_budgets.json` — `tools/audit/machinery_ratchet.py` `check()`: absolute vs scheduled target (`m[c] > t + band`)
  3. `dev/governance/config/policy_budgets.json` — `tools/policy/policy_lint.mjs` `checkBudgets()`: absolute (per-file exact; 5 aggregates vs `cap + _band`)
  4. `tests/ci_budgets.json` — `tests/ci_ratchet.py` `compare()`: absolute (`cur > budget`; unrecorded derived key fails as `GREW`)
  5. `tests/coverage_budgets.json` — `tests/coverage_ratchet.py` `main()`: absolute (`measured_pragmas` vs `pragma_cap`, floors vs recorded)
  6. `tests/cycle_budgets.json` — `tests/cycle_lane.py` `run()` / `limit_and_ok()`: absolute vs `row[ch]` (with `RATIO` factor on non-`solves` channels)
  7. `tests/features_frozen_budgets.json` — `dev/audit/harnesses/features_freeze.py` `refusals()` (called by `tests/entities.py`): absolute (`lines`, `spans` membership)
  8. `tests/stress_budgets.json` — `tests/stress.py` `scenario_verdict()`: absolute (`ratio > recorded * SCENARIO_BUDGET_FACTOR`)
  9. `tests/typing_budgets.json` — `tests/typing_ruler.py` `ratchet()`: absolute (`current > budget`; missing `by_code` key has budget 0)
  10. `tests/mutation_budgets.json` — `tests/mutation_table.py`: mixed (`max_survivor_fraction` absolute; `max_unpinned_sites` both absolute and `cap > base_cap` in `total_cap_refusal()`; `unpinned_sites` merge-base-relative in `ratchet_refusal()`)
  11. `tests/structure_budgets.json` — `tests/structure.py` `ratchet()`: absolute for a settled row; main's measured trees for a PR-local or landed, not re-recorded row (this PR)
- The census above is carried from the first cut and was not re-derived this round; only its item 11 changed.
- Seams that compare a structure row with a cap: `ratchet()`, `record_budgets()` (both take `unsettled_caps()`), `improvement_rows()` and `regression_rows()` (they compare what they are given). `git grep -n -E 'improvement_rows|regression_rows' -- tests/structure.py` lists them.
- Rows not settled at this head: 0 (keys of `tests/structure_budgets.json` less those of the table at its `recorded_at`, `8178ae9f36`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.` before the closure commit.
- `./tests/derive_closures.sh --single tests/structure.py`: one file added, `tools/merge/ledger_merge.py`.
- `python3 tools/audit/archscore/score.py --diff <merge base>`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no red predicted.
- `unsettled_row_self_check()`: 47 checks, 8.6 s, added to each `tests/structure.py` run.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` at `5f83b4b901`: `13 TEST SCRIPT(S) PASSED; 33 SCOPED OUT AND NOT RUN`, rc 0.
- `node tools/policy/field_coverage.mjs --only census`: `RESULT read=9 ignored=0 declared_none=0 blind=0 dead=0 refused=0`; `--only budgets`: rc 0.
- `node tools/policy/policy_lint.mjs --budgets`: corpus and always-loaded inside their bands; no governance file is in the diff.
- The simulations and the controls ran at `64d5214c03`, the mutants at `18c6533711`. `git diff 64d5214c03 5f83b4b901 -- tests/structure.py` is docstring text only.

## Red checks

`none` at this head: it has no CI run yet. The `gate` line of the previous body was about `d064bb50`.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


