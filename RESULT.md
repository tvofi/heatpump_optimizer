Fix review: request_changes 4ee90bafc7b884d12eed9d67ecac354da34f4f5d stale-pins

Round 1. The types and the values are right. What blocks is the commit's own mutation ledger: eight pins it made stale, which the `mutation` job refuses.

## Blocking

**stale-pins.** The commit rewrites five pinned lines and leaves their eight files under `tests/mutation_ledger/killed_by/`:
`dhw_planner.py/hot_water_gaps.{CLAMP_DROP,CMP_BOUND,RETURN_DEL}.fcc7a9e1`, `runs.py/running_share.{CLAMP_DROP,RETURN_DEL}.63c654e6`, `setup_history.py/_kept.{BOOLOP,RETURN_DEL}.34906c69`, `valve_store.py/wood_share.RETURN_DEL.3eb2839c`.

| `tests/mutation_table.py --scope changed --base 1af297f6c854 --pin-killed` | exit |
|---|---|
| base 1af297f6c854 | 0, nothing to pin |
| the commit | 1, `MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory`, the eight above |
| the commit, eight files deleted, nine new pins written (scratch, not pushed) | 0, nothing to pin |

`mutation-autofix` cannot repair it: `tools/pr/ci_predict.py` says it never drops a stale pin, and `--pin-killed` stops at the same refusal. `ci-autofix.md` asks for the repair before the handoff.

Repair: delete the eight files, commit, then run `python3 tests/mutation_table.py --pin-killed --scope changed --base <merge base> --scripts tests/guard_pins.py,tests/manual_plan.py,tests/setup_check.py,tests/features.py`, and commit the nine files it writes. I ran it: 9 pinned, 0 left unpinned, and the null control survived all four scripts. No production line needs to change, so the next round is that ledger delta.
Carry: dismissed: repaired in this branch before its merge

## 1. Types only

Each of the seven functions was taken from the base's and the commit's own source and run on the same inputs (`harness/eq.py`). Compared: type, dtype, shape, strides, own data, writeable, bytes, warnings, exception text. numpy 2.5.5 and 2.6.0 gave the same counts.

| function | inputs | raise at both ends | differ |
|---|---|---|---|
| `coordinator._liquid_fraction` | 289 | 85 | 0 |
| `dhw_planner.hot_water_gaps` | 578 | 300 | 0 |
| `runs.running_share` | 68 | 4 | 0 |
| `valve_store.wood_share` | 1734 | 863 | 0 |
| `zone_solver._binding` | 42 | 27 | 0 |
| `setup_history._kept` | 20 | 2 | 0 |
| `zone_learning._mean_of` | 21 | 5 | 1 |

Inputs: ordinary, empty, 0-d, scalar, NaN and infinities, int, float32, object, 2-d, strided, Fortran order, ndarray subclass, masked, None, text, mismatched shapes. Control: a planted dtype change and a planted 1 ulp change both read as different.

- The four annotated locals return the object they name. `np.asarray(np.where(...))` returns the same object, 0-d included: no copy.
- The one difference is `_mean_of` given a single masked array (`np.ma`), whose mask `np.asarray` drops. Both callers (`zone_learning.py:318` and `:339`) pass a list of plain float arrays, so it is not reached.

Cost: `np.asarray` on an ndarray takes 53 ns. It is not reached in the solver's inner calls. In a full 24 h winter solve with hot water, one zone and two (`harness/solve.py`), `hot_water_gaps` is called 20 times, 0 of them below scipy: about 1 us in a solve of 0.3 s (one zone) or 2.7 s (two). The plan digest is equal at base and commit in both. `_liquid_fraction` is called in the forecast build and `_mean_of` in the coordinator's update, by reading the callers.

Both instruments are the reviewer's own, not a finder's.

## 2. mypy, gate, structure

`tests/typing_ruler.py --mypy` (mypy --strict 2.4.1), Python 3.14.7, each lock installed with `--require-hashes`:

| tree | main's pins (numpy 2.5.5, scipy-stubs 1.18.1.1) | #5056's (2.6.0, 1.18.1.3) |
|---|---|---|
| base | 0 errors | 7: six `no-any-return`, one `arg-type`, one per changed file |
| the commit | 0 | 0 |
| the commit merged with main 5009cc8a38c4 | 0 | 0 |

Scoped gate (`GATE_SCOPE=auto GOLDEN_MODE=drift`, ref 1af297f6c854): `MODE: SCOPED`, 42 scripts passed, 4 scoped out, rc 0. It does not run the mutation table, which is why the builder's green gate did not show the block.
`tests/structure.py`: passed, rc 0. No budget, claim file, `VERSION`, manifest or notes change in the diff.

## 3. Overlap with main

`git merge-tree --write-tree origin/main 4ee90baf...` exits 0, at 5009cc8a38c4 and again at 2c64fe34c450. One shared file: `coordinator.py`, where main changed the operation-mode setter (#4751), far from `_liquid_fraction`. Main's other production change is `zone_physics.py`, which the commit does not touch. Production code is the same at both main commits, so the merged mypy row holds for the later one.

## 4. BODY.md

Does not pass. `prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: rc 1, three refusals. The code steps read skipped, as ordered.

1. `ci predict`: the eight stale pins (the block above).
2. `pr-body`: `## Red checks` does not name or answer the red `mutation` check.
3. `unpinned sites`: nine added sites and no `## Unpinned sites` section. With the nine pins committed there is none left to list.

Its figures reproduce: seven errors against 0, by code one and six, and 0 on the unmodified tree.

## Notes

Note: typing-job-time: under #5056's pins mypy is far slower. Merged tree, same box: 61 s with main's pins, 16 min 42 s with #5056's. In CI the whole typing job on #5056's head d855fc764aca took 13 min 54 s, and the job's limit is 15 min. That run ended by reporting the seven errors, so this commit answers its red, but the job has about a minute to spare and may time out. Which of the bumped packages causes it was not measured.
Carry: #5056

Note: other-reds-on-5056: at d855fc764aca `pr-contract` and `nightly-status` are red too. This commit answers neither. The one `gate` log read names only `tests / typing` as failed.
Carry: #5056

Note: body: items 2 and 3 above are paperwork and do not block by themselves.
Carry: dismissed: the builder settles them with the ledger repair

Not read here: the red history of main (boxlint prints it UNCHECKED).
