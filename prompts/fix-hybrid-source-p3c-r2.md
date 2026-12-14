## HPO Cloud Seat Dispatch (fixer / r11-outside-hybrid-source-p3c)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `3d7b9f6f88b39f038ec22b5887984ea524913536`
- Expected return ref(s): `refs/heads/handoff/r11-outside-hybrid-source-p3c`, `refs/heads/handoff-body/r11-outside-hybrid-source-p3c`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-OUTSIDE-HYBRID-SOURCE-P3C` (`r11-outside-hybrid-source-p3c`, re-enqueue `r2`)

**CRITICAL PATH, SIZE M.** `R11-OUTSIDE-HYBRID-SOURCE-P3B` (`#4273`) and `#4240` are merged on `origin/main` (`3d7b9f6f88b39f038ec22b5887984ea524913536`).
This supersedes stale `fix-hybrid-source-p3c` (claimed `06:31:30Z` with zero pushed refs).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster \
     refs/heads/design/r11-outside-hybrid-source-p2:refs/remotes/origin/design/r11-outside-hybrid-source-p2 \
     refs/heads/design-verdict/r11-outside-hybrid-source-p2:refs/remotes/origin/design-verdict/r11-outside-hybrid-source-p2 \
     refs/heads/handoff-wip/r11-outside-hybrid-source-p3:refs/remotes/origin/handoff-wip/r11-outside-hybrid-source-p3
   ```
2. Check out a detached worktree at `origin/main` (`3d7b9f6f88b39f038ec22b5887984ea524913536` or latest `origin/main`).
3. Ensure kernels/dependencies if needed (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/handoff-wip/r11-outside-hybrid-source-p3:BLOCKED.md` (`aa5ed1231a8e7197fc851bbc49f55fb46d39e503`)
   - `origin/design/r11-outside-hybrid-source-p2:design.md` (`558aa60aa6f83abe4ad1a6d2eea40d9b6070f65e`) & `verdict` (`aa10e1627d4350aa1080f2dcb59459d5c6c6b260`)
   - Roster entry `R11-OUTSIDE-HYBRID-SOURCE-P3C` (and all 7 `carry` items) in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`

## Brief, Scope & 7 Carries (Re-measure at `origin/main`)
- **Issue**: outside `#4001` (`@Markus8510`).
- **Build what the P3 split proposal's P3c names**:
  1. The payload block, the sensor, `describe_setup`, and the card-equal test.
  2. The price panel's third series (`2c593fbb` / `ee78bfbf`: hybrid source cost per kWh of heat as third comparison series once cost exists).
  3. Layout catalog labels for radiator lower zones (`3208b3ea`: `valve_upper_direct_slab` / `slab_shunt` in `topology.py` naming configured emitter across languages, `sv` and `de` included; null control with `floor`).
  4. Design `558aa60aa6` carries `n6` (away recovery hours print with source) and `dr3-loop` (outlet/return/flow fits printed with and without source delivery).
  5. `#4273` (`r11-outside-hybrid-source-p3b`) carries `e0286625` (D7 "reason published" payload & sensor surface for refused/stored mode), `528634e4` (`coordinator._whatif_solve` / `horizon.series(...)` with hybrid source), `7d496432` (freeze rows + `dr3-loop` + `n6`), and `9cdf6c3d` (publish why space learning stays frozen when stored mode on refused layout has switch enabled & source available).
- **Translations**: Every new user string goes into ALL SIX shipped languages (`strings.json`, `translations/en.json`, `sv`, `fi`, `de`, `da`, `nb`).
- **Null control**: With hybrid mode unconfigured, output is byte-identical (`golden.py`, `claimed_drift.txt` / `card_claimed_drift.txt` untouched if unclaiming).

## Verification & PR Body (`fixer.md` steps 2–8)
1. Failing test first, mutation proof (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...`), and null control.
2. **IMPORTANT FOR SPEED**: Run ONLY fast targeted checks (EXPLICITLY FORBID unscoped full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`):
   - Targeted sensor/surface/card/topology/model tests (`tests/features_surface.py`, `tests/features_model.py`, `tests/card.mjs`, `tests/entities.py`, `tests/doc_claims.py`, `tests/structure.py`)
   - `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`
3. Write PR body `/tmp/body-hybrid-source-p3c.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md`, never emitting local host paths, and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-hybrid-source-p3c.md
   ```

## Race Guard & Push Return Refs
1. Check `git ls-remote origin refs/heads/handoff/r11-outside-hybrid-source-p3c`: if already pushed by an earlier worker, STOP and do not overwrite.
2. Otherwise:
   - `git push origin HEAD:refs/heads/handoff/r11-outside-hybrid-source-p3c`
   - `bash tools/pr/body_push.sh r11-outside-hybrid-source-p3c /tmp/body-hybrid-source-p3c.md` (`refs/heads/handoff-body/r11-outside-hybrid-source-p3c`).
