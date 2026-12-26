R12-OWNER-RELEASE-SPEED: `tools/replay/release_speed.py OLD NEW` measures, on one machine, solve CPU time and the solver's scipy evaluations of two refs on the replayed houses. Each ref replays the fixtures with its own `tests/replay.py` (no second replay path). A round runs old, new and old again (the null), one process at a time, in rotating order; the reference solve (`stress.reference_solve`) is sampled around every solve. In each round the null replay takes the same house with one continuous parameter changed in its last digits (`1 +/- step * 1e-10`, a distinct `(key, delta)` per round, updating `options` when present or `data` otherwise while keeping the fixture filename), so `evals_null` measures the solver's path sensitivity without adding a threshold.

Red (rc 1) only beyond the null: time over reference above the widest old/old reading, or evaluations above what the null moved. Exit status 2 covers any measurement failure (unknown ref, missing fixture, or uncaught parent error). The tool text names the `nfev + njev` gradient-batching caveat and the time-arm noise rate (~5% per house, ~10% over two houses at 3 rounds, 200000 simulated draws).

Rounds needed for evaluations: because `OLD` and `NEW` each run once deterministically while `null` draws `R` perturbed paths, the worst-case false-RED chance on evaluations for one house is `1/(R + 1)` (about half that when `OLD` sits near the middle): 3 rounds (default for timing) give up to 25% (~12.5% centered); `--rounds 9` gives at most 10% (~5% centered), and `--rounds 19` gives at most 5% (~2.5% centered).

`--self-test` verifies the verdict (including evaluation rises inside a bidirectional null drop, `ref_ms` normalization, widest-null bounds, and median aggregation), per-round fixture perturbation, and rc 2 on a missing fixture; `.github/workflows/governance.yml` runs it in `instrument-self-tests` and `tests/entities.py` (`tests/closures.json`) holds it for replay/tool closures instead of `tests/features_dhw.py`.

## Head

30d0087e96687ff166195f9469247dd4269b5ce1

## Mutation proof

Hand-mutated `judge` in `tools/replay/release_speed.py` against `--self-test` at `30d0087e96687ff166195f9469247dd4269b5ce1` (14/14 killed, rc 1 each):
- `judge` returning `False`: 5 failed (`a planted 1.5x slowdown is red`, etc.)
- `time_null` set to `1.0` or read in one direction: `a slowdown inside the null is green` failed
- `time` arm dropped: 3 failed (`a planted 1.5x slowdown is red`)
- `evals` arm dropped: 2 failed (`more evaluations than the null moved are red`)
- `evals_null` set to `1.0`, read in one direction (`z/o`), or `min` instead of `max`: `an evaluation rise inside the null (including a downward null drop) is green` failed
- `ref_ms` omitted from ratio: 2 failed (`slower raw solve matched by slower reference is green`, `equal raw solve on faster reference is red`)
- `time_null` as `min` instead of `max`: `time null takes the widest round, not the smallest` failed
- `time_new` median replaced by `max` / `min`: `one noisy slow round in new stays green via median` / `one fast round in new does not hide two slow rounds via median` failed
- `evals_new` median replaced by `max` / `min`: `evals median ignores one outlier and catches two elevated rounds` failed

## Null control

Planted vs unplanted on `tests/replay/synthetic-dhw-only.json` (3 rounds at `30d0087e96687ff166195f9469247dd4269b5ce1`, null perturbations `[dhw_tank_volume+1e-10]`, `[dhw_tank_volume-1e-10]`, `[dhw_tank_volume+2e-10]`):
- Planted 1.5x: `old` solve CPU ms median `5166.2 [5057.9..5298.4]` (ref `80.12`), `new` `7938.0 [7645.5..8558.1]` (ref `81.66`), `null` `5112.4 [4996.3..5143.0]` (ref `78.32`), `evals 48 in 48 solves`; `new/old time over reference 1.470 (null up to 1.034); evals 1.0000 (null up to 1.0000) -> RED` (rc 1).
- Unplanted 1.0x: `old` `5246.7 [5222.6..5291.4]` (ref `82.18`), `new` `5207.5 [5184.6..5242.1]` (ref `81.35`), `null` `5116.2 [5079.2..5333.5]` (ref `81.24`), `evals 48 in 48 solves`; `new/old time over reference 1.033 (null up to 1.049); evals 1.0000 (null up to 1.0000) -> green` (rc 0).
- Note on `--plant-check`: it runs on `synthetic-dhw-only.json`, where each of the 48 solves takes one evaluation, and slows the clock only; it proves the time arm on short solves (~2.3–5.2 s solve CPU against 460–540 s on a faster host for `install-away.json`) and never moves the evaluation arm.

Known case, `v11.1.0` against `v11.2.0` on `tests/replay/install-away.json` (3 rounds under the new per-round null):
- On this cloud runner (`ref_ms ~ 81` ms), a single `install-away.json` replay exceeds the 600 s command timeout; the sequential times and unperturbed counts are from round 1 on the faster box (`ref_ms` medians `28.34 / 28.76 / 29.03` ms): `old` (`v11.1.0`) median `515552` ms solve CPU `[499277..515746]`, `new` (`v11.2.0`) `539370` ms `[527435..572151]`, `null` `518134` ms `[505863..550677]`, time over reference `1.048` against a null up to `1.043`.
- Evaluations under `perturb_fixture` at `30d0087e96687ff166195f9469247dd4269b5ce1` (verified to perturb `options` for rounds 1–3: `buffer_tank_volume +1e-10` -> `500.00000005`, `buffer_tank_volume -1e-10` -> `499.99999995`, `comfort_temp_day +1e-10` -> `19.50000000195`): combining the review-verified counts on `install-away.json` (`old` `67704` in 32 solves, `new` `71386` in 31 solves, rounds 1–3 `null` `67924`, `66276`, `66708`), `evals_new = 71386/67704 = 1.0544` against `evals_null = max(67924/67704, 67704/66276, 67704/66708) = 1.0215 -> RED` (even against the widest of all 7 perturbations measured in review, `64752` gives `67704/64752 = 1.0456 < 1.0544`, still RED).

## Figures

- `python3 -I tools/replay/release_speed.py --self-test` -> `13 passed, 0 failed` (rc 0)
- `python3 tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.5` -> `time 1.470 (null 1.034), evals 1.0000 (null 1.0000) -> RED` (rc 1)
- `python3 tools/replay/release_speed.py HEAD HEAD --fixture tests/replay/synthetic-dhw-only.json --plant 1.0` -> `time 1.033 (null 1.049), evals 1.0000 (null 1.0000) -> green` (rc 0)
- `python3 tools/ci/selftest_scope.py static` -> `145 gated step(s), 0 problem(s)` (rc 0)
- `python3 tools/ci/selftest_scope.py precheck --base 959b258ff49d` -> `1 step(s) traced ['release-speed'], 0 refusal(s)` (rc 0)
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (rc 0)

## Red checks

none. `.github/workflows/governance.yml` is a code-owned path and requires `@tvofi` approving review.

## Architecture score

n/a: no budget moves.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
