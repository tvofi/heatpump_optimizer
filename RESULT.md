Evaluation review: approve 39df9e3498359090889f76c38d31ca8b4080880b

Second pass, 2026-12-31. This approves 39df9e3498359090889f76c38d31ca8b4080880b, the head of `eval/r13` after the first pass, not 956bd5554af310f93f3767a3b83bdee907f9b03f, which this seat was handed and on which its first verdict stays `revise`. Section 9 is the second pass; sections 1 to 8 are the first pass, unchanged, and its verdict line is kept here whole:

> Evaluation review: revise 956bd5554af310f93f3767a3b83bdee907f9b03f three cards would mislead as written (E13-FINDER-RECORDS promises closure_slip back and its null control fails when run; E13-COVERAGE-SHORT sizes seats from sums that mix catch-up rows and offers the sampling the owner ruled out on 2026-12-31; E13-OPEN-AT-BASELINE says 168 findings have no home where 161 carry a class a roster group names) and E13-ESCAPE-FIELDS omits one owner group. Every verdict, every term and the tally stand and need no re-run; the replacement texts are in section 6, so the second pass is a diff of card text.

Reviewer: review-evaluation-r13-cloud. Graded tree d04c3bef186f3f4df0bc8d4eead12773a32b869c (v12.0.0, equal to origin/main when read). `<T>`, `<W>`, `<R>` are the evaluation's `graded` values. `<produced>` is a directory this seat filled with `round_metrics.py produce` and the evaluation's `produce_closed.py list` and `mainjobs`.

Security and privacy: there is a point for the owner.

## 1. The contract

**Removes: none, and by the letter that is right.** 0018 section 3 allows a `remove` only on a measured yield of zero in two rounds, never on a NO-READ, and no tracked command measures the yield of a role, an instrument or a gate.

**The objects nearest to one: `dev/governance/roles/standing-tick.md` and `dev/governance/roles/standing-roster.md`.** `git show <T>:dev/governance/roles/standing-tick.md` opens `# The tick seat's contract (retired)`; `git log --format='%h %cs' -1 -- dev/governance/roles/standing-tick.md` gives 1b174e9b31 of 2026-11-11, which `git describe --contains --match 'v*.0.0'` places inside v10.0.0. So no seat of round 11 or 12 ran under either file. The evaluation keeps both on the general role NO-READ and does not say they are retired. Round 12's evaluation removed retired workflow scripts by card (E12-R-WORKFLOWS). Not a wrong verdict: a retired seat has no yield to measure, and the two files are named by `CLAUDE.md`, `tests/entities.py`, `tests/closures.json` and `dev/governance/config/policy_budgets.json`, so deleting them is a policy change with its own cost. Section 6 gives one sentence for each object's evidence.

**Three keeps re-run, all reproduce.**

| object | command | printed here | evaluation |
|---|---|---|---|
| `dev/governance/rules/brief-citations.md` | `python3 -I tools/audit/fold_ledger.py yield` | `classes I5: before 23 after 120 undated 0`; `12 rule(s), 8 linked; 1333 instance(s), 1320 dated` | same |
| `dev/governance/dimensions/D13.md` | `python3 -I dev/audit/rounds/round13/evaluation/dimension_bus_read.py --repo . --ref <T> --roster <R>` | row D13: 21 judged, 18 verified, 3 weakened, 13 bug, 16 removed, 1 open, 4 in no group, 3 seats, 6 steps, least 1.000 | same |
| `.claude/hooks/always-fails.sh` | `python3 -I dev/audit/rounds/round11/evaluation/instrument_cost.py --repo . --ref <T> --start v11.0.0 --end <T> --roster <R>` | 13 lines, 13 at v11.0.0, 0 commits, 0 groups, 0 hotfix groups | same |

**One card per layer, attacked for the false move 0018 section 5 names.**

- Layer 1, `escapes` (rule a report not objective), card E13-ESCAPE-FIELDS. The card's own reading takes 16 groups down to 5 escapes, which is the false move in the evaluator's hand. It survives because the card puts the count to the owner and lists every group. Two faults remain. It reads only groups of kind defect or fix: R12-OWNER-DISINFECTION-CYCLE has `source: user` and no `kind`, its brief opens "a started disinfection must finish", and it is not on the list. And it files R12-OWNER-COMBI-LAYERED under "a modelling decision", while the round-13 roster's R12-OWNER-SETUP-TESTS carries "Issue 4942: ... a combi plan can use up to twice that limit on v11.3.0", a defect of a released version in that seam. The attributions of the five (D16, D2, D9, D17, D10) hold against each brief's opening.
- Layer 2, `lead_time` (split a group), card E13-MERGE-GROUP-LINK. Crediting every group of a batch with the batch's merge time raises n by groups that share one clock, so a batch cut into more groups moves p50 without any merge being faster. The card names no control for it. Section 6 adds one: the row prints batches and groups per batch beside n.
- Layer 3, `tokens_per_change` (run work in an unledgered seat), card E13-TOKEN-LEDGER. The card's gate covers cloud seats only. The orchestrator's and the local seats' transcripts are collected by hand at the close (part 2), with nothing that refuses a close without them; with one class unledgered the term stays NO-READ however many finders publish. So the finder gate alone does not buy the read the card names.

## 2. The terms

**The six reads: every figure reproduces.**

| term | command (as the evaluation gives it) | printed here | evaluation |
|---|---|---|---|
| regret | `python3 -I tools/audit/regret_oracle.py grid --repo . --jobs 2` | `MEAN regret=0.0201 2se=0.0226 floor=0.0000 gap=0.0000 over 40 cells`; `RESULT read=regret universe=40 examined=40 value=0.0201` | 0.0201 |
| operation | `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round12/product-reads/operation.tsv --repo . --jobs 1` | `RESULT read=operation universe=1022 examined=4 moved=4 reached=2` | same |
| generality | `python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/product-reads/generality.tsv --repo . --jobs 1` | `RESULT read=generality universe=28671 examined=3 levels=3 pairs=0 reached-only=3` | same |
| product_green | `python3 -I tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 12` | `product_green 20/31 = 65% (... cancelled 185; gate checks 17 ... 17 ...)`; `restore median 4.5 h over 4 red spells ... (longest 52.9 h)` | same |
| first_pass | `flow_metrics.py --repo . --tree <T> --window <W> --roster <R> --prefix R12-`; `review_strength.py --repo . --tree <T> --window r12=<W> --roster <R>` | `first-pass yield 108/123 (0.88); merged with no bus verdict 39`; `PRs 139 verdicts 195 real 13 ... incidence 11/139 (0.08) first-pass 121/139` | same |
| lead_time | the product_green command | `lead_time production p50 57.5 h p90 93.9 h (n=28 groups; 39 production merges name no roster group; ...)` | same |

Beside them: `git rev-list --first-parent --merges --count v11.0.0..<T>` 180; `machinery_ratchet.py --measure --head <T> --window 180` production 69, machinery 93, record 18; `check_scopes.py --ref <T> --population` LEVELS 240, PAIRS 28425. A plain `round_metrics.py produce` after the stamp wrote empty run files here too, as card E13-ROUND-METRICS-CLOSED says.

One reading for the owner on `regret`: every one of the 40 cells prints `model_gap=0.0000` with "plant-model is the executed loop", so on the grid the model gap is zero by construction. The evaluation says so in card E13-T-band_model_gap; the term's `value` is right.

**The seven NO-READ: each is unreadable by its tracked enumerator at that tree. No record on a ref was missed, but two are one step from a read, and one is further than the evaluation says.**

| term | on the refs | verdict |
|---|---|---|
| tokens_per_change | no `tokens.tsv` and no usage file on any origin ref; no `cloud-telemetry` ref | truly unreadable |
| coverage | 28 seat `REPORT.json` on 29 `handoff/audit-r12-find-*` and `-catchup-*` refs; no `reports-*.json` on any ref; the reader takes only `reports-*.json` on origin/main | unreadable as defined; one record commit from a read |
| unexamined | the same reports carry `baseline_sha` (4 distinct); `git grep '"baseline_sha"' <T> -- dev/audit/rounds/round12/` prints nothing | as coverage |
| closure_slip | no `dev/audit/rounds/round12/JUDGE.json` on any ref; `REGISTER-r12.json` is on main; the plan ref `handoff/audit-r12-plan` exists | unreadable, and **landing the record now does not read it** (below) |
| escapes, unowned | `loop_ledger.py --repo . --roster-ref origin/handoff/audit-r12-roster` prints `escapes 0 by found_by {} by owned_by {}`; 16 groups of `source: user` and kind defect or fix confirmed on the roster at 4600f0adf5, plus the one in section 1 | unreadable until ruled |
| injected | same command: `bugs injected 361 of 370 (confirmed 361 ...)`; the helper's `CONFIRMED_BY` lines give 363 by the deriving script and 7 by a reviewer, `GROUPS_WITH_SEVERAL_BUGS 57 OF_THEM_ONE_CAUSE_FOR_ALL 54` | unreadable; the lead reproduces |

**The perturbation behind the closure_slip finding.** In a scratch clone (never pushed) this seat committed the 28 seat reports as `dev/audit/rounds/round12/reports-B1.json` and a `JUDGE.json` on top of `<T>`, pointed the clone's `origin/main` at it, ran `produce` and `report --round 12`:

- `coverage 1/19 dimensions at 1 (... 83 step rows on origin/main)`, with D13 1.000, D6 0.454, D14 0.402 and the rest 0.000;
- `unexamined 55/69 = 80% (... 4 baselines ...)`;
- `closure_slip unread (0 daily samples of plan pages with a forecast closure after the register in the window; a slope needs two)`.

The reader dates the register from the commit that first adds `JUDGE.json` to main. Added after the stamp, that date is after the window. So card E13-FINDER-RECORDS returns two terms for round 12, not three, and its null control ("`--round 12` stops printing `unread` for the three") fails. Round 12's closure_slip is read only if `round_metrics.py` dates the register from a commit inside the window (for example the first commit of `REGISTER-r12.json` on main), which is a change to a code-owned enumerator and the owner's to accept.

The same run shows the other mistake in that card: the intake carry it asks for in part 3 is built. `round_metrics.py` at `<T>` reads `dev/audit/rounds/round12/sweep_coverage.json` (25 steps credited, 37 not) since c670e34a02 (E12-N-COVERAGE-READ). The term's own `no_read` sentence, "the credit 0018's amendment allows for intake cells is printed by no command", is wrong for the same reason.

## 3. The 18 cards

Facts checked against the tree; a card not named below had its figures reproduced or carries none this seat could re-run cheaply (E13-GATE-RED-CAUSE's 514 of 726 and 137 of 853 need 1100 more job listings and were not re-fetched; the study's 3 of 104 and 8 of 45 are at `merge-methods-study.md` lines 70 and 75).

**Wrong or misleading.**

- E13-FINDER-RECORDS: closure_slip and part 3, as section 2. "A copy of 28 JSON reports" understates it: the reader wants `{"reports": {seat: report}, "missing": [...]}` and no `JUDGE.json` for round 12 exists on any ref, so one is assembled, not copied.
- E13-COVERAGE-SHORT: the per-seat rows (`REPORT.json` on the find and catch-up refs) do not support the seat arithmetic.
  - D6.M2: the eight regular seats examined 24294 of 25866 (0.94). One catch-up row adds 6199 of 41154, and that one row makes "30493 of 67020". Scopes at `<T>` sizes D6 at 11 seats of about 4300 units, so 67020 counts ground twice.
  - D5.M4: s4, s5, s6 reached all of theirs and s9 2216 of 2299; the shortfall is three seats: s7 482 of 4460 (one file, `tests/features.py`), s8 583 of 2567, s10 570 of 1931.
  - D14.M3 and M4: the two regular seats 32 of 37 and 34 of 49; a catch-up row of 108 makes "of 194".
  - In both D5 and D6 seats s1 to s3 left no report, which the card does not say.
  - So "1085 units per D5 seat, 14 seats" and "3388 per D6 seat, 20 seats" divide a mixed sum; seats ranged from 476 to 3842 units.
  - The recommendation's second option, "accept by card that a text dimension is sampled and rotation carries the rest", is what `dev/programme/RULINGS.md` lines 99 to 100 rule out: 2026-12-31, "All finders, in every round, should always cover the full universe of that dimension."
- E13-OPEN-AT-BASELINE: "168 appear in no group at all ... nothing in the tree says whether the plan refused them, merged them ... or lost them". Of the 168, 160 carry a `class` that a round-12 roster group names in `class` or `classes`, 145 of those a class a round-13 group names too (R12-CLASS-CLOSE-PRODUCT, R12-CLASS-CLOSE-GOV, the R12-TEXT groups), and 1 has its issue in a group. The 5 high ones are of classes P1, P2, P9 and N-solve-recompute, each owned by a group. Seven have no link of any kind (6 classed bug: 2 medium, 4 low). The counts 552, 339, 168 and 51 reproduce. A class in a group is not proof the finding is fixed, so the card's question stands for the planner, at 7 unlinked and 161 to confirm, not 168 lost.
- E13-D16-LEDGER and E13-D12-LEDGER: the recommendation's reason, "a ledger asked for after the seats have run is not written, which is what round 12 shows", is not what round 12 shows. D16 and D12 ran no seat in round 12 (the cards' own first paragraphs say so for D16). Round 12's record is the owner's ruling on E12-D12 and E12-D16: non-gating "with the D12 and D16 ledger formats carried in the finder prompts until the briefs merge", then a trimmed scope in which neither dimension ran.
- E13-BUNDLE: "the private route the dimension brief names": `D15.md` names none. The route is the ruling of 2026-12-30 (`RULINGS.md` lines 651 to 653): "Keep D15 local / Both D15 finders run as Claude seats". The card keeps the bundle off origin, which is right. Its closing alternative, "If the bundle cannot leave your network", is already answered by that ruling: it does not leave.
- E13-ESCAPE-FIELDS: R12-OWNER-DISINFECTION-CYCLE missing; R12-OWNER-COMBI-LAYERED as section 1.

**Honest as written:** E13-PRODUCT-GREEN (cost named and not measured, said so), E13-CAUSE-PER-BUG, E13-HELD-OUT-CHECKS, E13-CARD-AFTER (17 `PARALLEL` lines and 9 gaps reproduce at `check_scopes.py --ref <T> --round 12`), E13-ROUND-METRICS-CLOSED, E13-RULE-LINK, E13-ROLE-CLAUSES, E13-GATE-RED-CAUSE (figures not re-fetched), E13-T-band_model_gap. On the last: its null control cannot fail, since the grid's gap is zero by construction; the card says the value binds only on install-days, so the owner is told. The owner rejected the same value on 2026-12-20 because none was proposed; this card proposes one, which is the difference.

**Cards that say the same, or belong to a group on round 13's roster** (`wave-r13-groups.json` at 49df82287f, 60 groups, the same 60 names as at 990dbb832f).

| card | group or sibling card |
|---|---|
| E13-ESCAPE-FIELDS, E13-CAUSE-PER-BUG | R12-OWNER-BUG-CAUSE: its brief already owes `found_by`, `owned_by`, `caused_by` per bug and escape, a reviewer's confirmation, and `--require-recorded`; both cards change `loop_ledger.py`. One group, two parts. Its fix review is blocked on the same fault E13-CAUSE-PER-BUG reports |
| E13-COVERAGE-SHORT | R13-POLICY-full-universe (in progress, "before the baseline") |
| E13-OPEN-AT-BASELINE | R13-ARCHITECT-PLAN ("triage the verified findings together with ... the residue"), with R13-INTAKE-R12-RESIDUE, R12-CLASS-CLOSE-PRODUCT and R12-CLASS-CLOSE-GOV |
| E13-PRODUCT-GREEN | R13-GATE-one-door ("one way into main") with R13-GATE-test-box; R13-OWNER-CI-TIME pays the run it adds |
| E13-GATE-RED-CAUSE | R13-GATE-one-door: both change `tools/ci/gate.py` |
| E13-CARD-AFTER | R13-ROSTER-derived-done ("done is read from main, never typed"): the same fault, a group typed done with its effect absent |
| E13-D12-LEDGER (the pairs) | R12-OWNER-SETUP-TESTS: "the smallest set of whole houses covering every level and pair", built on `product_reads.py generality` |
| E13-ROUND-METRICS-CLOSED, E13-MERGE-GROUP-LINK | each other: two S changes to `round_metrics.py`; one group. No roster group |
| E13-FINDER-RECORDS | no group builds it; R13-CLOSEOUT-CLEANUP is the nearest and does not name it |
| E13-HELD-OUT-CHECKS, E13-TOKEN-LEDGER, E13-RULE-LINK, E13-ROLE-CLAUSES, E13-BUNDLE, E13-D16-LEDGER, E13-T-band_model_gap | none |

The roster briefs "F1" to "F10" cite a list this seat could not find on main or on any probe, plan, eval or roster ref, so the gate groups were matched on their one-line briefs and `files`.

## 4. Finder-gating

No card needs to hold all finders. Each of the five is one dimension's input or one paragraph of a dispatch prompt.

| card | lost if the finders start first | smallest step that lets them start |
|---|---|---|
| E13-BUNDLE | D15 only: its seats read nothing again (9 steps at 0 of 1, three seats in round 12) and regret keeps no install-day half. No other dimension loses anything | The owner puts one export on the computer where D15's local seats run. Holds D15's dispatch only. Nothing goes to origin |
| E13-D16-LEDGER | D16 only: `operation` stays at 4 of 1022. Rows cannot be written afterwards without re-running each cell, because the reader counts a row only on the seat's own run | The ledger format and the read command as one paragraph of D16's dispatch prompt, which is the form the owner ruled non-gating for E12-D16. The brief change builds beside |
| E13-D12-LEDGER | D12 only: `generality` stays at 3 of 28671, for the same reason | The same paragraph in D12's prompt, levels only. The pairs wait for R12-OWNER-SETUP-TESTS |
| E13-COVERAGE-SHORT | Seats stop short again without measuring against the whole dimension | Nothing of its own. The ruling of 2026-12-31 and R13-POLICY-full-universe, already due before the baseline, are the step. The seat counts are not needed to start |
| E13-TOKEN-LEDGER | The cloud finders' usage rows, for good: a container is gone when its seat ends. Round 13's `tokens_per_change` is then NO-READ whatever is collected later | One line in the dispatch prompt: run `token_ledger.py publish-cloud` at exit. Before that, one probe seat shows a row landing on `cloud-telemetry`, because no seat has ever published one. No refusal of a handoff: a failed publish must not cost a finder's report |

**One question the ruling opens for D5 and D6, which this seat does not decide.** Scopes at `<T>` hands D5 ten slices and D6 eleven, about 4300 units each; the fullest seat of round 12 examined 3842. If "the full universe" is per finder, one D6 seat is handed about 47000 units. Whether each finder walks the whole dimension, or the finders of a dimension together do, is what R13-POLICY-full-universe has to say in words before D5 and D6 are sized.

## 5. The form

`python3 -I tools/audit/check_scopes.py --repo . --ref 956bd5554af310f93f3767a3b83bdee907f9b03f --round 13` prints `FAIL start evaluation round=13: 20 gap(s), 0 card(s) beside the finders`: one line for the reviewer's name, one for the review, 18 for the cards' decisions. No line names a term, an object, a verdict, a builder or an unset owner value, as the evaluation's `check` block says. The only other tracked readers of an `EVALUATION.json` are `check_scopes.py` and `dev/audit/harnesses/r11_owner_criteria.py`. `check_scopes.py` reads `gates_finders`, `decision`, `ruling`, `merged`, `object` and `paths`; it reads none of `finder_critical`, `objective_rank`, `for_the_owner` or `recommendation`, so the evaluator's gating proposals bind nothing until the owner's `gates_finders`.

Two things the check will ask later. E13-T-band_model_gap has `object` and no `paths`, which passes. The three helper scripts under `dev/audit/rounds/round13/evaluation/` are classified in no closure and not `INERT`; the evaluation says so in `not_followed`, and whoever lands them owes it.

## 6. Replacement texts

For the three misleading cards and the missing group (the reason for `revise`):

1. `cards.E13-FINDER-RECORDS.for_the_owner`, first sentence: replace "three of the objective's terms unreadable for one reason" by "three of the objective's terms unreadable: two for one reason, the third for a second". Append: "Landing the records now reads coverage and unexamined for round 12 (a scratch run by the reviewer: unexamined 55 of 69, coverage whole in 1 of 19 dimensions). It does not read closure slip: the reader dates the register from the commit that adds the judge record to main, and a commit made after the stamp is outside the window."
2. `cards.E13-FINDER-RECORDS.proposal`: in (1) replace "the 28 seat reports as dev/audit/rounds/round12/reports-*.json (each carries baseline_sha and its coverage rows) and one JUDGE.json (its first commit opens the register that closure_slip dates from)" by "the 28 seat reports gathered into dev/audit/rounds/round12/reports-*.json in the reader's shape (`reports` by seat, `missing`), and one JUDGE.json assembled from the judge branches". Replace (3) whole by "(3) For round 12's closure_slip, round_metrics.py dates the register from the first commit of dev/audit/rounds/round12/plan/REGISTER-r12.json on main where no JUDGE.json was added inside the window; or the term stays NO-READ for round 12 and is read from round 13 on, which part 2 secures."
3. `cards.E13-FINDER-RECORDS.null_control`: replace "stops printing `unread` for the three" by "stops printing `unread` for coverage and unexamined, and for closure_slip only with part 3".
4. `cards.E13-FINDER-RECORDS.cost`: replace "a copy of 28 JSON reports and the judge records" by "28 reports gathered into the reader's shape and one judge record assembled"; replace the last sentence by "Part 3 is an S change to a code-owned enumerator."
5. `cards.E13-FINDER-RECORDS.recommendation`: replace "it returns three terms" by "it returns two terms"; replace the last sentence by "Part 3 is yours to decide: without it round 12's closure slip is never read."
6. `terms.coverage.no_read`: delete ", and the credit 0018's amendment allows for intake cells is printed by no command".
7. `cards.E13-COVERAGE-SHORT.for_the_owner`: replace the first sentence by "Four of the six dimensions that ran seats in round 12 stopped short. In D5's comment-and-docs step three seats of seven account for the gap (482 of 4460, 583 of 2567 and 570 of 1931 units; the other four reached 5958 of 6041). In D6's claim step the eight regular seats examined 24294 of 25866 and a catch-up seat 6199 of 41154. In both, seats s1 to s3 left no report. D11's inventory step reached 242 of 330 and no seat reported its first step. D14's two census steps reached 66 of 86 in the regular seats and 41 and 12 of 108 in the catch-up."
8. `cards.E13-COVERAGE-SHORT.proposal`: replace whole by "Under your ruling of 2026-12-31 every finder covers the full universe of its dimension; roster group R13-POLICY-full-universe writes it into the finder contract and the dispatch before the baseline. This card adds three things to that group: a step no seat reports (D11.M1) is assigned by name; D14's API-read census goes to a seat allowed that read; and a seat's coverage row states the dimension's enumerator as its universe, so a short seat prints short. How many seats D5 and D6 need follows from what that group decides the full universe is per finder; round 12's seats examined between 476 and 3842 units each."
9. `cards.E13-COVERAGE-SHORT.term`: replace "D5.M4 0.51 -> 1, D6.M2 0.455 -> 1" by "D5.M4 0.51 -> 1, D6.M2 0.455 -> 1 (0.94 in the regular seats)".
10. `cards.E13-COVERAGE-SHORT.cost`: replace whole by "Finder tokens for D5 and D6, not yet sized: it depends on R13-POLICY-full-universe. The three additions cost a paragraph."
11. `cards.E13-COVERAGE-SHORT.recommendation`: replace whole by "Accept the three additions into R13-POLICY-full-universe. Sampling is not offered: your ruling of 2026-12-31 excludes it."
12. `cards.E13-OPEN-AT-BASELINE.for_the_owner`: replace "and 168 appear in no group at all (132 low, 31 medium, 5 high; 51 classed as bugs)" by "and 168 are in no group's list of findings (132 low, 31 medium, 5 high; 51 classed as bugs)"; replace the last sentence by "Of the 168, 160 carry a class that a roster group owns (145 of them a group of round 13's roster, the class-close and text groups) and 1 an issue a group owns; 7 have no link at all. A class in a group does not show that this finding was fixed, so the 161 are to confirm and the 7 to place."
13. `cards.E13-OPEN-AT-BASELINE.recommendation`: replace "for the 5 high and the 51 bug-classed ids at least" by "for the 7 with no link and the 5 high at least; route it to R13-ARCHITECT-PLAN".
14. `cards.E13-ESCAPE-FIELDS.proposal`: after "R12-SEAM-actuation-feedback-P2 (a part of an audit seam marked `source: user`)" add ", R12-OWNER-DISINFECTION-CYCLE (`source: user`, no kind: a started disinfection that did not finish), and for R12-OWNER-COMBI-LAYERED note issue 4942, a combi plan over its power limit on v11.3.0". Replace "each of the 16 groups" by "each of the 17 groups" there and "16 one-line items" by "17 one-line items" in `cost`.

Small errors, to apply in the same pass:

15. `cards.E13-D16-LEDGER.recommendation`: replace whole by "Accept. Put the ledger format into D16's dispatch prompt before D16 is dispatched, as you ruled for E12-D16; the brief change builds beside. Round 12 does not test this: D16 ran no seat."
16. `cards.E13-D12-LEDGER.recommendation`: replace whole by "Accept, in the same form as the operation ledger: the format in D12's dispatch prompt, levels only; the pairs go to R12-OWNER-SETUP-TESTS."
17. `cards.E13-BUNDLE.proposal`: replace "hand it to the orchestrator by the private route the dimension brief names" by "place it on the computer where D15's seats run (your ruling of 2026-12-30: D15 stays local)". In `recommendation` delete the last sentence.
18. `cards.E13-TOKEN-LEDGER.proposal` (1): replace "and a seat's handoff is refused without its row" by "after one probe seat has shown a row landing on the `cloud-telemetry` branch; a failed publish is reported and never costs the seat's handoff". In `recommendation` replace "make the publish line gate a seat's handoff" by "put the publish line into every dispatch prompt".
19. `cards.E13-MERGE-GROUP-LINK.null_control`: append " The row prints batches and groups per batch beside n, so cutting a batch into more groups shows."
20. `cards.E13-CAUSE-PER-BUG.recommendation` and `cards.E13-ESCAPE-FIELDS.recommendation`: append " Same group as card E13-ESCAPE-FIELDS: R12-OWNER-BUG-CAUSE." and " Same group as card E13-CAUSE-PER-BUG: R12-OWNER-BUG-CAUSE." respectively.
21. `objects["dev/governance/roles/standing-tick.md"].evidence` and `objects["dev/governance/roles/standing-roster.md"].evidence`: append " Retired at 1b174e9b31 (2026-11-11, inside v10.0.0): no seat ran under it in round 11 or 12; kept because a retired seat has no measured yield and four tracked files name it."
22. `finder_critical` on E13-BUNDLE, E13-D16-LEDGER, E13-D12-LEDGER: replace "yes" by "yes: its own dimension only". On E13-COVERAGE-SHORT replace "yes" by "no: R13-POLICY-full-universe is the gate". On E13-TOKEN-LEDGER replace "yes" by "yes: one prompt line, no hold".

## 7. The 18 cards

| id | what changes, in plain words | cost | recommendation | gating |
|---|---|---|---|---|
| E13-FINDER-RECORDS | Round 12's finder reports and judge record are put on main where the readers look, and a round is no longer stamped without them | One record pull request; one line of policy; a small reader change if round 12's closure slip is wanted | Yes, but it returns two terms, not three; decide the reader change separately | No |
| E13-ESCAPE-FIELDS | You say, for 17 owner and outside groups, which were defects of a released version, who found each and which dimension should have | Your ruling on 17 lines; one roster edit; a small tool change | Yes, with the disinfection group added; same group as E13-CAUSE-PER-BUG | No |
| E13-PRODUCT-GREEN | A production change reaches main only after a full test run on its merged result is green | One full run per production merge or batch; runner time not measured | Yes, but as part of R13-GATE-one-door, not a second mechanism | No |
| E13-BUNDLE | You give D15's seats one diagnostics export from your install, kept on your computer | Minutes of yours per round | Yes; without it do not dispatch D15 | D15 only |
| E13-D16-LEDGER | D16's seats write down, cell by cell, which actuator writes they checked, in the form the reader counts | A paragraph in D16's prompt; the seats' time | Yes, as a prompt paragraph, not a brief merge | D16 only, minutes |
| E13-D12-LEDGER | D12's seats write down which of the 240 install settings they checked | A paragraph in D12's prompt; the seats' time | Yes, levels only; pairs to R12-OWNER-SETUP-TESTS | D12 only, minutes |
| E13-CAUSE-PER-BUG | A cause named by a script is marked as derived; a root-cause seat judges the 16 bugs said to come from round 12's own merges | One seat over 16 bugs; a small tool change | Yes, inside R12-OWNER-BUG-CAUSE | No |
| E13-OPEN-AT-BASELINE | The planner says where each judged finding that sits in no group's list went, and the finders are told which findings are known and open | One planner pass; a line in the finders' prompt | Yes, but for 7 unplaced and 161 to confirm, not 168 lost; to R13-ARCHITECT-PLAN | No; the prompt line costs nothing |
| E13-COVERAGE-SHORT | Seats that stop short say so against the whole dimension; an unassigned step and D14's census get a named seat | A paragraph; seat numbers for D5 and D6 not yet sized | Yes, but not as written: no 14 and 20 seats, no sampling; fold into R13-POLICY-full-universe | No gate of its own |
| E13-HELD-OUT-CHECKS | A separate seat hides ten known defects, five for finders and five for reviewers, and counts how many are caught | One seat and a short private list | Yes | No |
| E13-CARD-AFTER | A group built for one of these cards closes only when the card's own figure has moved, with the merge commit written on the card | A line per handoff; one field per card | Yes; same fault as R13-ROSTER-derived-done | No |
| E13-TOKEN-LEDGER | Every cloud seat publishes its own token usage when it ends, and the orchestrator collects the rest at the close | One command per seat; a small script change | Yes, but as a prompt line proven by one probe seat, with no refusal of a handoff | A prompt line, no hold |
| E13-GATE-RED-CAUSE | The gate says in one machine-read line why it is red, and waiting is no longer shown as failure | A small change to the gate script | Yes, inside R13-GATE-one-door | No |
| E13-ROUND-METRICS-CLOSED | The round's figures can be produced again after the round is stamped | A small tool change | Yes; one group with E13-MERGE-GROUP-LINK | No |
| E13-T-band_model_gap | The last unset owner value is set to 0.2 | Your ruling; a one-line edit | Yes; it decides nothing until an install-day is read | No |
| E13-MERGE-GROUP-LINK | A batch names every group it lands, so lead time counts them | A small tool change | Yes, with the groups-per-batch figure printed beside it | No |
| E13-RULE-LINK | Four rules get a bug class or are marked as having none; rule yield is printed per round | A small tool change; four one-word rulings | Yes | No |
| E13-ROLE-CLAUSES | Review blocks name the contract clause they enforce, for more roles than fix-review | A small change to the verdict map | Defer, as the evaluator recommends | No |

## 8. Not done

- E13-GATE-RED-CAUSE's run counts were not re-fetched (about 1100 job listings); the 31 concluded and 185 cancelled pushes to main were.
- "No push to main succeeded after the cut" in E13-PRODUCT-GREEN was not checked against the study.
- The 208 NO-READ keeps were sampled by the three in section 1 and the retired pair, not read one by one; the tally's 208 is the evaluator's classification and no string count gives it.
- No full suite, no mutation run, no transcript, no DX0 record.
- This seat published no token row: its instructions did not ask for one, and it would have created a branch on origin.

## 9. Second pass: 39df9e3498 against section 6

The evaluator answered the `revise` in two commits on `eval/r13`: 4ab781b4f5 and 39df9e3498. Read here as a diff of 956bd5554a against 39df9e3498.

- `git diff --name-only 956bd5554a 39df9e3498` prints one file, `dev/audit/yardstick/round13/EVALUATION.json`, 32 lines each way.
- Parsed and compared key by key, 32 values differ and none is added or removed: 29 card fields over ten cards (E13-FINDER-RECORDS 5, E13-COVERAGE-SHORT 6, E13-ESCAPE-FIELDS 4, E13-BUNDLE 3, E13-TOKEN-LEDGER 3, E13-OPEN-AT-BASELINE 2, E13-D16-LEDGER 2, E13-D12-LEDGER 2, E13-CAUSE-PER-BUG 1, E13-MERGE-GROUP-LINK 1), the `evidence` of the two retired role files, and `terms.coverage.no_read`. No verdict, term value, tally, `graded` value or object score moved.
- Each of the 22 texts of section 6 is in place as written. One change goes past them and is right: E13-ESCAPE-FIELDS `for_the_owner` now reads "17 owner and outside groups of kind defect or fix, or of no kind", which text 14 implied and did not spell; 39df9e3498 is that commit.
- `python3 -I tools/audit/check_scopes.py --repo . --ref 39df9e3498359090889f76c38d31ca8b4080880b --round 13` prints the same `FAIL start evaluation round=13: 20 gap(s), 0 card(s) beside the finders`: the reviewer's name, the review, and 18 owner decisions. Those are filled by this verdict and by the owner, not by the evaluator.

The three cards that would have misled no longer do, and the missing group is on the list. Section 7's table already describes the cards as they now read. What section 8 lists as not done is still not done. The point for the owner on security and privacy stands as in the first pass.

Still open and not the evaluator's to settle: whether "the full universe" is per finder or per dimension's finders together (section 4), and whether round 12's closure slip is worth the reader change (E13-FINDER-RECORDS part 3).
