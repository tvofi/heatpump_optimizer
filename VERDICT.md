Plan review: revise e7c7330a4d6566b30fb002a07dc2351c901277d1

Read against origin/main at c2f41ca8ac on 2026-12-23, 02:00-03:20Z. "Roster" is `r11/wave-r12-groups.json` at the plan SHA; it holds 113 groups (102 open, 11 done), not 107. Group names drop the `R12-` prefix. What round 1 passed and the diff did not touch was not reviewed again.

The previous verdict's seven blocking items are answered. Two new items block. The first is the question this review was asked about finding text: most round-12 findings cannot be read from origin. Both are record edits; neither changes a group, an edge, a number or a date. This is at least the second `revise`, so by `plan-review.md` the plan goes to the owner with these open points.

## The seven items of 56aaa3b951

1. **Delivery state: there.** Six groups marked done, 45 groups given a ref or number, the carry rule stated, chain, closure and `coordinator.py` order restated with SEAM-cycle on its built head (PLAN.md:1885-1955, 2050-2068). Gap: the approved design of NZONE-PHYSICS is missing from its `resume` (blocking item 2), and SEAM-solver-objective's `resume` names no ref.
2. **MOVE-M3: there.** Seven patches pushed, 9 to 3, files listed, P2 planned, D7-s3-02 and D7-s3-03 claim no dS, ADR-R12-042 rewritten.
3. **MOVE-M1: there.** dS 0 in `PLAN.json`, `PLAN.md` and ADR-R12-040.
4. **The floor: there.** +17.66 against +22.7, with three options for tvofi (PLAN.md:37-56).
5. **Class-close and text edges: there.** Every edge asked for is in the roster except GOV-supply-chain to CLASS-CLOSE-GOV, replaced with a reason: its I3 and I5 members moved to GOV-ci-hazards, which CLASS-CLOSE-GOV waits on. P8 and N-duplicated-rule moved to CLASS-CLOSE-GOV. A recheck of all members found no other missing edge.
6. **N-untracked-task: there.** INSTR-UNTRACKED-TASK, ADR-R12-045, and the edge into SEAM-cycle-lifecycle.
7. **Objective terms: there.** Six directions, each with a basis; seven `undecided`, each naming the builder card in round 11's `OBJECTIVE.json`.

## The ten points

1. **Triage recount: pass.** 886 distinct ids: 702 intake, 161 round-12, 23 D5. 883 sit in exactly one group; D11-k2-4, D5-s3-04 and D5-s3-06 are disposed with a reason. Revision 13 adds no id, and no brief or architect note is empty.
2. **Groupings: pass.** Only the changed ones were attacked. MOVE-M3 now lists the files its copies are in. INSTR-UNTRACKED-TASK is one instrument at one seam. The new follow-on groups hold carries of a built parent. The critical chain is SEAM-kernel-time > SEAM-store > NZONE-SCHEMA > NZONE-PHYSICS > NZONE-SOLVER > NZONE-CYCLE-SURFACE > NZONE-CARD-DOCS > TEXT-comments-production > CLASS-CLOSE-GOV; only its text link is new.
3. **Predicted dS: pass.**
   - All seven prototypes were re-measured with `prototypes/measure.py` on 3b7bae2f98, 7aaeca63f4 and c2f41ca8ac, with the same result each time: P1, P2, P3 and P5 +1.357 each, P4 +2.8741, P6 +0.1699, P7 +0.0406, together +12.0176. Null control 0, every reading admissible, no rises.
   - SEAM-cycle: 72719b2e17 against its merge base 241d4b36b1 reads +5.6355 (`shared_inplace_writes` 1 to 0, `private_cross_module` 7 to 6).
   - The sum is +17.65; the plan's +17.66 adds rounded parts. Main reads dS 0 against the fork so far.
   - No patch renames, splits or deletes behaviour to move a count: each gives an existing repeated expression one owner. The weakest are half of P4 (a one-line wrapper used twice) and P5, whose count moves only when `floor_weighted_room` and the `q_internal` move land together.
4. **Target conditions: recorded miss, not `revise`.** The shortfall and the options are stated with correct numbers; option 2's +4.39 reproduces (2.81 and 1.58). `holdouts/fork.json` is committed and matches a fresh fork reading.
5. **Time and objective: pass.**
   - `plan_audit.py objective-check` on a scratch commit over c2f41ca8ac: `OBJECTIVE PASS`, critical path 291.34 h, closure 2027-01-04T15:15Z, floor cost 0.0 h.
   - `replan.py` at cap 3: closure 2027-01-04T05:19Z, critical path 291.34 h, 70 batches, the stated chain.
   - Ranks: MOVE-M3, SEAM-cycle and SEAM-cycle-lifecycle hold at rank 1. Keyed effects: D7-s2-07 is live on main (`coordinator.py:6517`). The N-untracked-task class is live: `coordinator.py:6505-6516` lets tasks "run on regardless" after 5 s, and `boost.py:1049`, `fault_log.py:273` and `early_cutoff.py:345` spawn outside the registry. D7-s3-03 could not be attacked from its own evidence, because that is not on origin (blocking item 1).
6. **ADRs: pass.** ADR-R12-045 and 046 are new; each has context, alternatives, consequences and scenarios. The amended ones agree with the restated numbers.
7. **Owner rulings: kept.** Spread stays unmet and recorded, and no weight file is edited; MOVE-M4 is its own group; N-record-before-send is in INSTR-CLASS-BARRIERS; MOVE-M5 is in round 12; the seven NZONE groups, Process Flow PR 3 and EVAL-REGRET-INSTALLS are open with no freeze.
8. **Delivery truth: two entries would misdispatch (blocking item 2); the rest is accurate or moved after the plan.**
   - Merged: all 11 done groups are merged, and no other group is.
   - Pull requests opened since the plan: SEAM-plant-shape #4852, SEAM-entry-config #4853, SEAM-actuation-release #4854, SEAM-inputs-freshness #4855, HARN-D6-M2 #4856, SEAM-modes #4857.
   - Handoff and no pull request (24): SEAM-cycle, SEAM-services-repairs, SEAM-structure-counters, SEAM-test-barriers; GOV-merge-integrity, record-contracts, policy-dedup, supply-chain, identity-exemption; ARCHSCORE-COUNTERS; EVAL-D12, D16, ROUND-METRICS, CLOUD-TRANSCRIPTS, REGRET-INSTALLS, R-WORKFLOWS, DX0-READ; OBJECTIVE-THRESHOLDS; HARN-D15-INPUTS, D2-M5, D14-GH; D6-UNIT-ROWS; CLASS-R11-RESIDUE; TRIAGE-FRICTION.
   - Approved design, no build: NZONE-PHYSICS (b41ce49608), SEAM-plant-laws (781b4e5dc1), and SEAM-solver-objective (a89032dab0), which the plan says is building.
   - Effect: with SEAM-plant-laws in progress, SEAM-plant-shape in review and FINDERS-LATE behind its two harness groups, `replan.py` gives the same chain and the same closure.
9. **Edges: pass, with notes.**
   - 207 edges, no cycle, no unknown name; the three file-only edges named before are gone.
   - INSTR-UNTRACKED-TASK to SEAM-cycle-lifecycle holds: the fix should not write the count it is judged by. It is not on the critical chain. Without it the closure is the same, but the lifecycle fix, which carries the round's one critical round-12 finding, starts at 12-24T15:13Z instead of 12-25T12:04Z, 21 h sooner.
   - Shared file only, on the reasons found: SEAM-services-repairs and SEAM-config-validation to MOVE-M3, and MOVE-M3 to MOVE-M4 (ADRS.md:891-892 gives the `config_flow.py` order); SEAM-inputs-freshness, SEAM-cycle and SEAM-solver-publish to NZONE-CYCLE-SURFACE (ADRS.md:785 gives the `coordinator.py` order). The hot-file lock already orders these.
   - Missing: INSTR-CLASS-BARRIERS to SEAM-actuation-lifecycle, which holds an N-restore-race member from intake.
   - Could start today, unbuilt: SEAM-climate-state, SEAM-card-visual-F, SEAM-learners-sysid-F, SEAM-test-gates-F, GOV-scan-coverage, GOV-selftest-seat, GOV-selftest-policy, GOV-ci-hazards, EVAL-COVERAGE, EVAL-COVERAGE-READ, EVAL-RULE-YIELD, INSTR-D5-SEAT-CONTINGENT, FINDERS-LATE, SEAM-plant-laws (design approved) and GOV-metrics (design). The first four and GOV-ci-hazards also need blocking item 1. Designers can start on SEAM-cycle-lifecycle, MOVE-M1, M2, M4 and M5. The built groups of point 8 can go to refresh and review, except SEAM-cycle, which waits on #4839.
10. **Convergence: pass, with a note.** The four owed classes and N-untracked-task have a barrier that lands before every group holding a new instance. N-unreleased-hold and N-unbounded-retention have a recorded decision against one. The rest is in the notes.

**Late seats.** The entry rule and the waiting round end are both there (ADR-R12-046): P3-REPLAN places every accepted finding, all six TEXT groups and both closure groups wait on it, and CLASS-CLOSE-GOV ends the critical chain. The roster carries those edges.

## Blocking items

1. **A cloud fixer cannot read the findings it is told to fix.** The register entry of a round-12 id holds only the id, severity, dimension, class and verdict; the triage row adds a routing reason; the briefs say "round-12 register, cited by id". All 886 branch heads on origin were searched for a round-12 finding record. Of the 184 round-12 ids that carry a class in `REGISTER-r12.json`, nine have one: D14-s1-01 to 04 and D14-s2-01 to 04 (`handoff/audit-r12-find-d14-s1`, `-s2`) and D14-s3-03 (`handoff/audit-r12-find-d14-s3`). The other 175 do not; 173 of them are routed, to 33 groups: 1 critical, 26 high, 78 medium, 68 low. `PLAN.md` or a roster note describes a few in one line, without evidence or harness.

   It also misleads: 87 of the 173 share their id with a round-11 finding file on main. D7-s3-03 in this plan is the option ranges; `dev/audit/rounds/round11/D7/s3/findings/D7-s3-03.json` is about the plan step covering now.

   **Clears it:** push the judged round-12 register with each finding's claim, mechanism, evidence, harness, metric and perturbation to a ref on origin, harness files included, less anything that belongs to the security-and-privacy dimension. Name that ref, SHA and path in the brief of each group below, and state there that the ids are round 12's, not round 11's. The nine D14 ids need only their ref and SHA.

   The ids (`*` also names a different, round-11 finding on main):

   - EVAL-REGRET-INSTALLS-F: D0-s3-04
   - GOV-ci-hazards: D10-s1-05*, D10-s3-01*
   - INSTR-CLASS-BARRIERS: D1-s1-77, D16-s1-05*, D17-s1-06
   - MOVE-M1-INPUT-BOUNDARY: D1-s2-10, D1-s2-79, D1-s3-05*, D1-s3-08, D1-s3-77, D1-s3-83, D1-s3-84, D7-s3-05*
   - MOVE-M2-SOLVE-PIPELINE: D16-s2-01*, D3-s1-02*, D9-s2-01*
   - MOVE-M3-DUPLICATION: D7-s1-07, D7-s3-02*, D7-s3-03*
   - MOVE-M4-OPTIONS-SCHEMA: D17-s1-05*, D4-s2-01*, D4-s2-05
   - OWNER-PROCESS-FLOW-OVERHAUL: D4-s1-01*, D4-s1-02*, D4-s3-03*
   - SEAM-actuation-release: D1-s2-08, D1-s3-73, D1-s3-78, D16-s3-03*, D16-s3-04*, D16-s3-05
   - SEAM-actuation-step: D1-s2-75, D1-s3-09, D1-s3-80, D12-s3-03*, D16-s1-02*, D16-s1-03*, D16-s1-04*
   - SEAM-card-visual-F: D4-s1-03*, D4-s1-04*, D4-s2-07, D4-s3-04*
   - SEAM-climate-state: D10-s1-07, D17-s3-04, D8-s1-02*, D8-s1-03*, D8-s1-04, D8-s1-05, D8-s1-06, D8-s2-01*
   - SEAM-config-validation: D10-s1-03*, D12-s3-05, D17-s1-04*, D17-s2-02*, D4-s2-02*, D4-s2-04
   - SEAM-cycle: D1-s1-01*, D1-s1-02*, D7-s2-07
   - SEAM-cycle-lifecycle: D1-s1-03*, D1-s1-04, D1-s1-05, D1-s1-06, D1-s1-71, D1-s1-73, D1-s1-74, D1-s3-04*, D1-s3-71, D1-s3-76, D9-s2-02, D9-s2-03
   - SEAM-entry-config: D10-s1-01*, D10-s1-02*, D10-s1-04*, D12-s2-02, D17-s3-01*
   - SEAM-inputs-freshness: D1-s2-03*, D1-s2-04*, D1-s2-11, D1-s2-77, D1-s2-78
   - SEAM-learners-admission-F: D14-s3-11, D17-s1-02*, D2-s2-02*, D2-s3-03*, D2-s3-04*, D7-s2-02*, D7-s2-03*, D7-s2-04, D7-s2-05
   - SEAM-learners-sysid-F: D2-s3-05*, D3-s1-03, D7-s2-01*
   - SEAM-money-scenario-hybrid-F: D1-s3-75, D12-s1-03, D17-s2-01*, D7-s3-06*
   - SEAM-money-tariff-F: D1-s3-06*, D1-s3-74, D17-s1-01*
   - SEAM-plant-shape-F: D17-s1-03*, D2-s1-02*, D2-s1-03, D2-s1-04, D2-s2-03*, D2-s2-04
   - SEAM-services-repairs: D1-s3-79, D10-s2-02*, D17-s3-02*, D17-s3-03*, D17-s3-05
   - SEAM-solver-dhw-legs: D12-s3-04, D2-s2-05, D9-s1-01*, D9-s1-02*
   - SEAM-solver-objective: D0-s1-02, D0-s1-03, D0-s3-02*, D2-s3-06*, D7-s2-06
   - SEAM-store: D1-s2-71, D1-s2-72, D1-s2-73, D1-s2-74, D5-s3-09, D7-s3-04*
   - SEAM-structure-counters: D10-s3-02*, D7-s1-01*, D7-s1-02*, D7-s1-03*, D7-s1-04*, D7-s1-05*, D7-s1-06*
   - SEAM-test-barriers: D3-s1-01*, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05, D9-s3-03
   - SEAM-test-gates-F: D3-s1-04, D3-s2-01*, D3-s3-01, D9-s3-02*, D9-s3-04, D9-s3-05, D9-s3-06, D9-s3-07, D9-s3-08
   - TEXT-comments-production: D14-s1-05, D5-s2-02*, D5-s2-06*, D5-s2-07*, D5-s2-08*, D5-s2-10*, D5-s2-11*, D5-s2-12, D5-s3-03*, D5-s3-05, D5-s3-07, D5-s3-10
   - TEXT-docs-mechanics: D5-s1-01*, D5-s1-02*, D5-s1-05, D5-s1-06, D5-s1-08
   - TEXT-docs-setup: D5-s1-03*, D5-s1-04*, D5-s1-07
   - TEXT-product-strings: D10-s2-01*, D4-s2-03, D4-s2-06, D5-s2-04*

   Disposed, also without text: D5-s3-04, D5-s3-06. Tags and `refs/pull` were searched by name only.
2. **Two `resume` entries would misdispatch.**
   - FINDERS-LATE has no `after` edge, but its `next_step` reads "dispatch at the merge of R12-HARN-D6-M2 and R12-D6-UNIT-ROWS", the text of CATCHUP-D6-M2. Neither is merged. Followed, it holds all 20 seats. The stage is `not-started`, while D6 s4 to s11 and D11 s2 and s3 already have `handoff/audit-r12-find-*` refs (03:20Z). **Clears it:** set the stage to in-progress, list the seat refs, and make `next_step` the remaining seats, then verify and judge.
   - NZONE-PHYSICS, on the critical chain, has stage `not-started` and `next_step` "umbrella designer.md in Wave 1, then design review". Its design is approved: `design/r12-nzone-physics-r2` b41ce49608, verdict `design-verdict/r12-nzone-physics-r2`. **Clears it:** name that ref and SHA, and make `next_step` the fixer when its `after` groups have merged.

## Non-blocking notes

- **MOVE-M3 brief.** With all seven patches applied, `tests/entities.py` fails two of its 3254 checks, both EG-B3: the producer census does not resolve `reader_of=lambda: _live_reader(self)`. The unpatched tree passes. The failing line is P1's; P1 was not run alone to the end. Say so in the brief.
- **MOVE-M3 patches.** P5 applies with `patch` but not `git apply`, and one hunk of P1 no longer applies over the built SEAM-cycle. `tests/structure.py` shows only gains, which the fixer has to record. The stress lane was not run here either.
- **Spread.** The dS comes from two weighted classes, where the rule asks for three. Revision 13 records the 67% share but not this second miss.
- **SEAM-cycle-lifecycle.** Its note says "first in the A6 order"; the order in `PLAN.md` puts it 15th, and unbuilt SEAM-plant-laws ahead of it although the text says it goes before every unbuilt holder. Its brief does not name the N-untracked-task enumerator or say that its merge must lower that count.
- **The 21 h in point 9** is the cost of putting the enumerator ahead of the critical fix. ADR-R12-045 should state it.
- **P3-REPLAN** still says it hands the plan to review "before the fix phase", which is already running.
- **SEAM-plant-laws** is a stage behind: its design was approved at 781b4e5dc1. SEAM-entry-config's handoff has also moved, to 3d77c9a95c.
- **Classes with new instances, no barrier and no recorded decision:** N-duplicated-rule (12), N-comment-style (7), N-wrong-law (4), N-copy-style (4), N-missing-unit-scale (3), N-entry-data-placement (3), P8 (2), and one each of N-registry-leak, N-inverted-aggregate, N-reap-lock, N-partial-window-extrapolation, N-name-sort, N-instrument-locator, N-entity-metadata and N-untranslated-splice. One line per class would do.
- **Edges.** State a reason for the overlap edges in point 9 or drop them, and add the missing one.
- **Leftovers.** PLAN.md:1663, 1808 and 1811 still give older group counts, dS totals and hours with no superseded mark of their own. `PROJECTION-cap2.json` and `PROJECTION-draft.json` describe a 130-group roster. INSTR-UNTRACKED-TASK has an empty string in `hot_files`. GOV-supply-chain still lists I3 and I5.
- **Outside the roster.** #4844 and #4848 are open owner-track pull requests the plan does not list.
