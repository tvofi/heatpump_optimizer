Fix review: merge d9aef6a22e7dc1544958d0e04e6cf3a1b3d1eabd

Round 4 of the records, a delta on `7b9efb1e1e`. The delta touches `HANDOVER.md`, `RULINGS.md` and `triage/r12-roundend.md` under `dev/programme/`, and nothing else; so does the branch's own diff. No code, test or harness moves, so under C5 every finding is a note.
All five corrections of the earlier review are in. Note 1 is the one worth a correction before the pull request opens: the handover was overtaken by two merges.
The brief gives no bus nonce, so there is no `bus-nonce:` line.

## Notes

1. Note: record: HANDOVER lists #5042 and #5048 under "Open". Both merged as `9b111749ab` at 19:15Z, before the last commit of this branch (21:09Z). It also says that #5048's verdict "is carried from `bafd9cb66c`"; a later comment on #5048 (18:37Z) withdraws that statement and puts a delta review of `bafd9cb66c..52fc2a7f85` in its place (`probe/pre-t-review-r13-ha-deps-pr3-delta`). The verdict, merge at `52fc2a7f85`, is right.
   Carry: R13-HA-DEPS
2. Note: record: the entry "round 13 finders that returned with cells unreached" repeats policy in its first half. `dev/governance/roles/COMMON.md:81-97` already requires everything in the dimension to be examined and relaunches the seat on what is `not_reached` in the same round; `RULINGS.md:99-101` says the same of the full universe. Only the choice of means, more finders or generous time limits, is new. The file's own preamble drops an entry that policy states.
   Carry: R13-ARCHITECT-PLAN
3. Note: record: the second quote of the entry on the board ("The point with your policy and rulings re-read is to always follow those rules") repeats `dev/governance/roles/orchestrator.md:13-21`: the contracts are "instructions you follow, not relay", `RULINGS.md` binds, and both are read after each compaction. The first quote, on board lines, is in no policy file; it narrows `RULINGS.md:219-222`, as the entry says.
   Carry: R13-ARCHITECT-PLAN
4. Note: record: the entry on long seats quotes "There is a tracked tool for two way", and the orchestrator's reading names `seat_comms.sh`. No file of that name is tracked at this head, and the script's own header calls it an out-of-tree prototype. The reading should say where it lies, or a reader looks for it in the tree. The part on background scripts is close to `RULINGS.md:369-371` and to the first entry of the same section.
   Carry: R13-ARCHITECT-PLAN
5. Note: record: two entries order work that no group of `wave-r13-groups.json` at this head names: `clear-first-setup`, and the four agreed one-source-of-truth changes. The entry on the latter does not say that they are still to be built. At this head `fixer.md` step 17 has "one owner per concern" and "no concept duplicated", and step 8 of `D7.md` and step 1 of `architect-planner.md` have the narrower rule, so the ruling is not a repeat of them.
   Carry: R13-ARCHITECT-PLAN
6. Note: record: both commits have a subject and no body. `5857cebf81` names the delta review's notes as its reason, and each of its hunks answers one of them. `d9aef6a22e` names the rulings and the withdrawn card, and touches `RULINGS.md` only.
   Carry: dismissed: the subjects give the reasons and the history is not worth rewriting

## The earlier review's five notes

- 1, P885's control: corrected in the Cause line and in the Binding. Re-run with each tree's own `fold_ledger.py check`: `9e8d9ab5f8` 0 violations; `d9d013efae`, `7160106b84` and `c5f7feb5d6` 1 each. `9e8d9ab5f8` is the first parent of `c5f7feb5d6`, and `7160106b84` of `d9d013efae`.
- 2, P884's figures: "far from the register's first pair" is gone, the reason for the smaller figures is given as a possibility, and the split-once times are added. My own runs at this head, two each way, beside the entities runs: 13.0 and 14.4 s against 48.7 and 55.0 s, about 73 to 74 % less, output identical. That lies between the two figures the entry gives (76 % and 68 %). The entry names no ref for its second measurement, 21.8 and 21.2 s against 64.9 and 69.6 s; I could not trace it, only confirm its size.
- 3, #5048: the head is now `52fc2a7f85`. Its state since: note 1 above.
- 4, `calm-releases`: the entry now says that the releases entry answers it.
- 5, the census lead: corrected, though the earlier review had dismissed it.

## The five entries of 31 December and the withdrawal

- **Quotes and readings.** The owner's words are in quotation marks in all five. `seat_comms.sh` is marked as the orchestrator's reading, and the four proposals as the orchestrator's wording. The other text beside the quotes only says what each entry binds, as the section's opening says it does. I cannot see the owner's session, so no quote was compared with an original.
- **The withdrawal.** The card `fewer-entries` in `CARDS.json` asks about "about fifteen entries instead of over eighty", which is the change the quote reverts. It is marked in the list of accepted cards and listed under "Superseded, spent or expired" with its reason.
- **Private data and opinions.** None found. The five entries speak only of how the work is done and of the product. No added line of the branch holds a machine path, a mail address or a session link.

## Checks

| check | head `d9aef6a22e` | merge base `112bd310b5` |
|---|---|---|
| `policy_lint.mjs` | 0 errors, exit 0 | 0 errors, exit 0 |
| `closure.py no-copies` | exit 0 | exit 0 |
| `tests/entities.py` | 3498 checks passed, exit 0 | 3498 checks passed, exit 0 |

- `git merge-tree --write-tree` against main at `dced06452b`: exit 0, no conflict.
- `handoff-wip/r13-records-5` still pointed at the reviewed head when this was written.
- `entities.py` ran with `tests` and `tests/hastub` on `PYTHONPATH`, as `tests/run.sh` sets it, and the packages of `tests/requirements-ci.txt`.

Not verified: the wording of the quotes, and the red history, which was not read here (boxlint). No mutation proof or finder's harness applies: the diff changes no behaviour. The timing script is mine: it replaces `ast._splitlines_no_ff` by one that splits each source once.
