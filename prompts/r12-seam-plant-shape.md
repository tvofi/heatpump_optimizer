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
HPO_SEAT_KEY: role=fixer group=r12-seam-plant-shape model=pro
- Role/Topic: `fixer` / `r12-seam-plant-shape`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-plant-shape`, `refs/heads/handoff-body/r12-seam-plant-shape`

---

# Round 12 Wave 1 FIXER: R12-SEAM-plant-shape

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Roster group: `R12-SEAM-plant-shape` (size `M`, kind `defect`, lane `CORE`)
- Issues: [4588, 4445, 4433, 4431, 4671, 4716, 4585]
- Return refs: `refs/heads/handoff/r12-seam-plant-shape` and `refs/heads/handoff-body/r12-seam-plant-shape` (via `tools/audit/seat/body_push.sh`)
- Candidate files:
- `custom_components/heatpump_optimizer/thermal_model.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py`
- `docs/configuration.md`
- `tests/features.py`
- `custom_components/heatpump_optimizer/dhw_schedule.py`
- `custom_components/heatpump_optimizer/topology.py`
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`

## Brief
The configured plant decides which features are on: switch-only plants never plan below p_min, saving upper/lower heat loss at Automatic turns the two-zone model on, saved hot-water windows turn dhw on, the one-zone direct curve reads the configured heat loss, a declared pump estimate does not earn measured_heat, holiday hot-water windows default to everyday, and the sensor advisor lists only probes the plant has. 7 issues (0 merged in), 7 finding ids, size M; class tags I1, N-dead-input, N12-feature-ungated, P2. Plan: ADR-R12-004 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut.

## Architect note
The configured plant decides which features are on: switch-only plants never plan below p_min, saving upper/lower heat loss at Automatic turns the two-zone model on, saved hot-water windows turn dhw on, the one-zone direct curve reads the configured heat loss, a declared pump estimate does not earn measured_heat, holiday hot-water windows default to everyday, and the sensor advisor lists only probes the plant has. 7 issues (0 merged in), 7 finding ids, size M; class tags I1, N-dead-input, N12-feature-ungated, P2. Plan: ADR-R12-004 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.

## Rules
- Detached worktree from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`; never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Follow `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`). Zero host paths, zero opinions, zero agent attribution.
