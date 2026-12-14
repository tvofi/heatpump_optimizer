# Designer Assignment (`R11-OPTIONS-FLOW-CONSOLIDATION`, `size: L`)

Role contract: Read `dev/governance/roles/designer.md` and `CLAUDE.md` before starting.
- **Design ONLY**: produce an architect note committed on orphan/design branch `refs/heads/design/r11-options-flow-consolidation` (and/or `handoff/design-r11-options-flow-consolidation`). Do **NOT** edit production code, open a pull request, or push to `main`.
- Check existing `dev/governance/rosters/wave-r11-groups.json` (`origin/handoff/audit-r11-roster`) entry for `R11-OPTIONS-FLOW-CONSOLIDATION` for exact scope and `after` dependencies.

## Owner Requirements
1. **Top-level menu cap (`<= 7` categories)**: Consolidate `OptionsFlowHandler` in `custom_components/heatpump_optimizer/config_flow.py` (with matching keys/strings across `strings.json` and all 6 translation files `en`, `sv`, `de`, `fi`, `nb`, `da`, plus `tests/card.mjs` / `tests/config_flow_steps.py` / `tests/golden/config_flow.json`) so the **first-level options menu has at most `7` high-level categories**.
2. **Intuitive Sub-Levels (Level 2 and Level 3 where helpful)**: Design a clean, natural hierarchy so every single configuration field/option is easy to find, grouped logically without burying common actions or splitting tightly coupled fields.
3. **Zero Loss of Options + Full Incoming Round 11 Coverage**:
   - Inspect live `config_flow.py` and `strings.json` on `origin/main`, PLUS read incoming Round 11 option additions so the taxonomy accommodates all of them seamlessly:
     - `origin/design/r11-ai-setup-assistant` (`c2f7dd7b69ea`, approved design for `R11-AI-SETUP-ASSISTANT-P2` & `-P3`)
     - Open feature PR heads: `origin/fix/r11-outside-solar-forecast-sensor` (`PR #4294`), `origin/fix/r11-outside-hybrid-source-p3c` (`PR #4297`), `origin/fix/r11-outside-hybrid-source-p4` (`PR #4295`), `origin/fix/r11-outside-wood-masonry-heater` (`PR #4301`).
4. **Architecture & UX Constraints**:
   - Specify exact Level-1 categories (`<= 7`), every Level-2 / Level-3 step name, complete mapping of every existing + incoming option key to its step, menu navigation/back-link UX, `tests/card.mjs` (`UX-HEALTH A` parity across all 6 languages) & `tests/config_flow_steps.py` / `tests/golden/config_flow.json` update strategy, and structure-ratchet budget discipline (`tests/structure_budgets.json`, no unapproved raises).
   - Commit the design document (`DESIGN.md` or `design.md`) cleanly to `refs/heads/design/r11-options-flow-consolidation` and report the exact commit SHA and category tree summary in `status/design-options-flow.json`.
