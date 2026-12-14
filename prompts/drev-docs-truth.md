## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract (`dev/governance/roles/design-review.md`) strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`, or `bus.sh`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render design-review --out /tmp/role-pack-drev-docs-truth.md` (when applicable to your role) before judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=design-review group=r11-docs-truth-audit model=pro
- Role/Topic: `design-review` / `r11-docs-truth-audit`
- Repository: `tvofi/heatpump_optimizer`
- Target design ref & SHA: `refs/heads/design/r11-docs-truth-audit` @ `d7e84e2e6513e84592845de23894e11ea040687f`
- Expected return ref: `refs/heads/design-verdict/r11-docs-truth-audit`

---

You are `hpo-design-reviewer` (`dev/governance/roles/design-review.md`) reviewing the pipelined L-group design note for **`R11-DOCS-TRUTH-AUDIT`** (`refs/heads/design/r11-docs-truth-audit` at `d7e84e2e6513e84592845de23894e11ea040687f`, base `1e98006662ec5ac48051aeb9899efa2f28e9bb51`).

- **Return ref**: push your orphan commit (containing `VERDICT.md` and any lightweight evidence under `ev/`) to **`refs/heads/design-verdict/r11-docs-truth-audit`**.
- **Priority**: low (pipelined design review ahead of dependency completion).

## Scope & Required Checks (`dev/governance/roles/design-review.md` Steps 1–7)

1. **Setup**: work in a detached worktree at `1e98006662ec5ac48051aeb9899efa2f28e9bb51` (always `--no-tags`) and read the full `design.md` at `d7e84e2e6513e84592845de23894e11ea040687f:design.md`. Confirm `refs/heads/design/r11-docs-truth-audit` has not moved under review (if it moved, Verdict is `blocked`).
2. **Check the owning seam against the tree (`1e98006662`)**: open the modules, registries, tests, and config files `design.md` names (`README.md`, `docs/*`, `blueprints/automation/*.yaml`, `custom_components/heatpump_optimizer/store.py`, `tests/doc_claims.py`, `tests/entities.py`, `tools/audit/prose_counts_census.py`, `tools/audit/text_ledger.py`, `dev/audit/config/supported_installs.json`, `dev/audit/config/scopes.json`, etc.). Verify all cited counts, line numbers, symbols, and identified blind spots (e.g., `"thirteen"` vs `21` `store.DOMAINS`, hardcoded `("init", "advanced")` option steps).
3. **Check zero-omissions & product scope (`user` directive + `D5.md`/`D6.md`)**:
   - Confirm the owner's requirements are fully satisfied:
     - Small set of capable (`pro`) agents doing a truthing read-through of the documentation against settled production code/options/features/cards/services/entities/blueprints;
     - Every claim in docs is true (no stale counts, removed options, wrong defaults, or speculative behavior);
     - **Zero omissions**: no function, option, entity, service, repair, event, card option/view, setup step, or blueprint is omitted.
   - Check whether any mechanical grader gaps (`tests/doc_claims.py`, `tests/entities.py`, `prose_counts_census.py`) violate `design-review.md` step 2 (*"A design that relies on a grader's new behaviour inside the pull request that changes that grader is `revise` (`architecture-unsound`)"* — verify if the grader update is separated cleanly or noted as independent verification, or flag `revise` if violated!).
4. **Check sibling sites & sibling designs in flight**:
   - Check open sibling `design/*` refs (`design/r11-options-flow-consolidation` if present, `design/r11-seam-docs`, `design/r11-docs-supported-installs`, `design/r11-ai-setup-assistant`, `design/r11-owner-scenario-savings`, `design/r11-outside-solar-forecast-sensor`, `design/r11-outside-wood-masonry-heater`, `design/r11-zero-power-builds-t3`, plus `handoff/r11-docs-screenshots` PR #4304) and confirm zero conflicting seam ownership and proper ordering behind `R11-OPTIONS-FLOW-CONSOLIDATION` and predecessor PRs.
5. **Check the evidence plan & cost/size**:
   - Verify named verification commands (`tests/doc_claims.py`, `tests/entities.py`, `tools/audit/text_ledger.py`, `tools/policy/brief_lint.mjs`, `tests/structure.py`), null controls, file churn vs `L` group budget, and whether split/follow-up sequencing is sound.
6. **Push verdict**:
   - Line 1 of `VERDICT.md` MUST be exact:
     `Design review: approve d7e84e2e6513e84592845de23894e11ea040687f`
     or `Design review: revise d7e84e2e6513e84592845de23894e11ea040687f <class>`
   - Route any non-blocking fixer hints in `"Notes for the fixer"` using `Carry: <group> (item <id>)` or `Carry: dismissed: <reason> (item <id>)` grammar where applicable (`carry_audit.py`).
   - Push orphan commit to `refs/heads/design-verdict/r11-docs-truth-audit` (NEVER push edits to `main` or `design/*`).
