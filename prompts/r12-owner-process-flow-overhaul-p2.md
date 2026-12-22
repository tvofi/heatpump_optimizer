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
HPO_SEAT_KEY: role=fixer group=r12-owner-process-flow-overhaul-p2 model=pro
- Role/Topic: `fixer` / `r12-owner-process-flow-overhaul-p2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-process-flow-overhaul-p2`, `refs/heads/handoff-body/r12-owner-process-flow-overhaul-p2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-process-flow-overhaul-p2 model=pro
- Role/Topic: `fixer` / `r12-owner-process-flow-overhaul-p2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-process-flow-overhaul-p2`, `refs/heads/handoff-body/r12-owner-process-flow-overhaul-p2`

---

# `R12-OWNER-PROCESS-FLOW-OVERHAUL` PR 2 (Approved `ADR-R12-037` Design + 3 Verified `D4` Fixes)

Implement **PR 2** of the approved `ADR-R12-037` Process Flow schematic overhaul starting from latest `origin/main` (which already carries PR 1 `#4821` and `v11.0.3`):

1. **Fetch required refs (`--no-tags`)**:
   - `git fetch origin --no-tags main refs/heads/design/r12-owner-process-flow-overhaul-r3 refs/heads/design-verdict/r12-owner-process-flow-overhaul-r3`
   - Read the approved R3 design (`5c0b8f785f46952912908ba78c2cb9784db3110d`) and verdict before editing.
2. **PR 2 feature scope** (`ADR-R12-037`):
   - Implement the simplified control-room KPI bar at the top and complete visual mass-balance parity so all measured, modelled, or assumed flows add up visually (flow cannot disappear to nowhere; omit components when absent).
   - **Mandatory owner constraint**: Keep the `#4799` **BETA badge** intact in Process Flow until a later round.
3. **Also fix these 3 verified `D4` CSS/contrast bugs in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`** (failing test first + mutation proof):
   - **`D4-s1-01` / `D4-s3-01` (`high`, `P9`)**: Mismatched HA theme/`darkMode` pairings pair `darkMode`-literal ink/status tokens (`--hpo-ink`, `--hpo-ink-2`, `--hpo-accent`, `--hpo-ok`, `--hpo-warn`) with HA-theme `--hpo-surface`, dropping contrast on Process view (`.pv-hero` `1.02:1`, `.pv-title` `1.06:1`, `.pv-cap` `2.78:1`) and BoostStrip (`.boost-*` `1.17:1–2.66:1`). Pair ink/status and surface tokens consistently on the active theme surface.
   - **`D4-s1-02` / `D4-s3-02` (`high`, `P9`)**: Global `svg { width: 100%; }` overrides `<svg class="pv-svg" width="1488">`, crushing Process view text to `<3 px` at `375x812` and disabling `.pv-canvas` horizontal scroll (`scrollW/clientW = 1.00`). Scope `width: auto;` (or explicit intrinsic sizing) on `.pv-svg` so horizontal scroll works and text stays readable.
   - **`D4-s3-03` (`medium`, `P9`)**: `themeFallbacks()` regex stops at the first `)` inside `rgba(127, 127, 127, 0.3)`, emitting invalid `background: var(--hpo-divider, #3a3a3a));` that drops `.model-bar` background in dark mode (`alpha=0` vs light `0.12`). Fix the regex/parser cleanly so nested parens in fallback values are preserved accurately.
4. **Verify & hand off**:
   - Failing test first for each change, mutation proof (including reverting each fix fails its test), null control (matched theme stays clean).
   - Run `GATE_SCOPE=auto` and card/browser drift checks (`tests/card_drift.mjs` / `tests/card_browser.mjs` where available in environment).
   - Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` synchronously so `refs/prepr-receipts/<head>*` is pushed if green.
   - Push code to `refs/heads/handoff/r12-owner-process-flow-overhaul-p2` and `BODY.md` (with all required headings) to `refs/heads/handoff-body/r12-owner-process-flow-overhaul-p2`.
