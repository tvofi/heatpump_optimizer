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
HPO_SEAT_KEY: role=fixer group=r12-seam-kernel-time-r4 model=pro
- Role/Topic: `fixer` / `r12-seam-kernel-time-r4`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-kernel-time-r4`, `refs/heads/handoff-body/r12-seam-kernel-time-r4`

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
HPO_SEAT_KEY: role=fixer group=r12-seam-kernel-time-r4 model=pro
- Role/Topic: `fixer` / `r12-seam-kernel-time-r4`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-seam-kernel-time-r4`, `refs/heads/handoff-body/r12-seam-kernel-time-r4`

---

# Task: Repair open PR #4808 (`R12-SEAM-kernel-time`)

Start from PR #4808 head `fc3039a74489a949119128438417e1194bdc3616` (`origin/fix/r12-seam-kernel-time`), merging current `origin/main` in (never force-push or drop commits).
Current state: `mergeStateStatus=BLOCKED`, failing checks: `gate, tests / fast (3.14, 1/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation, tests / mutation-autofix, tests / nightly-status` (note: `tests / nightly-status` is non-required).

## Repair directive
Merge current `origin/main` cleanly; inspect and fix failing required checks (`tests / mutation` — including unpinned `wood_fuel.py` sites if present — plus `tests / fast 1/4, 3/4, 4/4`). Verify with scoped `GATE_SCOPE=auto` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`.

## Group spec (from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`)
```json
{
  "group": "R12-SEAM-kernel-time",
  "size": "M",
  "severity": "medium",
  "lane": "CORE",
  "issues": [
    4497,
    4569,
    4703,
    4711,
    4712,
    4767
  ],
  "fixes": [],
  "files": [
    "custom_components/heatpump_optimizer/drift.py",
    "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/replay_doc.py"
  ],
  "architect_note": "drift owns every instant: zoned differences and shifts through its UTC helpers, persisted instants through stored_instant, naive-to-aware comparison through comparable_ts, and its parsers bound representable-but-huge input. 4569 (dhw_approach across DST) is merged into 4711: one root, the helpers bypassed. 5 issues (1 merged in), 6 finding ids, size M; class tags P1, P2, P7. Plan: ADR-R12-001 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. Revision 5: closes class roll-up(s) #4767 (R12-P7), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029).",
  "brief": "drift owns every instant: zoned differences and shifts through its UTC helpers, persisted instants through stored_instant, naive-to-aware comparison through comparable_ts, and its parsers bound representable-but-huge input. 4569 (dhw_approach across DST) is merged into 4711: one root, the helpers bypassed. 5 issues (1 merged in), 6 finding ids, size M; class tags P1, P2, P7. Plan: ADR-R12-001 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Revision 5: closes class roll-up(s) #4767 (R12-P7), every member being in this group. A class issue closes at this merge: the member groups have merged, and the class enumerator (tools/audit/classes/ratchet.py, landed by round 11's #4518) reads 0 at the merge SHA with its controls holding, or its count is held in class_ratchet.json with a cited reason. A class with no enumerator closes on the member fixes and a sweep cited in the body (ADR-R12-029)."
}
```

## Deliverable
Push the repaired branch to `refs/heads/handoff/r12-seam-kernel-time-r4` and the updated PR body (`BODY.md`, matching `.github/PULL_REQUEST_TEMPLATE.md` and answering every required red check in `## Red checks`) to `refs/heads/handoff-body/r12-seam-kernel-time-r4`. Run `python3 tools/audit/seat/ref_privacy.py` and `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing.
