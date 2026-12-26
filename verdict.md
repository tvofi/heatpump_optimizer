Fix review: merge f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d
pending-ci: gate

Round 2 (delta fix review over `9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901..f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`, plus full audit of `ca2af75a9dacc7068d1746f81383be35eba31db9..f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`). No bus nonce was given. Body ref inspected: `396ee9bf59dfe5e15d6de21048fd03a48a6527c2:BODY.md`.

## Prior blockers resolved

1. **setup-worse: cleared.** Dropping the second sharper width (`0.0125` K/zone) removes the `floors_winter_cold` regression at the supported 120 min interval (`dev/audit/harnesses/r12_simplify_p08.py --loop LOSS --every 120`, Linux, lower is better):
   - `floors_winter_cold`, `loss=1.05`, `learn=0`, `seed=0`: base `-47.5220` (`187.0s`), head `-47.3188` (`207.8s`), change `+0.2032` (matches `BODY.md`; Round 1 was `+1.5486` at `every=120` and `+2.39` at `every=180`).
   - `floors_winter_cold`, `loss=1.1`, `learn=0`, `seed=0`: base `-20.5553` (`182.1s`), head `-20.3532` (`187.3s`), change `+0.2021` (matches `BODY.md`; Round 1 was `+5.1250` at `every=120` and `+6.74` at `every=180`).
   - `g2_direct_typ_cold`, `loss=1.1`, `every=120`, `learn=2`:
     - `seed=0`: base `28.2478` (`321.0s`, `loss_scale=1.0531`), head `30.1430` (`435.1s`, `loss_scale=1.0534`), change `+1.8952` (matches `BODY.md`'s min).
     - `seed=4` (unseen in `BODY.md`): base `28.7477` (`298.4s`, `loss_scale=1.0531`), head `25.2992` (`417.0s`, `loss_scale=1.0537`), change `-3.4485` (head better).
     - Combined across `BODY.md`'s Linux seeds 0..3 and unseen `seed=4`: base mean `29.2792` vs head mean `29.8141`, change `+0.5349` (inside both base spread `2.4042` and head spread `6.7527`). The `4/4` worse result on seeds 0..3 is multi-start basin variance, not a systematic regression.
   Carry: R12-SIMPLIFY-P08

2. **class-open: cleared.** `r12_simplify_p08.reached()` reproduced `LEVELS 236: reached 44, inert 185, unreached 7; rows 53` verbatim. Paired Linux single-day checks at `seed=0` (`ca2af75a9da` vs `f6ffcce2a12c`) reproduced `BODY.md` to four decimal places across all 14 `d12` rows checked:
   - Combi direct-slab: `d12c_12` `5241.8942` (identical, `mhw=1522810.4730`), `d12c_13` `11828.0651` (identical, `mhw=1636128.4415`), `d12c_14` `9464.3923 -> 9789.2179` (`+324.8256`, `mhw=1525251.2127 -> 1520842.5799`, `-4408.6328`), `d12c_15` `12179.4435` (identical, `mhw=1606901.0316`), `d12c_26` `586.9810 -> 586.9811` (`+0.0001`, `mhw -0.0010`), `d12c_27` `586.9810 -> 586.9811` (`+0.0001`, `mhw -0.0009`).
   - Direct slab: `d12l_hot` `16.4533 -> 16.4689` (`+0.0156`, `mhw=231.0000`), `d12l_nohot` `11.0454 -> 11.0235` (`-0.0219`, `mhw=0.0000`).
   - Covering and zone-group rows: `d12_08` `89.6146 -> 89.6184` (`+0.0038`), `d12_11` `19.2529 -> 19.2959` (`+0.0430`), `d12_24` `9279.8413 -> 9279.8411` (`-0.0002`), `d12g_08` `88.5373 -> 88.5531` (`+0.0158`), `d12g_09` `28.5202 -> 28.5851` (`+0.0649`), `d12g_11` `25.3555 -> 24.9895` (`-0.3660`).
   - `tests/features_plan.py` lines 12155-12170 explicitly pin both `combi=True` and `combi=False` on both `floors` and `groups` (`(0.0, 0.5)` and `(0.0, 1.0/3.0)`, originals retained).
   Carry: R12-SIMPLIFY-P08

## Judged, not blocking

3. **release-condition: 30 s solve time remains open.** Moved out of this group as in Round 1; release condition still stands for zone set-ups.
   Carry: R12-ONE-ENGINE-CPU

## Notes

4. Note: figure: Prior Note 4 (`tests/optimality.py` removed `_CERT_CLAIMS` entries) and Note 5 (`missed_hot_water` on single-day harness runs) are corrected in `396ee9bf59:BODY.md`. Reproduced Note 5 on Linux (`seed=0`): `floors_winter_cold_hot` `87.9160 -> 88.0893` (`missed_hot_water=3836.2404` on both); `floors_winter_mild_hot` `47.8856 -> 47.8856` (`missed_hot_water=1119.9307` on both).
   Carry: dismissed: corrected in body and reproduced
5. Note: coverage: `combi_direct_35` and `combi_direct_55` followed-plant runs in `BODY.md` are `n=1` per loss (large `missed_hot_water` swings dominate), and `d12` marks `CONF_ROOM_SOURCE_*` and other sensor entity axes `INERT` because live sensor feeds are outside stored-config reachability. Neither branch differs inside `_with_continuation`.
   Carry: R12-SIMPLIFY-P08
6. Note: coverage: `floors_winter_cold_hot` at `loss=1.1`, `every=120`, `learn=0`, `n=4` in `BODY.md` had `+7.9236` (`4/4` worse) inside spread `1615.23 / 1616.50` with identical `missed_hot_water` per seed; `learn=2` improved `-199.44` mean (`-802.38` on seed 2) and `every=30` was `+0.0297`. Not re-run in loop mode here.
   Carry: R12-SIMPLIFY-P08
7. Note: conflict: `git merge-tree --write-tree origin/main` exits 1 on both `ca2af75a9da` and `f6ffcce2a12c`; inherited from D2 base, not introduced by this diff.
   Carry: dismissed: inherited from D2
8. Note: environment: Under shared 4-vCPU VM load (`load average` 13.2-16.7, `thread_factor` 0.38-0.48), full `tests/features_plan.py`, `tests/optimality.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/backtest.py`, and `follow30` `floors_winter_cold` exceeded the 600s per-command cap; `tests/optimality.py` passed every check reached through its DHW no-batch control before cutoff, and all new/modified continuation, comfort, combi, and DHW-walk assertions were verified directly in targeted runs. Live CI remains required before merge.
   Carry: R12-SIMPLIFY-P08

## Checked and sound

- Production diff (`ca2af75a9da..f6ffcce2a12c`): `4 files changed, 54 insertions(+), 193 deletions(-)` (`1 file changed, 22 insertions(+), 23 deletions(-)` vs `9e7ba119bd`). Single `_with_continuation` rule with no per-house or combi exception: rounds corners by `_CONTINUATION_WIDTH_K * zones` (`0.05` K/zone) without DHW, uses `(0.0, 1.0 / zones)` with DHW, evaluates `batch = partial(pair[1], held=False)` inside `run_together`, restores `(0.0, 1.0)` in `finally` before ranking moved starts on true price `pair[0](x, *args)`, and returns `[*cands, *sorted(moved)[:_CONTINUATION_KEPT]]`.
- `dhw_charges.py` / `dhw_planner.py`: removing `walk_to_shortfall` and `WALK_STEPS` keeps the identical shortfall lookup inline. `zone_solver.py` drops the single-zone `demand_terms` swap; `optimizer.py` integrates `tank_span_per_cop` uniformly.
- Removed symbols: zero matches (`rc=1`) across `custom_components/`, `tests/`, and `tools/`.
- Mutation proof (independent Linux run, unmutated exec 0 fails): 14/14 targeted mutants killed — all 8 cited in `396ee9bf59:BODY.md` (`1653`, `1655`, `1656`, `3838`, `1651` drop/swap, `1254`, `1641`) plus 6 extra mutants (drop `held=False`, `_CONTINUATION_KEPT=1`, rank before restore, drop `try/finally` restore, `1/(zones+1)`, non-per-zone width). Targeted checks `NZ_MOVES`, `NZ_MOVERS`, and `GW_BUYS` (`0.6` vs `0.0`) all passed.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc 15518 <= 15518`, `module_excess_loc 19950 <= 19950`, zero budget raises).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only ca2af75a9da`: `claims hygiene: ca2af75a9da ok` (12 `R12-SIMPLIFY-P08` lines in `tests/golden/claimed_drift.txt`).
- `python3 tests/mutation_table.py --base ca2af75a9da --max 0`: exit 1 with 39 stale pins, byte-identical (`diff` rc=0) to base `ca2af75a9da` against `ab7f45c2ad69` (zero new stale pins).
- `python3 -I tools/audit/seat/ref_privacy.py`: `body-lines` on `396ee9bf59:BODY.md` rc=0; `guard --ref refs/heads/handoff/r12-simplify-p08 --commits ca2af75a9da..f6ffcce2a12c` rc=0.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: empty diff vs `ca2af75a9da`.
- Role contract check: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/fix-review.md` is empty.

## Not run

Full `tests/features_plan.py`, `tests/optimality.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/backtest.py`, `tests/features.py`, `tests/env_drift.py --all`, `follow30` `floors_winter_cold` on Linux, full `d12` 53-row sweep (14 moved/combi/direct-slab rows re-run), and architecture score (`hub_solve_writes`). Left to live CI or already covered in `396ee9bf59:BODY.md` / prior local run.
