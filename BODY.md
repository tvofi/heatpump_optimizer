R11-D0-SOLVER-BASINS: the three multi-start carries #4174 handed this group, disposed at main's five-start DHW space seed set under the orchestrator's ruling of 2026-12-09 (option (B), mandate 6893738184): D0-s1-01 is recorded as an accepted residual of the multi-start, no `tests/replay.py` `COST_BUDGETS` row moves, and no production line changes. Every figure below was taken at this head, whose production tree is origin/main's, except the `screen` and `conv` lines, taken at b326cbcf0e on the same production tree.

What the diff holds:
- `dev/audit/harnesses/r11_d0_solver_basins.py`: the per-seed basin harness (`probe`, `screen`, `conv`) that measured the stop at b326cbcf0e, which a later change to the DHW path's space seed set re-runs (fixer.md step 18). Classified by `tools/pr/ci_predict.py --apply-inert` (`tests/closures.json`, an inert read of `tests/harness_headers.py`).
- The stop's `BLOCKED.md` and `blocked-evidence/` are removed, so neither reaches main.

## Head

`0a0ba542fd5351a1334740ccdf1173d2bfbf7a8e`: merge base `0f62c9d2cc74fede129f514a484e58f5d0f5da92`, where every figure was taken; origin/main has since moved to `fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc` (2026-12-09T04:48:36Z, `date -u`), and `git merge-tree --write-tree origin/main HEAD` reports no conflict. Kernel: Haswell (`OPENBLAS_CORETYPE` pinned by `tools/audit/seat/cloud-setup.sh`) unless a line names all four.

## Mutation proof

n/a: the diff adds no production line. `git diff --quiet 0f62c9d2cc74fede129f514a484e58f5d0f5da92 HEAD -- custom_components www && echo NO-PRODUCTION-DIFF` prints `NO-PRODUCTION-DIFF`, so no mutant exists to draw. The round's vacuous probe (`vacuous_probe.py` of proto/vacuous-probe, `--head HEAD --base 0f62c9d2cc`) prints `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Null control

- The committed harness reproduces the stop's evidence: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe winter_typical winter_moderate flat`, its `cpu=` fields stripped, is `diff`-identical to the first 33 lines of `blocked-evidence/probe_main.txt` at b326cbcf0e (the `diff` printed nothing and the `&& echo PROBE_REPRODUCES` printed).
- The flat two-zone cell is the probe's own null control: on flat prices no thermostat-anchored seed beats the shipped plan (best `ref` d=+0.118517, `refrank0.35` +0.788750, `refrank0.2` +0.778663).
- The seven-start cost arm has its own control: the same scratch tree cut to five starts (`HPO_SEVEN_N=5`) reads `cpu_ratio` 633.4072 against main's 629.494 on the same box, so the variant's construction adds no cost of its own (+0.6 %, `## Figures`).

## Figures

- D0-s1-01 at this head, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe winter_typical winter_moderate flat`: winter_typical shipped 88.534453, the thermostat 0.35x seed refined alone 87.776365, gap +0.758088; winter_moderate shipped 107.087218, the thermostat 0.2x seed 106.856303, gap +0.230915. Both equal #4174's finder figures at main.
- Seven-start replay cost, `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` (the `cost.cpu_ratio` of its `<<<replay-json>>>` line; graded `value > cap` against `COST_BUDGETS["owner-2026-10-30-away.json"]["cpu_ratio"]` 589.6842), box A: main 629.494, the scratch tree at five starts 633.4072; box B (the container after a restart, run in sequence): seven starts 858.1635, main 642.5624. Seven starts over main on one box: 858.1635 / 642.5624 = 1.336, and 858.1635 is over the 589.6842 budget by 268.5 (main on box B is itself 52.9 over it). The box-A seven-start run was killed by the restart before it printed and is not counted. The seven-start tree is main plus #4174's plumbing (commit 3367e9cef8 reverse-applied to `optimizer.py`, which passes the reference thermostat's schedule into `_solve_space`) with the DHW branch of `_space_starts` returning main's five starts in main's order plus `_price_ranked_start` at 0.35x and 0.2x of the reference energy cut to the headroom; scratch only, not in this diff.
- Cheaper descent per added seed, measured at b326cbcf0e and failing (re-run with the committed harness): `... r11_d0_solver_basins.py screen` (truncated-descent screening, K in {5, 10, 20} iterations then the top 3 or 5 refined): winter_moderate +0.023 to +0.167 above the shipped plan at every K, flat +0.061 to +0.361, CPU 1.0-5.7 s against the production call's 0.7-2.7 s; winter_typical reaches -0.760 at K=5 only, -0.342 at K=10. `... r11_d0_solver_basins.py conv winter_typical winter_moderate` (iterated polish, six restarts per seed): the shipped winter_typical seed polishes 88.5345 -> 88.3724 (-0.162 of the -0.758 gap); winter_moderate prod2 107.0872 -> 107.0631, against 106.8563.
- Carry 4692015b, flat-fee null control at main's set: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py --prelude 'from golden import make as _mk_golden, START as _G_START' "# --- #1 null control and directional shift at the solver"` reads `ok   a flat fee moves no energy INTO either half of the day — the null control` on SkylakeX, Haswell, Sandybridge and Nehalem (the run then stops at the block's later `NameError: name '_Coord'`, which the prelude does not supply). The block's own `_fee_plan` values, printed by a scratch copy of the block that also returns the optimizer result, identical on all four kernels: no fee objective 91.208254 (Haswell 91.208255) at 61.7496 kWh, fee 0.25 objective 109.396637 (Haswell 109.396636) at 60.7133 kWh; day 42.97 -> 41.99 kWh, night 18.78 -> 18.72 kWh. Both halves fall under the uniform fee, against #4174's B seed set (day 42.97 -> 46.65, night 18.78 -> 16.63).
- Carry 476fc3b1, `race.py` of round 11's D0-s1 at this head (`D0S1_OUT=<scratch> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D0/s1/race.py --cell <cell>`; its `warm` challenger is the production L-BFGS-B run plus restart from the best challenger at maxiter x10):
  - `optimizer.py/winter_moderate/twozone-dhw-24h`: f_prod 107.087218, `warm` 106.021233, gap 1.06599 (`best=warm`); `seeds` 106.021341. f_prod equals the cell's recorded value at baseline 92d38ecb to every printed digit.
  - `coordinator.py/summer_negative/coord_all_features`: call 0 f_prod 2.167111, `seeds` and `warm` 1.924249, gap 0.242862 (`best=seeds`); call 1 f_prod 1.879288, `warm` 1.876940, gap 0.002348. Recorded at baseline 92d38ecb: call 0 f_prod 2.061776, gap 0.137611; call 1 f_prod 1.879206, gap 0.
- `python3 tests/closure.py select --diff 0f62c9d2cc74fede129f514a484e58f5d0f5da92`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out` (tests/doc_claims.py, tests/entities.py).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 461 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Class enumeration, `grep -n -E "_starts|seed|multi_start|basin" custom_components/heatpump_optimizer/optimizer.py` at this head: the seed sets it returns are `_space_only_starts` (space-only path), the DHW `_solve_space` inline set, `_cap_tighten_starts` and `_warm_start_starts`. Disposition: none changed by this diff; D0-s1-01 and both 476fc3b1 cells are residuals of the DHW `_solve_space` set (`## Forward-carry`); the others carry no finding of this group.

## Red checks

none

## Forward-carry

- Carry 0, residual D0-s1-01 (item 3f1c87a8): the DHW path's first space multi-start ships winter_typical +0.758088 and winter_moderate +0.230915 above a thermostat-anchored seed's plan at main's five-start set (`## Figures`). Holding both winning seeds takes seven starts, whose owner replay reads `cpu_ratio` 858.1635 against the 589.6842 budget (1.336x main's 642.5624 on the same box), and neither truncated-descent screening nor iterated polish reaches the winning basins at lower cost. A later seed-set change re-runs `dev/audit/harnesses/r11_d0_solver_basins.py probe` at its checkout and at its merge base, and is legitimate only with the replay `cpu_ratio` measured inside its budget or a raise ruled first. Carry: dismissed: accepted residual of the multi-start at main's five-start set, orchestrator ruling 2026-12-09 option (B), mandate 6893738184
- Carry 1, residual 4692015b, the flat-fee basin: at main's set the fee solve moves energy out of both halves (day 42.97 -> 41.99, night 18.78 -> 18.72 kWh) and the null control passes on all four kernels (`## Figures`). The lower-objective fee basin #4174 measured exists only under a wider seed set, so it returns with any change that widens the DHW space seed set, and that change re-runs the block on all four kernels. Carry: dismissed: latent at main's five-start set, decided with D0-s1-01 under orchestrator ruling 2026-12-09 option (B), mandate 6893738184
- Carry 2, residual 476fc3b1, the `warm` winter_moderate cell: at main the `warm` gap of `optimizer.py/winter_moderate/twozone-dhw-24h` is 1.06599, the D0-s1-01 finder's own winter_moderate cell and figure (its claim: 1.066), so it is that finding's residual and not a separate one. Carry: dismissed: the D0-s1-01 finder cell itself, measured at main, accepted with D0-s1-01 under orchestrator ruling 2026-12-09 option (B), mandate 6893738184
- Carry 2, residual 476fc3b1, the coordinator summer_negative/coord_all_features cell: at main its first call keeps a seed-set gap of 0.242862 (`best=seeds`; 0.137611 at baseline 92d38ecb), a residual of the same DHW multi-start that the ruling's text does not name. The +0.4400 figure #4174 recorded has no stated rule or instrument in #4174's body, so it cannot be compared; the `race.py` gap above is the re-measurement. Disposition pending owner confirmation of whether option (B) covers it. Carry: R11-D0-SOLVER-BASINS (item 476fc3b1)

## Friction

- `brief-seven-start-cost`: `stale`: the group's brief and #4174's body give the sixth-start cost as `cpu_ratio 1178`, a figure of #4174's B seed set, not of a seven-start set; this head measures the seven-start set directly (`## Figures`). Carry: dismissed: superseded by the seven-start measurement in this body's Figures
- `replay-cost-box`: `cost`: main itself reads `cpu_ratio` 629.494 over the 589.6842 budget in this container, so a container reading is comparable only as a ratio to main on the same box, which `## Figures` reports. Carry: dismissed: the budget is derived from CI's Linux readings by its recorded rule; CI is the authority

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
