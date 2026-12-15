## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r11-docs-truth-audit model=pro
- Role/Topic: `designer` / `r11-docs-truth-audit`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r11-docs-truth-audit`

---

You are the **Designer** for Round 11 group **`R11-DOCS-TRUTH-AUDIT`** (`L`, size `L`, Round 11 closure), running revision round 2 (`design-docs-truth-r2`).

Read these first in your detached worktree of `origin/main`:
1. `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/rules/finding-propagation.md`, `dev/governance/rules/writing-for-agents.md`, `dev/governance/rules/claim-files.md`.
2. Fetch and inspect:
   - Your Round 1 design: `refs/heads/design/r11-docs-truth-audit` (`d7e84e2e6513e84592845de23894e11ea040687f:design.md`)
   - Design-review Round 1 verdict: `refs/heads/design-verdict/r11-docs-truth-audit` (`ea871f3405:verdict.md`)
   - Predecessor consolidation design: `refs/heads/design/r11-options-flow-consolidation` (`199df2d1f759d0ab312178d93c76f945e403b0f3:design.md`)
   - Updated roster entry for `R11-DOCS-TRUTH-AUDIT` on `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json` (orchestrator expanded `files` with `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`, the 5 `blueprints/automation/*.yaml` files, `tests/closures.json`, `tests/entities.py`, and the consolidation-affected PNGs `docs/img/card/{advisor,setup}-{dark,light}.png` and `docs/img/setup/01..08*.png`).

## Required Revision Scope (`ea871f3405:verdict.md` Points 1–5 + Orchestrator Rulings)
Do **not** touch `@tvofi`-owned `tests/closure.py` or any file outside `R11-DOCS-TRUTH-AUDIT`'s updated `files` (except reading source modules to audit docs against live code):
1. **No `INERT` leakage in `tests/doc_claims.py`**: Keep `ROADMAP.md` and `INERT` `docs/img/` assets out of `tests/doc_claims.py`'s runtime file opens so `./tests/derive_closures.sh --single tests/doc_claims.py` updates `tests/closures.json` cleanly without requiring any `INERT_EXCEPT` change in `@tvofi`-owned `tests/closure.py`. Check `ROADMAP.md` and unlisted `docs/img/` assets via Slice D's `tools/audit/text_ledger.py` audit plus existing `INERT_EXCEPT` `docs/index.html`, `docs/img/card/pages.json`, and `mermaid_figures.json` arms.
2. **`.storage/` file count & `tests/entities.py:1655-1699`**: Orchestrator added `tests/entities.py` to `R11-DOCS-TRUTH-AUDIT.files`. Update both `README.md:400` (`len(store.DOMAINS)`, `21` at base / `22` after `R11-OWNER-SCENARIO-SAVINGS`) and `tests/entities.py:1655-1699` (NOT just `:733`!) to enforce `.storage/` count parity and both store key patterns: per-entry `heatpump_optimizer_<entry_id>_<domain>` and integration-wide `heatpump_optimizer_scenario_offer` (`PR #4298`).
3. **Targeted `.storage/` count matching (no global number-word rewrite)**: Replace global `\b(one|...|thirty|dozen)\b` preprocessing before `_PROSE_COUNT_SHAPES` (which falsely broke `docs/configuration.md:1635` `"Eight services need an administrator:"` and `prose_counts_census.py:73` span alignment) with a targeted `store_domains` pattern or numeric-digit requirement on `.storage/` file counts.
4. **Harness & pre-flight commands**: Pass `docs/index.html "$TMPDIR/site-out"/*.html` when calling `python3 dev/audit/harnesses/d6_page_anchors.py`; fix `diagnostics.py:405-424` `_VIEWS` perturbation target as a **`tuple` of `(name, fn)` pairs** (not a dict); start §6 pre-flight from `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py --surfaces` + direct source inspection, keeping `--inventory-check` gated behind §5/§6 scratch null controls.
5. **Alignment with `design/r11-options-flow-consolidation` (`199df2d1f7`) + `card_surface` anchoring**:
   - Note `tests/doc_claims.py:2406-2412` and `tests/entities.py:733-761` already transition to consolidated options tree in `R11-OPTIONS-FLOW-CONSOLIDATION` (direct `after` predecessor).
   - Orchestrator decision: `199df2d1f7`'s screenshot-refresh carry (`docs/img/card/{advisor,setup}-{dark,light}.png` and `docs/img/setup/*.png`) lands directly in `R11-DOCS-TRUTH-AUDIT` (§7 / §3.2) — no separate `CARRY_MEDIA` group needed.
   - Cite exact path `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and anchor `card_surface` (`§3.2 #2.6`) on `SERIES_DEFS` (12 keys at `:4911`), `HeatpumpOptimizerCardEditor._schema()` (`:19420`), `EDITOR_CURRENCIES` (`:19397`), `tab(...)` (`:14242-14246`), `DEFAULTS` (`:4869`), and `localStorage` keys (never `series\.\w+`).

## Output & Verification
- Only edit `design.md` (this is a design seat — zero production code edits!).
- Verify every cited line range, path, and command against `origin/main` (and predecessor branches where cited) before committing.
- Update `refs/heads/design/r11-docs-truth-audit` with the revised `design.md` (fast-forward on `d7e84e2e6513e84592845de23894e11ea040687f`) and push via `git push origin <sha>:refs/heads/design/r11-docs-truth-audit`.
- Ensure your final cloud status payload includes the pushed commit SHA and summary of how all 5 revise points were resolved.
