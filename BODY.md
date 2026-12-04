Part 1 of 3 of R11-CARRY-BEAT-RECORD. Carry 0 and Carry 2 (record beat reads the thread), Carry 1 (class_wait_s), Carry 3 (HANDOVER seats bullet) are built; Carry 4 is unbuilt and Carry 5 dismissed (see Forward-carry); later carries are later parts. The record beat reads #3394 before posting or raising Owed; `class_wait_s` is raised to 900 with a table pin; the HANDOVER Standing seats bullet cites `standing.md`.

## Head

54e79aaaf008f0aa970c256e0c2894cd77e62b98, repair of the verdict `mutation-vacuous` at 6676ba1849a8 (three surviving mutants); origin/main 4fc133a3e5.

## Mutation proof

- Carry 1 mutation: `beatd.jobs.json` `"class_wait_s": 900` back to `60`, then `python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants` prints `beat_jobs self-test: 172 checks, 1 failed`; at 900 it prints `172 checks, 0 failed`.
- Carry 0 and Carry 2: `python3 -I tools/audit/seat/record_beat.py --self-test` prints `25 checks, 0 failed` (22 before the repair). The arms "thread already holding the record: zero posts" and "post exits 1 while the thread holds it: recorded" fail on the base, where `record()` posts and raises Owed unconditionally. 
- Repair, `python3 tools/audit/seat/mutant_run.py --spec <m.json> --cmd 'python3 -I tools/audit/seat/record_beat.py --self-test'` on the committed head: `SURVIVED NULL`, `KILLED M2`, `KILLED M3`, `KILLED M4`.
  - M2: post-refusal `if thread_holds(...)` replaced by `if False:`; killed by the arm whose thread lacks the record before the post and holds it after a post that exits 1 (one post, "recorded", no Owed).
  - M3: `and sha in (c.get("body") or "")` dropped; killed by the arm holding `Merged #7 <another sha>` (posts once).
  - M4: `.startswith(head)` replaced by `.startswith("Merged #")`; killed by the arm holding `Merged #8 <this sha>` (posts once).
  - M1, M5, M6 as recorded in the prior head's proof stay killed: the 22 earlier checks are unchanged.

## Null control

- A thread without the record posts exactly once (self-test arm); each new arm passes on the unmutated head (25 checks, 0 failed).
- An exit 1 with no record in the thread stays Owed (self-test arm).
- A table at `class_wait_s` 60 beside a class row at 900 fails the new beat pin (arm "class_wait_s null control").

## Figures

- Longest class-row `timeout_s` in `tools/audit/seat/beatd.jobs.json`: 900 (rows with `"class": "orch-checkout"`), command: `jq '[.jobs[]|select(.class)|.timeout_s]|max' tools/audit/seat/beatd.jobs.json`.
- Carry 1's pin lives in `tools/audit/seat/beat_jobs_selftest.py`, beside the roster-drain budget pin (the carry's `beat_jobs.py` lines 133-136 are docstring text at this base).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

- Carry 4 (`record/autofix` held for the stamp) reproduces at this base: `merge_train.py` `sweep_bots` and `.github/workflows/nightly.yml` (`--automerge-check` step) merge a green record PR between stamps, and `ledger.py` `record_owed` raises RECORD-OWED on an APPROVED one. Not built: it changes a workflow and the train instrument, which the carry text holds for the instrument freeze and the owner's confirmation. Carry: R11-CARRY-BEAT-RECORD
- Carry 5 (delete the nightly record-autofix beat): dismissed here, a stamp rule still reads it: `tools/release/stamp.py` dispatches `nightly.yml -f lanes=beat` as the record flush (comments at its flush constants, `NIGHTLY_WORKFLOW_FILE`). It also depends on carry 4. Carry: R11-CARRY-BEAT-RECORD

## Friction

none

## Approval

Policy touched: `dev/programme/HANDOVER.md` (Standing seats bullet, `updated-for:`). Awaiting the owner's approving review at the head before merge.
