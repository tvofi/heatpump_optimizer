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
HPO_SEAT_KEY: role=fixer group=r12-gov-identity-exemption model=pro
- Role/Topic: `fixer` / `r12-gov-identity-exemption`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-gov-identity-exemption`, `refs/heads/handoff-body/r12-gov-identity-exemption`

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
HPO_SEAT_KEY: role=fixer group=r12-gov-identity-exemption model=pro
- Role/Topic: `fixer` / `r12-gov-identity-exemption`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-gov-identity-exemption`, `refs/heads/handoff-body/r12-gov-identity-exemption`

---

# Task: Implement Round 12 group `R12-GOV-identity-exemption`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-GOV-identity-exemption",
  "size": "S",
  "severity": "low",
  "lane": "C",
  "issues": [
    4609
  ],
  "fixes": [],
  "files": [
    "tools/release/stamp.py",
    "dev/governance/decisions/0011-app-authored-identity.md",
    "tools/ci/fixtures/ruleset/ruleset_23698884.js"
  ],
  "architect_note": "CLAUDE.md Identity records an exemption naming the two commit classes that reach main without a pull request: the stamp push over the deploy key and the record pushes (owner ruling on card C2, option a, 2026-12-20). The Scorecard reading stays as measured; the exemption names each class, and a planted direct push by any other identity still counts. Policy: approved by the orchestrator under mandate 7761231887 once its reviewer returns merge (relayed ruling, ADR-R12-023). 1 issues (0 merged in), 1 finding ids, size S; class tags I3. Plan: ADR-R12-023 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.",
  "brief": "CLAUDE.md Identity records an exemption naming the two commit classes that reach main without a pull request: the stamp push over the deploy key and the record pushes (owner ruling on card C2, option a, 2026-12-20). The Scorecard reading stays as measured; the exemption names each class, and a planted direct push by any other identity still counts. Policy: approved by the orchestrator under mandate 7761231887 once its reviewer returns merge (relayed ruling, ADR-R12-023). 1 issues (0 merged in), 1 finding ids, size S; class tags I3. Plan: ADR-R12-023 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-gov-identity-exemption` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-gov-identity-exemption` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
