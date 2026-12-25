# Architect note: R12-GOV-selftest-seat

Read at the predecessor's handoff head `326e712f4ce452a5308a99227724ec0fd764050e` (R12-GOV-ledger-tools, not merged), whose base is `3ed506859c`. `origin/main` at `88b4b39842` moves one file of this group, `dev/audit/config/class_ratchet.json` (none of the three classes in F). Shape approved by ADR-R12-016: one live row per refusal plus a null row, as light carries. Numbers: `spike/readings.md`.

**Re-verification.** Every issue reproduces. One arm is NOT-REPRODUCED: #4627's deleted `--plant` refusal now turns `text_ledger.py --self-test` red (27 checks, 1 failed). Its no-claim-verdict, unknown-kind and short-row arms still survive, so #4627 stays open for those.

## 1. Owning seam

One concern: a refusal or control whose loss stays green. Each instrument owns its own rows; no shared harness enters any self-test. `tools/audit/seat/selftest_wiring.py` alone owns "is every control started".

| finding (issue) | owner of the change |
|---|---|
| D11-k3-7 (#4621), k3-10 (#4622), k3-11 (#4623), k3-12 (#4624), k3-13 (#4625), k3-14 (#4626), k3-15 (#4627), k3-16 (#4628), k3-17 (#4629), k1-6 (#4616) | the named tool's own self-test |
| D11-k3-19 (#4631) | `tools/audit/seat/scorecard_selftest.py` |
| D11-s3-01 | the self-tests of the tools in section 4 |
| D11-k3-27 (#4638), k3-18 (#4630), s3-02 | `tools/audit/seat/selftest_wiring.py`, steps in `.github/workflows/governance.yml` |
| D11-s3-03 | `tools/ci/selftest_scope.py`, `tools/ci/selftest_scope_mutants.sh` |
| D14-s2-05 | `.github/workflows/nightly.yml`, job `slow` |
| D5-k2-28 (#4380) | `tools/audit/seat/orchestrator_tick.py` `main` |
| D5-s5-01, D6-s5-28 | `tools/audit/seat/mutant_run.py` and its instrument entry |

## 2. Shape

**Invariant.** Production behaviour changes in three places only: `--grace-hours` takes effect (C), `mutant_run.py --diff` draws reverts it used to miss (D), and `selftest_wiring.py --check` refuses more (B). Everything else is test code, workflow steps or comment text. Exits, messages and side effects of every other tool stay as they are.

**A. Refusal rows.** Each row drives the refusal through the tool's entry point, or the function that owns it, and asserts three things: the non-zero exit, a phrase only that refusal prints, and that the side effect did not happen (no POST, push, cancel, marker cleared or file written). The phrase matters: `fold_ledger.py` had two arms that passed on a traceback containing the asserted token, and `agy_dispatch_brief.py` lines 30 and 37 are executed today and still survive. Each table has one null row that is accepted.
- **Reachability first (D11-s3-01).** `spike/reach.py` instruments every refusal site to log its line and runs the tool's self-test once. It splits the survivors into *driven but not asserted* (reachable: fix the assertion) and *undriven*. An undriven site is proven reachable by the row that drives it. If no input can reach it, delete the dead refusal or list it in the body with the reason; it leaves the count. The fixer lands this probe as `dev/audit/harnesses/r12_refusal_reach.py`, with the finder's site enumerator inside it, and gives per-tool `sites / driven / surviving` before and after.
- **Order:** `ci_priority.py` first. The spike's eight rows take it from 10 to 2 of 13; the fixer finishes line 67 (a map for a known knob) and line 273 (`queue-wait` when `gh api` fails).
- `agy_compact_done.sh`: every self-test run sets all three `HPO_SKIP_*`. Add runs that skip only the other two, against a stub hooks directory whose `_common.py` reports a dead daemon, a failing sync script, a failing `overlays.sh`, a stale relay log, a missing corpus and a missing hooks directory. Each asserts exit 1 **and** that `compact-owed` survives.
- `ci_pause.py`: the fake answers one pull request's comments with unparsable text, and offers a fork as the only candidate; each expects no cancel POST. The null row already cancels run 5.
- `ci_probe.py`: `do_dispatch` and `workflow-disable` share one workflow-name validator, as #4625 suggests; same message, one owner.
- `merge_pr.sh`: the fake `gh` answers `headRefOid` with another sha. Assert `HEAD MOVED`, exit 1, and no comment, approval or merge in the call log.
- `worktree_gc.sh`: a class-C orphan on a merged branch with one unpushed commit is kept, and its directory survives.
- `scorecard_selftest.py`: a cancelled streak ending exactly at the 51st-oldest run, so 49, 50 and 51 give different readings.
- `plan_audit.py`: `run_end_to_end` under `ARCHSCORE_ABLATE=1`, a plan naming another fork, `compare` on two instruments.

**B. Every control is started.** `--check` gains two universes (`spike/spike.patch`):
1. a script under `dev/` that code under `tools/` names by path and that has a `--self-test`. Python docstrings and comments do not count as code;
2. a file under `tools/` whose name marks it as a control (`self_test`, `_mutants.`, `_drive.`) with no `--self-test` text, unless other code loads it.

At the read head the first finds five, four unwired: `dev/audit/rca/inherited_red.py`, `dev/audit/harnesses/mutant_guard.py`, `dev/audit/harnesses/r10_seat_selftests_mutants.py`, `dev/audit/harnesses/git_auto_maintenance_race.sh`. All four are green and take 0 to 4 s. The second finds exactly the finder's five. Refusals: `UNWIRED dev/...` and `UNSTARTED tools/...`. The spike computes both lists but does not yet join them to `report()`'s exit, which the fixer does with self-test cases: each universe planted, wired (null), named only in a docstring (null), loaded by another file (null).

| control | disposition |
|---|---|
| `inherited_red.py`, `mutant_guard.py`, `r10_seat_selftests_mutants.py`, `git_auto_maintenance_race.sh` | wire; `inherited_red.py` also gets rows for its two surviving `OSError` refusals |
| `remerge_main_selftest.py` (11 checks), `r10_bash_kill_hook_drive.py` (3 of 3 killed) | wire as they are |
| `r10_roster_sync_mutants.py` (4 of 29 plants stale) | repair: re-anchor the four, exit 1 on `ERR`, a surviving plant or a crash without a `FAIL` line, add the anchor `--self-test` its four wired siblings have, wire that |
| `r10_deeplink_mutants.py` (4 of 228 stale) | the same repair, and refuse at the start when the unplanted run is not green |
| `r10_disinfection_setpoint_mutants.py` (12 of 19 stale) | delete: its first plant aborts it, and the lines it names have moved |

The deeplink driver is stale, not dead: it needs `tests/plan_view.py` run first, with `HPO_PLANDATA` under `/tmp`. Without that payload every plant "dies" of the missing file; with it the null run is green and the two plants tried die on real `FAIL` lines (20 and 2). One plant is a full `tests/card.mjs` run (about 2.5 min on a loaded box), so CI runs only the anchor check.

**C. `--grace-hours` (#4380).** Wire it: pass `grace_hours=a.grace_hours` to `Tick` in `main`. Removing it loses the only way to widen a documented window. No tracked caller passes the flag and both defaults are 0.5, so no current run changes. Rows: `main` driven with `--grace-hours 5` reaches `Tick.grace_hours`; a seat inside the window reads the grace line and one past it reads `STALLED?` (replacing the grace branch by `False` survives today). Correct the usage's `--only` list (add ETA, STATE, REPLAN, CARRY), the `BRIEF_PATH` comment, and the orphan `#:` line at its end.

**D. `mutant_run.py` (D5-s5-01).** `_revert_mutants` compares masked text, and the mask keeps a string's length, so swapping one string for another of equal length draws nothing. Compare the parsed file instead: the ast without docstrings, before and after the revert. That makes the documented sentence true (none for a comment-, whitespace- or docstring-only change). An unparsable revert is dropped by the `compile` that follows, as today. Rows: a same-length string change draws one; comment-only, inner-spacing-only and docstring-only changes draw none. Correct the text of the finding's other named units, and line 3 of `tools/audit/seat/instruments/mutant_run.py.md` (seconds come from `tests/closures_recorded/`).

**E. The step wrapper (D11-s3-03).** One check in `selftest_scope.py`: with `SELFTEST_TRACE` unset, a script `false; true` through the wrapper exits non-zero. One `wrapper` mutant in `selftest_scope_mutants.sh` drops `-e` from the untraced branch only.

**F. The skipped class controls (D14-s2-05).** One step in nightly's `slow` job: `python3 tests/class_ratchet.py --self-test`, with `if: success() || failure()`. Without class names it runs every class, so a class set to `gate_self_test: false` later is covered without an edit. The three skipped controls are green and take 33, 52 and 493 s, inside the job's 150 min unless it is near its limit: the fixer reads a recent run's duration first. No new lane, so `tests/nightly_status.py` does not move. `class_ratchet.json` changes only in its `_rule` sentence, which names where the slow controls run.

## 3. Alternatives that lost

- **One generic refusal harness**: refused by ADR-R12-016.
- **The reach probe as a CI ratchet**: one extra self-test per tool per run, about 4 min of CPU for this group's tools alone, and "driven" does not mean "asserted".
- **Moving `inherited_red.py` under `tools/`**: fixes one file. Three more executed `dev/` scripts have the same gap, and `bus.sh`, `ci_rerun.py` and `ci_pause.py` name its path.
- **Deleting all three stale drivers** (the finder's suggestion): 25 of 29 and 224 of 228 plants still apply, and `r10_roster_sync_mutants.py` is a tool's named control.
- **Running the three slow classes by name in nightly**: a second list that can go stale.
- **Fixing `_mask`**: `_code` feeds the other operators, which need the length kept.

## 4. Sibling sites

`spike/readings.md` holds the per-site list, from the finder's `refusal_live.py` in its own sandbox at the read head. Surviving of all sites:

| tool | sites | driven | surviving |
|---|---|---|---|
| `tools/pr/push.sh` | 26 | 8 | 18 |
| `tools/audit/seat/plan_audit.py` | 55 | 40 | 15 |
| `tools/audit/seat/agy_cloud_dispatch.py` | 21 | 6 | 15 |
| `tools/audit/seat/body_push.sh` | 14 | 3 | 12 |
| `tools/audit/seat/ci_priority.py` | 13 | 3 | 10 |
| `tools/audit/seat/handoff_push.sh` | 12 | 2 | 10 |
| `tools/audit/seat/ci_probe.py` | 27 | 20 | 8 |
| `tools/audit/fold_ledger.py` | 34 | 28 | 7 |
| `tools/audit/seat/agy_dispatch_brief.py` | 5 | 2 | 5 |
| `tools/audit/seat/merge_pr.sh` | 19 | 14 | 5 |
| `tools/audit/worktree_gc.sh` | 19 | 15 | 5 |
| `tools/audit/seat/bus.sh` | 71 | 43 | 5 of 10 sampled |
| `tools/ci/selftest_scope.py` | 20 | 16 | 4 |
| `dev/audit/rca/inherited_red.py` | 2 | 0 | 2 |
| `tools/audit/seat/orchestrator_tick.py` | 3 | 3 | 2 |
| `tools/audit/seat/agy_compact_done.sh` | 2 | 1 | 1 |
| `tools/audit/seat/mutant_run.py` | 22 | 21 | 1 |
| `tools/audit/text_ledger.py` | 1 | 1 | 0 |
| `tools/audit/seat/selftest_wiring.py` | 1 | 1 | 0 |

`bus.sh` was sampled at ten sites, the finder's rule for a slow control; the fixer drives all 71.

`ci_pause.py`, `scorecard.py`, `ci_rerun.py` and the plant arms of `text_ledger.py` refuse by computed values, which the enumerator does not draw; the issues' own mutants cover them (`spike/issue_mutants.py`).

**Not covered here.** The finding counts 477 survivors in 109 tools. This group's `files` hold the tools above. The largest outside it: `roster_sync.py` (17), `ledger.py` (16), `review_packet.py` (15), `figure_lint.mjs` (14), `roster_queue.py` (13), `cloud_dispatch.py` (12), `agreement.mjs` (11). Covering all 109 is several L groups. `decision: orchestrator` whether they get groups of their own. Until then: Carry: R12-CLASS-CLOSE-GOV, with the reach probe and `results_tools.json` at `032db8c471` as its list.

D12 setups: none touched; no integration code, entity or card.

## 5. Evidence, by file

Finder harnesses: `harnesses/` on `r12pre/find/D11-k3`, `harness/` on `r12pre/find/D11-k1`, `dev/audit/rounds/round12/D11/s3/` at `032db8c471`, `D5/s5/` at `f0ddad709e`, `D6/s5/` at `ea9d5a4884`. Run each at both ends.

| file | failing first | harness: base, then expected | mutation target |
|---|---|---|---|
| the tools in section 4 | each new row under its emptied refusal | `refusal_live.py --only <tool>`: the table, then 0 or the listed unreachable sites | the refusal itself |
| `ci_pause.py`, `text_ledger.py`, `worktree_gc.sh`, `scorecard_selftest.py`, `merge_pr.sh`, `agy_compact_done.sh` | the issue's own mutant | `spike/issue_mutants.py`: survived, killed | the issue's line |
| `selftest_wiring.py` | planted `dev/` script; planted `_mutants.` file | `unseen_selftests.py`: 5, 0; #4638's perturbation: green, red | each universe's refusal; the docstring strip |
| `selftest_scope.py` | errexit check | `step_errexit.py`: 4 of 4 blind, 2 of 4 (the two that never test this file) | `-eo` in the untraced branch |
| `orchestrator_tick.py` | `--grace-hours 5` reaches `Tick` | `c1_orchestrator_tick.py` on `r12pre/find/D5-k2`: 4, 0 | the new keyword; the grace comparison |
| `mutant_run.py` | same-length string change | `behaviour.py mutant_masked_fix`: 2, 0 | the shape comparison; the docstring strip |
| `mutant_run.py.md` | none: text | `stale_rows.py --file ...`: 1, 0 | none |
| stale drivers | anchor `--self-test` | #4630's command: 4 `ERR` and exit 0, then 0 and exit 1 under a planted `ERR` | the exit computation |
| `nightly.yml` | none: no caller today | `git grep` for the caller: 0, 1; the step's local run | one class's `perturb` broken: rc 1 |

Null controls: the accepted row of each table; the finder's identity arm (a trailing comment); every self-test green unplanted. The spiked files' self-tests pass (`ci_priority` 22, `mutant_run` 127, `selftest_scope` 186, `orchestrator_tick` 428, `selftest_wiring` 26 checks). Goldens and claim files: none move; leave both byte-identical. Print each tool's added self-test seconds in the body (ADR-R12-016). `worktree_gc.sh` (30 s), `merge_pr.sh` (17 s) and `bus.sh` (107 s) are slow already: add cases to existing fixtures there, not new ones.

## 6. Position, ownership, carries

- **Two pull requests, in order; the group stays L.** p1: B to F and `ci_priority.py`. p2: the remaining rows of A. They share only `selftest_closures.json`. This is a size split, not a grader split: `instrument-self-tests` runs the head's own self-tests, and p2 does not rely on p1.
- **Serial.** After R12-GOV-ledger-tools merges: it rewrites `text_ledger.py` and touches `fold_ledger.py`; re-read its merged diff first. Before R12-GOV-scan-coverage (`fold_ledger.py`) and R12-TEXT-comments-tooling. R12-GOV-metrics changes `bus.sh`'s posters and verdict word: whichever merges second re-runs that self-test.
- **Files to add to the roster row:** `.github/workflows/governance.yml`, `tools/ci/selftest_closures.json`, `tools/ci/selftest_scope_mutants.sh`, `tools/audit/seat/scorecard_selftest.py`, `tools/audit/seat/remerge_main_selftest.py`, `tools/audit/seat/r10_bash_kill_hook_drive.py`, `dev/audit/rca/inherited_red.py`, `dev/audit/harnesses/r12_refusal_reach.py`, `tests/closures.json`. `ci_rerun.py` needs no edit unless the sweep names a site.
- **Closures.** Each new step needs its `id`, its `if:` on `steps.scope.outputs`, and a recorded entry (`selftest_scope.py record --step`). The deletion needs `python3 tests/closure.py prune`. Classify the new harness as its neighbours are, or `tests/entities.py` refuses it.
- **Owner review:** `tools/audit/fold_ledger.py` is code-owned, so p2 needs it. Edit `scorecard_selftest.py`, not the code-owned `scorecard.py`. No policy file changes and no budget is raised; if `tests/structure.py` asks for a raise, stop and ask.
- **Text carry (ADR-R12-049):** name in the body each listed D5 or D6 finding whose sentence this diff changes; the others stay with their text groups.
