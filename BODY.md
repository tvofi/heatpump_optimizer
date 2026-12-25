Part 1 of 2 of R12-GOV-selftest-seat: every control is started, dead options go, and the refusals of `ci_priority.py` and `inherited_red.py` are pinned. Design `20f639408a`, sections 2 B to 2 F and the first item of 2 A.

- `selftest_wiring.py --check` also refuses a `dev/` script that takes `--self-test`, is named by a tool and is on no run line (`UNWIRED dev/...`), and a control file under `tools/` that nothing starts (`UNSTARTED tools/...`). Three new steps in `governance.yml` start the ones it found.
- `r10_roster_sync_mutants.py` and `r10_deeplink_mutants.py`: stale plants re-anchored, exit 1 on a stale, surviving or crashing plant, and a `--self-test` that reads every anchor. Two deep-link plants (M3, M6) are retired because the card no longer has what they broke. `r10_disinfection_setpoint_mutants.py` is deleted: 12 of its 19 plants were stale and its first aborted it.
- `orchestrator_tick.py` passes `--grace-hours` on. `--repo` of `handover_prompt.py` and `plan_table.py` changed nothing and is now refused; `state_docs.py` no longer passes it. `--once` and `--target` leave two usage texts, and `tools/ci/gate.py` says that `--base` is not read.
- `mutant_run.py --diff` compares parsed code, so a string swapped for one of the same length draws its revert.
- The untraced step wrapper has a check for `-e` and one for `pipefail`. The nightly's `slow` job runs every class ratchet's controls, the three slow ones included.

Departures from the design, for the reviewer to judge:
- It wires four `dev/` scripts. Two of them, `r10_seat_selftests_mutants.py` and `git_auto_maintenance_race.sh`, have no `--self-test` mode: given the word they ran nothing and exited 0. They are not wired. Both now refuse a word they do not know (exit 2), and the check asks whether a script takes the mode.
- `selftest_scope_mutants.sh` ran its scope mutants in a namespace where the fork pool could not find its worker, so a mutant that changed nothing was refused as well. They now run in the real `__main__`, with that mutant as the null. One plant that died of a wrong call was rewritten.
- The design expects no edit under `tests/`. The nightly gate derives a lane's inputs from its steps, so `slow` now also runs when a file the class controls read has moved. One row of `tests/entities.py` states that.
- The design expects `mutate_line` never to edit inside a string. It does so on one of 65500 drawn mutants (`shell_hazard.py:77`, a one-line pattern), not counting multi-line strings, which the diff mode skips. `mutant_router.py` is left alone, as the design says.

Findings: D11-k3-18, D11-k3-27, D11-s3-02, D11-s3-03, D14-s2-05, D5-k2-28, D5-s5-01, D6-s5-28, and D11-s3-01 for the two tools above. The `--target` text is also D5-s6-04 (round 11).

Closes #4630
Closes #4638
Closes #4380

## What later groups need

- Part 2 (this group) is the rest of section 2 A, for #4616, #4621 to #4629 and #4631. It waits for R12-GOV-ledger-tools and for this part, and shares only `tools/ci/selftest_closures.json` with it.
- R12-CLASS-CLOSE-GOV: 64 of the 367 mutants in `dev/audit/harnesses/r10_seat_selftests_mutants.py` have an anchor that no longer occurs once, at the base and here alike, and nothing reads its anchors. It needs the `--self-test` its siblings have, and then a step.
- R12-CLASS-CLOSE-GOV: the other tools of D11-s3-01, with `dev/audit/harnesses/r12_refusal_reach.py` as the instrument.
- R12-GOV-scan-coverage, which arms the drivers with `mutant_guard`: a driver killed in the middle of a plant leaves the plant in the file. `mutant_run.py` meets this too. A mutant that starts the real plants is killed at its timeout, and every later mutant in that workspace then reads as killed.

## Head

7e9b1872065ec69f87e831337e06ea628af5601c

Cut from `origin/main` at 638ef80fdb1f990188cb8d0341f410251e81b5bf. This part needs no other batch's tree. Part 2 does: it edits files of R12-GOV-ledger-tools (`326e712f4c`), which is not on main.

## Approval

Owed: tvofi's approving review, for `.github/workflows/` and `tools/ci/`. No policy file changes and no budget is raised. One row moves down: `inherited_excess_loc` 811 to 810, a gain of #4918 that main had not recorded and that a plain export of the tree refuses.

## Mutation proof

`PROOF tools/audit/seat/orchestrator_tick.py:6301 LINE_REVERT: killed by tools/audit/seat/orchestrator_tick.py, which the diff changed; green on the head and on an inert edit`
`PROOF tools/audit/seat/selftest_wiring.py:274 LINE_REVERT: killed by tools/audit/seat/selftest_wiring.py, which the diff changed; green on the head and on an inert edit`
`PROOF tools/audit/seat/state_docs.py:170 LINE_REVERT: killed by tools/audit/seat/state_docs.py, which the diff changed; green on the head and on an inert edit`

By hand: `-e` dropped and `pipefail` dropped from the wrapper's untraced branch each redden `the untraced wrapper fails a step on a failed command and on a failed pipe`; both survive without that check. `elif hours <= self.grace_hours:` made `elif False:` reddens `WORKERS grace: inside the window reads the grace line`. `--repo` put back in either tool reddens `--repo is refused with exit 2`.

The other revert sites, each file under its own self-test, each driver mutant in a clean clone:
- killed: `state_docs.py:173`, `ci_priority.py:187`, `mutant_run.py:1215`, `mutant_run.py:1220`, `r10_deeplink_mutants.py:690`, `r10_deeplink_mutants.py:693`, `r10_deeplink_mutants.py:694`, `r10_deeplink_mutants.py:702`, `r10_roster_sync_mutants.py:108`, `r10_roster_sync_mutants.py:122`, `r10_roster_sync_mutants.py:125`, `r10_roster_sync_mutants.py:126`, `r10_roster_sync_mutants.py:161`, `r10_roster_sync_mutants.py:208`
- survived: `state_docs.py:1275` (the repository name in a fixture call), `r10_roster_sync_mutants.py:162` (the text a plant writes; that plant, M20, is red in the full run), and the entry lines `r10_deeplink_mutants.py:821` and `r10_roster_sync_mutants.py:328`, where nothing would print: the new steps require the summary line.

Of the other mutants of the diff, those that survive are in self-test code (a row that deletes itself, a fixture value that does not matter) or change nothing: a flush, a warning filter, and `return None` before a function's end.

## Null control

At 638ef80fdb the new check names nine files (4 `UNWIRED`, 5 `UNSTARTED`) before the rule about taking the mode, seven with it; here it names none. A name in a docstring, a comment, a list or a message starts nothing, and a script that only hands the word on is no subject. The refusal probe runs each tool unchanged but for a trailing comment first, and refuses to count when that is not green.

## Figures

- refusals of `ci_priority.py` that survive being emptied 10 of 13, now 0; of `inherited_red.py` 2 of 2, now 0: `python3 -I dev/audit/harnesses/r12_refusal_reach.py tools/audit/seat/ci_priority.py dev/audit/rca/inherited_red.py`
- options with no effect 5, now 0; 39 rows are named with the reason each is no defect, `--base` of `tools/ci/gate.py` among them: `python3 -I dev/audit/harnesses/r12_unread_flags.py HEAD`
- `179 self-testing, 179 wired, 0 unwired` and `5 control(s) that need a run line, 0 without one`: `python3 -I tools/audit/seat/selftest_wiring.py --check`
- `50 checks, 0 failed`, 26 at the base: `python3 -I tools/audit/seat/selftest_wiring.py --self-test`
- scope mutants all refused, the null passes: `sh tools/ci/selftest_scope_mutants.sh --self-test`
- roster plants `plants: 29, bad: none`, 4 stale at the base: `python3 tools/audit/seat/r10_roster_sync_mutants.py`
- `ALL 3356 ENTITY CHECKS PASSED`: `python3 tests/entities.py`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`
- `Architecture score: dS +0.0000 NULL`: `python3 -I tools/audit/archscore/score.py --diff origin/main HEAD`

The finders' harnesses, base then this branch (at 06ca5a4644; the later commits touch only what they do not read, or are re-measured above):
- `step_errexit.py` (sha1 ede729e8, 032db8c471): 4 of 4 controls blind, then 2 of 4. The two left do not test the wrapper.
- `unseen_selftests.py` (1cc1c496, 032db8c471): 5, then 0.
- `c1_orchestrator_tick.py` (bb2578c6, `r12pre/find/D5-k2`): 4, then 0.
- `behaviour.py mutant_masked_fix` (f0ddad709e): 2, then 0.
- `stale_rows.py --file ...mutant_run.py.md` (73230bb9, ea9d5a4884): 1, then 0.

Self-test seconds, base then here, on a busy box: `ci_priority` 0.05 and 0.06, `orchestrator_tick` 1.56 and 1.58, `mutant_run` 35.7 and 33.8, `selftest_scope` 14.6 to 17.6 and 15.2 to 18.3. The new steps take about 0.2, 1.0, 6.4, 1.1, 0.4 and 0.6 s. The nightly step was not run whole: the review read 105 s for 24 classes and the design 33, 52 and 493 s for the slow three. The last three `slow` jobs took 84.9, 67.4 and 67.3 minutes of 150.

The deep-link plants were not all run; one is a full `tests/card.mjs` run. Run: the unplanted census (green), X34, X34CAP4 and their control REV_CAP4 (red). The body lint did not read the red history in this box.

## Red checks

none

## Forward-carry

n/a: the carry check reads the round-11 roster, which holds no round-12 group. What later groups need is in the section above the head.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
