# Revision 6 against revision 5: R11-INTAKE-R10-RESIDUE un-deferred into round 11

Amended as revision 7 on the plan review `revise 69d45c3205`; `CHANGES-R7.md`
lists each amendment against its finding. Figures marked *at `ae31cab3a2`* are
revision 7's, re-run on the live roster at that sha and `origin/main`
`4a08b5f060`.

Revision 5 is `0e863b4b0b` (the D3 wave fold). The dispatch that asked for this
revision called it "revision 5"; that number is taken, so this is revision 6.
It triages one input and nothing else: the carries of `R11-INTAKE-R10-RESIDUE`
on the live roster, `handoff/audit-r11-roster` at `8e9ee75c52`, which revision
4 left `deferred` to round 12 (`INTAKE-TRIAGE.md`), plus one carry
`R11-DHW-CANDIDATE-STAGE` routed to the same seam. `build_residue_plan.py` is
the whole change: its `RULES` table is the triage, its `GROUPS` table the new
groups and their briefs. It writes `RESIDUE-PLAN.json` (every carry, for a
script) and, outside the tree, the roster queue the orchestrator runs. This
branch carries no roster. Every number below has its command in `## Figures`.

## The reason

The owner's ruling of 2026-12-02: "Nothing is to be deferred to round 12". The
orchestrator ruled under mandate 6893738184 that it un-defers this group into
round 11. Revision 4's verdicts `defer ... round 12` are withdrawn by it;
revision 4's `keep`, `merge`, `refuse` and `dismiss` verdicts were already
applied to the roster and stand.

## The 187 carries

| state on the roster at `8e9ee75c52` | carries | this revision |
|---|---|---|
| marked `[moved: ...]` | 78 | none: each sits on its receiving group |
| marked `[dismissed: ...]` | 79 | none: `INTAKE-TRIAGE.md` and the earlier triages gave each its reason |
| open | 30 | 25 moved, 2 merged into a moved carry, 3 routed to the owner |

One part of one open carry is already built on main: carry 30 item 6, which
`b616193b6a` (2026-11-16) answered with `refresh_round_rosters` in
`tools/pr/ci_predict.py`; it is marked implemented in the carry's moved text
and no part builds it. No other open carry, or part of one, is built, and none
is dismissed as non-reproducing: each of the 30 was read against `origin/main`
at `e7c66fb4a4` (`## Figures`, "state on main"; the plan review's spot checks
added 0, 27, 29, 30 item by item, 64, 71, 124, 128, 133, 153, 154, 155, 159,
166, 173, 175 and 177), and revision 4 established neither for any of them.
The two it did establish (94, 168) are among the 79.

## Triage of the 30 open carries

| carry | verdict | to | reason |
|---|---|---|---|
| 177 | move | `R11-SEAM-solver-coopt` (new) | the co-optimisation stage; same root as the carry `R11-DHW-CANDIDATE-STAGE` routed to this seam |
| 176 | move | `R11-SEAM-store-cells` (new) | what a load admits is the persisted store's concern; the declarations span three loaders |
| 110 | move | `R11-SEAM-combi-split` (new) | one concern (the combi store's split) held in three modules, no owner |
| 29 | move | `R11-SEAM-learners-freeze-walk` (new) | the freeze-skip walk is the learner's sample selection, measured and unexplained |
| 19 | move | `R11-ADVISOR-BRACKET-DAY` (new) | the harness owes one recorded price day; a seat with network can fetch a public one |
| 0, 69 | move | `R11-CARRY-MERGE-TRAIN` | the cancel path, the bounded pause and the train-log count |
| 27 | merge | carry 0 | enabling `priority_cancel` waits on carry 0's after measure |
| 30, 128, 133, 166 | move | `R11-CARRY-PREDICT` | `tools/pr/prepr.sh`, `tools/pr/ci_predict.py`, `tools/policy/policy_lint.mjs`, `tools/policy/brief_lint.mjs`; carry 30 item 6 is implemented at `b616193b6a` |
| 64, 71, 154, 155, 180 | move | `R11-CARRY-LOOP-POLICY` | an owner's choice of barrier, issue 3369's decision, three contract friction lines |
| 124, 153, 157 | move, section A | `R11-CARRY-FIXER-CONTRACT` | two contract friction lines and `tools/audit/seat/mutant_run.py`; the group is un-deferred already, so these move in both answers |
| 156 | move | `R11-CARRY-MACHINERY-CHECK` | `tools/audit/seat/review_packet.py` |
| 159 | move | `R11-CARRY-BEAT-RECORD` | the record-autofix automerge path against the ruling of 2026-11-15 |
| 163 | move | `R11-CARRY-TICK-OWED` | two more parsers of the stamp `owed_watch.fired` owns |
| 173, 175 | move | `R11-CARRY-LOOP-LEDGER` | `loop_ledger.gate_reds` and a stated limit of it; 175's moved text says it is a record unless the group builds the run-kind split, since `tools/audit/seat/instruments/loop_ledger.py.md` already states the limit |
| 174 | merge | carry 173 | a pointer to carry 173's four departures |
| 183 | move | `R11-CARRY-TOOLCHAIN` | `tools/audit/seat/replay_draws.py` against the pinned `gh` |
| 184, 185, 186 | owner | `R11-DX0-OWNER-ACTS` | three owner acts of the security-and-privacy dimension; moved by item id, their text is in no file of this branch |

The instrument and policy destinations are revision 4's (`INTAKE-TRIAGE.json`,
`into`), unchanged: each already owns the file. A second group on the same
file would give one seam two owners (`architect-planner.md` step 4).

## New groups

| group | size | seam | carries | after | designer | hot files |
|---|---|---|---|---|---|---|
| `R11-SEAM-solver-coopt` | L | solver | 177; `R11-DHW-CANDIDATE-STAGE` item 1ecbd3b9 | `R11-OUTSIDE-START-APPROACH` | yes | `optimizer.py` |
| `R11-SEAM-store-cells` | L, seven parts | persisted store | 176 | `R11-OUTSIDE-START-APPROACH` | yes | `tests/finite_boundary.py`, `store.py`, `coordinator.py`, `ledger.py`, `price_model.py`, `accuracy.py`, `dhw_learning.py`, `manual_plan.py`, `pump_arbiter.py`, `legionella.py`, `away.py`, `debugger.py` |
| `R11-SEAM-combi-split` | L | learners (attribution); cycle and solver are callers | 110 | none; `R11-SEAM-docs` gains an after-edge on it | yes | `heat_energy.py`, `coordinator.py`, `dhw_planner.py`, `README.md`, `docs/configuration.md` |
| `R11-SEAM-learners-freeze-walk` | M | learners | 29 | `R11-OWNER-BOOST-DURATION` | no | `sysid.py`, `boost.py` |
| `R11-ADVISOR-BRACKET-DAY` | S | audit harness | 19 | none | no | none |

Each L group gets `designer.md` first (decision 0014); no ADR of this revision
fixes a shape, because none of the three has been measured at a current base
and each brief makes the measurement the design's first step. Each brief also
states the stop: a finding that does not reproduce at the designer's base
closes the group on that record.

Why each cut is what it is:

- **`R11-SEAM-solver-coopt`, one group for two carries.** Carry 177 (from
  `R11-OUTSIDE-HONEST-STARTS-RUNS-P3`) and the carry pull request 3995 left on
  `R11-DHW-CANDIDATE-STAGE` describe one fact: the solve's published objective
  can sit above one descent arm. Pull request 3995 (merged at `a58a95e4a4`)
  measured where it enters: not the candidate stage, which ships the lower
  plan per call, but what the later calls are handed, the hot-water re-plans
  and `_co_optimize`. Carry 177 names the one fix known to hold the property
  by construction and its unmeasured cost, a second pass per priced-stop
  solve. The design decides between that cost and stating per-call lowest as
  the contract; if the cost is material on the D9 target the choice is routed
  to the owner in the note's Decisions. `source` is `outside` and the brief
  carries the credit line, as `R11-DHW-CANDIDATE-STAGE` did for the same
  lineage (outside pull request 3529); the orchestrator re-sets it with
  `set-source` if it rules the standing does not pass down.
- **`R11-SEAM-store-cells`, one group and not one per module.** The entries of
  `_A6_CELL_SPENT` name stores of several modules (`## Figures`, "cell table"),
  but the concern, what a load admits, has one owner in `COMPONENTS.md`: the
  persisted store. One design gives one rule per store. The parts follow the
  loaders `tests/finite_boundary.py`'s `LOADERS` wires to those stores, grouped
  so that no part crosses a seam of `COMPONENTS.md`: (1) money, the ledger
  (`coordinator._async_load_ledger`, `ledger.py`) and the price model
  (`coordinator._async_load_price_model`, `price_model.py`); (2) learners, the
  accuracy store (`coordinator._async_load_accuracy`, `accuracy.py`); (3)
  learners, thermal learning (`coordinator._async_load_thermal_learning`,
  `_apply_learner_payloads`) and the hot-water draws
  (`dhw_learning.async_load_draws`); (4) solver, the manual plan
  (`coordinator._async_load_manual_plan`, `manual_plan.py`); (5) actuation,
  the pump duty record (`pump_arbiter._load`) and the legionella store
  (`legionella.async_load`); (6) cycle, the away override
  (`away.restore_override`); (7) entity and service surface, the debug ring
  (`debugger.async_load`, the loader `_load_debug` drives). Revision 6 had
  three parts and its third spanned five seams. Every loader module is in the
  group's `files` and `hot_files`. It is L for the parts, not for its one
  carry.
- **`R11-SEAM-combi-split` is a design before it is a build.** The carry is
  route (b) of a blocked question and is legitimate only under two bitwise
  conditions. Three modules hold the split, which is the two-owner finding
  step 1 asks for; `heat_energy` (attribution) is named the owning seam and
  the design confirms or moves that. It is not folded into
  `R11-SEAM-learners`: that group is `carries-open`, and `roster_lib`'s
  `carry_receivable` refuses such a destination.
- **`R11-SEAM-learners-freeze-walk` is M and a group of its own.** Revision 4
  read carry 29 as owing no change. Under the ruling it owes its explanation
  in this round: a heat-free freeze walks the heat-loss scale as far as a
  press does. The tail formula is the owner's ruling of 2026-11-12 and the
  brief forbids changing it without one. A group and not a carry of
  `R11-OWNER-BOOST-DURATION`: that group has pull request 3998 open and takes
  no new scope; the after-edge makes the order enforceable.
- **`R11-ADVISOR-BRACKET-DAY` is S.** Revision 4's reason for deferring, "no
  seat can fetch", held for a cloud fixer without network. A local seat has
  network. The brief asks for provenance and forbids an edited day.

## Existing destinations and their parts

`fixer.md` bounds a part at five findings. The incoming carries are placed so
that no existing part plan of a destination changes.

| destination | stage at `8e9ee75c52` | incoming | parts after this revision |
|---|---|---|---|
| `R11-CARRY-MERGE-TRAIN` | deferred | 0, 69 (27 merged) | its own carries keep their two parts; 0 and 69 are part 3 |
| `R11-CARRY-PREDICT` | deferred | 30, 128, 133, 166 | part 1 its own three with 128 and 133; part 2 carry 30 items 1 to 4; part 3 carry 30 items 5 and 7 with 166; item 6 is implemented at `b616193b6a` and not built |
| `R11-CARRY-LOOP-POLICY` | deferred | 64, 71, 154, 155, 180 | its own five are part 1; the five incoming are part 2, one policy pull request |
| `R11-CARRY-FIXER-CONTRACT` | carries-open at `ae31cab3a2` (not-started at `8e9ee75c52`) | 124, 153, 157, in section A | part 1, its own five, merged as pull request 4004 (merge `fe561d0597`); the queue re-opens the group `not-started`, marks those five implemented at `fe561d0597` and writes `next_step` for part 2, the three incoming. Part 2 owes a payment: see below |
| `R11-CARRY-MACHINERY-CHECK` | deferred | 156 | one part |
| `R11-CARRY-BEAT-RECORD` | deferred | 159 | one part |
| `R11-CARRY-TICK-OWED` | deferred | 163 | its own carries keep their two parts; 163 is part 3 |
| `R11-CARRY-LOOP-LEDGER` | deferred | 173, 175 (174 merged) | one part |
| `R11-CARRY-TOOLCHAIN` | deferred | 183 | one part |
| `R11-DX0-OWNER-ACTS` | not-started | 184, 185, 186 | none: the owner's acts, no fixer |

Carry 30 is seven items in one carry, six of them owed, so it is two parts by
itself.

`R11-CARRY-FIXER-CONTRACT` part 2 adds text to `dev/governance/roles/fixer.md`
(carry 153) and `dev/governance/roles/designer.md` (carry 124), and both sit at
their `tools/policy/policy_budgets.json` caps after part 1 (*at `4a08b5f060`*,
`node tools/policy/policy_lint.mjs --budgets`: fixer.md 5191 of 5216
tokens, designer.md 60 of 60 lines and 877 of 878 tokens; pull request 4004
reported fixer.md at 1 word of headroom after its own payment). The part
therefore pays for each addition with a cut whose sentence has a second home a
seat already loads, as 4004 did, and raises a budget only under decision 0013.
The queue's `next_step` names part 2 and says part 1 is not re-dispatched; a
mark of a part-1 carry the merge record has already written refuses in the
queue and is skipped. Carry 64
is the owner's choice between two barriers and carry 69 a count over the train
logs on the orchestrator's host: neither is a cloud fixer's build, and each
stays with the group that records its answer. `R11-CARRY-BEAT-RECORD` keeps its
after-edge on `R11-CARRY-ROSTER-WRITE`, which is still deferred: carry 159 is
held there until the orchestrator un-defers that group too. Carry 157's
overlay (a `python3 -I` mutation command adds `-B`) stays in every fixer brief
until part 2 of `R11-CARRY-FIXER-CONTRACT` merges.

## Pending owner confirmation: the instrument and policy carries

Twenty-two of the 30 open carries are instrument or policy carries; three of
them go to `R11-CARRY-FIXER-CONTRACT`, un-deferred already, and move in section
A. Moving one of the other 19 needs a receivable destination, and the eight
destinations are
`deferred` under the owner's ruling of 2026-11-17, recorded on each as
"deferred to the round-11 end-of-round triage with the proposals (owner ruling
2026-11-17); survivors are built in R12; local overlays meanwhile", with card
P11: "Freeze, except production defects, owner orders and red main". The
ruling of 2026-12-02 was given on a product group. Read as an owner order it
lifts the freeze for these groups; the orchestrator applied that reading to
`R11-CARRY-FIXER-CONTRACT` on 2026-12-02 and to this group in the dispatch.

That half is recorded here as **pending owner confirmation**, because it
changes the 2026-11-17 ruling quoted above on an agent's reading. The queue
keeps it apart, as section B, whose `#note` lines say "pending owner
confirmation; run only on the owner's answer" and write nothing as direction.
Both answers are executable:

- **confirmed:** section B runs. Eight destinations go `not-started` with
  their own carries as well as the incoming ones, and
  `R11-INTAKE-R10-RESIDUE` reads `done` at the last mark.
- **not confirmed:** sections A and O run alone. `R11-INTAKE-R10-RESIDUE`
  stays `carries-open` holding 19 carries as input to round 11's own
  round-end instrument triage, each with its destination in
  `RESIDUE-PLAN.json`. That is not a deferral by this plan: the phase is
  round 11's. The three carries bound for `R11-CARRY-FIXER-CONTRACT` are in
  section A and move in either case.

Sections A and O rest on nothing but the 2026-12-02 ruling and the group's own
un-deferral.

## Edges and hot files

Existing edges are kept; one is added to an existing group.

- `R11-SEAM-docs` gains `R11-SEAM-combi-split`: that group edits `README.md`
  and `docs/configuration.md` and changes a sentence they state, which is
  ADR-010 decision 1. In the projection combi-split finishes 10.4 h before
  `R11-SEAM-docs` can start, but the model prices no designer and no design
  review, so the edge puts a design-first L group on the last link of the
  binding chain with that float alone. The dated check and the fallback are in
  `## Risks`: past the date the orchestrator drops the edge
  (`set-after R11-SEAM-docs` without it) and the two groups keep a hot-file
  order, since combi-split's brief already carries the `README.md`,
  `docs/configuration.md` and `COMBI_DHW_SPLIT` sentences in its own pull
  request and `check_combi_dhw_split` (`tests/doc_claims.py`) holds them at
  `R11-SEAM-docs`'s base.
- `R11-SEAM-solver-coopt` and `R11-SEAM-store-cells` after
  `R11-OUTSIDE-START-APPROACH`: pull request 3907 is open and edits
  `optimizer.py`, `accuracy.py`, `coordinator.py` and `store.py`. The
  designers run ahead of it; the fixers start from a base that holds it.
- `R11-SEAM-store-cells` toward two open pull requests of other groups,
  hot-file order: 3998 (`R11-OWNER-BOOST-DURATION`) edits `pump_arbiter.py`
  and `store.py`, and 4006 (`R11-OWNER-COOLING-AUTORETURN`) edits
  `pump_arbiter.py` and `coordinator.py`. Both land first; part 5
  (`pump_arbiter._load`) waits for both, and every part rebases on whichever
  has merged.
- Moving the DHW carry writes `R11-DHW-CANDIDATE-STAGE` `done` (its other
  carries are marked), which releases `R11-OUTSIDE-HYBRID-SOURCE`'s after-edge
  on it; its remaining edge is `R11-OUTSIDE-COP-SOURCE`, with which it shares
  `thermal_model.py`, `coordinator.py` and `config_flow.py` on the roster. That
  is right by the outside-first rule. Hybrid-source and solver-coopt both
  change the objective path in `optimizer.py`: hot-file order, the outside
  group first, and solver-coopt's brief tells its designer to read
  hybrid-source's design note before fixing the stage's contract. The
  orchestrator reports hybrid-source's seat fired 2026-12-02T08:53Z.
- `R11-SEAM-learners-freeze-walk` after `R11-OWNER-BOOST-DURATION`: pull
  request 3998 is open on `boost.py` and makes the boost durations the user's,
  which are the hours the harness's arms are set at. Pull request 4009
  (`R11-SEAM-learners` part 1) is open on `sysid.py`, this group's other hot
  file: hot-file order, 4009 first.
- No edge on a `carries-open` group (`R11-DHW-CANDIDATE-STAGE`,
  `R11-SEAM-learners`): such an edge holds the new group until every carry of
  the other is discharged, and their merged work is already on main.
- Hot-file order, not edges, toward the not-started outside groups:
  `R11-OUTSIDE-HYBRID-SOURCE` and `R11-OWNER-WOOD-COST-SAVING` on
  `optimizer.py`; `R11-OUTSIDE-DUTY-LEDGER-KEPT` on
  `tests/finite_boundary.py`, `store.py` and `coordinator.py`;
  `R11-OUTSIDE-DHW-SHORT-CHARGE` and `R11-OUTSIDE-HYBRID-SOURCE` on
  `dhw_planner.py`. The outside group lands first when both are ready and the
  new group rebases; no outside group gains an edge or waits on a new group.
- `R11-D3-PINS-solver` lists four survivors in `_co_optimize` and
  `_better_objective` (`D3-FOLD.json`); killed_by records for both exist on
  main (10 for `HeatPumpOptimizer._co_optimize`, 3 for `_better_objective`,
  under `tests/mutation_ledger/killed_by/optimizer.py/`), and which of the four
  each answers was not mapped here. `R11-SEAM-solver-coopt` re-derives a pin in a function it
  edits, after its edit (ADR-011). `R11-D3-PINS-solver-p3` lists none in those
  functions and gains no edge.

## Objective (decision 0018)

A carry is not a register finding, so by the grammar none of the five new
groups takes a rank from `escapes`, and none is a planned move: predicted dS
is 0 for each. `R11-SEAM-store-cells` and `R11-SEAM-combi-split` may move
`duplication_copies` or a structure budget either way; each fixer reports its
`## Architecture score` line and neither is credited or planned for it.

`plan_audit.py objective-check` was **not** re-run, and `PLAN.json`,
`PROJECTION.json` and `OBJECTIVE-CHECK.txt` are still revision 4's, for the
reason revision 5 gave: the block is pinned to the roster of 2026-11-18 and
fails against the live one for deviations and merges that are not this
revision's. Re-pinning it is a full revision.

## Effect on closure

`replan.py` *at `ae31cab3a2`* (`origin/main` `4a08b5f060`), start
2026-12-02T09:00Z, on the live roster and two amended ones: **A** sections A
and O; **A+B** all three. The live roster moved since revision 6 by
`R11-CI-CASE-SELECT-P4` going `done` (part B not built, mandate ruling
2026-12-02T08:44Z), one open group and 112.5 CI minutes fewer.

| | closure | wall | critical path | open groups | CI minutes | batches | peak in flight |
|---|---|---|---|---|---|---|---|
| live | 2026-12-10T13:19Z | 196.32 h | 156.51 h | 25 | 2925.0 | 19 | 9 |
| A | same | same | same | 30 | 3600.0 | 24 | 10 |
| A+B | same | same | same | 36 | 4387.5 | 31 | 15 |

The binding chain is unchanged in all three: `R11-SEAM-inputs-freshness`,
`R11-SEAM-product-text`, `R11-SEAM-docs`. New groups' finishes in A:
`R11-ADVISOR-BRACKET-DAY` 2026-12-03T05:35Z, `R11-SEAM-learners-freeze-walk`
2026-12-04T19:31Z, `R11-SEAM-solver-coopt` 2026-12-05T23:28Z,
`R11-SEAM-combi-split` 2026-12-08T13:22Z, `R11-SEAM-store-cells`
2026-12-10T00:28Z. One existing group moves: `R11-OWNER-WOOD-COST-SAVING`
finishes 11.0 h later (2026-12-09T00:22Z), on a coordinator slot the new
groups share; it stays ahead of closure. `R11-DHW-CANDIDATE-STAGE` reads
`done` when its last open carry moves to `R11-SEAM-solver-coopt`: its other
two were dismissed on the roster at `b73d7effe8` and `0b1efbda7d`.

What the model does not price: a designer and its review ahead of each L
fixer (it prices an L at its size hours whether or not a design precedes it),
and section B's own carries on the eight un-deferred groups beyond their size.
`R11-CARRY-BEAT-RECORD` is unpriced in A+B because it is held behind a
deferred group.

## Risks

- **`R11-SEAM-store-cells` is the second-last finish, 12.85 h before
  closure.** It takes a coordinator slot for `coordinator.py`, and a design
  round or a re-cut moves closure. The check: its design-review verdict by
  2026-12-05; past that, the orchestrator dispatches the parts with no
  `coordinator.py` edit (5, 6, 7 and the draws half of 3) off the slot first.
- **The docs edge rests on an unpriced design.** `R11-SEAM-combi-split` is
  projected to start its build 2026-12-07T02:16Z and finish
  2026-12-08T13:22Z; `R11-SEAM-docs`, the binding chain's last link, starts
  2026-12-08T23:47Z. A design, its review and a revise come before the build
  and are not priced. The check: `Design review: approve` on
  `R11-SEAM-combi-split` by 2026-12-07T02:16Z keeps the 10.4 h float whole;
  each hour later spends one. **Fallback**, if no approve stands at
  2026-12-07T12:41Z (the float spent): the orchestrator drops the edge,
  `set-after R11-SEAM-docs` with its other edges, and records it as a
  deviation; the two groups keep a hot-file order on `README.md` and
  `docs/configuration.md`. Nothing else changes: combi-split carries the
  sentences its recount makes false in its own pull request, and
  `check_combi_dhw_split` re-checks them at `R11-SEAM-docs`'s base whichever
  merges first.
- **A design may stop.** Three briefs name the stop. A stop is a result, not
  a slip: the carry is then dismissed on the designer's figures.
- **The second pass may not fit the Raspberry-Pi-class budget.** Then the
  co-optimisation carry ends in a stated contract and a doc line, and the
  owner sees the choice; the check is the design's measured seconds.
- **The freeze walk may be a learner defect wider than M.** The brief makes
  that a stop for a design rather than a wide build.
- **Section B un-defers more than it moves.** Eight groups come back with 43
  carries of their own, which this revision does not triage; the projection
  prices them by size only.
- **The match strings.** Each `mark-carry` is keyed by text. `## Figures`,
  "dry run", shows all of them resolving on `8e9ee75c52`; a carry edited on
  the roster since refuses, it does not mis-mark.

## Figures

Revision 6: roster `handoff/audit-r11-roster` `8e9ee75c52`; `origin/main`
`e7c66fb4a4`; plan base `0e863b4b0b`. Revision 7: roster `ae31cab3a2`,
`origin/main` `4a08b5f060`, plan base `69d45c3205`; the figures re-run there
are marked.

Build, `python3 -I dev/audit/rounds/round11/PLAN/build_residue_plan.py --roster <live roster> --roster-sha <sha> --out-dir <scratch> --out-plan dev/audit/rounds/round11/PLAN/RESIDUE-PLAN.json`:
carries 187: dismissed 79, merge 2, move 25, moved 78, owner 3; queue lines
*at `ae31cab3a2`*: section A 30, section O 6, section B 57 (revision 6: 15, 6,
64; the 15 added to A are `R11-CARRY-FIXER-CONTRACT`'s four state lines, its
five part-1 marks and the six lines of carries 124, 153 and 157). The script
refuses when its `RULES` keys and the roster's open carries differ.

Dry run *at `ae31cab3a2`*, the plan review's `dryrun.py` (each queue line
through `roster_queue.parse_line`, `roster_queue.replay_unsafe`,
`roster_edit.parse_op` and `roster_edit.make_edit` in memory on the live
roster, in a checkout of `4a08b5f060`): sections A and O, 36 applied, 0
refused, the group `carries-open` with 19 carries left; all sections, 93
applied, 0 refused, the group `done` with none left. Both leave
`R11-DHW-CANDIDATE-STAGE` `done` and `R11-CARRY-FIXER-CONTRACT` `not-started`
with 8 carries, 3 open.

State on main, by `git grep` at `e7c66fb4a4`, one line per carry checked for
"already built": 157, `tools/audit/seat/mutant_run.py` still sets only the
environment variable for the measured command; 183,
`tools/audit/seat/replay_draws.py` still calls `gh api` without the escape
flag; 163, `sweep_gantt.recent_fired` and `verdict_audit.recent_lines` still
parse the stamp themselves; 156, `tools/audit/seat/review_packet.py` names no
probe ref; 133, `tools/policy/brief_lint.mjs` resolves no cited group id; 173,
`tools/audit/seat/loop_ledger.py` still documents the non-push column as
unread; 176, `_A6_CELL_SPENT` is in `tests/finite_boundary.py`; 19,
`dev/audit/harnesses/r10_advisor_steady_bracket.py` still says no recorded
price day is in the tree; 110, `COMBI_DHW_SPLIT` and `check_combi_dhw_split`
are unchanged. None is built. Carry 30 item 6, by `git grep` at `4a08b5f060`:
`tools/pr/ci_predict.py` defines `refresh_round_rosters` and its `ROSTER
UNFETCHED` note, introduced by `b616193b6a`; built. Carry 157 at `4a08b5f060`:
pull request 4004 changed only `mutant_run.py`'s docstring; not built.

Cell table, entries of `_A6_CELL_SPENT` by store key at `e7c66fb4a4`: ledger
36, accuracy 24, thermal learning 13, manual plan 4, debug 3, hot-water draws
2, and one each for pump duty, price model, legionella and away.

Open pull requests on the new groups' files *at revision 7*,
`gh pr list --state open --json number,headRefName,files`: 3907 on
`optimizer.py`, `accuracy.py`, `store.py` and `coordinator.py`; 3998 on
`boost.py`, `pump_arbiter.py` and `store.py`; 4006 on `pump_arbiter.py` and
`coordinator.py`; 4009 on `sysid.py`; none on `tests/finite_boundary.py`,
`heat_energy.py`, `dhw_planner.py`, `entity.py`, `ledger.py`,
`price_model.py`, `dhw_learning.py`, `manual_plan.py`, `legionella.py`,
`away.py` or `debugger.py`. Open pull requests: 6. Revision 6 named 3998 on
`boost.py` alone.

Projections, `python3 -I tools/plan/replan.py --roster-file <roster> --start 2026-12-02T09:00:00Z --out <plan>`,
reading `summary`, `binding` and `groups.<name>.finish`: the table above.

`node tools/policy/brief_lint.mjs dev/programme/rosters/wave-r11-groups.json`,
run in a checkout of `e7c66fb4a4` with each roster in place: see
`DEVIATIONS-20261202.md`, "Lint state".
