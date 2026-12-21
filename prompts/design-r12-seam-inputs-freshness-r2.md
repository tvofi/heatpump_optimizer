## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-seam-inputs-freshness model=pro
- Role/Topic: `designer` / `r12-seam-inputs-freshness`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-seam-inputs-freshness`

---

You are a Round 12 `designer` producing Round 2 of `design.md` for `R12-SEAM-inputs-freshness` (previous draft `0930470b11f40149d79fae8982c54c3409e5e822`, verdict `Design review: revise class-open, architecture-unsound, harness` at `origin/design-verdict/R12-SEAM-inputs-freshness`).

Fix every single revise point from the review:
1. **`class-open` (`ledger.py:436` and `scenario_savings.py:303`)**: Add both files to §2.C, §6, and §10's package-wide sweep — `ledger.py:436` (`finite_float(pending.get("grid_fee"), 0.0)`) and `scenario_savings.py:303` (`total_rate = scen_price + c.finite_float(pending.get("grid_fee"), 0.0)`) both fabricate a `0.0` fee when `pending["grid_fee"]` is explicitly `None`. Distinguish absent key from `None` and refuse booking when `pending["grid_fee"] is None` (before `SCENARIO_HOURS_META` at `scenario_savings.py:311`), or explicitly mark spot-only savings as `decision: owner`.
2. **`architecture-unsound` (`tools/audit/classes/n_staleness.py:90`)**: Widen `names` from `n.endswith("_ENTITY")` to `n.endswith(("_ENTITY", "_SENSOR"))` in §2.A and §6 so `CONF_COMPRESSOR_FREQ_SENSOR` is matched and `#4764`/`#3774` close at `18`/`21` (not `19`/`22`).
3. **`architecture-unsound` (`inputs.py:1211` future-stamp bypass)**: Setting entities to `math.inf` in `INPUT_ON_CHANGE_MAX_AGE_MINUTES` makes `max_age_for` return `None`, bypassing `inputs.py:1211`'s future-stamp check (`self.enabled and limit is not None and future`). Since PR #4811 (`R12-SEAM-inputs-guards`) is already open and unreceivable for carries, either fix `future` independently of `limit` in `inputs.py:1211` right here (checking explicit `UNBOUNDED` callers) OR write a proper carry file / retract the `design.md:15` claim for on-change future stamps.
4. **`architecture-unsound` (`quiet_windows.py:458-510`, `:365-375`, `freq_control.py:85-125`)**: Add `reader` to `quiet_windows.compose` so `compose_with_silent` forwards it to `silent_cap_kw`; route `measured_ceiling_kw` through `_power_entity_kw(..., reader=r)` so direct callers stay gated; explicitly document the standalone `_POLLING_SOURCES` limitation when `reader is None`.
5. **`harness` (`r12pre/find/D1-k2: D/meter_age_bypass.py`)**: Specify an explicit verification contract (drive the `quiet_windows` arm through `coordinator.py` with `now=dt_util.utcnow`, or accept an optional keyword-only `now` clock) so the null control executes cleanly after `2026-12-10`.

Also fold in the reviewer's fixer notes:
- `tests/features.py:1032-1043` (`D1-s2-02` check for `_fabricated_forecast` returning `[]`)
- `coordinator.py:315-320` explicit `MODE_ENTITY` import from `.grid_fee`
- `coordinator.py:2986-2999` `if not entity_id: return None` guard in `_dhw_inlet_c`
- `coordinator.py:5245-5279,6705` noting extra slots in `_input_health` / `_input_returns.arm`
- `coordinator.py:7408` / `grid_fee.py:343` noting `_audit_grid_fee` under `#4754`
- Orchestrator note: Option A/B on `D1-k2-C3` (`#4493`) vs `D14-s2-01` — leave cleanly documented for owner decision (no blocking assumption), and note `sensor-solar-gain-attr` is already handed to `R12-SEAM-entity-metadata`.

Push the revised orphan `design.md` commit to `refs/heads/design/r12-seam-inputs-freshness-r2`. Zero production edits, zero literal host home paths.
