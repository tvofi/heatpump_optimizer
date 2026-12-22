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
HPO_SEAT_KEY: role=fixer group=r12-gov-merge-integrity model=pro
- Role/Topic: `fixer` / `r12-gov-merge-integrity`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-gov-merge-integrity`, `refs/heads/handoff-body/r12-gov-merge-integrity`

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
HPO_SEAT_KEY: role=fixer group=r12-gov-merge-integrity model=pro
- Role/Topic: `fixer` / `r12-gov-merge-integrity`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-gov-merge-integrity`, `refs/heads/handoff-body/r12-gov-merge-integrity`

---

# Task: Implement Round 12 group `R12-GOV-merge-integrity`

Start from current `origin/main`.
Follow `CLAUDE.md` and `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- **Parallel hygiene**: another open PR (`#4809`) may touch `tests/closures.json`; only update entries your own diff introduces and never prune unrelated entries.

## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-GOV-merge-integrity",
  "size": "M",
  "severity": "critical",
  "lane": "IN",
  "issues": [
    4645,
    4596,
    4597,
    4646,
    4612,
    4595,
    4546
  ],
  "fixes": [],
  "files": [
    "tools/audit/seat/agy_cloud_admin_merge.py",
    "tools/audit/seat/merge_pr.sh",
    "tools/pr/app_approve.sh",
    "tools/audit/seat/instruments/agy_cloud_admin_merge.py.md",
    "dev/governance/roles/orchestrator.md",
    "dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md",
    "dev/audit/harnesses/r12_4596_admin_merge_verdict.py",
    "tests/closures.json",
    "tools/audit/seat/proof_watch.py",
    "tools/policy/budget_raise_gate.py",
    "dev/governance/roles/COMMON.md",
    "tools/policy/counts.mjs",
    "tools/policy/fixtures/required-contexts.js",
    ".github/CODEOWNERS",
    "dev/programme/HANDOVER.md",
    "dev/audit/rounds/round6/D11/fix/codeowners_gap.py",
    "tools/policy/field_coverage.mjs",
    "tools/audit/seat/merge_train.py",
    "tools/audit/seat/orchestrator_tick.py"
  ],
  "architect_note": "No path lands a pull request on main without a green gate and an approving review at its head: the ruleset-toggle admin merge (4645, critical) refuses red-gate and unreviewed heads, a non-author verdict at head is provable, a window merge carries a postable approval, mandate_state refuses a grant whose body says an agent posted it, the live rulesets have an in-tree drift check, CODEOWNERS covers COMMON.md and the six ratchet graders, and the approval gates' head binding gets a stated diff-carry rule. Prework: prework/r12/4645, 4596, 4595 READY are the start, 4645 first. CODEOWNERS and the gates are policy: merges on the owner's approving review. 7 issues (0 merged in), 12 finding ids, size M; class tags I3, N-approval-rebuy. Plan: ADR-R12-015 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number.",
  "brief": "No path lands a pull request on main without a green gate and an approving review at its head: the ruleset-toggle admin merge (4645, critical) refuses red-gate and unreviewed heads, a non-author verdict at head is provable, a window merge carries a postable approval, mandate_state refuses a grant whose body says an agent posted it, the live rulesets have an in-tree drift check, CODEOWNERS covers COMMON.md and the six ratchet graders, and the approval gates' head binding gets a stated diff-carry rule. Prework: prework/r12/4645, 4596, 4595 READY are the start, 4645 first. CODEOWNERS and the gates are policy: merges on the owner's approving review. 7 issues (0 merged in), 12 finding ids, size M; class tags I3, N-approval-rebuy. Plan: ADR-R12-015 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4645 (READY), prework/r12/4596 (READY), prework/r12/4595 (READY); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta."
}
```

## Deliverable
Push the commit(s) to `refs/heads/handoff/r12-gov-merge-integrity` and the PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-gov-merge-integrity` via `tools/audit/seat/body_push.sh`. If this group touches `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json`, note it clearly in `BODY.md` (policy/codeowner/mandate review applies). Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing (and note any `prepr` check output verbatim).
