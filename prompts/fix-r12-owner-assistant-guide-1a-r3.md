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
HPO_SEAT_KEY: role=fixer group=r12-owner-assistant-guide-1a model=flash
- Role/Topic: `fixer` / `r12-owner-assistant-guide-1a`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8bc3ccc0dd890ca77448a4701cfa52f45a581b35`
- Expected return ref(s): `refs/heads/handoff/r12-owner-assistant-guide-1a`, `refs/heads/handoff-body/r12-owner-assistant-guide-1a`

---

# Repair: `R12-OWNER-ASSISTANT-GUIDE` part 1a (`claimed_drift.txt`)

Starting head: `8bc3ccc0dd890ca77448a4701cfa52f45a581b35` (`refs/heads/handoff/r12-owner-assistant-guide-1a`)
Base: `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`)
Blocked verdict: `probe/pre-owner-assistant-guide-1a-8bc3ccc0-local` (`ef498938`)

Fix ONLY the blocking `tests/golden/claimed_drift.txt` defect (do not modify unrelated code; `return_sensor_shared` is already cleanly resolved):
1. In a detached full checkout at `8bc3ccc0dd890ca77448a4701cfa52f45a581b35`, keep the 26 active non-`config_flow` base claims from `70802c113d32` (deduplicating `valve_storage_flat_prices`, and restoring the full `config_flow` description for the base commits) at `claims-for: 11.3.1` for every fixture this branch moves against `origin/main`.
2. Restore `# may-drift:` verbatim from `origin/main` for any of the 11 allowed fixtures not claimed (`everything_on`, `shoulder_two_zone`, `tariff_plus_two_zone`, `valve_storage`, `valve_storage_smart_write`, `valve_upper_direct_slab`, `winter_two_zone_dhw`, `winter_two_zone_no_dhw`, `wood_coil`, `wood_two_tank`, `wood_two_tank_smart_write`).
3. Verify:
   - `python3 tests/env_drift.py --claims-only origin/main` exits `0`
   - `git merge-tree --write-tree origin/main HEAD` exits `0`
   - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` match `origin/main` byte-for-byte.
   - Scan all pushed files/body for absolute home directory paths (0 hits).
4. Push updated branch to `refs/heads/handoff/r12-owner-assistant-guide-1a` and updated body (with the new 40-char head SHA) to `refs/heads/handoff-body/r12-owner-assistant-guide-1a`.
