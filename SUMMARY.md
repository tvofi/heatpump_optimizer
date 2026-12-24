# Judge, round 12: D2.M5 catch-up

3 findings: 3 verified, none weakened, duplicate, refuted or void. Every claimed number reproduced exactly, every harness moved in the stated direction under its own perturbation, and main gives the same numbers as the baseline.

Baseline `c9e0387c07398f535ebda7fffde2991a4df09003`, main `f9d635d981b8afb2b3c771f0dd48fb6ca77b8244`.

| id | ruling | severity | class | my number and its perturbation | goes to |
|---|---|---|---|---|---|
| D2-s3-81 | verified | medium | N-confounded-learner | 0.2279 -> 1.0207 | #4750 |
| D2-s3-82 | verified | medium | N-confounded-learner | +0.2005 -> -0.0125 | #4750 |
| D2-s3-83 | verified | medium | P2 | 49 -> 2.5 samples | #4732 |

## What the fixer must know

### D2-s3-81

The finder says the mis-stated hourly shape biases the heat-loss scale. It does not. With the hour learned (my arm) the scale error of the shaped cells stays at +0.0456 (+0.0220 to +0.1098), unchanged to four decimals. The bias comes from the pooled fit, which has no hour term while true gains and dT both follow the time of day. The proposed fix therefore repairs the profile and leaves the scale bias; the fit itself needs hour terms, or dT and z centred per hour, if the scale is to be repaired too.

Carry: #4750

### D2-s3-82

0.1 degC white noise is the high end; 0.1 degC quantisation gives only +0.7 %. Scale and gains errors largely cancel in the heat need until the gains reach the clip: +1.3 % at 0.1 degC (verifier's cells), +50 % in calm weather. Removing or widening the clip is no fix. Going back to the per-hour pair is no fix: +0.0894 here and it loses the gains level.

Carry: #4750

### D2-s3-83

49 is the ceiling, not the typical value on a young install. Removing the supply sensor belongs in the fix: no new sample can arrive, so the offset stays at 14.0 K after 5000 charging cycles where a fresh install prices 0.0, and hot-water COP is off by -17.7 %. The buffer sensor and the space offset and bias_k are kept in the same way. A void costs 5 samples at the prior.

Carry: #4732

## Why these are separate

`harness/j_split.py`, means over the finder's own cells:

| arm | shape ratio (81) | scale error at 0.1 degC noise (82) | mean gains there, true 0.3 kW |
|---|---|---|---|
| production | 0.2279 | +0.2005 | 0.647 |
| residual also folded into its hour | 0.8590 | +0.2005 | 0.600 |
| gains clip removed (#4668) | 0.3470 | +0.2005 | 0.931 |
| per-hour folds only | 1.0207 | +0.0894 | 0.442 |
| true dT in the moments | 0.2279 | -0.0125 | 0.280 |

## Routing

R12-SEAM-learners-sysid, which owned fabric_learning.py, is done, and no group in handoff/audit-r12-roster 298e2132 names flow_lift.py. The three are carried to their open class issues (#4750, #4732), both held by R12-CLASS-CLOSE-PRODUCT, which runs after its member groups and fixes nothing itself. The plan has to add a member group for them, or put them in one, before that group runs.

## Limits

- The finder's non-findings were not re-run beyond what m5_cells.py prints.
- Room error, the weekly-restart slopes and the heat-need errors come from the verifier's harness, which I re-ran; I wrote no second plant.
- The two leads (hot-water profile and draw store; heat-loss scale after an outdoor-sensor change) were not measured.
- Pull requests were searched for flow_bias only.

`REGISTER-ROWS.json` holds the rows for plan/r12. `runs/` holds my runs: `b_` is a tree at the baseline, `m_` a tree at main; `_p` is the finding's own perturbation (`--stamp` for `vo`), `j_` my harness.
