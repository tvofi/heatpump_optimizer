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
HPO_SEAT_KEY: role=fixer group=fix/r12-seam-kernel-time model=pro
- Role/Topic: `fixer` / `fix/r12-seam-kernel-time`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-seam-kernel-time`, `refs/heads/handoff-body/fix/r12-seam-kernel-time`

---

Round 2 fixer repair of PR #4808 (`fix/r12-seam-kernel-time`, prior head `399b9f36002ab060fbc98b5850939b7602af87e9`).
Full independent review verdict is on `refs/heads/probe/rev-4808-399b9f36:VERDICT.md`.

Resolve ALL 5 `class-open` DST wall-clock arithmetic findings (#4711 / #4767 R12-P7):
1. `custom_components/heatpump_optimizer/wood_fuel.py:377` (`wood_slots_to_kw`): replace `ts < end and ts + step > start` wall-clock arithmetic on `ZoneInfo` timestamps with UTC instant arithmetic; extend `tests/dst_checks.py` check #6 to cover the autumn fold hour `[4, 5, 6, 7]`.
2. `custom_components/heatpump_optimizer/wood_fuel.py:472,493` (`detected_wood_slots`): replace bare `timestamps[1] - timestamps[0]` and `last + dt` wall-clock math on `utc_step_starts` output with UTC arithmetic.
3. `custom_components/heatpump_optimizer/wood_fuel.py:247,254,255,257` (`cheaper_windows`): replace `timestamps[1] - timestamps[0]`, `out[-1][1] == ts`, and `ts + step` wall-clock math/equality with UTC arithmetic.
4. `custom_components/heatpump_optimizer/plan_step.py:69,77,78` (`covering_index`): convert to UTC instants for `bisect_right`, `starts[i] - starts[i - 1]`, and `starts[i] + span`.
5. `custom_components/heatpump_optimizer/debugger.py:583,584,734` (`replay_window`, `fit_download`): do UTC arithmetic for `started_at + COLLECT_SPAN` (168 true UTC hours) and `end - span` in `fit_download`.

Add regression tests covering both Europe/Stockholm spring-forward (2026-03-29) and autumn-fold (2026-10-25) for each site, verify all 13 finder harnesses remain green, and check for any remaining bare `ts + step` / `a - b` wall-clock arithmetic in those modules.
Push updated branch to `refs/heads/handoff/r12-seam-kernel-time-r2`.
