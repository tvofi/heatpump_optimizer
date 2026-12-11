Question: the brief's premise does not hold at main. #4174 merged (b1c63d0f) WITHOUT its seed change, so there is no #4174 cut to raise the owner `cpu_ratio` budget for; yet CI's owner draws on main have read 527-626 against the 589.6842 budget since at least 2026-12-07, before #4174 merged. Which: (1) stop here (nothing of #4174's to raise); (2) re-scope this seat to find the commit that moved the owner replay from ~440 (last draws on record, 2026-11-18) to ~530-626 and declare its `COST_CUTS` entry and re-derived budget by the documented rule; or (3) something else?

Seat: fixer-r11-red-4174-raise. Base: origin/main c2661b8329 (no `custom_components/` or `tests/replay.py` change since the briefed d1adf2a413: `git diff --stat d1adf2a413 origin/main -- custom_components tests/replay.py` prints nothing). Nothing else pushed; no code change.

## #4174 merged without the seed change

`git diff --stat $(git merge-base b1c63d0f^1 b1c63d0f^2) b1c63d0f^2` touches only:
dev/audit/harnesses/r11_dhw_seeds_sweep.py, dev/programme/delivery/4174.md, tests/closures.json.
Commit 3367e9cef8 ("optimizer: keep main's five-start DHW space seed set (D0-s1-01 closed as not fixable within it)") returned optimizer.py and every budget file to the merge base under the orchestrator's option-3 ruling. The x2.08 the prior seat measured (handoff-wip/r11-red-4174 901b7550) was the pre-revert head 88ea84178d, which never reached main.

## CI's owner draws (the instrument, not a box)

`python3 tools/audit/seat/replay_draws.py fetch --cache DIR --ci-runs 40 --nightly-runs 6` then `parse --out new.tsv` (140 rows, 28 jobs). Owner fixture, clean `cpu_ratio`, by created time (ref_ms):
- main nightly/dispatch, before #4174 merged (2026-12-09T17:19Z): 12-07 580.2 (20.7), 12-08 608.0 (23.6), 12-09 579.7 (24.4)
- main nightly after: 12-10 527.4 (31.1), 12-11 607.2 (20.6)
- pull-request jobs 2026-12-10T22:30Z-12-11T06:10Z: 531.7-626.0, 9 of 22 over 589.68
- the last draws in tests/replay_cost_draws.tsv (2026-11-18): 392.8-441.9

So the owner level moved by about x1.3-1.4 between 2026-11-18 and 2026-12-07, by a commit this seat has not identified; the fetch window (200 runs) reaches back only to 2026-12-07. The budget's band (294.8, 589.7] already fails on the slow-ruler draws (ref_ms 20-24 read the highest).

## Local base measurement

`PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` at c2661b8329, one 4-core cloud box, Haswell: see the line below (a box reading, not comparable to CI's level: the prior seat's base read 676-686 here while CI read ~440).
