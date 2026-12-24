Plan review: revise cfa436c3cea46b532d97df0acd649c881b7afa87 lost-issue: open issue #4700 is left with only a done group, and two additions sit on groups already under review

Delta review of b0e6e198..cfa436c3, read 2026-12-24 against origin/main 0bd38e01a5 and GitHub at 00:06Z. Group names drop the `R12-` prefix. What earlier reviews accepted was not reopened. The three blocking points are routing edits, and none needs a new group. The placement, the cut and the dates otherwise hold.

## Blocking

1. **#4700 is open and no open group holds it.** This range marks SEAM-money-scenario-hybrid done (#4842). That pull request says `Refs #4700`, not Closes, and leaves 73 unpinned sites: `scenario_savings` 31, `scenario_offer` 13, `room_source` 29. The roster names #4700 nowhere else. The plan names only #4853 and #4860 as merges that left work unbuilt, so that sentence is false too. CLASS-CLOSE-GOV counts #4700 as a member of roll-up #4731, which then has an open member without an owner. It is the only open issue among those of the 40 done groups. LEDGERED-SURVIVORS looks like the natural owner, since its brief is the ledgered survivors, but it does not name the issue.
   Fix: move #4700 to an open group with the 73 sites in its brief, in the roster and PLAN.json, and correct the sentence.
   Carry: R12-LEDGERED-SURVIVORS
2. **Four friction keys are added to a group under review.** The brief of GOV-record-contracts now asks for absorb-verify, carry-audit, fixer-step-2 and features-freeze, while its #4888 is open for review. ADR-R12-046 refuses additions to a diff under review and sends them to a new or open group. The body of #4888 names none of the four and says `Closes #4606`, so its merge would close the issue with them unanswered.
   Fix: put the four keys in an open group's brief (GOV-metrics already holds the friction issues) and take them out of GOV-record-contracts.
   Carry: R12-GOV-metrics
3. **D14-s2-04 is moved to a group under review.** CLASS-R11-RESIDUE is #4870, open for review. The move rests on the body of #4893, which says main reads neither annotated constants nor `module.CONST`. Main does: `_const_map` and `_iid` from 0bd38e01a5, run on a planted module, resolve `A: str = "annotated_id"` both as `A` and as `issues.A`. #4870 changes a different thing, looking in the constant's own module first. The register also files the id under another class than the finding names, as #4893 says.
   Fix: re-run the finding's harness on main. Close it with the number, or place it in an open group.
   Carry: R12-GOV-scan-coverage

## Required additions: the four late items

None of the four is placed. They arrived after the cut and do not block by themselves.

4. **D15.md step 1 takes the newest tag.** Confirmed at `dev/governance/dimensions/D15.md:23`; `dev/audit/harnesses/d15_restart_gaps.py:15` names the same unfiltered command. Origin has 11817 `archive/` tags, and some are dated between two releases. Filter on vX.Y.Z in both. HARN-D15-INPUTS is done, so this needs an open group, before the D15 catch-up seats run.
   Carry: R12-CATCHUP-D15-M1
5. **`dbg_bundle_gen.py` rows have no version and `lifecycle` is empty.** Confirmed by reading (`tools/replay/dbg_bundle_gen.py`, the row literal near line 134, and line 203). I did not run the null control. Same timing as item 4.
   Carry: R12-CATCHUP-D15-M1
6. **`debug_replay.py` seeds every window from the final stores.** Confirmed by reading: `seed_stores` (line 62) runs once per replay, and `trim_replay` trims the fixture, not the stores. Same timing as item 4.
   Carry: R12-CATCHUP-D15-M1
7. **D2.M5 catch-up findings D2-s3-81, D2-s3-82 and D2-s3-83** (79c955521d, all medium, verification pending). No plan file names them. CATCHUP-D2-M5 still reads `not-started`, though its report exists. Place them after the judge.
   Carry: R12-CATCHUP-D2-M5

## Missing after-edges, against the owner's text order

I expanded all 203 table rows, sets included, and compared `changed by` with the transitive `after` of the group each row is placed in. I also compared the file lists of every text group with every open group.

8. **Final verification does not wait for text groups that hold its files** (point 5 of the order). At the plan's own start times the strings and card parts start 34 minutes before TEXT-docs-mechanics ends.
   - TEXT-verify-strings and TEXT-verify-card need TEXT-docs-mechanics, which lists strings.json and the card.
   - TEXT-verify-dev needs TEXT-docs-setup, which corrects docs/CONTRIBUTING.md (D6-s7-25, #4373, #4529).
   - TEXT-verify-comments needs TEXT-product-strings, TEXT-docs-setup and TEXT-docs-mechanics, which list package files it reads.

   With all six edges the closure stays 2027-01-03T23:18Z. Add them.
   Carry: R12-TEXT-verify-strings
9. **The cut removed an edge that the table still asks for** (point 2). NZONE-CARD-DOCS is in `changed by` for D5-s4-11, D5-s4-12, D5-s4-16, D5-s4-20 and #4387 (TEXT-comments-production) and for #4532 (TEXT-product-strings). Those groups no longer wait for it. ADR-R12-050 argues that the groups share no edited file. That is true, but the order asks what changes the behaviour described. Restoring both edges gives 2027-01-03T23:52Z, which equals the uncut plan on the real states. I accept the cut, because the verification parts wait for NZONE-CARD-DOCS and its brief renders new zone items. The table must say, for these six rows, why the text may go first.
   Carry: R12-TEXT-comments-production
10. **GOV-ledger-tools has no `after` at all.** Its order after #4887, #4888 and #4870 is only prose, and `next_step` leaves out #4870, which edits text_ledger.py. It also shares text_ledger.py with GOV-selftest-seat, and bugclasses.json and comment_ratchet.py with GOV-scan-coverage; the model runs all three at once. Name a file order.
    Carry: R12-GOV-ledger-tools

The other rows without an edge are right as they are. The rows of TEXT-act-wrong-first go first by point 4, and the rows placed in behaviour groups are written with the behaviour.

## Checked and holding

- **Closure: reproduced.** `replan.py` at coordinator cap 3 from 2026-12-23T23:30Z gives 2027-01-03T23:18Z, with the plan's copy and with main's. The critical path is 254.89 h: SEAM-store, NZONE-SCHEMA, NZONE-PHYSICS, NZONE-SOLVER, NZONE-CYCLE-SURFACE, NZONE-CARD-DOCS, TEXT-docs-mechanics, TEXT-verify-docs. 73 batches, 23 stamps, 94 groups open of 134. Every start and finish equals the committed file; the committed one also carries `kind` per group and other stamp labels, which my run from a file does not.
- **The other dates: reproduced.** On the earlier states 2027-01-04T03:56Z after the cut and 09:39Z before it; 2027-01-06T21:40Z at cap 2.
- **`objective-check`: OBJECTIVE PASS** on a local commit over main 0bd38e01a5, floor cost 0.0 h.
- **Delivery states: true** for all 134 groups against GitHub. Every `done` group with a pull request has it merged, and all 22 `in-review` groups have an open one.
- **Late findings: each placed once.** Share a: 6. Share b: 77 rows, of which 73 are grouped and 4 are baseline-only. Share c: 62, of which 60 are grouped and 2 are fixed at main. That is the plan's 139. All 143 register rows equal the judges' rows field by field.
- **Behaviours and leads.** Of the 31 behaviours, 26 are one carry each and 5 are existing issues. Of the 33 leads, 32 are one carry each and one is fixed at main.
- **No id lost.** 893 findings became 1032, and the 444 issues are the same. None is in two groups, and PLAN.json and the roster agree. Point 1 concerns the state of a group, not a dropped id.
- **The splits.** The five verification parts name all eleven text groups. Every finding of a text group has a row by its id or its issue. No edge dangles and there is no cycle.
- **Private items: none found** in the 13712 added lines.

Not run: the suite, `prepr`, mutation, and the finders' and judges' harnesses.
