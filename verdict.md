Fix review: merge 841bf202a8eb4290173e44c107503d12a22ab1c6

bus-nonce: d9555f1e90af5df6fce4854c7b0ef06e
pending-ci: gate

Round 3 of the reviewer seat on #4240. This is a delta review over the reviewed head ee1f4a5ee8 (fix-review.md step 12). The delta's production code is byte-identical to the reviewed head, so the scope does not widen.

## Findings

- Note: the previous verdict's block is resolved at this head. The block was `metric-gamed`: gate the 0.20x thermostat seed to two zones, or show a single-zone cell it wins and keep the raise. The fixer took the second way. The race in `tests/optimality.py` gains the single-zone `away-setback` cell (golden `away_setback`). The review's gate20 mutant reddens that cell on every kernel, and the head is green on every kernel (Evidence). The previous verdict's other note (the race comment's stale `#3785` carry) is also resolved: the comment now names R11-D0-GUESS-ENERGY-SEED. Carry: dismissed: resolved by this head, verified here

## Evidence

- RESULT head: ev/HEAD.txt = 841bf202a8eb4290173e44c107503d12a22ab1c6. The PR's live head moved twice during the review, to dfd33cdf59 and then to 177eb68a3b. Both moves are `ci: merge main` commits. `review_carry.py 841bf202a8 177eb68a3b` prints `CARRY` ("0 of 2 branch-only commit(s) are non-merge"; ev/review_carry.txt). Role contracts are unchanged against main (ev/roles_drift_lines.txt: 0).
- RESULT delta: the only branch commit in ee1f4a5ee8..841bf202a8 is a merge of c51651cc72. Compared with the reviewed head's three-dot diff, the own diff at the head differs in four places. `custom_components/heatpump_optimizer/optimizer.py`, `tests/stress.py` and `tests/stress_budgets.json` are unchanged. `tests/optimality.py` adds the `away-setback` cell and rewrites the carry comment. `tests/replay.py` and the replay job's `timeout-minutes` in `.github/workflows/tests.yml` are re-based on main's newer values with the same factor.
- RESULT the new cell's mutation proof (fix-review.md step 1, the previous block's mutant): ev/mutant_gate20.diff moves `ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)` inside `if two_zone` in `_dhw_space_starts`. Under `cloud-setup.sh --kernels python3 tests/optimality.py` on a `git archive` copy of the head, it prints `red on SkylakeX Haswell Sandybridge Nehalem`. Each kernel shows `1 of 96 OPTIMALITY CHECKS FAILED`, and the one red is `DHW away-setback: the first space multi-start reaches the plan its anchored seeds reach`, which is the fix's stated reason. The gaps are +0.219049, +0.252215, +0.233933 and +0.219118 at `candidates=5`, matching the body's Q1 to the digit (ev/optimality_gate20_kernels.log).
- RESULT head, unmutated: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`, with `ALL 96 OPTIMALITY CHECKS PASSED` on each kernel (ev/optimality_head_kernels.log).
- RESULT raise payment 6 (gate20) re-judged: it ships single-zone `away_setback` 0.219-0.252 objective units worse on every kernel. So it is not a payment that improves the code, and the race now pins that row. The single-zone DHW stress rows' raise stands as the body derives it.
- RESULT replay re-derivation: main's owner `cpu_ratio` 802.1454 x the b392e366cd factor 1.3273 = 1064.688, and sqrt(2) x the geometric midpoint of 653.4-867.5 = 1064.73. Both match the head's 1064.6876 (ev/replay_rederive.txt). At the head, `budget_wall_s()` = 4932.6 s (82.2 min). `headroom_offenders` is empty at 104 and asks for at least 104 at 103, so 104 is the least cap.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 841bf202a8` exits 0 at origin/main 34f1196f9e. Drivers print `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved` (ev/merge_tree.txt). GitHub's `mergeable_state: dirty` comes from these driver-resolved files only.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are absent from the three-dot diff.
- RESULT CI: `merge_train.py classify 841bf202a8 --pr 4240` read `rc=3 WAIT 841bf202a8eb4290173e44c107503d12a22ab1c6 pending: gate red: none` on every poll from 19:05 to 19:32 UTC (ev/classify_log.txt). No check run exists at 841bf202a8. The CI code run is in progress at the carried head dfd33cdf59, and the live head has since moved to 177eb68a3b, which carries. No owed red was read at any head.
- Not re-derived: K4, R1/R2, S1-S3 and the other figures carried from earlier heads. The delta moves no production or stress line, so they stand as round 2 left them. `env_drift.py --all` was not re-run: the claim file's own diff is unchanged from the reviewed head except for main's context.
