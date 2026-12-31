# Audit Round 13 — Dimension D10, Seat D10-s3-twin (Platinum)

- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope (`dev/audit/config/scopes.json`, `D10-s3`):** `[{"files":["**"],"steps":["M1","M2"],"axis":["platinum"]}]` (183 resolved file lines from `check_scopes.py --seat D10-s3`; 3 Platinum rules: `async-dependency`, `inject-websession`, `strict-typing`)
- **Report JSON:** `dev/audit/rounds/round13/D10/s3-twin/REPORT.json`
- **Draft `quality_scale.yaml`:** `dev/audit/rounds/round13/D10/s3-twin/quality_scale.yaml`
- **Harnesses:**
  - `dev/audit/rounds/round13/D10/s3-twin/platinum_async_dependency.py`
  - `dev/audit/rounds/round13/D10/s3-twin/platinum_inject_websession.py`
  - `dev/audit/rounds/round13/D10/s3-twin/platinum_strict_typing.py`

## Exposure

Read only baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` files (`custom_components/heatpump_optimizer/`, `hacs.json`, `tests/typing_ruler.py`, `tests/typing_budgets.json`, `tests/requirements-typing.txt`, `tests/doc_claims.py`, `tests/entities.py`), the official Home Assistant Integration Quality Scale checklist and Platinum rule pages, and the known-open list supplied in the task prompt (`D10-s1-03`, `D10-s1-05`, `D10-s2-01`, `D10-s3-01`). Did not read `dev/audit/rounds/round13/D10/s3/`, earlier findings registers, `probe/r13-find-*` or `handoff/audit-r13-*` refs, or run `gh`.

## Method (D10.M1 & D10.M2)

1. Fetched the official Home Assistant quality scale checklist and Platinum rule pages:
   - `https://developers.home-assistant.io/docs/core/integration-quality-scale/checklist`
   - `https://developers.home-assistant.io/docs/core/integration-quality-scale/rules/async-dependency` (updated 2026-10-12)
   - `https://developers.home-assistant.io/docs/core/integration-quality-scale/rules/inject-websession` (updated 2026-10-23)
   - `https://contributors.home-assistant.io/core/quality-scale/rules/` (updated 2026-12-19)
   - `https://contributors.home-assistant.io/core/quality-scale/strict-typing/` (updated 2026-10-23)
2. Confirmed exact parity across all 4 tiers: 54 official rules (20 Bronze, 10 Silver, 21 Gold, 3 Platinum) vs 54 rows in `custom_components/heatpump_optimizer/quality_scale.yaml` (50 `done` including 2 vacuous, 4 `exempt`, 0 `todo`; 0 missing, 0 extra).
3. Executed one standalone, perturbable harness per Platinum rule over all 160 `.py` files in `custom_components/heatpump_optimizer/` and `manifest.json`, plus `tests/typing_ruler.py` under `HPO_TYPING_PYTHON` (`mypy 2.4.1`, `homeassistant 2026.12.4`, `aiohttp 3.14.5`, `numpy 2.5.5`, `scipy-stubs 1.18.1.1`, `voluptuous 0.16.0`, Python `3.14.7`).
4. Checked minimum Home Assistant release compatibility for all 3 Platinum rules against `hacs.json` floor (`2025.6.0`).

## Platinum Tier Table (D10.M2)

| Rule | Tier | Baseline status | Draft status | Evidence command | Result | Min HA API release |
| --- | --- | --- | --- | --- | --- | --- |
| `async-dependency` | Platinum | `done` | `done` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_async_dependency.py` | `async_dep_violations=0` (`blocking_net_imports=0`, `numpy_io_calls=0`, `scipy_non_opt_imports=0`, `blocking_in_async_def=0`, `executor_job_calls=12`, `import_executor_calls=1`, `threadpoolctl_in_manifest=0`, `threadpoolctl_imports=0`; `--perturb`: `1`) | <= `2025.6.0` (n/a; `numpy`/`scipy` do no I/O, HTTP uses async `aiohttp`) |
| `inject-websession` | Platinum | `done` | `done` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_inject_websession.py` | `inject_ws_violations=0` (`private_client_sessions=0`, `session_closed_sites=0`, `verify_ssl_false_sites=0`, `shared_session_sites=3`, `session_http_call_sites=3`, `injected_calls_verified=3`; `--perturb`: `1`) | <= `2025.6.0` (`async_get_clientsession` predates `2025.6.0`) |
| `strict-typing` | Platinum | `done` | `todo` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_strict_typing.py` | `manifest_reqs_missing_py_typed=1` (`scipy`), `manifest_reqs_missing_types_pkg=1`, `manifest_reqs_missing_any_stub_installed=1`, `scipy_import_untyped_errors=2`, `doc_claims_untyped_req_checks=0` (`--perturb`: `0` / `0` / `0`); package-level typing passes (`tests/typing_ruler.py`: 0 errors) | <= `2025.6.0` (`ConfigEntry[T]` landed in HA `2024.4`; `todo` is upstream `scipy` packaging, not a missing HA API) |

Bronze (20 rules) and Silver (10 rules) are owned by `D10-s1`; Gold (21 rules) is owned by `D10-s2`. Their rows are carried unexamined in the draft `quality_scale.yaml`.

Note on cumulative tier: under `tests/entities.py`'s cumulative walk, changing `strict-typing` to `todo` drops `manifest.json`'s derivable `quality_scale` from `platinum` to `gold` unless the owner accepts third-party PEP 561 stub package `scipy-stubs` as satisfying `strict-typing` (in which case `strict-typing` stays `done` and `quality_scale.yaml:210` should clarify `untyped_requirements` instead of leaving an unchecked `=0` anchor).

## Findings

### `D10-s3-71` (low, `bug`, `I5`, `D10.M1`)

**`strict-typing` marked `done` while manifest requirement `scipy>=1.10.0` ships no `py.typed` or `types-scipy`, and `untyped_requirements=0` is unchecked**

- **Claim:** `custom_components/heatpump_optimizer/quality_scale.yaml` declares `strict-typing` `done` with `untyped_requirements=0`, but `manifest.json` requirement `scipy>=1.10.0` (installed `scipy==1.18.1`) ships 0 `py.typed` files and has no `types-scipy` package, producing 2 `mypy --strict` `[import-untyped]` errors on `dhw_planner.py:30` and `optimizer.py:56` against the runtime venv while `tests/doc_claims.py` has 0 checks for `untyped_requirements`.
- **Context & fairness:** `scipy-stubs==1.18.1.1` IS pinned in `tests/requirements-typing.txt` (dev-only typing lock), and `reveal_type` confirms `scipy.optimize.linprog` and `scipy.optimize.minimize` carry full typed overloads under `scipy-stubs` (`tests/typing_ruler.py` passes with 0 errors). However, `scipy-stubs` is neither `py.typed` inside `scipy` nor named `types-scipy`, is absent from the runtime venv and `manifest.json`, and its `[scipy]` extra pins `scipy>=1.18.1,<1.19` against `manifest.json`'s `scipy>=1.10.0`. `tests/doc_claims.py` verifies `qs_py_typed_files=1` and `qs_entry_param_bare=0`, but has 0 checks for `untyped_requirements=0`.
- **Relation to known open:** Resembles `D10-s3-01` (`threadpoolctl`) on a distinct requirement (`scipy`); `D10-s3-01` itself no longer reproduces at baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`.
- **Evidence:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_strict_typing.py`
  - `manifest_reqs_total=2`, `manifest_reqs_missing_py_typed=1` (`scipy`), `manifest_reqs_missing_types_pkg=1` (`scipy`), `manifest_reqs_missing_any_stub_installed=1` (`scipy`), `scipy_import_untyped_errors=2`, `doc_claims_untyped_req_checks=0`, `thread_factor=1.000`, `load1=4.71`, `swapins=0`.
- **Perturbation (`--perturb`):** Dropping `scipy>=1.10.0` from the in-memory manifest requirements list and skipping scipy caller files moves `manifest_reqs_missing_py_typed` `1 -> 0`, `manifest_reqs_missing_types_pkg` `1 -> 0`, and `scipy_import_untyped_errors` `2 -> 0` (`thread_factor=1.000`, `load1=4.73`, `swapins=0`).
- **Timing/load note:** Shared container; count metrics are contention-immune (any wall/CPU/RSS metrics are `provisional: true`).

## Non-Findings

1. **`async-dependency` holds** (`platinum_async_dependency.py`): `async_dep_violations=0` across 160 `.py` files (`blocking_net_imports=0`, `numpy_io_calls=0`, `scipy_non_opt_imports=0`, `blocking_in_async_def=0`, `executor_job_calls=12`, `import_executor_calls=1`, `thread_factor=1.000`, `load1=4.14`, `swapins=0`; `--perturb`: `async_dep_violations=1`, `load1=4.21`). Note that `optimizer.py:1258` invokes `BlasThreadController()` (reads `/proc/self/maps` and calls `ctypes.CDLL(..., RTLD_NOLOAD)`) and `services.py:426` reads `translations/en.json` at module import time; `__init__.py` defers both behind `async_add_import_executor_job`, and `lockstep.py:149,272` sleeps only inside worker/executor threads.
2. **`inject-websession` holds** (`platinum_inject_websession.py`): `inject_ws_violations=0` across 160 `.py` files (`private_client_sessions=0`, `session_closed_sites=0`, `verify_ssl_false_sites=0`, `shared_session_sites=3` at `config_flow.py:437`, `coordinator.py:4481`, `open_meteo.py:340`, `session_http_call_sites=3` at `config_flow.py:438`, `open_meteo.py:396`, `price_model.py:1013`, `injected_calls_verified=3`, `thread_factor=1.000`, `load1=4.70`, `swapins=0`; `--perturb`: `inject_ws_violations=1`, `private_client_sessions=1`, `load1=4.72`).
3. **Known open `D10-s3-01` no longer reproduces:** `threadpoolctl_in_manifest=0`, `threadpoolctl_pkg_imports=0`. Replaced by `fd_gradient.py:BlasThreadController`, verified capping `libscipy_openblas64_` threads `4 -> 1 -> 4`.
4. **Package-level `strict-typing` checks pass:** `pkg_py_typed_files=1` (0 bytes), `bare_entry_annotations=0`, `untyped_entry_params=0`, `untyped_coordinators=0` (`coordinator.py:2701 HeatPumpOptimizerCoordinator`), `inline_suppressions=0`, `missing_func_annotations=0`. `python3 tests/typing_ruler.py` passes all 10 pinned `mypy` checks and all 15 source checks (0 errors across 0 codes). `reveal_type` confirms `linprog`, `minimize`, `HeatPumpOptimizerCoordinator.config_entry`, and `entry.runtime_data` are fully typed under the typing lock.
5. **Extra mypy flags:** `--disallow-any-unimported` reports 0 `no-any-unimported` errors; the 7 errors under `--warn-unreachable` (`fd_gradient.py:269`, `open_meteo.py:192`, `optimizer.py:4671`, `coordinator.py:6623`, `sensor.py:1084/2691/2694`) are defensive `isinstance` and platform guards, not `mypy --strict` errors.
6. **Checklist parity:** 54/54 rules match both official HA checklist pages (`50 done`, `4 exempt`, `0 todo`).
7. **HA floor (`hacs.json` `2025.6.0`):** No Platinum rule requires an HA release newer than `2025.6.0`.
8. **Explicit `Any` annotations:** `price_model.py` (`_tibber_post`, `pull_prices`) annotates `session: Any` alongside 3,875 `Any` AST nodes and 51 `cast()` calls package-wide; `mypy --strict` allows explicit `Any`.
9. **Runtime `OptionsFlow` compatibility:** `HeatPumpOptimizerOptionsFlow.__init__` accepts `HeatPumpOptimizerConfigEntry` and stores `self._entry` rather than assigning to `self.config_entry`, remaining compatible with HA `2025.6.0` through `2026.12.4`.

## Redispatched Items & Unfinished

- **C1 (`D10.M1`):** `not_reached` — names Gold rules (`7 docs-* gold rules and entity-category/device-class/disabled-by-default`) owned by `D10-s2`. HA checklist and Platinum rule pages were fetched for `D10-s3`.
- **C2 (`D10.M1`):** `not_reached` — round 12 first-cut reports for `s1, s2, s3` are not archived and cannot be inspected; `D10-s3` performed a fresh full examination of all 3 Platinum rules.
- **C3 (`D10.M2`):** `not_reached` — round 12 first-cut reports for `s1, s2, s3` are not archived and cannot be inspected; `D10-s3` produced a fresh tier table, draft `quality_scale.yaml`, and HA floor check for all 3 Platinum rules.
- **Unfinished:** none (`[]`).

## Leads (outside D10-s3 Platinum cells)

1. **`D1-s1` — `custom_components/heatpump_optimizer/coordinator.py` (`mqtt`):** Top-level unconditional `from homeassistant.components import mqtt` (line 37) imports `paho.mqtt.client` even though `manifest.json` lists `"mqtt"` only in `after_dependencies` (not `dependencies`), crashing imports of `coordinator.py`, `config_flow.py`, `diagnostics.py`, and all 6 entity platforms with `ModuleNotFoundError: No module named 'paho'` when `paho-mqtt` is not installed. `_async_setup_ecl110_state_subscription` (line 3246) already assumes MQTT may be absent.
2. **`unknown` — `custom_components/heatpump_optimizer/setup_history.py` (`async_report`):** `async_report` (line 303) calls `review(...)` synchronously on the event loop, while sibling callers `async_repairs` (line 329) and `setup_page.py:check_step` (line 138) offload `review` via `hass.async_add_executor_job`.
