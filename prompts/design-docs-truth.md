# Designer Assignment (`R11-DOCS-TRUTH-AUDIT`, `size: L`)

Role contract: Read `dev/governance/roles/designer.md` and `CLAUDE.md` before starting.
- **Design ONLY**: produce an architect note committed on `refs/heads/design/r11-docs-truth-audit`. Do **NOT** edit production or documentation files directly, open a pull request, or push to `main`.
- Read `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json` entry for `R11-DOCS-TRUTH-AUDIT` (`after` dependencies include `R11-OPTIONS-FLOW-CONSOLIDATION`, `R11-DOCS-SCREENSHOTS`, `-CARD`, etc.).

## Owner Requirements
Design a high-precision, low-noise execution plan for a **small set of capable (`pro`) audit agents** + fixer to run a full **truthing read-through of `README.md` and `docs/`** against the live implementation in `custom_components/heatpump_optimizer/` after the Round 11 feature & options-flow consolidation changes land:
1. **100% Claim Truthfulness**:
   - Define the verification checklist and evidence standard so every behavioural claim, default value, formula/unit description, entity ID/name, service parameter, UI/options-flow menu path, screenshot caption, and architectural summary in `README.md` and every file under `docs/` is verified directly against live code (`__init__.py`, `config_flow.py`, `services.yaml`, `strings.json`, `sensor.py`, `climate.py`, `optimizer.py`, `www/heatpump-optimizer-card.js`, etc.).
   - Explicitly inspect how `tests/doc_claims.py` interacts and what gaps `doc_claims.py` does NOT catch mechanically.
2. **Zero Omissions Coverage Matrix**:
   - Specify a deterministic inventory script / cross-reference check comparing every user-facing feature, integration option/step (`config_flow.py` + `strings.json`), entity platform/entity key, service (`services.yaml`), diagnostic bundle field, and card configuration option against `README.md` and `docs/`.
   - Ensure no function, mode, or configuration option is left undocumented or pointing at pre-consolidation menu names.
3. **Partitioning Across a Small Set of Capable Agents**:
   - Partition the read-through cleanly into ~2–4 disjoint, non-overlapping audit slices (e.g., Core Docs & Options Flow UX, Physics/Optimizer/Solver/Hybrid & Modes, Entities/Services/Diagnostics/Card, Setup & Installs/Screenshots) plus 1 consolidating fixer/verifier seam, with exact output schema (file:line claim -> code/test proof -> pass/drift/omission fix) so there is zero duplicate work and clean handoff into fixing.
- Commit the design document (`DESIGN.md` or `design.md`) cleanly to `refs/heads/design/r11-docs-truth-audit` and report the exact commit SHA and summary in `status/design-docs-truth.json`.
