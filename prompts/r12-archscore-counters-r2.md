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
HPO_SEAT_KEY: role=fixer group=r12-archscore-counters-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-archscore-counters-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-archscore-counters-r2`, `refs/heads/handoff-body/r12-archscore-counters-r2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-archscore-counters-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-archscore-counters-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-archscore-counters-r2`, `refs/heads/handoff-body/r12-archscore-counters-r2`

---

# `R12-ARCHSCORE-COUNTERS` R2 (Single `field_coverage` Refusal Repair)

On exact handoff commit `97dfe76cd757375cee93969f4dfa55a122489d7c` (`origin/handoff/r12-archscore-counters`), `prepr.sh` passed 34 of 35 checks and refused ONLY on `field coverage`:

```
REFUSE   field coverage         [683s]  REFUSED census archscore unread_private_globals: already refused on archscore.unread_private_globals unplanted, so nothing is measured;FIELD COVERAGE REFUSED: a BLIND field, a DEAD entry or a REFUSED run above
```

## Steps
1. Fetch target refs (`--no-tags`):
   `git fetch origin --no-tags refs/heads/handoff/r12-archscore-counters refs/heads/handoff-body/r12-archscore-counters`
2. Check out a clean branch at exact commit `97dfe76cd757375cee93969f4dfa55a122489d7c` and extract `BODY.md` from `3be6c313d10d7a01e6b791512a771f813e438dde:BODY.md` to a private scratch path outside the repo.
3. Diagnose why `field_coverage.mjs` refuses `archscore.unread_private_globals` unplanted (inspect the registered entry/plant/fixture in `field_coverage.mjs` and the `unread_private_globals` counter in `archscore`). Remember CI grades with base's copy where applicable (`#2366`), so fix the underlying cause cleanly without loosening any gate or budget.
4. Verify `field_coverage.mjs` passes with `0` refused/blind/dead and re-run `--self-test` + mutation proof on any changed lines.
5. Commit cleanly on top of `97dfe76cd757375cee93969f4dfa55a122489d7c` and refresh `## Head` / `## Figures` / `## Mutation proof` in `BODY.md`.
6. Run synchronously: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`, verify `rc=0` and `refs/prepr-receipts/<new_sha>*` exists on `origin` (push the exact matched receipt ref if only local).
7. Push code to `refs/heads/handoff/r12-archscore-counters-r2` and `BODY.md` to `refs/heads/handoff-body/r12-archscore-counters-r2`.
