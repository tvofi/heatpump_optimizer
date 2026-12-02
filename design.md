# Design note: R11-INSTR-roster-queue (revision 2)

Designer seat, size L. Base: origin/main at 5b5d86ff383a44e8cb40b7a95c56aad619d40c66. After: none, so there is no predecessor handoff head. This revision answers `Design review: revise ac0a202f9b` (design-verdict/R11-INSTR-roster-queue 5b2fbeed75). The verdict read the code at 95e30c6d40. `git diff --stat 95e30c6d40 5b5d86ff -- tools/audit/seat/ tools/plan/` prints nothing, so every line number in the verdict and in this note holds at this base. Roster figures are read at handoff/audit-r11-roster e0e5258aa3.

## Answers to the verdict

1. **The dispatch refusals now live in cloud_dispatch.py**, the module that writes a dispatch. orchestrator_tick.py leaves Files and gets no arm: R11-CARRY-TICK-OWED adopts "no new arm, ever" for it. The refusals are in "Stage before dispatch" below.
2. **The gate field gets its own predicate.** It is not `roster_lib.gates`, which stays the after-edge predicate over `resume.stage` and is not changed. The field and how it relates to `owner_gate` are in "New ops" below.
3. **The kind vocabulary goes into roster_lib's registry** and is derived from the live rosters. It is no longer a three-value enum in roster_edit.py. See "New ops" below.
4. **roster_queue.py:271 and :346 are named and narrowed.** They are in "Fetch narrows" and "Sibling sites" below, and the refspec spy covers them.
5. **Overlap decision:** this group's hot-file overlaps are declared in the last section, and the order between groups is left to the orchestrator.

## Owning seam

- **Queue lifecycle** (enqueue, keys, classes, pass order, refusal records, baseline) is owned by `tools/audit/seat/roster_queue.py`. Today that state is split with `roster_drain` (beat_jobs.py:419-506: the done, refused, hold and queue-lines memories and the shrink marker at :435-440). The design moves it into roster_queue.py. beat_jobs.py keeps only the beat row, which calls one pass.
- **Op semantics** (the ops, refusal rules and op classes) are owned by `tools/audit/seat/roster_edit.py`.
- **Roster vocabulary and predicates** are owned by `tools/audit/seat/roster_lib.py`, which already holds the stage registry (`STAGE_KIND`, roster_lib.py:48) and the after-edge predicate.
- **Callers only:** beat_jobs.py, `tools/audit/seat/postmerge.py`, `tools/audit/seat/roster_sync.py`, and `tools/audit/seat/cloud_dispatch.py`. cloud_dispatch.py only calls a roster_lib predicate and a roster_queue reader; it owns no queue state.

## Shape

**Keyed log.** `roster-drain.queue` stays one append-only text file. A line added through the new enqueue verb carries a trailing comment: `<op>  # key=<id> class=<gating|bookkeeping> by=<seat>`. One parser reads three forms:
- a line with a `key=` comment uses that key;
- a legacy postmerge line with `  # postmerge <sha>` (postmerge.py:128) uses that sha;
- an unkeyed legacy line keeps today's occurrence key.

**Enqueue validates.** Before appending, the enqueue verb runs `parse_line` (roster_queue.py:177) and `replay_unsafe` (:199). It then runs the editor's `parse_op` (roster_edit.py:1446) and `make_edit` against the roster at the roster-branch tip, without lint or push. An op the editor would refuse is refused at once with rc 2 and the editor's reason, and nothing is appended. Examples are an unknown group or after-group, a shared file without `--reason`, a mark-carry by index, and a `--match` that hits zero or two carries. postmerge.py's enqueue and every hand-queued line go through this verb. A refusal that depends on state that can change before the pass is checked again when the op is applied.

**Two classes.** roster_edit.py gets one table that maps each op name to its class:
- **gating:** set-stage, set-resume, set-after, append-group, and set-field of the gate field or `gates_finders`;
- **bookkeeping:** every other op in the parser's choices (roster_edit.py:1394-1398), plus the new move-finding op.

The table decides the class; the class written on the queue line is only informational.

**Pass, not op.** `roster_drain` calls one pass verb. A pass:
1. orders pending keys gating first, then bookkeeping, keeping queue order within each class;
2. applies them through `_run_batch` (roster_queue.py:303) with one worktree, one lint and one push;
3. on a batch failure, falls back to single ops in the same class order. The fallback today recurses into `run_queue` in file order, and that order must change.

The writer lease (`roster_lib.writer_lease`) is taken once per pass.

**Durable refusal.** Applied and refused records go to two append-only JSONL files in the drain state directory, one record per key. Each holds the key, line, class, queuing seat, queued-at and resolved-at, and a refusal also holds the editor's reason (`refusal_tail`). A status verb prints the record for a key. The `ROSTER-REFUSED` events line (beat_jobs.py:441-443) gains the reason.

**Shrink is a verb.** Done and refused are now keyed, so a pruned queue can only lose resolved lines. The line-count shrink marker (`roster-shrank.json`) goes. A rebaseline verb records a deliberate prune. A pending key missing from the queue without a baseline prints one line, and the pass continues. The count check stays only while legacy occurrence-keyed lines are still pending.

**Fetch narrows.** `fetch_origin` (roster_edit.py:1174) takes the branch names to fetch and fetches each with its own `+refs/heads/X:refs/remotes/origin/X` refspec in one git call. The lock-race retry is unchanged.

`roster_target` (:1191) derives the round branch from the roster at `origin/<ref>`, so the ref has to be fetched before the branch is known. A new roster_edit helper therefore does three steps and returns the (ref, branch) pair:
1. fetch the ref;
2. resolve the branch with `roster_target`;
3. fetch the branch.

Every fetch on the drain's path uses this helper or names its refs:
- roster_edit main (:1611): the helper;
- write_roster (:1373), which already knows its branch: that branch only;
- roster_queue.py run_queue (:271): the helper;
- the batch edit checkout (:348): the helper;
- the lint clone (:346): main only;
- roster_sync (:646): fetch the ref, then `target`, then the branch.

**New ops** in roster_edit.py:
- **move-finding G1 G2 ISSUE** unwires the issue from G1 and wires it to G2 in one edit. It refuses when G1 does not hold the issue or G2's stage is finished.
- **kind is added to `SET_FIELDS`** (roster_edit.py:464) and validated against a new kind tuple in roster_lib.py, placed next to `STAGE_KIND` under the R10-N-vocabulary-drift rule. The fixer derives the tuple at their merge base from every value `wave-r10-groups.json` and `wave-r11-groups.json` carry, using `git show origin/handoff/audit-r11-roster:<file> | python3 -c '<Counter of group["kind"]>'`. It must include every value code reads: `owner-step` (roster_lib.py:601), `bug` (:991, scorecard.py:171), `hotfix` (scorecard.py:171) and `doc` (tools/plan/replan.py:262). At e0e5258aa3 the two rosters carry 22 distinct values (r10's 21 plus `refactor`; r10 also has 3 groups with no kind). Clearing the field with `-` stays legal.
- **A gate field named `tree_gate`**, set by set-field. Its value is a repository path that must exist on origin/main before the group may be dispatched (the gate asked for on 2026-11-15, carry 2). It is a **sibling of `owner_gate`, not a replacement**:
  - `owner_gate` is free text about a human decision. `gate_kind` classifies it (roster_lib.py:651-665), and the tick displays it (orchestrator_tick.py:2569). No program can verify it.
  - `tree_gate` is checked mechanically. A group may carry both, and set-field refuses a `tree_gate` value that is not a relative path.
  - A new roster_lib predicate takes the group and a path-exists reader, and returns the unmet path or None. Only cloud_dispatch.py calls it. `roster_lib.gates` and its readers do not change, so a gated group holds back no dependent.

**Stage before dispatch.** `dispatch_group` (cloud_dispatch.py:663) reads the group from the roster (:680-690). Right after that read it refuses in three cases:
- **a fixer for a group whose stage is in `FINISHED_STAGES`** (the 2026-11-28 re-dispatch of merged work);
- **any role for a group with a pending gating set-stage in the drain queue.** A roster_queue reader returns the pending gating ops for the group; the reason is one PENDING-STAGE line naming the queued op;
- **any role for a group whose `tree_gate` path is absent at origin/main**, read with `git cat-file -e`.

An existing `--design-exempt`-style override is not extended to these refusals. If the queue file cannot be read (no state directory, for example a cloud seat), the dispatch prints one line saying it was not read and does not refuse on that check. With gating ops first in each pass, a merge's set-stage is on the roster within one pass.

```
postmerge --roster_sync push--> roster branch            (direct, as today)
   \ lost race --enqueue(validate)--> queue | refused now --> rc 2 + reason
beat --pass--> roster_queue: gating, then bookkeeping --1 lint, 1 push--> roster branch
                     \--> applied.jsonl / refused.jsonl (+ events line with reason)
cloud_dispatch --stage finished? pending set-stage? tree_gate unmet?--> refuse, no ref published
```

**Invariants kept:**
- A refused line is never retried.
- A replayed killed pass re-runs at most its batch, and that replay is byte-identical.
- There is never a force push.
- The lint runs once per pass from a fresh origin/main.
- carry_fold keeps the lease.

## Alternatives

- **Two queue files, one per class.** Rejected: every writer would have to classify ops, so the table would be duplicated four times, and a hold line would lose its position.
- **Priority by caller.** Rejected: the 1.2 h set-resume in carry 0 was queued by a seat, not by postmerge.
- **Cache the lint by roster hash.** Rejected: every op changes the hash, so the cache never hits.
- **Fold `tree_gate` into `roster_lib.gates`.** Rejected: it needs git, and it would hold back every dependent in the eight readers the verdict lists.
- **Refuse in orchestrator_tick.py.** Rejected: the tick does not write a dispatch, so cloud_dispatch would still re-dispatch merged work.

## Sibling sites

Command: `git grep -n "roster-drain.queue\|write_roster(\|fetch_origin(\|fetch\", \"-q\", \"origin\"\|\"fetch\", \"-q\", \"origin\"" tools/audit/seat/`.
- **Fetches of every head on the drain path,** all narrowed above: roster_edit.py:1161 (in `_fetch_once`), roster_queue.py:271 and roster_queue.py:346.
- **Fetches that are already narrow:** roster_edit.py:1109 (one branch), roster_edit.py:1244 (main), roster_queue.py:379, :387 and :481 (main).
- **Callers of `fetch_origin`:** roster_edit.py:1373 and :1611, roster_queue.py:348, roster_sync.py:646.
- **Queue appender:** one, postmerge.py:130.
- **Out of scope:** carry_fold.py writes directly under the lease; it belongs to R11-CARRY-FOLD-ARM.
- **Dispatch writers:** cloud_dispatch.py's `dispatch_group` is the only one. bus.sh dispatch calls it.

## Evidence plan, by file

Each test below must fail before the fix.

- **roster_queue.py `--self-test`:**
  - (a) A pass over 5 bookkeeping ops and 1 set-resume applies the set-resume first, on both the batch path and the fallback path. **Null control:** a pass holding only bookkeeping ops applies them in queue order, the same with the fix reverted.
  - (b) Enqueuing a mark-carry by index, an append-group with an unknown after-group, or a malformed line exits 2 with a reason and leaves the queue byte-identical. A valid line appends exactly one terminated line.
  - (c) A pruned queue drains with no shrink line.
  - (d) A refused key's status still prints its reason after a later applied pass.
  - (e) A spy on `lint_gate` counts one call per pass.
  - (f) Item n1: mark-carry lines and a set-stage done in one pass end at done on both paths.
  - (g) Item n2: `# postmerge <sha>` and `# key=` lines for the same merge parse to one key.
- **Refspec spy:** a spy on subprocess records every `git fetch` on the paths of run_queue, `_run_batch`, write_roster, roster_edit main and roster_sync. It asserts that no refspec names `refs/heads/*` and that each names only main or the roster branch.
- **roster_edit.py `--self-test`:**
  - move-finding;
  - set-field kind accepts `bug` and `owner-step` and refuses a value outside the roster_lib tuple;
  - `tree_gate` accepts a relative path and refuses an absolute one.
- **roster_lib.py self-test:** the `tree_gate` predicate with a stubbed reader. An absent path returns that path; a present path or no field returns None (null control). `gates` is unchanged for a group that has `tree_gate`.
- **cloud_dispatch.py `--self-test`**, in the `_group_checks` set (cloud_dispatch.py:799):
  - a fixer for a done group is refused;
  - a group with a queued set-stage is refused with PENDING-STAGE;
  - an unmet `tree_gate` is refused;
  - **null control:** none of the three holds, and the group is dispatched as today.
- **beat_jobs_selftest.py:** the drain row runs one pass and its events line carries the reason.
- **postmerge.py `--self-test`:** the lines it queues pass enqueue validation, and carry 4 (v)'s #3447 replay stays green.
- **Mutation targets:**
  - the class sort key, and the order of the fallback recursion;
  - the enqueue call to the editor's refusal;
  - the keyed done check;
  - the refspec list;
  - each dispatch refusal arm;
  - the kind-tuple membership check.
- **Before and after figures**, from the drain state:
  - refused share = refused keys over resolved keys (before: roster-refused.json and roster-done.json; after: the two JSONL files);
  - gating wait = resolved-at minus queued-at for gating keys.

  This cloud seat has no `HPO_STATE_DIR`, so the fixer re-measures both figures.
- **Goldens:** none move, and both claim files stay byte-identical.

## Hot files, serial position, carries

**Files:** roster_queue.py, roster_edit.py, roster_lib.py, beat_jobs.py, beat_jobs_selftest.py, postmerge.py, roster_sync.py and cloud_dispatch.py. orchestrator_tick.py is removed from the list.

**Overlaps at roster e0e5258aa3:**
- beat_jobs.py and postmerge.py: **R11-CARRY-BEAT-RECORD** (not-started), which follows this group.
- roster_lib.py: **R11-CARRY-TICK-OWED** (not-started).
- cloud_dispatch.py: **R11-CARRY-FIXER-CONTRACT** (not-started), and R11-CARRY-DISPATCH (deferred).
- beat_jobs.py: R11-CARRY-PLAN-PAGE (deferred).
- roster_queue.py, roster_sync.py, beat_jobs.py and postmerge.py: R11-CARRY-ROSTER-WRITE (deferred, taken over whole).

**Decision for the orchestrator:** whether this group runs serially with R11-CARRY-TICK-OWED (over roster_lib.py) and with R11-CARRY-FIXER-CONTRACT (over cloud_dispatch.py). This group's roster_lib edits are additive (one tuple and one predicate) and touch no function that TICK-OWED moves.

**Budgets:** a structure budget over roster_edit.py may bind. The fixer pays first by moving the drain state out of beat_jobs.py. No pinned grader in a restoring job is known to register these self-tests; the fixer confirms that before choosing not to split the work into p1 and p2.

**Carries,** to be re-measured at the fixer's merge base and each dismissed with its number where it no longer reproduces:
- Carries 0, 1, 2 and 7 are built here.
- Carry 3 is partly built at the base (beat_jobs.py:420-443), but the reason is lost; the durable record builds the rest.
- Carry 4 is built at the base (postmerge.py:159-183). What remains is enqueue validation.
- Carry 5 is built at the base (writer lease). What remains is one lease per pass.
- Carry 6 is built at the base (`derive_marks`, postmerge.py:93). It is likely dismissed, with its self-test as the number.

## Notes for the fixer

- The occurrence key and the new key coexist until no legacy line is pending. A mutant that drops the legacy path must fail test (c). Carry: R11-INSTR-roster-queue
- `_run_batch` falls back to `run_queue` in file order (roster_queue.py:363-366). The fallback must keep the gating-first order, or test (a) passes only on the happy path. Carry: R11-INSTR-roster-queue
- With gating first, postmerge's set-stage done (postmerge.py:166) applies before the marks queued ahead of it. It therefore writes carries-open and relies on `close_discharged` (roster_edit.py:771-787) when the last mark lands. Test (f) pins that outcome. Carry: R11-INSTR-roster-queue (item n1)
- The legacy `  # postmerge <sha>` comment counts as keyed by sha, not by occurrence. Test (g) pins this. Carry: R11-INSTR-roster-queue (item n2)
- The narrowed fetch must resolve the round branch after fetching the ref, because `roster_target` reads origin/<ref>. Fetching the branch first would read a stale roster to name it. Carry: R11-INSTR-roster-queue
