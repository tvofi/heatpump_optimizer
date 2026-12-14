## HPO Cloud Seat Dispatch (fixer / r11-outside-wood-masonry-heater)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `902112c32f1ebd9b84a54a05c9a55e7e696036a1`
- Expected return ref(s): `refs/heads/handoff/r11-outside-wood-masonry-heater`, `refs/heads/handoff-body/r11-outside-wood-masonry-heater`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-OUTSIDE-WOOD-MASONRY-HEATER` (`r11-outside-wood-masonry-heater`)

**CRITICAL PATH, SIZE L (Design Approved).** Starts from `origin/main` (`902112c32f1ebd9b84a54a05c9a55e7e696036a1`, post-`#4273` merge).

## Exact Git & Design Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster \
     refs/heads/design/r11-outside-wood-masonry-heater:refs/remotes/origin/design/r11-outside-wood-masonry-heater \
     refs/heads/design-verdict/r11-outside-wood-masonry-heater:refs/remotes/origin/design-verdict/r11-outside-wood-masonry-heater
   ```
2. Check out a detached worktree at `origin/main` (`902112c32f1ebd9b84a54a05c9a55e7e696036a1` or latest `origin/main`).
3. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/design/r11-outside-wood-masonry-heater:design.md` (`ce705debc4810074e69e3d4c8bb2dd995101f25a`)
   - `origin/design-verdict/r11-outside-wood-masonry-heater:verdict.md` (`4c09497f04ea79ff86f487b56256f1d036f5efd8`)
   - Roster entry `R11-OUTSIDE-WOOD-MASONRY-HEATER` in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`

## Brief, Scope & Carries (Re-measure at `902112c32f`)
- **Issue**: outside `#4244` (`@joonas141` — credit by name in PR body & release note summary).
- **Generic room-side heat source seam** (owner requirement: masonry heater, wood stove/fireplace, air-to-air heat pump, electric panel heaters — generic room-side heat source seam with per-source parameters, masonry heater as preset; hydronic wood-furnace slot & DHW hold-back must NOT trigger for non-water-heating sources; any learner pause/freeze justified with null control, never reusing `REASON_EXTERNAL_HEAT`'s blanket freeze by default).
- **Three carries from `4c09497f` verdict (must be satisfied / recorded cleanly)**:
  1. `saving-words` (`docs/configuration.md` "Room heat sources" subsection explains saved energy includes displaced pump energy).
  2. `d4-quote` (PR body quotes verbatim D4 ruling under mandate `6893738184`: `"D4 RULING (orchestrator, 2026-12-13, under mandate 6893738184 after 5 min of owner silence; the owner may override): room-source heat is EXCLUDED from the saving baseline, the same as the wood furnace reference exclusion; the counting variant stays only as the rejected alternative."`).
  3. `replay-signature` (`_replay_step` room-heat keyword goes after `house_heat_kw`, pinning identical replay arguments when no slot is configured).
- **Note on `after` edges**: `R11-OUTSIDE-HYBRID-SOURCE-P3B` (`#4273`) is merged. Note `R11-D12-TWOZONE-NO-LOWER-LEARNER` (`#4290`) and `R11-OUTSIDE-HYBRID-SOURCE-P3C` are in flight in parallel — check `origin/main` at your merge base and keep changes cleanly scoped per the approved design.
- **Null control & Perturbation**: With no room-side source configured, plans and learners are byte-identical to `origin/main` (`tests/golden.py` & both claim files byte-identical); removing the fired mass release plans more pump heat and folds a different heat-loss scale.

## Verification & PR Body (`fixer.md` steps 2–8)
1. Failing test first, mutation proof (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...`), and null control.
2. Run targeted fast checks (EXPLICITLY FORBID unscoped full `tests/run.sh` or unscoped `prepr.sh`):
   - Targeted feature/model/config_flow/golden checks covering modified files (`tests/features_model.py`, `tests/features_inputs.py`, `tests/config_flow_steps.py`, `tests/golden.py`, `tests/doc_claims.py`, `tests/structure.py`, `tests/entities.py`)
   - `python3 tools/audit/archscore/score.py --diff origin/main` (avoid silent budget raises; keep within `structure_budgets.json`)
   - `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`
3. Write PR body `/tmp/body-wood-masonry-heater.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (crediting `@joonas141` and including the verbatim D4 ruling), never emitting local host paths, and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-wood-masonry-heater.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-outside-wood-masonry-heater`
2. `bash tools/pr/body_push.sh r11-outside-wood-masonry-heater /tmp/body-wood-masonry-heater.md` (`refs/heads/handoff-body/r11-outside-wood-masonry-heater`).
