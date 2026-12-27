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
HPO_SEAT_KEY: role=fixer group=r12-prop-p869-untranslated-splice-barrier model=pro
- Role/Topic: `fixer` / `r12-prop-p869-untranslated-splice-barrier`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-prop-p869-untranslated-splice-barrier`, `refs/heads/handoff-body/r12-prop-p869-untranslated-splice-barrier`

---

# Fixer Task: R12-PROP-UNTRANSLATED-SPLICE-BARRIER (P869 — Round-end ACCEPT mandatory class barrier)

Base: `origin/main` (`5058e9d1086f`).
Read `refs/heads/handoff/r12-owner-proposal-triage-r2:dev/programme/triage/r12-roundend.md` section `## P869`.
Task (size S, mandatory class barrier for `N-untranslated-splice`):
- Add the static JS splice barrier arms directly in `tests/card.mjs` per P869 spec (verifying no raw untranslated exception/error splice into user-facing card DOM/messages, with ~0.5s runtime).
- Update `dev/audit/config/bugclasses.json` to record the landed barrier for `N-untranslated-splice` (and `_rca["R11-N-untranslated-splice"]`).
- Demonstrate failing-first on a planted untranslated-splice defect and passing with a null control.
- Run `node tests/card.mjs`, `tools/audit/fold_ledger.py check`, `tests/structure.py`, and `ref_privacy.py --check`.
- Push to `refs/heads/handoff/r12-prop-p869-untranslated-splice-barrier` + body to `refs/heads/handoff-body/r12-prop-p869-untranslated-splice-barrier`.
