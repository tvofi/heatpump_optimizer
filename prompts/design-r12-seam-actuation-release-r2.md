## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-seam-actuation-release model=pro
- Role/Topic: `designer` / `r12-seam-actuation-release`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-seam-actuation-release`

---

You are a Round 12 `designer` producing Round 2 of `design.md` for `R12-SEAM-actuation-release` (previous draft `bf5b0ae44a6adf36bf74221dbfd349b3701cd2b2`, verdict `Design review: revise harness` at `origin/design-verdict/R12-SEAM-actuation-release` `74b8f7bf6256`).

Orchestrator ruling on Decisions routed:
- **Authorized `files`/`hot_files`**: `custom_components/heatpump_optimizer/sensor.py` (`#4589`, 3,093 LOC), `custom_components/heatpump_optimizer/pump_mode.py` (`#4499`, 383 LOC), and `tests/entities.py` (`#4499` `R10 N-log-flood barrier` update, shared across R12 groups per `PLAN.md:844`).

Fix BOTH revise points cleanly:
1. **`tests/entities.py:48268,48301-48304` (`harness`, step 4)**: `#4499` routes 8 unlatched `WARNING`/`ERROR` calls across 6 functions (`pump_mode.write_mode`: 1, `heat_curve.publish_ecl110_topics`: 2, `coordinator._command_frequency`: 1, `disinfection._write`: 2, `pump_arbiter._write`: 1, `pump_arbiter.switch_supply`: 1) through `log_held`, which fails `_r10_log_verdict` (`tests/entities.py:48314-48317`) and the `R10 N-log-flood barrier` (`tests/entities.py:48488-48507`). Add `tests/entities.py` to §5 (drop those 6 entries from `_R10_LOG_ALLOWED_BY_REASON`; total moves `80 -> 72`, above the `>= 60` floor at `:48495`) and to §7 hot files / roster request.
2. **`design.md:201` (`harness`, step 5)**: Add the open sibling `design/*` overlap check against:
   - `design/design-r12-seam-entity-metadata` (`cdc0068ede`, `after: []`, shares `sensor.py` adjacent in `HeatPumpActionSensor` at `:937-949` vs `:962`, `coordinator.py` disjoint at `:4305`, and `tests/entities.py`)
   - `design/design-r12-seam-inputs-freshness` (`0930470b11`, shares `coordinator.py._update_current_state` disjoint at `:6703-6715` vs `:6742`)
   - `design/R12-NZONE-PHYSICS` (`bec77df6cb`, downstream `R12-NZONE-CYCLE-SURFACE` shares `sensor.py`, `pump_arbiter.py`, `off_restore.py`, and `coordinator.py`)

Preserve the 10 carried fixer notes (`dr-1` through `dr-10` from the verdict) explicitly in the revised `design.md` so the fixer has every detail:
- `dr-1` (`tests/mutation_ledger/killed_by/` stale pins), `dr-2` (`coordinator.py:7517` `_ecl110_current_displace`), `dr-3` (`already_sent` echo reset), `dr-4` (`log_held` `WARNING` vs `ERROR`), `dr-5` (`disinfection.py:214-215` clear on `self.lost`), `dr-6` (`ROW` / `_restore_key` `log_held`), `dr-7` (`!delivers_to` clearing `held.step_pending`), `dr-8` (`docs/heat-curve.md:212-214,227-228`), `dr-9` (carry to `R12-SEAM-actuation-lifecycle` for `circulation.command`), `dr-10` (`climate.py:233` `effective_config`).

Push the revised orphan `design.md` commit to `refs/heads/design/r12-seam-actuation-release-r2`. Zero production edits, zero literal host home paths.
