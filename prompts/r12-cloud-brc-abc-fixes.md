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
HPO_SEAT_KEY: role=fixer group=R12-BRC-ABC-FIXES model=pro
- Role/Topic: `fixer` / `R12-BRC-ABC-FIXES`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d3371c25c8`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-abc-fixes`

---

# R12 BRC Pre-Freeze Three Findings (A, B, C) — `r12-cloud-brc-abc-fixes`

- **Base**: `probe/pre-t-brc-preview-1925` (or `d3371c25c8`; fetch `origin refs/heads/probe/pre-t-brc-preview-1925` and `origin refs/heads/probe/pre-t-review-brc4-engine-early @ da3c6ce5c1`).
- **Return ref**: `refs/heads/handoff-wip/r12-cloud-brc-abc-fixes` (push ONLY to this ref; **DO NOT** open a PR or touch `main`).
- **Source review**: Read `probe/pre-t-review-brc4-engine-early @ da3c6ce5c1` in FULL, including `out/probes4_head.txt` and `out/probes4_base.txt`!

## The Three Findings to Fix (ALL THREE REQUIRED BEFORE FREEZE)

### Finding A (`42fc1106bf`, `tank_memory.py` `stand_in`/`async_fallback` and `pump_arbiter.py` `_effective`)
- **Bug**: A uniform store or a tank-in-tank whose ONLY probe is entered as the buffer probe is no longer read there. After a restart, the kept `49.3 C` becomes an assumed `45.3 C`, and a hot-water run is judged without a reading: a store standing at its set-point (`50 C`) is booked as charging. `tank_levels` still reads that probe, so the two disagree.
- **Required Repair**: **One owner** answers which probe stands for the store, and all three (`tank_memory.py` `stand_in`/`async_fallback`, `pump_arbiter.py` `_effective`, and `tank_levels`) ask it. **No special case per store kind.**

### Finding B (same commit `42fc1106bf`)
- **Bug**: After a restart, the lower part of a uniform store or tank-in-tank is planned at `20 C` whatever the store holds. First day's plan, field house at `2 C`: `15.13` against `12.29` (tank-in-tank), `23.98` against `21.91` (uniform). With two probes the base read it right.
- **Required Repair**: For these kinds, a missing part takes the known reading of the store, **by the same owner as in A**.

### Finding C (`d6f76350ab`, `zone_physics.py` `_worst_substep_rate`)
- **Bug**: `tests/features_surface.py:11163` is red: `3877` sub-steps where it wants `1`; green at `22fe976d3a`. That is speed as well as a red.
- **Required Repair**: **Repair the rate (`_worst_substep_rate`), NOT the expectation!**

## Mandatory Discipline & Verification
1. **Failing test FIRST** for each of A, B, and C:
   - A and B: test uniform, tank-in-tank, and layered, with one probe in either place AND two probes; **layered store and separate tank as null control**.
   - C: `tests/features_surface.py:11163` must fail before and pass after (without touching the expectation).
2. **Run the reviewer's own two probe scripts** from `probe/pre-t-review-brc4-engine-early @ da3c6ce5c1` (`out/probes4_head.txt` / `out/probes4_base.txt`) again and verify they pass!
3. **Run fast/medium checks** (NO slow full `mutation_table` loop — keep it fast!):
   - `python3 tests/features_surface.py`
   - `python3 tests/features_model.py`
   - `python3 tests/features_inputs.py`
   - `python3 tests/features_dhw.py`
   - `python3 tests/physics_metamorphic.py`
   - `python3 tests/guard_pins.py`
   - `python3 tests/structure.py` (must be `rc=0`, zero budget raises!)
4. **Report in commit message & status note**:
   - 40-char `HEAD` pushed to `refs/heads/handoff-wip/r12-cloud-brc-abc-fixes`
   - Exact unpiped `rc` and verbatim last line of each of the 7 scripts above + reviewer's probe scripts before/after
   - Explicitly list every relevant script NOT run.
