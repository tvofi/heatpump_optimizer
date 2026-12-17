## Re-cut

Round 4 of this pull request, repairing `Fix review: blocked ed94ab1ad3b723f8797ac800fd058f836266da12` (round 3, `refs/heads/probe/rev-4295-f912b67e`, commit `79e8874f`). Each section below is the full state at this head. Every figure in it was re-taken in this pass. Earlier rounds' figures are dropped. The reviewer measured the round-1 and round-2 resolutions at ed94ab1a, and this pass re-measures them under `## Figures`.

## Head

Round-4 repair on `dd095734`, head `65e64da0345c8c91601950a603d663253a7f88fd` (the triage commit `899cd3184` merged with origin/main `a4f1fc60c8`): records the `survivor_triage` verdict for `coordinator.py:1093 RETURN_DEL` (equivalent: the arm's `return None` is the function's fall-through value), merges origin/main `a4f1fc60c8`, and re-measures the raise figures (`## Raise justification`). No production change.

`e782404ea294355cec7b42bde3cbc2eeec47bee1` merges the authored code head `479845e676b17d64c0b81fff5d4d5332c9a7479e` and then merges origin/main `870a610b01` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

**Merge-main repair** (`dispatch/fixer-r11-outside-hybrid-source-p4-4295-mm-1217`): `479845e676b17d64c0b81fff5d4d5332c9a7479e` merges origin/main `870a610b01` into `1bd00f75dd43287c5f3a490e1435907bc929b30a`, measured 2026-12-17T02:06Z. The merge drivers resolved every file but one: `dev/audit/harnesses/r11_outside_hybrid_source.py`, where main's part-3c block (`n6`, `dr3-loop`, #4297) and this branch's part-4 block (`part4 planned`, `part4 settled`) both added code after the single/two-zone loop. Resolution:
- Both blocks are kept, 3c first. No case is duplicated: 3c drives `away.estimate_recovery_hours` and the learners' season, and part 4 drives the planned fuel and the settled snapshot and ledger.
- Part 4 now reuses 3c's imports where they overlap (`hybrid_source as _hy`, `const as _c`, `FakeHass as _FakeHass`, `timedelta as _timedelta`), so its own `_p4_hy`, `_p4_const`, `_P4Hass` and `timedelta` imports are gone.
- `dr3-loop` calls `_fold_flow_lift(c, ts, c._commanded_split())`. Main's c6628769c2 added the `split` argument and left this harness call unchanged, so at origin/main `870a610b01` the harness exits 1 with `TypeError: _fold_flow_lift() missing 1 required positional argument: 'split'`. That fix is to the harness only.

No production code changed in the resolution (`git diff origin/main HEAD --stat -- custom_components www` equals `git diff $(git merge-base origin/main HEAD) 1bd00f75dd -- custom_components www`'s file set).

Harness at both ends (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py`):
- At `1bd00f75dd`: rc 0. At the merged head, with the `n6`/`dr3` lines removed, the output is byte-identical to it (`diff` prints nothing).
- At origin/main `870a610b01`: rc 1 at the `dr3-loop` TypeError above. The merged head's lines other than part 4's and 3c's are byte-identical to main's, and its `n6` line is identical to main's.
- At the merged head: rc 0, 65 lines.
- Perturbations. With `hybrid_source.settled_snapshot` returning `{}`, the harness exits 1 at `assert _p4_s_ok == ...`. 3c's own perturbation is delivery on/off: `dr3-loop tz=True` reads `flow_bias_k 11.497, flow_samples 119` off and `0.0, 0` on_deliv, and `n6` reads `pump_only=24.00 h` against `source_topup=20.25 h`. Had either arm not read its input, the rows would print one value.

Vacuous probe at the merged head (round note): `python3 vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body BODY.md` read `rule C 2` first. Main's merge had shifted two of the line reverts, `coordinator.py:5812 -> 5816` and `10068 -> 10070`, so their proofs no longer matched. Both were re-taken at `479845e6` with `--cmd SURF`, both `PROOF` (`## Mutation proof`), and the probe now reads `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`.

Scoped gate at `479845e6`: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` returned `rc=0`, with `merged structure STRUCTURE RATCHET PASSED`. Its one `WARN`, `unpinned sites 7`, names the 7 sites answered under `## Unpinned sites`. Other checks run here: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`, and `python3 tests/doc_claims.py` printed `ALL 473 checks PASSED`. `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 39 script(s) run, 3 scoped out`; those 39 are left to CI.

`timeout 1200 python3 tests/mutation_table.py --pin-killed --base origin/main` reported `PIN KILLED -- 7 new unpinned site(s) against 870a610b01`, the same 7 sites. It hit its bound (`rc=124`) during the driver baselines, before any verdict, so this seat pinned nothing. `mutation-autofix` pins `custom_components/` after the push.

Previous round:

`1bd00f75dd43287c5f3a490e1435907bc929b30a` merges the authored code head `15b11fe257c78a21286f7c6f524797560c020990`.

Code head `15b11fe257c78a21286f7c6f524797560c020990` builds on PR head `a0d1f3c13cb1d299b304f8ff1df64f53f7235d00` (`ci: pin killed mutants`, the mutation-autofix bot on ed94ab1a). Merge base `7c4763c024278bf0069601d5aa0c47791942471e`. `git merge-tree --write-tree origin/main HEAD` rc 0 against origin/main `3efca419f5`, measured 2026-12-16T23:49Z, so no merge was owed.

This change implements Part 4 of the approved `design/r11-outside-hybrid-source` design for `#4001` (Credit: Markus8510). It covers planned hybrid fuel (`_planned_fuel_sek(h, source_kw)`, `valve_store.source_planned_sek`), the refill cap at the active source's price (`valve_store.cap_deferred_cost`, `_deferred_energy_cost`, `_start_gap_cost`, `_settle_horizon`), the settled snapshot and hybrid month basis (`pending_settlement`, `settled_snapshot`, `HYBRID_FUEL_BASIS_META`, `SavingsMonth.saving_hybrid_cost`), and the card's hybrid notes and D7 wood+hybrid pin (`tests/config_flow_steps.py`). The month's hybrid fuel is the replay of each settled interval under the source that interval opened with (`_observe_hybrid_interval`, `hybrid_source.settlement_step`, `take_settled`).

Repairs in this round:

1. **The block: the settlement span takes the settlement's own pairing window** (`coordinator._settlement_span`). The span was refused past `HOUSE_LOSS_MAX_SAMPLE_HOURS` (1.5 h, the fabric learners' window). The settlement still paired up to `accuracy.pairs_interval`'s 2.0 h, so a gap in (1.5 h, 2.0 h] booked unpriced hours and locked the month `not_counted`. The span now exists exactly where `pairs_interval` holds on the pending settlement's own age (`pending["when"]`, the clock `_record_accuracy` pairs on). That closes the domain by its rule, not by the two measured points: one predicate, owned by `accuracy.py`, read by both the settlement and its replay. Alternatives considered:
   - Making a `None` replay on a priced, available opening book no unpriced hours. Rejected: it books zero fuel for an interval the source may have heated, a guess that overstates the saving, and it would also hide a genuine replay failure.
   - Raising the learners' bound. Rejected: that widens the fabric learners' window, which is a separate contract.
2. **`_settlement_span` takes the pending settlement, not the coordinator.** The inputs are passed in (`fixer.md` step 17). The function is no longer handed the coordinator, so `tests/seam_map.json` drops `coordinator._settlement_span`. `coord_footprint` reads `2497 -> 2493` against the PR head, and `class_excess_loc` was re-recorded down from `16607` to `16600` (reason in commit `8d66cad2f9`).
3. **The other `None` paths of the settled replay, enumerated.** `_observe_hybrid_interval` hands `_hybrid_replayed` the settled replay. That replay is `None` in exactly three ways:
   - (a) `settled_step is None`: the opening was not priced and available. `settled_snapshot` books by the opening's `hybrid_reason`/`hybrid_cost` (basis only, or unpriced where no price), and `settlement_step` is pinned by value (`part 4 settlement_step`).
   - (b) The interval is `None`: no fabric interval, and no span. After repair 1, that happens only without an opening sample, or where the settlement does not pair. In the second case `_accumulate_energy` never runs `settled_snapshot`. The census check `part 4 _settlement_span` drives every pending age from 0 to 2.5 h in 3-minute steps.
   - (c) The replay raised (`_hybrid_replayed`'s `except`). This path is kept fail-closed, as unpriced hours. A replay that raises leaves the source's heat unknown, and `fixer.md` step 17 says missing input refuses rather than guesses. Booking zero would overstate the saving.

   An opening sample is missing only before the first house sample after a start, when no settlement has opened either.
4. **Survivors K3 and K5.** K3, `take_settled`'s clear-after-read: kept, and killed by a direct check (`part 4 take_settled: a replay books once`). The clear guards a settlement that runs without a fresh replay. Without it, the last replay is booked twice: the reviewer's `G_double_settle` arm reads `fuel_sek 5.44` under the K3 mutant, against `2.72` with the guard ($EXPORT/ev/gaps_K3mutant.log, re-read here at the head). K5, `_planned_split(...)[0]` against the space-plus-DHW sum: killed by the census check. Its pending settlement plans 1.0 kW of space and 2.0 kW of hot water, and the span's power must read 1.0.
5. **Mutation pins.** `python3 tests/mutation_table.py --pin-killed --base origin/main` refused at first on a stale ledger row, `_settlement_span GUARD_OFF 03392f40`, which `mutation-autofix` had pinned on the line repair 1 rewrites. The row is deleted in `15b11fe2`. The re-run reached its 3300 s bound (rc 124) after its baselines and before any verdict, so this seat pins nothing. Each of the 7 sites `ci_predict.py` lists is measured under `## Unpinned sites`, and `mutation-autofix` pins `custom_components/`.

## Mutation proof

`SURF` is `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`; `PLAN` is `env PYTHONPATH=tests/hastub python3 tests/features_plan.py`. Each `PROOF` line is `python3 tools/audit/seat/mutant_run.py --probe --diff 7c4763c024...HEAD --mutant '<site>' --cmd <check>`. `hybrid_source.py` and line 1102 are unchanged since `45867f1d`; line 1100 took its final form at `8d66cad2`, so its three mutants are re-proved at `15b11fe2`:

- At `15b11fe2`, `--cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1100 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- At `15b11fe2`, `--cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1100 CMP_BOUND: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. At `45867f1d`, before the census row with an opening stamped at the settlement's instant, it read `SURVIVED`.
- At `15b11fe2`, `--cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1102 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- At `45867f1d`, `--cmd SURF`: `PROOF custom_components/heatpump_optimizer/coordinator.py:1100 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`3600.0 -> 7200.0` on the pending's age), and `PROOF custom_components/heatpump_optimizer/coordinator.py:1102 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`[0] -> [1]`, hot-water power)
- At `45867f1d`, `--cmd SURF`: `PROOF custom_components/heatpump_optimizer/hybrid_source.py:147 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (K3, `take_settled`'s clear)
- At `15b11fe2`, `--cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6395 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- At `15b11fe2`, `--cmd PLAN`: `PROOF custom_components/heatpump_optimizer/optimizer.py:6399 RETURN_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

The rule C line reverts `vacuous_probe.py` lists, each restoring the merge base's text, were all re-taken at `15b11fe2` with `--cmd SURF` (coordinator.py, ledger.py) or with `--cmd PLAN_SPANS`, where `PLAN_SPANS` is `env PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/features_plan.py --plan <file>` and the file names the two spans `R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 ...` and `R11-OUTSIDE-HYBRID-SOURCE-P4 part 4 ...`, which read `ALL 18 FEATURE CHECKS (PLAN SEAM) PASSED` unmutated:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:3593 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:5816 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (re-taken at the merged head `479845e6`; the same line was at `5812` before main's merge shifted it)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:5814 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:10070 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (re-taken at the merged head `479845e6`; the same line was at `10068` before main's merge shifted it)
- `PROOF custom_components/heatpump_optimizer/ledger.py:638 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:62 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:3308 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:3309 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:5840 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6102 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6542 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

The fix's own revert is not drawn as `LINE_REVERT`: line 1100 is a line this PR added, so the merge-base diff has no prior form of it. It was mutated by hand. Restoring `not 0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS` fails both "a 100 or 120 min gap the settlement pairs replays its span ..." and "_settlement_span: a span exactly where the settlement pairs ..." (rc 1). K5 was also mutated by hand: `sum(_planned_split(pending))` fails the span census (rc 1).

## Null control

- **Unpaired gaps book as before.** Through `python3 $EXPORT/ev/gap.py` (`## Figures`), the 180 and 360 min gaps read `fuel_sek={'hybrid': 2.72} savings_sek=-1.97 saving_hybrid_cost=estimated` at ed94ab1a and at this head. The new real-cycle check's 150 min arm books exactly the clean pair's fuel (`E_gap_150min == A1_clean`). Had the bound widened past the settlement's own window, these arms would book more.
- **Gaps the learners already closed are unchanged.** The 45, 60 and 90 min gaps read identically at ed94ab1a and at this head (`python3 $EXPORT/ev/gap.py`).
- **The round-1 and round-2 resolutions.** `python3 -O $EXPORT/ev/repro_probes.py` (asserts stripped, as the reviewer's no-assert log) prints 15 rows. Compared with `obs_interval` stripped, they are byte-identical to `$EXPORT/ev/repro_probes_noassert_ed94ab1a.log` (`diff` rc 0). The comparison includes `cold_start_18C predicted_savings=94.7428`, `matched_start_21C 94.1433` and `dhw_cap_at_space_boiler_0.05=3.1273`.
- **Goldens, installs not setting the keys (D12).** `GOLDEN_MODE=drift python3 tests/env_drift.py 7c4763c024` prints `NO UNCLAIMED DRIFT: 5 scenario(s) checked against 7c4763c024278bf0069601d5aa0c47791942471e` and `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`. No claim file is touched (`git diff 7c4763c024...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` is empty).
- **Failing first.** The head's `tests/features_surface.py` was run over `a0d1f3c1`'s `coordinator.py` (rc 1). Two checks fail: "settlement through the real cycle: hot-water, short, ...", because its kept arms now include `E_gap_100min` and `E_gap_120min`, which read `not_counted` there; and "a 100 or 120 min gap the settlement pairs replays its span ...". The span census then raises `AttributeError: 'dict' object has no attribute '_pending_prediction'` on the old signature, which took the coordinator. That check's failing-first evidence is therefore the hand mutant under `## Mutation proof`, run on the new signature.

## D12 combination matrix

Axes this pass reaches: hybrid source (unconfigured, priced, available unpriced) x the cycle gap (inside the learners' window, past it and inside the settlement's pairing, past the pairing) x DHW in the pending plan. Buffer, mixing valve, zones, emitters, cooling and the optional sensors are unchanged by this pass, because the span reuses `FabricInterval` and `_replay_step` as before.

| row | behaviour | tested by | null control |
|---|---|---|---|
| hybrid unconfigured, any gap | `settlement_step` is `None`, so no span is replayed and the snapshot is `{}` | `features_surface.py` P4 `{}` snapshots | goldens byte-identical |
| hybrid priced, gap <= 1.5 h | the fabric replay or the span, as before | real-cycle arms `A1`-`D` | `A1_clean` unchanged |
| hybrid priced, gap in (1.5 h, 2.0 h] | span replayed, fuel booked, month `estimated` | real-cycle arms `E_gap_100min`, `E_gap_120min`; span census | `$EXPORT/ev/gap.py` 100/120 min, before `not_counted`, now `estimated` |
| hybrid priced, gap > 2.0 h | not paired, so nothing is booked for the gap | real-cycle arm `E_gap_150min`; span census | equals `A1_clean` |
| hybrid priced, pending plans DHW | span at the planned space power, not space+DHW | span census (1.0 kW space, 2.0 kW DHW) | K5 mutant fails |
| hybrid available, unpriced | unpriced hours, `not_counted` | `null_unpriced` arm | unchanged |

## Figures

`$EXPORT` is `git archive 79e8874f` of the reviewer's evidence ref `refs/heads/probe/rev-4295-f912b67e`: `$EXPORT/ev/gap.py` (sha1 `a28d3b1e9b258af358d12c923fe90d39297dff46`), `$EXPORT/ev/gaps.py` (sha1 `7ea9bc48af4752f11afb02d63b9ae0754bc584a7`), `$EXPORT/ev/repro_probes.py` (sha1 `30576d789af3cba9630df3b93d5d16cb79a66fd4`), each run with `PYTHONPATH=tests/hastub:custom_components:tests` from the worktree root.

Measured 2026-12-16T23:49Z at `15b11fe257`, origin/main `3efca419f5`.

- **The block, before and after** (`python3 $EXPORT/ev/gap.py`):
  - At `a0d1f3c1`: `[H_gap=100min_after] ... savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 1.6666666666666667, 'count': 1}` and `[H_gap=120min_after] ... savings_sek=None saving_hybrid_cost=not_counted unpriced_hrs={'sum': 2.0, 'count': 1}`.
  - At the head: `[H_gap=100min_after] obs_interval=None fuel_sek={'hybrid': 11.54} savings_sek=-5.79 saving_hybrid_cost=estimated unpriced_hrs=None` and `[H_gap=120min_after] obs_interval=None fuel_sek={'hybrid': 12.29} savings_sek=-5.54 saving_hybrid_cost=estimated unpriced_hrs=None`.
  - The `_then_2clean` rows read `estimated`, with `16.98` and `17.73`.
- **The domain, enumerated.** Rule: every pending age `3*i` minutes, `i` in 0..50 (0 to 2.5 h), plus one opening stamped at the settlement's instant. At each age, `_settlement_span` returns a span exactly when `accuracy.pairs_interval(age)` holds. That is 40 of the 51 ages (0.05 to 2.0 h). The span's power is 1.0 at every one. Had the old bound stood, the ages 1.55 to 2.0 h would disagree (the hand mutant above fails here).
- **`tests/features_surface.py`**: `ALL 777 FEATURE CHECKS (surface) PASSED` at the e782404e head (699 at the earlier head), three checks more than at `a0d1f3c1`.
- **K3 in the cycle** (`python3 $EXPORT/ev/gaps.py`): `G_double_settle_after` reads `fuel_sek={'hybrid': 2.72} ... not_counted unpriced_hrs={'sum': 0.25, ...}` at the head, the same as the reviewer's `gaps_ed94ab1a.log`. The K3 mutant reads `5.44` (`gaps_K3mutant.log`). The probe calls `_record_accuracy` twice with no `_update_current_state` between, which the production cycle never does, so the guard is defensive.
- **Scoped gate.** `python3 tests/closure.py select --diff a0d1f3c13c`: `MODE: SCOPED -- 31 script(s) run, 10 scoped out`. Run here with `PYTHONPATH=tests/hastub`: `tests/features_surface.py` `ALL 699 FEATURE CHECKS (surface) PASSED`, `tests/structure.py` `STRUCTURE RATCHET PASSED`, `tests/typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`, `tests/doc_claims.py` `ALL 473 checks PASSED`, `tests/guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED`, `tests/entities.py` `ALL 3107 ENTITY CHECKS PASSED`, `tests/features_cycle.py` `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`, and `tests/env_drift.py` (`## Null control`). The other 23 named scripts are left to CI, under the owner's scoped-prepr ruling. `optimizer.py`, `ledger.py`, `valve_store.py` and `www/` are byte-identical to `a0d1f3c1` (`git diff --stat a0d1f3c13c HEAD -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/ledger.py custom_components/heatpump_optimizer/valve_store.py www/` prints nothing).
- **Structure.** `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, after `--record` took `class_excess_loc 16607 -> 16600`.
- **Architecture score.** `python3 tools/audit/archscore/score.py --diff a0d1f3c13c`: `Architecture score: dS +0.0023 IMPROVES` (`coord_footprint 2497 -> 2493`). Against the merge base, `score.py --diff 7c4763c024`: `Architecture score: dS -0.0035 WORSENS (inadmissible: coord_footprint 2487->2493)`. That is down from `dS -0.0064` (`2487 -> 2498`) before this round's payment.
- **Kernels.** `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- **Vacuous probe** (round note): `python3 vacuous_probe.py --repo . --head HEAD --base 7c4763c024 --body BODY.md` (`git show origin/proto/vacuous-probe:vacuous_probe.py`): `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`.

## Raise justification

Mandate 7761231887 (scope `all`). Against the merge base, `tests/structure_budgets.json` still raises `class_excess_loc`, `module_excess_loc` and `seam_cut_total` (`git diff 7c4763c024 HEAD -- tests/structure_budgets.json`: `class_excess_loc 16585 -> 16600`, `module_excess_loc 21604 -> 21624`, `seam_cut_total 415 -> 416`; `max_class_loc` is lower, `7487 -> 7484`. Re-measured at this head merged with origin/main `a4f1fc60c8` (`python3 tests/structure.py`; origin/main alone measured the same way): `class_excess_loc 16583 -> 16598`, `module_excess_loc 21626 -> 21646`, `seam_cut_total 415 -> 416`, `max_class_loc 7490 -> 7487`. Null control: a worktree at origin/main reads 16583, 21626, 415, 7490, so the deltas are +15, +20, +1, -3 and not zero, so it is no raise). What the raise buys: one replay, at the edge it belongs to, of each settled interval the fabric gates do not close (`_hybrid_replayed`, `_observe_hybrid_interval`), and the settlement's read of its own interval-start capture (`coord._pending_prediction`).

Payments tried: `_settlement_span` taking the pending dict (taken this round); the span at the commanded power, `take_settled` outside the class and the list-built cap (taken earlier); a move into `hybrid_source.py`, an opening-source side table and plan-scheduled fuel (rejected). Each is below.

- **Taken this round**: `_settlement_span` takes the pending dict instead of the coordinator. It drops out of the coordinator footprint and out of `tests/seam_map.json`, `coord_footprint 2497 -> 2493`, and `class_excess_loc` was re-recorded `16607 -> 16600`.
- **Taken earlier, still in the tree**: the span at the commanded space power (no meter read); `take_settled` outside the coordinator class; the list-built house-share cap.
- **Rejected**: moving `_settlement_span` and `_hybrid_replayed` into `hybrid_source.py`. `FabricInterval` and `_replay_step` are the coordinator module's, so `hybrid_source` would import `coordinator`, an import cycle, which the budget `import_cycle_modules 0` refuses. `_hybrid_replayed` runs on `_await_off_loop`, which only coordinator-handed functions reach.
- **Rejected**: an opening-source side table in `hybrid_source`. It is a second copy of the interval-start capture that the pending dict already holds, and the two can disagree.
- **Rejected**: booking a non-replayed interval from the plan's `source_kw_schedule`. It books zero where the plan had no source and the boiler ran, which overstates the saving.

Architecture score: dS -0.0035 WORSENS (`python3 tools/audit/archscore/score.py --diff 7c4763c024`, inadmissible on `coord_footprint 2487 -> 2493`, explained under `## Architecture score`)

## Architecture score

- `coord_footprint` 2487 -> 2493: the settlement needs a replay of each settled interval that the fabric learners' gates drop (`_hybrid_replayed`, `_observe_hybrid_interval`). That replay runs on the coordinator's worker through `_await_off_loop`, which only coordinator-handed functions reach. This round removed `_settlement_span` from the footprint (`2497 -> 2493` against the PR head). The alternatives are under `## Raise justification`.

## Red checks

Owed set: `python3 tools/audit/seat/merge_train.py owed-reds` (22 names). It includes `tests / mutation` and `budget-raise-gate / budget-raise-gate`. Both are red at `a0d1f3c1` (check-runs API):

- `tests / mutation`: `MUTATION TABLE REFUSED -- 468 unpinned site(s) against 461 at the ratchet base 6e26874a65380bd616f4eebeb258121efe1fbeba, 7 of them added by this diff` (job 153779810370). This PR causes it. At this head, `python3 tools/pr/ci_predict.py --base origin/main` lists 7 added unpinned sites, each measured under `## Unpinned sites`. `mutation-autofix` pinned the killed sites (`dd095734`); the one survivor, `coordinator.py:1093 RETURN_DEL`, is recorded as `equivalent` under `tests/mutation_ledger/survivor_triage/coordinator.py/_hybrid_replayed.RETURN_DEL.d7923b87~2.json`, so `mutation_table.py --list RETURN_DEL` reads `pinned` at that line. Cheaper detector: none further is owed. `ci_predict.py` lists the sites locally in about 15 s, and listed them here before the handoff.
- `budget-raise-gate / budget-raise-gate`: `REFUSED: no decisive review by tvofi (id 70032254) on this pull request` (job 153779810597). This is red by design until the raise is approved at the head, under mandate 7761231887 (`## Raise justification`). Cheaper detector: none is owed. `python3 tests/structure.py` already refuses the growth locally; the gate holds the raise for an approval, it does not detect it.
- `tests / nightly-status` is red at `a0d1f3c1`. It is outside the owed set, so it is not answered.

## Unpinned sites

Every site `python3 tools/pr/ci_predict.py --base origin/main` lists at `15b11fe2` (7), each measured. `mutation-autofix` pins `custom_components/` sites after the push:

- custom_components/heatpump_optimizer/coordinator.py:1076 BOOLOP: the settled replay's reuse of the fabric replay (`and -> or`). Killed by `tests/features_surface.py`, a hand mutant because `mutant_run --list` does not draw it (rc 1; it fails both real-cycle checks).
- custom_components/heatpump_optimizer/coordinator.py:1093 RETURN_DEL: TRIAGED equivalent in `tests/mutation_ledger/survivor_triage/coordinator.py/_hybrid_replayed.RETURN_DEL.d7923b87~2.json` (anchor from `tests/mutation_table.py`'s own `listed_sites`). `_hybrid_replayed`'s `except` arm's `return None`. Killed by `tests/typing_ruler.py`: deleting the return leaves a missing return on a declared `tuple | None`. `mutant_run --probe` reads `VACUOUS ... rule A: killed by tests/typing_ruler.py, none of which the diff added or changed`, and `SURVIVED` under `SURF`. The value is the same with the line deleted, because the function falls off and returns `None`. So the only check able to tell them apart is the type check, and the kill is the typing ruler's.
- custom_components/heatpump_optimizer/coordinator.py:1100 CMP_BOUND: `PROOF` under `SURF` (`## Mutation proof`).
- custom_components/heatpump_optimizer/coordinator.py:1100 GUARD_OFF: `PROOF` under `SURF`.
- custom_components/heatpump_optimizer/coordinator.py:1102 RETURN_DEL: `PROOF` under `SURF`.
- custom_components/heatpump_optimizer/optimizer.py:6395 GUARD_OFF: the house-share guard, `PROOF` under `PLAN`.
- custom_components/heatpump_optimizer/optimizer.py:6399 RETURN_DEL: the house-share return, `PROOF` under `PLAN`.

## Forward-carry

- Carry 4: The bound check "the hot-water path bounds the start debit by the space reference's cost, not the tank's" (`tests/features.py`, main's predicate) does not tell `space_baseline_cost` from `end_cost`, so a swap of the two survives it. Carry: dismissed: the residual mutant swaps two named arguments of one private call, and narrowing the predicate needs the space reference's cost, which no public output of the solve carries
- Carry 0: From `r11-owner-wood-cost-saving` (`1199c51d`) and `#4067` (`733abed6`): Part 4's plug-in and D7 wood+hybrid pin. Carry: dismissed: closed by this diff
- Carry 2: From `r11-outside-hybrid-source-p2` (`2acc8dde`) and `#4202` (`6c34322b`): the card's hybrid notes and `_planned_fuel_sek` on both paths. Carry: dismissed: closed by this diff

## Friction

- ci-autofix: cost: `tests/mutation_table.py --pin-killed --base origin/main` ran twice on this 2-vCPU seat. The first run refused on a stale bot pin, and the second reached its 3300 s bound before any verdict. The 7 sites were measured one at a time instead (`## Unpinned sites`), about 50 minutes of `mutant_run --probe`. Carry: dismissed: seat wall-clock bound, the lane pins `custom_components/` after the push
- mutation: cost: `mutant_run.py --cmd` runs its command without a shell, so `PYTHONPATH=... python3 ...` fails with `FileNotFoundError`, and `env PYTHONPATH=...` is the working form. Its `--list` draws no `BOOLOP` at `coordinator.py:1076`, which `mutation_table.py` does draw, so that site was mutated by hand. Carry: dismissed: seat-local, worked around in this pass
- gate-scoping: cost: `python3 tests/closure.py select --diff a0d1f3c13c` names 31 scripts. Eight were run here (`## Figures`), and the rest are left to CI under the owner's scoped-prepr ruling. Carry: dismissed: CI is the authority

- ci-autofix: cost: at the merge-main repair, `mutation_table.py --pin-killed --base origin/main` hit a 1200 s bound before any verdict on this 2-vCPU seat, as it did at `15b11fe2`. Carry: dismissed: seat wall-clock bound, the lane pins `custom_components/` after the push

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


