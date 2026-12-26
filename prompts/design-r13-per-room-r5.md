## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r13-per-room-r5 model=pro
- Role/Topic: `designer` / `r13-per-room-r5`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `13d3703a2a52565b8757109b44d96bc4360ab0eb`
- Expected return ref(s): `refs/heads/design/r13-per-room-r5`

---

# Design Re-cut (Round 5): `R13-PER-ROOM` (`design-r13-per-room-r5`)

Role: `designer` (`dev/governance/roles/designer.md`).
Target ref: `refs/heads/design/r13-per-room`
Pinned starting head SHA: `13d3703a2a52565b8757109b44d96bc4360ab0eb`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/design-verdict/r13-per-room` (`ef8b1df7` — always fetch with `+refs/heads/design-verdict/r13-per-room:refs/remotes/origin/design-verdict/r13-per-room` because verdict commits are orphan/non-fast-forward).
Return ref: `refs/heads/design/r13-per-room` (fast-forward commit on top of `13d3703a2a52565b8757109b44d96bc4360ab0eb`).

Check out a FULL checkout (`--no-tags`, never shallow) of `refs/heads/design/r13-per-room` at `13d3703a2a52565b8757109b44d96bc4360ab0eb`, and read `origin/design-verdict/r13-per-room:verdict.md` (`ef8b1df7`).

## Address the single revise point in `ef8b1df7` and fold its concrete fixer notes

1. **Revise 1 (`architecture-unsound` — E8 guard predicate)**:
   - Redefine E8 from `not (buffer_is_store and mixing_valve.is_throttling)` to `not mixing_valve.is_throttling(p.mixing_valve_mode)` at:
     - `design.md:95,120,147,196`
     - `part-1-solver.md:11,35`
     - `part-3-flow-card.md:66`
   - Search ALL files under `design/r13-per-room` for every mention of `E8` and `buffer_is_store` so zero contradictions remain anywhere in the design.
   - Align `design.md:147` (the `buffer` row) so small-buffer installs (`< 100.0` L, including default `35.0` L) with a throttling valve read `T throttled_valve`, and only `mixing_valve_mode == none` reads `as no_valve` — matching `zone_physics.py:299` on `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`). Keep `part-1-solver.md:35`'s invariant ("Behind a throttling valve, `room_ceilings` is None and `command_shift` is None") matching the exact predicate used by `zone_physics.py:299`.

2. **Fold concrete fixer notes from `ef8b1df7` into `part-2-actuation.md`** (keeping `R13-VALVE-UA-LEARN` cleanly separated):
   - `coordinator.py:929` (`_fold_flow_lift`, called at `coordinator.py:8724`): store the closing interval's `shift_in_force` in `pending` and subtract the closing interval's shift rather than the current cycle's, preventing shift leak on the cycle control ends or a room opens/closes.
   - `flow_lift.py:395`: check physical `supply > FLOW_SUPPLY_MAX_C` before subtracting `shift_in_force`, so an implausible reading above `75` °C cannot slip past the cap once reduced.
   - `pump_arbiter.py:1256` (`_hold_sweep`) and `pump_arbiter.py:1264` (`sweep_band_k`): subtract `shift_in_force` or gate sweeps while a shift is active so a single-room controlled house cannot start a sweep with unreduced `sweep_floor_c`.
   - `coordinator.py:6631` (`async_publish_current_action`): note callers `climate.py:262` and `coordinator.py:7713` (`_async_peak_guard_transition`) alongside `_async_step_tail` (`coordinator.py:6655`) and confirm boost, manual plan, and climate-entity calls stay unshifted.
   - Also preserve the remaining sibling-site rationales from `ef8b1df7` (`pump_arbiter.py:736,887,1294,1296,1589`, `coordinator.py:978,4722`) and the `R13-VALVE-UA-LEARN` separation note (exploratory 3-seed `recut-valve.txt` §3 is not proof to lift E8; harness must be committed and all 5 cells re-run across the full weather set).

## Checks & push

- Verify every cited `origin/main` file and line number against `d8f38327b87267b91f14ac81d5583ce166e986e0`.
- Run `python3 -I tools/audit/seat/ref_privacy.py` (zero host paths or local usernames).
- Commit fast-forward on top of `13d3703a2a52565b8757109b44d96bc4360ab0eb`, push to `refs/heads/design/r13-per-room`, and update `status/design-r13-per-room-r5.json` to `done` with the new head SHA.
