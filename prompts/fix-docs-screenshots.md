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
HPO_SEAT_KEY: role=fixer group=r11-docs-screenshots model=pro
- Role/Topic: `fixer` / `r11-docs-screenshots`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-docs-screenshots`, `refs/heads/handoff-body/r11-docs-screenshots`

---

# Implement `R11-DOCS-SCREENSHOTS` (`r11-docs-screenshots`)

Implement Round 11 owner roster group `R11-DOCS-SCREENSHOTS` (Part 1 non-card-bundle screenshots + absorbed `R11-DOCS-SUPPORTED-INSTALLS-LEVELS` + carried `R11-SEAM-docs` reader-doc fixes), branching cleanly from `origin/main` (post-`#4154` `R11-D12-tank-ambient-entity` merge).

## Read Exact Brief & Carries First
Fetch `origin/main` and `origin/handoff/audit-r11-roster` into an isolated detached worktree and read the full `R11-DOCS-SCREENSHOTS` JSON entry (both `"brief"` and every item in `"carry"`) from `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`:
```bash
git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json | python3 -c 'import sys,json; print(json.dumps([g for g in json.load(sys.stdin)["groups"] if g["group"]=="R11-DOCS-SCREENSHOTS"][0], indent=2))'
```

## Scope & Split Boundaries
1. **Part 1 Screenshot Pass (Non-Card-Bundle Images Only)**:
   - Scope: `docs/img/setup/**`, `docs/img/model/**` **except** `card-dhw-band-weekly.png`, and `docs/img/readme/**` **except** any image rendered from the card bundle (every card-bundle image belongs to `R11-DOCS-SCREENSHOTS-CARD` — do NOT modify `docs/img/card/**` or `docs/img/model/card-dhw-band-weekly.png`!). Leave brand and icon assets untouched.
   - Render/verify each tracked PNG in scope against current `origin/main` (setup/options screens, model figures, Mermaid diagrams regenerated from their source blocks; note options menu carry `58541d80`: `Find a setting`, `All settings as text`, and their two pages).
   - Replace each superseded image, keep filename and alt text unless alt text is now wrong, and check every docs reference to replaced/removed images.
   - **Null control**: any image that re-renders with no semantic/visual change MUST be marked `current` and left byte-identical (never re-committed).
   - In the PR body, list every in-scope image with one of the three verdicts (`current`, `replaced`, or `removed` with reference fixed), backed by before/after verification.

2. **Absorbed `R11-DOCS-SUPPORTED-INSTALLS-LEVELS` & Install-Table Carries (`tools/audit/enumerate.py`, `docs/setup.md`)**:
   - Add the four `objective.json` levels to the generated supported-installs table (`DHW-enabled`, `wood furnace`, `cooling circuit`, `room list`) with cells derived strictly from production code predicates (never hand-written), and run the round-end regeneration pass via `python3 -I tools/audit/enumerate.py d12-installs --markdown` into `docs/setup.md`.
   - Address `#4154` carries (`75f36180` / `1af37daf` and `6dd5011d` / `296550d7`):
     - Probe row gate: true only with `buffer_room_temp_entity` configured (`also_needs` that key; production predicate `ThermalParameters.buffer_room_current is not None` set by `_live_sensor_fields`; verify empty-M branch refuses fallback-true gate).
     - Tank standing loss by surroundings: cites production predicate `needs hot-water tank or buffer tank` (no extra `when=` gate).
   - Address `d28e5b31` / `aa2cdb8b` / `f33071ff` & `820e3ccc`: remove each `planned:` mark in the registry whose named group has merged on `origin/main` (verify each against `git log --merges origin/main`), repair any moved/removed predicate (`saving_includes_wood` if removed), and regenerate `docs/setup.md` via `enumerate.py d12-installs --markdown`.
   - Include D12 combination matrix verification and null control (a feature marked yes on every install, measured).

3. **Carried Reader-Doc Fixes (`452440fb` & `D5-s1-01..04`)**:
   - Re-measure each at merge-base first (and run its harness under `dev/audit/rounds/round11/D5/s1/` at merge-base and HEAD):
     - `452440fb`: `docs/configuration.md` mixing-valve / control-entity sentence vs config flow's actual Flow-temperature write-target condition (+ matching strings/translations if applicable; null control: matching sentence untouched).
     - `D5-s1-01` (`dev/audit/rounds/round11/D5/s1/two_tank_gate.py`): `docs/setup.md` Wood buffer tank row & `docs/configuration.md` layout catalog / Wood tank top sensor row vs `ThermalParameters.topology_layout` (`two_tank_modelled`: valve + two zones + a wood probe, top or bottom).
     - `D5-s1-02` (`dev/audit/rounds/round11/D5/s1/control_paths.py`): `README.md` prose above the five-row Control path table stating "three control paths" -> match the actual five control paths.
     - `D5-s1-03` (`dev/audit/rounds/round11/D5/s1/page_names.py`): `docs/how-it-works.md` `'Grid costs page'` references (actual menu paths `'Grid peak tariff'` / `'Advanced settings -> Transfer fees and contract'`) + `docs/dashboard-card.md` `'Hot water options page'` if still present (check scope/overlap cleanly).
     - `D5-s1-04` (`dev/audit/rounds/round11/D5/s1/fee_refusal.py`): `docs/how-it-works.md` over-bound fee component `'flagged, not refused'` vs `grid_fee.spec_problem` refusal on save.

## Verification & Handoff (`fixer.md`)
1. Run and verify all exit `0`:
   - Every D5-s1 harness (`two_tank_gate.py`, `control_paths.py`, `page_names.py`, `fee_refusal.py`) + `enumerate.py d12-installs` check & `--self-test`
   - `python3 -I tests/doc_claims.py`
   - `node tools/site/build_docs.mjs` (or scoped docs build test) & `node tests/md_tables.mjs`
   - `python3 -I tests/structure.py` and `python3 -I tests/entities.py`
   - `node tools/policy/policy_lint.mjs` and `node tools/policy/brief_lint.mjs`
   - `python3 -I tools/pr/ci_predict.py --base origin/main`
   - `python3 -I tools/audit/seat/mutant_run.py --diff origin/main...HEAD --probe` on `tools/audit/enumerate.py` changes
2. Write complete PR body (`## Summary`, `## Closes`, `## Head`, `## Architecture score`, `## Mutation proof`, `## Null control`, `## Figures` if figure generator applies, `## Red checks`, `## Unpinned sites`, `## Forward-carry`), ensuring zero host-specific user paths anywhere.
3. Run `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` (`rc=0`).
4. Push code and body refs:
   - `bash tools/audit/seat/handoff_push.sh r11-docs-screenshots`
   - `bash tools/audit/seat/body_push.sh r11-docs-screenshots <body-file>`
