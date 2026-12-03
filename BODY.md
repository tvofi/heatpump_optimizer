R11-INSTR-roster-queue, part 1 of 2 (carries 0-4 of the group's brief; carries 5-7 are part 2). Built in the shape of the approved design (design.md at 3cb893c130, `Design review: approve` on design-verdict/R11-INSTR-roster-queue).

The roster drain is one keyed log with two op classes. `roster_queue.py` now owns the queue lifecycle that `beat_jobs.py`'s `roster_drain` held (done/refused/hold/line-count memories and the sticky shrink marker): the beat row calls one `roster_queue.py pass`, which runs every pending key through ONE `run --batch` (one lint, one push), gating ops first (`roster_edit.op_class`: set-stage, set-resume, set-after, append-group, set-field of `tree_gate` / `gates_finders`), under the writer lease taken once per pass. `run_queue` orders lines the same way, so the single-op fallback after a batch failure keeps the order. Each resolution is one JSONL record at once (`roster-applied.jsonl`, `roster-refused.jsonl` with the editor's reason), readable by `roster_queue.py status KEY`; the events line `ROSTER-REFUSED <key> <line> -- <reason>` carries the reason. `enqueue` runs `parse_line`, `replay_unsafe` and the editor's own refusal at the roster tip (`roster_edit.check_op`: a throwaway worktree, no lint, no push) before appending one `<op>  # key=K class=C by=SEAT at=UTC` line; a refusal is rc 2 with the reason and nothing appended. The shrink marker is gone: resolved keys are durable, a prune can only drop resolved lines, and only a pending legacy occurrence-keyed line waits for `rebaseline`. `fetch_origin` names its branches (`refspecs` refuses a glob); `fetch_target` fetches the ref, names the round branch from it, then fetches the branch. The editor gains `move-finding G1 G2 ISSUE`, `set-field kind` (validated against `roster_lib.KINDS`, the 21 words the r10 and r11 rosters carry) and `set-field tree_gate` (a relative path). `cloud_dispatch.dispatch_group` refuses, right after its roster read and with no override: a fixer for a finished group, any seat while a stage op for the group is queued and unapplied (`PENDING-STAGE`), and any seat while its `tree_gate` path is absent at origin/main. postmerge queues through the validated enqueue, keyed `postmerge_key(<merge sha>, <op>)`, which the older `# postmerge <sha>` lines parse to as well.

Carry 0: built here (3626 op lines, the keyed log with gating-first passes, one lint and one push per pass, no sticky shrink marker)
Carry 1: built here (refusals the queue could have made at once, enqueue validation with the editor's own refusal and a durable reason)
Carry 2: built here (ops done by hand today, move-finding, set-field kind and tree_gate, and the three dispatch refusals)
Carry 3: built here (S14-DRAIN-REFUSAL-NOT-DURABLE, applied and refused records apart, the reason in the events line and in status)
Carry 4: built here (POSTMERGE-STAGE-VIA-DRAIN, the queueing was at the base; postmerge now enqueues through validation, idempotent per merge and op)

## Head

70a25e7bd12194478b1e8eb466e39a40c421e8dd, measured on a merge base of origin/main 5b5d86ff38 (2026-12-02 UTC). `git merge-tree --write-tree origin/main HEAD` conflict-free at origin/main b622014654 (2026-12-02T20:47Z). `tools/pr/prepr.sh` at this head (`PREPR_SKIP_CLOSURES=1 MUTANT_IN_PLACE=1`, MUTANT_CMD the six touched modules' self-tests in parallel) refuses one step only, the machinery ratchet, which refuses origin/main itself identically (`## Red checks`).

## Mutation proof

Each mutant applied to the working tree, the named self-test run, restored (`/tmp` driver, one mutant at a time; 15 of 15 KILLED):

- class sort key (`gating_first` rank constant 1): `roster_queue.py --self-test` red, `run: moved main retried (the first op reaching the push called twice)`, `run: pushed + readback on append-carry`.
- enqueue's editor refusal skipped (`or None and check(`): red, `(b) enqueue refuses an append-group with an unknown after-group`, `(b) enqueue refuses a wire to an unknown group`.
- keyed done check (`pend = list(ents)`): red, `a resolved key is never re-run, a refusal never retried`, `records: applied keys carry class ...`.
- legacy shrink path (`shrank = False`): red, `(c) a prune with an occurrence-keyed line pending: one QUEUE-SHRANK line, that line waits`.
- refusal reason dropped: red, `(d) a refusal prints one EVENT line carrying its reason`, `(d) a refused key's status still prints its reason after a later applied pass`.
- refspec list globbed: red, `run --batch: a batch whose every op is refused reports each refused, no fallback` (and two more batch checks).
- `refspecs` glob refusal removed: red, `refspecs refuses a glob (null control for the spy)`.
- `check_op` not running the op: red, `(b) the editor's own reason: an unknown after-group ...`, `(b) enqueue refuses an append-group with an unknown after-group`.
- kind membership (`if False:`): `roster_edit.py --self-test` red, `set-field kind refuses a word outside roster_lib.KINDS`.
- move-finding finished destination: red, `move-finding: refused into a finished group`.
- op_class gate field: red, `op_class: stage, resume, after, new group and gate fields are gating; the rest bookkeeping`.
- tree_gate predicate (`return None`): `roster_lib.py --self-test` red, `tree_gate_unmet: an absent path is returned`.
- dispatch finished-fixer arm, PENDING-STAGE arm, tree_gate arm (each `if False:`): `cloud_dispatch.py --self-test` red, respectively `dispatch: a fixer for a done group is refused`, `dispatch: a group with a queued, unapplied set-stage is refused PENDING-STAGE, naming the op`, `dispatch: an unmet tree_gate is refused for every role`.

In-file mutant tables: `postmerge.py --self-test` kills `queue_unvalidated` and `no_idempotence_key` (new) beside its existing ones; `beat_jobs.py --self-test` kills `roster_event_dropped`, `roster_event_as_digest`, `roster_rc_silent`, `roster_no_queue_runs`, `roster_budget_over_timeout`. The beat table's 18 roster mutants on the removed drain body are deleted with it: their sites moved to roster_queue.py, whose self-test pins each behaviour (holds, HOLD-STALE, malformed hold, unterminated line, lease, kill mid-pass, CASCADE, unresolved op stays pending, shrink).

## Null control

- (a) a pass of only bookkeeping ops applies them in queue order on the batch and the single-op path (`(a) null control: bookkeeping alone applies in queue order on both paths`); with the class sort key mutated that check stays green and the gating checks go red.
- (b) a valid line appends exactly one terminated keyed line; the same key twice appends nothing.
- (d) an applied op prints no EVENT line; the beat's applied pass writes no events line.
- dispatch: a group with no finished stage, an applied queued stage op and no gate dispatches as before; a seat with no HPO_STATE_DIR says the queue was not read and does not refuse on it.
- tree_gate: a present path and no field are None; `gates` reads the same with and without a tree_gate.

## Figures

- Self-tests at the head, each `python3 -I tools/audit/seat/<file> --self-test`: roster_queue.py 107 checks 0 failed; roster_edit.py 326 checks 0 failed; roster_lib.py 130 checks 0 failed; cloud_dispatch.py 193 checks 0 failed; postmerge.py 42 checks 0 failed; roster_sync.py 98 checks 0 failed; state_docs.py all checks passed; beat_jobs.py 282 checks 0 failed.
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` prints `MODE: SCOPED -- 2 script(s) run, 35 scoped out`; `tests/doc_claims.py` ALL 449 checks PASSED; `tests/entities.py` ALL 2851 ENTITY CHECKS PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL` (the score reads no tools/audit/seat module).
- Kind vocabulary: `git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r1{0,1}-groups.json | python3 -c '<Counter of group["kind"]>'` at 36859d8ea8: r10 20 words plus 3 groups with none, r11 9 words, union 21 (`refactor` the one r11-only word); `roster_lib.KINDS` is that union.
- Carry 1's drain cost (refused share 14.0%, the 1.2 h set-resume wait) is NOT re-measured here: this cloud seat has no HPO_STATE_DIR. The enumerator now lands in the tree: `python3 -I tools/audit/seat/roster_queue.py stats --state $HPO_STATE_DIR` prints the refused share over resolved keys (the pre-key roster-done.json / roster-refused.json count) and the gating wait (median and max of resolved-at minus queued-at over gating keys); its self-test pins it on a fixture (`refused 1/4 = 25.0%`). The before figure is that command at the base state; the after figure is owed by the first drain passes on this code.
- `tools/pr/prepr.sh` at the head: `ci predict` ok, `CI PREDICT: no closures, fast, governance or instrument red predicted against 5b5d86ff383a`; `self-test` 576 passed, 0 failed; `pr-body` 0 errors; `claim files` byte-identical to origin/main; `merged structure` STRUCTURE RATCHET PASSED. Its first run predicted 8 reds, each repaired here: two LAYOUT references to the retired docs/decisions/ in a fixture path (moved), the r10_roster_ops_mutants H2 and Q2 anchors (re-anchored; `r10_roster_ops_mutants.py Q2 H2` kills both, `--self-test` 346 checks 0 failed), and three UNDER-SCOPED self-test steps (`python3 tools/ci/selftest_scope.py record --step cloud-dispatcher|post-merge-bookkeeping|roster-queue-runner`). `tests/entities.py` first caught `state_docs.py --self-test` stubbing the old one-argument `_fetch_once`; its stub takes the refs now, and roster_sync fetches its branch once when it is the base ref.
- Diff mutants (prepr, MUTANT_CMD the six touched modules' self-tests): 38 SURVIVED, every one in beat_jobs.py (12) or beat_jobs_selftest.py (26), whose self-test MUTANT_CMD did not run. The beat_jobs.py lines: `mutant_run.py --diff 5b5d86ff38...HEAD --path tools/audit/seat/beat_jobs.py --list` draws them at lines 403-418; each applied by hand to the working tree, `python3 -I tools/audit/seat/beat_jobs.py --self-test` run, restored: 12 of 12 KILLED (403/404 by `roster-drain null: no queue writes nothing and runs nothing`; 412/413 by `roster-drain: a refusal's events line carries its reason ...`; 414/415/418 and 416 `rc != 1` by `roster-drain: the pass's roster lines reach the digest ...`; 416/417 by `roster-drain: a pass that fails says so in the digest`; 405 and 410 crash the row). The beat_jobs_selftest.py lines are under `## Unpinned sites`.
- Sibling sites (design's command, `git grep -n 'roster-drain.queue\|write_roster(\|fetch_origin(\|fetch", "-q", "origin"' tools/audit/seat/` at the base): roster_edit.py `_fetch_once` glob, roster_queue.py run_queue and `_run_batch` lint-clone fetches: narrowed here; roster_edit.py `_on_origin` (one branch), `lint_gate` (main), roster_queue.py `refresh_lint` and `release_held` (main): already narrow; `fetch_origin` callers roster_edit main, write_roster, roster_queue batch, roster_sync: each names its branches here; the queue appender postmerge.py: through `enqueue` here; carry_fold.py: writes under the lease, R11-CARRY-FOLD-ARM's.

## Unpinned sites

- tools/audit/seat/beat_jobs_selftest.py, the 26 SURVIVED lines prepr lists (284-316, 1036, 1185): the self-test's own fixture and assertion lines, which no MUTANT_CMD that excludes the beat self-test can reach; each roster-drain assertion is itself killed by an in-file mutant of the row it pins (`roster_event_dropped`, `roster_event_as_digest`, `roster_rc_silent`, `roster_no_queue_runs`, `roster_budget_over_timeout`, all `killed by` in `beat_jobs.py --self-test`). Lines 1036 and 1185 are the mutant table's own entries. Carry: dismissed: a self-test's own lines, pinned by the in-file mutant table that drives them

## Red checks

- governance / policy-docs (predicted, prepr's `machinery ratchet`): `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc 1; with `--head origin/main` (b622014654, this diff absent) it prints the same FAIL line, rc 1. The cause is main's merge history, not this diff; the cheaper detector exists and ran: prepr's own step, before any push, at no added standing cost. The payment named by the ratchet (production merges, an earned exemption, or an owner raise) is the orchestrator's and the owner's, not this seat's.

## Forward-carry

- The two drain figures (refused share, gating wait) are owed after this merge from the live state: `roster_queue.py stats` at the orchestrator's HPO_STATE_DIR, before the first pass on this code and after a day of passes. Carry: R11-CARRY-BEAT-RECORD
- `cloud_dispatch` now refuses PENDING-STAGE for a group with a queued, unapplied set-stage or set-resume --field stage: a dispatch path that queues its own stage op before dispatching must dispatch first or wait for the pass. Carry: R11-CARRY-BEAT-RECORD

## Friction

none
