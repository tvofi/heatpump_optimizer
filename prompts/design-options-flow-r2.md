## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r11-options-flow-consolidation model=pro
- Role/Topic: `designer` / `r11-options-flow-consolidation`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r11-options-flow-consolidation`

---

You are the **Designer** for Round 11 group **`R11-OPTIONS-FLOW-CONSOLIDATION`** (`L`, size `L`, Round 11 closure), running revision round 2 (`design-options-flow-r2`).

Read these first in your detached worktree of `origin/main`:
1. `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/rules/finding-propagation.md`, `dev/governance/rules/writing-for-agents.md`, `dev/governance/rules/claim-files.md`.
2. Fetch and inspect:
   - Your Round 1 design: `refs/heads/design/r11-options-flow-consolidation` (`199df2d1f759d0ab312178d93c76f945e403b0f3:design.md`)
   - Design-review Round 1 verdict: `refs/heads/design-verdict/r11-options-flow-consolidation` (`9bc5830451:VERDICT.md`)
   - Open predecessor PR `#4298`: `origin/fix/r11-owner-scenario-savings` (and `origin/design/r11-owner-scenario-savings` `5823e8b747`)
   - Updated roster entry for `R11-OPTIONS-FLOW-CONSOLIDATION` on `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json` (orchestrator added `R11-OWNER-SCENARIO-SAVINGS` to `after` and expanded `files` with `settings_index.py`, `heatpump-optimizer-card.js`, `tests/{card.mjs,card_drift.mjs,entities.py,doc_claims.py,features.py,golden.py,nightly_ha.py}`, `tests/golden/{claimed_drift,card_claimed_drift}.txt`, `dev/audit/rounds/round4/D6/claims.{py,json,md}`, `README.md`, `docs/{architecture,dashboard-card,heat-curve,how-it-works}.md`, `docs/index.html`).

## Required Revision Scope (`9bc5830451:VERDICT.md` Points 1–3 + Fixer Notes)
1. **Account for `R11-OWNER-SCENARIO-SAVINGS` (`PR #4298`)**: Include `#4298` (`scenario_savings`, 8 `CONF_SCENARIO_*` fields, `strings.json` + 6 translations, `tests/config_flow_steps.py` `"scenario_savings"` & `shows_menu(..., "advanced")` sites) in §1, §3.1/§3.2 (place `scenario_savings` intuitively under `menu_savings_energy`, updating total `_OPTION_PAGES` leaf count to `29` including AI assistant and `#4298`), §5 (`tests/config_flow_steps.py` and doc counts), and §7 `after`/revalidation. Keep Level-1 top menu strictly `<= 7` entries with intuitive Level-2/Level-3 groupings and clean parent `Back` navigation.
2. **`dev/audit/rounds/round4/D6/claims.{py,json,md}` (`tests/harness_headers.py`)**: Include `dev/audit/rounds/round4/D6/claims.py:561-606` (`STRINGS["options"]["step"]["advanced"]`, `C26`/`C27`/`C28`/`C29`) and regenerated `dev/audit/rounds/round4/D6/claims.{json,md}` in §5, §6 (`python3 tests/harness_headers.py`), and §7 hot files.
3. **Complete §5 test & doc assertion inventory**: Explicitly include all missed sites named in `9bc5830451:VERDICT.md` point 3:
   - `tests/doc_claims.py:750, 763, 2481` (`"**Advanced settings → ...**"`)
   - `tests/card.mjs:4077` (`/Advanced settings/.test(dest)`) and `:4778-4780` (advisor step strings)
   - `tests/config_flow_steps.py:7225, 7283, 7432, 7550, 7988, 8039, 8326, 8343, 9786, 9817, 9855`
   - `tests/nightly_ha.py:1249-1251`
   - `docs/setup.md:324`, `docs/configuration.md:423, 1400` (`"first menu"` / `"first-menu"` prose)
4. **Budget & edge-case guards from Verdict Notes**:
   - Address `config_flow.py` `module_excess_loc` zero headroom (`21569 <= 21569`): specify hosting `_M` / `BACK_STEP` / `BACK_LABEL` in `settings_index.py` (currently `261` LOC) or trimming non-functional lines in `config_flow.py` so `python3 tests/structure.py` passes with zero budget raise.
   - Specify excluding `"back"` and `_OPTION_MENUS` submenu keys in leaf-page checks (`tests/entities.py:733`, `tests/doc_claims.py:2406-2412`, `tests/config_flow_steps.py:5086, 9989-10004`) while preserving `menu_title_mismatches` and `advisor.step_grid`'s `, then ...` second-clause grammar in `tests/card.mjs:15105-15140`.
   - Fix `SI:180-261` line range (ends at `261`), note shared `nb`/`da` labels, note `tests/run.sh --all` vs `GATE_SCOPE=auto`, `tests/mutation_table.py --scope changed --base origin/main`, and verify `docs/configuration.md:313` editable page count.

## Output & Verification
- Only edit `design.md` (zero production code edits). Verify all cited lines/paths against `origin/main` (and predecessor branches).
- Push fast-forward on `refs/heads/design/r11-options-flow-consolidation` (`git push origin <sha>:refs/heads/design/r11-options-flow-consolidation`) and report the new commit SHA and how Points 1–3 + notes were resolved.
