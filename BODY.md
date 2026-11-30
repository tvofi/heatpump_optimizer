Tests-only pins for the sysid seam's full-gate survivors (class I1, #3755), judged in `dev/audit/rounds/round11/D3/wave-judge/JUDGE.json` at a826f55f8c. 56 of the group's 62 findings are pinned. Each pin drives the production function its judge's probe drives, with the probe's discriminating input, and asserts the unpatched outcome; it fails under the finding's one-line patch and passes without it. No finding is a non-finding at this base. The other 6 sit in functions open #3933 rewrites and are left for after it lands (`## Forward-carry`). No file under `custom_components/` is edited.

Part of #3921 (the six deferred keys keep it open).

Pin home follows ADR-011 decision 2 (`dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md` at e8aefbb452): `tests/guard_pins.py`, whose recorded closure reaches `sysid.py`. The sysid checks of the same behaviour live in `tests/features.py`, which is frozen (`tests/features_frozen_budgets.json`), so a pin there is a manifest raise; `tests/guard_pins.py` takes them at no budget cost, as `R11-D3-PINS-money` and `R11-D3-PINS-plant` did.
- `tests/guard_pins.py`: one block per probe box (parts A1, A2, B, C, D), each check named `R11-D3-PINS-sysid <key8> <behaviour> (D3-wave-<key16>)`, plus five same-line sibling checks named `<key8> line: ...`. The parts share guard_pins' existing `_money_safe` wrapper (an exception reads as a failed pin) and one `sysid_mod` import.
- Same-line siblings: a ledger row covers every inventory site under its anchor, and four anchors hold seven mutants of the same lines that are not wave findings. Each was driven, and all seven survived the 56 pins; six got a check: the `_slab_refusal` tau-200 and UA-5.0 edges, the two-state c_r and c_s floors in `slab_mode_identifiability`, and `identify`'s tau-200 and UA-0.01 edges. The seventh, `if sigma2 >= 0.0 and sigma2 > x1_spread2 / 9.0:` (anchor `SystemIdentification.identify CMP_BOUND f030484a`), is equivalent: at `sigma2 == 0.0` the second conjunct `0 > x1_spread2 / 9.0` is false for every input, because `x1_spread2` is a variance times a positive row factor, and NaN compares false. That anchor gets no row, since a row would pin the twin with `44bb0ce0b258242c`'s kill (`## Friction`).
- `tests/mutation_ledger/killed_by/sysid.py/`: 44 rows for the other 44 anchors of the 56 keys, written by `tests/mutation_table.py`'s own `inventory`, `ledger_relpath` and `row_text` after a `--anchor` drive of each against `tests/guard_pins.py` killed every site under it. `mutation_table.py --normalize` leaves every row byte-identical.
- `dev/audit/rounds/round11/D3/pins-sysid/`: `guard_pins.json` (62 entries: the 56 patches and the 6 siblings) and `run.sh`, which drives them through `tools/audit/seat/mutant_run.py`.

Inputs that depart from the probe's, each disclosed in the pin's comment:
- Exact-tie boundaries. Five keys (`20cde1046cbd5681`, `6cfdb101dc87a6ea`, `4593852cf3862b3c`, `784e362919d88a92`, `a5b06d898bf0ba03`) and two siblings compare a fitted value with a literal bound, where `<=` and `<` differ only on the bound. The probes reached it by a numeric hunt down to the last ulps. The pins replace `identify`'s one normal-equation `np.linalg.solve` with a test double returning a vector of dyadic floats, so the guard reads the bound exactly on any BLAS build. Everything after the solve is production code, and the pin fails if `identify` never reaches the solve. `56294c2224449394` (`_valve_regulates`) and `822c0c6477ed703e`, `a23ed12204379870` (`_unadoptable`) supply the held tank state or the declared half-width the same way their probes do, restored in `finally`.
- Float-only probes. `84372c0eb1502d14`, `20f72103eda78713` and `4eeb366191982f92` moved the fit by about 1e-5 relative in their probes; each pin uses a nearby input where the patch flips a discrete outcome instead ("sensor noise dominates the excursion" against completed). `291748b42a54c1f6` pins `_lm_solve` refusing an uphill step (returned cost not above the starting cost). `5654f855fcc27724` pins a confidence of exactly 0.0 where the drift's span exceeds the corrected excursion (0.133 under the patch). `aa6d264aa0411bcd` uses 7 samples leaving exactly 5 rows, since its probe's 6-sample input is `95090bc58c6535b2`'s case.
- Bounded runs. Under `5104733df3085998` a full `identify_slab` fit runs unbounded, so its pin calls `_lm_solve` directly, as the probe's first arm does. `ae8f84354933d191` drives `identify_slab` on a zero UA prior with `_lm_solve` replaced by a recorder that evaluates the three seeds' residuals and stops, so no sibling patch can make it run past the guard_pins budget.
- Two-state c_r/c_s siblings: `ThermalParameters.__post_init__` floors both masses at 0.1, so the sibling pins write 1e-9 to the attribute after construction, which the class does not stop; the null (the same plant before the write) is identifiable.

## Head

`08d8baeb4a9571d2221268492c5cefcbb0bc59aa`, on merge base `da9dee363da26fbce2711517275e13be426ffbda` (origin/main when measured, 2026-11-30 UTC). The pins and spec are unchanged since `6b28862521`, where the mutation runs below were taken; `08d8baeb4a` adds only the ledger rows.

## Mutation proof

`bash dev/audit/rounds/round11/D3/pins-sysid/run.sh` at `6b28862521` (a git-archive copy of HEAD, NULL mutant first): `SURVIVED NULL`, then `KILLED` for all 62 entries (56 keys, 6 siblings), rc 0.

Each spec entry is one finding's patch re-located at main by its text, inside the finding's enclosing function (`D3-FOLD.json`'s `fn`); where the text occurs elsewhere in the file, `old` is widened by neighbouring lines until it occurs once.

Per site, a scratch driver applied every inventory site of the 45 anchors (63 sites) to a git-archive copy of `6b28862521`, purged `__pycache__`, ran `tests/guard_pins.py` with `PYTHONDONTWRITEBYTECODE=1` and kept its FAIL lines: 62 sites exit 1, and every FAIL line under every patch is a `R11-D3-PINS-sysid` check, so no pre-existing guard_pins check kills any key. The one exit 0 is the equivalent `f030484a` twin. Sibling pins that also fail under another key's patch: under `95090bc58c6535b2`, `505422349a01c3ff`'s and `7dbbb95252ced538`'s; under `aa6d264aa0411bcd`, `95090bc58c6535b2`'s and `7dbbb95252ced538`'s; under `b8d5ec03e8eba5c7`, `505422349a01c3ff`'s; under `501a5e7cda702183`, `5654f855fcc27724`'s; under `d203230963349f60`, `6cfdb101dc87a6ea`'s; `b4f7503c6959449d` and `f6016f6adb9683a8` share one pin. Every other patch fails its own pin alone.

The ledger's own mutant: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor "<anchor>" --scripts tests/guard_pins.py --jobs 2` for each of the 45 anchors at `6b28862521`: 62 sites `killed by tests/guard_pins.py`, 1 `LIVES` (`sysid.py:2041 CMP_BOUND`, the equivalent twin), each run's null control `NULL_COMMENT` surviving.

Failing-first order: each part's pins were written against `mutant_run.py` on that part's own spec, a pin passing unpatched and failing under its patch before the part was handed in. The six siblings were written after the per-site run above showed them alive at `f8e7772d7b`, and each fails under its own patch at `6b28862521`.

## Null control

- On the unedited tree every `mutant_run.py` NULL run SURVIVED. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head: `ALL 216 GUARD PIN CHECKS PASSED`; at the merge base `ALL 155 GUARD PIN CHECKS PASSED`. The 61 added names are the 56 keys' checks and 5 sibling checks (one covers both `_slab_refusal` upper edges).
- The judges' probes were re-run at the merge base from the wave's export (`dev/audit/rounds/round11/D3/s1/wave/<box>/probes/probe_<key>.py` at a826f55f8c, boxes D3-g32 to D3-g39), in a detached scratch worktree. Adapted, and nothing else: the baseline SHA pinned in each box's loader to the merge base; line-number anchors re-located by patch text inside the finding's enclosing function; `SysIdConfig(enabled=True, ...)` to `SysIdConfig(...)` (ADR-003 moved `enabled` to `arm`); `adoption_decision(result, params)` and `slab_mode_identifiability(params)` at their main signatures. Every one of the 56 keys' probes moves its number at the merge base, and every probe that prints a null arm holds it. `8840eb67a646cd97`'s probe cannot apply at the base (its `return None` text recurs in `step`), and it is one of the six deferred.

## Figures

- The re-location: `python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json da9dee363da26fbce2711517275e13be426ffbda --group R11-D3-PINS-sysid --ids`, where `$EXPORT` is `git archive e8aefbb452` extracted (`d3_fnstate.py` sha1 12167cf457102840685558bc28c9c6833e3aae11, `D3-FOLD.json` sha1 25231ce450a8ddf169b7b56f7f6f3b05b6944900): `same 26 changed 35 gone 0 module 1`. Every changed one was re-located by its patch text.
- The after-edge: the same script with `--between 14c2dbc9fb0451a71100fbf8ee16cf9c4015fdf4 0b3ed121557e82610a57abe2d3979d6921d5b0e9` (#3933's merge base with main and its head) prints `R11-D3-PINS-sysid: 6 conditions_met step`: the six keys of `## Forward-carry`.
- The mutation proof: `bash dev/audit/rounds/round11/D3/pins-sysid/run.sh` (above).
- The scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff da9dee363da26fbce2711517275e13be426ffbda --workdir "$D"` at the head: `MODE: SCOPED -- 3 script(s) run, 33 scoped out`, naming `tests/doc_claims.py`, `tests/entities.py` and `tests/guard_pins.py`. Each was run with `PYTHONPATH=tests/hastub` and exits 0 (`doc_claims.py`: ALL 445 checks PASSED), as do `tests/run.sh`'s `run_always` lines (`env_drift.py --claims-only origin/main`, `closure.py selftest`, `layout.py`, `harness_headers.py`).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED at the head.
- Architecture score: dS 0. No production file is touched (ADR-011, Consequences).

## Red checks

none

## Forward-carry

- The six findings in functions #3933 (R11-SEAM-learners part 2) rewrites, per the group's after-edge ("pins are derived after it lands"): `D3-wave-6e67f128730b3ecd`, `D3-wave-20e001c48fb19330` (`SystemIdentification.conditions_met`), `D3-wave-0baef4e86433b225`, `D3-wave-b3c0e51c511b2618`, `D3-wave-9dd0547496b091b0`, `D3-wave-8840eb67a646cd97` (`SystemIdentification.step`). Re-derive at that merge base with the plan's function-state enumerator (e8aefbb452, `--group R11-D3-PINS-sysid --ids`) and re-locate each by its patch text; the probes need the ports `## Null control` names, and `8840eb67a646cd97`'s `return None` needs its enclosing function to pick the occurrence. Carry: dismissed: the six stay in this group's own roster `findings` (R11-D3-PINS-sysid in `dev/programme/rosters/wave-r11-groups.json` on handoff/audit-r11-roster 576124696c), whose brief already derives them after R11-SEAM-learners lands, so no other stage receives them

## Friction

- fixer-step-2: unenforced: a ledger disposition covers every site under its anchor, so a killed wave key whose same-line twin is equivalent (`f030484a`: `44bb0ce0b258242c` killed, `sigma2 >= 0.0` equivalent) can carry neither a `killed_by` row (it would pin the twin) nor an `equivalent` triage (it would mislabel the kill); the anchor stays unpinned with its kill proven only here. Carry: dismissed: the anchor rule is the ledger's deliberate refusal to pin a survivor with its killed twin, and one site costs one unpinned count
