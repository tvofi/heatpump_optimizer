## HPO Cloud Seat Dispatch (design-reviewer / r11-zero-power-builds-t3)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `5b13f25a883e29ed9b48cfd8a6e5c73975bc0522`
- Expected return ref(s): `refs/heads/design-verdict/r11-zero-power-builds-t3`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Design Review: `R11-ZERO-POWER-BUILDS-T3` (`5b13f25a883e29ed9b48cfd8a6e5c73975bc0522`)

**Supersedes `design-rev-t3-a4928ba8` (`a4928ba8b2`).** Review `origin/design/r11-zero-power-builds-t3` at **`5b13f25a883e29ed9b48cfd8a6e5c73975bc0522`** (against `origin/main` `94b29e25578a916950e934e108498efac0b157bb`, prior approved R2 `1c412a80cda9fcb9c40b640f0364766f6e7b8041`, verdict `1c34794d99651239e8168c5736d7eca59217447c`, and `BLOCKED.md` at `4ae7c14997a43722d753707742a351d39d09908f`).

## Setup & Role Contract
1. Follow `dev/governance/roles/design-review.md` adversarially from a detached worktree at `94b29e25578a916950e934e108498efac0b157bb` (also inspect any delta to `origin/main` `a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9`).
2. Fetch cleanly (`--no-tags`):
   ```bash
   git fetch origin --no-tags main 94b29e25578a916950e934e108498efac0b157bb \
     refs/heads/design/r11-zero-power-builds-t3:refs/remotes/origin/design/r11-zero-power-builds-t3 \
     refs/heads/design-verdict/r11-zero-power-builds-t3:refs/remotes/origin/design-verdict/r11-zero-power-builds-t3 \
     4ae7c14997a43722d753707742a351d39d09908f
   ```
3. Read `5b13f25a883e29ed9b48cfd8a6e5c73975bc0522:design.md` completely, `4ae7c14997:BLOCKED.md`, and `1c34794d9965:verdict.md`.

## Specific Points to Attack
1. **Alternative 1 (`_coopt_due`) + no-op `space_of` cut**: Verify skipping `_co_optimize` on descended coil arms and breaking when `np.array_equal(built.schedule, dhw)` soundly resolves D9 `cpu_ratio` (`514.65 <= 802.15`) without regressing `_OFF` / coil-absent byte-identity, `_wf_pair` (`P = Q` / `R2`), or `objective(..., None, avail)` fallback on round-0 no-op break.
2. **Pin & signature preservation**: Verify `if arm != _OFF or wood is None:` keeps `GUARD_OFF.255b914a` and `_co_optimize.CMP_BOUND.674746fd` intact, `_avoid_priced_switches` keeps its 3-tuple return + positional signature (`tests/features.py` untouched), and `_coopt_due` keeps `_optimize_with_dhw` CC `<= 15`.
3. **Zero-raise `structure.py` payments**: Inspect every cited payment in `optimizer.py` at `94b29e25578a916950e934e108498efac0b157bb` (`_MULTI_START_SOLVES` comment, dead locals in `_optimize_space_only`, `_space_breach_due` inline, 4 argument wrappings) — confirm they preserve comments/docstrings/pins cleanly, keep `module_excess_loc <= 21592`, `class_excess_loc <= 16755`, `functions_cc_over_15 <= 25`, `comment_ratchet <= 2262`, and `archscore dS +0.0000 NULL`.
4. **Serial order & R2 carries**: Verify closure of R2 carries (`avoid-signature-test-sites`, `loopB-no-recompare`, `p1-pair-loopB`) and note PR `#4289` (`R11-COLD-RANK-BOUND-REMEASURE`, `6087a5cf2c8e`) open in parallel.

**IMPORTANT FOR SPEED**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`. Read code/tests and run targeted probes only if needed.

## Output Contract (`refs/heads/design-verdict/r11-zero-power-builds-t3`)
1. Write `verdict.md` whose first line strictly follows `design-review.md`:
   - `Design review: approve 5b13f25a883e29ed9b48cfd8a6e5c73975bc0522`
   - OR `Design review: revise 5b13f25a883e29ed9b48cfd8a6e5c73975bc0522 <class>`
2. Commit `verdict.md` cleanly on top of `origin/design-verdict/r11-zero-power-builds-t3` (`git fetch origin --no-tags refs/heads/design-verdict/r11-zero-power-builds-t3` first!) with no host paths or attribution trailers, and push to `refs/heads/design-verdict/r11-zero-power-builds-t3`.
