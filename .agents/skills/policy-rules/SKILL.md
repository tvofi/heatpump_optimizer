---
name: policy-rules
description: Canonical governance rule index from dev/governance/rules/; read the matching rule before acting on covered paths.
---

# Canonical Policy Rules (`dev/governance/rules/`)

Antigravity loads this index lazily on demand (never always-on) so prompt prefixes stay cache-stable.
Read the linked canonical rule file before acting on paths matching its `paths:` globs.

| Rule | Description | Paths |
|---|---|---|
| [`brief-citations.md`](../../../dev/governance/rules/brief-citations.md) | Wave-brief citations must be linter-resolvable; do not leave them only in plan markdown | `.claude/workflows/*.json`, `dev/programme/plan*.md`, `dev/programme/HANDOVER.md`, `dev/governance/**` |
| [`ci-autofix.md`](../../../dev/governance/rules/ci-autofix.md) | CI autofixes UNDER-SCOPED and INERT READS closures, inherited claims and killed mutants — do not duplicate | `tests/closures.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/mutation_budgets.json`, `tests/mutation_ledger/**`, `.github/workflows/**` |
| [`claim-files.md`](../../../dev/governance/rules/claim-files.md) | Claim-file conflicts are prevented by the claimnotes merge driver, not repaired after the fact | `tests/golden/**` |
| [`comment-readback.md`](../../../dev/governance/rules/comment-readback.md) | Post a comment with the poster that reads it back, and never end a post without a read-back | `tools/pr/gh_comment.py`, `.claude/workflows/web-fragments.md`, `.claude/skills/steward/SKILL.md`, `.github/PULL_REQUEST_TEMPLATE.md` |
| [`defect-root-cause.md`](../../../dev/governance/rules/defect-root-cause.md) | A defect that escapes to production, or that CI catches slowly, requires a root-cause countermeasure as well as a fix | `tools/audit/briefs/**`, `dev/governance/**`, `.github/workflows/**`, `tests/**` |
| [`delivery-status-tracking.md`](../../../dev/governance/rules/delivery-status-tracking.md) | Keep programme Delivery-status and #3394 current after each merge | `dev/programme/plan*.md`, `.claude/workflows/*-groups.json`, `dev/programme/HANDOVER.md`, `dev/programme/delivery/**` |
| [`finding-propagation.md`](../../../dev/governance/rules/finding-propagation.md) | A finding that changes how a later stage must work goes into that stage's own brief by the producing PR's merge | `dev/governance/**`, `.claude/workflows/*.json`, `dev/programme/rosters/*.json`, `dev/programme/carries/*.json` |
| [`gate-scoping.md`](../../../dev/governance/rules/gate-scoping.md) | The scoped gate, the gate lease, and closures off Linux | `tests/**`, `custom_components/**` |
| [`ratchet-budgets.md`](../../../dev/governance/rules/ratchet-budgets.md) | A one-sided cap may only be re-recorded down for prose that was deleted, never for prose that moved | `dev/governance/config/*_budgets.json`, `.claude/rules/**`, `CLAUDE.md`, `AGENTS.md`, `tools/audit/README.md`, `dev/audit/README.md` |
| [`writing-for-agents.md`](../../../dev/governance/rules/writing-for-agents.md) | What a sentence in the development record must carry to stay; README and user-facing docs are outside it | `dev/programme/HANDOVER.md`, `dev/programme/plan*.md`, `dev/governance/**`, `.claude/workflows/*-groups.json`, `.github/PULL_REQUEST_TEMPLATE.md` |
