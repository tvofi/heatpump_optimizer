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
HPO_SEAT_KEY: role=fixer group=r12-owner-combi-layered-ready model=pro
- Role/Topic: `fixer` / `r12-owner-combi-layered-ready`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-combi-layered-ready`, `refs/heads/handoff-body/r12-owner-combi-layered-ready`

---

Audit and prepare `R12-OWNER-COMBI-LAYERED-P0` and `R12-OWNER-COMBI-LAYERED` for immediate PR opening once `#4952` (`D2 v11.3.3`) merges.
Tasks:
1. Inspect `git ls-remote origin '*combi-layered*'` (handoffs, r2, probe reviews, and `ciproxy` results).
2. Identify the latest clean head(s) for `COMBI-LAYERED-P0` and `COMBI-LAYERED`, check `git merge-tree` against `origin/main` (`5058e9d1086f`) AND against `refs/heads/handoff/r12-d2-combi-v1133-r2` (`41d8c4ab79`), and check unpinned mutation site count (`<=60` cap per PR).
3. If there are remaining mechanical/test/review blockers on the latest head, fix them cleanly; verify `structure.py`, `archscore/gate.py`, `mutation_table.py --scope changed`, `ref_privacy.py --check`, and targeted combi-layered tests.
4. Push the clean ready branch to `refs/heads/handoff/r12-owner-combi-layered-ready` + `refs/heads/handoff-body/r12-owner-combi-layered-ready`. Do NOT open a PR.
