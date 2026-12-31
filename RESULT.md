Traced: 972 settled, 41 lost and still true, 1 lost and no longer true
# trace-r11-carries

22 more carries concern security or privacy and are not judged here; they are listed at the end, for the lead. The 41 lost carries repeat each other in part and make 29 texts in `texts/`, with one line each in `roster.txt`. No roster was written.

| round | carries | settled | lost, still true | lost, no longer true | for the lead |
|---|---|---|---|---|---|
| 11 | 241 | 234 | 1 | 0 | 6 |
| 10 | 795 | 738 | 40 | 1 | 16 |

Where the texts go: R13-INTAKE-R12-RESIDUE 23, R13-ROSTER-derived-done 3, R13-POLICY-full-universe 2, R13-OWNER-CI-TIME 1.

## Lost and still true at main 3080188d92

| text | carries | goes to |
|---|---|---|
| 01 | 11 R11-CARRY-TOOLCHAIN/1 | R13-INTAKE-R12-RESIDUE |
| 02 | 10 R10-ORCH-BEATD/21 | R13-INTAKE-R12-RESIDUE |
| 03 | 10 R10-PARAMS-OWNER/2, 10 R10-NIGHT-FOLDS/0 | R13-INTAKE-R12-RESIDUE |
| 04 | 10 R10-ERREXIT-COUNTERMEASURES/3 | R13-INTAKE-R12-RESIDUE |
| 05 | 10 R10-LIVESTATE/8 | R13-INTAKE-R12-RESIDUE |
| 06 | 10 R10-CI-LAYOUT-P1/1 | R13-INTAKE-R12-RESIDUE |
| 07 | 10 R10-STAMP/4 | R13-POLICY-full-universe |
| 08 | 10 R10-FLY-ORPHANS-REWRITTEN/1, 10 R10-FLY-ORPHANS-REWRITTEN/2 | R13-INTAKE-R12-RESIDUE |
| 09 | 10 R10-CI-LAYOUT-P2/0, 10 R10-CI-LAYOUT-P2/13 | R13-OWNER-CI-TIME |
| 10 | 10 R10-UPDATE-PR-SIGNALS/0 | R13-INTAKE-R12-RESIDUE |
| 11 | 10 R10-FLY-CAP-LINE/0, 10 R10-FLOW-WIP/6, 10 R10-FLOW-WIP/4 | R13-INTAKE-R12-RESIDUE |
| 12 | 10 R10-FLOW-WIP/7 | R13-INTAKE-R12-RESIDUE |
| 13 | 10 R10-FLOW-WIP/13 | R13-INTAKE-R12-RESIDUE |
| 14 | 10 R10-FLOW-WIP/8, 10 R10-FLOW-WIP/9 | R13-INTAKE-R12-RESIDUE |
| 15 | 10 R10-FLOW-WIP/12 | R13-INTAKE-R12-RESIDUE |
| 16 | 10 R10-FLOW-JIDOKA/11, 10 R10-FLOW-JIDOKA/13, 10 R10-FLOW-JIDOKA/25 | R13-INTAKE-R12-RESIDUE |
| 17 | 10 R10-FLOW-POSTMERGE/11, 10 R10-ORCH-MACHINERY/9, 10 R10-ORCH-MACHINERY/12 | R13-INTAKE-R12-RESIDUE |
| 18 | 10 R11-INTAKE-R10-RESIDUE/18 | R13-INTAKE-R12-RESIDUE |
| 19 | 10 R11-INTAKE-R10-RESIDUE/156, 10 R11-INTAKE-R10-RESIDUE/187 | R13-INTAKE-R12-RESIDUE |
| 20 | 10 R10-ARCH-SHAPES/5 | R13-INTAKE-R12-RESIDUE |
| 21 | 10 R10-LEARNER-DEFAULT/0 | R13-INTAKE-R12-RESIDUE |
| 22 | 10 R10-CI-LAYOUT/5 | R13-INTAKE-R12-RESIDUE |
| 23 | 10 R10-CI-LAYOUT/10 | R13-INTAKE-R12-RESIDUE |
| 24 | 10 R10-ROSTER-OPS/1 | R13-INTAKE-R12-RESIDUE |
| 25 | 10 R10-ROSTER-OPS/3 | R13-ROSTER-derived-done |
| 26 | 10 R10-ROSTER-OPS/4 | R13-ROSTER-derived-done |
| 27 | 10 R10-ROSTER-OPS/5 | R13-ROSTER-derived-done |
| 28 | 10 R10-BRIEFS-FOLD/1, 10 R10-BRIEFS-FOLD/16 | R13-POLICY-full-universe |
| 29 | 10 R11-INTAKE-R10-RESIDUE/86 | R13-INTAKE-R12-RESIDUE |

## Lost and no longer true

- R10-GATE-DEFER/0: the change is on main with its self-test (tools/ci/prelude.py, waits_on); only the before-and-after count around that merge was never recorded, and it can change nothing now.

## How it was traced

- `round11.tsv` and `round10.tsv` hold one line per carry: verdict and the record or place it rests on.
- The main record is the newest round-11 roster, `handoff/audit-r11-roster` at 15aa12f44c. It marks 236 of round 11's 241 carries; main's copy is older. The 310 round-10 carries in absorbed groups moved into round 11 by the cut-over at 2f60d39f40. Marks were followed from copy to copy to the last one, and every commit a last mark names is on main. A mark says that a commit answered the carry; the commit itself was not re-judged.
- 24 carries whose last mark only passes the work on (dismissed as deferred, split, or moved without a copy) were followed to where they end, in the round-end triage files (r10-round-end.md, r11-roundend.md, r12-roundend.md) or in a later group.
- Round 10's carries in finished groups have no such record: `CARRY_CUTOVER` in tools/audit/seat/roster_lib.py exempts them without saying where they went, and issue 2733 says the same. So 457 carries were read one by one against main. A second reader went through the 400 of those first called settled and overturned 6 and doubted 5. Judged again: 4 of the 6 are lost (R10-BRIEFS-FOLD/1 and /16, R10-NIGHT-FOLDS/0, R11-INTAKE-R10-RESIDUE/86); the other 2 (R10-FLOW-BODY-PATCH/0, where the behaviour is built and only a test of it is missing, and R11-INTAKE-R10-RESIDUE/82, which the standing dimension D5 owes) and the 5 doubted ones stay settled.
- Limits: most "landed" verdicts for round 10 rest on reading the code, not on running its self-tests. Pull-request comments were not searched for figures, so a measurement recorded only there would show here as lost.
- Before use: the destinations were live in `handoff/audit-r13-roster` at 9b9b8e9ce6. Groups with an open pull request were passed over, because their fixer is frozen.

## For the lead

Group and position only.

- round 11, R11-INTAKE-R10-RESIDUE, carry 184: for the lead
- round 11, R11-INTAKE-R10-RESIDUE, carry 185: for the lead
- round 11, R11-INTAKE-R10-RESIDUE, carry 186: for the lead
- round 11, R11-DX0-OWNER-ACTS, carry 0: for the lead
- round 11, R11-DX0-OWNER-ACTS, carry 1: for the lead
- round 11, R11-DX0-OWNER-ACTS, carry 2: for the lead
- round 10, R10-POLICY-GATE-SCOPING, carry 1: for the lead
- round 10, R10-CI-LAYOUT, carry 6: for the lead
- round 10, R10-CI-LAYOUT, carry 24: for the lead
- round 10, R10-CI-LAYOUT-P2, carry 7: for the lead
- round 10, R10-CI-LAYOUT-P2, carry 18: for the lead
- round 10, R10-FLOW-JIDOKA, carry 4: for the lead
- round 10, R10-FLOW-JIDOKA, carry 18: for the lead
- round 10, R10-FLY-CARRY-DISPOSITION, carry 8: for the lead
- round 10, R10-FLY-DEPGRAPH-STALE, carry 0: for the lead
- round 10, R10-DIAG-REDACT, carry 0: for the lead
- round 10, R10-RECORD-API-O1, carry 2: for the lead
- round 10, R10-RECORD-API-O1, carry 5: for the lead
- round 10, R10-RECORD-API-O1, carry 6: for the lead
- round 10, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, carry 4: for the lead
- round 10, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, carry 5: for the lead
- round 10, R11-OUTSIDE-CONTRIBUTOR-CYCLE-P3, carry 6: for the lead
