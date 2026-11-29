Nightly `nightly-ha (2025.2.0)` has failed `contract:probes_agree` since the 2026-11-27 schedule (runs 45919083139, 46089932383, 46208530028), on two lines: `every member of components.sensor.SensorDeviceClass exists upstream with the same value [invented or wrong: [('TEMPERATURE_DELTA', 'temperature_delta', None)]]` and `every entry of components.sensor.DEVICE_CLASS_STATE_CLASSES matches upstream's [[('temperature_delta', ['measurement'], None)]]`. #3841 (merged 2026-11-26 02:24, dbdc520e86) gave `tests/hastub` `SensorDeviceClass.TEMPERATURE_DELTA`, upstream only since 2025.11.0 and read by production through `getattr(..., None)` (`sensor._TEMPERATURE_DELTA`), so the floor loads and no install is affected; the probe compare's `subset` rule, read at the 2025.2.0 floor, refuses a member the floor lacks. The stable arm passes.

This builds the carry R11-CLOSEOUT-CLEANUP holds from PR 3841, body item a41d3d0f, by its second option: `ha_contract.py` learns which stub members exist only since a later release. `STUB_SINCE` keys (probe, member) to that release. Below it, a member absent upstream is excused and one present fails as a stale record; at or past it the member is compared as before; a real report naming no version excuses nothing. Probe reports now carry `version` (`upstream_version()`), which the excusal keys on. The first option (drop the member, drive D10-s2-04's checks at both cores) lost: the suite would then exercise only the floor's classless branch, and the branch every current core takes would need a patched stub per check.

## Head

`b376e6b98b4ce72220345caf4469502ef5c2b977`, one commit on origin/main `b34a7a2386`.

## Mutation proof

Each mutant edits one predicate and runs `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` (driver `mutate_E.sh`, scratch):
- M1 `_release(version) >= _release(since)` to `>`: `FAIL at its release a STUB_SINCE member absent upstream fails`
- M2 `del kept[member]` to `pass`: `FAIL at the floor a STUB_SINCE member absent upstream is excused [2 failure(s)]`
- M3 the `not version` guard dropped: `FAIL a report naming no version excuses nothing`
- M4 the stale-record check made to pass: `FAIL at the floor a STUB_SINCE member PRESENT upstream fails: the record is stale`
- M5 `_compare` skips the excusal: the excused and stale-record checks both FAIL (2 of 106)
- M6 `_run_probes` drops `version`: `FAIL an emitted probe report names its provider version`

## Null control

- origin/main's `tests/ha_contract.py --compare stub.json real_floor.json`, where `real.json` is emitted by real Home Assistant 2026.9.3 (`--contracts-only --emit-probes`) and `real_floor.json` is it with `version` 2025.2.0 and the two members removed, the floor's shape: `2 of 22 probe comparisons FAILED`, the nightly's two lines verbatim. This head: `ALL 22 probe comparisons PASSED`.
- Past the release (the real 2026.9.3 report as emitted): this head `ALL 22 probe comparisons PASSED`; the members are compared, not excused.
- The new test at origin/main's `_compare`: `FAIL at the floor a STUB_SINCE member absent upstream is excused [2 failure(s)]`.
- Null in the test itself: an unrecorded invented member still fails at the floor.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/ha_contract.py`: `ALL 107 contracts PASSED` at this head (`106` before the emitted-version check; origin/main: `ALL ... contracts PASSED` with no STUB_SINCE section).
- Scope: `python3 tests/closure.py select --files tests/ha_contract.py`: `MODE: SCOPED -- 3 script(s) run, 32 scoped out` (`doc_claims.py`, `entities.py`, `ha_contract.py`). This head: `tests/doc_claims.py` `ALL 445 checks PASSED`, `tests/structure.py` rc 0; `tests/entities.py` is CI's (this box ran it once, for a lane repro, see the orchestrator report).
- Real-package compare: `python -I tests/ha_contract.py --contracts-only --emit-probes real.json` under an interpreter carrying Home Assistant 2026.9.3, then `PYTHONPATH=tests/hastub python3 tests/ha_contract.py --compare stub.json real.json`.

## Red checks

none at this head. The red it repairs is Nightly `nightly-ha (2025.2.0)` (not a required check); #3841's PR CI ran `nightly-ha` only on its own pull-request arm. Cheaper detector: the floor compare needs the 2025.2.0 package, which no PR lane installs; the synthetic floor arm added here is that detector in the PR gate (`tests/run.sh` runs `tests/ha_contract.py`), at the cost of the few seconds the section adds.

## Forward-carry

none

## Friction

none
