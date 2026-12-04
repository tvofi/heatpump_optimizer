Part 1 of 3 of R11-CARRY-BEAT-RECORD. Carry 0 and Carry 2 (record beat reads the thread), Carry 1 (class_wait_s), Carry 3 (HANDOVER seats bullet) are built; Carry 4 is unbuilt and Carry 5 dismissed (see Forward-carry); later carries are later parts. The record beat reads #3394 before posting or raising Owed; `class_wait_s` is raised to 900 with a table pin; the HANDOVER Standing seats bullet cites `standing.md`.

## Head

e7cc8d53cba8c9e51096a4037430d176b14a69ff merges origin/main 86fe6ee5e1 (2026-12-04T22:11Z) into fdb5d05ca0533152f7eacda636366efa1556a2ff, the round-3 repair of the verdict `mutation-vacuous` at 8b8b24d86dea (R-STARTSWITH-IN, R-PREFIX-NOSPACE surviving); round 2 repaired the verdict at 4da978a06af7 (E-SLURP-DEL, E-PAGINATE-SLURP-DEL, C-CODE-CHECK-DEL, D-ISINSTANCE-DEL). The merge changes no line of this pull request's diff; it is taken for the pr-contract red below.

## Mutation proof

- Carry 1 mutation: `beatd.jobs.json` `"class_wait_s": 900` back to `60`, then `python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants` prints `beat_jobs self-test: 172 checks, 1 failed`; at 900 it prints `172 checks, 0 failed`. Also through `mutant_run.py --spec <m6.json> --cmd 'python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants'`: `SURVIVED NULL`, `KILLED M6-CLASS-WAIT-60`.
- Carry 0 and Carry 2: `python3 -I tools/audit/seat/record_beat.py --self-test` prints `30 checks, 0 failed` (28 at 8b8b24d86dea, 25 at 4da978a06af7). The arms "thread already holding the record: zero posts" and "post exits 1 while the thread holds it: recorded" fail on the base, where `record()` posts and raises Owed unconditionally.
- `python3 tools/audit/seat/mutant_run.py --spec <m.json> --cmd 'python3 -I tools/audit/seat/record_beat.py --self-test'` on the committed head fdb5d05ca053, the spec being the round-2 verdict's `evidence/mutants.json`, M1-M5 and the round-3 verdict's two survivors: `SURVIVED NULL`, then `KILLED` for each of R-STARTSWITH-IN, R-PREFIX-NOSPACE, E-SLURP-DEL, E-PAGINATE-SLURP-DEL, C-CODE-CHECK-DEL, D-ISINSTANCE-DEL, M1-PREPOST-CHECK-OFF, M2-POSTREFUSAL-OFF, M3-SHA-CONJUNCT-DEL, M4-PR-PREFIX, M5-UNREADABLE-TRUE.
  - The new arms call `thread_holds` through a fake `gh` that answers per argv: the slurped list of pages only under both `--paginate` and `--slurp`, gh's merged flat list of all pages under `--paginate` alone, page 1 only otherwise. Page 1 holds 100 other comments; the record sits on page 2 beside a `null` and a string element.
  - The E-, C- and D- check counts below were read at d546469b3b4c, before the two round-3 arms (28 checks); the same arms fail at fdb5d05ca053.
  - E-SLURP-DEL (`--slurp` dropped): the arm "a record on page 2 beside non-dict elements is read" reads None (28 checks, 2 failed).
  - E-PAGINATE-SLURP-DEL (both dropped): the same arm reads False, page 1 lacking the record (28 checks, 1 failed).
  - C-CODE-CHECK-DEL (`if code == 0 else None` dropped): the arm "gh exiting 1 while printing a list holding the record settles nothing" reads True (28 checks, 1 failed). Taken as an arm, not an equivalence.
  - D-ISINSTANCE-DEL (`isinstance(c, dict) and` dropped): the page-2 arm raises `'NoneType' object has no attribute 'get'` (28 checks, 2 failed).
  - R-STARTSWITH-IN (`(c.get("body") or "").startswith(head)` to `head in (c.get("body") or "")`): the arm "a comment quoting the record line after its start is not the record: posts once" (thread `Correction: Merged #7 <full> ...`) reads the thread as holding the record and posts nothing (30 checks, 1 failed). The round-2 suite under the same mutant: 28 checks, 0 failed.
  - R-PREFIX-NOSPACE (`f"Merged #{pr} "` to `f"Merged #{pr}"`): the arm "a thread holding #70 with this sha is not #7's record: posts once" posts nothing (30 checks, 1 failed). The round-2 suite under the same mutant: 28 checks, 0 failed.
  - M1 pre-post `if thread_holds(...)` to `if None:`; M2 post-refusal `if thread_holds(...)` to `if False:`; M3 `and sha in (c.get("body") or "")` dropped; M4 `.startswith(head)` to `.startswith("Merged #")`; M5 the unreadable-thread `return None` to `return True`.
- The diff-mode survivors the verdict lists on `self_test()` lines and on `beat_jobs_selftest.py`'s new pin are test code and owe no production arm; that pin's mutant is M6 above, run under `beat_jobs.py`.

## Null control

- Each new arm passes on the unmutated head (30 checks, 0 failed).
- Under the full argv the fake thread reads True for the recorded sha and False for another sha (arm "null control: the same thread under another sha is not the record").
- A thread without the record posts exactly once (self-test arm); an exit 1 with no record in the thread stays Owed (self-test arm).
- A table at `class_wait_s` 60 beside a class row at 900 fails the new beat pin (arm "class_wait_s null control").

## Figures

- Longest class-row `timeout_s` in `tools/audit/seat/beatd.jobs.json`: 900 (rows with `"class": "orch-checkout"`), command: `jq '[.jobs[]|select(.class)|.timeout_s]|max' tools/audit/seat/beatd.jobs.json`.
- Carry 1's pin lives in `tools/audit/seat/beat_jobs_selftest.py`, beside the roster-drain budget pin (the carry's `beat_jobs.py` lines 133-136 are docstring text at this base).
- Scope, `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 1 script(s) run`, `tests/entities.py`; `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head prints `ALL 2867 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `git merge-tree --write-tree origin/main HEAD` at 86fe6ee5e1: rc 0. At e7cc8d53cb, `record_beat.py --self-test` prints `30 checks, 0 failed` and `beat_jobs.py --self-test --no-mutants` prints `172 checks, 0 failed`; R-STARTSWITH-IN and R-PREFIX-NOSPACE re-applied there each print `30 checks, 1 failed`.

## Red checks

- pr-contract / pr-contract (run 47412669989 at b6cc68c31f): `carry_audit.py` raised `AttributeError: module 'roster_lib' has no attribute 'GROUP_NAME'`. Not this diff's lines: the job checks out the PR merge ref, so `tools/audit/carry_audit.py` came from main after #4062 (b1dd81c958), which reads `roster_lib.GROUP_NAME`; its "Restore the check source from the base commit" step then restored `tools/audit/seat/roster_lib.py` from the event's base sha 4fc133a3e5, this branch's old merge base, which predates `GROUP_NAME`. The two files came from different commits. Fixed here by merging origin/main (86fe6ee5e1), so the base the event pins carries `GROUP_NAME`. The `gate` red is this one: its log reads `FAIL pr-contract / pr-contract: failure (this run)` and nothing else.
- governance / instrument-self-tests: inherited from main. The failing lines are all `selftest_scope self-test: 178 checks, N failed` (the precheck/grows/drift arms, one `FileNotFoundError: ... 'bash'`); this diff does not touch `selftest_scope` or anything it reads, and `record_beat` and `beat_jobs` pass in the same job. Main is red on the same check; hotfix #4095 is in flight.
- tests / nightly-status: inherited, not required. Scheduled nightly run 47242562693 (2026-12-04T01:20Z, head 2747609) failed in `nightly-ha (stable)` and `slow`; this diff touches neither lane nor anything they run. The lanes belong to main; hotfix #4095 is in flight for main's reds.
- governance / env-matrix, governance / policy-docs, governance / wave-script: red on an earlier attempt at b6cc68c31f, and green on the latest attempt of run 47412669989 at the same head. No change was needed.
- code-scanning alert 70 (py/overly-permissive-file): `tests/case_select.py` line 1368, `os.chmod(q, 0o755)` on the derive_closures test shims. Not this pull request's: its diff does not touch the file. Introduced on main by b6a4927dad (2026-11-30, R11-CI-CASE-SELECT-P3 part A); main fixed it in 06f9548c85 (2026-12-03, mode 0o700 plus a self-test row pinning it). The merge of origin/main at this head takes the fix.
- prepr `pinned graders` (local, scoped run at e7cc8d53cb, the only REFUSE): `.github/workflows/release.yml:release` is unclassified. Not this diff's: the branch does not touch `.github/`, and the line comes from main's release.yml (326b7dc3ec). Hotfix #4095 (`fix(pins): a workflow reading its own GITHUB_SHA restores nothing`, editing `tools/pr/prepr.sh`) is in flight for it.
- Cheaper detector for the pr-contract skew: running `carry_audit.py` locally at the PR head passes, because there both files come from one commit, so the only reader of the mixed checkout is CI. The cost is this one re-push.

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
