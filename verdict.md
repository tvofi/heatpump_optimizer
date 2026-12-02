Design review: approve 3cb893c130d5d51f03c9842c30edcdbe6fce5a4a

Reviewed design/R11-INSTR-roster-queue at 3cb893c130 (design.md, revision 2), against base 5b5d86ff38 and the brief in dispatch/designer-R11-INSTR-roster-queue 14d74de2da PROMPT.md (carries 0-7). All four points of design-verdict 5b2fbeed75 are answered:
- 1: the refusals are in cloud_dispatch.py `dispatch_group` (:663, group read :680-690), the only dispatch writer; orchestrator_tick.py has left Files.
- 2: `tree_gate` gets its own roster_lib predicate behind a path-exists reader, and `roster_lib.gates` (:564) is unchanged.
- 3: the kind tuple goes in roster_lib next to `STAGE_KIND` (:48), derived from the live rosters.
- 4: roster_queue.py:271 and :346 are named, narrowed and covered by the refspec spy.
At base, every cited anchor is at the line the note names: `parse_line` :177, `replay_unsafe` :199, `_run_batch` :303, fallback :363-366, `SET_FIELDS` :464, `fetch_origin` :1174, `roster_target` :1191, `parse_op` :1446, roster_sync :646, `close_discharged` :771, `derive_marks` :93, `FINISHED_STAGES` roster_lib.py:89.
- Fetch sites: `git grep -n fetch` over the seven files finds none on the drain path beyond the note's list. beat_jobs.py:561 is the gantt fetch, already narrow, and is not on that path.
- Queue appender: the only one is postmerge.py:130. No dispatch path queues a set-stage, so PENDING-STAGE cannot block a dispatcher's own flow.
- Finished stages: `FINISHED_STAGES` excludes `carries-open`, so a carry-only fixer is still dispatchable.

decision: orchestrator -- open designs whose notes name this group's hot files, which the note's roster-only overlap list omits:
- design/R11-PRE-STANDING-SCRIPTS 375ce7ff3f: cloud_dispatch.py `_prompt` in its part 2; beat_jobs.py and roster_lib.py in its part 1. Its "Queue grammar" line imports roster_queue.py's `parse_line` and `mark_line`.
- design/R11-INSTR-head-readiness 63adc2d194: cloud_dispatch.py self-test stubs.
- design/R11-ARCH-OBJECTIVE 4c4835e3c7 and design/R11-PRE-NO-READ-BUILDERS de4e49ddc1: roster_lib.py.
None of these claims the queue, op or dispatch-refusal seat. The serial order between them is the orchestrator's.

Notes for the fixer (carried observations, not revise points):
- `parse_line` and `mark_line` stay importable with today's signatures, because design/R11-PRE-STANDING-SCRIPTS imports them. Moving done/refused into the JSONL records must not remove `mark_line`. Carry: R11-INSTR-roster-queue (item n3)
- A `hold <path> <op>` line (beat_jobs.py:455-466) moves into the pass with the hold memory. Its class is the class of the op it wraps. An unmet hold is skipped and does not block the rest of its class. Carry: R11-INSTR-roster-queue (item n4)
- A held gating set-stage counts as pending for PENDING-STAGE. The refusal line must say that it is held and on which path, so a HOLD-STALE line does not read as a silent dispatch block. Carry: R11-INSTR-roster-queue (item n4)
- `tree_gate`'s path-exists reader and the hold's `on_main` (beat_jobs.py:461) answer the same question: is this path on origin/main? Use one reader, owned once, so the two cannot disagree. Carry: R11-INSTR-roster-queue (item n5)
- The note says "22 distinct values (r10's 21 plus `refactor`)". Measured at e0e5258aa3: wave-r10-groups.json carries 20 distinct non-empty kinds (3 groups have none), and the union with wave-r11-groups.json is 21. Derive the tuple as the note instructs and do not carry its count. Carry: R11-INSTR-roster-queue (item n6)
