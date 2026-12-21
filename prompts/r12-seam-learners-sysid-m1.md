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
HPO_SEAT_KEY: role=fixer group=r12-seam-learners-sysid-m1 model=pro
- Role/Topic: `fixer` / `r12-seam-learners-sysid-m1`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4812`
- Target base/head SHA: `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`
- Expected return ref(s): `refs/heads/handoff/r12-seam-learners-sysid-m1`, `refs/heads/handoff-body/r12-seam-learners-sysid-m1`

---

You are a Round 12 fixer resolving a merge conflict with `origin/main` for PR #4812 (`fix/r12-seam-learners-sysid`, current R2 head `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`, body ref `refs/heads/handoff-body/r12-seam-learners-sysid-r2`).

`prepr.sh` refused with:
```
REFUSE merged tree [0s] HEAD and origin/main do not merge cleanly, so no merged tree exists to check -- merge origin/main
```

Task:
1. Check out a worktree at `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1` and merge `origin/main` cleanly (preserving both sides' hunks — e.g., `#4795`'s pins in `tests/guard_pins.py` and `#4812`'s AR(1)-adjusted 95% F check `#4666`).
2. Verify `tests/structure.py`, `tests/env_drift.py --claims-only origin/main`, and the `#4666` tests pass cleanly after the merge.
3. Push to `refs/heads/handoff/r12-seam-learners-sysid-m1` and updated `BODY.md` (with updated `## Head` SHA) to `refs/heads/handoff-body/r12-seam-learners-sysid-m1`.
4. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths in anything pushed.
