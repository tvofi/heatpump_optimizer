## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-plant-laws model=pro
- Role/Topic: `fixer` / `r12-seam-plant-laws`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-plant-laws`, `refs/heads/handoff-body/r12-seam-plant-laws`

---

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
HPO_SEAT_KEY: role=fixer group=r12-seam-plant-laws model=pro
- Role/Topic: `fixer` / `r12-seam-plant-laws`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-seam-plant-laws`, `refs/heads/handoff-body/r12-seam-plant-laws`

---

# Round 12 Wave 1 FIXER: R12-SEAM-plant-laws

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Roster group: `R12-SEAM-plant-laws` (size `L`, kind `defect`, lane `CORE`)
- Issues: [4549, 4648, 4649, 4650, 4651, 4652, 4656, 4693, 4695, 4706, 4729, 4769]
- Return refs: `refs/heads/handoff/r12-seam-plant-laws` and `refs/heads/handoff-body/r12-seam-plant-laws` (via `tools/audit/seat/body_push.sh`)
- Candidate files:
- `custom_components/heatpump_optimizer/coordinator.py`
- `custom_components/heatpump_optimizer/scenario_savings.py`
- `custom_components/heatpump_optimizer/sysid.py`
- `custom_components/heatpump_optimizer/thermal_model.py`
- `custom_components/heatpump_optimizer/cop_law.py`
- `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py`
- `custom_components/heatpump_optimizer/binary_sensor.py`
- `custom_components/heatpump_optimizer/presets.py`
- `tests/mutation_table.py`
- `custom_components/heatpump_optimizer/wood_fuel.py`

## Brief
One owner per physical law: delivered heat everywhere through the part-load law (4656 merged into 4706), the resistive floor after the derate, a supply ceiling on unvalved direct plants, an inlet floor on combi stores, energy conserved in apply_dhw_coil, COP cells bounded by Carnot, the three laws spelled in scalar, batch and valve_store paths shared, battery's three copied rules one, wood_fuel.night_advice's no-advice record one, and the preset derive keeps upstairs slab mass. Hot-file order behind round 11's R11-OWNER-TWO-TANK-COUPLING-COP (thermal_model.py, valve_store.py). 11 issues (1 merged in), 11 finding ids, size L; class tags I1, N-duplicated-rule, N-wrong-law, N12-energy-not-conserved, N12-missing-physical-bound, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Revision 5: closes class roll-up(s) #4769 (R12-N12-missing-physical-bound), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Architect note
One owner per physical law: delivered heat everywhere through the part-load law (4656 merged into 4706), the resistive floor after the derate, a supply ceiling on unvalved direct plants, an inlet floor on combi stores, energy conserved in apply_dhw_coil, COP cells bounded by Carnot, the three laws spelled in scalar, batch and valve_store paths shared, battery's three copied rules one, wood_fuel.night_advice's no-advice record one, and the preset derive keeps upstairs slab mass. Hot-file order behind round 11's R11-OWNER-TWO-TANK-COUPLING-COP (thermal_model.py, valve_store.py). 11 issues (1 merged in), 11 finding ids, size L; class tags I1, N-duplicated-rule, N-wrong-law, N12-energy-not-conserved, N12-missing-physical-bound, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. Revision 5: closes class roll-up(s) #4769 (R12-N12-missing-physical-bound), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).

## Rules
- Detached worktree from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`; never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Follow `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`). Zero host paths, zero opinions, zero agent attribution.
