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
HPO_SEAT_KEY: role=fixer group=r12-process-flow-beta-badge model=pro
- Role/Topic: `fixer` / `r12-process-flow-beta-badge`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-process-flow-beta-badge`, `refs/heads/handoff-body/r12-process-flow-beta-badge`

---

# Hotfix / Feature Clarification: Mark Process Flow (Setup schematic) view as BETA

- Base SHA (`v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Return refs:
  - Code: `refs/heads/handoff/r12-process-flow-beta-badge`
  - Body: `refs/heads/handoff-body/r12-process-flow-beta-badge` (via `tools/audit/seat/body_push.sh`)

## Owner Order (2026-12-21)
Clarify immediately that the shipped Process Flow schematic view (Setup tab expanded view) is **BETA** and scheduled for visual and hydraulic redesign in Round 12 (`R12-OWNER-PROCESS-FLOW-OVERHAUL`).

## Required Changes (keep minimal, zero budget raises!)
1. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`:
   - Add a clean, subtle `BETA` badge/pill on the Process Flow / Setup schematic view header (all 6 locales cleanly supported, using the universal label `BETA` or localized short badge, without growing `card_clone_copies` or `card_rule_copies`).
2. `docs/dashboard-card.md` and `README.md`:
   - Add a concise note where the Setup / Process Flow schematic view is described stating that the Process Flow view is currently **BETA** and will undergo visual and hydraulic redesign in Round 12 (referencing mockup fidelity, pipework routing, closed-circuit hydraulics, and full telemetry density).
3. Update any affected assertion in `tests/card_browser.mjs` or `tests/doc_claims.py` ONLY if required.

## Verification
- Run `node tests/card_browser.mjs` (if Playwright available) or syntax/unit check on card JS
- Run `python3 tests/doc_claims.py`, `python3 tests/structure.py`, `node tests/md_tables.mjs`
- Zero `structure_budgets.json` raises, zero changes to `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`, zero host paths, zero opinions, zero agent attribution.
