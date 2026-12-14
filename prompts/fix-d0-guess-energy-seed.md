## HPO Cloud Seat Dispatch (fixer / r11-d0-guess-energy-seed)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `3d7b9f6f88b39f038ec22b5887984ea524913536`
- Expected return ref(s): `refs/heads/handoff/r11-d0-guess-energy-seed`, `refs/heads/handoff-body/r11-d0-guess-energy-seed`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Implement `R11-D0-GUESS-ENERGY-SEED` (size S, lane C, defect/product) starting from `origin/main` (`3d7b9f6f88b39f038ec22b5887984ea524913536`, post-`#4240` merge).

### Setup & Kernels
1. Fetch `origin` with `--no-tags`: `git fetch --no-tags origin main 3d7b9f6f88b39f038ec22b5887984ea524913536`.
2. Checkout detached at `3d7b9f6f88b39f038ec22b5887984ea524913536`.
3. Read `CLAUDE.md` and `dev/governance/roles/fixer.md`.
4. Locate and run `cloud-setup.sh --kernels` (e.g. under `tools/ci/` or `.claude/` or `tools/audit/`) so all 4 CPU kernel ISA variants (`SkylakeX`, `Haswell`, `Nehalem`, `Sandybridge`) can be executed cleanly.

### Exact Seam & Brief (`R11-D0-GUESS-ENERGY-SEED`)
- **Files**: `custom_components/heatpump_optimizer/optimizer.py`, `tests/optimality.py`.
- **Brief**: Seam: the thermostat/guess energy at `0.20x` as a start of the DHW path's first space solve (`_dhw_space_starts` in `optimizer.py`; `D0-s1-01`'s last seam, the block at `9c0110ab69` on `#4240`).
- **Context & Carry (`From r11-d0-solver-basins-p2-4240-block`, item `54637350`)**:
  - Measured on `#4240` at `308922ce70`: the seed won the two-zone flat cell on `SkylakeX`, `Haswell`, and `Nehalem` (`-0.185`, `-0.173`, `-0.183`) and lost on `Sandybridge` (`+0.227`); added two-zone only (`b1b40f8de5`), it closed the cell (`108.632169 -> 108.459112`, Haswell) but turned `tests/optimality.py`'s `#921` stop-rule check red on `SkylakeX` and `Haswell` (loosened-ftol arm `78.47` vs production `80.22`; seven-start set reads `81.60`). Control: the eighth start opens a basin production's `ftol 1e-6` does not keep.
  - **Requirement**: Add the seed ONLY after re-deriving the `#921` check's bound and its premise (that a tight `ftol` buys the better plan) on all four kernels, with the seed present; NEVER loosen the check or delete it to fit.
  - Re-measure both figures at your own merge base (`3d7b9f6f88b39f038ec22b5887984ea524913536`): `dev/audit/harnesses/r11_d0_solver_basins.py probe flat` (or locate `r11_d0_solver_basins.py`) under `--kernels`, and `tests/optimality.py` with the seed added across all 4 kernels.
  - **D12 matrix**: DHW x zones plus the race cells' axes as `#4240`'s body lists them (single zone, two-zone, combi store behind a mixing valve, 504 L buffer, priced switch stops, wood DHW coil with tank sensor read and absent).
  - **Null control**: two-zone flat plus every install without DHW plans byte-identically where the seed is not added.

### Verification (SCOPED & FAST — DO NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`)
- Re-measure `tests/optimality.py` across all 4 kernels (`SkylakeX`, `Haswell`, `Nehalem`, `Sandybridge`) and `r11_d0_solver_basins.py probe flat`.
- Run `python3 tests/structure.py` (target zero budget raises), `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` (keep `tests/golden/claimed_drift.txt` / `card_claimed_drift.txt` cleanly claimed if any scenario moves, with `# claims-for: 10.4.7`), and `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` + hand-mutation kills.
- Write the full handoff PR body (`BODY.md` including failing-test-first, mutation proof, kernel re-measurements, D12 matrix, null control, `Carry: R11-D0-GUESS-ENERGY-SEED (items 54637350)` resolved/closed, or carry routing per `carry_audit.py`).
- Verify `PYTHONPATH=tests/hastub:tests:custom_components PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`.

### Return Refs
- Push code to `refs/heads/handoff/r11-d0-guess-energy-seed` and `BODY.md` via `bash tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r11-d0-guess-energy-seed`.
- Confirm both `git ls-remote origin refs/heads/handoff/r11-d0-guess-energy-seed refs/heads/handoff-body/r11-d0-guess-energy-seed` before exiting.
