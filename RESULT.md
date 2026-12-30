Design review: revise 0ac72c6c018f7602d44bd5bb3b1df9b41b11d8ad architecture-unsound

# review-r13-gate-three

Reviewed: `DESIGN.md` and `spike/` at 0ac72c6c018, against main dfbf802919299ce411797f86236c64797bddbb83. `D:` is a line of `DESIGN.md`.

The shape is right: one decider in `tools/ci/`, red read before the record, the never-replaced set, add before wire, the old way last. It is not ready for builders: the rule per name goes green in sequences where today's gate is red (points 1 and 2), and the writer rows would name the wrong session (point 6).

**Re-run by this seat.** `spike/replay.py`: output identical to `replay.out`. `spike/perturb.py`: 884 perturbed heads, 0 not refused. My sequences are `harness/attack.py`, output `harness/attack.out`; the note's rule and today's `gate.gate()` read the same check runs. "Today" in it is the verdict of a separate review run at the same head.

## Revise points

1. **D:18-24, the rule reads green where today's gate refuses. `architecture-unsound`**

   | sequence | note's rule (spike) | today |
   |---|---|---|
   | a `fast` shard never listed (2/4 absent) | PASS | refuse |
   | older green, newer attempt timed out | PASS | refuse |
   | older green, newer attempt skipped | PASS | refuse |
   | older green, newer run still running that job | PASS | refuse (defers) |
   | every green came from a run that judged another base | PASS | refuse |
   | older run red in shard 2/3, newer run 4/4 all green | **refuse, healthy head** | PASS |

   The text does not mention `skipped`, shards, the run's pull request and base, or that `busy()` stays. `perturb.py` turns names only to failed or cancelled, so none of these was tried.
   Fix wanted: keep `gate.gate()`'s source choice per unit (title, base, workset, `owed_fast`, `busy()`), and ask for a record only for a job that choice leaves without a verdict. Timed out and skipped are red. Each row above becomes a self-test case.
   Carry: R13-GATE-one-door

2. **D:26 with D:39-41, a `record` run can turn a head green with nothing tested. `architecture-unsound`** Its stood-down jobs report success. The rule that only its never-replaced names count applies when a record is read; with no record at the head, "today's code path runs unchanged". If `workset("record")` then names the units, as the prelude needs to run them, and the record ref is gone, today's path answers PASS (attack 10). The control, `workset` left as it is, refuses.
   Fix wanted: a `record` run's replaceable jobs are never a source, whether or not a record is there. Add that self-test.
   Carry: R13-GATE-one-door

3. **D:29 and D:39, checks that read live state. `class-open`** `arch-score / arch-score` reads the pull-request body (`arch-score.yml:56-105`) but is missing from the never-replaced list, so a record would stand in for a body it never saw. `budget-raise-gate` reads the reviews, and step 2 re-runs it only if it is "not green yet". Sequence: green under an approval, the approval is dismissed, the new review run waits, step 3 cancels it. The older green then stands (attack 5). Today the cancelled run's own gate stays red (run 52200722209, attempt 2: `FAIL budget-raise-gate / budget-raise-gate: cancelled (this run)`).
   Fix wanted: add `arch-score` to the list, and always re-run all three of `prelude.BODY_UNITS` in the record run. The job limit becomes thirteen.
   Carry: R13-GATE-one-door

4. **D:22-23, "a cancelled job in which a step had already failed is red" refuses a healthy head. `architecture-unsound`** In #5013's run 52526565268, `tests / mutation` was cancelled during checkout. "Size the shard matrix" then failed at 13:07:06, because of the cancel. A run that gave way has no later run, so that red never clears. The spike cannot see it: `heads.json` holds no steps.
   Fix wanted: count a failed step only if it ended before the first cancelled step. Capture the steps and replay this run.
   Carry: R13-GATE-one-door

5. **D:27, "for lack of runners cannot be tested" is wrong.** The jobs API shows it: in that same run 18 cancelled jobs have no runner and no steps, and 9 had a runner. It matters because `tests/run.sh` is one step: a script that failed inside it leaves no failed step if the job is then cancelled.
   Fix wanted: a record stands in only for a job that never had a runner, or whose cancel came before its test step began. Any other cancelled job is run again.
   Carry: R13-GATE-one-door

6. **D:82-84, the rows name the pusher, not the writer. `architecture-unsound`** A cloud fixer pushes its commits to `handoff/<topic>` with plain git (`cloud_dispatch.py:400-416`). `open_pr.sh` or `update_pr.sh` later pushes them to the pull-request branch from the dispatching seat. So the row names the dispatcher. The real writer has no row and could review its own work, and the dispatcher, as parent of every reviewer it starts, gets them all refused.
   Fix wanted: `body_push.sh`, the fixer's return signal, runs in the fixer's session and knows the code head; it writes the rows. The opening tools add only `relayed by`, which is never read as writer. A row that exists is never replaced. Say what one push with commits of two sessions writes.
   Carry: R13-GATE-writer-reviewer

7. **D:87-91 and D:96, the first day.** A missing row refuses, and every pull request open at the switch has commits without rows. As written, all of them stop.
   Fix wanted: at the switch, write one frozen list of the own commits then on open pull requests. A commit on it without a row reads `writer unknown, before the switch` and is reported, not refused. Any other missing row refuses. The list never grows, and goes when its last pull request closes.
   Carry: R13-GATE-writer-reviewer

8. **D:42-48, giving way: three facts of the present tree are missing.**
   - `cancel-superseded` runs only on `pull_request` and `pull_request_review` (`ci.yml:187`), so never in a dispatched record run. `cancel_superseded.py:31` also states that a run at the same head is never cancelled.
   - A re-run gate whose prelude was cancelled gets empty `PR`, `KIND`, `WORKSET` and `FAST_SHARDS`. Waiving the prelude's conclusion is not enough: the cross-check at `gate.py:185` refuses next. All four must come from the event.
   - A re-run gate uses the programs of its event's base (`ci.yml:375`). For a run whose event came before one-door merged, that is the old `gate.py`: it stays red until a new event.

   Fix wanted: name all three, and cancel only a run whose event base holds `record.py`.
   Carry: R13-GATE-one-door

9. **D:103-110, the list of what goes is incomplete. `class-open`** Still using the old record: `agy_cloud_dispatch.py:85` and `:108` (tells seats to write `CI-RECEIPT.md`), `ledger.py:819-836` and its tests from 1405, `bus.sh:246` and `:270` and its test at 2837. So "no program reads those refs afterwards" is not yet true. `SUMMARY_LINE` and `ended_before_summary` are also lifted by `tests/entities.py:21171`, `tools/policy/agreement.mjs:616-617` and `merge_train.py:9485-9489`; removing them from `run.sh` alone reddens those.
   Fix wanted: add each site to its group's list.
   Carry: R13-GATE-one-door

## Answers to the six questions

1. **The rule.** Points 1 to 5. Re-running failed jobs behaves well: red then re-run green is green, red then cancelled stays red.

2. **Is the re-run gate shown to work?** Mostly yes, and by GitHub's own history, which the note left unread.
   - Runs 52246408673 and 52246406008 (#4976) were cancelled before any job had a runner. The bot then re-ran them: in attempt 2 only `gate` got a runner. It started and answered `FAIL prelude: cancelled`.
   - Run 52223416457 (#4971) was cancelled after its prelude. Attempt 2 ran `gate` alone and it answered PASS.
   - I count 9 runs at six heads with a cancelled and a green gate in `heads.json`, not 12 (D:50).

   Not shown: the whole chain with a record. **Smallest trial:** one draft pull request that changes one document, opened after the programs are on main and before `gate` accepts anything. Its run is cancelled while its prelude waits, the record run is dispatched, the sweep re-runs the gate. It passes if attempt 2 lists only `gate` with a runner, the log shows the pull request and kind taken from the event, the `SHADOW` line says green, and the same steps without a record say red. The one-door builder opens it; the workflow's own jobs cancel and re-run, so no seat needs a new right.

3. **Writer is not reviewer.** Record commit, writing session and parent, from `body_push.sh`; the tools that make merges or automatic commits write their own rows. A missing row can refuse without stopping the first day only with the frozen list of point 7. The ten replays stay unproven until the dispatcher's ledger names their writers; the note says so honestly.

4. **One drawn script for a seat's record.** Not enough. One draw among n scripts finds one false row with chance 1/n: about 8 % for #4975's 12 commands. Records without logs are refused by V1, V7 and V8 before any draw, so the draw does nothing for the 26; it is only for invented logs. I did not re-derive 26: by file name, 74 result refs dated 28 to 30 December hold no log.
   Recommendation: accept box records only at first. If seats must count, draw every script under the names the record replaces, which is the box running them anyway.
   decision: owner (already asked as "draws per record")

5. **Order.** test-box, writer-reviewer, one-door is right. Two days need a sentence:
   - Both open: from the pull request in which `gate` accepts records until the last one, which deletes the old way. One point for the owner.
   - Neither open: after the deletion, on a full queue, the never-replaced names still wait for hosted runners (D:65 admits the wait, not that the old way is gone by then).

   decision: owner

6. **What can go without letting a replay through.** All five record replays are refused by a red or by a waiting `pr-contract`, so none depends on these:
   - the seat origin: `origin`, `draw`, V9, the draft step;
   - carry of a record to a new head in the first version: a new head gets a new record;
   - `owed.green`: `gate` reads the greens itself, and V6 and V7 then ask only for the names the record replaces;
   - `start` and `seconds` in a row: no check reads them.

   Must stay: red before record, the never-replaced set, the recomputed tree, the end mark.

## Notes for the fixer

- V4 accepts any old commit of main as base. Ask for one that is not older than the head's merge base, or the tested tree is just the head.
  Carry: R13-GATE-test-box
- Cancelling the waiting run also gives up its place in the hosted queue for the never-replaced names. Measure that wait in the shadow.
  Carry: R13-GATE-one-door
- `spike/heads.json` has no run title, steps or runner, so points 1, 4 and 5 cannot be replayed from it. Capture them for the self-test fixture.
  Carry: R13-GATE-one-door
- Counts at D:72 (32 scripts end in `close`, 19 need the call): I read 34 of the 53 script names in `tests/run.sh`, by a plain search. Derive the number in the pull request.
  Carry: R13-GATE-test-box
- The note is longer than the two pages of `designer.md` step 8.
  Carry: dismissed: covers three groups at once

## Checked and in order

- Owning seam: `tools/ci/`, no production file, so no setup matrix row is owed.
- The recorded solver values do run inside `tests / fast` (`tests.yml:306-508`); moving them to their own job is needed.
- Sibling designs `r13-help-page`, `r13-one-date`, `r13-per-room`, `r13-per-room-r5`: none names a hot file of this note.

## Not checked

- `brief_lint.mjs` was not run on the note.
- The new programs do not exist, so everything about `owed.py`, `record.py` and `sessions.py` is read from the text.
- Attack 10 assumes `workset("record")` will name the units; the note does not say.
- Seat token count: not reported by this harness.
