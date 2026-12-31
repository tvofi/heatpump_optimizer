From round 13, a roster group reads finished only when its carries are settled. Before, the stage written in the roster was read as it stood, so a group could read finished with a carry nobody had picked up.

A group is finished when at least one carry is marked implemented by a commit on `origin/main` that touches one of the group's files, and every other carry is implemented the same way, dismissed with a reason, or marked as moved to a group that can still receive a carry (`carry_receivable`) and holds that carry's text. A chain of moves is judged at its last group. Anything else reads `carries-open`, and the planner counts it open. Every reader of a roster applies the one rule (`roster_lib.done_why`); `roster_edit.py` has the operations that repair a group that reads open. Rosters before round 13 are read as written.

That remaining carries are routed to a live group is existing policy: `dev/governance/rules/finding-propagation.md`, "Where it goes" ("A group not `carry_receivable` is none"). That dismissed or moved carries settle a group beside at least one implemented carry was ruled by tvofi on 2026-12-31: "Yes, but any remaining carries must also be routed to live groups." The ruling reached this seat through the orchestrator's note.

Defect against that policy, repaired here: the destination test asked only whether a group held the text, so a carry parked in a finished, `carries-open`, refused or refuted group settled its source. Let in within this branch by 0622b3f574; 267c0610d2 added `_held` without the test.

Consequence of the repair: when the receiving group finishes, the group that moved the carry to it reads `carries-open` again, also where the receiver implemented it. `mark-carry` refuses to replace a `[moved: ...]` mark, so the repair then is `drop-carry`.

## Head

28f429e4aed8779f65a6396aca262b8f8c3f88e7: the reviewed head 3e6bf8bd32448f9fac8da883d89993e0f6390f67, merged with `origin/main` at d04c3bef186f3f4df0bc8d4eead12773a32b869c, then a self-test row (b7083ea6d1) and the repair above (28f429e4ae).

Evidence at this head, scoped:
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`: scoped, one script red, `tests/harness_headers.py`, on one check: `sysid_estimator_frontier.py` costs at most 50% of its CPU bound. The same harness run alone at `origin/main` on the same box is also over that limit, so this is the box and not the change.
- `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs`, the same with `--budgets`, `node tools/policy/brief_lint.mjs`: pass.
- `--self-test` of `roster_lib`, `plan_audit`, `prune_refs`, `roster_edit`, `postmerge`, `closeout`, `loop_ledger`, `round_metrics`, `sweep_gantt`, `orchestrator_tick`, `replan`, `group_costs`, and `beat_jobs.py --self-test --no-mutants`: pass.
- `bash tools/pr/prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: passes; the code and closures steps were skipped, and red history was not read here.

## Mutation proof

- `_held`, `else carry_receivable(groups[gid])` replaced by `else True`: `python3 tools/audit/seat/roster_lib.py --self-test` fails on a carry moved to a finished group, to a `carries-open` group, to a refused group, and on a chain whose last group is finished.
- At b7083ea6d1, `{g["group"]}` replaced by `set()` in `plan_audit.py`'s `settled`: `python3 tools/audit/seat/plan_audit.py --self-test` fails "a ring whose first group also holds the text". At the head the same change fails nothing: a merged group can no longer receive, so the live-destination test already refuses the path back to it, and the row pins nothing there.

## Null control

A roster before round 13 is read as written, under its name and as a copy (`roster_lib.py --self-test`). `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` at `origin/main` also exceeds the CPU headroom limit on the box this was measured on.

## Figures

none

## Red checks

none

## Forward-carry

- Review round 4, tests note (the initial `seen` of the reduced roster was pinned by no check): the row is added; see Mutation proof for what the repair does to it. Carry: dismissed: row added, the repair makes the condition unreachable
- Review round 4, harness note (`r10_outside_intake_p2_mutants.py` aborts on the `mark-close-no-hold` anchor, at main too). Carry: dismissed: not of this change; the reviewer ran both plants it hides and both are killed

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
