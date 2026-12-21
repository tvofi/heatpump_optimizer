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
HPO_SEAT_KEY: role=fixer group=r12-eval-regret-installs model=pro
- Role/Topic: `fixer` / `r12-eval-regret-installs`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-eval-regret-installs`, `refs/heads/handoff-body/r12-eval-regret-installs`

---

Implement `R12-EVAL-REGRET-INSTALLS` per approved Round 3 design on `refs/heads/design/r12-eval-regret-installs` (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`).
Design review verdict: `Design review: approve 5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc` on `refs/heads/design-verdict/R12-EVAL-REGRET-INSTALLS` (`b7403f0a216670faf73a0cfb8a727a9141f6235d`).

Follow `fixer.md` and the approved `design.md` exactly:
- Start from `origin/main` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).
- Failing test first, mutation proof, finder harnesses at both ends, null controls.
- Preserve `_price_series` 3-tuple compatibility per Round 3 design.
- Do NOT touch `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`.
- Push branch to `refs/heads/handoff/r12-eval-regret-installs` and PR body to `refs/heads/handoff-body/r12-eval-regret-installs`.
