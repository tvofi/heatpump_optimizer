# ciproxy-d2-abl-pricea: D2 ablation pricea

- command: `bash d2_late/run.sh abl python3 TIS 2 price_a` (repository root, detached, one run)
- exit code: 0
- head: c158aae3f4da39f8004b8ca97910cedf7f108eb4 (detached)
- python: 3.14.7; numpy: 2.5.5
- run wall time: about 9 minutes (under the 25-minute partial-push threshold; no partial push)
- outputs: d2_late/out/abl-price_a.txt, d2_late/out/rows-base.jsonl, d2_late/out/rows-price_a.jsonl, d2_late/out/run-abl-price_a.log

## Log (whole)

```
### rows-price_a against rows-base: rows 80
   T c7 | bill 83.583..84.593 -> 111.803..111.803; over 0.914..0.915 -> 0.0..0.0; price 174.363..175.133 -> 117.972..117.972
   T c17 | bill 81.126..81.126 -> 111.437..111.437; over 0.917..0.917 -> 0.0..0.0; price 172.512..172.512 -> 117.926..117.926
   S 833 | bill 30.002..30.039 -> 30.244..30.266; over 2.673..2.754 -> 3.167..3.53; missed 188.522..188.563 -> 187.242..187.265; price 2186878.853..2187357.525 -> 2172178.372..2172492.763
   S 839 | bill 41.027..41.636 -> 41.902..42.598; over 1.478..1.748 -> 3.631..3.826; missed 197.576..199.228 -> 193.577..195.385; price 3042564.645..3068060.113 -> 2981483.385..3009300.728
   S 841 | missed 200.666..201.796 -> 197.101..198.578; price 2328056.406..2341119.838 -> 2287512.649..2304531.63
   S 857 | price 2128529.603..2139357.569 -> 2163129.748..2173589.589
   S 861 | price 2012024.43..2012238.512 -> 2060644.05..2060834.989
   moved 7 | sums bill 3732.86 -> 3792.24; over 1133.18 -> 1134.72; under 0.12 -> 0.13; missed 2384.69 -> 2375.14; price 31213019.06 -> 31179673.36; cpu 165.75 -> 169.31; evals 33335.00 -> 32935.50 | longest solve 23.17
rc=0
```

VERDICT: PASS
