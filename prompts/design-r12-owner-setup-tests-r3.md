## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-owner-setup-tests model=pro
- Role/Topic: `designer` / `r12-owner-setup-tests`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `003ab3f17f2edc03a65ab71d3f5887308f10fddb`
- Expected return ref(s): `refs/heads/design/r12-owner-setup-tests`

---

# Designer (Round 3): `R12-OWNER-SETUP-TESTS`

Role: `designer` (`dev/governance/roles/designer.md`).
Base / head to update: `refs/heads/design/r12-owner-setup-tests` at `003ab3f17f2edc03a65ab71d3f5887308f10fddb` over `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`).
Prior verdict: `refs/heads/design-verdict/r12-owner-setup-tests` (`a8e3ac01b817762d0d842544fc66e69bd0508021`, round-2 `revise`).
Return ref: `refs/heads/design/r12-owner-setup-tests` (push updated `design.md` + `spike/r3/`).

**Important**: Round-2 closed prior points 1 (feature switches), 5 (settled start), and 6 (cooling) — do NOT regress them. A third `revise` forces a full re-cut, so close EVERY single point below completely and back it with committed spike outputs.

## Orchestrator ruling (quote verbatim in `design.md`)
**Option A is chosen**: `1/7` nightly (`24` houses/night; `163/7 = 23.29` annualized; `~13.0 CPU h`/night [`12.6 CPU h` annualized], 4–6 runners, full matrix covered weekly, max 21 weeks feature-toggle rotation).

## Revise points to close completely

1. **`harness` — Read proof (`design.md:143, 155, 232`; `spike/r2/read2.py:179-182, 254-266, 305-318`)**:
   - Exclude whole-mapping copies (`dict(config)` / `__iter__`) from read tracking so `dict(EntryConfig.from_mapping({"totally_unused_fake_key": 123, ...}))` does NOT mark `"totally_unused_fake_key"` as read.
   - Make `unread_ents` (including list-valued entity keys `CONF_PV_FORECAST_ENTITIES`, `CONF_ROOM_TEMPERATURE_ENTITIES`) and `unread_stored` refuse the row or disqualify the level. Remove `"mapped entities nobody read"` from section 6 ("not covered").
   - Compare tariff/PV/cap/away `OptimizationConfig` and `ThermalParameters` fields (`peak_price_per_kw`, `peak_threshold_kw`, `pv_export_price`, `power_caps_extra`, `baseline_load_kw`, `duty_switch_unlatched`, `mode_leg_dhw_min_minutes`, `mode_leg_heat_min_minutes`, `serves_duty_legs`, away-folded `comfort_temp_day`/`comfort_temp_night`/`dhw_min_temp`/`dhw_daily_consumption`) against expected values derived from `stored` instead of skipping them (`oc_diff` must be empty on clean rows).
   - Add a planted control where `coord.effective_config.raw == stored` yet the coordinator drops (a) a special day AND (b) a non-`ThermalParameters` key before `optimize_in_process`, proving the read proof catches and refuses it.

2. **`harness` — Ordinary-day twin confounded by `grid_fee_mode` (`design.md:65, 144, 160`; `spike/r2/gen2.py:121-125, 155-157`)**:
   - Either let `day` own `grid_fee_mode` exclusively (removing it from `base_axes`), OR have `ordinary_twin_row` clear ONLY the house's own `day` keys while preserving `grid_fee_mode` for non-grid-fee days.
   - Re-verify at least one unconfounded alive house per special day (`away`, `quiet_hours`, `pump_held_off`, `grid_fee_rules`, `grid_fee_entity`, `own_solar` on a sunny climate, `power_tariff` on a `default`/`max` cold house).

3. **`harness` — Worst-case houses and shard cap (`design.md:183, 209, 215-221`; `spike/r2/measured27.jsonl`)**:
   - Shard by `(house, arm, interval)` so 30-min and 2-h runs never combine past the 120-min cap.
   - State explicitly whether the 2-h run covers 1 arm (`156` cycles) or 3 arms (`180` cycles), and reconcile `24` houses/night (`13.0 CPU h`) vs annualized `163/7` (`12.6 CPU h`).
   - Measure `i=130` (`valve_upper_direct_slab, small`), `i=136` (`valve_upper_direct_slab, absent`), and additional `small`-buffer valve houses individually (sufficient wall timeout) and record them in `spike/r3/` + `design.md` (and note explicit re-measurement in the post-D2 gate if D2 lands first).

## Notes 1–8 from `a8e3ac01b817` to clean up in the same pass
1. `gen2.py`: apply companion defaults (`CONF_DHW_LEGIONELLA_ENABLED = True` for `CONF_DHW_ELASTIC_LEGIONELLA_ENABLED` / `CONF_DHW_FREE_DISINFECTION_ENABLED`) AFTER the switch loop so 48 rows are not clobbered.
2. `gen2.py:main()`: call `gate_switches_by_forms` so committed `rows.json` has `refused=0` (and note `generality_matrix.houses()` must call it).
3. `design.md:232`: table at `design.md:73-107` lists `25 config exercised` and `10 active`, not `27`.
4. `design.md:161`: note `i=110` (`hw=tank`, `p_max=3.0`, `over_cap=1.2`) re-check with `tot[:8]` after D2.
5. `design.md:209`: note own-climate cycles (~`2.7 min` projected) run before triggering a cold rerun.
6. `combi_check.py`: note covering all `pump_mode.cooling_spellings()` and `CONF_NO_COOLING_CIRCUIT=True` (`supply_hold.return_heating`).
7. `combi_check.py`: note `setup_outcomes.py` must drive quiet caps through the coordinator (`quiet_windows.py`), not straight `np.full(96, 3.0)`.
8. `design.md:261`: fix `.github/workflows/tests.yml` `fast` job line reference to line `189`.

Privacy & repo rules: fetch with `--no-tags`, never emit any absolute home directory path or local username, run `ref_privacy.py` before pushing to `refs/heads/design/r12-owner-setup-tests`.
