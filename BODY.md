Tests-only pins for the actuation seam's full-gate survivors (class I1, #3755), judged in `dev/audit/rounds/round11/D3/wave-judge/JUDGE.json` at a826f55f8c. 20 of the group's 23 findings are pinned. Each pin drives the production method its judge's probe drives, with the probe's discriminating input, and asserts the unpatched outcome. It fails under the finding's one-line patch and passes without it. The other 3 are non-findings at this base, returned to the judge below. No file under `custom_components/` is edited.

Part of #3915. All 23 of its keys are dispositioned here; the roster lists it under this group's `issues`, not `fixes`.

Pin home follows ADR-011 decision 2 (`dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md` at e8aefbb452): `tests/guard_pins.py`, whose recorded closure reaches `coordinator.py`. The seam's checks of the same behaviour live in the frozen `tests/features.py`, so pinning there would raise its manifest.
- `tests/guard_pins.py`: one `R11-D3-PINS-actuation` block. Each check is named `R11-D3-PINS-actuation <key8> <behaviour>`. The block reuses the cycle-reporting pins' `_crp_safe` wrapper (an exception reads as a failed pin) and their `_crp_coord` live coordinator over `tests/harness`' fakes.
- `tests/mutation_ledger/killed_by/coordinator.py/`: one row per anchor of the 23 keys, written with `tests/mutation_table.py`'s own `inventory`, `ledger_relpath` and `row_text` after an `--anchor` drive of each. There are 20 rows for `tests/guard_pins.py`, one for `tests/features_plan.py` (`7573e9fc`) and one for `tests/cycle_lane.py` (`9f0fd699`). Two of them existed and were wrong: `a550a1f3` and `7573e9fc` named `tests/features.py`, which no longer kills either (`## Null control`). `D3-wave-466c95cb8978ea1d` gets no row: its patch is equivalent at this base. `mutation_table.py --normalize` leaves every row byte-identical.
- `dev/audit/rounds/round11/D3/pins-actuation/`:
  - `guard_pins.json`: the 20 patches.
  - `run.sh`: drives `guard_pins.json` through `tools/audit/seat/mutant_run.py`.
  - `port_probes.py`: re-runs the 7 probes whose anchors moved. Their methods were rewritten by R11-SEAM-actuation-writes, so each probe runs on the pins' rigs, unpatched method against patched, with a null arm per key.
- `tests/closures.json`: `run.sh` and `port_probes.py` join `tests/harness_headers.py`'s `inert_reads`, as the other D3 pin groups' `run.sh` did.

Non-findings at this base (ADR-011 decision 4: no pin):
- `D3-wave-466c95cb8978ea1d` (`_command_valve_target`, `if not entity_id:` to `if False:`): the probe's number no longer moves. At main a missing write entity falls through to the `delivers_to` refusal, which logs no WARNING and writes nothing, so both arms give `(0 warnings, 0 calls)` for `None` and `""` (`port_probes.py`). The judge's WARNING came from the pre-rewrite tail.
- `D3-wave-420bcb8597761025` (`_command_frequency` CLAMP_DROP `7573e9fc`): killed by `tests/features_plan.py`'s check "a map answer above the configured maximum is written at the maximum", which landed after the wave baseline. The probe still moves (50.06 to 50.1 Hz, `port_probes.py`).
- `D3-wave-15456e64946920b5` (`_max_pump_rise`, `if capacity <= 1e-6:` to `if False:`): killed by `tests/cycle_lane.py`, whose plant has a zero-capacity tank. The patch raises `ZeroDivisionError` in the cycle and the script exits 1 (`UpdateFailed: Error updating data: division by zero`).

Departures from the probes' inputs, each disclosed in the pin's docstring:
- Pump pins put the switch entity in the fake state machine. Since the rewrite, `circulation.command` sends nothing to an entity Home Assistant would not deliver to, so the probes' bare `FakeHass` printed `none` for both arms.
- `_act_pin_20f57d1e` asserts the noon `turn_on`.
- `_act_pin_e880fd35` drives a live coordinator rather than a `SimpleNamespace`.
- `_act_pin_15456e64` and `_act_pin_420bcb85` are not built (non-findings).
- `69b933a6` and `94285425` scale `asyncio.wait`'s 5 s cap by 1/25 inside the pin, so the wedged-task case costs 0.2 s instead of 5 s. `async_shutdown` itself is unpatched.
- `1ee0ec89` asserts that doubling the hot-water tank's volume halves the rise bound, so no division is restated.

## Head

`74fdade0367a22f7d3d80d15b177d1acf6f6302c`: a merge of origin/main `9b6fd49b53faa61c752bdb8c3a2bbc3136b60619` (measured 2026-12-03 18:15 UTC) into the PR head `df31c7d8e383fe53bca4a95fc0b758c65394b4ca`, which GitHub read `DIRTY`. The one conflict, `tests/guard_pins.py`, was main's R11-D3-PINS-inputs block and this branch's actuation block, both appended after the sysid noise pins; both are kept whole and share the one closing brace. Control: the resolved file's top-level `def` names equal the union of the two sides' (473, none missing, none duplicated). `tests/closures.json` was resolved by the ledger merge driver. Earlier merges: `642f237f0e` (main `9efc23202f`) and `df31c7d8e3` (main `69c36b4448`) into `a7cab08725760747916a61aaefcc4506c9d02097`, with no change to the PR's own diff. The mutation runs below were taken at `79a93c4d1b`; `585d3b8ab0` adds only `port_probes.py` and its `inert_reads` line.

## Mutation proof

`bash dev/audit/rounds/round11/D3/pins-actuation/run.sh` at `79a93c4d1b` (a git-archive copy of HEAD, NULL mutant first): `SURVIVED NULL`, then `KILLED` for all 20 entries, rc 0.

Each spec entry is one finding's patch, re-located at main by its text inside the finding's enclosing function (`D3-FOLD.json`'s `fn`). Where the text occurs elsewhere in the file, `old` is widened by neighbouring lines until it occurs once. Three patches needed their text re-cut because the rewrite changed the line:
- `20f57d1e`: `scheduled = params.dhw_enabled and params.dhw_windows_active`.
- `420bcb85`: the clip inside `on_entity_grid(...)`.
- `375376c4`: the `return None` closing the `if probe.stale:` branch.

Per site: in a git-archive copy, each patch was applied in turn, `__pycache__` purged, `tests/guard_pins.py` run with `PYTHONDONTWRITEBYTECODE=1`, and its FAIL lines kept. Every patch exits 1, and every FAIL line under every patch is an `R11-D3-PINS-actuation` check, so no pre-existing guard_pins check kills any key. Some pins also fail under a sibling key's patch:

| patch | pins failing |
|---|---|
| `cd1d099e` | its own and `47350804`'s |
| `47350804` | its own and `cd1d099e`'s |
| `94285425` | its own and `69b933a6`'s |
| `bcf29016` | its own and `375376c4`'s |
| `375376c4` | its own and `bcf29016`'s |
| `4410da4e` | its own and `f11665aa`'s |

Every other patch fails its own pin alone.

The ledger's own mutant: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor "<anchor>" --scripts tests/guard_pins.py --jobs 1` for each of the 20 pinned anchors gives `killed by tests/guard_pins.py`, each run's null control `NULL_COMMENT` surviving. The same command reads:
- `--scripts tests/features_plan.py` on `7573e9fc`: `killed by tests/features_plan.py`.
- `--scripts tests/cycle_lane.py` on `9f0fd699`: `killed by tests/cycle_lane.py`.

Failing-first order: every pin was written and run on the unpatched tree, passing, before the spec drive. The drive printed `KILLED` for each, with the NULL run green.

## Null control

- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 407 GUARD PIN CHECKS PASSED` at the head and `ALL 387 GUARD PIN CHECKS PASSED` at the merge base (a git-archive copy). The 20 added names are the 20 pins.
- The judges' probes, re-run at the merge base:
  - 16 run unmodified from the wave's export (`dev/audit/rounds/round11/D3/s1/wave/<box>/probes/probe_<key>.py` at a826f55f8c, boxes D3-g01 to D3-g12), extracted into the tree so their repo-root search resolves. Each moves its number, and every arm it prints as a null or as an input that must not move is held (for `2699efc0` and `15456e64` those are the unmoved inputs: not configured, unavailable, a word, 20 °C; a capacity of 1.0000001e-6).
  - The other 7 fail at the base: an anchor asserted by line number (`e880fd35`, `420bcb85`), a re-cut line (`20f57d1e`), a probe crash (`466c95cb`), or a `none` from both arms (`cd1d099e`, `47350804`, `ad8a02e5`, the missing switch state). `port_probes.py` moves 6 of them, nulls held, and reads `466c95cb` flat.
- Existing checks under each patch:
  - `tests/features.py`, the slowest script whose recorded closure contains `coordinator.py`: all 22 patches (the 20 keys, `420bcb85` and `15456e64`) were run, each in a detached worktree at `ed3cc4c542` with the patch applied in place. Each printed `ALL 6461 FEATURE CHECKS PASSED`, as the unedited tree does. A git-archive copy cannot run it: `mutant_run.py`'s NULL reads KILLED, rc 3 (`## Friction`).
  - The ledger's two `tests/features.py` rows: `mutation_table.py --anchor "<anchor>" --scripts tests/features.py --jobs 1 --timeout 5000` prints `PIN NOT REPRODUCED ... pinned to tests/features.py, LIVES` for both `a550a1f3` and `7573e9fc`, null surviving. Both rows were recorded by `--pin-killed` on 2026-11-22 and 2026-11-27.
  - The other Python scripts whose recorded closure reaches `coordinator.py` were run once each at the merge base under a line tracer on `coordinator.py`. It recorded which of the 18 lines carrying the 20 traced keys each executed. The tracer does not follow a child process.
  - Executed some line: `block_duty`, `config_flow_steps`, `cycle_lane`, `finite_boundary`, `manual_plan`, `solar_alignment`, `boost_drift_replay` and `features`.
  - Executed none: `arch_score_head`, `boost_duration`, `debug_collect`, `deployment_shape`, `doc_claims`, `env_drift`, `golden`, `harness_headers`, `plan_view`, `structure`, `typing_ruler` and `wood_advisor`.
  - Not traced to completion: `entities`, `features_plan` and `features_surface`.
  - Each patch was then run against the behaviour scripts that executed its line, plus `features_plan` and `features_surface` for all. `20f57d1e` and `420bcb85`, whose lines were not in the traced set, ran against all nine. That makes 98 runs, the nine scripts green on the unedited tree first. Two were red: `420bcb85` under `features_plan` and `15456e64` under `cycle_lane`, the two non-findings. `tests/entities.py`, a governance checker of the tree's text and registries, was not driven per patch.

## Figures

- The re-location: `python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 --group R11-D3-PINS-actuation --ids`, where `$EXPORT` is `git archive e8aefbb452` extracted (`d3_fnstate.py` sha1 12167cf457102840685558bc28c9c6833e3aae11, `D3-FOLD.json` sha1 25231ce450a8ddf169b7b56f7f6f3b05b6944900): `same 14 changed 9 gone 0 module 0`. Every changed one was re-located by its patch text. The after-edges, R11-SEAM-actuation-writes (#3897) and R11-OWNER-FAULT-HOLD (#3872, #4003), are merged into this base.
- The mutation proof: `bash dev/audit/rounds/round11/D3/pins-actuation/run.sh` (above).
- The ported probes: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/pins-actuation/port_probes.py` at the head: 22 RESULT lines. 10 arms moved: `20f57d1e` 1, `cd1d099e` 2, `47350804` 2, `ad8a02e5` 2, `e880fd35` 2, `420bcb85` 1. 12 held: the 10 null arms and `466c95cb`'s two cases.
- The scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff 9b6fd49b53faa61c752bdb8c3a2bbc3136b60619 --workdir "$D"` at `74fdade036` prints `MODE: SCOPED -- 3 script(s) run, 35 scoped out`, naming `tests/doc_claims.py`, `tests/entities.py` and `tests/guard_pins.py`. Each was run with `PYTHONPATH=tests/hastub` and exits 0 (`ALL 449 checks PASSED`, `ALL 2856 ENTITY CHECKS PASSED`, `ALL 438 GUARD PIN CHECKS PASSED`). So do `tests/run.sh`'s `run_always` lines: `env_drift.py --claims-only origin/main` (`claims hygiene: origin/main ok`), `closure.py selftest` (`ALL 118 closure shrink pins PASSED`), `layout.py` (`layout self-test: ok`) and `harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`).
- `python3 tools/pr/ci_predict.py` at `74fdade036`: `no closures, fast, governance or instrument red predicted against 9b6fd49b53fa`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED at `74fdade036`.
- Architecture score: dS 0. No production file is touched (ADR-011, Consequences).

## Red checks

- `governance / policy-docs` (predicted at this head; no run exists yet): `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` at `585d3b8ab0` refuses one step only, the machinery ratchet: `FAIL target nonproduction_merges 452 <= 430 + band 5 (298 merge(s) past anchor b3831ff64eca, 48 down per 290)`. It comes from `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD`, with origin/main at `7c9ffb609d`.
  - Cause, main-side: `machinery_ratchet.py` reads `dev/governance/config/machinery_target_budgets.json` at a revision this branch shares with its merge base `5b5d86ff38`, where the anchor is `b3831ff64eca`. Main re-anchored it at `95e30c6d40` (cap 454) in #4012, merged after that base.
  - Control: the same command on an unpushed trial merge of origin/main `7c9ffb609d` into this head (`git merge-tree --write-tree origin/main HEAD` reports no conflict) prints `ok target nonproduction_merges 452 <= 454 + band 5 (3 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`.
  - This head is not merged with main (`fixer.md` step 6: no conflict, not `DIRTY`). The train's recarry of main clears it.
  - Cheaper detector: none owed by this diff. The refusal is a function of the base's age, and #4012 already landed the repair on main.
- `tests / nightly-status`: job 144002271664 at a7cab08725 prints `NIGHTLY FAILED: nightly-ha (stable), slow failed in the last verification dispatch` and exits 1; the red it reports is main's own dispatched run 46965669175 (head b622014; failing jobs `nightly-ha (stable)` 143765814637 and `slow` 143765815502), which this diff does not touch. Not owed: `nightly-status` grades main and is outside the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, and the red is one the branch inherits from main's run.
- `code-scanning alert 70 (py/overly-permissive-file)`: opened 2026-11-30 on main, at `tests/case_select.py` line 1368 (`os.chmod(q, 0o755)`), and still open on main at `69c36b4448`. This diff does not touch `tests/case_select.py` (`git diff --name-only $(git merge-base origin/main HEAD)...HEAD` lists no such path), so the alert is inherited from main and not reached by this change. Cheaper detector: none owed by this diff; the alert comes from the code-scanning run on main and is the owner's standing known-unrelated red.

## Forward-carry

- A `killed_by` row is not a kill at a later base. `a550a1f3` and `7573e9fc` named `tests/features.py`, which passes under both patches here (`mutation_table.py --anchor ... --scripts tests/features.py`: `PIN NOT REPRODUCED ... LIVES`). Reading the row alone, this group would have dropped two live survivors as non-findings. Before ruling a key a non-finding on a ledger row, a D3 pin group re-drives that anchor against the row's driver with `mutation_table.py --anchor "<anchor>" --scripts <driver>`. The control is the `NULL_COMMENT` surviving and the pin re-verification line, `reproduced` against `LIVES`. Re-measure at your own merge base. The precondition goes to the solver seam's remaining keys (R11-D3-PINS-solver-p3); R11-D3-PINS-inputs, which held it too, merged as #4024. Carry: #3920
- The three non-findings (`D3-wave-466c95cb8978ea1d`, `D3-wave-420bcb8597761025`, `D3-wave-15456e64946920b5`), with the measurement that rules each, are returned to the judge above, as ADR-011 decision 4 asks. Carry: dismissed: the judge's record is this body; no later stage's work changes

## Friction

- fixer-step-2: cost: `tools/audit/seat/mutant_run.py`'s default git-archive copy cannot run `tests/features.py` (its NULL reads `KILLED NULL`, rc 3, at `ed3cc4c542`). A features.py drive therefore needs a checkout (`--in-place`, or a worktree as here), at about 1300 s a run. Carry: dismissed: `--in-place` is the driver's documented arm for a command the copy cannot run, and the cause inside features.py was not established here
- carry-audit: unenforced: prepr's `carry targets` line lists this group's valid `Carry:` groups in their roster spelling (`R11-D3-PINS-inputs`, `R11-D3-PINS-solver-p3`), but `tools/audit/carry_audit.py`'s `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) matches no token with a lower-case letter. Such a marker reads `UNROUTED`, and the upper-cased spelling reads `BAD-DEST ... is not a group of the roster`, so both carries above route through the groups' issues. Carry: #3755
