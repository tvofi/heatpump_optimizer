Part 1 of 3 of R11-CARRY-BEAT-RECORD. Carry 0 and Carry 2 (record beat reads the thread), Carry 1 (class_wait_s), Carry 3 (HANDOVER seats bullet) are built; Carry 4 is unbuilt and Carry 5 dismissed (see Forward-carry); later carries are later parts. The record beat reads #3394 before posting or raising Owed; `class_wait_s` is raised to 900 with a table pin; the HANDOVER Standing seats bullet cites `standing.md`.

## Re-cut note

Fourth round: this body replaces the previous one (fixer.md, "Past three rounds, re-cut rather than repair"). Each blocked round, its block, and what resolves it; every mutant below was re-run at this head in this pass (`## Mutation proof`).

- Round 1, blocked at 6676ba1849a8, `mutation-vacuous`: the post-refusal `thread_holds` branch in `record()`, the `thread_holds` sha conjunct and its pr-number prefix survived `record_beat.py --self-test`. Resolved by 54e79aaaf0 (`record_beat: arms kill the post-refusal re-read, sha conjunct and pr-number prefix mutants`), `tools/audit/seat/record_beat.py` `self_test()`.
- Round 2, blocked at 4da978a06af7, `mutation-vacuous`: E-SLURP-DEL, E-PAGINATE-SLURP-DEL, C-CODE-CHECK-DEL, D-ISINSTANCE-DEL survived, the fake `gh` answering the slurped shape whatever the argv. Resolved by d546469b3b (`record_beat: arms pin thread_holds' read argv, exit-code check and non-dict elements`): a fake `gh` that answers per argv, a record on page 2 beside non-dict elements, and gh exiting 1 while printing a list.
- Round 3, blocked at 8b8b24d86dea, `mutation-vacuous`: R-STARTSWITH-IN and R-PREFIX-NOSPACE survived. Resolved by fdb5d05ca0 (`record_beat: arms kill the mid-body record and the #70-for-#7 prefix mutants`): a thread whose only match is `Correction: Merged #7 <full> ...` posts once; a thread holding `Merged #70 <full>` posts once for #7.

## Head

e7cc8d53cba8c9e51096a4037430d176b14a69ff is the code measured below (`handoff/r11-carry-beat-record`). The PR head efb14342dcfd38d925d8849c98a22d54e37d5946 merges it into the branch and has the same tree (`git diff e7cc8d53 efb14342` is empty). e7cc8d53 merges origin/main 86fe6ee5e1 into fdb5d05ca0; that merge changes no line of this pull request's diff.

## Mutation proof

Each mutant applied singly to the head, the self-test run, the file restored (`git status` clean after the run):

- Carry 1: `beatd.jobs.json` `"class_wait_s": 900` to `60`, under `python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants`: `172 checks, 1 failed` (FAIL `class_wait_s is at least the longest class row's timeout_s`).
- Under `python3 -I tools/audit/seat/record_beat.py --self-test`, each KILLED:
  - pre-post `if thread_holds(...)` to `if None:`: `30 checks, 3 failed`.
  - post-refusal `if thread_holds(...)` to `if False:`: `30 checks, 1 failed`.
  - `and sha in (c.get("body") or "")` dropped: `30 checks, 2 failed`.
  - `.startswith(head)` to `.startswith("Merged #")`: `30 checks, 2 failed`.
  - unreadable-thread `return None` to `return True`: `30 checks, 3 failed`.
  - `"--paginate", "--slurp",` to `"--paginate",` (E-SLURP-DEL): `30 checks, 2 failed`.
  - both flags dropped (E-PAGINATE-SLURP-DEL): `30 checks, 1 failed`.
  - `if code == 0 else None` dropped (C-CODE-CHECK-DEL): `30 checks, 1 failed`.
  - `isinstance(c, dict) and` dropped (D-ISINSTANCE-DEL): `30 checks, 2 failed`.
  - `(c.get("body") or "").startswith(head)` to `head in (c.get("body") or "")` (R-STARTSWITH-IN): `30 checks, 1 failed`.
  - `f"Merged #{pr} "` to `f"Merged #{pr}"` (R-PREFIX-NOSPACE): `30 checks, 1 failed`.
- Lines inside `self_test()` and the new pin's own lines in `beat_jobs_selftest.py` are test code and owe no production arm; that pin's mutant is the Carry 1 one above.

## Null control

- The unmutated head: `record_beat.py --self-test` prints `30 checks, 0 failed`; `beat_jobs.py --self-test --no-mutants` prints `172 checks, 0 failed`.
- Under the full argv the fake thread reads True for the recorded sha and False for another sha (arm "null control: the same thread under another sha is not the record").
- A thread without the record posts exactly once; an exit 1 with no record in the thread stays Owed (self-test arms).
- A table at `class_wait_s` 60 beside a class row at 900 fails the new beat pin (arm "class_wait_s null control").

## Figures

- Longest class-row `timeout_s` in `tools/audit/seat/beatd.jobs.json`: 900, command: `jq '[.jobs[]|select(.class)|.timeout_s]|max' tools/audit/seat/beatd.jobs.json`.
- Scope, `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 1 script(s) run, 37 scoped out.` (`tests/entities.py`, which CI runs).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `git merge-tree --write-tree origin/main HEAD` at origin/main 0f18cf2491: rc 0.

## Red checks

At the PR head efb14342, run 47450301731, every check but `tests / nightly-status` is green, `gate` and `pr-contract / pr-contract` included. The rest are reds on this branch's earlier commits, each green at the head:

- tests / nightly-status: not required, inherited. Its log at efb14342 reads scheduled run 47242562693 (2026-12-04T01:20Z, head 2747609) on main, conclusion failure; this diff touches no nightly lane nor anything one runs. No cheaper detector exists in this PR's scope: the lane is main's. The same red on 6676ba1849a8, 4da978a06af7, 8b8b24d86dea and b6cc68c31f reads the same scheduled run.
- governance / instrument-self-tests (b6cc68c31f, run 47412669989, step "Show the pre-PR self-check refusing its own fixtures"): inherited from main; the failing lines were `selftest_scope self-test`, a file this diff neither touches nor reads. Main fixed it in #4095 (659e9bd5d7); green at efb14342. No cheaper detector: the red is main's.
- governance / env-matrix, governance / policy-docs, governance / wave-script (b6cc68c31f, workflow_dispatch run 47419702195): green on the same sha in run 47412669989 and green at efb14342, which adds only main's lines. A red that the same tree passes in another run has no detector cheaper than the re-run; none exists.
- pr-contract / pr-contract and gate (b6cc68c31f, runs 47412669989, 47412672179, 47419702195): `carry_audit.py` raised `AttributeError: module 'roster_lib' has no attribute 'GROUP_NAME'`, the job reading main's `carry_audit.py` (after #4062) beside `roster_lib.py` restored from the event's older base sha. The merge of origin/main 86fe6ee5e1 in e7cc8d53 moves that base; both are green at efb14342. Cheaper detector: none; a local run reads both files from one commit and passes, so only CI's mixed checkout shows it.
- cancel-superseded (4da978a06af7, run 47369812848, step "Re-run the stale green gates at this head"), and cancelled `gate`, `sweep-self`, `prelude`, `cancel-superseded` on 1d928a83657c and 4da978a06af7: CI's own supersede bookkeeping on heads later replaced; this diff touches no workflow. Green at efb14342. No cheaper detector exists for a superseded run.

## Forward-carry

- Carry 4 (`record/autofix` held for the stamp) reproduces at this base: `merge_train.py` `sweep_bots` and `.github/workflows/nightly.yml` (`--automerge-check` step) merge a green record PR between stamps, and `ledger.py` `record_owed` raises RECORD-OWED on an APPROVED one. Not built: it changes a workflow and the train instrument, which the carry text holds for the instrument freeze and the owner's confirmation. Carry: R11-CARRY-BEAT-RECORD
- Carry 5 (delete the nightly record-autofix beat): dismissed here, a stamp rule still reads it: `tools/release/stamp.py` dispatches `nightly.yml -f lanes=beat` as the record flush (comments at its flush constants, `NIGHTLY_WORKFLOW_FILE`). It also depends on carry 4. Carry: R11-CARRY-BEAT-RECORD

## Friction

none

## Approval

Policy touched: `dev/programme/HANDOVER.md` (Standing seats bullet, `updated-for:`). Awaiting the owner's approving review at the head before merge.

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
