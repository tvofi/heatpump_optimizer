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
HPO_SEAT_KEY: role=fixer group=r12-seam-money-tariff-r4 model=pro
- Role/Topic: `fixer` / `r12-seam-money-tariff-r4`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4809`
- Target base/head SHA: `8b2ac2127f1a441c00908070c3539cce4f75722e`
- Expected return ref(s): `refs/heads/handoff/r12-seam-money-tariff-r4`, `refs/heads/handoff-body/r12-seam-money-tariff-r4`

---

# Task: Fix PR #4809 Round 4 (`R12-SEAM-money-tariff`, `fix/r12-seam-money-tariff`)

Base your work on `origin/fix/r12-seam-money-tariff` at `8b2ac2127f1a441c00908070c3539cce4f75722e` (merge `origin/main` first if needed so your branch is clean against current `origin/main`).
Push your return to:
- `refs/heads/handoff/r12-seam-money-tariff-r4` (commit)
- `refs/heads/handoff-body/r12-seam-money-tariff-r4` (containing `BODY.md`)

Note: Round 3 (`8b2ac2127f`) already passed `tests/guard_pins.py` (606/606), 13/13 `tests/features_cycle.py` mutant pins, `tests/structure.py`, `tests/env_drift.py --claims-only` (merge-base), `ref_privacy.py`, and `tests/closure.py no-copies`. Do NOT regress any of those.

## Exact 4 blocking findings from Round 3 verdict (fix all 4)

1. **`custom_components/heatpump_optimizer/price_model.py:804` (`_keep_plausible_rows`) — unlatched warning fails `R10 N-log-flood barrier` (`tests/entities.py`, `fast 1/4`):**
   - Route the `_LOGGER.warning('Dropped %d price row(s) exceeding %.0f per kWh (largest magnitude %.3g)', dropped, bound, worst)` call through `log_held` (matching the repository's latched-warning convention) so persisting bad rows cannot flood logs and `R10 N-log-flood barrier` passes cleanly. Do not simply add an allowlist entry unless `log_held` cannot express it.

2. **`custom_components/heatpump_optimizer/tariff.py:790-791` (`_tie_blend`) — `_PEAK_TIE_BAND` loaded outside `peak_tie_rule` owners (`tests/entities.py:4230-4235`, `fast 1/4`):**
   - Extracting `_tie_blend` moved `_PEAK_TIE_BAND` loads out of `tariff.py::_plateau_aware_topk_sum` and `tariff.py::_plateau_aware_topk_sum_batch`. Register `tariff.py::_tie_blend` in `peak_tie_rule`'s owners/dispositions in `tests/entities.py` (and remove stale entries if any) so both `P2 owners: peak_tie_rule` and its null-control test pass.

3. **`tests/features.py:31207-31300` (`#216` recovery) — fails under `coordinator.py:6799` `covers_now` guard (`fast 3/4`):**
   - `_TIBBER_OK_PAIR` hardcodes `"startsAt": "2026-09-02T00:00:00Z"`, and `_drive_outage_polls` executes with unfrozen `dt_util.now()`. Freeze `dt_util` around `_drive_outage_polls` (or generate rows covering `dt_util.now()`) so `covers_now(_TIBBER_OK_PAIR, now=...)` returns `True` and recovery logs `'after 5 failed cycle(s)'` once.

4. **`tests/features.py:85629-85639` (`#2233` empty days) — double-freeze triggers bridging on second fetch (`fast 3/4`):**
   - Wrapping both `_fd_fetch` calls in `dt_util.freeze(_fd_mid + timedelta(hours=1))` causes the first fetch's 96 held rows to cover the second fetch's `now`, triggering bridging instead of `UpdateFailed`. Advance frozen time past the held rows' coverage window before the second (empty-days) fetch so the test returns `['ok', 96, 'failed', 96, 1]` as intended (first fetch null control succeeds, second fails and keeps the 96 held rows).

## Also address in this pass
- Update PR body `## Red checks` section so it accurately reflects the current state (no stale omissions of `fast 1/4` / `fast 3/4`).
- Keep `grid_fee.py:222` unused `seg_s` out of scope unless trivial.
- Do NOT touch `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`, or golden claim files.
- No host paths, no opinions, no `Co-Authored-By`.
- Leave all 8 required PR template headings in `BODY.md`: `## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`.

## Verification before handoff
Run and report output tails:
1. `PYTHONPATH=tests/hastub python3 tests/entities.py` (must pass `R10 N-log-flood barrier`, `P2 owners: peak_tie_rule`, and null controls)
2. `PYTHONPATH=tests/hastub python3 tests/features.py` (must pass `#216` and `#2233`)
3. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` (606/606)
4. `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`
5. `python3 tests/structure.py`
6. `python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)`
7. `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`
8. `bash .claude/workflows/prepr.sh` (or note receipt / skipped steps)
