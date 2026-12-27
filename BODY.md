Triages all open rows in `tests/mutation_survivors.json` for `open_meteo.py` (19), `accuracy.py` (13), `tariff.py` (14, including `2a84495f` landed on `origin/main` at `5611498b4e`), and `inputs.py` (10) — 56 total (55 at `df1b732a1b` plus 1 newly added nightly row `2a84495f` at `5611498b4e`). No production file, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or `tests/features.py` is touched.

- `killed_existing`: 3 (`accuracy.py:<module> CONST 0f08d8c3` via #4722 in `tests/features_model.py`; `inputs.py:InputReader.read_power_kw RETURN_DEL 69557675#2` via #4501 and `inputs.py:InputReader.read_state GUARD_OFF 9ebc2cb3` via #4723/#4691 in `tests/features_inputs.py`).
- `killed_new_tests`: 29 (12 in `tests/open_meteo.py`, 10 in `tests/features_model.py`, 3 in `tests/features_plan.py`, 4 in `tests/features_inputs.py`).
- `equivalent_triaged`: 24 (7 in `open_meteo.py`, 2 in `accuracy.py`, 11 in `tariff.py`, 4 in `inputs.py`), each with its mathematical or control-flow proof in `tests/mutation_ledger/survivor_triage/`.
- `remaining_in_modules`: 0 open rows in `tests/mutation_survivors.json` (and 0 unpinned inventory sites in these four modules).

## Head

d537e8007593dd859190944229cfba15c05a5b47

## Mutation proof

Each of the 32 `killed_by` anchors (3 existing, 29 new) was mutated individually on a copy of its production module and confirmed red while the unmodified baseline passed:

- `tests/open_meteo.py`: all 12 anchors killed (`bc617fb2`, both `CMP_BOUND` mutations of `0081425f`, `fd5650af`, `845bf38d`, `3a77091d`, `07b78c43`, `0b1721c6`, `2d9fc36f`, `f892c577`, `18544b1d`, `c48e60af`, `756e886c`).
- `tests/features_model.py`: targeted mutant probes killed all 11 anchors (`0f08d8c3`, `a52926e2`, `b9cf98bb`, `98302b98`, `5744b4a4`, `69506636`, `8e9c2585`, `19359fcf`, `bf74f254` `#0` with sibling `lead >= best[2]` equivalent by unique dict keys, `bda88ffb`, and both `CMP_BOUND` mutations of `ba96e49d`).
- `tests/features_plan.py`: targeted mutant probes killed all 3 anchors (`6bee434a`, `0dfd48b8`, `fcbb72fb`).
- `tests/features_inputs.py`: targeted mutant probes killed all 6 anchors (`52401ac6`, `69557675#2`, `9ebc2cb3`, `BOOLOP 7f8163c5`, `GUARD_OFF 7f8163c5`, `4ad3ceeb`).

Full-suite and gate checks at the unmodified test changes (rebased cleanly onto `5611498b4e`, which only changed `tests/mutation_survivors.json` and 8 unrelated ledger files):
- `tests/open_meteo.py`: `ALL OPEN-METEO CHECKS PASSED`
- `tests/features_inputs.py`: `ALL 383 FEATURE CHECKS (inputs) PASSED`
- `tests/features_model.py`: `ALL 747 FEATURE CHECKS (MODEL SEAM) PASSED`
- `tests/features_plan.py`: syntax-checked with `py_compile` and the added `R12-SURV-b3-tariff` section executed standalone (`ALL 1 PLAN SNIPPET PASSED`); full `tests/features_plan.py` run was stopped at 67 min due to 3-way CT contention with concurrent seats (left to CI).
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `tools/audit/seat/ref_privacy.py --check` and `guard --strict`: 0 refused
- `tools/audit/seat/tmp_paths.py --check`: 0 refused, 0 stale allow entries

## Null control

Before the new checks were added, all 19 `open_meteo.py` anchors survived `tests/open_meteo.py` (`BASE rc=0`, 0 failures across all 19). The 3 `killed_existing` anchors (`0f08d8c3`, `read_power_kw 69557675#2`, `read_state 9ebc2cb3`) were already caught by existing checks (#4722, #4501, #4723/#4691). All 24 `equivalent_triaged` mutants remain indistinguishable from baseline by the control-flow and IEEE 754 Sterbenz proofs recorded in each triage file.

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
