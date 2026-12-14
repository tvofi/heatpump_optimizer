## HPO Cloud Seat Dispatch (design-reviewer / r11-zero-power-builds-t3)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `a4928ba8b234fc2886d07bf673f048a15416a1ae`
- Expected return ref(s): `refs/heads/design-verdict/r11-zero-power-builds-t3`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Design Review: `R11-ZERO-POWER-BUILDS-T3` (`a4928ba8b234fc2886d07bf673f048a15416a1ae`)

Review `origin/design/r11-zero-power-builds-t3` at `a4928ba8b234fc2886d07bf673f048a15416a1ae` (delta from prior `1c412a80cda9fcb9c40b640f0364766f6e7b8041` / verdict `1c34794d99651239e8168c5736d7eca59217447c`, addressing blocked handoff `3cc86564406516b0ba16b724ed589576ff18e2d9` & `BLOCKED.md` at `4ae7c14997a43722d753707742a351d39d09908f`).

## Setup & Role Contract
1. Follow `dev/governance/roles/design-review.md` adversarially from a detached worktree at `94b29e25578a916950e934e108498efac0b157bb` (and inspect any delta to `origin/main` `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`).
2. Fetch cleanly (`--no-tags`):
   ```bash
   git fetch origin --no-tags main 94b29e25578a916950e934e108498efac0b157bb \
     refs/heads/design/r11-zero-power-builds-t3:refs/remotes/origin/design/r11-zero-power-builds-t3 \
     refs/heads/design-verdict/r11-zero-power-builds-t3:refs/remotes/origin/design-verdict/r11-zero-power-builds-t3 \
     4ae7c14997a43722d753707742a351d39d09908f
   ```
3. Read `origin/design/r11-zero-power-builds-t3:design.md` (`a4928ba8b2`), `git diff 1c412a80cda9fcb9c40b640f0364766f6e7b8041 a4928ba8b234fc2886d07bf673f048a15416a1ae`, `4ae7c14997:BLOCKED.md`, and `origin/design-verdict/r11-zero-power-builds-t3:verdict.md` (`1c34794d`).

## Specific Points to Attack
1. **CPU budget (`D9`)**: Verify whether skipping `_co_optimize` coil replans when `arm != _OFF` plus `_self_priced_rounds` fixed-point early exit (`atol=1e-4`) soundly closes the `986.3 > 802.1` `cpu_ratio` block without regressing solver quality, `_OFF` byte-identity, or `tests/features_model.py` P1 invariants (`_wf_pair` returning `P = Q` / `R2` within `1e-4`).
2. **Structure ratchet (`tests/structure.py`)**: Verify the six cited payments in `optimizer.py` at `94b29e25578a916950e934e108498efac0b157bb` — confirm they are genuine, sound, non-gaming refactors keeping `module_excess_loc <= 21592`, `functions_cc_over_15 <= 25`, `class_excess_loc <= 16736`, and `archscore dS +0.0000 NULL`.
3. **Prior R2 carries & test call sites**: Verify closure of `avoid-signature-test-sites` (`_avoid_priced_switches` keeps 3-tuple return + positional signature with keyword `wood_temps=None`, compatible with `tests/features.py` & `tests/features_plan.py` spies), `loopB-no-recompare` (`_hot_water_better` check), and `p1-pair-loopB` (`_wf_pair` pairing).
4. **Serial order**: Note PR `#4289` (`R11-COLD-RANK-BOUND-REMEASURE`) is currently open (`6087a5cf2c8e`) — verify serial-order / merge-base expectations if `#4289` lands before/after `T3`.

**IMPORTANT FOR SPEED**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`. Read code/tests and run targeted probes only if needed.

## Output Contract (`refs/heads/design-verdict/r11-zero-power-builds-t3`)
1. Write `verdict.md` whose first line strictly follows `design-review.md`:
   - `Design review: approve a4928ba8b234fc2886d07bf673f048a15416a1ae`
   - OR `Design review: revise a4928ba8b234fc2886d07bf673f048a15416a1ae <class>`
2. Commit `verdict.md` cleanly on top of `origin/design-verdict/r11-zero-power-builds-t3` (`1c34794d99651239e8168c5736d7eca59217447c`) with no host paths or attribution trailers, and push to `refs/heads/design-verdict/r11-zero-power-builds-t3`.
