Fix review: blocked 7544061ff488bdf568a1498ed7c3c1116c703e47 defect: the cold all-off ranking in HeatPumpOptimizer._solve_space ships an undescended plan that the DHW planner prices the coil from, while the warm re-solve publishes another; the coil-wood pair is red on CI and reproduces here on all four kernels

bus-nonce: 32fd139c2ebbfb0015292ec584fc25e9

## Block

- Path: `custom_components/heatpump_optimizer/optimizer.py:5144-5145` (the `warm_start is None` all-off ranking). Risk: on any cold DHW solve where the all-off plan wins the ranking, `_co_optimize` prices the coil from that undescended plan. The warm re-solve then descends away from it and publishes a different plan. The body's opening claim, that "the plan that ships is the one the hot-water planner forecast the coil from", fails in that case.
- CI evidence, natural trigger: `tests / fast (3.14, 2/4)` job 148304641227 at `2140612bf629c46975c485a2c3ba7904c8fd7685` concluded `failure` on `the wood temps the DHW planner prices the coil at are the published plan's` (1.1728 K) and `and the draws it credits ...` (0.009930 kW). Between that head and this one the only change is a comment in `tests/env_drift.py`, so the production code is identical. Whether this head's own `fast (3.14, 2/4)` goes red depends on which runner class it draws.
- Reproduced here by perturbation: with the predicate forced true (`... - 1e-9 or True`), the coil-wood block fails under `cloud-setup.sh --kernels`, `red on SkylakeX Haswell Sandybridge Nehalem` (`ev/coil_wood_forced.txt`). Unforced, it passes here.
- The fixer's own `BLOCKED.md` (`b03c100996`) records the same cause and leaves it unrepaired, pending a ruling on whether the cold DHW solve may descend from the all-off plan. That is a code defect, not paperwork, so it blocks (fix-review.md C5). The repair, or a re-cut of D0-s3-02's "ranked, not descended" design, is the designer's or the owner's call. It is not this review's.
- D12: the wood-tank coil row (DHW present, wood tank, cold ranking fires) is reachable and untested. The matrix's `present | yes (clamp) | no` row cites the `R11-OUTSIDE-START-APPROACH` wood-tank row, but that row does not drive the ranking to fire, so the coil agreement goes unchecked exactly where it breaks.

## Findings

- The repair needs a ruling first: whether the cold DHW solve may descend from the all-off plan when that plan wins, which departs from D0-s3-02. The fixer's measured candidate repair (descend from `[off]` only when it wins) still leaves Haswell at 0.144 K, over the 0.05 K cap, so it is not sufficient as measured either. Carry: dismissed: pending owner or orchestrator ruling, already asked as the `Question:` of BLOCKED.md `b03c100996`; this verdict adds no new destination.

## Evidence

- Round: first verdict on this PR. No verdict on `verdict/4183` or `probe/rev-4183-*` names `2140612bf629c46975c485a2c3ba7904c8fd7685`, so the packet's scope was `full`.
- Head: the PR head read by REST is `7544061ff488bdf568a1498ed7c3c1116c703e47`, the SHA measured here (`ev/HEAD.txt`).
- Merge with main: `git merge-tree --write-tree origin/main 7544061ff4` exits 0 with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`, so there is no conflict.
- `VERSION`, `manifest.json` and the `RELEASE_NOTES.md` heading are untouched in the three-dot diff.
- Mutation proof, re-run at this head against the `#224 stage 3` block: NULL passes 10 of 10. `GUARD_OFF`, `BOOLOP`, `CMP_BOUND` and `STMT_DEL` (the `power, shipped = off, scope` line) are each killed by the check written for them (`ev/mutants_stage3.txt`). The pinned rows are real.
- `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- CI at this head, read by REST: `gate` failure and `tests / nightly-status` failure. `fast (3.14, 1/4, 2/4, 4/4)`, `replay`, `closures`, `coverage`, `mutation` and `instrument-self-tests` were still in progress when this verdict was written. `merge_train.py classify` was reading `WAIT ... gate red: none`. The block above does not rest on CI's outcome at this head.
- Not re-derived: the owner-replay CPU figures (1299.7 -> 1069.7 s) and the `start_below_band` claim figures. The block makes them moot for this round.
