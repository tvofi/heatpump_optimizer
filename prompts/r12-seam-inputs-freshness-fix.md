## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-inputs-freshness model=pro
- Role/Topic: `fixer` / `r12-seam-inputs-freshness`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-inputs-freshness`, `refs/heads/handoff-body/r12-seam-inputs-freshness`

---

You are a Round 12 `fixer` implementing `R12-SEAM-inputs-freshness` per the approved Round 3 design at `refs/heads/design/r12-seam-inputs-freshness-r3` (`9cbd4e89a769b3372a76fdfe795c4b109c1220b2`, approved by `design-verdict/R12-SEAM-inputs-freshness-r3` `9f9b4b49a3`).

Orchestrator rulings quoted for the two Decisions Open (per `design-review.md`):
- **`decision: owner` (under active `scope:all` mandate `7761231887`, flagged for owner visibility)**: **Option B** on `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` — keep `30.0` min staleness cap (conservative: never silence a stale electric-heat flag), leave `PUSHED_FLAG_KEYS` un-narrowed, and close `#4764`/`#3774` at `n_staleness.py` `flagged=21` (down from `25`).
- **`decision: orchestrator` (authorized `files`)**: `custom_components/heatpump_optimizer/inputs.py`, `custom_components/heatpump_optimizer/ledger.py`, `custom_components/heatpump_optimizer/scenario_savings.py`, `tools/audit/classes/n_staleness.py`, `dev/audit/config/class_ratchet.json`, `tests/guard_pins.py`, `tests/features.py` (drop unused `strings.js`). Ordering vs PR #4811 (`fix/r12-seam-inputs-guards`): `inputs.py` hunks (`:1211` vs `:923-964,:1248-1411`) are disjoint; branch cleanly from `origin/main` (`80bd02f88e` or latest).

Also fold in the fixer note:
- `Carry: R12-SEAM-inputs-freshness (item qw-unused-state-power-import)` — drop unused `state_power_kw` import at `quiet_windows.py:85` once `_power_entity_kw` delegates to `r.read_state_power_kw` (verify no test monkeypatches it).
- All 9 carried items in `design.md` §8 (`fab-forecast-test`, `mode-entity-import`, `dhw-inlet-none-guard`, `ext-heat-health-slots`, `fee-series-finite-note`, `meter-bypass-tz`, etc.).

Requirements:
1. Fetch `origin/main` and `origin/design/r12-seam-inputs-freshness-r3` (`9cbd4e89a7`). Read `design.md` in full before editing.
2. Implement cleanly in a dedicated worktree branched from `origin/main`: failing tests first, minimal architecturally sound edits (`_StatesView` + `StateLookupHass` weak-refable shim in `inputs.py`), mutation proof on every new test, `tests/structure.py` passing with zero budget raises.
3. Push to `refs/heads/handoff/r12-seam-inputs-freshness` and complete `BODY.md` (matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-seam-inputs-freshness`.
4. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths in anything pushed.
