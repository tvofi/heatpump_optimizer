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
HPO_SEAT_KEY: role=fixer group=r12-archscore-counters model=pro
- Role/Topic: `fixer` / `r12-archscore-counters`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-archscore-counters`, `refs/heads/handoff-body/r12-archscore-counters`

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
HPO_SEAT_KEY: role=fixer group=r12-archscore-counters model=pro
- Role/Topic: `fixer` / `r12-archscore-counters`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-archscore-counters`, `refs/heads/handoff-body/r12-archscore-counters`

---

# Task: Implement Round 12 group `R12-ARCHSCORE-COUNTERS`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-ARCHSCORE-COUNTERS",
  "size": "M",
  "severity": "medium",
  "lane": "IN",
  "issues": [
    4675,
    4678,
    4679,
    4680,
    4681,
    4682
  ],
  "fixes": [],
  "files": [
    "tests/structure.py",
    "tests/entities.py"
  ],
  "architect_note": "The six archscore counter blind spots (unread_private_globals, hub_solve_writes, untyped_payload_keys, family_splits, unused_boundary_imports, card_dead_definitions) are fixed at round 12's start (owner ruling on card C1, 2026-12-20). Weights and calibration are untouched. The round's end-to-end dS is read with the scorer taken from <BASE>; the corrected scorer's reading of the same pair is recorded beside it (ADR-R12-021). Each counter carries a planted spelling that reads 0 before and 1 after, and a seen spelling whose count does not move. 6 issues (0 merged in), 14 finding ids, size M; class tags N-structure-blind. Plan: ADR-R12-021 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.",
  "brief": "The six archscore counter blind spots (unread_private_globals, hub_solve_writes, untyped_payload_keys, family_splits, unused_boundary_imports, card_dead_definitions) are fixed at round 12's start (owner ruling on card C1, 2026-12-20). Weights and calibration are untouched. The round's end-to-end dS is read with the scorer taken from <BASE>; the corrected scorer's reading of the same pair is recorded beside it (ADR-R12-021). Each counter carries a planted spelling that reads 0 before and 1 after, and a seen spelling whose count does not move. 6 issues (0 merged in), 14 finding ids, size M; class tags N-structure-blind. Plan: ADR-R12-021 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-archscore-counters` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-archscore-counters` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
