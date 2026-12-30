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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-f3456 model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-f3456`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-f3456`

---

Implement **Round 3 Engine Review Findings 3, 4, 5, and 6** (`origin/probe/pre-t-review-brc3-engine-22fe976d @ bf47ce740a`, `RESULT.md`) cleanly on top of `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`) on clean Linux cloud hardware!

**CRITICAL BOUNDARY**: **DO NOT TOUCH FINDING 1** (the combi hot-water readiness solver miss in `optimizer.py` / `features_plan.py:11092, :11112, :11117, :11181, :11238`)! An Opus seat is writing `probe/pre-t-patch-brc-combi-readiness` for Finding 1 to apply LAST — build cleanly so Finding 1's patch applies on top without conflict!

Fetch `--no-tags origin refs/heads/handoff-wip/r12-brc-ckpt2` and `origin/probe/pre-t-review-brc3-engine-22fe976d`, checkout `f24cf262ab6f829b5e3bc269699020f3df1e315d`, and read `origin/probe/pre-t-review-brc3-engine-22fe976d:RESULT.md`!

## Exact 4 Findings to Implement (clean atomic commits on top of `f24cf262ab`, NEVER rewrite `..f24cf262ab`!)

### 1. Finding 3 — False notice about heat pump outlet limit when store maximum is lower (`BLOCK`)
- `legionella.py:284` and `:794` currently hand the combi/buffer store's `buffer_max_temp` over as the heat pump's `pump_max_outlet_c`, causing a house with store max 55 °C and NO pump outlet limit to falsely tell the owner *"the heat pump's maximum outlet temperature setting is 55 °C ... Raise the maximum outlet temperature setting"*.
- Fix cleanly: distinguish the store maximum from the heat pump's outlet limit (`legionella.py` + `running_cycle.py`), and add a dedicated repair notice text for the store's maximum (chosen when the store maximum is the lower of the two limits below the disinfection threshold!) across **all 7 catalogues** (`strings.json` byte-identical to `translations/en.json`, plus `translations/{da,de,en,fi,nb,sv}.json`, preserving placeholders, zero forbidden straight single quotes!), plus `README.md` (`### Repair notices`) and `tests/doc_claims.py` (`SURFACE_EXEMPT` if required).
- Add a TDD test in `tests/features_dhw.py` pinning: (a) store max 55 °C, no pump outlet limit -> new store-max notice (NOT `max_outlet`); (b) pump outlet limit 50 °C < store max 55 °C -> `max_outlet` notice; (c) null control normal store max 65 °C -> neither notice fires. Verify `tests/doc_claims.py` and `tests/features_dhw.py` pass `rc=0`!

### 2. Finding 4 — `_step_unvalved_1z` through `step_nodes` (`BLOCK`)
- In `custom_components/heatpump_optimizer/zone_physics.py:842` (`_step_unvalved_1z`), replace Python `sum` with the reviewer's verified line:
  `new_x = step_nodes(law, np.array(driven)[:, None], gain_air[:, :1] * h0)[:, 0].tolist()`
- Verify `tests/features_surface.py:11084` passes bit-exact (`0` gap) and `tests/physics_metamorphic.py` passes `38/38` (`rc=0`)!

### 3. Finding 5 — Settle each remaining red row with a verified reason
- Check each row in `RESULT.md` Finding 5 on `f24cf262ab` (skipping Finding 1's 5 lines `:11092/:11112/:11117/:11181/:11238`!):
  - `tests/features_plan.py:11178`, `:11184` (combi plan tank steps 14,104 vs 10,000): investigate why 14,104 vs 6,478 on main; if legitimate two-node work, record exact reason & measured figure; if accidental extra work, note clearly.
  - `tests/features_plan.py:11082` (hold after combi cycle: 0 vs 2 steps on main; cycle and hot water served): verify and settle with clear reason in test.
  - `tests/features_plan.py:7195` (one arm runs where two asked for; plans agree): verify and settle with clear reason.
  - `tests/features_plan.py:2845` (example gone due to few-millionths margin): move example or settle cleanly with clear reason.
  - `tests/features_surface.py:14397` (plan tipped between near-equal 87.029 vs 87.049; four nearby start temps still give the reason): move the example start temperature cleanly so the check tests the intended reason.
  - `tests/generality_matrix.py` 4 rows (F7, `config_flow.py:3761`): confirm whether `27927f7558` (already in `f24cf262ab`) already passes `generality_matrix.py` `73/73` (`rc=0`)!

### 4. Finding 6 — Hold the two `tests/optimality.py:768-780` cells to the head's measured figures (`0.94 %` and `0.66 %`)
- Replace the two unchecked exemptions in `tests/optimality.py:768-780` (which currently state stale `0.37 %` and `1.00 %` and skip checking the cells!) with real bounded checks that state AND enforce the head's measured figures (`0.94 %` and `0.66 %`, with tiny clean margin if needed — verify by running `python3 tests/optimality.py` WHOLE!).

## Hard Constraints
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>`.
- **NO budget raises**, do NOT touch `tests/structure_budgets.json`, `tests/stress_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`.
- **DO NOT add `getattr(..., default)` in production**.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-f3456`** (do NOT push `handoff-body/*`, `handoff/*`, `probe/*`, `review/*`).

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- `python3 tests/features_dhw.py`
- `python3 tests/physics_metamorphic.py`
- `python3 tests/optimality.py`
- `python3 tests/generality_matrix.py`
- `python3 tests/doc_claims.py`
- `python3 tests/comment_ratchet.py`
- `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
- `python3 tests/mutation_table.py --scope changed --base f24cf262ab6f829b5e3bc269699020f3df1e315d --pin-killed` then `--max 0`
Include exact unpiped `rc` + verbatim last line of every script run + NOT RUN list in the final commit message body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-f3456`, and stop cleanly.
