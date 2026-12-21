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
HPO_SEAT_KEY: role=fixer group=r12-seam-kernel-time model=flash_lite
- Role/Topic: `fixer` / `r12-seam-kernel-time`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `399b9f36002ab060fbc98b5850939b7602af87e9`
- Expected return ref(s): `refs/heads/handoff/r12-seam-kernel-time`, `refs/heads/handoff-body/r12-seam-kernel-time`

---

Body-only repair for `R12-SEAM-kernel-time` (`handoff/r12-seam-kernel-time` @ `399b9f36002ab060fbc98b5850939b7602af87e9`, `handoff-body/r12-seam-kernel-time` @ `eac08b39af6a48e439dc59b8ca307db84240e69b`).

`open_pr.sh` / `prepr.sh` refused with:
`ERROR [pr-body]: check mutation is red and ## Red checks does not name it. Name the failure and answer it: the cheaper detector and its standing cost, or the finding that none exists.`

Do NOT change code (`399b9f36002ab060fbc98b5850939b7602af87e9`). Update `BODY.md` on `refs/heads/handoff-body/r12-seam-kernel-time` so `## Red checks` names `mutation` and answers the root-cause trigger (cheaper detector + standing cost, or finding that none exists), then push `refs/heads/handoff-body/r12-seam-kernel-time`. Zero host paths.
