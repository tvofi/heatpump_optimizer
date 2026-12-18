# P-R11-D3-EMPTY-BOX-HARVEST

**Defect.** The D3 staged-verifier loop (`$HPO_SEATS/d3-verify/stage.sh`) decides which boxes are new by comparing `harvest.tsv` against the finder refs. `harvest.sh` writes no row for a box whose REPORT.json has `findings: []` and `leads: []`.

**Effect.** `D3-g46-h` and `D3-g47-h` (zero findings and zero leads each) were re-staged on every pass, stages 21 to 28, from 2026-11-26T06:22Z. Each pass pushed an empty stage: `findings 0, votes {}`. The `>= 47` exit never fired, so the judge and the class sweep could not start. The cost was about 90 minutes of lead time on the D3 lane.

**Workaround.** At 2026-11-26T08:00Z the orchestrator appended both boxes to `harvest.tsv`, recorded as a WORKAROUND line in the ledger.

**Proposal.** The harvest step records every box it reads, empty ones included. The stage loop refuses to push a stage whose delta has zero findings and zero leads, and logs `EMPTY` instead. Fold this into the tracked staged-verifier instrument at the round-end instrument triage.

**Detector.** A self-test with one empty box: the loop must exit at N and must push no stage for that box.
