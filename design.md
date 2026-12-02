# Design note: R11-INSTR-roster-queue

Designer seat, size L. Base: origin/main at 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc. After: none, so no predecessor handoff head; the code was read at that base only.

## Owning seam

Two concerns, each with an existing single owner; neither is split:

- **Queue lifecycle** (enqueue, keys, classes, pass order, refusal records, baseline): `tools/audit/seat/roster_queue.py`. Today the lifecycle is split between it and `roster_drain` in `tools/audit/seat/beat_jobs.py` (occurrence keys, shrink marker, done/refused sets: beat_jobs.py:419-506). The design moves that state into roster_queue.py; beat_jobs.py keeps only the beat row that calls one pass.
- **Op semantics** (what an op does, whether it is refused, its class): `tools/audit/seat/roster_edit.py`, unchanged as owner. The new ops and the op-class table land there, because the editor is the only place that knows what an op touches.
- Callers only: beat_jobs.py, `tools/audit/seat/postmerge.py`, `tools/audit/seat/carry_fold.py`, `tools/audit/seat/orchestrator_tick.py` (dispatch), `tools/audit/seat/roster_sync.py`.

`tests/seam_map.json` maps coordinator methods only and names none of these files, so it neither confirms nor contradicts the split; this is a seam assignment by the step-17 rule (the module holding the state owns the change).

## Shape

**Keyed log.** The queue file stays one append-only text file (`roster-drain.queue`), so a reader with `tail` still works. A line appended through the new enqueue verb carries a trailing comment key: `<op line>  # key=<id> class=<gating|bookkeeping> by=<seat>`. The id is the caller's idempotence key (postmerge: the merge sha plus op, as `enqueue` already builds at postmerge.py:128) or a fresh one. A legacy unkeyed line keeps today's occurrence key, so the switch needs no queue rewrite.

**Enqueue validates.** A new enqueue verb of roster_queue.py runs, before appending, `parse_line`, `replay_unsafe`, then the editor's `parse_op` and `make_edit` applied to the roster at the fetched roster-branch tip (no lint, no push). An op the editor would refuse there (unknown group, unknown after-group, a shared file without `--reason`, mark-carry by index, a `--match` hitting zero or two carries) is refused at once with rc 2 and the editor's reason on stderr; nothing is appended. postmerge.py's `enqueue` and every hand-queued line go through it. Ops whose refusal depends on a state that can change before the pass (a stage gate) are still checked again at apply time.

**Two classes.** roster_edit.py gains one table mapping each op name to gating or bookkeeping. Gating: set-stage, set-resume, set-after, append-group, set-field of the gate field or `gates_finders`. Bookkeeping: everything else (mark-carry, append-carry, drop-carry, wire/unwire, edit-brief, set-size, set-price, set-files, set-source, other set-field). The class written on the line is informational; the table decides.

**Pass, not op.** `roster_drain` calls one pass verb of roster_queue.py per beat. The pass: reads pending keys; orders gating ops first, then bookkeeping, FIFO within each class (a hold line keeps its place in its class); applies them with the existing `_run_batch` (one worktree, `batch_edit`, ONE lint, ONE push, roster_queue.py:303-372). A batch-level failure falls back to the single-op path in the same order, gating first, under `ROSTER_PASS_BUDGET_S`. The writer lease (`roster_lib.writer_lease`) is taken once per pass, not per op.

**Durable refusal.** Applied and refused records move from beat_jobs' memory files to two append-only JSONL files under the drain state dir, one per resolved key: key, line, class, by, queued-at, resolved-at, and for a refusal the editor's reason (`refusal_tail`). A status verb prints a key's record; the seat that queued reads its own refusal by key. The `ROSTER-REFUSED` events line (beat_jobs.py:441-443) gains the reason.

**Shrink is a verb.** Because done and refused are keyed, a pruned queue loses only resolved lines and cannot re-run anything; the line-count comparison and the sticky marker (beat_jobs.py:435-440) go. A rebaseline verb records the queue's line count and key set at the moment of a deliberate prune; a pass that finds a pending key missing from the queue without a baseline naming it prints one line and continues. A legacy (occurrence-keyed) line still needs the count check while any remain; the verb converts them.

**Fetch narrows.** `fetch_origin` (roster_edit.py:1174) fetches `main` and the roster branch only (`roster_target`'s branch), not `refs/heads/*`. All four callers (roster_edit main and write_roster, roster_queue batch, roster_sync) need only those two refs.

**New ops** in roster_edit.py: move-finding (unwire an issue from group A and wire it to group B in one edit, refusing when A lacks it or B is closing); `kind` added to `SET_FIELDS`, enumerated over the values the live roster carries (instrument, production, policy); a gate field set by set-field whose value is a tree path, read by `roster_lib.gates` so that orchestrator_tick.py refuses a dispatch while `origin/main:<path>` is absent (the hold grammar of the drain, moved to the dispatch).

**Stage before dispatch.** postmerge.py already queues the stage op only when roster_sync's direct push fails (postmerge.py:166), and queues derived marks always. With classes, that stage op applies in the next pass ahead of any bookkeeping. To close the remaining window, orchestrator_tick.py asks roster_queue.py for pending gating ops before dispatching a group and refuses one with a pending set-stage (one `PENDING-STAGE <group>` line), instead of reading a stage the merge has not moved yet.

```
postmerge --roster_sync push--> roster branch      (direct, as today)
   \ lost race --enqueue(validate)--> queue  --refused now--> caller rc 2 + reason
beat --pass--> roster_queue: gating, then bookkeeping --batch: 1 lint, 1 push--> roster branch
                     \--> applied.jsonl / refused.jsonl (+events line with reason)
orchestrator_tick --pending gating for G?--> roster_queue --yes--> PENDING-STAGE G, no dispatch
```

**Invariants kept.** A queued line is never retried after a refusal. A replay of a killed pass re-runs at most its batch, which the round-trip rule makes byte-identical (write_roster's no-op path). Never a force push. Lint is still from a fresh origin/main, once per pass. carry_fold keeps the lease.

## Alternatives

- **Two queue files, one per class.** Lost: every writer must classify (four writers, one table duplicated), and a hold's position is lost across files; the class belongs to the op, which the editor owns.
- **Priority by caller, not by op** (postmerge lines first). Lost: a hand-queued set-resume (the 1.2 h wait in carry 0) comes from a seat, not postmerge; only the op knows it gates.
- **Keep per-op drain, cache the lint by roster hash.** Lost: lint input is the roster after each op, so every op's hash differs; no hit.
- **carry_fold enqueues at the head** (carry 5's other form). Lost: the lease already exists at main (carry_fold.py:41,46) and a pass now holds it for one push, not N.

## Sibling sites

`git grep -n "roster-drain.queue\|write_roster(\|fetch_origin(\|roster_edit.py.*--push" tools/` at the base: one queue appender (postmerge.py:130), write_roster callers in roster_edit, roster_queue, roster_sync; fetch_origin callers at roster_edit.py:1373,1611, roster_queue.py:348, roster_sync.py:646. carry_fold.py writes directly under the lease and is out of scope (deferred to R11-CARRY-FOLD-ARM, its owner). Each other site is covered above.

## Evidence plan, by file

- roster_queue.py `--self-test` (failing first): (a) a pass over [5 bookkeeping, 1 set-resume] applies the set-resume first; **null control**: a pass of bookkeeping only applies in queue order, identical with the fix reverted; (b) enqueue of a mark-carry by index, an append-group naming an unknown after-group, and a malformed line each exit 2 with a reason and leave the queue byte-identical; a valid line appends exactly one terminated line; (c) a pruned queue drains its remaining keys and prints no shrink line; (d) a refused key's status prints its reason after a later applied pass; (e) a spy on `lint_gate` counts exactly one call per pass of N ops.
- beat_jobs.py's self-test (beat_jobs_selftest.py): the drain row runs one pass and writes the reason in its events line.
- roster_edit.py `--self-test`: move-finding, set-field kind (refuses an unlisted value), the gate field; a spy on the fetch command asserts two refspecs.
- postmerge.py `--self-test`: its queued lines pass the enqueue validation; carry 4 (v)'s #3447 replay stays green.
- orchestrator_tick.py's self-test: a group with a pending set-stage is not dispatched; null control: none pending, dispatched.
- **Mutation targets**: the class sort key in the pass; the enqueue call to the editor's refusal; the keyed done check (back to occurrence count); the fetch refspec list.
- **Before/after figures** from the drain's own state: refused share = refused keys over resolved keys (roster-refused.json and roster-done.json before; the two JSONL files after); gating wait = resolved-at minus queued-at for gating keys (before: the events and digest timestamps). This cloud seat has no `HPO_STATE_DIR`, so no figure here was re-measured.
- Goldens: none move; both claim files stay byte-identical.

## Hot files, serial position, carries

Files: roster_queue.py, roster_edit.py, beat_jobs.py, postmerge.py, orchestrator_tick.py, roster_lib.py, beat_jobs_selftest.py. beat_jobs.py and postmerge.py are R11-CARRY-BEAT-RECORD's next; it follows this group, so this group merges first. beat_jobs.py is also R11-CARRY-PLAN-PAGE's and carry_fold.py R11-CARRY-FOLD-ARM's, both deferred: neither may run concurrently with this fixer. roster_edit.py is large; a structure budget over it may bind, and the fixer pays by moving the drain state out of beat_jobs.py before any raise is asked. No pinned grader in a restoring job is known to register these self-tests; the fixer confirms before choosing no p1/p2 split.

Carries owed, at the base (to be re-measured from the drain state at the fixer's merge base, dismissed with the number where they no longer reproduce):
- Carry 0, 1, 2, 7: built by this design.
- Carry 3: at the base already built in part (a refusal writes an events line and a separate refused set, beat_jobs.py:420-443); the reason is still lost. Built here by the durable refusal record.
- Carry 4: at the base already built (postmerge.py:159-183 queues on a failed sync, keyed per merge sha). Remaining: the queued line passes enqueue validation.
- Carry 5: at the base already built (writer lease, carry_fold 600 s wait). Remaining: lease per pass. Likely dismissed with the measured fold wait.
- Carry 6: at the base already built (`derive_marks`, postmerge.py:93). Likely dismissed with its self-test as the number.

## Notes for the fixer

- The occurrence key and the new id coexist until no legacy line is pending; a mutant that drops the legacy path must fail (c). Carry: R11-INSTR-roster-queue
- `_run_batch` falls back by recursing into `run_queue` in file order (roster_queue.py:363-366); the fallback must keep the gating-first order or test (a) passes only on the happy path. Carry: R11-INSTR-roster-queue
- `roster_lib.gates` was not read by this seat; confirm what it reads before adding the gate field to it. Carry: R11-INSTR-roster-queue
