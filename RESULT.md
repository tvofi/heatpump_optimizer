Fix done: b8605d7d6be0526e8ef2f838e3b059851d4350f4

Group R13-MEASURES-HONEST on handoff-wip/r13-measures-honest, six commits by topic. Base origin/main 33fe6194ce; the long suites ran on 4989674191, one bookkeeping file older. All 17 findings are met, and #4677's open part. #4733 is a roll-up and stays open until its members are closed.

NOT READY TO OPEN: five rows rise because their counter now sees what was there. No row is raised on the branch, so these stay red until the owner rules:

| row | recorded | corrected, round-12 end 9b111749ab | corrected, main now | the sites that explain the difference |
|---|---|---|---|---|
| const_modules_over_50 | 4 | 5 | 5 | debugger.py hands the whole of const on, `conf_keys(vars(const))` |
| coordinator_module_reach | 9 | 16 | 16 | CoordinatorDiagnostics: three `_read(coord, "_learned...")`, four getters in LEARNERS |
| coordinator_multiassigned_attrs | 70 | 74 | 74 | changed in place by a second function: _energy_totals, _external_heat, _sysid, _thermal_model |
| seam_cut_total | 306 | 411 | 411 | the five `_pipeline.hub.*` views and the one chained to them (solve_failures) |
| archscore.coordinator_private_reach (tests/ci_budgets.json) | 2 | 18 | 18 | 16 reads of public views of a private: thermal_params 8, accuracy 2, away_state 2, thermal_model 2, mold_floor_series 1, solve_failures 1 |

The branch itself moves none of the five. The third score counter falls: literal copies 97 to 90 at both ends. Readings match the plan's (90, 74, 18).
First values of new rows: unread_members 7 (11 before the deletions), foreign_private_reach 37. Lowered: name_kept_members 33 to 9, module_excess_loc 16625 to 16614, 13 seams over 7 classes of the class ratchet, the cycle lane's five payload records.

Score: dS +1.0000, dead_members 1 to 0 with the corrected counter at both ends. It is one deleted function; the old counter read 0 at both, so no plan move should count it.

Checks at the head or one docstring before it
- Green: the scripts the scope names, but the three below. Goldens move nowhere. Score calibration 660 of 660, expected.json untouched. 20 of 20 rule mutants killed.
- Red, by the five rows alone: tests/structure.py (four), one check of 3535 in tests/entities.py (the fifth), and prepr's merged-structure step.
- tests/doc_claims.py: 493 of 493 at the head.
- prepr ran scoped (code and closure steps skipped); the red history was not read here. CI's closures were not recorded.

Finders' harnesses at the head: reach 5 unlisted to 0, and its respelling no longer moves the row; protocol rows 24 to 0; orphans 1 to 0; doubled payloads accepted 5 to 0; slack 13 to 0 and planted seams accepted 2 to 0; off-grid sliders missed 2 to 0; unproduced read accepted 1 to 0.
- Two of them needed help: the payload harness with its hook's new helper added, and the slider harness stops at its third arm, whose text main has since changed. The card-read harness cuts the check's text at a line that moved and does not run; a control in the check stands in for it. Seven "twin" harnesses are on no ref I could find; the self-checks cover their claims.

Worth knowing
- Seven unread members stay, counted: six are read by tests alone, and _slab_fit_used is R13-SYSID-ONE-FIT's to delete.
- A class count below its record is now red. Two pull requests that each close a seam of one class will need the second to lower the record again.
- tests/ci_budgets.json has the same kind of slack (duplication_copies 68 against 3, for one). Not in this group's files, left alone.
- The small repairs (r13-repairs-joined, r13-hotfix-freq-split) merge without conflict; structure_budgets.json then wants its module_excess_loc read again.
- A repository hook and the session's own safety check each refused one command of mine (a kill by name, an unneeded delete). Neither ran.
