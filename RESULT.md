Fix review: blocked 852f19fa4fd2cd1b9739bf3db48c7a2776de4b3b evidence-loss: a short report is thrown away when its automatic re-run returns nothing

# review-r13-finder-scope-3

Head 852f19fa4fd2cd1b9739bf3db48c7a2776de4b3b on `handoff-wip/r13-finder-scope-2`; the delta from 40656e6acd23b24a27e4bed7667192ad3ef4ec81, 12 files. Second review round of this change. No `bus-nonce` in the brief. No file under `custom_components/`, no golden, no version moves, so the claim, D12-matrix and actuator steps do not apply. No pull request, so no body lint and no red history was read. The mutants and round scenarios are mine: stub agents driving the committed `audit-find.js`; no finder was run.

**One thing blocks, and it is small.** The rest of the texts can open as they stand. After the repair below, only that delta needs a read.

## The blocker: `audit-find.js:444-455`

The delta makes a short report (examined below universe) a refused one. The driver then sets it to `null` and runs the seat again. If the second run returns nothing, the first report and its findings are gone from the driver, and `args.relaunch` cannot bring them back.

D3-s1 returns a short report holding one finding, and its re-run returns null:

| driver | nothing named | `relaunch: [D3-s1]` | `defer: [D3-s1]` | box B14's evidence file |
|---|---|---|---|---|
| base 40656e6acd | intake runs, finding in it | same | same | holds the finding |
| head 852f19fa4f | intake refused, D3-s1 missing | **intake refused, D3-s1 missing** | intake runs **without the finding** | **seat missing, no finding** |
| head with the repair | intake refused | intake runs, finding in it, seat open | runs without it | holds the finding |

It is not a rare path. By the capacity figures every D3 seat reports short, so each is run twice on a long box. What the seat wrote on disk may survive; the driver does not read it.

Repair, tried here: keep the first report and use it when the re-run is null (`reports[s.id] = (await finder(s, left[s.id])) ?? first[s.id]`). Intake still refuses it unless the seat is named. Add a case for it.
Carry: R12-OWNER-FINDER-PAIRS

## 1. Notes 3 to 11

| note | answered? |
|---|---|
| 3 | yes in the texts; the ungated survivors do not keep the round open (note B) |
| 4 | yes, with the blocker above and note A |
| 5 | yes: "the whole step" is in the ledger and the seat is in `open` |
| 6 | yes, all four lines |
| 7 | yes |
| 8 | yes: D4 33, D8 14, D10 182, D12 165 files; `unclassified=0` |
| 9 | in the prose only (note F) |
| 10 | yes; twice after the join (note E) |
| 11 | yes: returned apart with the issue number. It is in the workflow's return value only, not in the round record |

No new sentence adds direction the ruling does not carry. "Relaunched in this round" and "no later round is trimmed" follow from "every round" and "full universe". No step reads as covered in the ledger through the new code; notes B and C are where the round can still read as closed.

## 2. Conditions taken away

18 removed one at a time; `check-wave-script.mjs` is 348 passed, 0 failed untouched. **13 go red**, more than the six asked for: short row not refused; naming does not lift it; intake ignores `relaunch`; re-run not told what was left; deferred step not recorded; ungated survivor not in the ledger; `open` without relaunch; `open` without defer; intake not told of open seats; quiet window's end condition; "never rejected"; corroborations not returned; corroborations out of the prompt.

**5 stay green** (note D).

## 3. Note 4 and D3

- **Wanted by the text?** Yes. COMMON.md says a short seat is relaunched in the same round, and the refusal enforces the naming.
- **Loud?** Yes at intake: `intake refused: D3-s1, ... not reported`, with all ids. Not in a box: B15 short twice returns `missing: []`, and nothing says the second report is short too.
- **Deadlock?** Not at intake: with all eight ids named (four seats and four twins) it runs and lists eight open. Naming only the four base seats is still refused. **But the round can never close on D3**: the driver has no way to continue a seat (note A). Nothing enforces the closing either: it is one sentence in the intake prompt, and neither `audit-verify.js`, `audit-plan.js`, `closeout.py` nor `round_metrics.py` refuses an open seat.
- **Simplest that keeps the ruling whole:**
  1. Accept a short report whose counts close, and let the driver compute `open` from what is left: `not_reached`, `unfinished`, ungated survivors, deferred seats. `args.relaunch` as a list typed by hand then goes away.
  2. Let `args.left` (`{seat: [items]}`) dispatch only those seats, with the RELAUNCH text the prompt already has.
  3. Refuse in one place, where the round closes, while `open` is not empty.

  Findings then enter at once, and D3 is worked off box by box. This is a recommendation, not a condition of the merge.

## 4. The capacity figures

The arithmetic holds: 13491 / 309 = 43.7, so 44; the ratio is 4041.1 / 7898.7 = 0.512, so 22.3, so 23; 88 and 46 with the twin; 29600 and 15144 script-hours. All scripts ended rc 0 and none timed out. **What the figures assume does not hold:**

- **309 is not a speed.** It is the size of the slice each of four round-11 boxes was handed (`REPORT-D3-u1a.md` to `u1d.md`). The box times cannot be read from the logs; one log spans 52 hours, with restarts.
- **23 counts the saving twice.** Those 309 were already driven with the line-reach skip (`mutation_table.reach_skip` is line-level; box u1a records 1549 skipped runs). So 44 is the figure with the pre-screen, and 23 has no support.
- The 309 ran a fast net first (scripts under 120 s plus `env_drift`), then every closure script on the 233 to 245 survivors. The new measurement prices one full pass, `entities.py` included. The two are different units.
- Round 11's sites were the unpinned ones; 12900 of today's 13491 are recorded killed. They may die sooner. That is unmeasured, and it can move 44 either way.
- Boxes are whole per seat: 12 + 5 + 19 + 10 = 46, not 44, unless seats are split.
- 40 sites, one run each: a bootstrap puts the ratio at 0.43 to 0.59.

Use "about 45 slices of 309 per finder, box time unknown". Time one slice of killed sites before boxes are ordered.

## 5. The join

`git merge-tree` with `handoff-wip/r12-m4-ready` (db46806189b7c9aee82072e62ba317e05d62affb): rc 0, no conflict; with `origin/main` rc 0 too. At the joined tree:

`entities.py` (ALL 3498 ENTITY CHECKS PASSED), `rules_sync --check`, `policy_lint`, `policy_lint --budgets`, `fragments_sync`, `brief_lint`, `check-wave-script` (348 passed, 0 failed), `machinery_ratchet --self-test`, `check_scopes` and its self-test, `enumerate --self-test`, `tests/structure.py`: all rc 0. I did not repeat them at the base, since nothing is red.

## Notes, none of them blocking

**Note: relaunch: A. A named seat cannot continue.** A second launch of box B15 with `relaunch: [D3-s3]` gives a first prompt without the RELAUNCH text, so the seat starts from nothing. It also runs the twin again. What was left is only known inside one process. Section 3, item 2 repairs it.
Carry: R12-OWNER-FINDER-PAIRS

**Note: escape: B. Ungated survivors do not keep the round open.** They reach `unfinished` of D3.M3, but `open` stays `[]`.
Carry: R12-OWNER-FINDER-PAIRS

**Note: escape: C. Two older ways past the new refusal.** A row of 10 of 10 beside `unfinished: D3.M3` passes, and so does a row with universe 0. Both leave `open: []`. The ledger shows both; the refusal does not see them. Refuse a step that is closed and unfinished at once, and one whose enumerator printed nothing unless its brief allows it.
Carry: R12-OWNER-FINDER-PAIRS

**Note: harness: D. Five conditions no case holds.** (1) `!reports[s.id]`: a deferred seat that did report whole; (2) the intake sentence that a deferred seat keeps the round open; (3) `ungated` required in the quiet schema; (4) a deferred twin's step; (5) `corroborations` required in the read schema. (3) and (5) matter most: the code reads a missing list as empty.
Carry: R12-OWNER-FINDER-PAIRS

**Note: record: E. The ruling stands twice in `RULINGS.md` after the join** (lines 83 and 101). Drop this branch's copy when it is rebased.
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: F. Decision 0018's trim is closed in prose only.** `round_metrics.py` still credits unchanged cells in any round that holds a `sweep_coverage.json`. Limit it to round 12.
Carry: R12-OWNER-FINDER-PAIRS

**Note: D15: G. D15 is short by design.** `d15-installs` prints every bundle ever sent (today one, of round 10), and a line without its bundle is `not_reached`. Unless each old bundle is named again, all six D15 seats are refused, and named they stay open for good. Either the seats get every listed bundle, or `D15.md` says which lines are this round's.
Carry: R12-OWNER-FINDER-PAIRS

**Note: wording: H. An `open` id is not checked.** `relaunch: ["D3-s9"]`, which does not exist, is listed open, and so is a seat that reported whole.
Carry: R12-OWNER-FINDER-PAIRS
