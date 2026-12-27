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
HPO_SEAT_KEY: role=fixer group=r12-proposal-triage-prep model=pro
- Role/Topic: `fixer` / `r12-proposal-triage-prep`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-proposal-triage-prep`, `refs/heads/handoff-body/r12-proposal-triage-prep`

---

# Cloud Triage Prep: R12-OWNER-PROPOSAL-TRIAGE (Pre-Triage Draft)

You are executing the pre-triage inventory and cost/benefit analysis for `R12-OWNER-PROPOSAL-TRIAGE` under `dev/governance/roles/proposal-triage.md` (owner ruling 2026-12-26: every round-12 proposal triaged before round end; bar unchanged: >20% improvement to add).

## Scope
1. Base on latest `origin/main`.
2. Enumerate every round-12 proposal in the tree (check `dev/audit/rounds/round12/`, `dev/programme/`, open issues tagged/titled as proposals, and any `proposals/` paths on `origin/main` and `origin/handoff/audit-r12-roster`).
3. Deduplicate overlapping proposals, sum measured uses & cost where cited, and score each against the >20% improvement bar (`ACCEPT` vs `REFUSE` with numbers, citing exact files/commits/evidence).
4. Draft the proposed triage table + candidate instrument group list for `R12-OWNER-PROPOSAL-BUILD` into `TRIAGE-DRAFT.md` and push it to `refs/heads/probe/r12-proposal-triage-prep` (note: do NOT modify production code or push a PR; this is a read-only triage report on a probe ref).
5. Run `ref_privacy.py` before pushing; plain English only; no host paths or private local files.
