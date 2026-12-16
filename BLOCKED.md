Question: synthetic-dhw-only's cpu_ratio rose about 1.17x since the table's last synthetic draw (2026-11-11), most of it a gradual drift across ~140 merges plus one step at #4183 (3a96a0182a, the all-off arm, intended). Neither path the brief allows fits a gradual drift, and appending the new draws collapses the class bands. Which do you rule: (a) a COST_CUTS entry for 3a96a0182a only, plus a re-cut of the synthetic draw set, or (b) a change to the class rule (derive_cost_classes / the cycle_cost:draws nulls), which the brief puts out of scope, or (c) another route?

Seat fixer-r11-hotfix-nightly-1216, base d27913bde5 (origin/main b07ba1e0a4 at 2026-12-16 ~07:00Z). No code changed; nothing handed off.

## Refusing step
The brief's two fixes: a production fix needs a recomputation/redundant start/lost cache; a COST_CUTS fix needs a commit and a factor. The evidence below gives one intended step and a gradual drift, and the re-derivation over the harvested draws is refused by the tree's own controls:
  python3 (derive_cost_classes over tests/replay_cost_draws.tsv + harvest-1216.tsv, no new cut)
  -> bands {'ref29': (19.36, 35.64), 'ref40': (35.64, 43.03), 'ref47': (43.03, 51.12), 'ref53': (51.12, 57.34)}
     (the new rulers 25.5-28.6 ms fill the ref23/ref28/ref31 gaps)
  -> draw_offenders: 229, e.g. "job 124914706691 synthetic-dhw-only.json (ruler 32.89, class ref29): clean cpu_ratio 1.116: budget 2.4 cannot see a 2x cycle"

## CI draws (harvest-1216.tsv, `replay_draws.py fetch --ci-runs 250 --nightly-runs 60` and `--ci-runs 0 --nightly-runs 260`, then `parse`)
132 jobs, 660 rows, 2026-12-04..2026-12-16 (older nightly logs were not reached: 270 of 300 nightly runs listed are push events).
Committed table (cut-projected) clean synthetic medians: ref23 2.144, ref31 1.777, ref47 1.495 (draws 2026-10-31..11-11).
Main's nightly slow clean draws: ref47 1.7904 (12-05), 1.7825 (12-12), 1.8271 (12-13); ref31 1.9618 (12-05), 2.0201 (12-10), 2.2753 (12-16, job 153051426507);
ref23 2.1007..2.2671 (12-04..12-11), 2.288 (12-14), 2.5064 (12-15, job 152166616486).
PR-lane clean draws 12-13..12-15: ref31 2.14-2.58 (all over 2.0841), ref47 1.83-2.16, ref23 2.20-2.56.

## Box (one 4-core Linux box; ruler 30-60 ms, so the cycle-CPU figure cpu_ratio x ref_ms is used)
`replay_draws.py interleave`, 6 pairs, cycle-CPU median ratio post/pre:
  #4240 3d7b9f6f88^1 -> 3d7b9f6f88: cpu_ratio medians 0.9711;  #4293 0b42a5598b: 0.9846
  null, 0b42a5598b^1 against itself (4 pairs): 1.0515 (cpu_ratio)
  7a8e1c659a (2026-11-11) -> d27913bde5: 1.12 (cpu_ratio 1.1409)
  7a8e1c659a -> f2d001c5ba (12-01): 1.034;  dc0facbae7^1 (12-12) -> cd24b20638 (12-14): 1.113
  bisect: dc0facbae7^1 -> 6febc5c317 1.020; 6febc5c317 -> 2c6ade6f92 0.972; 2c6ade6f92 -> 98f4f5e892 1.147
  72445a43ec -> 98f4f5e892 (#4175) 1.096, but cProfile call counts are identical (15554768 vs 15555920): box noise.
Deterministic work: cProfile total calls of `tests/replay.py --one tests/replay/synthetic-dhw-only.json`:
  7a8e1c659a 13179513 | 5e3274a19f 13246268 | 412ada3942 13265040 | e84856520d 13453009 | 958c1df78f 13796698
  ea62d58ade 14008315 | e9e1124e73 14272763 | cb2072352a 14294589 | dc0facbae7^1 14601119 | 6febc5c317 14675308
  2c6ade6f92 14688589 | a331d3f698 14692273 | d6c5338c25 14688675 | 3a96a0182a 15573490 | 72445a43ec 15554768
  cd24b20638 15572325 | d27913bde5 15419656
  -> one step: d6c5338c25 -> 3a96a0182a (#4183, +6.0%): optimizer._lowest_arm runs the undescended all-off arm
     through(_OFF) through the stage calls, _published_walk and the walk (D0-s3-02): the intended price, no redundancy found
     (_cop_law +32225, store_step +16527 calls). The rest, 7a8e1c659a -> dc0facbae7^1 (+10.8%), is spread over ~140 merges.

## Red checks
Nightly slow (replay lane, synthetic-dhw-only cycle_cost). Not answered yet: the fix is not chosen.
mutation-ledger (4) is not this seat's (brief).
