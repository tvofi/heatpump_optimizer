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
HPO_SEAT_KEY: role=fixer group=r12-0018-trim-definitions model=pro
- Role/Topic: `fixer` / `r12-0018-trim-definitions`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-0018-trim-definitions`, `refs/heads/handoff-body/r12-0018-trim-definitions`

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
HPO_SEAT_KEY: role=fixer group=r12-0018-trim-definitions model=pro
- Role/Topic: `fixer` / `r12-0018-trim-definitions`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-0018-trim-definitions`, `refs/heads/handoff-body/r12-0018-trim-definitions`

---

# Task: Implement Round 12 group `R12-0018-TRIM-DEFINITIONS`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-0018-TRIM-DEFINITIONS",
  "size": "M",
  "severity": "medium",
  "lane": "C",
  "issues": [],
  "fixes": [],
  "files": [
    "dev/governance/decisions/0018-objective-function.md",
    "dev/audit/rounds/round11/evaluation/escapes.py"
  ],
  "architect_note": "Cards E12-TRIM-INTAKE-ATTRIBUTION (the 365 intake findings count as round-12 finds) and E12-TRIM-COVERAGE option (b) (a cell outside W counts as examined when the intake sweep at 20d2f3a9 examined it and neither it nor any file its closure reads has changed since). Two 0018 paragraphs (escapes, coverage), the escapes ledger's new column, and a null control per credited dimension where one can be built (a cell changed since 20d2f3a9 is not credited; a dimension the sweep did not run is not credited). gates_finders false: both cards carry gates_finders false in the evaluation, so check_scopes.py --round 12 prints them PARALLEL and does not require them merged at <BASE>. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-024 is its approved shape.",
  "brief": "Cards E12-TRIM-INTAKE-ATTRIBUTION (the 365 intake findings count as round-12 finds) and E12-TRIM-COVERAGE option (b) (a cell outside W counts as examined when the intake sweep at 20d2f3a9 examined it and neither it nor any file its closure reads has changed since). Two 0018 paragraphs (escapes, coverage), the escapes ledger's new column, and a null control per credited dimension where one can be built (a cell changed since 20d2f3a9 is not credited; a dimension the sweep did not run is not credited). gates_finders false: both cards carry gates_finders false in the evaluation, so check_scopes.py --round 12 prints them PARALLEL and does not require them merged at <BASE>. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-024 is its approved shape."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-0018-trim-definitions` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-0018-trim-definitions` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
