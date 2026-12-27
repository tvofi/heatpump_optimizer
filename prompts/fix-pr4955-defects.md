## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-pr4955-r5 model=pro
- Role/Topic: `fixer` / `r12-pr4955-r5`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4955`
- Target base/head SHA: `e01f282811de`
- Expected return ref(s): `refs/heads/handoff/r12-pr4955-r5`, `refs/heads/handoff-body/r12-pr4955-r5`

---

Fix the code defects flagged by independent reviewer verdict origin/probe/rev-4955-05188dad:verdict.md on PR #4955 (Tools Batch 4, head e01f282811de):
1. tools/audit/regret_oracle.py:408-413: change `if p_start is not None and step_m:` to `if p_start is not None and step_m is not None:` so step_minutes=0 hits the step_s <= 0 Refuse guard, reject len(costs) < 2 when start & step_minutes are set, and pin both in self_test().
2. tools/audit/seat/harness_headers.py: fix import_module(name=...) keyword arg handling and loop-body import before pin (read full origin/probe/rev-4955-05188dad:verdict.md for exact details).
Verify all self-tests, structure.py, entities.py, and push handoff/r12-pr4955-r5 and handoff-body/r12-pr4955-r5.
