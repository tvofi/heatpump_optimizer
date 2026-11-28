Design review: revise ae96c033fb2d8e258bedd25324804f53db571e0b harness

Reviewed design/R11-CI-CASE-SELECT-P2 at ae96c033fb, against base b0a4ae22de, in a detached worktree. Checked against the tree: tests/case_select.py and tests/case_closures.json at the base, the approved note design/R11-CI-CASE-SELECT 25fa1f76, and the sibling note design/r11-ci-3885-rest f139601cee.

Confirmed at the base:
- Both table blobs differ from the base's scripts: entities 5cd6e97998 against 38e04fd12b, features 04cc69a4f3 against 780cf1e66b.
- `git rev-list --first-parent --count 658fcae30b..b0a4ae22de` gives 16 commits touching entities.py and 13 touching features.py. C4 holds, and its shape (section 3 item 1) is sound.
- `Sensors` is at tests/entities.py:543.
- 63 table spans name it in `needs`.
- carry-3885.json holds only the two light-grading carries.

## Revise points

1. design.md:68-75, 138 (F1, F3), and section 3 item 2. **The gate does not escalate only now and then. It escalates on the note's own headline row.**
   - Only (i) selects `Sensors` for docs/configuration.md (the F1 row). By the base AST, later spans read these of the names it binds: `sensors` (7 spans, a list of sensor entity objects), `by_name` (4, a dict whose values are those entities), `readme`, and the helpers `_bare`, `_workflow_job`, `_gh_if` and `_gh_eval`. Sensors' top level also binds a `FakeCoordinator` (`_room_coord`).
   - Under the note's rule ("any other object digests as opaque"), every one of these entity, coordinator and function values is opaque. So `lean` escalates on every pull request that hits that row. The cost is lean plus full, which exceeds F2. F1 0.00 is not reachable.
   - F1 and F3 are measured with the digest gate assumed to pass. That is the imitation of the claim, and no control separates it from the claim.
   - Fix wanted:
     - Before a fixer builds the recorder: for each F-row, measure statically at the base which binds of the (i)-only spans are read by a span outside `lean`.
     - Restrict the digest to those names, not to every name the span binds.
     - State how a function binding digests. A def's code identity (code, consts and names, recursively) is plain data. An entity or coordinator object is not.
     - Report each row as the expected share with P(escalate) folded in.
     - If the rows still escalate, re-cut to C4 alone (section 3 item 1) plus 3885-rest's order. Do not ship a gate whose stop rule is known to fire.
2. design.md:68-71 and 78. **The binds map does not cover every producer that the invariant names.**
   - `Recorder.end` (tests/case_select.py, `moved_mods`) records repository-module moves as dynamic producers. `dynamic_needs` turns them into edges, through `mod_movers`.
   - The note names names and the `@state` families, but not moved modules. A span whose only effect on R is a moved repo module would compare nothing and skip R.
   - Fix wanted: state that a span with a non-empty `mods` move digests as opaque, or else digests each moved attribute that a reader outside `lean` names. Add a self-test row: S monkeypatches M.f, R calls M.f, and S is (i)-only. The row must give ESCALATED. Mutant: drop `mods` from the binds.

## Decisions routed (not revise points)

- decision: orchestrator. design.md:14-17. A fixer (`dispatch/fixer-r11-ci-case-select-p2` a59a1b0d9a, `handoff-wip/r11-ci-case-select-p2` 395ab196f5) is stepping on a plan that keeps the blob arm. C4 shows that arm forces FULL after the next script edit, so that branch should not hand off as it stands.
- decision: orchestrator. design.md:21 and 58. This note and design/r11-ci-3885-rest f139601cee both claim tests/case_select.py's plan for one group, and 3885-rest has no design-verdict ref. This note depends on 3885-rest's P2a/P2b and adopts its order. Rule which note owns the plan, or review the two together (step 5).

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P2 (item digest-baseline): the digest compares against the recording at `recorded_at`, not against the base. If a (i)-only span's inputs changed on main since the recording, every pull request touching that span's files escalates, even when its own edit moves nothing. Print the count of such spans on the `CASES:` line next to the stale-span count, and measure it in the replay.
- Carry: R11-CI-CASE-SELECT-P2 (item logging-ids): `_state()` fingerprints `@logging` by handler `id()`s, which differ between identical runs. Under item digest-determinism it is opaque, so any (i)-only span that moves `@logging` always escalates. Count those spans in the opaque-share arm.

Seat token count: not reported by this harness.
