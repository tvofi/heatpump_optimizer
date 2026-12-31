Fix review: blocked e35d7973eee35effbc4091704addd801722c95fb evidence-loss: a new refusal drops the reports of eight D5 seats every round, and a relaunch can drop earlier findings

# review-r13-finder-scope-4

Head e35d7973eee35effbc4091704addd801722c95fb on `handoff-wip/r13-finder-scope-3`; the delta from 852f19fa4fd2cd1b9739bf3db48c7a2776de4b3b, 8 files. Third review round of this change (a re-cut is owed from the fourth). No `bus-nonce` in the brief. Nothing under `custom_components/`, no golden, no version file moves. No finder was run: fake seats drive the committed `audit-find.js`, with a fake origin that carries out the collector's prompt. The harness is mine, in `harness/`, with the trial repair as a patch. The 19 mutations were not repeated.

The short-report blocker of the last review is fixed: dispatched once, finding at intake, seat open. Three things block; all are small, and one patch repairs them.

## Blocker 1: the two new refusals throw away whole reports (`audit-find.js`, `denominatorGaps`)

**Universe 0 outside D15.** D5.md gives steps M1 to M3 the rows `text_ledger.py outline` prints. Run at this head, it prints 495 rows for D5-s1 and D5-s2 and **0 for D5-s3 to D5-s10**, whose cells are code only. All eight own M1 to M3, so an honest report has universe 0 there and is refused, twice, every round.

| D5-s3 to s10 report 0 for M1 to M3 and one finding each in M4 | base 852f19fa4f | head | trial repair |
|---|---|---|---|
| one launch | intake runs, 8 findings in | **no intake, 8 seats missing** | intake runs, 8 in |
| the eight deferred | 8 in | **intake runs, 0 of 8 in**; eight seats open | 8 in |

A relaunch cannot help: the same enumerator prints 0 again. Round 13 can pass intake only by deferring them, and then it cannot close.

**Closed and unfinished at once.** A report with a finding, refused for this and refused again or not answered on the re-run: base takes the finding, head reports the seat missing. Deferred, head runs intake without it.

Over the committed round 10 and 11 reports that state a universe (70 seat reports), the first refusal hits 8 with 42 findings and the second 14 with 76 (they overlap). In round 11 "unfinished" beside full counts mostly meant depth: D0-s2.M6, D3-s2.M3 (the quiet-window gate), D17-s2.M3.

Repair, tried: do not refuse either. `openOf` already lists every unfinished step, so the seat stays open and its findings are kept. For universe 0, my patch only removes the refusal, which reopens last round's note C for other steps; the better form lists such a step as open, except D15 and D5.M1 to M3.
Carry: R12-OWNER-FINDER-PAIRS

## Blocker 2: a relaunch by `args.left` can lose what the first run found

The first run of D3-s1 was short, with finding 01, in the box branch.

| the relaunch returns | what intake gets at head | trial repair |
|---|---|---|
| counts that do not close, twice | **D3-s1 missing, 01 gone**. The box itself says `missing: []`, `open: {}` | 01, seat open |
| a whole report without 01 | **01 gone, nothing missing, nothing open** | 01 and the new one |
| nothing | 01 kept, if the collector reads "does not name" as "has no report for"; **01 gone** if it reads the seat's name under `missing` as naming it | 01, both readings |

The second row is silent. "Keeps every finding of your earlier report" is only asked of the seat; nothing checks it. The old entry stays in the branch's git history, which no step reads.

Repair, tried: re-check the counts after the retry of a relaunch and treat a refused report as none; in the collector's text, key "keep" on the `reports` object, and carry over each old finding whose id the new entry lacks.
Carry: R12-OWNER-FINDER-PAIRS

## Blocker 3: a round can be closed with ground nobody covered (`closeout.py`, `round_open`)

Its text says "an empty list is the only pass". Planted ledgers for round 13:

| rotation.json at main | head | trial repair |
|---|---|---|
| whole (null control) | passes | passes |
| one step with something not reached (positive control) | refused | refused |
| D3 has no round-13 entry | **passes** | refused |
| only D5 recorded, 17 dimensions absent | **passes** | refused |
| D3.M3 has no row, or D3's coverage is empty | **passes** | refused |
| D3.M3 examined 1 of 9, `not_reached` empty | **passes** | refused |

The driver writes every dimension, so this takes a partial ledger: a write or a merge that lost one. That is what a closing check is for. The repair compares with the ledger's own `steps`, leaving out the owner-only dimension, which has no public record.
Carry: R12-OWNER-FINDER-PAIRS

With the patch `closeout.py --self-test` passes (67 checks at this head). `check-wave-script` gives 358 passed, 2 failed: the two cases that pin the removed refusals, which have to change with them. New cases are still to be written.

## The other questions

- **Null control.** A whole round: nothing missing, `open` is `{}`, no box evidence, each seat dispatched once.
- **`args.left` replaces only what it ran: yes.** Two boxes (B4, B14) relaunched from one `open`: exactly D1-s1 and D3-s1 changed, all other entries equal. A second relaunch of D3-s1 keeps findings 01, 03 and 04. The other 14 boxes refuse the same `open`.
- **`prepr.sh`**, scoped, once, no body: rc 0. The code steps and closures were skipped, as ordered. No body lint, and the red history was not read.
- **Joins**: `git merge-tree` is clean with `origin/main` (b0e2612e2af30d10962f216ec100ce16753864aa) and `handoff-wip/r12-m4-ready` (64d42d0142ffeef6452381b25372636d72e0adf8).

## The builder's choices

| choice | judgement |
|---|---|
| `args.left` requires `args.box` | sound |
| a one-launch run writes box branches when something is left | sound; see note B |
| the closing refusal starts at round 13 | for tvofi, below |
| D15 with no bundle reports universe 0 | for tvofi, below |
| a short twin's ground goes under `unfinished` | sound; it keeps the round open, as "all finders" asks |
| an ungated survivor is listed under its seat | works, but see note C |

**For tvofi to decide, since each touches "All finders, in every round, should always cover the full universe":**

1. D15 now owes only the bundles handed to it; older bundles are listed, not run again. That is old ground left out by rule.
2. A round handed no bundle records D15 as 0 of 0, and it can close. Before, every step was unfinished.
3. Round 12 is not held to the closing refusal. The builder's reason is that it was trimmed.

## Notes, none of them blocking

**Note: order: A. The ruling is not in main.** This branch removes its copy. Joined with main the text is in `RULINGS.md` 0 times, with `r12-m4-ready` once. Open this only after that one has landed, or keep the copy.
Carry: R12-OWNER-FINDER-PAIRS

**Note: evidence: B. A quiet window that returns nothing leaves no box evidence.** In a one-launch round the driver throws before `leaveEvidence`, so the reports exist only in that run. The throw is older than this change; moving the write above it is enough.
Carry: R12-OWNER-FINDER-PAIRS

**Note: relaunch: C. `open` is not fully `args.left`.** An ungated survivor in it relaunches a finder, which does not gate it. A twin's survivor (D3-s1-71) is listed under D3-s1, not its twin. A missing seat is in `missing` only, so handing `open` on does not run it again.
Carry: R12-OWNER-FINDER-PAIRS

**Note: D15: D. The prompt and the new refusal disagree.** With a bundle and no export document the seat is told the timeline replay "is unfinished"; if it also counts that step as examined it is refused. Blocker 1's repair removes this.
Carry: R12-OWNER-FINDER-PAIRS
