Plan review: revise 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912

Read against origin/main at 7aaeca63f4. "Roster" is `r11/wave-r12-groups.json` at the plan SHA. Handoff, pull-request and design state was read from origin on 2026-12-23, about 00:30-01:10Z. Group names drop the `R12-` prefix.

## The ten points

1. **Triage recount: pass.** `REGISTER-r12.json` holds 886 distinct ids. 883 sit in exactly one roster group. The other 3 are disposed with a reason: D11-k2-4 `decided`, D5-s3-04 and D5-s3-06 `refuse` (baseline-only). Every id has a triage row and every row a reason; no `into` disagrees with the roster. Round-12 ids: 161 (1 critical, 28 high, 76 medium, 56 low; 144 bug, 17 hygiene) plus 23 from D5, as stated. Limit: the judge's own register was not found on a pushed ref, so 161 and 23 are recounted from the plan's file, not from its source.
2. **Groupings: two of six fail.**
   - Largest: TEXT-comments-tooling (188 ids) and TEXT-comments-production (77) are sound as text lanes. MOVE-M2-SOLVE-PIPELINE (XL) has a real seam; `coordinator.py` holds what it moves.
   - Critical chain: SEAM-store and NZONE-SCHEMA are sound. The store's edge on kernel-time is real: #4808 edits `price_tiles.py`, which the store group lists, although the roster's `files` for kernel-time omit it. NZONE-CYCLE-SURFACE carries file-order edges (point 9).
   - MOVE-M3-DUPLICATION fails: its files do not hold most of the copies it claims to remove (point 3).
3. **Predicted dS: fail.** The arithmetic reproduces with `score.term` at frozen weights (sum +24.17). Two of the counts do not.
   - `duplication_copies` 9 to 2 (+15.51) has no support in the evidence found. Main's 9 copies are in 7 groups: `coordinator.py` 1, `inputs.py` 1, `optimizer.py` 2, `tariff.py` 2, `thermal_model.py` 3. The option ranges (D7-s3-03) and the combi predicate (D7-s3-02) are in none of them. Five of the nine are outside M3's listed files, so M3 as rostered reaches 5 at best (+6.58).
   - The only pushed prototypes found are the pre-round D7 finder's, at 288181b434, `subseats/a6/coverage.md`: P1, P3 and P5 remove 1 each, P4 removes 2, P2 removes 1. All together measured 9 to 3 (+11.80). The plan drops P2 as inadmissible; that record scores it +1.3570, admissible. Without P2 the parts sum to 9 to 4 (+8.93).
   - M1's +1.04 has no site in M1's files. The private names imported across modules come from `price_model`, `dhw_planner`, `manual_plan`, `thermal_model` and `optimizer`. An AST listing of functions with more than 10 parameters finds none in M1's files.
   - `shared_inplace_writes` 1 to 0 (+5.44) is supported: the one site is `coordinator.py:6517`, `_background_tasks.clear()`, and the built SEAM-cycle handoff (72719b2e17) no longer has it.
4. **Target conditions: fail.** With M3 at 9 to 4 and M1 at 0 the plan reads about +16.5; with all five prototypes about +19.4. Both are under the +22.7 floor, so the shortfall is the floor itself, not only the spread rule already ruled on. P2 is also a cheap measured move left unplanned. The first five fitness functions are named as holdouts; the `holdouts/fork.json` the plan's command writes is not in the plan directory.
5. **Time and objective: the check passes, the content does not.**
   - `plan_audit.py objective-check`, on a local commit of the plan directory over 7aaeca63f4: `OBJECTIVE PASS`, critical path 308.1 h, wall 408.5 h, closure 2027-01-09T00:30Z, floor cost 0.0 h. `replan.py` at cap 3: closure 2027-01-05T01:28Z. Both as stated.
   - All 13 terms are `undecided`, with a builder note that round 11's `OBJECTIVE.json` is absent. It is on main and gives a value for six: regret, generality, unexamined, first_pass, lead_time, closure_slip. The contract asks for a prediction of each term.
   - Ranks attacked: MOVE-M3 stays rank 1 on its P2 findings, not on its dS; SEAM-cycle holds; SEAM-store holds.
   - Keyed effects attacked: D5-s3-09 is live (`flow_lift.py:191-199` and `:280-288` slice before validating). D5-s3-04 and D5-s3-06 are already right on main (`const.py:234`, `dhw_charges.py:67`). D7-s2-07 is live (`coordinator.py:6517`).
   - `PLAN.json` `critical_chain` starts at SEAM-kernel-time; the plan's own projection starts at INSTR-CLASS-BARRIERS.
6. **ADRs: pass with two corrections.** ADR-R12-038 to 044 each name scenarios, alternatives and consequences. ADR-R12-038 relies on an enumerator that does not exist (point 10). ADR-R12-042 rests on the count in point 3.
7. **Owner rulings: kept.** Spread unmet and recorded, and the plan commit touches no weight file. MOVE-M4 is its own group. N-record-before-send is in INSTR-CLASS-BARRIERS, and #4839 implements it there. MOVE-M5 is in round 12. All seven NZONE groups, Process Flow PR 3 and EVAL-REGRET-INSTALLS are open, with no freeze.
8. **Delivery truth: fail; it changes the dispatch order.** The roster says 86 not-started, 10 design, 6 in-progress, 5 done.
   - **Merged, not marked done (6):** SEAM-test-gates #4817; DESIGN-REVIEW-READINESS #4822 and #4824; 0018-TRIM-DEFINITIONS #4826; INSTR-OWED-LINES #4829; EVAL-CONVERGENCE-FIELDS #4836; INSTR-PREPR-SIMPLIFY #4825. The last two merged after the plan commit. Process Flow PRs 1 and 2 (#4821, #4828) are merged; PR 3 remains.
   - **Open pull request, shown as not started (2):** INSTR-CLASS-BARRIERS #4839, INSTR-REF-PRIVACY-ATTRIB #4834, both drafts.
   - **Handoff on origin, no pull request (38), production (15):** SEAM-inputs-freshness, entry-config, plant-laws, plant-shape, learners-admission, learners-dhw, money-scenario-hybrid, modes, actuation-release, cycle, entity-metadata, services-repairs, blueprints, plus EVAL-REGRET-INSTALLS and SEAM-structure-counters (the last is tests with some package edits).
   - **The other 23:** SEAM-test-barriers; GOV-merge-integrity, record-contracts, policy-dedup, supply-chain, identity-exemption; ARCHSCORE-COUNTERS; CI-STRESS-SCOPE; RATCHET-LOCAL-ROWS; EVAL-D12, D16, ROUND-METRICS, CLOUD-TRANSCRIPTS, R-WORKFLOWS, DX0-READ; OBJECTIVE-THRESHOLDS; HARN-D15-INPUTS, D2-M5, D6-M2, D14-GH; D6-UNIT-ROWS; CLASS-R11-RESIDUE; TRIAGE-FRICTION.
   - "Handoff on origin" means a pushed diff with no BLOCKED file at its root; none was re-reviewed here. Of ten production heads test-merged into main, four merge clean (plant-shape, cycle, learners-admission, services-repairs) and six conflict (entry-config, actuation-release, modes, plant-laws, entity-metadata, inputs-freshness). Most of these heads predate the Revision 11 carries, so the carries are still owed.
   - **Approved design, no build (2):** SEAM-solver-objective (a89032dab0), NZONE-PHYSICS (b41ce49608).
   - **Effect.** `replan.py` at cap 3 and the same start, with the 6 done and the 40 above in progress: closure 2027-01-04T11:55Z (13.5 h earlier), critical path 297.91 h (from 308.1), slack 0 (from 3.37), 63 batches (from 86). The binding chain becomes SEAM-kernel-time > SEAM-store > NZONE-SCHEMA > NZONE-PHYSICS > NZONE-SOLVER > NZONE-CYCLE-SURFACE > NZONE-CARD-DOCS > TEXT-product-strings > CLASS-CLOSE-GOV. Counting all 38 handoffs as merged gives the same closure, so the built work does not set the date: #4808 and the unbuilt SEAM-store do.
   - **Order.** Projected starts move from 12-28 to 12-23 for SEAM-entity-metadata and SEAM-services-repairs, from 12-31 to 12-23 for SEAM-learners-dhw, and from 12-25 to 12-23 for SEAM-cycle, which now starts before SEAM-cycle-lifecycle instead of after it.
9. **Edges: fail.**
   - **File-only edges:** OWNER-PROCESS-FLOW-OVERHAUL to SEAM-card-visual-F (that group's own note puts its findings outside the Process view); SEAM-entity-metadata and SEAM-services-repairs to NZONE-CYCLE-SURFACE. The entity-metadata edge is the binding link in the plan's own projection.
   - **File-only on the evidence given, no reason stated:** SEAM-modes and SEAM-money-settlement to NZONE-SOLVER.
   - **Missing, CLASS-CLOSE-PRODUCT** on groups holding new instances of classes it closes: SEAM-climate-state, MOVE-M1, MOVE-M3, MOVE-M4, SEAM-money-tariff-F (P1, P2) and SEAM-learners-sysid-F (N-confounded-learner). It also closes P8 and N-duplicated-rule while four TEXT groups that carry them finish after it starts.
   - **Missing, CLASS-CLOSE-GOV:** SEAM-test-gates-F (eight I1) and GOV-supply-chain (I3, I5).
   - **Missing, text after behaviour (ADR-R12-018):** TEXT-product-strings and TEXT-docs-setup on MOVE-M4, which edits `config_flow.py` and `strings.json`.
   - **Could start today, built (refresh, then review):** the 38 above less SEAM-cycle, which waits on #4839.
   - **Could start today, unbuilt:** SEAM-climate-state, SEAM-learners-sysid-F, SEAM-test-gates-F, GOV-scan-coverage, GOV-selftest-seat, GOV-selftest-policy, GOV-ci-hazards, GOV-metrics (design), TEXT-comments-tooling, EVAL-COVERAGE, EVAL-COVERAGE-READ, EVAL-RULE-YIELD, INSTR-D5-SEAT-CONTINGENT, and Process Flow PR 3. Designers can also start on SEAM-cycle-lifecycle, MOVE-M1, M2, M4 and M5.
10. **Convergence: fail.**
    - The four owed classes are right: their barrier (#4839) precedes all five member groups.
    - N-untracked-task, the class of the round's one critical finding (D1-s1-71, and D1-s1-05), has no barrier. It is in neither `bugclasses.json` nor `tools/audit/classes/`, on main or at #4839's head 992ff1e995. ADR-R12-038 says its enumerator refuses a new untracked spawn.
    - P1 and P2 have ratchet enumerators on main (counts 51 and 33), so a copy they can see is refused. The plan says P2's sweep misses cross-module copies, and its answer, M3, lands after the P2 groups SEAM-services-repairs and SEAM-config-validation.
    - Four barriered classes recur with no why-missed note: N-confounded-learner (7), N-shared-config (4), N-future-instant (2), N-no-expiry (2).
    - N-unreleased-hold (3) and N-unbounded-retention (3) are open, with no barrier planned.

Revision 11's blockers: B1 fixed for the four owed classes. B2 fixed; no brief is empty. B3 fixed as text, since the documents now agree, but two of the agreed numbers fail point 3. B4 fixed in register and routing.

## Blocking items

1. **Delivery state (point 8).** Set `resume` from origin for the 6 merged groups, the 2 with open pull requests and the 38 handoffs, naming the ref or number. For each built group with carries, say whether the carries join that handoff or go to a follow-on. Re-run `replan.py` and `objective-check --write`, then restate the chain, the closure and the `coordinator.py` order, with SEAM-cycle placed on its built state.
2. **MOVE-M3 (points 2, 3, 4).** Either cite a pushed prototype that reads 2, or restate the count from measured prototypes. List `inputs.py`, `tariff.py` and, if P2 returns, `optimizer.py` in its files. Remove the claim that D7-s3-02 and D7-s3-03 lower `duplication_copies`. Give the evidence for calling P2 inadmissible, or plan it. Correct ADR-R12-042 to match.
3. **MOVE-M1 (point 3).** Name the three private names and two functions it removes, with their files, or set its dS to 0 in `PLAN.json`, `PLAN.md` and ADR-R12-040.
4. **The floor (point 4).** Re-total after items 2 and 3. If the total is under +22.7, say so and give the owner the options, as the architect's step 10 requires. The spread ruling does not cover a missed floor.
5. **Class-close edges (point 9).** Add the `after` edges listed as missing for CLASS-CLOSE-PRODUCT and CLASS-CLOSE-GOV. For P8 and N-duplicated-rule, either move the closures to CLASS-CLOSE-GOV or make CLASS-CLOSE-PRODUCT wait on the four TEXT groups. Add MOVE-M4 to `after` for TEXT-product-strings and TEXT-docs-setup.
6. **N-untracked-task (point 10).** Register the class and land its enumerator and ratchet row before SEAM-cycle-lifecycle, in #4839 or in a named group that SEAM-cycle-lifecycle waits on. Otherwise correct ADR-R12-038 and record the decision not to build it.
7. **Objective terms (point 5).** Predict a direction with a basis for the six terms that have a baseline value, or state per term why it is undecided. Replace the stale builder note on the other seven with the builder card named in `OBJECTIVE.json`.

## Non-blocking notes

- Drop the file-only edges in point 9 or give each its reason; the hot-file lock already orders them.
- Add why-missed notes for the four classes in point 10, and state a barrier or a refusal for N-unreleased-hold and N-unbounded-retention.
- 20 of the 21 live D5 ids are in `findings` but not in the carry, brief or architect note of their TEXT group. Add them, and the D5-s3-04 comment edits.
- ADR-R12-041 calls M2 the last `coordinator.py` holder before NZONE-CYCLE-SURFACE; the order in `PLAN.md` puts five others between them.
- `PLAN.md` still states 297.91 h, 81 batches and 20 stamps under Revision 11 beside Revision 12's 308.1 h, 86 and 21. Mark the older figures superseded.
- Two closure dates stand side by side, 2027-01-05 at cap 3 and 2027-01-09 at cap 2. Say which one the round is held to.
- Commit `holdouts/fork.json`, so the end-of-round comparison has its fork reading.
- Six open owner-track pull requests (#4830, #4831, #4835, #4838, #4840, #4841) have no roster group, though the plan gives some of them slots on `tests/entities.py`.
