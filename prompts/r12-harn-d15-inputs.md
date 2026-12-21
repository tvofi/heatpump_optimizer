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
HPO_SEAT_KEY: role=fixer group=r12-harn-d15-inputs model=pro
- Role/Topic: `fixer` / `r12-harn-d15-inputs`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/handoff/r12-harn-d15-inputs`, `refs/heads/handoff-body/r12-harn-d15-inputs`

---

Round 12 Wave 1 group `R12-HARN-D15-INPUTS` (base `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

**Files in scope:** tests/replay.py, dev/governance/dimensions/D15.md

**Roster brief:**
D15's inputs: a cold-restart arm in tests/replay.py's run_fixture, so D15.M8's unsolved_publish anomaly reproduces through debug_replay (round 11 D15-s3 unfinished: 'unsolved_publish (needs a cold-restart arm in run_fixture)'), and a second diagnostics bundle for D15.M1 (round 11 had only the 2026-11-16 download). The bundle stays on the owner's host with D15's local seats (privacy placement); the tree carries only the arm and how a seat names a bundle. Beside R12-EVAL-REGRET-INSTALLS, which serves D15.M9. gates_finders false; the round-12 finders use it within round 12 once it lands (owner ruling tvofi 2026-12-20 on round 11's coverage gaps (classified from round 11's REPORT.json files), relayed by the round-12 coordinator).

Follow `dev/governance/roles/fixer.md` strictly (failing test first, mutation proof, null control, scoped `GATE_SCOPE=auto` checks, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, zero host paths).
Push code to `refs/heads/handoff/r12-harn-d15-inputs` and PR body to `refs/heads/handoff-body/r12-harn-d15-inputs` (`tools/audit/seat/body_push.sh`).
