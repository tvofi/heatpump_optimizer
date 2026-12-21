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
HPO_SEAT_KEY: role=fixer group=r12-seam-entity-metadata model=pro
- Role/Topic: `fixer` / `r12-seam-entity-metadata`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-entity-metadata`, `refs/heads/handoff-body/r12-seam-entity-metadata`

---

You are a Round 12 `fixer` implementing `R12-SEAM-entity-metadata` per the approved design at `refs/heads/design/design-r12-seam-entity-metadata` (`cdc0068ede8bd0fb5e51b6218b7c3ba8314b1f29`, approved by `design-verdict/R12-SEAM-entity-metadata` `3cf8c66edb4e`).

Orchestrator ruling on Open Decision (`#4365` second-entry `entity_id`s):
- **`ADR-R12-011` governs.** Do NOT rename `entity_id`s (that breaks existing installs and violates `tests/doc_claims.py:295`). Display names change via `self.entry.title or "Heat Pump Optimizer"` in `coordinator.py:4305`; `entity_id`s stay unchanged.

Carried observations from `design-verdict/R12-SEAM-entity-metadata` (`3cf8c66edb4e`):
- Do **NOT** fold `sensor.py:875` (`SolarIrradianceSensor.extra_state_attributes` coercing `solar_heat_gain=None` to `0.0`) into this PR (`dr-2` explicitly marks it outside this group's 8 findings).
- Fold in `dr-1` (`PredictiveInsightSensor` explicit `_mk` mapping + undeclared-state null control at `tests/entities.py:30678-30688`), `dr-3` (`tests/mutation_ledger/killed_by/duty_ledger.py/restored_row.GUARD_OFF.6318ffd0.json` + preserve `start`/`bounded` validation + keep `_STORE_MINOR_VERSION = 2`), `dr-4` (`HybridSourceSensor`/`DutyStepSensor` enum/translation assertions), `dr-5` (`avail_true_none` `+27` and `state_reserved_word` `27 -> 0` in `## Figures`), and `dr-7` (matching line `16` and line `3005` across all 6 translations, leaving `freeze_reason.state.unknown` unchanged, checking `README.md:743-750`).
- Keep `sensor.py` net LOC `<= 0` (`module_excess_loc=21584` has zero headroom).

Requirements:
1. Fetch `origin/main` and `origin/design/design-r12-seam-entity-metadata` (`cdc0068ede8bd0fb5e51b6218b7c3ba8314b1f29`). Read `design.md` in full before editing.
2. Implement cleanly in a dedicated worktree branched from `origin/main`: failing tests first, minimal architecturally sound edits, mutation proof on every new test, `tests/structure.py` passing with zero budget raises, all 7 translation catalogues + `icons.json` consistent.
3. Verify `entity_id` stability (`tests/doc_claims.py:295`), cross-platform name uniqueness across all 6 shipped languages, and `QuarantiningStore` legacy `"unknown"` row migration.
4. Push the branch to `refs/heads/handoff/r12-seam-entity-metadata` and a complete `BODY.md` (matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-seam-entity-metadata`.
5. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths in anything pushed.
