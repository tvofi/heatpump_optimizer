Part A of R11-INSTR-head-readiness (approved design 63adc2d1940ad49c74767912b8cafe15ef0857f9, section 2 A): one pure module, `tools/audit/seat/head_ready.py`, answers whether a pull-request head is ready for a stage (review, verdict, train, merge), as ready, pending with what it waits on, or not ready with one cause (moved, conflict, red-introduced, red-inherited, unread). `class_red` classes each red context against main's tip's latest completed run. `Train.readiness` in merge_train.py gathers the facts; `merge_train.py classify <head> --pr N --stage S` prints its answer, appending `stage: S <answer> cause: C reds: name=class` to the usual line, exit codes unchanged in meaning. Without `--stage` the line is unchanged. Under the part's scope (design section 6: "nothing else changes behaviour") no caller is converted here: parts B to E convert bus.sh, review_packet.py, cloud_relay.sh, queue_pre_flight.py, merge_pr.sh, orchestrator_tick.py and proof_watch.py.

Row R (an inherited required red named in the body's `## Red checks`) is the owner's open ruling, design section 3: it refuses at every stage today, and either answer is one edit of its review and verdict cells, which the self-test drives under both values. The ruling the brief cites (2026-11-29) has no entry in dev/programme/RULINGS.md (design F3), so nothing here builds its other value.

Scope against the design's text, by its section 6 order (A: the module, the gathering method and `classify`'s option): the single classify hook (section 2 A, last bullet) lands with the callers it replaces in parts B to D, since built here it would have no reader; `Facts.named` and `Facts.carried` are passed empty by `Train.readiness` until parts C (`unanswered_reds`) and B (`carry_head`) pass them, and under row R's present cells both read not ready either way; the design lists `draft` among the causes but gives it no table row, so the module has none. MACHINERY-CHECK's unread helper is not on main: `class_red` reads unread from a cancelled head conclusion and from main's absent, cancelled or unreadable reading.

The brief's carries, each against the design's parts (section 2):
- Carry 0: the readiness table carries the inherited-red case as row R, refused at every stage today, and either answer to the owner's question is one edit of its review and verdict cells (self-test drives both). The flow-board before and after is owed at part B, the first part that changes a caller (see `## Figures`).
- Carry 1: part A supplies the stage-review answer (pending names what it waits on, not ready names its cause) through `classify --stage review`; the dispatch and minting path read it in part B (bus.sh) and the hand-fired reviewer meets it in part C (review_packet.py `build`). Not converted here.
- Carry 2: part A supplies the stage-verdict answer and the `red-inherited` cause; the confirm on the carried live head and the `signed-not-posted` state are part B. Not converted here.
- Carry 3: the three classify hooks become one with the callers they replace, parts B to D (design section 2 A, last bullet); built here it would have no reader.
- Carry 4: the packet's item-id and roster-ancestor handling is part C; the pre-flight head fetch, the train add and merge_pr.sh's stage-merge call are part D, which re-measures merge_pr.sh's 2026-11-16 exit first. Not converted here.

## Head

7784d14b2f72bc7a324cb04cba7afbf196476575, measured on origin/main 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 at 2026-12-02T18:04Z.

## Mutation proof

Each mutant was applied to a copy and the self-test run; restored after.
- `head_ready.py` `class_red`: `return INHERITED if main[name] == "red" else INTRODUCED` to `return INTRODUCED`: FAIL `class: red at head and at main's tip is inherited; green at main's tip is introduced` (`head_ready self-test: 12 checks, 1 failed`).
- `_holds` row R: drop `and n in f.named`: FAIL `A table: an inherited red not named in the body stays not ready under the flipped row R`.
- `_holds` conflict: `f.merge_state == "DIRTY"` to `False`: FAIL `conflict: DIRTY is not ready: conflict at every stage; green and clean is ready`.
- `class_red`: `if head in UNREAD_HEAD:` to `if False:`: FAIL `class: main unreadable, the name absent or cancelled at main, or the head cancelled, is unread; ...`.
- merge_train.py `Train.readiness`: `if reds or intro:` to `if True:` (main's tip read on a green head): FAIL `A classify --stage: a pending required context is WAIT rc 3 at review and GREEN rc 0 at verdict; a head with no red reads main's tip not at all` (`merge_train self-test: 858 checks, 1 failed`).
- `Train.readiness`: every required red classed `hr.INTRODUCED` in place of `class_red`: FAIL `A classify --stage: a required red also red at main's tip is classed inherited, RED rc 1 cause red-inherited (row R today); null: green at main's tip is introduced; main unreadable is unread`.

## Null control

The design's part A null control: a required red introduced by the head is not ready at every stage under both values of row R (`A table null: an introduced required red is not ready at every stage under both values of row R`, ok), and through the CLI the same red with main's tip green reads `cause: red-introduced`. The unmodified `classify` (no `--stage`) prints today's line: `A classify without --stage prints exactly today's line (no stage suffix)`, ok, and every pre-existing classify check in the merge_train self-test passes unchanged.

## Figures

- head_ready self-test, 12 checks, 0 failed: `python3 -I tools/audit/seat/head_ready.py --self-test`.
- merge_train self-test, 858 checks, 0 failed, 4 of them the new `A classify --stage` / `A classify without --stage` checks: `python3 -I tools/audit/seat/merge_train.py --self-test`.
- Mutants: 6 applied, 6 killed (the six under `## Mutation proof`; each line names the substitution and the failing check).
- Self-test wiring, 158 self-testing, 158 wired, 0 index gaps: `python3 -I tools/audit/seat/selftest_wiring.py --check`.
- `tests/closures.json`: `python3 tools/pr/ci_predict.py --apply-inert` added `tools/audit/seat/head_ready.py` to `tests/entities.py`'s inert reads.
- Agreement lane, 23 closure files, 23 covered, 0 missing: `python3 -I tools/policy/agreement_py.py --restore` (head_ready.py added to the wave-script restore list in governance.yml).
- Machinery ratchet target, refused at this head and identically at origin/main 5b5d86ff38 (`nonproduction_merges 453 <= 430 + band 5`, 296 merges past anchor b3831ff64eca): `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`, run at both trees; the count is main's merge window, which this diff does not move, so it is not repaired here.
- Read sets: `python3 tools/ci/selftest_scope.py record --step head-readiness` recorded the new step (files: `tools/audit/seat/head_ready.py`); `python3 tools/ci/selftest_scope.py record --step merge-train` re-recorded with no change to that step's entry.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: FULL` (reason: tools/ci/selftest_closures.json changes the gate itself); a gate file, left to CI.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Carry 0's flow-board yield and block shares (design F4) are not re-measured: the flow board and seat ledger live under the orchestrator host's state directory, unset in a cloud seat; the before and after are owed at part B, the first part that changes a caller.

## Red checks

- `governance / policy-docs` (its step `Refuse a window of merges past the machinery caps`; prepr's `machinery ratchet`): inherited from main, not introduced by this diff. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)` at this head and the same line, same counts, in a worktree at origin/main 5b5d86ff38; the count is main's merge window, which this diff does not move. Pull request #4012's re-anchor clears it. Cheaper detector: the same check already runs on every push to main, which is where this red was first readable; no cheaper one exists for a count only main's merges move.

## Forward-carry

none

## Friction

none
