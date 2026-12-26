VERDICT: PASS

# ciproxy-job-tariff-rows-p10-p14: result

Decision: whether P10 or P14 makes any power tariff row worse than the released version.

- Base (main side): ab7f45c2ad693af71ac60614e56cfc76a5e91581
- Heads: p10 3e6c2b6c9ff36f67912289961e6e7bf463390bc2 ; p14 9ecadb1852c25da6b06ab7c5cf6a746e781c3259
- Probe: refs/heads/probe/job-tariff-rows-p10-p14 at a4f0e17106e9fda0f5f5b65a36d42c3e804e824a (d12_no_worse laid over the checkout)
- Command: `ROWS=tariff.json bash d12_no_worse/many.sh ab7f45c2ad693af71ac60614e56cfc76a5e91581 "p10 3e6c2b6c9ff36f67912289961e6e7bf463390bc2;p14 9ecadb1852c25da6b06ab7c5cf6a746e781c3259"`
- Processor: Intel Xeon @ 2.10GHz, x86_64, 4 cores; Python 3.14.7, numpy 2.5.5
- Time taken: 2 min 55 s wall (run started 05:37:26Z, finished 05:38:32Z)
- rc: 0 for both heads (p10 rc 0, p14 rc 0; many.sh rc 0)

## Tallies (compare.txt of each head, 12 rows given, judged by the script)

| measure | p10 | p14 |
|---|---|---|
| both fail | 0 | 0 |
| hard point worse | 0 | 0 |
| hard point in one price alone | 0 | 0 |
| worse | 0 | 0 |
| rooms warmer by more than a tenth of the hot water gained | 0 | 0 |
| dearer, but main's plan leaves hot water short | 0 | 0 |
| worse on the head's yardstick alone | 0 | 0 |
| leans worse, within the noise | 0 | 0 |
| every row, one word | 12 equal | 12 equal |

Nothing was judged beyond the script's own words. No row was re-recorded or repaired.

## Files

- d12_no_worse/out-p10 and d12_no_worse/out-p14: whole, as the run produced them
- console.txt: console text of the run

Host paths were scanned and none remain.
