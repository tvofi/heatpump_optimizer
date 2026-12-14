## HPO Cloud Seat Dispatch (fixer / r11-outside-hybrid-source-p4)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `902112c32f1ebd9b84a54a05c9a55e7e696036a1`
- Expected return ref(s): `refs/heads/handoff/r11-outside-hybrid-source-p4`, `refs/heads/handoff-body/r11-outside-hybrid-source-p4`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-OUTSIDE-HYBRID-SOURCE-P4` (`r11-outside-hybrid-source-p4`)

**SIZE M (Design Approved).** `R11-OUTSIDE-HYBRID-SOURCE-P3B` (`#4273`) is merged on `origin/main` (`902112c32f1ebd9b84a54a05c9a55e7e696036a1`).

## Exact Git & Design Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster \
     refs/heads/design/r11-outside-hybrid-source:refs/remotes/origin/design/r11-outside-hybrid-source \
     refs/heads/design-verdict/r11-outside-hybrid-source:refs/remotes/origin/design-verdict/r11-outside-hybrid-source
   ```
2. Check out a detached worktree at `origin/main` (`902112c32f1ebd9b84a54a05c9a55e7e696036a1` or latest `origin/main`).
3. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/design/r11-outside-hybrid-source:design.md` (`4f7c96badd78d77584864c55f7e8119423855337`) & `verdict` (`b1dd93f5df463865efb7c2ad8189a858e6d8fbbf`)
   - Roster entry `R11-OUTSIDE-HYBRID-SOURCE-P4` (and all 4 `carry` items) in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`

## Brief, Scope & 4 Carries (Re-measure at `902112c32f`)
- **Issue**: outside `#4001`.
- **Part 4 of approved design `design/r11-outside-hybrid-source` (`b1dd93f5df`)**:
  Plug the hybrid source into the per-source fuel interface (`#4067` `R11-OWNER-WOOD-COST-SAVING`):
  1. Planned heat enters `_planned_fuel_sek`'s `heat_kw` dictionary (`#4067` planned-fuel function).
  2. Settled heat and cost enter the snapshot's `fuel` as `{source: [kW, cost]}`.
  3. Unpriced hours book as `<source>_unpriced_hours`.
  4. Refill cap is the refill face's first supplier (`#4067` key, since wood declares none).
  5. Stamp a `FUEL_BASIS_META` / fuel basis for a hybrid month (so months predating the hybrid line have their own basis).
  6. Pin hybrid D7's refusal of the hybrid mode together with the wood furnace group (design note `w6a`) in `tests/config_flow_steps.py` (now that the hybrid mode exists on `origin/main` via `#4273`).
  7. Check P2 carry `2acc8dde` (`p2-w6a`, `p2-card` fuel display routing) and `#4202` carry `6c34322b` (`_planned_fuel_sek` vs `source_fuel_cost`).

## Verification & PR Body (`fixer.md` steps 2–8)
1. Failing test first, mutation proof (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...`), and null control.
2. Run ONLY fast targeted checks (EXPLICITLY FORBID unscoped full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`):
   - Targeted `tests/config_flow_steps.py`, `tests/features_model.py` / `tests/features_plan.py` / `tests/features_cycle.py`, `tests/structure.py`, `tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`
3. Write PR body `/tmp/body-hybrid-source-p4.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md`, never emitting local host paths, and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-hybrid-source-p4.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-outside-hybrid-source-p4`
2. `bash tools/pr/body_push.sh r11-outside-hybrid-source-p4 /tmp/body-hybrid-source-p4.md` (`refs/heads/handoff-body/r11-outside-hybrid-source-p4`).
