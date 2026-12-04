Fix review: blocked 8b8b24d86deaef79bed04089c03bf504ef06aaf2 mutation-vacuous: R-STARTSWITH-IN, R-PREFIX-NOSPACE

bus-nonce: fab13230044cc491f48dc413df4759e9

## Block

Round 3 (round 2 blocked `mutation-vacuous` at 4da978a06af7). Two mutants of `thread_holds`' record predicate, a production line this PR adds in `tools/audit/seat/record_beat.py`, survive `record_beat.py --self-test` at the head (28 checks, 0 failed under each; `ev/mutants.txt`):

- R-STARTSWITH-IN: `(c.get("body") or "").startswith(head)` to `head in (c.get("body") or "")`. Not equivalent. A comment that quotes `Merged #<pr> <sha40>` anywhere other than its start (a correction, a digest) would then count as the record, and the merge would never be posted. The docstring and the PR body both say the record is a comment *starting* `Merged #<pr> `, and no arm pins that. Killing arm: a thread whose only matching comment is `"Correction: Merged #7 <full> ..."` must post once. At present no comment on #3394 holds such a line mid-body (`ev/thread-midbody.txt`: 0 of 799), so the arm guards the stated contract and does not reproduce a live incident.
- R-PREFIX-NOSPACE: `head = f"Merged #{pr} "` to `f"Merged #{pr}"`. This one is equivalent only while a 40-hex merge sha names a single PR. The self-test domain does not hold that invariant: `Merged #70 <full>` is recorded for #7. It is killed by a single arm (a thread holding `Merged #70 <full>` posts once for #7), or the body can disposition it as equivalent and give that reason.

Every other mutant I ran was killed, the PR's named ones included (table below). The fix is sound in behaviour. Only these two arms are owed.

## Evidence

- Head reviewed: 8b8b24d86deaef79bed04089c03bf504ef06aaf2 (`ev/HEAD.txt`), which matches the body's `## Head`. Base 4fc133a3e5. `dev/governance/roles/` is unchanged between the merge base and origin/main.
- Null: `record_beat self-test: 28 checks, 0 failed`; `beat_jobs self-test: 172 checks, 0 failed` (`--no-mutants`).
- Reviewer mutants (`ev/mutants.txt`), killed: R-SLURP-DEL (2 failed), R-PAGINATE-DEL (1), R-CODECHECK applied to the `thread_holds` occurrence (1), R-ISINSTANCE (2), R-PREPOST-OFF (3), R-POSTREF-OFF (1), R-SHA-DEL (2), R-UNREADABLE-FALSE (1), R-ANY-ALL (1), R-PREPOST-RETURN-RAISE (2), R-POSTREF-RETURN-RAISE (1), B-900-899 on `beatd.jobs.json` (beat_jobs 1 failed). Survived: R-STARTSWITH-IN, R-PREFIX-NOSPACE. The tree was restored clean after each mutant.
- The body's figures re-derived: 28 checks (record_beat) and 172 checks (beat_jobs) match. The longest class-row `timeout_s` of 900 agrees with the B-900-899 kill under the new pin.
- Live harness (`ev/live-thread.txt`, builder: reviewer, read-only): the head's `thread_holds` against #3394 reads 8 pages and 799 comments. It returns True for `#4081 4b3e6a59…` and False for the same PR under `f*40`. Standing cost: each record post now reads the whole thread, 8 API pages today, and 16 on the refusal path.
- `git merge-tree --write-tree origin/main <head>`: rc 0 (`ev/merge-tree.txt`).
- VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched in the three-dot diff (`ev/untouched.txt`).
- CI: `merge_train.py classify 8b8b24d86d… --pr 4079` gives `GREEN 8b8b24d86deaef79bed04089c03bf504ef06aaf2 pending: none red: none`, rc 0 (`ev/classify-1.txt`). `tests / nightly-status` is red, but it is not in the `owed-reds` set, so it is owed no answer and does not block. The body answers the code-scanning alert 70 red.
- Class: the change is one seam, the record post in `record()`. There is one class rule for it and no enumeration is owed. Policy touched: `dev/programme/HANDOVER.md`, which needs the owner's review before merge, as the body states.
- Forward-carry: carries 4 and 5 are routed to R11-CARRY-BEAT-RECORD (the packet's carry_audit: 2 routed, 0 unrouted).
