Adds a `controls.cold_restarts` arm to `tests/replay.py:run_fixture` (constructing the coordinator with `skip_first_solve=True, reload_handover=None`, setting cycle readings in `hass.states` before restarts run, and returning each light refresh under `cold_restarts`), adds `cold_restart_checks()` to `controls()`, and updates `dev/governance/dimensions/D15.md` with `LABEL=PATH` multi-bundle naming per `d15-installs` plus `controls.cold_restarts` for `unsolved_publish` within its existing 40-line / 832-token cap.

Note: `dev/governance/dimensions/D15.md` is a policy file (owner review before merge). The second diagnostics bundle stays on the owner's host outside every tree (privacy placement); this diff carries only the arm and how a seat names a bundle. `tools/replay/debug_replay.py` is outside scope and unchanged; `debug_replay.run_seeded` returns `cold_restarts` verbatim from `run_fixture`.

## Head

62f5f4dddd75899c3195679d934052c9b699d4bf

Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`).

## Mutation proof

`tests/replay.py` is outside `custom_components/`, so `python3 tools/audit/seat/mutant_run.py --list --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD` emits no production mutant. Four hand-applied mutants on a temporary copy of `tests/replay.py`, each run with `PYTHONPATH=tests/hastub:tests:custom_components python3 -c "import replay; res = replay.cold_restart_checks(); raise SystemExit(0 if all(ok for _, ok, _ in res) else 1)"`:

- `M1_handover_passed` (`reload_handover=None` -> `reload_handover=coord.data`): `KILLED` (`rc=1`; `control:cold_restart:after_solved_cycle_publishes_not_run` False; `control:cold_restart:at_cycle_zero_publishes_not_run` True, confirming the cycle-1 arm catches handover leakage; `control:cold_restart:null_reload_records_none` True).
- `M2_skip_first_solve_false` (`skip_first_solve=True` -> `skip_first_solve=False`): `KILLED` (`rc=1`; both cold-restart arms False; `null_reload_records_none` True).
- `M3_drop_cold_seen_append` (`cold_seen.append({` -> `if False: cold_seen.append({`): `KILLED` (`rc=1`; both cold-restart arms False; `null_reload_records_none` True).
- `M4_drop_readings_before_cold` (clears `hass.states._states` before cold restart to simulate reading inputs after restarts): `KILLED` (`rc=1`; both cold-restart arms False; `null_reload_records_none` True).

## Null control

Failing test first on base `run_fixture` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7` plus `cold_restart_checks()`): exited `1` with all 3 checks `False` (`cold_restarts=None` on `cold`, `cold_t0`, and `reload`).

At head `62f5f4dddd75899c3195679d934052c9b699d4bf`, `controls: {"reloads": [t1]}` returns `cold_restarts=[]` and `counts['cycle']=0`.

## Figures

- `python3 -c "import replay; ..."`: `cold_restart_checks` 3/3 True (`after_solved_cycle_publishes_not_run`, `at_cycle_zero_publishes_not_run`, `null_reload_records_none`), 5.62 s on 2-cycle `synthetic-dhw-only.json`.
- `debug_replay.run_seeded` with `controls.cold_restarts=[t1]` on 2-cycle `synthetic-dhw-only.json`: 3 `_async_update_data` calls (`['optimal', 'not_run', 'optimal']`), 1 `debugger.cycle_row` matching `m7_rowscan._unsolved` (`"action_mode" not in row and row.get("payload_solve_time_ms") == 0`), `reading_ok` populated (`True`).
- `controls.cold_restarts` input-domain corpus (12 cases: absent, `controls=None`, empty list, unsorted mixed offsets, pre-start and off-grid, past-end, same cycle twice, plus 5 loud refusals for empty string, `None`, malformed string, naive timestamp, mixed naive/aware): 12/12 PASS.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 metrics unchanged).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
- `node tools/policy/policy_lint.mjs --budgets`: `dev/governance/dimensions/D15.md` 38/40 lines, 830/832 tokens (3321 bytes).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref HEAD`: `0 refused, 0 stale allow entries`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-harn-d15-inputs --commits HEAD --over 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: exit `0`.
- `python3 tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `MODE: SCOPED -- 5 script(s) run, 39 scoped out` (`tests/class_ratchet.py`, `tests/debug_collect.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`.
- `replay.controls() + replay.sanitiser_checks(...) + [replay.synthetic_reproduces()]`: `195 checks, 0 failed` (24.21 s).
- `debug_ingest.gate_checks() + debug_replay.gate_checks() + dbg_bundle_gen.gate_checks()`: `38 checks, 0 failed` (2.55 s).
- `tests/doc_claims.py`, `tests/entities.py`, and `tests/features.py` hit the 10-minute per-command timeout on this shared 4-CPU VM; the replay and debug blocks executed by `tests/entities.py` passed above (CI runs the full scripts).
- `node tools/policy/agreement.mjs` (without `--py-json`, see Friction): `divergent=0 unregistered=0 dead=0 refused=7` across 902 governance code files.

## Red checks

- `governance / wave-script` (`tools/pr/ci_predict.py --base origin/main`): fails locally only because `tools/policy/agreement_py.py:238` calls `git describe --tags --abbrev=0 --match v6.5.0` and this checkout has only 19 tags (`v10.2.0..v10.4.22`). CI holds full tags; `agreement.mjs` reported `divergent=0 unregistered=0 dead=0`.

## Forward-carry

- `tools/replay/debug_replay.py` `main()` does not print a `RESULT` line for `cold_restarts`; `run_seeded` returns `cold_restarts` verbatim and callers hooking `_async_update_data` receive the not-run payload directly. Carry: dismissed: `debug_replay.py` is outside R12-HARN-D15-INPUTS scope and `run_seeded` already passes the field through.

## Approval

`dev/governance/dimensions/D15.md` is a policy file (`CLAUDE.md`); pending owner approving review before merge.

## Friction

- `dev/governance/rules/gate-scoping.md`: cost: `tools/policy/agreement_py.py` calls `git describe --tags --abbrev=0 --match v6.5.0`, which exits 128 in a checkout without pre-v10 tags, causing `ci_predict.py` to report `AGREEMENT` red despite `divergent=0 unregistered=0 dead=0`. Carry: dismissed: environment lacks `v6.5.0` tag; CI carries full tags.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
