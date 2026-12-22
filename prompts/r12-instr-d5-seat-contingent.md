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
HPO_SEAT_KEY: role=fixer group=r12-instr-d5-seat-contingent model=pro
- Role/Topic: `fixer` / `r12-instr-d5-seat-contingent`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-d5-seat-contingent`, `refs/heads/handoff-body/r12-instr-d5-seat-contingent`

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
HPO_SEAT_KEY: role=fixer group=r12-instr-d5-seat-contingent model=pro
- Role/Topic: `fixer` / `r12-instr-d5-seat-contingent`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-d5-seat-contingent`, `refs/heads/handoff-body/r12-instr-d5-seat-contingent`

---

# Task: Implement Round 12 group `R12-INSTR-D5-SEAT-CONTINGENT`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-INSTR-D5-SEAT-CONTINGENT",
  "size": "S",
  "severity": "medium",
  "lane": "IN",
  "issues": [],
  "fixes": [],
  "files": [
    ".claude/workflows/audit-find.js",
    "dev/audit/config/scopes.json"
  ],
  "architect_note": "Contingent (owner ruling R12-PREP-C5, 2026-12-20): runs only if a D5 seat reads above ledger.max_units 4500 at the <BASE> candidate (`python3 -I tools/audit/check_scopes.py --repo . --ref <candidate> --round 12` and finder-cut glob_units.py). Then it adds a seat (audit-find.js BOXES) or splits tests/features.py on the file axis (D5-s7 read 4456 units at the dry run, D5-s9 4460), and lands before <BASE>. If no seat is over, the group closes as not needed with the reading. Plan: ADR-R12-027 is its approved shape.",
  "brief": "Contingent (owner ruling R12-PREP-C5, 2026-12-20): runs only if a D5 seat reads above ledger.max_units 4500 at the <BASE> candidate (`python3 -I tools/audit/check_scopes.py --repo . --ref <candidate> --round 12` and finder-cut glob_units.py). Then it adds a seat (audit-find.js BOXES) or splits tests/features.py on the file axis (D5-s7 read 4456 units at the dry run, D5-s9 4460), and lands before <BASE>. If no seat is over, the group closes as not needed with the reading. Plan: ADR-R12-027 is its approved shape."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-instr-d5-seat-contingent` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-instr-d5-seat-contingent` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
