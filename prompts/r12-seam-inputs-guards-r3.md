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
HPO_SEAT_KEY: role=fixer group=r12-seam-inputs-guards-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-inputs-guards-r3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-inputs-guards-r3`, `refs/heads/handoff-body/r12-seam-inputs-guards-r3`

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
HPO_SEAT_KEY: role=fixer group=r12-seam-inputs-guards-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-inputs-guards-r3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-inputs-guards-r3`, `refs/heads/handoff-body/r12-seam-inputs-guards-r3`

---

# Task: Repair open PR #4811 (`R12-SEAM-inputs-guards`)

Start from PR #4811 head `f8b15f2ae0b4a89aa36feb42c76ce536f7fbaedb` (`origin/fix/r12-seam-inputs-guards`), merging current `origin/main` in (never force-push or drop commits).
Current state: `mergeStateStatus=DIRTY`, failing checks: `gate, pr-contract / pr-contract, tests / fast (3.14, 1/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation, tests / mutation-autofix, tests / nightly-status` (note: `tests / nightly-status` is non-required).

## Repair directive
Resolve `DIRTY` merge conflicts against current `origin/main` (union real content on both sides); fix failing `pr-contract / pr-contract`, `tests / mutation`, and `tests / fast 1/4, 3/4, 4/4`. Verify with scoped `GATE_SCOPE=auto` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`.

## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-SEAM-inputs-guards",
  "size": "M",
  "severity": "medium",
  "lane": "CORE",
  "issues": [
    4501,
    4723,
    4720,
    4691,
    4503
  ],
  "fixes": [],
  "files": [
    "custom_components/heatpump_optimizer/inputs.py",
    "tests/features_inputs.py",
    "tests/features.py",
    "custom_components/heatpump_optimizer/wood_fuel.py"
  ],
  "architect_note": "InputReader's finiteness guard runs after unit conversion, read_state publishes None for an absent mode entity, a step-0 set-point entity cannot divide by zero, read/read_state share one recorded-begin block, and the what-if wood override parsers refuse non-finite numbers. 5 issues (0 merged in), 5 finding ids, size M; class tags I1, N-duplicated-rule, P1. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.",
  "brief": "InputReader's finiteness guard runs after unit conversion, read_state publishes None for an absent mode entity, a step-0 set-point entity cannot divide by zero, read/read_state share one recorded-begin block, and the what-if wood override parsers refuse non-finite numbers. 5 issues (0 merged in), 5 finding ids, size M; class tags I1, N-duplicated-rule, P1. Plan: ADR-R12-002 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut."
}
```

## Deliverable
Push the repaired branch to `refs/heads/handoff/r12-seam-inputs-guards-r3` and the updated PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md` and answering every required red check in `## Red checks`) to `refs/heads/handoff-body/r12-seam-inputs-guards-r3`. Run `python3 tools/audit/seat/ref_privacy.py` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing.
