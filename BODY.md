R11-INSTR-roster-queue, part 2 of 2 (carries 5-7 of the group's brief; carries 0-4 merged as #4036). Built in the shape of the approved design (design.md at 3cb893c130, `Design review: approve`).

Part 1 made the drain take the roster writer lease once per pass (`roster_queue.drain_pass`, `roster_lib.writer_lease(state, 0)`) and hold it to the pass's end. A pass is one batch (one lint, one push) and, when the batch fails, single ops started up to `ROSTER_PASS_BUDGET_S` (450 s) into the pass, each up to four lint-and-push tries; the beat kills the roster-drain row at its `timeout_s` (900 s, `beatd.jobs.json`), which releases the flock. `carry_fold.LEASE_WAIT_S` was still sized for one op ("two ops' worth", 600 s), so a fold reaching a long pass was refused (`REFUSED the roster writer lease ... still held`) while that pass still held the lease: the carry-5 stall came back as a refusal. The fold now waits 960 s, past the row's `timeout_s` plus a minute for the kill and the lease's 1 s poll, and the self-test reads the row from `beatd.jobs.json` and pins `LEASE_WAIT_S > timeout_s`. The writer-lease comment in `roster_lib.py` said the drain takes the lease per op and yields the rest of its pass; it now says once per pass, matching `roster_queue.py`'s and `beat_jobs.py`'s own docstrings.

Alternatives: the drain taking the lease per op and yielding between ops (carry 5's first form) undoes the design's one lease per pass and brings back per-op pushes; carry_fold enqueuing at the head of the queue (its second form) would put the fold behind the editor's queue validation and a pass's cadence (120 s) and needs a new head-insert verb in `roster_queue.py`. Waiting out one bounded pass is the smallest change that keeps one writer of record.

Carry 5: built here (ROSTER-PUSH-LEASE, the lease at the base and once per pass in #4036; the fold's wait now outlasts one whole pass, pinned against the roster-drain row's timeout_s)
Carry 6: dismissed (POSTMERGE-DERIVES-CARRY-MARKS reproduces no longer: `derive_marks` at the base, `postmerge.py --self-test` 42 checks 0 failed, its mutant `marks_by_index` killed by `(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text`, and `two_hits_taken` killed)
Carry 7: dismissed (the three sweep candidates reproduce no longer at the base: postmerge queues on a refused or raced sync, `postmerge.py --self-test` mutant `stage_not_queued` killed; a BLOCKED.md handoff-wip tip raises `OWED blocked-stop`, `orchestrator_tick.py --self-test` 410 checks 0 failed with `carry 14: a BLOCKED.md tip owes, naming topic, sha and Question line`; the drain lints once per pass, `roster_queue.py --self-test` 114 checks 0 failed with `(e) a pass of six ops is one write, so one lint gate (the write path lints once)`)

## Head

`a92e9058cd67f549eded867084771a3461ed9e21` is this PR's head, measured on a merge base of origin/main 9b6fd49b53 (2026-12-03T18:42Z UTC).

## Mutation proof

- The fix's revert, by hand (`mutant_run.py --list` draws no LINE_REVERT for the constant): `LEASE_WAIT_S = 960` back to `LEASE_WAIT_S = 600` in `tools/audit/seat/carry_fold.py`, then `python3 -I tools/audit/seat/carry_fold.py --self-test`: `FAIL LEASE_WAIT_S outlasts the roster-drain row's timeout_s: a pass holds the lease once, and at most until the beat kills it`, `carry_fold self-test: 12 checks, 1 failed`; restored, 12 checks 0 failed.
- The same check at the base (the test added first, the constant 600): 12 checks, 1 failed, that line.
- `mutant_run.py --diff $(git merge-base origin/main HEAD)...HEAD --cmd 'python3 -I tools/audit/seat/carry_fold.py --self-test'`: 3 SURVIVED, under `## Unpinned sites`.

## Null control

- A free lease still runs the fold once and a lease the drain holds past the wait still refuses it (`null control: a free lease runs the fold once`, `a lease the drain holds past the wait refuses the fold, nothing written`, both green before and after).
- The pin reads the drain row's own `timeout_s`: with the constant at 600 (the base) it is red, at 960 green; a timeout_s raised to 960 or more turns it red again.

## Figures

- `python3 -I tools/audit/seat/carry_fold.py --self-test`: base 600 s: 12 checks, 1 failed; head: 12 checks, 0 failed.
- `python3 -c 'import json; print([j["timeout_s"] for j in json.load(open("tools/audit/seat/beatd.jobs.json"))["jobs"] if j["name"]=="roster-drain"])'`: `[900]`; `beat_jobs.ROSTER_PASS_BUDGET_S` 450 (pinned at most half that by `beat_jobs_selftest.py`).
- `python3 -I tools/audit/seat/roster_lib.py --self-test`: 131 checks, 0 failed (comment-only change).
- Carry 6 and 7 re-measurements at the base, each `python3 -I tools/audit/seat/<file> --self-test`: postmerge.py 42 checks 0 failed; orchestrator_tick.py 410 checks 0 failed; roster_queue.py 114 checks 0 failed (check names above).
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` prints `MODE: FULL -- every test script runs, nothing is scoped out.`, reason `tools/ci/selftest_closures.json changes the gate itself` (the body-patch step re-record below); the full suite is CI's. Before that re-record, the two production files alone: `MODE: SCOPED -- 1 script(s) run, 37 scoped out.`, that script `tests/entities.py`: ALL 2856 ENTITY CHECKS PASSED.
- `tools/pr/prepr.sh` (`PREPR_SKIP_CLOSURES=1`) at 8744511557 refused one step, `ci predict`: `UNDER-SCOPED step body-patch: files misses ['tools/audit/seat/beatd.jobs.json']` (carry_fold's self-test now reads the row) and a `dirs misses ['tests/hastub']` note the merge base draws too; repaired by `python3 tools/ci/selftest_scope.py record --step body-patch`, after which `python3 tools/pr/ci_predict.py --only selftest-scope` prints `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b6fd49b53fa`. Every other step ok, `self-test` 576 passed 0 failed.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Sibling sites of the lease wait: `git grep -n "writer_lease" tools/audit/seat/ -- '*.py'` returns roster_lib.py (definition and self-test), roster_queue.py `drain_pass` (wait 0, the drain) and its self-test, carry_fold.py `leased` (its default `lease=roster_lib.writer_lease`, called with LEASE_WAIT_S: the one out-of-queue writer) and its self-test: carry_fold is the only waiter, closed here.

## Unpinned sites

- tools/audit/seat/carry_fold.py:45 `LEASE_WAIT_S = 961` survives: any value past the row's timeout_s meets the contract; the margin is a minute, the check pins the bound, not the literal. Carry: dismissed: a margin above a pinned bound
- tools/audit/seat/carry_fold.py:202 `>` to `>=` survives: equivalent unless LEASE_WAIT_S equals timeout_s exactly. Carry: dismissed: equivalent mutant at these values
- tools/audit/seat/carry_fold.py:200 STMT_DEL deletes the self-test check itself. Carry: dismissed: a self-test's own line

## Red checks

none

## Forward-carry

none

## Friction

none
