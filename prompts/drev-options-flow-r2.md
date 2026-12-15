## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r11-options-flow-consolidation model=pro
- Role/Topic: `design-reviewer` / `r11-options-flow-consolidation`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design-verdict/r11-options-flow-consolidation`

---

You are the **Design Reviewer** (`design-review.md`) for Round 11 group **`R11-OPTIONS-FLOW-CONSOLIDATION`** (`size: L`, revision round 2).

Read first in a detached worktree of `origin/main`:
1. `CLAUDE.md`, `dev/governance/roles/design-review.md`, `dev/governance/roles/designer.md`, `dev/governance/rules/finding-propagation.md`, `dev/governance/rules/writing-for-agents.md`, `dev/governance/rules/claim-files.md`.
2. Fetch and inspect:
   - Revised design at `refs/heads/design/r11-options-flow-consolidation` (`9a1dd03326:design.md`)
   - Round 1 verdict at `refs/heads/design-verdict/r11-options-flow-consolidation` (`9bc5830451:VERDICT.md`)
   - Updated roster entry for `R11-OPTIONS-FLOW-CONSOLIDATION` at `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json` (`80dce1b91b`+, which now includes `R11-OWNER-SCENARIO-SAVINGS` in `after` and all expanded `files`)
   - Open predecessor PR `#4298` (`origin/fix/r11-owner-scenario-savings` and `origin/design/r11-owner-scenario-savings` `5823e8b747`).

## Adversarial Review Focus (Round 2)
Verify Round 1 `revise` points (`9bc5830451:VERDICT.md` Points 1–3) + Fixer Notes + base truth:
1. **`R11-OWNER-SCENARIO-SAVINGS` (`PR #4298`) integration**: Total `_OPTION_PAGES` = `29` (including `#4298` `scenario_savings` placed intuitively under `menu_savings_energy` + AI setup assistant), all 8 `CONF_SCENARIO_*` fields, `strings.json` + 6 translations, `tests/config_flow_steps.py` (`scenario_savings` & `shows_menu(..., "advanced")` sites), doc page counts, and §7 `after`/revalidation covered. Level-1 top menu stays `<= 7` categories with clean Level-2/3 hierarchy and parent `Back` navigation.
2. **`dev/audit/rounds/round4/D6/claims.{py,json,md}` (`tests/harness_headers.py`)**: `:561-606` (`STRINGS["options"]["step"]["advanced"]`, `C26`/`C27`/`C28`/`C29`) and regenerated JSON/MD included in §5, §6, and §7 hot files.
3. **Complete §5 assertion & doc inventory**: Verify `tests/doc_claims.py:750, 763, 2481`, `tests/card.mjs:4077, 4778-4780`, `tests/config_flow_steps.py:7225, 7283, 7432, 7550, 7988, 8039, 8326, 8343, 9786, 9817, 9855`, `tests/nightly_ha.py:1249-1251`, and `docs/setup.md:324`, `docs/configuration.md:423, 1400` are accurately captured, plus structure budget fit (`settings_index.py` hosting `_M`/`BACK_STEP`/`BACK_LABEL` so `tests/structure.py` needs 0 budget raises) and `"back"`/submenu exclusion in leaf-page checks.

## Verdict Publication (IMPORTANT filename!)
- Write **lowercase `verdict.md`** at the commit root (so `beat_jobs.py` reads it cleanly without case-collision; do **not** commit uppercase `VERDICT.md` alongside it), starting with exact line:
  `Design review: approve <full-40-sha-of-design/r11-options-flow-consolidation>` (or `Design review: revise <full-40-sha> <class>` if blocking flaw remains).
- Push cleanly (fast-forward on `refs/heads/design-verdict/r11-options-flow-consolidation` `9bc5830451`) and verify `ref_privacy` has zero leaks.
