# Round 12 preparation: report (2026-12-20)

Prepared alongside round 11's closure. Nothing here is merged and no PR is open: the round-11
session opens the two PRs below through the `hpo-author` App right after the round-11 stamp.
Nothing touches round 11's PRs, roster or seats. No finder was fired.

## Ready

| deliverable | ref | review |
|---|---|---|
| Start evaluation: 231 objects, 18 cards, `finder_gating` and `finder_trim` recorded; `finalise.sh` P01-P19 for the post-stamp reads | `handoff/r12-evaluation` 30e0286c5b | `Evaluation review: approve 30e0286c5b` (round 2; round 1 revise at 693624f2ef) |
| Finder cut: `cut.py`, `cut_prompts.py`, `seats.py`, intake re-verify list `REVERIFY.tsv` (365 findings -> 21 R12V seats; 44 roll-ups close with their members), runbook | `handoff/r12-finder-cut` 22c7f7ddd8 | dry run at b29766d502, below |
| D5/D6 seat re-split (`scopes.json`) | `handoff/r12-scopes-resplit` 1bd8f998f7 | `check_scopes.py --scopes` rc 0 at b29766d502 (committed scopes: rc 1) |
| P3 plan, pre-finder revision 1: 54 groups (48 from intake + the 6 ACCEPTs, `gates_finders: false`), triage keep 348 / merge 9 / defer 8 / refuse 0, 22 ADRs, cards C1-C3, draft roster `wave-r12-groups.draft.json` | `plan/r12` 6f45e807c0 | `Plan review: approve 6f45e807c0` (round 2; round 1 revise at 35048615be) |
| PR bodies for the evaluation and the re-split | this branch, `PR-*.md` | template headings of `.github/PULL_REQUEST_TEMPLATE.md` |

### Finder count and model per dimension (dry run at origin/main b29766d502, a proxy)

Command: `python3 -I dev/audit/rounds/round12/finder-cut/cut.py --repo <wt> --base b29766d502...` then `seats.py`.
C = 146 changed files, 31 pulled in by closures, W = 177. Every fired seat keeps round 11's box,
placement, model and window.

| dim | mode | seats fired | model |
|---|---|---|---|
| D0 | delta | 0 (no file of its 3 changed yet) | opus-5-5 |
| D1 | delta + full control | 3 + 3 control | opus-5-5 |
| D2, D4, D9, D10, D12, D16, D17 | delta | 3 each | opus-5-5 |
| D3 | delta | 2 (s1 empty) | opus-5-5 |
| D5 | docs | 10 | opus-5-5 |
| D6 | docs | 5 (s4, s6, s8-s11 empty) | opus-5-5 |
| D7 | delta | 3 | s1, s3 fable-5-2; s2 opus-5-5 |
| D8 | delta | 0 | - |
| D11, D13 | whole | 3 each | opus-5-5 |
| D14, D15 | delta, no file axis | 3 each (findings restricted to W) | opus-5-5 |
| DX0 | whole, owner-only | 5, owner's local seats | opus-5-5 |

That is 56 finder seats on the 13 boxes, plus 3 D1 control seats and 5 DX0 seats; 9 seats do
not fire (`cut_prompts.py`). Round 11's tail (#4333, the process-view/two-tank stack) is not in
this proxy. It changes D0's 3 files and much of D1-D17, so these counts move at the baseline.

## Waits on the round-11 stamp

1. Round 11's `OBJECTIVE.json` and the stamp sha. Then `finalise.sh <stamp> <OBJECTIVE.json>`
   fills P01-P19. P01-P03 (regret grid, operation, generality) run on a cloud seat; the rest are
   local and need the beat's scorecard directory (P04-P07, P09, P11-P13, P15) and the host
   project directories (P18). A delta evaluation review follows.
2. The owner's rulings on the cards below.
3. Re-run `resplit.py` on main after the stamp (the tail moves the units), then open both PRs and
   merge them.
4. **The R12 baseline `<BASE>` is green main after those two merges, not the stamp sha:**
   `check_scopes.py --round 12` refuses any sha without `round12/EVALUATION.json`.
5. At `<BASE>`: `cut.py`, render (round 11's `render_finder_prompt.mjs`), `cut_prompts.py
   --write`, dispatch with the printed `--seats`, the D1 control as twins on box T1, and the
   21 R12V re-verify seats from `REVERIFY.tsv`. Then plan revision 2 re-cuts the groups on the
   re-verified register plus the delta findings.

## Measured estimate, stamp to first finder

| step | measured | command or source |
|---|---|---|
| finalise, local reads | 10.1 s for P08 | evaluation reviewer's run of `finalise.sh` P08 |
| finalise, heavy reads | ~16.5 min regret + ~18 min generality | commit times of the draft's checkpoints 77a0844f00 and 194c2730eb (upper bounds of the step) |
| evaluation PR open to merge | 3 h 16 min | `gh pr view 3669 --json createdAt,mergedAt` (round 11's) |
| `check_scopes.py --round 12` at the baseline | 2 min 23 s | `time` at b29766d502 |
| `cut.py` | 35 s | `time` at b29766d502 |
| baseline to first fire | 18 min | round 11: 92d38ecb64 at 19:05:23Z, first fire epoch 1794857025 (19:23:45Z) in `finder-fires.tsv` |
| owner card rulings | not measured | depends on the owner's availability |

The measured sum is about **4.4 h plus the owner's ruling time**. This assumes the heavy reads run
in parallel with the local ones and the review delta is short; the second-round reviews took 25
to 56 s of seat time each. Round 11 took 37.7 h from close to baseline (study, 2026-12-19).

## Owner decisions owed (cards; nothing applied)

- **E (evaluation, 18 cards)**, at `handoff/r12-evaluation`: E12-COVERAGE, E12-D12, E12-D16,
  E12-N-CONVERGENCE-FIELDS, E12-N-CLOUD-TRANSCRIPTS, E12-ROUND-METRICS, E12-R-WORKFLOWS
  (remove audit-fix.js and audit-wave.js), E12-N-RULE-YIELD, E12-N-COVERAGE-READ,
  E12-N-REGRET-INSTALLS, E12-N-DX0-READ, five thresholds (E12-T-*), and two from the trim:
  - **E12-TRIM-COVERAGE:** read `coverage` literally under the trim (D0 and D8 read 0; D5 at
    most 29/1099 at the dry run), or credit the r12pre sweep for cells outside the cut. The
    second option is a 0018 definition change with a null control for D1 only.
  - **E12-TRIM-INTAKE-ATTRIBUTION:** the literal reading, in force, counts the intake findings in
    released code as round-11 escapes. Counting them as round-12 finds is a code-owned 0018 change.
- **P1, ADR-R12-019:** build the 11 instrument and governance groups (93 issues, critical #4645
  among them) at round 12's start, as recommended, or defer them a round. Projected wall
  313.73 h against 311.0 h (`replan.py ... --start 2026-12-21T00:00:00Z`).
- **P2, plan cards C1-C3:** the six archscore counter blind spots (#4675 #4678-#4682) go to round
  13's start; #4609 (main commits without a PR) and #4611 (strict checks and last-push approval
  off) go to round 13.
- **P3, coordinator cap:** keep 2 or raise it for round 12. 17 groups list `coordinator.py`.
- **R12-PREP-C4, how the trim ruling is encoded** (my reading, to confirm or correct):
  - W widens C by the tests whose recorded closure reads a changed file, not by the full closure
    of those tests.
  - D14 and D15, which have no file axis, run whole but report only findings whose owning file
    is in W.
  - D5/D6 "docs citing changed code" is a text file naming a changed path or basename;
    `__init__.py`, `const.py`, `README.md` and `index.html` are excluded as basenames.
- **R12-PREP-C5, D5 headroom:** D5-s7 (`tests/features.py`, 44 units under the cap) and D5-s9
  (`rest`, 40 under) cannot be re-cut by moving globs. If either one passes 4500 at the
  baseline, the fix is a file-axis split or a new seat, and a new seat is an `audit-find.js`
  BOXES change.
- **R12-PREP-C6, the R12V re-verify seats:** 21 seats of at most 30 issues each, on opus in the
  cloud (D4's on a Chromium box), harness at `<BASE>`. Each closes its issue with the number or
  plans the fix; no issue is closed before the owner rules this card.

## Notes

- Round 11's closeout routes the 409 r12-intake issues and the 12 deferred round-11 groups, with
  `--successor 3394`. Its dispositions report (`r11/local-reports/closeout-dispositions-1220.md`)
  did not exist when this was written, so the plan keeps round-11 groups as "pending round-11
  closeout disposition". Its accepted carries go into plan revision 2.
- The new files under `dev/audit/rounds/round12/` are covered by `_coverage_excluded`
  `dev/audit/{rounds,yardstick}/**`. Their `tests/closure.py` classification (INERT or closure) is
  owed by the PR that lands them; none is on main yet.

## Update 2026-12-20 ~10:00Z: owner rulings applied (supersedes the sections above where they differ)

- Rulings: tvofi, about 09:15Z. Every card was ruled, and "Round 13 deferral is haram".
  Transcribed on the evaluation at `handoff/r12-evaluation` aab7e9c93c: 18 of 18 decided.
  17 accepted; E12-T-band_model_gap rejected (no value proposed). `gates_finders` true on
  E12-COVERAGE, E12-D12 and E12-D16 only. TRIM-COVERAGE: (b), credit the intake sweep.
  TRIM-INTAKE-ATTRIBUTION: round-12 finds. Both change 0018 and need a code-owned PR.
- Plan revision 2: `plan/r12` 6f9b63f643, `Plan review: approve 6f9b63f643` (delta review).
  - 70 groups: S 12, M 34, L 24.
  - Triage: keep 355, merge 9, decided 1 (#4611 closed as a recorded decision), defer 0.
  - C1: counters built at R12 start, read with the `<BASE>` scorer. C2: (a), policy PR.
    Coordinator cap 3. C5: contingent extra D5 seat (ADR-027).
  - `replan.py --coordinator-cap 3 --start 2026-12-21T00:00:00Z`: wall 210.73 h, critical
    path 105.29 h, closure 2026-12-29T18:44Z. At cap 2: 313.73 h.
- Approval route, relayed: the two 0018 PRs and the C2 PR are approved by the orchestrator
  under mandate 7761231887. The source is tvofi's 2026-12-20 ruling in the round-11 session
  ("You approve under the mandate"), relayed by that session (ADR-R12-024). EVALUATION.json's
  card text still reads "a code-owned PR the owner approves". **Owner confirmation owed**:
  confirm ADR-024's route, or the card text stands.
- **Revised estimate, stamp to first finder.** The three gating cards now merge before
  `<BASE>`. The path to `<BASE>` is 30.77 h, or 51.09 h if a D5 seat passes 4500 units. These
  are replan.py duration-model hours for EVAL-COVERAGE (30.77 h) and D12, D16 and the D5 seat
  (20.32 h each), not measurements. They run in parallel with the evaluation finalisation and
  its PR (3 h 16 min measured precedent), so the gating groups set the path. Add 18 min from
  baseline to first fire (round 11, measured). That gives about 31 h, or 51.5 h with the
  extra seat, plus the owner's time on any remaining confirmation.

- **Confirmed by tvofi (decision card, about 10:05Z): "Mandate approval".** The card text on `handoff/r12-evaluation` is updated to match. ADR-R12-024 stands.

## Update 2026-12-20 ~10:40Z: the three cards made non-gating (tvofi, "Yes" in this session; the round-11 session relayed "Ok")

- Evaluation `handoff/r12-evaluation` 15632f0f71: E12-COVERAGE, E12-D12 and E12-D16 stay
  accepted, now with `gates_finders` false. Until their briefs merge, the D12 and D16 ledger
  formats ride in the finder prompts via `cut_prompts.py` (`handoff/r12-finder-cut` 1ddb3cc11f).
  The prompt gives each seat `product_reads.py` generality or operation as the check to pass
  before it reports.
- Plan revision 3 is `plan/r12` 64ef375889. The only group gating the finders is the contingent
  R12-INSTR-D5-SEAT-CONTINGENT. Projection unchanged at cap 3: wall 210.73 h, critical path
  105.29 h, closure 2026-12-29T18:44Z. D11's coverage is likely to read low again (risk 8).
- **Stamp to first finder, revised: about 4.4 h plus the delta evaluation review, with all
  owner rulings now given.** The components are measured: heavy finalise reads about 35 min,
  evaluation PR 3 h 16 min (round 11's), check_scopes 2 min 23 s, cut.py 35 s, baseline to fire
  18 min. Add 20.32 h (replan.py duration model, not measured) only if a D5 seat passes 4500
  units at the baseline.

- D11 (owner "yes", about 10:55Z): round 11's shortfall was a seat cut, not a window. D11-s3 held M4+M5 alone and reached 66 of 229 rows; its box finished about 2.5 h into 13 h. The re-split branch (`handoff/r12-scopes-resplit` 8c3f66df9c) now spreads M4/M5 over three seats; check_scopes rc 0 at 533daacf8a. Plan risk 8 is mitigated by this fix; whether coverage actually rises is read at the close, not here.

- Coverage gaps (owner "yes", ~11:20Z; finders use landed harnesses within round 12): plan revision 4, `plan/r12` 68f9b39d62.
  - Harness groups, all non-gating: D15 cold-restart arm and second bundle; D2 per-layout coordinator; D6 flow/golden harnesses; D14 GitHub arm. Also a D6.md every-unit-gets-a-row carry.
  - Six catch-up finder passes, each after its harness merges. They hold neither the baseline nor the other finders, and finish before the register closes.
  - Projection at cap 3: 81 groups, wall 228.75 h, critical path 105.29 h, closure 2026-12-30T12:45Z.
  - Stamp to first finder is unchanged.
