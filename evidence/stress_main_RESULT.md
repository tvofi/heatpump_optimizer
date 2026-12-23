# r12 measure-stress-main: RESULT (PARTIAL, one pass)

Stopped at the 2 h time box after pass 1. Pass 2 was started and aborted by kill (log: runs/02-P52.ABORTED.log, no result). No pass 3. Verdicts below rest on ONE pass and are not stable.

## Runs (pass 1)

| # | tree | commit | start (UTC) | rc | solver CPU s | reference CPU s | ratio (budget 68.54x) | nproc | CPU | loadavg before |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B | c2f41ca8 | 04:57:17 | 1 | 143.6 | 2.1 | 70.00x | 4 | Intel Xeon 2.10GHz | 0.30 0.21 0.09 |
| 2 | P54 | 28028f37 | 05:14:56 | 1 | 137.0 | 1.9 | 70.97x | 4 | Intel Xeon 2.10GHz | 2.39 3.19 2.08 |
| 3 | M | a1e68564 | 05:33:28 | 1 | 153.2 | 2.1 | 72.11x | 4 | Intel Xeon 2.10GHz | 2.49 3.35 2.76 |
| 4 | P52 | 1334ef29 | 05:46:07 | 1 | 141.7 | 2.0 | 71.73x | 4 | Intel Xeon 2.10GHz | 1.97 3.14 2.93 |

rc=1 on every run: each reports one failing check, the whole-sweep ratio over 68.54x.

Shoulder/tariff+pv+cycle (per-scenario budget 387x), for context:

| tree | CPU ms | reference ms | ratio |
|---|---|---|---|
| B | 10765 | 31.8 | 338.7x |
| P54 | 10445 | 33.6 | 310.8x |
| M | 11646 | 39.8 | 292.7x |
| P52 | 13511 | 34.3 | 393.9x (over 387x) |

## Per tree (pass 1 only: median = range = the single value)

- B 70.00x, M 72.11x, P52 71.73x, P54 70.97x.

## Paired differences in pass 1

- P52 minus B: +1.73. P52 minus M: -0.38.
- P54 minus B: +0.97. P54 minus M: -1.14.
- M minus B: +2.11.

## Verdicts (pass 1 only)

- P52: HOST (71.73x lies inside [B, M] = [70.00, 72.11]).
- P54: HOST (70.97x lies inside [B, M]).

These follow the brief's rule literally, but with one pass per tree the rule cannot test "above the range in every pass". Passes 2 and 3 are needed before a verdict counts.

## Notes

- Load before runs was 0.2 to 2.5, so the box was not idle. Load was not controlled beyond the gate lease.
- Orchestrator NOTE (P58 fifth tree, shoulder scenario, 2.5 h box) was not applied. Recorded as pending owner confirmation.
- Per run, the wall time was about 17 min, so three passes do not fit the 2 h box.
- No opinion, fix or budget proposal.
