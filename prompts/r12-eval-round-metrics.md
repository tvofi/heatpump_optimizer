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
HPO_SEAT_KEY: role=fixer group=r12-eval-round-metrics model=pro
- Role/Topic: `fixer` / `r12-eval-round-metrics`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-eval-round-metrics`, `refs/heads/handoff-body/r12-eval-round-metrics`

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
HPO_SEAT_KEY: role=fixer group=r12-eval-round-metrics model=pro
- Role/Topic: `fixer` / `r12-eval-round-metrics`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-eval-round-metrics`, `refs/heads/handoff-body/r12-eval-round-metrics`

---

# Task: Implement Round 12 group `R12-EVAL-ROUND-METRICS`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-EVAL-ROUND-METRICS",
  "size": "M",
  "severity": "medium",
  "lane": "IN",
  "issues": [],
  "fixes": [],
  "files": [
    "tools/audit/seat/round_metrics.py"
  ],
  "architect_note": "Card E12-ROUND-METRICS: round_baselines passes a POSIX pattern so the read is host-independent, and produce resumes until every concluded main push run and every CI run of the window has its job listing (product_green, restore, runner_s, loop_ledger gate reds read whole). Hot-file order with R12-EVAL-COVERAGE-READ on round_metrics.py. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape.",
  "brief": "Card E12-ROUND-METRICS: round_baselines passes a POSIX pattern so the read is host-independent, and produce resumes until every concluded main push run and every CI run of the window has its job listing (product_green, restore, runner_s, loop_ledger gate reds read whole). Hot-file order with R12-EVAL-COVERAGE-READ on round_metrics.py. Source: dev/audit/yardstick/round12/EVALUATION.json on handoff/r12-evaluation (15632f0f71). Plan: ADR-R12-025 is its approved shape."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-eval-round-metrics` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-eval-round-metrics` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
