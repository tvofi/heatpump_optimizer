VERDICT: PASS

# ciproxy-d2-abl-bld22-parts: D2 late box, parts

head=4c2ac9fdb8b22fb02ea2d5a6b6c0c8455702439d (detached, pinned)
with=4be1f7465bef009d46f95cda49e30a605660615f (probe/d2-abl-withr4, not an ancestor of head, present)
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581 (present)

command: bash d2_late/late.sh parts (python3 = 3.14.7, numpy 2.5.5), run once, detached, log at d2_late/out/late-parts.log
exit code: not captured separately; the script's last stage is tee, and the table printed with no traceback, so the parts path completed
archived trees: main, old d636bcd7, head f9a650df, with 4be1f746, group 2a6d5846 all present

## printed table (d2_late/out/parts.txt)
```
### p-head: 96 of 128 completed; mean step 28.40; steps held 282; bill 7999.06 missed 4423.81 over 0.00 under 35.38 cpu 661
### p-noflux: 81 of 128 completed; mean step 24.60; steps held 207; bill 8154.60 missed 4420.56 over 0.00 under 35.38 cpu 726
lost: [('one -7 50 off at night', 0), ('one -7 50 off at night', 1), ('one -7 55 plain', 0), ('one -7 55 plain', 1), ('one -7 55 off at night', 0), ('one -7 55 off at night', 1), ('one -7 55 held 2 to 6', 0), ('one -7 55 held 2 to 6', 1), ('two -15 50 plain', 0), ('two -15 50 plain', 1), ('two -15 50 held 2 to 6', 0), ('two -15 50 held 2 to 6', 1), ('two -7 50 off at night', 0), ('two -7 55 off at night', 0), ('two -7 55 off at night', 1)] | gained: none
   one -7 50 plain | step [31, 31] -> [34, 34] | bill [108.158, 108.158] -> [105.858, 105.786] | missed [0.001, 0.001] -> [0.0, 0.0]
   one -7 50 off at night | step [61, 61] -> [] | bill [69.006, 69.006] -> [67.062, 67.1] | missed [61.247, 61.247] -> [61.246, 61.246]
   one -7 50 held 2 to 6 | step [30, 30] -> [34, 34] | bill [109.035, 108.991] -> [105.858, 105.786] | missed [0.146, 0.146] -> [0.0, 0.0]
   one -7 55 plain | step [31, 31] -> [] | bill [111.333, 111.332] -> [111.879, 110.924] | missed [0.001, 0.001] -> [0.0, 0.0]
   one -7 55 off at night | step [61, 61] -> [] | bill [69.535, 69.535] -> [71.306, 71.318] | missed [62.446, 62.446] -> [67.441, 67.441]
   one -7 55 held 2 to 6 | step [30, 30] -> [] | bill [112.903, 112.889] -> [111.879, 110.924] | missed [0.0, 0.0] -> [0.0, 0.0]
   one 2 50 off at night | step [37, 37] -> [38, 38] | bill [34.762, 34.762] -> [39.366, 39.479] | missed [28.746, 28.746] -> [28.832, 28.83]
   one 2 55 off at night | step [38, 38] -> [37, 37] | bill [35.882, 35.882] -> [41.033, 40.974] | missed [29.847, 29.847] -> [29.846, 29.846]
   one 10 55 held 2 to 6 | step [32, 32] -> [31, 31] | bill [37.911, 36.303] -> [38.04, 36.457] | missed [0.0, 0.0] -> [0.0, 0.0]
   two -15 50 plain | step [61, 61] -> [] | bill [126.773, 126.773] -> [131.049, 131.049] | missed [1.377, 1.377] -> [1.374, 1.374]
   two -15 50 held 2 to 6 | step [61, 61] -> [] | bill [126.773, 126.773] -> [131.049, 131.049] | missed [1.377, 1.377] -> [1.374, 1.374]
   two -7 50 plain | step [32, 32] -> [32, 33] | bill [69.224, 69.215] -> [79.023, 76.947] | missed [0.002, 0.002] -> [0.072, 0.035]
   two -7 50 off at night | step [44, 44] -> [43] | bill [45.338, 45.338] -> [49.345, 46.496] | missed [49.407, 49.407] -> [49.407, 49.407]
   two -7 50 held 2 to 6 | step [32, 32] -> [32, 33] | bill [69.224, 69.215] -> [79.023, 76.947] | missed [0.002, 0.002] -> [0.072, 0.035]
   two -7 55 off at night | step [44, 44] -> [] | bill [46.749, 46.749] -> [48.207, 48.207] | missed [50.692, 50.692] -> [50.993, 50.981]
   two -7 55 held 2 to 6 | step [32, 32] -> [31, 31] | bill [73.64, 73.64] -> [82.689, 83.519] | missed [0.002, 0.002] -> [0.0, 0.0]
   two 2 55 held 2 to 6 | step [32, 32] -> [31, 31] | bill [49.183, 49.238] -> [49.227, 49.285] | missed [0.0, 0.0] -> [0.0, 0.0]
```

Outputs: d2_late/out/p-head.jsonl, d2_late/out/p-noflux.jsonl, d2_late/out/parts.txt, d2_late/out/late-parts.log

Host paths: scanned, none found.
