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
HPO_SEAT_KEY: role=fixer group=r12-triage-friction model=pro
- Role/Topic: `fixer` / `r12-triage-friction`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-triage-friction`, `refs/heads/handoff-body/r12-triage-friction`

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
HPO_SEAT_KEY: role=fixer group=r12-triage-friction model=pro
- Role/Topic: `fixer` / `r12-triage-friction`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-triage-friction`, `refs/heads/handoff-body/r12-triage-friction`

---

# Task: Implement Round 12 group `R12-TRIAGE-FRICTION`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-TRIAGE-FRICTION",
  "size": "S",
  "severity": "medium",
  "lane": "IN",
  "issues": [
    3313,
    3314,
    3369,
    3637,
    3656,
    3706,
    3922,
    3961
  ],
  "fixes": [],
  "files": [],
  "architect_note": "Revision 5. The governance-cron friction issues #3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961, handed by R11-POSTCLOSE-HANDOFF (round-end triage file entry P827): at round 12's round-end triage each key is measured against the repair of pull request 4081 and closed with the figure, or its countermeasure is built in this group (root-cause.md). Routing out of round 12 is not an outcome (owner ruling 2026-12-20, no round-13 deferral). Dispatch rule: the orchestrator dispatches this group at round 12's round-end triage (proposal-triage.md), which the hand-off names as the place each key is measured; it has no roster prerequisite, so it carries no after edge (revision 5, plan review).",
  "brief": "Revision 5. The governance-cron friction issues #3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961, handed by R11-POSTCLOSE-HANDOFF (round-end triage file entry P827): at round 12's round-end triage each key is measured against the repair of pull request 4081 and closed with the figure, or its countermeasure is built in this group (root-cause.md). Routing out of round 12 is not an outcome (owner ruling 2026-12-20, no round-13 deferral). Dispatch rule: the orchestrator dispatches this group at round 12's round-end triage (proposal-triage.md), which the hand-off names as the place each key is measured; it has no roster prerequisite, so it carries no after edge (revision 5, plan review)."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-triage-friction` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-triage-friction` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
