## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract (`dev/governance/roles/design-review.md`) strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`, or `bus.sh`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render design-review --out /tmp/role-pack-drev-options-flow.md` (when applicable to your role) before judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=design-review group=r11-options-flow-consolidation model=pro
- Role/Topic: `design-review` / `r11-options-flow-consolidation`
- Repository: `tvofi/heatpump_optimizer`
- Target design ref & SHA: `refs/heads/design/r11-options-flow-consolidation` @ `199df2d1f759d0ab312178d93c76f945e403b0f3`
- Expected return ref: `refs/heads/design-verdict/r11-options-flow-consolidation`

---

You are `hpo-design-reviewer` (`dev/governance/roles/design-review.md`) reviewing the pipelined L-group design note for **`R11-OPTIONS-FLOW-CONSOLIDATION`** (`refs/heads/design/r11-options-flow-consolidation` at `199df2d1f759d0ab312178d93c76f945e403b0f3`, base `1e98006662ec5ac48051aeb9899efa2f28e9bb51`).

- **Return ref**: push your orphan commit (containing `VERDICT.md` and lightweight evidence under `ev/`) to **`refs/heads/design-verdict/r11-options-flow-consolidation`**.
- **Priority**: low (pipelined design review ahead of predecessor config_flow merges).

## Scope & Required Checks (`dev/governance/roles/design-review.md` Steps 1–7)

1. **Setup**: work in a detached worktree at `1e98006662ec5ac48051aeb9899efa2f28e9bb51` (always `--no-tags`) and read the full `design.md` at `199df2d1f759d0ab312178d93c76f945e403b0f3:design.md`. Confirm `refs/heads/design/r11-options-flow-consolidation` has not moved under review (if moved, verdict is `blocked`).
2. **Check the owning seam against the tree (`1e98006662`)**: open `custom_components/heatpump_optimizer/config_flow.py`, `custom_components/heatpump_optimizer/settings_index.py`, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `custom_components/heatpump_optimizer/strings.json`, `translations/*.json`, `tests/card.mjs`, `tests/doc_claims.py`, `tests/entities.py`, and `tests/structure.py` (`tests/structure_budgets.json`). Verify every line range, page count (27 + incoming AI page = 28), `_OPTION_FIELDS` count (258), `const` import count (`const_modules_over_50`), `GOD_CLASS_LOC_LIMIT`, `MODULE_LOC_LIMIT`, and structure/archscore budgets claimed in `design.md`.
3. **Check owner UX requirements (`2026-12-14` directive)**:
   - Level-1 (`init`) MUST have at most **7** high-level categories (`<= 7`).
   - Level-2 and Level-3 sub-levels must have intuitive, logical groupings so users can find every option cleanly (including `Back` navigation behavior, `_save_or_menu` return targets, and incoming Round 11 pages/sections from `PR #4294`, `PR #4295`, `PR #4297`, `PR #4301`, `R11-AI-SETUP-ASSISTANT-P2/-P3`, and `PR #4304`).
   - Zero stored option keys or workflows omitted or broken.
4. **Check sibling designs & grader coupling**:
   - Inspect `design/r11-docs-truth-audit` (`d7e84e2e65`), `design/r11-ai-setup-assistant` (`c2f7dd7b69`), and active config_flow/card PRs so zero two designs claim the same seam or conflict.
   - Check `design-review.md` step 2 rule against relying on new grader behavior in the same PR (`tests/doc_claims.py:2406`, `tests/entities.py:733`, `tests/card.mjs`).
5. **Check cost & evidence plan**: verify `L` group churn/file count, verification commands, translation parity across all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`), and null controls.
6. **Push verdict**:
   - Line 1 of `VERDICT.md` MUST be exact:
     `Design review: approve 199df2d1f759d0ab312178d93c76f945e403b0f3`
     or `Design review: revise 199df2d1f759d0ab312178d93c76f945e403b0f3 <class>`
   - Route any non-blocking fixer observations in `"Notes for the fixer"` using `Carry: <group> (item <id>)` or `Carry: dismissed: <reason> (item <id>)` grammar.
   - Push orphan commit to `refs/heads/design-verdict/r11-options-flow-consolidation`.
