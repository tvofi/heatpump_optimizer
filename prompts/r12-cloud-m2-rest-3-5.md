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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-rest-3-5 model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-rest-3-5`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-rest-3-5`

---

Build ONE tiny, clean commit on top of `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` (`origin/handoff-wip/r12-cloud-m2-joined`) fixing items 3 and 5 of `msg-r12-m2-rest-final-1846`:

1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-cloud-m2-joined`, checkout `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`.
2. **Item 3 (`tests/guard_pins.py`)**: wire `_r12_batch_e_kill36_pins` (15 checks, around line 15944 — add `_pump_running` to its stand-in as needed) and `_r12_batch_e_v13_pins` (10 checks, around line 16646) into `main()` so both actually run! Verify `python3 tests/guard_pins.py` passes `rc=0` with `+25` checks!
3. **Item 5 (`.github/workflows/governance.yml:292`)**: update the comment at line 292 that still says `45` minutes to `75` minutes (matching line 345) with the measured reason (`43.0m / 45m` on run `52753276721`, `39.6m / 45m` on run `52749029538`).
4. Run WHOLE (unpiped):
   - `python3 tests/guard_pins.py`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
5. Commit with author/committer `tvofi <70032254+tvofi@users.noreply.github.com>` (zero budget raises!), include exact unpiped `rc` + verbatim last line + NOT RUN list in the commit body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-rest-3-5`, and stop cleanly.
