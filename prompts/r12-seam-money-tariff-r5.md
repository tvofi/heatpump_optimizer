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
HPO_SEAT_KEY: role=fixer group=r12-seam-money-tariff-r5 model=pro
- Role/Topic: `fixer` / `r12-seam-money-tariff-r5`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-money-tariff-r5`, `refs/heads/handoff-body/r12-seam-money-tariff-r5`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-seam-money-tariff-r5 model=pro
- Role/Topic: `fixer` / `r12-seam-money-tariff-r5`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-money-tariff-r5`, `refs/heads/handoff-body/r12-seam-money-tariff-r5`

---

# Task: Repair open PR #4809 (`R12-SEAM-money-tariff`)

Start from PR #4809 head `8b2ac2127f1a441c00908070c3539cce4f75722e` (`origin/fix/r12-seam-money-tariff`), merging current `origin/main` in (never force-push or drop commits).
Current state: `mergeStateStatus=DIRTY`, failing checks: `gate, tests / fast (3.14, 1/4), tests / fast (3.14, 3/4), tests / mutation, tests / mutation-autofix, tests / nightly-status, tests / replay` (note: `tests / nightly-status` is non-required).

## Repair directive
Resolve `DIRTY` merge conflicts against current `origin/main` (union real content on both sides; do not discard either side); fix failing `tests / mutation`, `tests / fast 1/4 & 3/4`, and `tests / replay`. Verify with scoped `GATE_SCOPE=auto` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`.

## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-SEAM-money-tariff",
  "size": "L",
  "severity": "high",
  "lane": "CORE",
  "issues": [
    4653,
    4663,
    4659,
    4692,
    4665,
    4439,
    4725,
    4489,
    4502
  ],
  "fixes": [],
  "files": [
    "custom_components/heatpump_optimizer/coordinator.py",
    "dev/audit/harnesses/r12_capacity_envelope_roundtrip.py",
    "dev/audit/harnesses/r12_capacity_envelope_solve.py",
    "tests/closures.json",
    "tests/features.py",
    "tests/features_model.py",
    "tests/guard_pins.py",
    "tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.GUARD_OFF.554bca5a.json",
    "tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.GUARD_OFF.ca278eff.json",
    "tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CLAMP_DROP.b267b48b.json",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "docs/configuration.md",
    "tests/features_plan.py",
    "custom_components/heatpump_optimizer/price_model.py"
  ],
  "architect_note": "Prices and fees are priced where they are owned: the capacity cap at the COP of its own evidence, the k-th peak against what is already billed, one smooth top-k with one logistic kernel, rules-mode fee edges piecewise, grid-fee rate lines parsed per line, a price reply that covers no step at now refused, and external rows bounded by plausibility, not finiteness only. Prework: prework/r12/4653 and prework/r12/4439 (no STATUS line) are re-verified before use. 9 issues (0 merged in), 10 finding ids, size L; class tags I1, N-duplicated-rule, N-inverted-aggregate, N-no-expiry, N12-scope-mismatch, P1, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.",
  "brief": "Prices and fees are priced where they are owned: the capacity cap at the COP of its own evidence, the k-th peak against what is already billed, one smooth top-k with one logistic kernel, rules-mode fee edges piecewise, grid-fee rate lines parsed per line, a price reply that covers no step at now refused, and external rows bounded by plausibility, not finiteness only. Prework: prework/r12/4653 and prework/r12/4439 (no STATUS line) are re-verified before use. 9 issues (0 merged in), 10 finding ids, size L; class tags I1, N-duplicated-rule, N-inverted-aggregate, N-no-expiry, N12-scope-mismatch, P1, P2. Plan: designer owed (designer.md), design review before the fixer. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4653 (no STATUS line), prework/r12/4439 (no STATUS line); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta."
}
```

## Deliverable
Push the repaired branch to `refs/heads/handoff/r12-seam-money-tariff-r5` and the updated PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md` and answering every required red check in `## Red checks`) to `refs/heads/handoff-body/r12-seam-money-tariff-r5`. Run `python3 tools/audit/seat/ref_privacy.py` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing.
