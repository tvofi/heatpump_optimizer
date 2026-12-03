R11-SEAM-learners-freeze-walk. The brief's outcome (3): the round-10 carry (items 4b518e5d, scaled settling tail) is dismissed on the record now in `dev/audit/harnesses/boost_press_tail_walk.py`'s header. No production line changes.

The explanation the carry asked for. A heat-free freeze moves the 03:00 row of `house_heat_loss_scale` without moving the learner. The house heat-loss learner (`fabric_learning.fold_house_heat_loss`, run by the coordinator's `_async_learn_house_heat_loss`, not `sysid.py`) only skips folds under `space_learning_frozen`. Every freeze arm folds a subset of `null_no_boost`'s folds, with zero extra. The null's scale is not stationary within a day: an hour-structured replay residual (+0.0435 K at 01:00, -0.0232 K at 08:00, overall -0.0005 K) swings it 3.0 to 3.5 % each day. A freeze removes a contiguous block of that oscillation, and the 03:00 row reads the partial sum the block leaves. That is also why the walk is not monotone in the tail. Removing the walk lies outside the freeze's sample selection: it needs a learner that folds a day's hours in balance, or a replay with no hour-structured residual. Either one is a design, not a build, so no learner fix is made here (the brief's stop).

The precondition. No tail formula keeps every press arm within the bound in a way that is not tied to the scenario's hours. `production` leaves the floor-priced arms over the bound. `slope3h` passes every arm at the scenario's hours, priced and flat, but fails with the windows one hour later. The bound itself, |C(press_120x1_full)|, ranges 0.0002 to 0.0062 across those four runs, so it sits inside the selection's scatter. Nothing is raised for the owner: outcome (2)'s test is not met.

## Head

`a4fdc4394de1d99d2aee2f568cbdcb4e90ff2cc9` merges main `7c9ffb6` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`ad8d5bdb712cd9765ca6ff639f28fb1a483c2b90` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4015.md`. The authored code head is `32d8c85486f6cbf02bf939fdabbd2246e5c64893`.

`46f8a8eee90fa4fdcbe5489994bf3b3d2931bf5d` merges origin/main `5b5d86ff38` into the authored code head `32d8c85486f6cbf02bf939fdabbd2246e5c64893` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

32d8c85486f6cbf02bf939fdabbd2246e5c64893, merge base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 (origin/main at 2026-12-02 14:40 UTC, which carries R11-OWNER-BOOST-DURATION, #3998). Every arm ran at the durations #3998 ships (the 240x1 and 480x1 press arms included). Harness sha1s at the head: `boost_press_tail_walk.py` ddf934aa42c2cfb39733c69c9d3c1dbea8f77e1e, `boost_freeze_fold_walk.py` ff0a5dbcf5482d57c7f437c287a526bc34ea4965.

Carry 0 (the scaled settling tail): delivered here, outcome (3), measured and recorded in `dev/audit/harnesses/boost_press_tail_walk.py`'s header with `dev/audit/harnesses/boost_freeze_fold_walk.py`.

## Mutation proof

n/a: no production line, and no gate script, changes. The diff adds one harness, a `--shift H` option and a header record to another, and an INERT read entry. The one behaviour added to a harness, `--shift`, has its mutant run as data: with the assignment to `bdr.BOOST_STARTS` absent, `--flat --shift 1 full slope3h` reproduces the unshifted flat run's arms. The figures below show the two runs differ (`press_120x1_full` C -0.0062 unshifted vs +0.0002 shifted), so the option is not vacuous.

## Null control

- The learner's null is `null_no_boost` (no press, no freeze). Its folds are the set each freeze arm's folds are checked against: `FOLDS` prints `skipped`/`extra` per arm, and the null prints `skipped 0, extra 0`.
- The heat's null is each press arm's freeze twin. C holds the freeze's selection fixed. `NULL CONTROL` (C under `none` against `full`) reads SEES: priced 0.0496 vs 0.0052, flat 0.0615 vs 0.0062.
- The plan's null is `--flat`. The hour-structured residual and the daily swing persist at flat prices (2.1 to 3.0 %), so they are not the price-shaped plan alone.
- For hour selection, `CONTROL` prints the same-size random skip, seeds 0..199. For f10, the priced hour-selected -0.0086 lies inside the random 5-95 % band [-0.0160, +0.0076]. The flat -0.0188 lies outside [-0.0140, +0.0077]. So at this scale, which hours a short freeze skips is indistinguishable from a random skip under priced plans, and distinguishable under flat ones.
- For the formula's hours, `--shift 1` is the control that moves the windows and nothing else.

## Figures

All runs `PYTHONPATH=tests/hastub:tests:custom_components` at merge base 6aee1e5b with this diff's harnesses, OPENBLAS_CORETYPE=Haswell (`cloud-setup.sh --check`). C is `leak()`: the press arm's largest-magnitude 03:00 gap from its freeze twin, over the pre-boost row. The bound is |C(press_120x1_full)|, the same run's.

- `python3 dev/audit/harnesses/boost_press_tail_walk.py production basecap full none slope3h` (priced, 72 min): NULL CONTROL SEES; BOUND 60x1, 120x1, 10x4, 240x1 and 480x1 PASS (|C| at most 0.0031 vs 0.0052); 10x1 C +0.0049 and 30x1 C +0.0079 UNCHANGED (equal to basecap, ungated); PERTURBATION press_240x1_none C +0.0548 FAIL (seen). Freeze twins under production: `worst` from -0.0040 (10x4) to -0.0198 (30x1), against null_no_boost +0.0024. slope3h press arms max |C| 0.0037 (480x1).
- `python3 dev/audit/harnesses/boost_press_tail_walk.py --flat production basecap full none` (58 min): NULL CONTROL SEES 0.0615 vs 0.0062; BOUND 60x1 through 480x1 PASS (max |C| 0.0042); 10x1 C +0.0085 and 30x1 C +0.0052 UNCHANGED; PERTURBATION C +0.0573 FAIL (seen).
- `python3 dev/audit/harnesses/boost_press_tail_walk.py --flat full slope3h`: slope3h press arms max |C| 0.0046 (480x1) vs bound 0.0062. All seven are within it.
- `python3 dev/audit/harnesses/boost_press_tail_walk.py --shift 1 production basecap full slope3h` (run through a wrapper that makes the same `BOOST_STARTS` assignment): bound 0.0034. slope3h 120x1 |C| 0.0037 is over it. production 30x1 C +0.0091 UNCHANGED.
- `python3 dev/audit/harnesses/boost_press_tail_walk.py --flat --shift 1 production basecap full slope3h` (the same wrapper): bound 0.0002. slope3h 10x1 +0.0092, 60x1 0.0005, 120x1 0.0062, 10x4 0.0019 and 240x1 0.0021 are over it. `press_30x1_full` C -0.0104. BOUND FAIL on production's five gated arms.
- `python3 dev/audit/harnesses/boost_press_tail_walk.py --flat --shift 1 full slope3h` at the head, through the landed flag: prints `BOOST_STARTS: (8.0, 13.0, 19.0)`. Its 14 `WALK press_*_{full,slope3h}` lines match the wrapper run's byte for byte (`diff` exit 0), so the wrapper figures above are the flag's.
- `python3 dev/audit/harnesses/boost_freeze_fold_walk.py` (priced): FOLDS null 178 after the fork; f120 64, skipped 114, extra 0; f10 160, skipped 18, extra 0. PROFILE (null, 240 folds) 01h +0.0435 ... 08h -0.0232, overall -0.0005. SWING null per day 0.0301 to 0.0371 from day 07 on. DECOMP measured vs predicted: f120 -0.0045/-0.0079, -0.0048/-0.0079, -0.0077/-0.0126; f10 -0.0027/-0.0047, -0.0051/-0.0086, -0.0052/-0.0086. CONTROL f10: random median -0.0045, 5-95 % [-0.0160, +0.0076], hour-selected -0.0086.
- `python3 dev/audit/harnesses/boost_freeze_fold_walk.py --flat`: FOLDS identical counts, extra 0. SWING null 0.0206 to 0.0301 from day 07 on. DECOMP f120 -0.0078/-0.0115, -0.0050/-0.0083, -0.0101/-0.0141; f10 -0.0094/-0.0103, -0.0060/-0.0188, -0.0026/-0.0188. CONTROL f10: random [-0.0140, +0.0077], hour-selected -0.0188.
- The 0.14 to 0.91 ratio in the header is measured over predicted, over the twelve DECOMP lines above.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 2 script(s) run, 35 scoped out` (tests/doc_claims.py, tests/entities.py). `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: ALL 449 checks PASSED. `PYTHONPATH=tests/hastub python3 tests/entities.py`: ALL 2851 ENTITY CHECKS PASSED. run_always: `tests/env_drift.py --claims-only 6aee1e5b` ok, `tests/closure.py selftest` 118 PASSED, `tests/layout.py` ok, `tests/harness_headers.py` 112 PASSED. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `python3 tools/pr/ci_predict.py --base origin/main --apply-inert` wrote the INERT read `tests/harness_headers.py: dev/audit/harnesses/boost_freeze_fold_walk.py` and then predicted no red.

## Red checks

- `governance / policy-docs` (run 46946095230): `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`, from `machinery_ratchet.py`. Inherited from main: the same 453 reproduces locally with `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head ad8d5bdb712c`, and this PR's diff touches no ratchet file. The anchor re-record that clears it is PR #4012 (`fix/r11-machinery-target-anchor`, open); this head goes green once #4012 merges and main is merged in. The cheaper detector already exists: that same command, seconds against the CI job's 2 minutes, run before a handoff; its standing cost is the base fetch, which a seat already pays.
- `pr-contract / pr-contract`: `check governance / policy-docs is red and ## Red checks does not name it`. It is the body rule and not a code failure; this section answers it, and the check clears on the next body event.
- `gate`: `FAIL run(s) [46946095230] at this head are still being judged; their gate decides`. It only mirrors the policy-docs run above and clears with it. No separate cause.

## Forward-carry

- The house heat-loss learner's 03:00 row samples a daily swing of 3.0 to 3.5 % (2.1 to 3.0 % at flat prices) on `tests/boost_drift_replay.py`'s converged twin, driven by an hour-structured replay residual whose source is not established. A later stage touching the learner, or judging any freeze or tail against a single daily row, must state its bound against that swing. It must re-measure with `dev/audit/harnesses/boost_freeze_fold_walk.py` at its own merge base, null `null_no_boost`, `--flat` as the plan control, and `boost_press_tail_walk.py --shift` as the hours control. A bound inside the swing judges the hours, not the heat (here |C(press_120x1_full)| 0.0002 to 0.0062 over four runs). Removing the walk is a design (hour-balanced folding, or a replay with no hour-structured residual), not a sample-selection fix. Carry: dismissed: carried into R11-RECUT-sysid's roster brief by the orchestrator (roster-drain append-carry), since carry_audit.py GROUP_TOK refuses a mixed-case group id

## Friction

- brief: stale: the brief names `custom_components/heatpump_optimizer/sysid.py` as the interval learner the freeze moves. The learner whose scale walks is `fabric_learning.fold_house_heat_loss`, run by `_async_learn_house_heat_loss` in coordinator.py, which this record names instead. Carry: dismissed: recorded in this body and the harness header, and the brief is spent by this group


