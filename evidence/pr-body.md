Tests-only pins for the solver seam, part 2 of `R11-D3-PINS-solver` (ADR-011 decision 6): the six findings in `_lbfgsb_restart` and `_multi_start_minimize` that part 1 (#3977) left because #3845 (R11-SEAM-cycle-reporting, merged) rewrote both functions. Judged at a826f55f8c (`dev/audit/rounds/round11/D3/wave-judge/JUDGE.json`), all class I1 (#3755), all low; built in the shape `dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md` (at e8aefbb452) fixes. No file under `custom_components/` is edited. Refs #3755, #3920.

One block, `# >>> R11-D3-PINS-solver F` in `tests/guard_pins.py`, six checks reported as `R11-D3-PINS-solver <key8> ...`. Each calls the production function the judge's probe instruments and asserts the outcome the probe measured on a literal input, never the production expression:

- `_lbfgsb_restart` (only `_lbfgsb_run` replaced, so the keep decision is production's): ef7b85a5 feeds a zero-valued start with a 1e-20 gain (kept `best`) and a 1e-16 gain (`polished`); 3067ff76 feeds the exact tie, prior 1e5 and polished 99998.0, a drop of 2.0 that is exactly the keep fraction of 1e5 in float (kept `best`), and 99997.9 (`polished`).
- `_multi_start_minimize`: 9aa50bd3 asserts all-NaN starts raise `ValueError("no usable starting point")`; 92e6a72a asserts that when every solve raises, the solve's own `FloatingPointError` is raised rather than a `None` returned; b53efc64 asserts two starts ending on one flat minimum ship the first-ranked start's point (0.5, not 1.5); 1e3d6835 counts the non-zero `sleep` calls with `_lbfgsb_restart` replaced by the identity, so only the between-start yield is counted: two over three starts, none over one.

One commit outside the pins: `tests/ha_contract.py`'s HA release-order helper is renamed `_release` -> `_release_key`. `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` refuses `tests/ha_contract.py defines '_release', which is production's fault_log._release` on `origin/main` at f8e5c2f459 and at f2d001c5ba (the helper came with b376e6b98b, #3967), so prepr's no-copies step refused this branch for a file it did not touch; after the rename it prints `closure: no test file defines a symbol production also defines`. The helper has four call sites, all in that file; no other file imports it.

The findings blocked on #3907 (R11-OUTSIDE-START-APPROACH) are `R11-D3-PINS-solver-p3`'s and none is built here.

## Head

`351b16ea4775c4a66ffdb5f00bc0426d74ba75c7` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/3992.md`. The authored code head is `6fb86c55be0e354e4ff6425bc065ef795973c541`.

`6938da3aeae4f75b576972d8283b6f147baebc29` merges origin/main `19a1d2835f` into the authored code head `6fb86c55be0e354e4ff6425bc065ef795973c541` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

6fb86c55be0e354e4ff6425bc065ef795973c541, merge base f8e5c2f459696d20553c0d67dee737b4bb237a67, measured 2026-11-30T23:55Z; `origin/main` stood at f2d001c5ba and `git merge-tree --write-tree origin/main HEAD` reported no conflict.

## Mutation proof

Each judged one-line patch is a spec entry in `dev/audit/rounds/round11/D3/pins-solver/F.json` (each `old` occurs once in `optimizer.py`); `run.sh` now drives `F` by default beside `A..E`. `bash dev/audit/rounds/round11/D3/pins-solver/run.sh F` printed `SURVIVED NULL`, then `KILLED` for all six keys. The FAIL lines below are what `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` printed with that one patch applied to a `git archive` copy of the head; under every patch exactly one check failed (`1 of 257 GUARD PIN CHECKS FAILED`), the key's own.

| key | patch | ledger anchor | FAIL under the patch |
|---|---|---|---|
| ef7b85a510c47950 | `scale = max(abs(prior), 1e-12)` -> `scale = (abs(prior))` | `custom_components/heatpump_optimizer/optimizer.py:_lbfgsb_restart CLAMP_DROP 05709465` | `R11-D3-PINS-solver ef7b85a5 restart scale floor at a zero prior` |
| 3067ff76235329e4 | `(prior - score) > ...` -> `>=` | `custom_components/heatpump_optimizer/optimizer.py:_lbfgsb_restart CMP_BOUND daa52fe4` | `R11-D3-PINS-solver 3067ff76 restart keep threshold is strict` |
| 9aa50bd32847b4dd | `if not scored:` -> `if False:` | `custom_components/heatpump_optimizer/optimizer.py:_multi_start_minimize GUARD_OFF 510621f6` | `R11-D3-PINS-solver 9aa50bd3 no usable starting point` |
| 1e3d68358832d695 | `if solve_index:` -> `if False:` | `custom_components/heatpump_optimizer/optimizer.py:_multi_start_minimize GUARD_OFF a29274d5` | `R11-D3-PINS-solver 1e3d6835 GIL yield between starts` |
| b53efc6448b724e4 | `score < best_score` -> `<=` | `custom_components/heatpump_optimizer/optimizer.py:_multi_start_minimize CMP_BOUND f33dcd5d` | `R11-D3-PINS-solver b53efc64 first-ranked start wins a tie` |
| 92e6a72a53dd339f | `if best is None:` -> `if False:` | `custom_components/heatpump_optimizer/optimizer.py:_multi_start_minimize GUARD_OFF dd7f271c` | `R11-D3-PINS-solver 92e6a72a all solves failed raises` |

Ledger: each anchor holds one inventory site (`mutation_table.inventory` filtered to the two functions, matched on each spec's `old`). `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/guard_pins.py` printed, for each of the six, `baseline tests/guard_pins.py: rc=0 failed=0`, the null control `NULL_COMMENT survived tests/guard_pins.py`, and `killed by tests/guard_pins.py`. Each row under `tests/mutation_ledger/killed_by/optimizer.py/` is `mutation_table.pin_entry(..., how="--anchor")` in `row_text` bytes.

The kill is claimed from the pin under the patch; `tests/mutation_table.py --scope changed` draws no mutant from a tests-only diff (ADR-011 Context 1).

## Null control

- Unpatched head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` -> `ALL 257 GUARD PIN CHECKS PASSED`.
- `mutant_run.py`'s `NULL` mutant (no edit) printed `SURVIVED NULL` before the six patches, so a `KILLED` line is the patch, not the command.
- Each pin carries an in-check null arm that the patch cannot move: ef7b85a5's 1e-16 gain, 3067ff76's 2.1 drop (both `polished` under baseline and patch), 1e3d6835's one-start count of zero.
- No production line changed: `git diff --stat $(git merge-base origin/main HEAD)...HEAD -- custom_components/` prints nothing.

## Figures

- Re-location, from the export of e8aefbb452 (`$EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py` sha1 12167cf457102840685558bc28c9c6833e3aae11, `$EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json` sha1 25231ce450a8ddf169b7b56f7f6f3b05b6944900): `python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json f8e5c2f459696d20553c0d67dee737b4bb237a67 --group R11-D3-PINS-solver --ids` -> `same 96 changed 32 gone 0 module 3`, the six keys among the changed (`_lbfgsb_restart`, `_multi_start_minimize`). Each patch was located by its text: each spec `old` occurs once in `optimizer.py` (`str.count` over the file at the head, 1 for each).
- Finder's harness, the judge's probes from the export of a826f55f8c, run as `PYTHONPATH=tests/hastub python3 <probe>` from a copy inside the checkout (the g28 probes find the repository root only above their own path), at the merge base and again at the head; the probes mutate in memory and this diff leaves every line they read alone, so both ends read alike by construction, and the companion that reads the defect is each pin's FAIL under its patch, above. Every probe exited 0 with its null arm unmoved:
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g27/probes/probe_ef7b85a510c47950.py` (sha1 fd36c27a25afb0f0050d543df1eedcda9591e15a): `kept_baseline=best`, `kept_mutant=polished`, `domain_inputs_moved=57`, `null_inputs_moved=0`.
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g27/probes/probe_3067ff76235329e4.py` (sha1 7885f85e20340c72ea2596fc48350ec5a458a2f7): `kept_baseline=best`, `kept_mutant=polished`, `domain_inputs_moved=3`, `production_decisions_moved=0`, `null_inputs_moved=0`.
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g28/probes/probe_9aa50bd32847b4dd.py` (sha1 4b06121fa069dab57b0323ed6e6b2a0e8167f23e): `outcome_baseline=raise:ValueError: no usable starting point`, `outcome_mutant=raise:ValueError: all starting points failed`, `null_x_max_abs_diff=0`.
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g28/probes/probe_1e3d68358832d695.py` (sha1 4771786ef5eeb40a0ef83382d8e07a8b2a96c193): `yields_baseline=5`, `yields_mutant=3`, `null_one_start_yields_delta=0`, `golden_plan_max_abs_diff=0 kW`.
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g28/probes/probe_b53efc6448b724e4.py` (sha1 8eedce04eea30a75ef4907e5fe584cd0d613495a): `x_baseline=0.500000`, `x_mutant=1.500000`, `null_tilted_x_max_abs_diff=0.000000`.
  - `$EXPORT/dev/audit/rounds/round11/D3/s1/wave/D3-g28/probes/probe_92e6a72a53dd339f.py` (sha1 583eafe3c03656a93cd5af1ad909b3ceb9be61f0): `outcome_baseline=raise:FloatingPointError: solver blow-up`, `outcome_mutant=ok:None`, `null_x_max_abs_diff=0`.
- No finding is a non-finding at this base: every probe's moving arm still moves (lines above).
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED` (doc_claims, entities, guard_pins, ha_contract).
- Scoped scripts, `PYTHONPATH=tests/hastub`: `python3 tests/doc_claims.py` -> `ALL 447 checks PASSED`; `python3 tests/entities.py` -> `ALL 2825 ENTITY CHECKS PASSED`; `python3 tests/guard_pins.py` -> the line under `## Null control`. `python3 tests/ha_contract.py` -> `ALL 107 contracts PASSED`, `ALL 4 convention checks PASSED`. run_always: `python3 tests/env_drift.py --claims-only f8e5c2f459696d20553c0d67dee737b4bb237a67` -> `claims hygiene: f8e5c2f459696d20553c0d67dee737b4bb237a67 ok`; `python3 tests/closure.py selftest` -> `ALL 118 closure shrink pins PASSED`; `python3 tests/layout.py` -> `layout self-test: ok`; `python3 tests/harness_headers.py` -> `ALL 112 HARNESS HEADER CHECKS PASSED`.
- Structure: `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`. Architecture score: dS 0 (no file under `custom_components/` changed; ADR-011 Consequences).
- Ledger: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed` -> `1258 unpinned site(s) of 8488 candidate sites, 1264 at the ratchet base`; the six rows are the difference.; `cd tests && python3 -c "import mutation_table as m; b=m.load_budgets(); s=m.inventory(); print(m.layout_problems(), m.completeness_problems(b, s))"` -> `[] []`.

## Red checks

none

## Forward-carry

none

## Friction

- fixer.md: cost: the four D3-g28 probes resolve the repository root only from their own path's parents, so run from the judge export (outside a checkout) each refuses with `no repository root above <path>`; the D3-g27 probes fall back to the working directory and run. Copying each into the checkout was the work-around. Carry: #3755

