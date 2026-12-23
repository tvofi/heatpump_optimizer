Implements `R12-RATCHET-LOCAL-ROWS` (`dev/programme/triage/r11-roundend.md` P808, plus P826's budget-table census for `R11-RATCHET-NEW-ROW-OWN-PR`, `dev/audit/rca/R11-RCA-MODEX.md`).

A number in `tests/structure_budgets.json` is a cap only where main sat at it when it was recorded. `tests/structure.py`'s `unsettled_caps()` finds the rows where that is false and gives each the cap main's own measured trees imply; `ratchet()` and `record_budgets()` then compare as before:

- **PR-local** (main has not landed the row at the merge base): the cap is main's measure at the merge base. A gain owes nothing.
- **Landed, not re-recorded since**: the cap is the lower of the landed tree and its first parent, so main is green at the landing and the next growth is red.
- **Settled**: the recorded number, as today, with no extra measurement. Main decides this, not the branch: a row is settled when the table at the `recorded_at` that **main's own table carries at the merge base** already has it. Every row on main is settled now.
- **Re-recorded on this branch, not yet on main**: the recorded number, but only where it does not exceed the landed cap or where it raises main's number, which `budget_raise_gate` prices. So `recorded_at` alone moves no cap, in either direction.

An unreadable base table, `recorded_at` or tree fails the check; it never passes by skipping. If only main's own `recorded_at` is unreadable, main's numbers are the caps. If a landing cannot be read, a re-record is the repair, held at main's measure at the merge base. A table outside the repository, a clone with no upstream and a base with no table keep the absolute check.

**P808's "allowed delta" is zero here, and the owner's review decides that.** The first cut read it as `budget - measure(recorded_at)`. That let a recorded number carry a pull request's own growth, unpriced, because a new row is not a raise to `budget_raise_gate`. Now a pull request that adds a row may not also grow it: land the row first (P826), then raise it under `CLAUDE.md` rule 2. `--record --allow-regression` does not lift this for a PR-local row.

**The landed table still shows the recorded number** until the next `--record` on a base that carries the row is itself on main. The check prints both, for example `21779 <= 21779 [landed at f43b9619a7d0, not re-recorded since; the table says 21718]`. No merge step has to re-record. Until then each run costs up to two more `measure()` calls.

Alternatives not taken: a per-row recorded SHA in the table (a format change for its readers and the merge driver, and it still leaves the landing red), and a re-record at merge (it writes a budget table and moves the head, refused in R11-RCA-MODEX section 6).

Review note: this changes what `CLAUDE.md` rule 2's ratchet reads for a row main never recorded, so it merges only on the owner's approving review (P808). No budget value, cap, claim file, version or `custom_components/` file changes.

## Head

`51dfd3f263bcb623831fdfe9251a6b7e85606a45`

Base (`git merge-base origin/main HEAD`): `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`
Answers the review at `80d94119ea65f630997a2ce6c6a209600090c0c2`, round 2:

1. Rolling `recorded_at` back: closed. The branch's `recorded_at` no longer decides whether a row main holds is settled. The opposite edit is closed too: pointing `recorded_at` at main's tip settled a landed row at a number above its landed measure. Checks `rollback:`, `roll-forward:` and `main unrecorded:`.
2. The raw `git init`: closed. The self-check builds its repository with `throwaway_git_init` and runs whole inside `throwaway_git_environ()`, so the git calls of `_git_out`, `measure_at_rev` and the merge driver take that environment as well. `tests/closures.json` is re-derived.
3. The surviving `SEAM_MAP_FILE` mutant: killed by `a revision is measured with its own seam map`, whose revision and live tree carry different maps.

Round 1's three items stay closed: its simulations are re-run under `## Null control`.

## Mutation proof

`mutant_run.py` draws nothing under `tests/`, so each predicate was mutated by hand in a scratch copy and judged by `structure.unsettled_row_self_check()`. The unmutated control passes all 58 checks; 50 of 51 mutants are killed. The survivor removes `_flow_static.cache_clear()`, which round 1 of the review judged equivalent. Mutant, then the first checks that failed:

```
rule: branch recorded_at decides (this round's revert)  =>  rollback: a row main settled stays settled whatever recorded_at says | rollback: --record refuses that growth too
rule: main unreadable settles nothing  =>  main unrecorded: with main's recorded_at unreadable, main's numbers are the caps
rule: everything unsettled  =>  rollback: a row main settled stays settled whatever recorded_at says | rollback: --record refuses that growth too
rule: drop absent  =>  retired: a row main dropped and a branch re-adds is PR-local
rerecorded always False  =>  landing: a settled row is absolute again | roll-forward: a raise of the number is a raise, for the raise gate
rerecorded always True  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
rerecorded: absent guard  =>  KeyError: 'module_excess_loc'
rerecorded number always in force  =>  roll-forward: recorded_at alone does not settle a landed row at its number | broken: the repair holds the row at main's own measure
rerecorded: raise arm dropped  =>  roll-forward: a raise of the number is a raise, for the raise gate | a PR-local breach withholds the --record offer from a gain beside it
rerecorded: at-or-below arm dropped  =>  landing: a settled row is absolute again | roll-forward: a row re-recorded at its measure is absolute
rerecorded: raise > to >=  =>  roll-forward: recorded_at alone does not settle a landed row at its number | broken: the repair holds the row at main's own measure
rerecorded: <= to <  =>  roll-forward: a row re-recorded at its measure is absolute | broken: re-recording on that main is the repair
repair arm off  =>  broken: re-recording on that main is the repair | broken: the repair holds the row at main's own measure
repair arm for all  =>  broken: a landing that cannot be traced fails the row
ancestor test off  =>  stacked: a branch cut from the landed branch is judged at its base
always PR-local  =>  landing: main is green at the merge that lands the row | landing: the next PR's growth is refused
local not marked  =>  gains: a PR-local gain owes nothing
trace error marked local  =>  broken: a landing that cannot be traced fails the row
min->max  =>  retired: the landing is where the row last came in | gains: the landing is green, past a main that moved again
only landed tree  =>  retired: the landing is where the row last came in | forced: growth the PR check refused is red on main as well
only parent  =>  gains: the landing is green, past a main that moved again
ref order  =>  origin/main is the base, not a local main that differs
ref only origin  =>  a local main is the base when origin/main is absent
outside-root guard  =>  a table outside the repository has no unsettled rows
no-upstream guard  =>  TypeError: expected str, bytes or os.PathLike object, not NoneType
merge-base guard  =>  an unrelated origin/main fails rather than skips
base err ignored  =>  a base table that is invalid JSON fails | a base table that is not a JSON object fails
base table absent  =>  with no table on main every row is absolute
recorded err ignored  =>  an unresolvable recorded_at fails, and the PR-local row is still judged
first-parent off  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
landing: no stop  =>  retired: the landing is where the row last came in
landing: newest only  =>  touched: the landing is where the row came in, not the last edit | broken: a landing that cannot be traced fails the row
landing err dropped  =>  broken: a landing that cannot be traced fails the row | broken: the repair holds the row at main's own measure
unmeasured cap passes  =>  broken: a landing that cannot be traced fails the row | a PR-local row whose base cannot be measured fails
metric missing  =>  KeyError: 'no_such_metric'
dict guard  =>  AttributeError: 'list' object has no attribute 'get'
ls-tree err  =>  AttributeError: 'NoneType' object has no attribute 'strip'
absent file  =>  with no table on main every row is absolute
json err  =>  json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
archive err  =>  a revision without the package is not measured
rev: no restore  =>  FileNotFoundError: [Errno 2] No such file or directory: PosixPath('<tmp>
rev: PACKAGE_DIR  =>  a PR-local row nobody moved passes | hidden-growth: a PR's own growth is refused after main re-records
rev: SEAM_MAP_FILE  =>  a revision is measured with its own seam map
ratchet: caps not applied  =>  main-fell: own growth back up to the recorded number is refused | false-red: main's own growth does not redden a PR that moves nothing
ratchet: table error not counted  =>  a base table that is invalid JSON fails | a base table that is not a JSON object fails
ratchet: row error not counted  =>  broken: a landing that cannot be traced fails the row
ratchet: local gains owed  =>  gains: a PR-local gain owes nothing
record: recorded numbers  =>  main-fell: --record refuses that growth too
breached: False  =>  a PR-local breach withholds the --record offer from a gain beside it | an absolute breach withholds the --record offer too
breached: recorded numbers  =>  landing: a gain beside the landed row is offered --record
```

This round's revert is `rule: branch recorded_at decides`. With the new checks and the old rule, the checks for the rollback, its `--record`, the roll-forward and main's unreadable `recorded_at` failed before the fix was written.

## Null control

The simulations are the reviewer's own scripts, with only the head SHA changed; the `GIT_DIR` row repeats the reviewer's `gitdir_leak` measurement with my own driver:

| run | reviewed head `80d94119ea` | this head |
|---|---|---|
| `rollback_sim.sh head rollback` (+260 lines, `recorded_at` moved back) | rc 0, `21779 <= 21779 [landed at 59b17e97ae1b` | rc 1, `FAIL module_excess_loc 21779 > 21519 (+260)` |
| `GIT_DIR` of a disposable clone set, then `tests/structure.py` | rc 1; the clone's `HEAD`, `origin/main` and merge driver changed | rc 0; none of the three changed |

| run at this head | result |
|---|---|
| `rollback_sim.sh head keep` | rc 1, `21779 > 21519 (+260)` |
| `rollback_sim.sh base rollback` (the merge base's rule) | rc 1, `21779 > 21519 (+260)` |
| `recorded_at_sim.sh hidden-growth` | rc 1, `FAIL module_excess_loc 21599 > 21559 (+40) [PR-local row` |
| `recorded_at_sim.sh false-red` | rc 0, `21599 <= 21599` |
| `landing_sim.sh`, PR head | rc 0, `21779 <= 21779 [PR-local row` |
| `landing_sim.sh`, main after landing | rc 0, `21779 <= 21779 [landed at` |
| `landing_sim.sh`, unrelated pull request | rc 0, same line |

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
- The census above is carried from the first cut and was not re-derived; only its item 11 changed.
- `recorded_at` census: `unsettled_caps()` on today's table with `recorded_at` set to each of the 300 first-parent commits of main that touch the table. 193 of them lack a row of today, so under the old rule each of those reopened a settled row; at this head 0 give any row a cap other than its number.
- Seams that compare a structure row with a cap: `ratchet()`, `record_budgets()` (both take `unsettled_caps()`), `improvement_rows()` and `regression_rows()` (they compare what they are given). `git grep -n -E 'improvement_rows|regression_rows' -- tests/structure.py` lists them.
- `python3 -I tests/throwaway_git.py --check`: `0 raw git init or clone site(s) refused`, rc 0; the reviewed head reads 1 and rc 1.
- `./tests/derive_closures.sh --single tests/structure.py`: one file added this round, `tests/throwaway_git.py`.
- `python3 tools/audit/archscore/score.py --diff <merge base>`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted.
- `unsettled_row_self_check()`: 58 checks, 3 to 5 s, added to each `tests/structure.py` run.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` at this head: `13 TEST SCRIPT(S) PASSED; 33 SCOPED OUT AND NOT RUN`, rc 0.

## Red checks

`none` at this head: it has no CI run yet. The reviewed head's `gate` run was cancelled in the queue drain, and its `throwaway-git-helper` refusal is item 2 above.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



