Fix review: merge 638142e321df70fcb00cc6abe9baf4b22d3987e2
pending-ci: gate

Second review of #4855, delta only: from `c5716e3d57cf909b1d45b853337b40caa8a74b04` (`probe/pre-4855-c5716e3d`, verdict merge) through the live head `2479d9c28964f12679e8e2e37fa67032966d9884` to `638142e321df70fcb00cc6abe9baf4b22d3987e2`. Nothing blocks on code, tests or harness.

## The delta is three merges and nothing else

| merge | parents | replayed with `git merge-tree` |
|---|---|---|
| `76909bab52` | `38001a3348`, `c5716e3d57` | same tree |
| `2479d9c289` | `76909bab52`, main `b91f022aa3` | same tree |
| `638142e321` | `2479d9c289`, main `ebace039ed` | same tree, no conflict |

- There is no hand resolution to review: each committed tree is the one git and the repository's merge drivers produce (`ev/merges.txt`).
- `custom_components/` is byte-identical at the reviewed head, the live head and this head. It is also identical between the batch tree `da7d20be5e` and main `ebace039ed`, so this diff's production change sits on the code it was reviewed on.
- This pull request's own diff against `ebace039ed` is line for line the reviewed one against `da7d20be5e`, plus one pin file that main has since taken byte-identical (note 1; `ev/own-diff.txt`). `features.py`, `features_inputs.py`, `features_cycle.py`, `guard_pins.py`, `env_drift.py` and the golden files did not move at all.
- It merges cleanly into main as I read it, `0bd38e01a5`.
- `VERSION`, the manifest, `RELEASE_NOTES.md`, the claim files and policy files are not in the diff against main.

## Budgets, against both parents

I compared every value of every `*_budgets.json` and of `class_ratchet.json` with both parents. No value is above both, and none is above main's.

- `structure_budgets.json`: `class_excess_loc` 16315 (main 16326), `max_class_loc` 7399 (7410), `module_excess_loc` 21454 (21469), `seam_cut_total` 410 (412). `tests/structure.py` measures exactly these four at this head.
- `class_ratchet.json`: `N-staleness` 14 (main 18), `N-stale-step-actuation` 26 (main 26, live head 30), and main's `reads` scopes. The N-staleness enumerator reads 14 here and 18 on main `ebace039ed`.
- The policy and stress budgets equal main's.

## Runs on this head

- `tests/class_ratchet.py`: exit 0, `failed=0`; `N-stale-step-actuation` 26 at its recorded 26.
- `tests/features.py`: ALL 6487 passed, on the path `tests/run.sh` sets.
- `tests/entities.py`: ALL 3291 passed. `tests/features_inputs.py`: ALL 202. `tests/features_cycle.py`: ALL 7. `tests/features_model.py`: ALL 348. `tests/config_flow_steps.py`: ALL 1041. `tests/guard_pins.py`: ALL 636. `tests/finite_boundary.py`: ALL 140. `tests/structure.py`: passed.
- `GOLDEN_MODE=drift tests/env_drift.py --all ebace039ed`: no unclaimed drift over 57 scenarios, no stale fixture.
- Mutants, three of the earlier review's plus its comment-only control (`ev/mutants.py`, `ev/mutants.txt`): the line the body's `PROOF` names, the held irradiance and the zero fee are each killed by `features_inputs.py`; the control is green. The other results of that review carry, because the production code and both driver scripts are byte-identical.

My first `features.py` run had one failed check of 6487, `_bootstrap drops the package directory so datetime is stdlib`. My own runner caused it: it put `custom_components` on `PYTHONPATH`, which `tests/run.sh` does not, and the check removes one copy of that entry. The check alone passes on the suite's path and fails on mine, same tree (`ev/bootstrap_ab.py`, `ev/bootstrap_ab.txt`). The other suites above, except the first `structure`, `class_ratchet` and `finite_boundary` runs, used that wider path and passed.

## CI at the live head `2479d9c289`

The four `fast` shards, `typing`, `coverage`, `coverage-ratchet`, `mutation` and `budget-raise-gate` are green. `tests / closures` was still running when I last read it. The one red is `gate`, whose log says that run `51453545571` at that head was still being judged. No run exists yet for `638142e321`.

## The earlier review's notes

- Its note 1, the red class ratchet, is resolved: #4873 is merged and in this head.
- Its note 2 (fault hold and a future stamp), note 4 (body wording) and note 5 (bare `MWh`) stand as dismissed there; no code moved.
- Its notes 3 and 6 are still open and are repeated below.

## Carry destinations

- `R12-SEAM-entity-metadata` is in the round-12 roster at `042954793385`, and `sensor.py` is among its files. The row the body carries there, a missing gain turned into `0.0`, is real at this head (`sensor.py:872`).
- `R12-SEAM-inputs-freshness-F` is a group in `PLAN.json` at `plan/r12` `608deecda6`, after this one. It holds all five findings the body lists: `D1-s2-03`, `-04`, `-11`, `-77`, `-78`.

## Notes, none blocking

1. Note: body-wording: the body says every file that differs from main carries this pull request's own delta. One does not: `tests/mutation_ledger/killed_by/sensor.py/PredictiveInsightSensor.native_value.RETURN_DEL.d7923b87.json` came with the batch tree. `ebace039ed` lacks it and main `0bd38e01a5` has the identical file, so it leaves the diff at the next merge. Carry: dismissed: identical file already on main
2. Note: carry-missing: the body still carries the five unbuilt findings to `R12-SEAM-inputs-freshness`, this group itself. The plan places them in the `-F` part; the body should name that. Carry: R12-SEAM-inputs-freshness-F
3. Note: test-gap: still no check that the inlet read and the running signal's frequency read honour the install's watchdog switch and age scale (note 3 of the earlier review). Both stay gated by the default limits. The plan's entry for the `-F` part does not list this item yet. Carry: R12-SEAM-inputs-freshness-F
4. Note: body-stale: the red-check row for `gate` cites job 158275950279 at `81019ef910`. The gate job red at the live head is 159008943142, for the same reason: another run at that head was still being judged. Carry: dismissed: same cause already answered

## Not done here

The finders' harnesses were not re-run: the code they measure did not move by a byte. `tests/stress.py`, `tests/replay.py`, `tests/harness_headers.py`, the gate and the mutation table are CI's.
