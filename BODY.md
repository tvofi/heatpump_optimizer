Implements `R12-RATCHET-LOCAL-ROWS` (`dev/programme/triage/r11-roundend.md` P808, plus P826's budget-table census for `R11-RATCHET-NEW-ROW-OWN-PR`, `dev/audit/rca/R11-RCA-MODEX.md`).

A number in `tests/structure_budgets.json` is a cap only where main sat at it when it was recorded. `tests/structure.py`'s `unsettled_caps()` finds the rows where that is false and gives each the cap main's own measured trees imply; `ratchet()` and `record_budgets()` then compare as before:

- **PR-local** (main has not landed the row at the merge base): the cap is main's measure at the merge base. A gain owes nothing.
- **Landed, not re-recorded since**: the cap is the lower of the landed tree and its first parent, so main is green at the landing and the next growth is red.
- **Settled**: the recorded number, as today, with no extra measurement. A row is settled when main's own table carried it at a `recorded_at` main has held since the row landed, and main has carried it ever since. Every row on main is settled now.
- **Re-recorded on this branch, not yet on main**: the recorded number, but only where it does not exceed the landed cap or where it raises main's number, which `budget_raise_gate` prices.

"Main's own table" means a table on main's first-parent line (`main_line_commit()`). A commit that reached main through a side branch is an ancestor of main, but its table was never main's. It stands for the commit where that branch left the line. The same holds for a merge base that is itself a side commit: main's rows and `recorded_at` are read from the line, never from that commit's table.

`recorded_at` is refused when it is not main's value or a descendant of it, is not a full commit SHA, would unsettle a row main has settled, or would settle a landed row above its landed cap that no `--record` wrote.

An unreadable base table, `recorded_at` or tree fails the check; it never passes by skipping. If only main's own `recorded_at` is unreadable, main's numbers are the caps. If a landing cannot be read, a re-record is the repair, held at main's measure at the merge base. A table outside the repository, a clone with no upstream and a main with no table keep the absolute check.

**P808's "allowed delta" is zero here, and the owner's review decides that.** The first cut read it as `budget - measure(recorded_at)`. That let a recorded number carry a pull request's own growth, unpriced, because a new row is not a raise to `budget_raise_gate`. Now a pull request that adds a row may not also grow it: land the row first (P826), then raise it under `CLAUDE.md` rule 2. `--record --allow-regression` does not lift this for a PR-local row.

**The landed table still shows the recorded number** until the next `--record` on a base that carries the row is itself on main. The check prints both, for example `21779 <= 21779 [landed at f43b9619a7d0, not re-recorded since; the table says 21718]`. No merge step has to re-record. Until then each run costs up to two more `measure()` calls.

Alternatives not taken: a per-row recorded SHA in the table (a format change for its readers and the merge driver, and it still leaves the landing red), and a re-record at merge (it writes a budget table and moves the head, refused in R11-RCA-MODEX section 6).

Review note: this changes what `CLAUDE.md` rule 2's ratchet reads for a row main never recorded, so it merges only on the owner's approving review (P808). No budget value, cap, claim file, version or `custom_components/` file changes.

## Re-cut

The delta since `7da062700f7823dfc4240cdeb405b184e7cea888` answers the red `governance / policy-docs` there and merges `origin/main`. No ratchet rule changes.

- `unsettled_row_self_check()` builds throwaway repositories through `tests/throwaway_git.py`. `structure.py` ran it before counting, and `field_coverage.mjs`'s `censusTree()` runs `structure.py` in a copy that lacks that module, so it died before its count lines.
- `tests/entities.py` now runs those rules, as the check `the structure ratchet's unsettled-row rules hold in real repositories`. It already imports `structure` and `throwaway_git`, and `tests/run.sh` runs it in the required `tests / fast (3.14)` lane.
- The rules stay defined beside the functions they drive. `structure.py` never calls them, so nothing is skipped when an import fails: `entities.py` fails instead.
- `tests/closures.json` is main's again: `structure.py` no longer reads `throwaway_git.py` or `ledger_merge.py`, and the `entities.py` closure already lists both and `structure.py`.

Alternatives not taken: building the repositories inside `structure.py` without the import (a second copy of the shared helper, and the scenarios stay in every counting run), and a longer copy list in `censusTree()` (`policy-docs` runs main's copy, so this pull request cannot supply it).

The block at `53fb9802fced404dbf612545f7614d020213d5b3` was that reading the branch's `recorded_at` on main's line was pinned by no check. Three checks added at `7da062700f` pin it, with no production line. A figure below that was taken at an earlier head says so.

- Both survivors of the reviewer's `mutants.py` were killed there (`## Null control`).
- The reviewer judged the second one, `settled_rows(main_recorded, base)`, equivalent. It is not. When the landed branch had merged a main that dropped and restored the row, the swap refuses a pull request that moves nothing (`would unsettle module_excess_loc`). `cut from merged restore` drives that.

The block before it, at `1f907121c58764a4819bb1a00f64c783093ccc39`, was a new row whose `recorded_at` names a side-branch commit, settled at its written number once it landed.

- That sequence is closed at its cause, in `settled_rows()`, not by a further refusal. The reviewer's suggested refusal stops the second pull request; reading main's own line also holds the cap if that request is forced onto main.
- The same seam was open where a branch is cut from the planted commit, so that the merge base is the side commit. That is closed in `unsettled_caps()`.

One reading stays on the merge base itself: a PR-local row's cap is the measure of the merge base's tree, which is a side commit for a stacked branch. It bounds what this pull request adds. Once landed, the cap is the lower of the landed tree and main just before it.

A stacked branch that shrinks a newly landed row and re-records it at the landed branch's tip needs a second `--record` once it is on main's line: its own head is rc 0, the merged tree is rc 2 (`gain`), and one `--record` there is rc 0. It lets no growth through.

## Head

`ed38a597b5ef52e09d081ccb682a052ace4159f8`

Base (`git merge-base origin/main HEAD`): `9e8d9ab5f87b0ee0675a2e0323313b6158453bba`, merged in.

## Mutation proof

The moved check in its new place: in a copy of this tree, `unsettled_caps()`'s `line = main_line_commit(base, upstream)` was changed to `line = base` and all of `python3 tests/entities.py` was run. Unmutated: `ALL 3292 ENTITY CHECKS PASSED`, rc 0. Mutated: `1 of 3292 ENTITY CHECKS FAILED`, rc 1, and the one is:

```
FAIL the structure ratchet's unsettled-row rules hold in real repositories  [94 rules driven, 8 broken: ["cut from planted: its growth is refused at the merge base's measure", ...
```

The table below was taken at `7da062700f` and `53fb9802fc` and not re-run: `unsettled_row_self_check()` and the functions it drives are unchanged since but for its docstring.


`mutant_run.py` draws nothing under `tests/`, so each predicate was mutated by hand in a scratch clone and judged by `structure.unsettled_row_self_check()`. The unmutated control passes all 94 checks. The last two rows were new at `7da062700f` and were run on it. The other 63 were killed at `53fb9802fc` and not re-run: the lines they mutate are byte-identical and no check was removed. 65 of 65 mutants are killed. Mutant, then the first checks that failed:

```
REVERT: settle by the side commit's own table  =>  a side commit without a row main settled does not unsettle it | planted: the next pull request's growth is refused
REVERT: line is the merge base  =>  cut from planted: its growth is refused at the merge base's measure | cut from planted, main unrecorded: its growth is refused at the merge base's measure
line: always tip  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
line: no ^1  =>  main unrecorded: a table older than main's rows is no repair | broken: a landing that cannot be traced fails the row
line: newest missing commit  =>  main unrecorded: a table older than main's rows is no repair | touched: the landing is where the row came in, not the last edit
line: empty arm  =>  dropped later: a recorded_at past the merge base reads main at the merge base
line: not first-parent  =>  a side commit without a row main settled does not unsettle it | planted: the next pull request's growth is refused
line: upstream tip  =>  dropped later: a branch is judged by main's line up to its merge base
line: unresolved recorded passes  =>  main unrecorded: a table older than main's rows is no repair | main unrecorded: with main's recorded_at unreadable, main's numbers are the caps
fallback: merge base's table  =>  cut from planted, main unrecorded: its growth is refused at the merge base's measure
fallback: nothing  =>  main unrecorded: a table older than main's rows is no repair | main unrecorded: with main's recorded_at unreadable, main's numbers are the caps
unsettled: absent dropped  =>  cut from dropped: a row the merge base lacks is PR-local
unsettled: only absent  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
unsettled: everything  =>  main unrecorded: a table older than main's rows is no repair | main unrecorded: with main's recorded_at unreadable, main's numbers are the caps
once: walks base  =>  cut from roll-forward: the merge base's recorded_at is not main's
once: settles on base  =>  cut from restored: what main settled once stays settled
once: never  =>  rollback in two steps: forced onto main, it still loosens nothing | cut from restored: what main settled once stays settled
once: always  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
settled: no walk  =>  re-added: a table from before the row was dropped does not settle it
settled: unreadable drops all  =>  gap: a table broken and repaired leaves a settled row settled
settled: walk not first-parent  =>  a row dropped and restored inside one pull request stays settled | a side commit without a row main settled does not unsettle it
refused: not reported  =>  rollback in two steps: a pull request that only moves recorded_at is refused | a recorded_at that is a name, which moves, is refused
refused: err dropped  =>  gap: a recorded_at commit without a table fails | an unresolvable recorded_at fails, and the PR-local row is still judged
refused: moved not consulted  =>  rollback in two steps: a pull request that only moves recorded_at is refused | a recorded_at that is a name, which moves, is refused
refused: unsettle list off  =>  main unrecorded: a table older than main's rows is no repair
refused: false settle off  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
refused: false settle always  =>  a PR-local row nobody moved passes | false-red: main's own growth does not redden a PR that moves nothing
moved: ancestry off  =>  rollback in two steps: a pull request that only moves recorded_at is refused
moved: main-resolves guard off  =>  main unrecorded: re-recording is the repair
moved: full-SHA test off  =>  a recorded_at that is a name, which moves, is refused
rule: branch recorded_at decides  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
rerecorded: always False  =>  landing: a settled row is absolute again | roll-forward in two steps: a pull request that only moves recorded_at is refused
rerecorded: always True  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
rerecorded: absent guard  =>  KeyError: 'module_excess_loc'
rerecorded: raise arm dropped  =>  roll-forward: a raise of the number is a raise, for the raise gate | a PR-local breach withholds the --record offer from a gain beside it
rerecorded: at-or-below arm dropped  =>  a PR-local row nobody moved passes | landing: a settled row is absolute again
rerecorded: raise > to >=  =>  roll-forward in two steps: a pull request that only moves recorded_at is refused | roll-forward in two steps: the next pull request's growth is refused at main's cap
rerecorded: <= to <  =>  a PR-local row nobody moved passes | roll-forward: a row re-recorded at its measure is absolute
repair arm off  =>  broken: re-recording on that main is the repair | broken: the repair holds the row at main's own measure
repair arm for all  =>  broken: a landing that cannot be traced fails the row
ancestor test off  =>  stacked: a branch cut from the landed branch is judged at its base
always PR-local  =>  landing: main is green at the merge that lands the row | landing: the next PR's growth is refused
local not marked  =>  gains: a PR-local gain owes nothing
min to max  =>  retired: the landing is where the row last came in | gains: the landing is green, past a main that moved again
only landed tree  =>  retired: the landing is where the row last came in | forced: growth the PR check refused is red on main as well
only parent  =>  gains: the landing is green, past a main that moved again
outside-root guard  =>  a table outside the repository has no unsettled rows
merge-base guard  =>  an unrelated origin/main fails rather than skips
base err ignored  =>  cut from broken table: the row is not absolute at its number
line err ignored  =>  cut past broken main: main's unreadable table fails, not the side commit's
both errs ignored  =>  cut from broken table: the row is not absolute at its number | cut past broken main: main's unreadable table fails, not the side commit's
no table: merge base's  =>  cut from no table: the row is not absolute at its number
no table: guard off  =>  AttributeError: 'NoneType' object has no attribute 'get'
recorded_at: merge base's  =>  cut from roll-forward: the merge base's recorded_at is not main's
landing: not first-parent  =>  landing: main is green at the merge that lands the row | landing: an unrelated PR on that main is green
landing: no stop  =>  retired: the landing is where the row last came in | re-added: a table from before the row was dropped does not settle it
landing: err dropped  =>  broken: a landing that cannot be traced fails the row | broken: the repair holds the row at main's own measure
unmeasured cap passes  =>  broken: a landing that cannot be traced fails the row | a PR-local row whose base cannot be measured fails
rev: SEAM_MAP_FILE  =>  a revision is measured with its own seam map
rev: PACKAGE_DIR  =>  a PR-local row nobody moved passes | hidden-growth: a PR's own growth is refused after main re-records
ratchet: caps not applied  =>  main-fell: own growth back up to the recorded number is refused | false-red: main's own growth does not redden a PR that moves nothing
ratchet: local gains owed  =>  gains: a PR-local gain owes nothing
record: recorded numbers  =>  main-fell: --record refuses that growth too
branch's recorded_at: settles on base  =>  cut from landed: re-recording at its tip does not carry growth | cut from merged main: main's re-record settles the row for the branch
main's recorded_at: settles on base  =>  cut from merged restore: a restored row is not settled for the branch
```

The checks were written before the fix they drive. These failed first:

```
planted: the next pull request's growth is refused
planted unmerged: the next pull request's growth is refused
cut from planted: its growth is refused at the merge base's measure
cut from planted unreadable: its growth is refused at the merge base's measure
cut from roll-forward: the merge base's recorded_at is not main's
cut from no table: the row is not absolute at its number
```

`cut from planted unreadable` was then replaced by `cut from planted, main unrecorded`, which also kills the fallback mutant. The check `a descendant without a row main settled is refused` now reads `a side commit without a row main settled does not unsettle it`: such a commit no longer changes any cap, so there is nothing to refuse.

## Null control

`mutants.py`, the reviewer's own script, unchanged (`probe/pre-4849-53fb9802`), at both ends. 16 mutants and the control at each:

| mutant | blocked head `53fb9802fc` | `7da062700f` |
|---|---|---|
| control, no mutation | passes, 91 checks | passes, 94 checks |
| `settled_rows(recorded, base)` | survives | killed, 3 checks fail |
| `settled_rows(main_recorded, base)` | survives | killed, 1 check fails |
| the other 14 | 14 killed | 14 killed |

`survivor_sim.py`, the reviewer's, unchanged, gave the same verdicts at `53fb9802fc` and `7da062700f`, because no production line changed: unmutated, the stacked raise is rc 1 (`190 > 150 (+40) [PR-local row`) and the branch that moves nothing is rc 0. With the first swap they are rc 0 and rc 1.

`planted_sim.py` is the earlier reviewer's own script, unchanged (`probe/pre-4849-1f907121`), re-run at `7da062700f`; its other column was taken in the round before. Main measures 150, the new row says 190, and the third pull request grows by 40:

| `recorded_at` of the new row | earlier head `1f907121c5` | `7da062700f` |
|---|---|---|
| a planted side commit | rc 0, `190 <= 190` | rc 1, `190 > 150 (+40) [landed at` |
| control: a main commit without the row | rc 1, `190 > 150 (+40)` | rc 1, same line |

`two_pr_sim.sh`, the reviewer's with the head SHA changed, moves `recorded_at` back and then adds 260 lines: PR 1 rc 1, `is not main's 8178ae9f363a or a descendant of it`; PR 2 forced on that main rc 1, `21779 > 21519 (+260)`; control without PR 1 rc 1, same line.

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
- `recorded_at` census, the reviewer's `census.py`, taken at `53fb9802fc`: of the last 300 first-parent commits of main that touch the table, 196 move `recorded_at` and 1 is refused, the real rollback `d25e5333d7` (#1140).
- Of those 300 tables, at `53fb9802fc`, 0 name a `recorded_at` off main's first-parent line, so no recorded value in that history depended on a side commit.
- Seams through which a written `recorded_at` reaches a cap: `git grep -n -E 'settled_rows|recorded_at' -- tests/structure.py`. `settled_rows()` is the only function that turns one into a cap; its three callers in `unsettled_caps()` all pass main's line, and each has a mutant that reads the merge base instead. The branch's value is pinned by `cut from landed` and `cut from merged main`, main's value by `cut from merged restore`, the values main held since the landing by `cut from restored`.
- `python3 -I tests/throwaway_git.py --check`: `0 raw git init or clone site(s) refused`.
- `python3 tools/audit/archscore/score.py --diff <merge base>`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted, rc 0.
- `node tools/policy/field_coverage.mjs`, a file byte-identical to main's (`cmp`), over the `7da062700f` tree merged with main, before the move: rc 1, `read=58 ... refused=4`, the four `structure.py` censuses. After the move: rc 0, `read=62 ... blind=0 dead=0 refused=0`; `dead_methods` 0 -> 1, `dead_top_level_symbols` 0 -> 1, `name_kept_members` 35 -> 36, `unloaded_package_imports` 0 -> 1.
- `time python3 tests/structure.py`, both trees run side by side: merged tree before the move 73.7 s real, 50.9 s user; this head 50.3 s real, 35.4 s user. Its self-check line goes from 178 to 84 counting rules; the 94 that left are the 94 `entities.py` drives.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh` at this head: `13 TEST SCRIPT(S) PASSED; 33 SCOPED OUT AND NOT RUN`, rc 0; `tests/entities.py` and `tests/structure.py` are among the 13.

## Red checks

- `governance / policy-docs` was red at `7da062700f`: `field_coverage.mjs` could not read the four `structure.py` count lines, because the counting run imported `throwaway_git`, which its copied tree lacks. Fixed here by moving that self-check to `tests/entities.py`; main's `field_coverage.mjs` is rc 0 over this tree (`## Figures`).

This head has no CI run yet.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
