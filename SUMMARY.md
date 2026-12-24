# Judge, round 12: the D14 M3/M4 catch-up findings

6 findings: 4 verified, 1 weakened, 1 duplicate of an open issue, 0 refuted, 0 void, 0 unreproduced. Every claimed number reproduced exactly, at the baseline and at main, and every harness moved in the stated direction under its own perturbation.

Baseline `ebace039ed00738ec1940886c6be4d438ae2c6af`, main `d46b45d398089621ed95b75472d37d67034498f9`.

## Survivors: the five register rows

| id | ruling | severity | class | my number and its perturbation | goes to |
|---|---|---|---|---|---|
| D14-s1-82 | verified | low | R10-TOPIC-FAMILY | 57 of 69 -> 0; 30 of 42 without its largest family | R12-INSTR-OWED-LINES |
| D14-s1-83 | verified | low | I4 | 3729.25 runner-min -> 0; 1679.70 without its largest day | R12-GOV-metrics |
| D14-s1-84 | weakened | low | I4 | 4 of 234 -> 0 (the filed 183 is dropped) | R12-GOV-metrics |
| D14-s2-81 | verified | low | I5 | 1 of 15 -> 0 | R12-GOV-scan-coverage |
| D14-s2-82 | verified | low | N-restart | -0.2 K -> 0; 9 of 20 cells -> 0 | R12-SEAM-learners-admission |

## Duplicate

D14-s1-81 is #4462. The edit that issue names takes this harness from 5 of 5 coordinators alive to 0. New for the issue: with the wiring cleared, none of the 18 weak-keyed registries holds a torn-down coordinator.

## What the fixer must know

- D14-s1-83: do not build the finder's fix. The step it names stays green on a refused push, so real losses would read 0. Key on `Report whether the slice reached main`. `r10_rca_flush_dispatch.py` has the same defect and takes the same fix.
- D14-s1-84: only the `nightly-status` half stands. Leave the run-name row as it is.
- D14-s2-82: open pull requests #4843 and #4845 do not fix it, run at their heads. A morning below the comfort floor is forgotten too.
- D14-s1-82: keep a control that a real undelivered handoff is still listed.

## Classes

No class is minted. D14-s1-83 and D14-s2-81 came as new and are I4 and I5. D14-s1-82 and D14-s1-84 change class; JUDGE.json says why.

## Limits

- The finder's non-findings, leads and coverage gaps were not judged.
- D14-s1-83 and D14-s1-84 rest on the finder's recordings of the GitHub API, not a fresh read.
- The memory per reload of D14-s1-81 was not measured again.
- The groups are named from the draft roster on plan/r12. R12-HARN-D14-GH, which wrote `r12_d14_gh_inputs.py`, has merged (#4883), so its two findings go to R12-GOV-metrics, which does not list that file yet.

`REGISTER-ROWS.json` holds the rows for plan/r12. `runs/` holds the output of my runs: `b_` baseline, `m_` main, `d_` the baseline with #4462's edit, `p_` the two pull request heads. `harness/` holds the one harness I added.
