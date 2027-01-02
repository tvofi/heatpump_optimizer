INCOMPLETE
Live review of R13-EMITTER-KNOWN, 2 January 2027, 01:45Z. The head is not frozen, so there is no verdict.
Newest head seen: d08097c0e1 (its merge of 01:36Z is unread). Read and measured: up to 14e4b3354d; d66a586bc8 has the same production code but for ledger.py.
Sent: 2 findings, both blocking. Settled: E1. Open: E2. FOUND.tsv is the list, NUMBERS.txt the rows; the probes beside it run from the root of a checkout.

## Open
E2, blocking. thermal_learning.py:785 (`_load_scalars`) with `fabric_learning.loss_trust`: the update from v12.0.0 keeps a house loss that v12.0.0 learned to make up for the emitters this group cures, and the new start counts the same error again.
House: radiators, 5 kW, 0.15 kW/K, real emitters equal to the first figure, real loss 1.0, no outlet sensor, mean -4 C, tank to 55 C; stored loss x3.00 after 192 samples.

| a day | v12.0.0 goes on | updated, day 1 to 5 | fresh house on the head |
|---|---|---|---|
| manual valve | 43 kWh, 39 c, 20.1 to 20.6 C | 75, 71, 70, 62, 47 c; 56 to 46 kWh; up to 21.5 C | 37 kWh, 28 c, 17.6 to 18.6 C |
| written flow | 33 kWh, 46 c, 13.4 to 13.6 C | 117, 98, 60, 43, 43 c; 84 to 47 kWh; up to 25.0 C | 36 kWh, 29 c, 17.6 to 18.6 C |

The loss comes down x2.81, 2.64, 2.48, 2.32, 2.18: 0.4 % per dark hour. Null control: 3 kW, 0.20 kW/K costs 94 to 95 c either way.
Limits of the probe: a sample each quarter hour, where the product's default cycle is half an hour; no open-window detector and no other freeze in the loop.

## The main questions
(a) Another plan for every house, never worse?
- One zone of radiators, 5 kW, 0.15, four days with the loss learner on, real strength 1, 2, 4 or the nameplate's, manual and written valve: 35 to 41 c a day and a coldest room of 17.0 to 17.9 C (limit 17); the base 35 to 175 c and 12.7 to 22.6 C. Measured on the first snapshot e8f30a73c4, not again since.
- The curve over 89 cells for each unusual kind of house: it falls only for a combi store with one floor zone, in 8 cells, by at most 8.4 K. The design accepts that start.
- One zone of floor heating, or of fan convectors: no closed loop run.
(b) No samples gives way: by the code and its pin only. Few do not jump: holds for the emitters, 288 two-floor records written by v12.0.0 give a flow within 1.6 K of v12.0.0's after one sample, 0.3 K after 6 and 0.1 K after 24 (read on e71bb6a2fc).
(c) A configured loss that is wrong by half: by reading only. Behind a valve the start is never above the nameplate, so the plan gets dearer, not colder, up to the 45 and 55 C ceilings. The closed loop was not run.
(d) Two floors with two kinds, closed loop of two days, on 14e4b3354d:
- radiators over a floor, 5 kW, 0.15: coldest room 0.8 to 2.4 K warmer than on the base in all 8 cases, for 0.1 to 2.4 c more a day;
- radiators over a floor, 3 kW, 0.20: 1.0 to 1.8 K warmer in all 8 cases, for 7.3 to 9.3 c more a day (19 to 24 %);
- a floor over radiators, 5 kW, 0.15: 0.85 to 3.5 K warmer in the 3 cases the base also ran, from 6.2 c less to 1.0 c more a day; the other 5 ran on the head only, coldest room 17.95 to 18.8 C.
(e) Update from v12.0.0: the emitters' own records are continuous, see (b). The learned loss is not: E2.

## Notes, not sent, none of them blocks
N1. Plan time. Radiators behind a valve without samples now run on the bent law: 2.6, 3.8, 24.8, 17.3, 7.0 s of processor time for one plan (5 kW, 0.15, one run each) at a learned loss of 1.0, 1.5, 2.0, 2.5, 3.0, against 1.1, 1.5, 2.5, 2.2, 2.1 s on the base. The base with a learned strength takes the same as the head (2.5, 25.6, 7.3 s at 1.0, 2.0, 3.0), so the cost is the law's and not new, but more houses pay it.
N2. docs/how-it-works.md:497 says the plan measures the real strength within days. `emitters.evidence_stay` keeps a combi store, a second source, a zone of several kinds and two floors without an answer on the start for good.

## Checked and found right
- tests/physics_metamorphic.py at d66a586bc8: 38 checks pass, the fixed tank charge in the base's form (E1).
- A plan of a fresh two-floor house, 3 kW, 0.20, stepped in its own model gives the lowest rooms it planned, each floor to 0.01 K. Both trees plan the upper floor down to 16.5 C, half a degree under the limit.

Left: E2's answer; the delta from d66a586bc8 on, with the predecessor's seven production files merged at 01:36Z; the closed loops of (c) and of floors and fan convectors alone; two alike kinds on two floors; the scoped gate, closures, mutation table and ledger rows, goldens and claims, the finder's harness at both ends, the design's tests 1 to 8 and its review's notes; translations other than Swedish; then the verdict at the frozen head.
