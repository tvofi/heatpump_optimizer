# D3 twin finder, round 13: state for a successor (written Fri 2027-01-01 about 18:30 UTC)

Seat: second finder of D3, parts s1-twin, s2-twin, s3-twin, s4-twin. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Independent: never read the other finder's refs or folders (no -twin), nothing about planted faults, no issues.

## Where things are
- Rented box `hpo-burst`, everything under  (HOME= temp files and worker trees under
   (never /tmp: small memory disk). Deleted Sat 2027-01-02 12:14 UTC; processes stop 12:09;
  cut at 11:30 UTC. Never signal a process whose working directory is outside this seat's own trees.
- Code:  (plain.py = the pass now running; d3_runner.py = sites(), disk_run(), swapped();
  reprove.py = re-driving the stopped finder's findings; push_rows.py is on the Mac).
- Rows:  rows.void.jsonl and reprove.void.jsonl are
  set aside, never counted. sites.json, early.json, sample.json, prio.json, trace/.
- Mac: the owner-side orchestration folder hpo-orch/r10s6/r13/d3-twins/ (push_rows.py, wait.sh, box/ = last pulled rows).
  `python3 push_rows.py` pushes rows to refs/heads/handoff-wip/finder-r13-D3-sN-twin (at least hourly).

## Decisions in force (coordinator)
- The forked runner is stopped: three faults in one evening. One plain process per mutant, mutation_table's
  drive_spec and failing_count, early stop at the first new failing check. No forked row of a batch whose
  parent crashed counts (1,100 set aside; 2,882 earlier for skipped statements; 16 for a full /tmp).
- Order: sites with no ledger entry or on lines changed since v11.0.0 first; a site a light script kills needs
  no heavy run; a light survivor gets the heavy scripts whose measured closure (tests/closures.json) holds
  its file. Sites not reached are listed by name/file and never counted as examined.

## Numbers at 18:25 UTC
- 13,417 sites; 5,253 killed or adopted from the stopped finder (60/60 sample agreed, then 72/72); 8,164 open,
  2,900 of them in the first group (583 with no ledger entry).
- Earlier rows adopted for s1, s2, s3; s4 had none (all open).

## Still owed, per part (s2, s4, s1, s3)
1. Finish the pass; null control; 40-per-part plain re-check of the remaining forked kills (check.jsonl).
2. Finish reprove.py (findings s1-71..75, s2-71..78, s4-71..74; s3-71..75 are census/reading checks).
   A kill by a static script (structure, typing_ruler, harness_headers) says nothing about behaviour.
3. Triage survivors (equivalent vs gap; wrong ledger script vs unguarded), D3.M1/M3/M4/M5, answer C1..C28.
4. REPORT.md + REPORT.json (dev/audit/config/finding.schema.json), new ids D3-sN-71.., `check_report.mjs`
   clean, no machine paths; push under seats/D3-sN-twin/. Known open, do not re-report: D3-s1-01, D3-s3-02..05.
5. Note for the report: on the stripped tree the clean runs of harness_headers (16 fails) and entities (5)
   are already red, so only a new failing check counts there.

## To report to the coordinator
- After 15 minutes of the plain pass: rate, sites left in the order above, finishing time.
- My earlier restart script may have killed other seats' test runs (12:56-13:28 UTC); already sent.

## Update 18:35 UTC
- rows.jsonl is append-only now; the LAST row of a (site, script) wins, and status `void` withdraws it (77 forked
  kills by UpdateFailed/ConfigEntryNotReady/RuntimeError: a forked child has no current asyncio task).
- plain.py re-checks forked kills (check.jsonl): 62 done, 61 reproduced, the one that did not is of that kind.
- Measured over the first 15 minutes of the plain pass: 268 sites resolved an hour. Estimate: the first group's
  sites with a ledger killer end about 08:00 UTC Saturday; of its 583 without one about 200 fit before 11:30.
- To stop plain.py: signal its workers (`bin/plain.py worker`) and their children by working directory
  ( only; restart with `plain.py start 13`.
