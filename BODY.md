R11-DISPATCH-STOP-TEXT (part D-stop of the approved design of R11-CARRY-TOOLCHAIN, design/r11-carry-toolchain at 19ccdd8060, section 3 D (i)-(iv)): the seat text `tools/audit/seat/cloud_dispatch.py` renders, and the two design routes that read the design roles' stops.

- **Stop channels, per role** (design D (ii), invariant K6). The setup REFUSE line and the tail no longer say "report ... in your result"; they say "stop by your role's stop channel", and each role's text states its own: the fixer pushes `BLOCKED.md` to `handoff-wip/<topic>` on every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question), holding the refusing command and its last lines; the reviewer's `Fix review: blocked <head> seat-refused` is unchanged; the designer pushes a design.md whose line 1 is `Design blocked: <line>`; the design reviewer pushes `Design review: revise <design> seat-refused`; the probe writes its result body. The probe body keeps the one "your result" (its result channel).
- **Design routes.** `design_blocked` refuses a design reviewer over a `Design blocked:` tip ("re-dispatch the designer"); a designer is refused over a seat-refused verdict ("re-dispatch the design reviewer"); `design_rounds` counts verdict commits whose verdict.md line 1 does not end ` seat-refused`, replacing `rev-list --count`. Keyed on verdict.md content, not the commit subject: the subject `bus.sh push-design-verdict` writes carries line 1, but a verdict published by any other writer (the self-test fixture's `_publish`) does not.
- **Fixer body repair** (carry 1): a body_push.sh refusal other than CARRY-LANDED is repaired from the body and body_push.sh re-run until `handoff-body/<topic>` names the code tip; CARRY-LANDED (exit 4) and an unrepairable refusal stay the stop.
- **PREPR_SKIP_CLOSURES** (carry 3): the fixer reruns prepr.sh with it when the closures step fails in the cloud environment, with a Friction line.
- **Foreground wait** (carry 2): `FOREGROUND_LINE` in the fixer and reviewer text, a new sentence; the reviewer's existing "never end your turn while a background poll runs" is kept and not the key. The shared setup line reads "Heavy work may still run in the background, with Monitor and no timeout".

Alternatives: one stop ref for every role (design section 4, D (ii)): rejected there, a design role's topic is the group's and would write onto the fixer's step ref. Counting rounds by commit subject (`rev-list --count --invert-grep`): rejected, it reads a field only one writer sets.

## Head

91a3af776989c9a0d7bd837e2ac8f218dd92a227, base 659e9bd5d7f2812025ada5b60d014bd4dc65d0ce (= origin/main at dispatch), measured 2026-12-04T23:45Z at origin/main 659e9bd5d7.

## Mutation proof

Failing test first: the new self-test arms run against the base production code (tests added, code not yet changed): `python3 tools/audit/seat/cloud_dispatch.py --self-test` printed `226 checks, 12 failed` (the eight render arms and the four design-route arms). At the head: `226 checks, 0 failed`.

`prepr.sh` (`MUTANT_CMD` the self-test) drew 6 survivors on 84c4561540, each answered at the head: `split("\n", 1)[0]` to `split("\n", 2)[0]` (twice) is an equivalent mutant, removed by reading line 1 with `partition`; the `design_blocked` fetch deleted survived because the fixture's blocked tip was already in the dispatching clone, so the fixture now publishes it from a second clone and asserts it absent first (hand mutant: `226 checks, 1 failed`, the `Design blocked:` arm; harness row 32); the order `<` to `<=` between two `find`s is now one regex; the two on the old Question arm went with the arm, folded into the stop-channel arm with its null.

`mutant_run.py --list --diff 659e9bd5d7...HEAD` draws no production `LINE_REVERT` (each prompt edit spans several string lines), so the production lines are mutated by hand through the in-tree harness, rows added in this diff:

`python3 dev/audit/harnesses/r10_seat_selftests_mutants.py cloud_dispatch-11 cloud_dispatch-24 cloud_dispatch-25 cloud_dispatch-26 cloud_dispatch-27 cloud_dispatch-28 cloud_dispatch-29 cloud_dispatch-30 cloud_dispatch-31 cloud_dispatch-32` at the head: every one `KILLED rc=1`, `RESULT survivors=0`. Rows: 24 the `Design blocked:` match; 25 the seat-refused round filter (`return len(shas)`); 26 the designer route's seat-refused refusal; 27 the fixer's in-seat repair sentence; 28 and 29 the foreground sentence in the fixer and the reviewer; 30 `PREPR_SKIP_CLOSURES`; 31 the tail reverted to "report it in your result instead"; 32 the `design_blocked` fetch. Row 11 re-keyed to the new setup literal (its old literal no longer exists at the head).

## Null control

One per role, each a self-test arm passing at the head: fixer: `BLOCKED.md` appears in no other role's text; reviewer: its `seat-refused` push and read-back unchanged (existing arm); the old null "no other role is told any reviewer stop push" re-keyed from the bare token `seat-refused` to `Fix review: blocked`, since the design reviewer's grammar now carries the token; designer: no `BLOCKED.md`, no `handoff-wip` (existing arms, unedited); design reviewer: a `revise <tip> architecture-unsound` still counts as a round and still dispatches the designer; a design note with `Design blocked:` mid-body is still reviewed; probe: no `BLOCKED`, no `push-design`, no probe ref, its body_push.sh output only. Every non-fixer/reviewer role carries neither the foreground sentence, the in-seat repair nor `PREPR_SKIP_CLOSURES`.

## Figures

- `python3 tools/audit/seat/cloud_dispatch.py --self-test` at the head: 226 checks, 0 failed; at the base code with this diff's arms: 12 failed.
- `python3 dev/audit/harnesses/r10_seat_selftests_mutants.py cloud_dispatch-11 cloud_dispatch-24 ... cloud_dispatch-32`: survivors=0 of 10.
- `git grep -c PREPR_SKIP_CLOSURES <rev> -- tools/audit/seat/cloud_dispatch.py`: base no match (rc 1), head 4.
- `git grep -c -i foreground 659e9bd5d7 -- tools/audit/seat/cloud_dispatch.py`: no match (rc 1), carry 2's measure reproduced.
- `python3 tests/closure.py select --diff 659e9bd5d7`: `MODE: SCOPED -- 2 script(s) run` (tests/doc_claims.py, tests/entities.py).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Carry 2's re-measure (`no return` re-fires 7 days either side of the merge) has no in-tree enumerator: the dispatch ledger is on the orchestrator host; not taken here.

Carries (brief part 1 of 1, carries 0-6):
- carry 0 (R11-CARRY-DISPATCH umbrella): its in-seat repair, no-background-wait and stop-to-BLOCKED arms are built here as carries 1-3; the part-cut, --part/--topic and size arms landed with D-cut (#4075); the per-command bound is `WAIT_LINE` on main and liveness has no in-tree run-log caller (design section 1, carry 18); the pipeline arm is carry 4. Its null control (render with each rule reverted) is the harness rows above.
- carry 1: built (in-seat body repair).
- carry 2: built (foreground sentence).
- carry 3: built (stop channels, PREPR_SKIP_CLOSURES); its RCA file `dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md` is already on main (9da1b3081c, R11-CARRY-RELAY-P12 part 1), not rewritten.
- carry 4: owner-held, see Forward-carry.
- carry 5 and carry 6: orchestrator-held, see Forward-carry.

## Red checks

none

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json`, group R11-CARRY-TICK-OWED-P2's brief (it shares `cloud_dispatch.py`), landed by the relay's carry fold: Carry 4 (PC-1113-06, the fix pipeline and sweeps as workflow scripts): design input held on an owner decision, to be priced on R11-PRE-TOKEN-LEDGER's ledger first; nothing to build here. Carry: R11-CARRY-TICK-OWED-P2
- `dev/programme/rosters/wave-r11-groups.json`, the same brief: Carry 5 and Carry 6 (design D (vi), a roster `kind: text` carry weight the roster format cannot hold; every roster carry is a plain string): pending the orchestrator's ruling whether the weight lands as a roster field (roster_lib, brief_lint) or is dropped. Carry: R11-CARRY-TICK-OWED-P2

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
