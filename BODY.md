Pin the two `mutation-nightly` survivors from run `50715060230` in `tests/guard_pins.py` (44 lines added; no production, budget, version, or ledger file changed). Neither anchor had a `killed_by` or `survivor_triage` row; both sit in `tests/mutation_survivors.json`:

- `custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4` (run `50704142578`; at `fd64c3bec283a15e07e40ca1995738d8a547979f` line 1630, at `origin/main` `7cb371d3e16b1708619134def3f7dd8a3f43db62` line 1643). Dropping `max(float(volume_litres), 1e-6)` turns non-positive capacity `<= 0.0` so the helper falls back to `(BUFFER_COOLING_RATE_MIN, BUFFER_COOLING_RATE_MAX)` (`(0.5, 30.0)`), strictly below a 0.001 L tank (`(2.59, 103.6)`). `_pin_nightly_0ce0b9e4` asserts that both bounds stay finite, positive, ordered, monotonically non-decreasing across `(300.0, 35.0, 1.0, 1e-3, 0.0, -5.0)`, and equal at `0.0` and `-5.0` (mirroring the `default_buffer_cooling_rate` check in `tests/features.py`).
- `custom_components/heatpump_optimizer/power_guard.py:<module> CONST ea16c6a8` (run `48199695425`; line 50 `MIN_EVENT_SPACING_S = 10.0`). Existing checks in `tests/features.py` derived offsets from `MIN_EVENT_SPACING_S` itself (`MIN_EVENT_SPACING_S - 1` / `+ 1`), and `tests/dst_checks.py` only checked 5 s (throttled) and 3600 s (admitted), leaving `10.0 -> 20.0` alive. `_pin_nightly_ea16c6a8` asserts `GuardState.throttled` holds at `9.9 s` and admits at `10.0 s` and `10.1 s`.

`tests/guard_pins.py` already lists both `const.py` and `power_guard.py` in `tests/closures.json`, so no closure or budget change is needed; `tests/mutation_survivors.json` is left untouched for `record_survivors` to retire.

## Head

`f1cddfde22f16af57ace2cb0fd949a131615a6fe`

Measured against `origin/main` `7cb371d3e16b1708619134def3f7dd8a3f43db62` (2026-12-21 UTC).

## Mutation proof

Run with `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` at `f1cddfde22f16af57ace2cb0fd949a131615a6fe` (mutants: `CLAMP_DROP` dropping `max(..., 1e-6)` in `buffer_cooling_rate_bounds`, `CONST` doubling `MIN_EVENT_SPACING_S` from `10.0` to `20.0`, and `CONST` halving `10.0` to `5.0`):

```text
SURVIVED NULL
mutant_run: per-mutant timeout 70s = max(60, 3 x max(tests/guard_pins.py recorded 21s, this host's baseline 23.3s))
KILLED const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4
KILLED power_guard.py:<module> CONST ea16c6a8 (20.0)
KILLED power_guard.py:<module> CONST ea16c6a8 (5.0)
```

Note: `tests/guard_pins.py` is test-only, so the fix itself adds no production lines; `archscore --diff origin/main` reports `dS +0.0000 NULL`.

## Null control

Same `mutant_run.py --spec <spec>` command on unmodified `origin/main` (`7cb371d3e16b1708619134def3f7dd8a3f43db62`):

```text
SURVIVED NULL
mutant_run: per-mutant timeout 64s = max(60, 3 x max(tests/guard_pins.py recorded 21s, this host's baseline 21.3s))
SURVIVED const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4
SURVIVED power_guard.py:<module> CONST ea16c6a8 (20.0)
SURVIVED power_guard.py:<module> CONST ea16c6a8 (5.0)
```

`PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ALL 606 GUARD PIN CHECKS PASSED` at `7cb371d3e16b1708619134def3f7dd8a3f43db62` and `ALL 608 GUARD PIN CHECKS PASSED` at `f1cddfde22f16af57ace2cb0fd949a131615a6fe`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
