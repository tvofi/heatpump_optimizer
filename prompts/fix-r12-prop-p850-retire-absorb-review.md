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
HPO_SEAT_KEY: role=fixer group=r12-prop-p850-retire-absorb-review model=pro
- Role/Topic: `fixer` / `r12-prop-p850-retire-absorb-review`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-prop-p850-retire-absorb-review`, `refs/heads/handoff-body/r12-prop-p850-retire-absorb-review`

---

# Fixer Task: R12-PROP-RETIRE-ABSORB-REVIEW (P850 — Round-end ACCEPT proposal)

Base: `origin/main` (`5058e9d1086f`).
Read `refs/heads/handoff/r12-owner-proposal-triage:dev/programme/triage/r12-roundend.md` section `## P850`.
Task (size S):
- Retire the duplicate second review on table-only `handoff/selftest-absorb` PRs: simplify `tools/audit/seat/bus.sh` and delete the duplicate-review clause from `dev/governance/roles/fix-review.md` (and sync `.cursor/rules/` if needed via `node tools/policy/rules_sync.mjs`), plus improve the HTTP-403 error message in `tools/audit/seat/selftest_absorb.py:226` if applicable.
- Keep `policy_lint.mjs`, `rules_sync.mjs --check`, `bus.sh --self-test`, `selftest_absorb.py --self-test`, `tests/structure.py`, and `ref_privacy.py --check` green.
- Push to `refs/heads/handoff/r12-prop-p850-retire-absorb-review` + body to `refs/heads/handoff-body/r12-prop-p850-retire-absorb-review`.
