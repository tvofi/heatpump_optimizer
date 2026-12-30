Design review: revise 9b571ad7d22119595b02a8401712bdbbf8592855 architecture-unsound

Groups R13-GATE-one-door, R13-GATE-test-box, R13-GATE-writer-reviewer. Note 2 of at most 3, base dfbf802919299ce411797f86236c64797bddbb83. `D:` is a line of `DESIGN.md`.

The rule in `gate.gate()` now holds. In every sequence I could build it answers as today without a record, and it reads a red run first. The nine points of the first review are answered. What is left lies in the text around the rule: which record counts as valid (points 1 to 3), what the record run costs and skips (4 and 5), and what the writer rows prove (6).

## Revise points

1. **D:114, a record for one base branch is accepted for another** (`architecture-unsound`). V4 asks only that `base` is on main, and the record holds no name of a base branch. If a pull request is moved from main to `batch/x` and its new run gives way, the record made against main passes (harness S2a: PASS; S2b without a record: refuse). The tested tree is then not the one merged (T6). Today the tests must have run for the pull request's present base. Wanted: a field with the base branch, equal to the pull request's base now, and `base` on that branch. S2a becomes a self-test case.
   Carry: R13-GATE-one-door
2. **D:120, a name with no scripts is green** (`architecture-unsound`). If `owed.py` forgets a check or maps it wrongly, the list is empty and the name green. V6 cannot see this, because it recomputes the list with the same program (S5: PASS). Wanted: an empty list counts only where today's own scoping (`prelude.stand_down`, `closure.select`) also says the lane is not reached. Otherwise refuse. Add a self-test that ties every `run:` step of the eight jobs in `tests.yml` to a command.
   Carry: R13-GATE-test-box
3. **D:96, a green record can replace a red one without a trace** (`architecture-unsound`). There is one ref per head. If the box tests again after a red, the reader sees only the last record (S4a refuse, S4b PASS). "Red before the record" covers GitHub's runs only. Wanted: numbered records that are never replaced; the reader takes the newest and prints how many red ones came before it.
   Carry: R13-GATE-test-box
4. **D:39, the cost leaves out a job** (`harness`). `governance / instrument-self-tests` belongs to the governance unit and ran to green 11 times at the 26 heads, 42 minutes by median. With it a record run is 15 jobs and about 87 runner minutes, not 14 and 45. Wanted: the corrected figure, and the box's time for a whole set, measured before the service is built (question 3).
   Carry: R13-GATE-one-door
5. **D:38, what disappears with the `tests` unit** (`class-open`). `closures-autofix`, `claims-autofix` and `mutation-autofix` (`tests.yml:2692`, `:2962`, `:3221`) start only when their own job fails in the same run. `replay`, `setup-outcomes` and `nightly-ha` run only in that unit too. After a red record no bot repairs anything, while `ci-autofix.md` tells the seat to wait for the bot. Wanted: say who repairs after a red record, and whether the box runs those three jobs or main finds their failures later.
   Carry: R13-GATE-one-door
6. **D:74, the note does not say what the rows cannot show** (`architecture-unsound`). See question 5. Wanted: the limit in one sentence in section 5, and the session taken from the dispatcher's own list, not from what the seat reports.
   Carry: R13-GATE-writer-reviewer

## The eight questions

**1. Re-run, and my own sequences**

| program | result |
|---|---|
| `attack2.py` | output identical, DIFF 0 |
| `mutants.py` | 12 of 12 caught |
| `gate.py --self-test`, today and patched | 180 checks, 0 failed, both |
| `prelude.py --self-test`, today and patched | 181 checks, 0 failed, both |

My sequences are `harness/own.py`, output `harness/own.out`. "Record" is a full green one.

| sequence | with a record | right? |
|---|---|---|
| S1a run A gave way, is started again by hand, still running | refuse | yes |
| S1b the same, ended red | refuse | yes |
| S1c the same, cancelled while testing | refuse, "run it again" | yes |
| S1d the same, cancelled before any runner | pass | yes |
| S1e only the red job started again, then cancelled unstarted | refuse | yes |
| S1f the record run started again by hand, `codeql` red | refuse | yes |
| S2a moved to another base, record against main | **pass** | **no, point 1** |
| S3a a red shard of 3, then a newer run whose matrix never expanded | refuse | yes |
| S3b one shard green, three never started | pass | yes |
| S4b red record, then a green one | **pass** | **no, point 3** |
| S5 a name with no scripts | **pass** | **no, point 2** |
| S6 approval dismissed, that run still queued | refuse | yes |

The record's base, by a small reader of V3 to V5 on a throwaway repository, since `record.py` does not exist:

| case | answer |
|---|---|
| T1 two pushes to main after the record; the first lowers a limit the head breaks | valid, though the tree tested is not the tree merged. A green check has the same gap today |
| T3 signed for one commit, base changed to another with the same tree | only the signature refuses it |
| T4 the tree of an older base under a newer one | refused, V5 |
| T5 main merged into the head, old record | refused, V3 and V4 |

**2. Was #5013 healthy?** In the two checks it set out to repair, yes. The rest was never tested to the end.
- I ran both checks here. Before it, at 8317b46de2, `cycle_lane.py` fails 1 of 30 (`winter/1z/dhw` solves 2, limit 1) and `entities.py` names the stale entry. At its merge b9ff3afe38, `cycle_lane.py` passes 30 of 30 and that entry is gone. `entities.py` hit my time limit of 225 s in both trees, with no other failed check up to there.
- No test suite finished on the pull request: it was merged at 13:05:41 UTC and its run was cancelled at 13:07. On main's run at the merge, two of four `fast` shards were green; the other two, `closures` and `coverage` were cancelled.
- I found no later pull request that names it as a cause.

So "would pass" is no hole in the rule. The replay assumes a full green record, and nobody ever made one. The note should say that this case shows the rule's answer, not the state of #5013.

**3. Cost, and is it worth building on four cores?** Medians from the note's own capture (`harness/cost.out`):

| | runner minutes |
|---|---|
| the eight `tests` checks, `fast` in four shards | about 160 |
| everything else a pull request owes | about 45, or 87 with `instrument-self-tests` |
| all jobs actually run per head | 318 |

- A record takes about 160 of 205 to 247 minutes away from GitHub, plus side jobs such as `coverage` (50) and `replay` (24).
- A box that runs one set at a time at hosted speed needs about 2.7 hours per head, so at most 9 heads a day. No set can take less than `closures`, 61 minutes.
- At GitHub a job of these heads started 4 minutes after its run was created by median, and 68 minutes at the 90th percentile.

With four cores the box is therefore slower than GitHub on a normal day. It helps only when the queue is several hours long. I would build in this order: writer-reviewer, which needs no box; the trial; one timed full set on the real box. The service and the door come only if that set takes under about 90 minutes, or for days when GitHub's queue is longer than the box.
   decision: owner. Carry: R13-GATE-test-box

**4. What is text only, and what can fail open?**

| part | can it fail open? |
|---|---|
| V1, V3, V7 | no, if written as worded |
| V2 | no, as long as `record.py` and what it verifies with come from the base's copy |
| V4 | **yes**, point 1 |
| V5 | the tree is recomputed. "Rows ran on it" cannot be checked by a reader; it rests on the signer |
| V6, `owed.py` | **yes**, point 2 |
| V8 | the log's hash and counts are checked. `env` is the signer's own statement |
| `sessions.py` | a missing row refuses. **Yes** for a session under two names, point 6, and for a parent that is not recorded: the note does not say that a missing parent refuses |
| `give-way` | no. A wrong cancel leaves the head red until something is run. It can cost time, not a wrong pass |

**5. One seat, two session names.** Yes, it gets through. The rule compares names. If the writer row holds one name and the reviewer row another, and neither is recorded as the other's parent, nothing refuses. The note does not say so; it says only that the reviewer rule is not replayed and asks about ledger write access. The rows stop mistakes and forgotten hand-overs, not a seat that gives a second name.

**6. Order of landing.**
- Both ways open: from the pull request in which `gate` accepts records until the last one. The note says so.
- Before that, from the writer switch in step 3 until the end, the old way is still open and does not ask `sessions.py`. The note does not say so.
- Neither way open: for a pull request whose merge base is older than `record.py`, from the day the old way is deleted. Give-way refuses it by its fourth condition. It still has GitHub's normal run, or can merge main first. One sentence in step 4 is enough.
   Carry: R13-GATE-one-door

**7. What can go without a replay passing?**
- The `relayed/` rows: no rule reads them.
- `owed.program`: V6 recomputes the scripts at `base` anyway.
- `record=trial`: in the trial the waiting run can be cancelled by hand, and the `SHADOW` line shows both answers.
- "Later, a cloud seat's record" in Appendix A: not in this version.

Nothing in the rule itself can go: each of its 12 parts has a case that turns wrong without it.

**8. The six questions for the owner.** Subjects that touch keys, access or hosts stay at their short name.

| question | recommendation | cost |
|---|---|---|
| gate runner host | Leave as it is until the trial has been measured | On a full day the short deciding jobs keep waiting in GitHub's queue |
| box service host | Decide after one timed full test set | The box part starts some days later |
| record signing key | Yes, one key used by the box service only | When the service is down, no new records are made and GitHub's tests are the only way |
| ledger write access | The dispatching seat only | Every other tool must hand its entry to that seat |
| both doors open: may the old and the new way to merge both work for a while? | Yes, but no longer than 20 merges or one week | During that time the old way skips the new checks |
| full queue afterwards: when GitHub is full, may merges wait for the remaining checks? | Yes, let them wait | On such days a merge can take an hour or more longer |

   decision: owner (all six)
   Carry: R13-GATE-one-door

## Notes for the fixer

- A session whose parent is not recorded should refuse, like a missing row.
  Carry: R13-GATE-writer-reviewer
- T1: print the age of the record's base in the gate's log, so the shadow shows how often main has moved on.
  Carry: R13-GATE-one-door
- `run-name` in `ci.yml:22-33` is a fixed expression and the fixture at `sweep_selftest.py:211` copies it. Both need the kind `record`; `sweep.py` itself lists no kinds.
  Carry: R13-GATE-one-door

## Limits

- `record.py`, `owed.py`, `sessions.py` and `give-way` do not exist. What I say about them is read from the text, or from my own small reader.
- Whether GitHub's merge queue is switched on was not checked. The workflows accept `merge_group`, and records are never read there.
- The box estimate assumes hosted speed on four cores. No set was timed on a box.
- Appendix D was not searched again. No other open design was compared for shared files in this review.
- Seat token count: not reported by the harness.

Files: `harness/own.py <spike> <today's tools/ci> <patched tools/ci>` and `own.out`; `harness/cost.py <spike>` and `cost.out`; `ev/HEAD.txt`.
