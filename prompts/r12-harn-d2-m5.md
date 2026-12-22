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
HPO_SEAT_KEY: role=fixer group=r12-harn-d2-m5 model=pro
- Role/Topic: `fixer` / `r12-harn-d2-m5`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-harn-d2-m5`, `refs/heads/handoff-body/r12-harn-d2-m5`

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
HPO_SEAT_KEY: role=fixer group=r12-harn-d2-m5 model=pro
- Role/Topic: `fixer` / `r12-harn-d2-m5`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-harn-d2-m5`, `refs/heads/handoff-body/r12-harn-d2-m5`

---

# Task: Implement Round 12 group `R12-HARN-D2-M5`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-HARN-D2-M5",
  "size": "M",
  "severity": "medium",
  "lane": "D3",
  "issues": [],
  "fixes": [],
  "files": [
    "tools/audit/enumerate.py",
    "dev/audit/harnesses/r12_d2_m5_booking.py"
  ],
  "architect_note": "D2.M5's harness: a live coordinator per layout and an emitter config mapping (floor or radiators) for the booked-against-metered check of _accumulate_energy; round 11's D2-s3 reached 19 of 29 M5 cells and left the 10 layout x emitter cells unreached ('needs a live coordinator per layout and an emitter config mapping ... no harness written'). gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).",
  "brief": "D2.M5's harness: a live coordinator per layout and an emitter config mapping (floor or radiators) for the booked-against-metered check of _accumulate_energy; round 11's D2-s3 reached 19 of 29 M5 cells and left the 10 layout x emitter cells unreached ('needs a live coordinator per layout and an emitter config mapping ... no harness written'). gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator)."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-harn-d2-m5` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-harn-d2-m5` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
