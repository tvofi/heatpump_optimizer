Implements `R12-RATCHET-LOCAL-ROWS` (`dev/programme/triage/r11-roundend.md` P808, plus P826's budget-table census for `R11-RATCHET-NEW-ROW-OWN-PR`, `dev/audit/rca/R11-RCA-MODEX.md`).

A number in `tests/structure_budgets.json` is a cap only where main sat at it when it was recorded. `tests/structure.py`'s `unsettled_caps()` finds the rows where that is false and gives each the cap main's own measured trees imply; `ratchet()` and `record_budgets()` then compare as before:

- **PR-local** (main has not landed the row at the merge base): the cap is main's measure at the merge base. A gain owes nothing.
- **Landed, not re-recorded since**: the cap is the lower of the landed tree and its first parent, so main is green at the landing and the next growth is red.
- **Settled**: the recorded number, as today, with no extra measurement. Main decides this, not the branch: a row is settled when the table at a `recorded_at` that **main's own table has held since the row landed** already has it, and main has carried the row ever since. Every row on main is settled now.
- **Re-recorded on this branch, not yet on main**: the recorded number, but only where it does not exceed the landed cap or where it raises main's number, which `budget_raise_gate` prices. So `recorded_at` alone moves no cap, in either direction, in this pull request or the next one:

`recorded_at` is refused (`recorded_at_moved()`, `unsettled_caps()`) when it:
- is not the merge base's own value or a descendant of it, or is not a full commit SHA (a name such as `origin/main` moves);
- would unsettle a row main has settled, which a descendant commit whose table lacks the row does;
- would settle a landed row at a number above its landed cap that no `--record` wrote. This is the same attack in the other direction: the first pull request moves `recorded_at` forward past the landing, the second grows up to the stale number.

An unreadable base table, `recorded_at` or tree fails the check; it never passes by skipping. If only main's own `recorded_at` is unreadable, main's numbers are the caps. If a landing cannot be read, a re-record is the repair, held at main's measure at the merge base. A table outside the repository, a clone with no upstream and a base with no table keep the absolute check.

**P808's "allowed delta" is zero here, and the owner's review decides that.** The first cut read it as `budget - measure(recorded_at)`. That let a recorded number carry a pull request's own growth, unpriced, because a new row is not a raise to `budget_raise_gate`. Now a pull request that adds a row may not also grow it: land the row first (P826), then raise it under `CLAUDE.md` rule 2. `--record --allow-regression` does not lift this for a PR-local row.

**The landed table still shows the recorded number** until the next `--record` on a base that carries the row is itself on main. The check prints both, for example `21779 <= 21779 [landed at f43b9619a7d0, not re-recorded since; the table says 21718]`. No merge step has to re-record. Until then each run costs up to two more `measure()` calls.

Alternatives not taken: a per-row recorded SHA in the table (a format change for its readers and the merge driver, and it still leaves the landing red), and a re-record at merge (it writes a budget table and moves the head, refused in R11-RCA-MODEX section 6).

Review note: this changes what `CLAUDE.md` rule 2's ratchet reads for a row main never recorded, so it merges only on the owner's approving review (P808). No budget value, cap, claim file, version or `custom_components/` file changes.

## Head

`1f907121c58764a4819bb1a00f64c783093ccc39`

Base (`git merge-base origin/main HEAD`): `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`; main is not merged in, `git merge-tree` reports no conflict.
Answers the review at `145018f7004e16daae0ccbbf437614e32c9e4591`, round 3:

1. Rolling `recorded_at` back over two pull requests: closed. The first is refused, and if it is forced onto main the second still meets main's cap. Checks `rollback in two steps:`; control `an ordinary re-record passes`.
2. Two seams of the same class, found by enumerating what a written `recorded_at` can do to the next pull request, are closed too: the forward move (`roll-forward in two steps:`), and a row dropped and re-added under an old `recorded_at` (`re-added:`).

The earlier rounds' items stay closed; their checks are among those run at this head.

## Mutation proof

`mutant_run.py` draws nothing under `tests/`, so each predicate was mutated by hand in a scratch copy and judged by `structure.unsettled_row_self_check()`. All were re-run at this head. The unmutated control passes all 74 checks; 67 of 69 mutants are killed. The two survivors change no result: `rev: no cache_clear` (round 1 of the review judged it equivalent), and `once: all history`, which only widens a walk to `recorded_at` values older than the landing, none of which can settle the row. Mutant, then the first checks that failed:

```
REVERT: refusals not reported  =>  rollback in two steps: a pull request that only moves recorded_at is refused | a recorded_at that is a name, which moves, is refused
moved: ancestry off  =>  rollback in two steps: a pull request that only moves recorded_at is refused
moved: ancestry reversed  =>  a PR-local row nobody moved passes | landing: a settled row is absolute again
moved: main-resolves guard off  =>  main unrecorded: re-recording is the repair
moved: full-SHA test off  =>  a recorded_at that is a name, which moves, is refused
refused: moved not consulted  =>  rollback in two steps: a pull request that only moves recorded_at is refused | a recorded_at that is a name, which moves, is refused
refused: err dropped  =>  gap: a recorded_at commit without a table fails | an unresolvable recorded_at fails, and the PR-local row is still judged
refused: unsettle list off  =>  a descendant without a row main settled is refused | main unrecorded: a table older than main's rows is no repair
refused: unsettle ignores unsettled  =>  a PR-local row nobody moved passes | false-red: main's own growth does not redden a PR that moves nothing
refused: false settle off  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
refused: false settle always  =>  a PR-local row nobody moved passes | false-red: main's own growth does not redden a PR that moves nothing
settled: no walk  =>  retired: a row main dropped and a branch re-adds is PR-local | re-added: a table from before the row was dropped does not settle it
settled: walk from base only  =>  retired: a row main dropped and a branch re-adds is PR-local | re-added: a table from before the row was dropped does not settle it
settled: unreadable drops all  =>  gap: a table broken and repaired leaves a settled row settled
settled: missing table is empty  =>  TypeError: 'NoneType' object is not iterable
settled: walk not first-parent  =>  a row dropped and restored inside one pull request stays settled | a descendant without a row main settled is refused
once: never  =>  rollback in two steps: forced onto main, it still loosens nothing
once: always  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
once: main's tip only  =>  rollback in two steps: forced onto main, it still loosens nothing
once: all history  =>  SURVIVED
REVERT: refusals and once_settled both off  =>  rollback in two steps: a pull request that only moves recorded_at is refused | rollback in two steps: the next pull request's growth is refused at main's cap
rule: branch recorded_at decides  =>  a descendant without a row main settled is refused | roll-forward in two steps: a pull request that only moves recorded_at is refused
rule: main unreadable settles nothing  =>  main unrecorded: a table older than main's rows is no repair | main unrecorded: with main's recorded_at unreadable, main's numbers are the caps
rule: everything unsettled  =>  a descendant without a row main settled is refused | main unrecorded: a table older than main's rows is no repair
rerecorded always False  =>  landing: a settled row is absolute again | roll-forward in two steps: a pull request that only moves recorded_at is refused
rerecorded always True  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
rerecorded: absent guard  =>  gap: a recorded_at ahead of the merge base does not settle a PR-local row
rerecorded number always in force  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
rerecorded: raise arm dropped  =>  roll-forward: a raise of the number is a raise, for the raise gate | a PR-local breach withholds the --record offer from a gain beside it
rerecorded: at-or-below arm dropped  =>  a PR-local row nobody moved passes | landing: a settled row is absolute again
rerecorded: raise > to >=  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
rerecorded: <= to <  =>  a PR-local row nobody moved passes | roll-forward: a row re-recorded at its measure is absolute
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
base table absent  =>  TypeError: 'NoneType' object is not iterable
first-parent off (landing)  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
landing: no stop  =>  retired: the landing is where the row last came in | re-added: a table from before the row was dropped does not settle it
landing: newest only  =>  rollback in two steps: forced onto main, it still loosens nothing | touched: the landing is where the row came in, not the last edit
landing err dropped  =>  broken: a landing that cannot be traced fails the row | broken: the repair holds the row at main's own measure
landing measured at upstream tip  =>  stacked: a branch cut from the landed branch is judged at its base
unmeasured cap passes  =>  broken: a landing that cannot be traced fails the row | a PR-local row whose base cannot be measured fails
metric missing  =>  KeyError: 'no_such_metric'
dict guard  =>  AttributeError: 'list' object has no attribute 'get'
ls-tree err  =>  AttributeError: 'NoneType' object has no attribute 'strip'
absent file  =>  gap: a recorded_at commit without a table fails | with no table on main every row is absolute
json err  =>  json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
archive err  =>  a revision without the package is not measured
rev: no restore  =>  FileNotFoundError: [Errno 2] No such file or directory: PosixPath('<tmp>')
rev: no cache_clear  =>  SURVIVED
rev: PACKAGE_DIR  =>  a PR-local row nobody moved passes | hidden-growth: a PR's own growth is refused after main re-records
rev: SEAM_MAP_FILE  =>  a revision is measured with its own seam map
ratchet: caps not applied  =>  main-fell: own growth back up to the recorded number is refused | false-red: main's own growth does not redden a PR that moves nothing
ratchet: table error not counted  =>  rollback in two steps: a pull request that only moves recorded_at is refused | a recorded_at that is a name, which moves, is refused
ratchet: row error not counted  =>  broken: a landing that cannot be traced fails the row
ratchet: local gains owed  =>  gains: a PR-local gain owes nothing
record: recorded numbers  =>  main-fell: --record refuses that growth too
```

This round's revert is `REVERT: refusals and once_settled both off`: both steps of the attack fail. With only the refusals off the first step fails, and the second is held by `once_settled`. The new checks were written first; before the fix these failed:

```
FAILED rollback in two steps: a pull request that only moves recorded_at is refused
FAILED rollback in two steps: the next pull request's growth is refused at main's cap
FAILED a recorded_at that is a name, which moves, is refused
FAILED a descendant without a row main settled is refused
FAILED roll-forward in two steps: a pull request that only moves recorded_at is refused
FAILED roll-forward in two steps: the next pull request's growth is refused at main's cap
FAILED main unrecorded: a table older than main's rows is no repair
FAILED re-added: a table from before the row was dropped does not settle it
```

## Null control

`two_pr_sim.sh` is the reviewer's own script with only the head SHA changed. It puts PR 1 on main whatever its check says:

| step | reviewed head `145018f700` | this head |
|---|---|---|
| PR 1, `recorded_at` only | rc 0 | rc 1, `recorded_at 40e513eea4ca is not main's 8178ae9f363a or a descendant of it` |
| PR 2 on that main, +260 lines | rc 0, `21779 <= 21779 [landed at 59b17e97ae1b` | rc 1, `FAIL module_excess_loc 21779 > 21519 (+260)` |
| control: PR 2 without PR 1 | rc 1, `21779 > 21519 (+260)` | rc 1, same line |

An ordinary re-record passes: the check `rollback in two steps: an ordinary re-record passes`, and the census of main's history under `## Figures`. The simulations of rounds 1 and 2 were not re-run; the self-check's `hidden-growth`, `false-red`, `landing` and `rollback` cases cover the same steps at this head.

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
- `recorded_at` census: of the last 300 first-parent commits of main that touch the table, each judged against its first parent by `recorded_at_moved()` and `settled_rows()`, 196 move `recorded_at` and 2 are refused. One is a real rollback, `d25e5333d7` (#1140, 2026-09-18), which moved it to an ancestor. The other, `2385df6348` (2026-09-03), carried a `recorded_at` older than the table itself.
- Seams that compare a structure row with a cap: `ratchet()`, `record_budgets()` (both take `unsettled_caps()`), `improvement_rows()` and `regression_rows()` (they compare what they are given). `git grep -n -E 'improvement_rows|regression_rows' -- tests/structure.py` lists them.
- `python3 -I tests/throwaway_git.py --check`: `0 raw git init or clone site(s) refused`.
- Seams through which a written `recorded_at` reaches a cap: `git grep -n recorded_at -- tests/structure.py tools/merge/ledger_merge.py tools/policy/budget_raise_gate.py`. `unsettled_caps()` is the only one that turns it into a cap; the merge driver already keeps the descendant, and the raise gate ignores the field, so the refusal belongs in the ratchet.
- `python3 tools/audit/archscore/score.py --diff <merge base>`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted.
- `unsettled_row_self_check()`: 74 checks, about 5 s, added to each `tests/structure.py` run.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` at `c9b180a681`, an unpushed draft of this commit: every script the scope names passed but `tests/doc_claims.py`, red on one docstring sentence over its length limit. This head differs from that draft in that docstring alone (the two syntax trees are equal with docstrings blanked). At this head `tests/doc_claims.py` reads `ALL 476 checks PASSED` and `tests/structure.py` `STRUCTURE RATCHET PASSED`; the other scripts were not run again.

## Red checks

`none` at this head: it has no CI run yet. Both CI runs at the reviewed head were cancelled.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



