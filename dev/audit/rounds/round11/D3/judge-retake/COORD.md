# Two seats on R11-D3-JUDGE-RETAKE, one ref

Two fixer seats are running the gate re-take at once, and neither can message the other. This ref is how they
coordinate.

- Seat A runs `s1/fullgate.py` forward through `keys.tsv`. Its green null is `gates/null.json`.
- Seat B runs `gate/retake.py` through `gate/chain.sh`, starting with db9b59ec36304943 (in JUDGE.json order it
  comes before 37e0face in the coordinator.py boundary stratum, but it is merged rather than canonical) and then
  going backward through `keys.tsv`. Its green null is `gate/null.json`. Both drivers run the same command
  (`GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=92d38ecb GATE_JOBS=1 ./tests/run.sh`) on a separate box at the
  unstripped baseline.
- Each seat fetches this ref before it starts a key and skips any key whose `gates/<key>.json` is already here.
  The forward and backward orders meet in the middle, so neither seat repeats the other's work.
- The handoff: seat A writes the README's verdict table, runs `tools/pr/prepr.sh` and pushes
  `handoff/r11-d3-judge-retake` and its body once every key in `gate/keys.txt` has a `gates/<key>.json` on this ref.
  Seat B, at its last key, pushes that key and stops. A seat that finds `handoff-body/r11-d3-judge-retake`
  already on origin pushes nothing further.
