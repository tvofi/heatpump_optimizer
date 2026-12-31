From round 13, a roster group reads finished only when its carries are settled. Before, the stage written in the roster was read as it stood, so a group could read finished with a carry nobody had picked up.

A group is finished when at least one carry is marked implemented by a commit on `origin/main` that touches one of the group's files, and every other carry is implemented the same way, dismissed with a reason, or moved. A moved carry is judged at the last group it was moved to, among that group's carries holding its text: marked implemented or dismissed with a reason there, whatever that group's stage, or still pending while that group can receive a carry (`carry_receivable`). Pending at a group that cannot receive one, a group gone from the roster, and a move in a circle are refused, and the refusal names the carry and the group. Anything else reads `carries-open`, and the planner counts it open. Every reader of a roster applies the one rule (`roster_lib.done_why`); `roster_edit.py` has the operations that repair a group that reads open. Rosters before round 13 are read as written.

That remaining carries are routed to a live group is existing policy: `dev/governance/rules/finding-propagation.md`, "Where it goes" ("A group not `carry_receivable` is none"). That dismissed or moved carries settle a group beside at least one implemented carry was ruled by tvofi on 2026-12-31: "Yes, but any remaining carries must also be routed to live groups." The ruling reached this seat through the orchestrator's note.

Two repairs within this branch. The destination test first asked only whether a group held the text, so a carry parked in a finished group settled its source (let in by 0622b3f574). 28f429e4ae then required a live group, which reopened the source also where the receiver had implemented or dismissed the carry; this head judges a remaining carry only, one nobody has implemented or dismissed.

`roster_edit.py mark-carry` now lets a `[moved: ...]` mark be followed by a move to another group that can receive; the old mark stays before the new one. `instruments/roster_lib.py.md` lists the pending-at-a-finished-group case and its commands.

## Head

833d27396eb713b803448108866c86cc6896e8f7: the head 28f429e4aed8779f65a6396aca262b8f8c3f88e7, the repair above (6c86556930), merged with `origin/main` at 718a1296a75310becb712074a1a93a5ffbb8ff2e.

Evidence at this head, scoped:
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: MODE SCOPED, rc 0.
- `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs`, the same with `--budgets`, `node tools/policy/brief_lint.mjs`: pass.
- `--self-test` of `roster_lib`, `plan_audit`, `prune_refs`, `roster_edit`, `postmerge`, `closeout`, `loop_ledger`, `round_metrics`, `sweep_gantt`, `orchestrator_tick`, `replan`, `group_costs`, and `beat_jobs.py --self-test --no-mutants`: pass.
- `bash tools/pr/prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: code and closures steps skipped, and red history was not read here.

## Mutation proof

Each condition removed or weakened alone, and the self-test of the file then fails:
- `_unsettled`: the circle guard (recursion error), the gone group, the text match, the no-holder answer, following a further move, a mark settling at any stage, the blank dismissal, pending needing a live group, pending at a live group settling (`roster_lib.py --self-test`).
- `op_mark_carry`: another destination, the same mark kind, the move-on arm, the live destination (`roster_edit.py --self-test`).
- `plan_audit.py`'s `settled`, `{g["group"]}` replaced by `set()`: fails "a ring whose first group also holds the text". Under 28f429e4ae this row pinned nothing; it pins again, so the code is unchanged.

## Null control

A roster before round 13 is read as written, under its name and as a copy (`roster_lib.py --self-test`). `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` at `origin/main` also exceeds the CPU headroom limit on the box this was measured on.

## Figures

none

## Red checks

none

## Forward-carry

- Review round 4, tests note (the initial `seen` of the reduced roster was pinned by no check): the row is added; see Mutation proof. Carry: dismissed: row added and it pins the condition
- Review round 4, harness note (`r10_outside_intake_p2_mutants.py` aborts on the `mark-close-no-hold` anchor, at main too). Carry: dismissed: not of this change; the reviewer ran both plants it hides and both are killed

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
