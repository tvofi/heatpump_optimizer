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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-disinfection-cycle-28ae9ef8 model=pro
- Role/Topic: `fixer` / `review-r12-owner-disinfection-cycle-28ae9ef8`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-disinfection-cycle-28ae9ef8`, `refs/heads/handoff-body/review-r12-owner-disinfection-cycle-28ae9ef8`

---

# Delta Fix Review (Round 8): `R12-OWNER-DISINFECTION-CYCLE` (`28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`)

Role: adversarial round-8 delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-owner-disinfection-cycle`
Body ref: `refs/heads/handoff-body/fix-r12-owner-disinfection-cycle-r8` (`a5f6b43088`)
Pinned head SHA: `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior commit: `cd29bc73e965740c809f062f37530d6ad6dfc6fe`
Verdict return ref: `refs/heads/probe/pre-owner-disinfection-cycle-28ae9ef8-local` (override any generic fixer return ref; orphan commit containing `verdict.md` and `ev/HEAD.txt`).

Check out a FULL detached checkout (`--no-tags`, never shallow) at `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`.
Verify `git ls-remote origin refs/heads/handoff/r12-owner-disinfection-cycle` is still `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f` right before pushing the verdict.

## Verify independently on Linux

1. **Finding 1 (`tests/guard_pins.py`)**:
   - Run `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` (expect `ALL 666 GUARD PIN CHECKS PASSED`; verify both `free=True` 59.5/59.49 and `free=False` 59.0/58.99 pins).
2. **Finding 2 (`origin/main` merge `fecb5107b4`)**:
   - Audit the 13 conflict resolutions (especially `comfort_floor.py`, `optimizer.py`, `coordinator.py`, `legionella.py`, `dhw_charges.py`, `early_cutoff.py`, `slot_drivers.py`) and verify zero auto-merge regressions.
   - Run `git merge-tree --write-tree origin/main HEAD` (must exit `0`).
3. **Finding 3 (`programme_off` mutant)**:
   - Run `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`.
   - Independently mutate `and cause != "programme_off"` -> `and True` in `running_cycle._outlet_capped` and confirm the test fails (restored cleanly afterward).
4. **Finding 4 (secondary heat sources + D12 matrix + 25 Dec single-number score)**:
   - Audit `LegionellaGuard._judged` (`outlet_limit_c=None` when `self.disinfect.controlling and self.disinfect.memo is True`) and its disposition of `wood_coil`, `heat_pump_dhw_booster_entity`, `combi_store`, `off_step`.
   - Run the timed-out rows from `BODY.md`:
     - `dev/audit/harnesses/disinfection_cycle.py` `wood coil in tank, max outlet 57` (6 h or 2 h; report why it was slow if it times out).
     - `dev/audit/harnesses/disinfection_guarded.py` at longer horizon (16 h / 48 h if tractable on an unloaded box).
   - **Adversarial scrutiny**: in `BODY.md`, `disinfection_guarded.py` row `53` (`0.5 h`, `max_outlet=57.0, free=True`) showed `score=2.26` (`left=2.3, even=2.21`) for `0 on` vs `score=1.97` (`left=2.61, even=1.92`) for `0 off` (`+0.29` worse). Independently inspect why `0 on` lost `0.31` store energy (`left`) on a 57 °C pump (whether that's a real regression / wasted preheat on an unreachable 60 °C target before stall, or expected behavior under the 25 Dec single-number rule) and judge whether it blocks!
5. **Structure, mutation ledger, hygiene**:
   - `python3 tests/structure.py` (confirm `STRUCTURE RATCHET PASSED` and zero budget leaf raised vs `origin/main` `d8f38327b872`)
   - `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
   - `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main --strict`
   - Confirm zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`.

## Output requirements

- Orphan commit pushed to `refs/heads/probe/pre-owner-disinfection-cycle-28ae9ef8-local` containing:
  - `ev/HEAD.txt` holding exact `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f` (no case-colliding `ev/` files).
  - `verdict.md` whose line 1 is exact:
    `Fix review: merge 28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`
    or:
    `Fix review: blocked 28ae9ef83616a9c785d73d1e131ccf47afb8cb9f <reason>`
- Every finding item (notes included) MUST carry `Carry: <group>`, `Carry: #<issue>`, or `Carry: dismissed: <reason of 2+ words>` (`Carry: none` refused).
