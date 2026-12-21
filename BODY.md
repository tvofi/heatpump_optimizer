Pin the two `mutation-nightly` survivors from run `50715060230` in `tests/guard_pins.py` (44 lines added; no production, budget, version, or ledger file changed). Neither anchor had a `killed_by` or `survivor_triage` row; both sit in `tests/mutation_survivors.json`:

- `custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4` (run `50704142578`; at `fd64c3bec283a15e07e40ca1995738d8a547979f` line 1630, at `7cb371d3e16b1708619134def3f7dd8a3f43db62` line 1643). Dropping `max(float(volume_litres), 1e-6)` turns non-positive capacity `<= 0.0` so the helper falls back to `(BUFFER_COOLING_RATE_MIN, BUFFER_COOLING_RATE_MAX)` (`(0.5, 30.0)`), strictly below a 0.001 L tank (`(2.59, 103.6)`). `_pin_nightly_0ce0b9e4` asserts that both bounds stay finite, positive, ordered, monotonically non-decreasing across `(300.0, 35.0, 1.0, 1e-3, 0.0, -5.0)`, and equal at `0.0` and `-5.0` (mirroring the `default_buffer_cooling_rate` check in `tests/features.py`).
- `custom_components/heatpump_optimizer/power_guard.py:<module> CONST ea16c6a8` (run `48199695425`; line 50 `MIN_EVENT_SPACING_S = 10.0`). Existing checks in `tests/features.py` derived offsets from `MIN_EVENT_SPACING_S` itself (`MIN_EVENT_SPACING_S - 1` / `+ 1`), and `tests/dst_checks.py` only checked 5 s (throttled) and 3600 s (admitted), leaving `10.0 -> 20.0` alive. `_pin_nightly_ea16c6a8` asserts `GuardState.throttled` holds at `9.9 s` and admits at `10.0 s` and `10.1 s`.

`tests/guard_pins.py` already lists both `const.py` and `power_guard.py` in `tests/closures.json`, so no closure or budget change is needed; `tests/mutation_survivors.json` is left untouched for `record_survivors` to retire.

Round 2 repair merges `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`) cleanly and drops a trailing parenthesized host scratch path from `dev/programme/delivery/4795.md`.

## Head

`11d2ed29ee60a41afce94be7591fc02919d78924`

Measured against `origin/main` `954510d617df987f472eaa025d18f43b611bc9a9` (2026-12-21 UTC). `const.py`, `power_guard.py`, and `tests/guard_pins.py` are unchanged between `7cb371d3e16b1708619134def3f7dd8a3f43db62` and `954510d617df987f472eaa025d18f43b611bc9a9`, and `dev/programme/delivery/4795.md` now matches the clean delivery-row format.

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

Same `mutant_run.py --spec <spec>` command on unmodified `7cb371d3e16b1708619134def3f7dd8a3f43db62`:

```text
SURVIVED NULL
mutant_run: per-mutant timeout 64s = max(60, 3 x max(tests/guard_pins.py recorded 21s, this host's baseline 21.3s))
SURVIVED const.py:buffer_cooling_rate_bounds CLAMP_DROP 0ce0b9e4
SURVIVED power_guard.py:<module> CONST ea16c6a8 (20.0)
SURVIVED power_guard.py:<module> CONST ea16c6a8 (5.0)
```

`PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed `ALL 606 GUARD PIN CHECKS PASSED` at `7cb371d3e16b1708619134def3f7dd8a3f43db62` and `ALL 608 GUARD PIN CHECKS PASSED` at `f1cddfde22f16af57ace2cb0fd949a131615a6fe` and `11d2ed29ee60a41afce94be7591fc02919d78924` (after merging `origin/main` `954510d617df987f472eaa025d18f43b611bc9a9`).

## Figures

none

## Red checks

- `governance / instrument-self-tests` (run `50815846485`, job `156826196912`, head `7375bf51f2188b8d3b26fcdcbd0382324f6134b8`): Two failures from one root cause — `dev/programme/delivery/4795.md:1` carried a trailing parenthesized host scratch path flagged as `host-path` by `ref_privacy.py`. That failed both `ref_privacy.py --check` (`1 refused`) and `tools/pr/ci_predict.py --self-test` (`the push site staged and not committed is predicted green (null control) (rc 1)` because `ci_predict` reported that leak in `dev/programme/delivery/4795.md`). (`selftest_scope_mutants.sh` printed expected mutant `PicklingError` lines while still ending `SELFTEST-SCOPE MUTANTS: every mutant refused`.) Cheaper detector: `python3 -I tools/audit/seat/ref_privacy.py --check` (seconds, already runs in `prepr.sh` and `body_push.sh`, zero extra standing cost); it refused the path immediately after `7375bf51f2` was committed. Fixed in `11d2ed29ee60a41afce94be7591fc02919d78924` by dropping the trailing parenthesized scratch path from `dev/programme/delivery/4795.md`.
- `tests / coverage-ratchet` (run `50815846485`, job `156888312519`, head `7375bf51f2188b8d3b26fcdcbd0382324f6134b8`): Not caused by this branch's diff (`tests/guard_pins.py` and `dev/programme/delivery/4795.md` add no production lines; `7cb371d3e16b1708619134def3f7dd8a3f43db62`'s own `tests / coverage-ratchet` in run `50785971875` passed with `99.56 %`, `config_flow.py 100.00 %`, 0 modules below `95.0 %`). In run `50815846485`, `tests / coverage` (job `156827084853`) restored `7cb371d3e1`'s per-script cache, re-measured the 4 scoped scripts (`guard_pins.py`, `class_ratchet.py`, `doc_claims.py`, `entities.py`), triggered `tools/coverage/coverage_tree.sh`'s `#2342` floor re-validation (`reused measurement grades below the floor; re-measuring the reused scripts` at `14:40:59Z`, reading `97.25 %`, `config_flow.py 99.36 %`, 9 modules below `95.0 %`), timed out at 90 min (`15:27:07Z`), and uploaded the pre-re-measurement `coverage.json` that `coverage-ratchet` graded. Cheaper detector: none exists for a CI-only 90-min timeout after cache-recombination drift; `coverage_tree.sh` already re-validates reused unions, and `ea0227a431f077e4ec6baeade483c6afde73757d` (run `50881102462`) passed both `tests / coverage` and `tests / coverage-ratchet`. Merging `origin/main` (`954510d617df987f472eaa025d18f43b611bc9a9`) moves this branch's base off `7cb371d3e1`.
- `pr-contract / pr-contract` (run `50815846485`, job `156889409120`, head `7375bf51f2188b8d3b26fcdcbd0382324f6134b8`): Failed solely because `## Red checks` was `none` and omitted `tests / coverage-ratchet`. Cheaper detector: `bash tools/pr/prepr.sh --body-check` / `node tools/policy/policy_lint.mjs --pr-body` (seconds, already runs in `body_push.sh`, zero extra standing cost). Fixed by naming and answering all red checks here before pushing.
- `tests / nightly-status` (run `50815846485`, job `156826197134`, head `7375bf51f2188b8d3b26fcdcbd0382324f6134b8`): Non-required check reading prior `nightly.yml` dispatch `50715060230` (2026-12-21T02:33:15Z, head `924c213`), where `mutation-ledger-plan`, `mutation-nightly`, and `nightly-ha (floor)` failed. This PR pins the two `mutation-nightly` survivors (`0ce0b9e4`, `ea16c6a8`); `nightly-ha (floor)` was separately addressed on `main` (`#4791`). Cheaper detector: none for a scheduled nightly run; re-verify via `gh workflow run nightly.yml --ref main` after landing.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
