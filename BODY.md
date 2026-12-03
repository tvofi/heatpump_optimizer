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

`eb678d7f5beab20fe2bc92c38a519d3ffbb28e7f` is this PR's head, measured on origin/main 9efc23202f2172208c822244580df78b2944b06b at 2026-12-03T10:01Z: it adds one commit over `46cbc12b7e8afcde47abaea950c79f27a2154e4f` (the orchestrator's merge of main into `7dfb514ec0`, no resolution) that touches only tools/audit/seat/merge_train.py's self-test: four `classify --stage` checks, one per `Train.readiness` mutant fix review 4027 found surviving at `7dfb514ec0`, and a `headRefOid,mergeStateStatus` answer in the P345 `owed_cli` fixture so `Train.readiness` can read #3045's shape. Production code is unchanged.

`7dfb514ec0deaeb1b2b960409c385406fa02856f` is this PR's head: it adds one commit over `e7bae7027971fb623b79671f8505d035f28155f5` that touches only tests/closure.py (one INERT_EXCEPT entry) and tests/closures.json (the re-recorded closure of tests/entities.py); the reviewed code is unchanged.

`e7bae7027971fb623b79671f8505d035f28155f5` merges main `7c9ffb6` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`7d77c43a0f71255975218eddec2312ba7fcb8887` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

7784d14b2f72bc7a324cb04cba7afbf196476575, measured on origin/main 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 at 2026-12-02T18:04Z.

## Mutation proof

Each mutant was applied to a copy and the self-test run; restored after.
- `head_ready.py` `class_red`: `return INHERITED if main[name] == "red" else INTRODUCED` to `return INTRODUCED`: FAIL `class: red at head and at main's tip is inherited; green at main's tip is introduced` (`head_ready self-test: 12 checks, 1 failed`).
- `_holds` row R: drop `and n in f.named`: FAIL `A table: an inherited red not named in the body stays not ready under the flipped row R`.
- `_holds` conflict: `f.merge_state == "DIRTY"` to `False`: FAIL `conflict: DIRTY is not ready: conflict at every stage; green and clean is ready`.
- `class_red`: `if head in UNREAD_HEAD:` to `if False:`: FAIL `class: main unreadable, the name absent or cancelled at main, or the head cancelled, is unread; ...`.
- merge_train.py `Train.readiness`: `if reds or intro:` to `if True:` (main's tip read on a green head): FAIL `A classify --stage: a pending required context is WAIT rc 3 at review and GREEN rc 0 at verdict; a head with no red reads main's tip not at all` (`merge_train self-test: 858 checks, 1 failed`).
- `Train.readiness` :2479 `required_reds[SELFTESTS] = hr.INTRODUCED` to `pass` (selftests-intro-dropped): FAIL `A classify --stage: a governance / instrument-self-tests step the head made red is a required red classed introduced, RED rc 1 cause red-introduced, though the job is not a required context; null: the job green is GREEN rc 0`.
- `Train.readiness` :2494 `((SELFTESTS,) if intro is None else ())` to `()` (intro-pending-dropped): FAIL `A classify --stage: a head whose governance / instrument-self-tests job still runs waits on it, WAIT rc 3 naming it, though every required context is green (null: the job green is GREEN rc 0, above)`.
- `classify_cmd` :751 `if ans.cause == "approval"` to `if False` (approval-word-dropped): FAIL `A classify --stage: #3045's shape (P345 row 1) answers APPROVAL-OWED rc 4 cause approval at a stage too, never RED`.
- `Train.readiness` :2473 `if c.get("status") == "completed"` to `if True` (main-incomplete): FAIL `A classify --stage: main's tip is read from its completed runs alone, so a re-run still in flight after a red does not hide it: the head's red is inherited, cause red-inherited`.
- Each of these four ran in its own worktree at this head with only the one substitution applied; each self-test prints `merge_train self-test: 862 checks, 1 failed`, the one failure the check named, and the unmutated copy prints `862 checks, 0 failed`.
- `Train.readiness`: every required red classed `hr.INTRODUCED` in place of `class_red`: FAIL `A classify --stage: a required red also red at main's tip is classed inherited, RED rc 1 cause red-inherited (row R today); null: green at main's tip is introduced; main unreadable is unread`.

## Null control

The design's part A null control: a required red introduced by the head is not ready at every stage under both values of row R (`A table null: an introduced required red is not ready at every stage under both values of row R`, ok), and through the CLI the same red with main's tip green reads `cause: red-introduced`. The unmodified `classify` (no `--stage`) prints today's line: `A classify without --stage prints exactly today's line (no stage suffix)`, ok, and every pre-existing classify check in the merge_train self-test passes unchanged.

## Figures

- head_ready self-test, 12 checks, 0 failed: `python3 -I tools/audit/seat/head_ready.py --self-test`.
- merge_train self-test, 862 checks, 0 failed, 8 of them the new `A classify --stage` / `A classify without --stage` checks: `python3 -I tools/audit/seat/merge_train.py --self-test`.
- Mutants: 10 applied, 10 killed (the ten under `## Mutation proof`; each line names the substitution and the failing check).
- Self-test wiring, 158 self-testing, 158 wired, 0 index gaps: `python3 -I tools/audit/seat/selftest_wiring.py --check`.
- `tests/closures.json`: `python3 tools/pr/ci_predict.py --apply-inert` added `tools/audit/seat/head_ready.py` to `tests/entities.py`'s inert reads.
- Agreement lane, 23 closure files, 23 covered, 0 missing: `python3 -I tools/policy/agreement_py.py --restore` (head_ready.py added to the wave-script restore list in governance.yml).
- Machinery ratchet target, refused at this head and identically at origin/main 5b5d86ff38 (`nonproduction_merges 453 <= 430 + band 5`, 296 merges past anchor b3831ff64eca): `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`, run at both trees; the count is main's merge window, which this diff does not move, so it is not repaired here.
- Read sets: `python3 tools/ci/selftest_scope.py record --step head-readiness` recorded the new step (files: `tools/audit/seat/head_ready.py`); `python3 tools/ci/selftest_scope.py record --step merge-train` re-recorded with no change to that step's entry.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: FULL` (reason: tests/closure.py changes the gate itself); a gate file, left to CI. This head's own delta, `--diff 46cbc12b7e`, prints `MODE: SCOPED -- 2 script(s) run, 36 scoped out` (tests/doc_claims.py, tests/entities.py): run locally: `tests/doc_claims.py` prints `ALL 449 checks PASSED`; `tests/entities.py` prints `1 of 2853 ENTITY CHECKS FAILED`, the one failure `a measured script's late-writing descendant is waited for, not recorded as nodata`, a timing check of coverage_tree.sh's descendant wait that reads no file this delta changes, failed on a host at load average 50 to 110; CI's `tests / fast` passed entities.py at `46cbc12b7e`, whose tree differs from this head only in merge_train.py.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Prepr at this head, `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: every step ok (pr-body 0 errors, figures 12 resolved, ci predict: no closures, fast, governance or instrument red predicted, machinery ratchet ok `nonproduction_merges 452 <= 454 + band 5`) but one: prepr.sh's own self-test, `574 passed, 2 failed` (`an ancestry no commit of which carries any check run skips, never refuses` and its boundary-line arm). This branch does not change tools/pr/prepr.sh, and CI's `pr-contract / pr-contract`, which runs that self-test, passed at `46cbc12b7e` with the same file; the two arms are left to CI.
- Self-test wiring at this head: `selftest_wiring: 0 index gap(s)` (`python3 -I tools/audit/seat/selftest_wiring.py --check`).
- Carry 0's flow-board yield and block shares (design F4) are not re-measured: the flow board and seat ledger live under the orchestrator host's state directory, unset in a cloud seat; the before and after are owed at part B, the first part that changes a caller.

## Red checks

- `governance / policy-docs` (its step `Refuse a window of merges past the machinery caps`; prepr's `machinery ratchet`): inherited from main, not introduced by this diff. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)` at this head and the same line, same counts, in a worktree at origin/main 5b5d86ff38; the count is main's merge window, which this diff does not move. Pull request #4012's re-anchor clears it. Cheaper detector: the same check already runs on every push to main, which is where this red was first readable; no cheaper one exists for a count only main's merges move.
- `gate` (its step `Judge this head`): red only because `governance / policy-docs` is red at this head; that check fails on `FAIL target nonproduction_merges 453 <= 430 + band 5`, inherited from main and cleared by #4012, answered in the line above. No other check feeds the gate verdict. No cheaper detector exists than the check that already fired.
- `tests / closures` (UNDER-SCOPED: tests/entities.py reads tools/audit/seat/head_ready.py) and `tests / closures-autofix` (INERT and read, AUTOFIX: skip-merge-failed): repaired by this head. `tools/audit/seat/head_ready.py` is added to `INERT_EXCEPT` in tests/closure.py (the `tools/audit/seat/` prefix stays INERT, as for topic_grammar.py) and `./tests/derive_closures.sh --single tests/entities.py` re-recorded the closure, which now lists it under tests/entities.py; `python3 tests/closure.py check --in-dir D --partial` prints `committed closures cover every file this run touched`. Cause: this diff's merge_train.py imports head_ready.py, which tests/entities.py loads, and the file sat inside the INERT prefix; prepr's closure step predicts it only where a recording runs, which a Darwin seat leaves to CI.
- `tests / nightly-status`: it reads the Nightly workflow's run conclusions (Actions metadata), not this tree; this diff changes no file that job reads, and it was red before this commit. Its own cause was not diagnosed here.
- `pr-contract`: red only because this section did not name `tests / closures`; it does now.

## Forward-carry

none

## Friction

none



