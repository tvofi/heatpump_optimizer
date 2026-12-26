## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push orphan commit containing lowercase `verdict.md` to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-owner-assistant-guide-figures model=pro
- Role/Topic: `design-reviewer` / `r12-owner-assistant-guide-figures`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889`
- Expected return ref(s): `refs/heads/design-verdict/r12-owner-assistant-guide-figures`

---

# Design Review (Round 2): `R12-OWNER-ASSISTANT-GUIDE` Part 2 / Figures (`ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889`)

Role: adversarial `design-reviewer` (`dev/governance/roles/design-review.md`).
Target ref: `refs/heads/design/r12-owner-assistant-guide-figures`
Pinned head SHA: `ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict ref: `refs/heads/design-verdict/r12-owner-assistant-guide-figures` (`358ab961` on `4bf475e28aca9f9ab5b44169f2ce5fde7a71617b`, `revise`)
Verdict return ref: `refs/heads/design-verdict/r12-owner-assistant-guide-figures` (push an orphan commit containing lowercase `verdict.md`).

Fetch with `--no-tags`, inspect `ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889` against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`) and prior verdict `358ab961`.

Verify independently that every revise point in `358ab961` is genuinely closed, including:
1. Exact `cop_observability` / `COP_NO_ELECTRIC` / `COP_ESTIMATED` / `COP_SENSOR_ESTIMATE` predicate opening the `house_heat_loss_coefficient` guard (consistent with heat-meter-only installs).
2. Downward `heat_pump_max_power` guard / winter `immersion_over` coverage.
3. Missing D12 matrix rows (`heat_pump_backup_heater_entity`, `heat_pump_dhw_booster_entity`, `heat_pump_defrost_entity`, `room_source_a/b`, `external_heat_entity`, `silent_mode`, `heat_pump_cop_partload_derate`, `building_preset_enabled`, `heat_pump_max_outlet_temp`, `heat_pump_min_power`, `heat_pump_cop_map` / `flow_curve_cop_enabled`, `pump_duty_mode`, `mixing_valve_mode`, `operation_mode`, units/languages, and `min_reason == "cycled"` behavior).
4. Valid Home Assistant `OptionsFlow` UI widget mechanism (no arbitrary inline buttons inside `description_placeholders`).
5. Evidence plan covering every added guard, clamping path, widget, and `tests/generality_matrix.py` independent-plant comparison.
6. Confirm no new design flaw or unmeasured assumption was introduced in round 2.

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Design review: approve ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889`
  or:
  `Design review: revise ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889: <reason>`
- Never emit any absolute home directory path or local username in `verdict.md` or commit messages.
- Run `ref_privacy.py` before pushing your orphan commit to `refs/heads/design-verdict/r12-owner-assistant-guide-figures`.
