R11-OWNER-STEP-KICK part 2 (part 1 merged as #3883, b0a4ae22). It builds the group's five open carries on roster `handoff/audit-r11-roster` f7302c1c, under the approved design `design/R11-OWNER-STEP-KICK` 09fecb1b (rev 3).

**Leg R, carry c0547df3.** Leg R (design section 4) replays each swap's first write twice from the inputs the arbiter mapped: once with today's floor and once with the settled one. Part 1 carried it because a diagnostics download does not hold those inputs. This PR adds the inputs, and the harness replays them:
- `flow_anchor.SwapLog` keeps a row for each space pass in a swap's settle span, and for the first such pass after it. A row holds the pass record's write and its map inputs (level, band, ceiling, gate, live inlet), the swap time and the remembered space inlet the anchor read.
- `pump_arbiter._note_pass` gives the log every Control pass, through the same gate as the write (`_settle`). So a return target or an experiment step logs nothing (I4, I6), and neither does a frost hold's pass, which is recorded idle.
- `diagnostics._VIEWS` carries the log as `swap_passes`. That puts it in the download's `hpo-debug/1` bundle under `diagnostics`.
- `dev/audit/harnesses/r11_owner_step_kick.py --bundle` replays the log where a bundle has one (the `log_` lines). Its fidelity check compares the settled recompute with the logged write, because the install that logged it runs the settle. I2 is checked on the first logged pass after the span.

The harness's series replay also had a defect, fixed here. It read the step level from the cycle rows. At a swap, the latest cycle row is the previous step's hot-water row, written minutes after the swap, with level 0. A non-positive level maps the ceiling whatever the floor (`flow_setpoint_for_level`), so a kick matched the "before" recompute by construction: 13 of the owner's 17 swaps counted as replayable fidelity hits (Figures). A non-positive cycle level is now no replay.

**T11, carries c22c0c0e, 3bb11bf7 and ba8f0ab3.** #3882 built the pin in 988be6a450 (check "frost hold T11": the frost entry stamps `swap_at` and writes the hold floor). This PR extends that check: the held pass, recorded idle, is in no swap log, so no replay row carries the hold's write.

## Head

`01950573b3a19be9e5a1393585150e2dddce8c72` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/3970.md`. The authored code head is `15355ba3d297e262309509e524ff3d66a850a668`.

`9a4db2ada081a7128ef6d0e0b09d23d05c368e06` merges origin/main `456613c0cf` into the authored code head `15355ba3d297e262309509e524ff3d66a850a668` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`15355ba3d297e262309509e524ff3d66a850a668` (two commits on `origin/main` b34a7a2386, the merge base). `git merge-tree --write-tree origin/main HEAD` exits 0 against origin/main `456613c0cf`, read 2026-11-29 17:05 UTC; the three files main changed since the merge base are none this diff touches.

## Mutation proof

Each mutant was applied in a scratch worktree at the head. The block holding its check was run with `tools/audit/seat/features_block.py`: the STEP-KICK block starts at `# --- R11-OWNER-STEP-KICK: the step-start kick` and ends at `# --- R11-SEAM-learners: one freeze predicate`; the T11 block starts at `# T11, the design's frost-entry carry` and ends at `# A switch-on into a hold leads with the hold's mode`. Each block ran with its prelude from `--emit-prelude`. The file was then restored. Driver: `mutants.sh` (scratch).

| mutant | line | block | result |
|---|---|---|---|
| M1 | `pump_arbiter._note_pass`: the `held.swaps.take(...)` line deleted | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` |
| M2 | `SwapLog.take`: `_within(swap, rec.at, 2 * settle)` to `settle` (no pass past the span) | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` |
| M3 | `SwapLog.take`: the `self.tailed` guard deleted (every pass to twice the span) | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` |
| M4 | `SwapLog.take`: `or rec.duty not in SPACE_DUTIES` deleted | T11 | rc 1, `FAIL frost hold T11: ...` |
| M5 | `_note_pass`: `_settle(held, inp)` to `held.served` (the I4/I6 gate skipped) | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` (the return target logs) |
| M6 | `diagnostics._VIEWS`: the `swap_passes` row deleted | STEP-KICK | rc 1, `KeyError: 'swap_passes'` in the swap-log check |
| M7 | `SWAP_LOG_ROWS = 192` to `193` | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` (193 rows kept) |
| M8 | `SwapLog.take`: `2 * settle` to `3 * settle` | STEP-KICK | rc 1, `FAIL STEP-KICK swap log: ...` (the lone pass at 2.5 spans logs) |

The harness's `level <= 0.0` guard is under `dev/`, outside the suite's mutant draw. `origin/main`'s harness has no such guard and reads `replayable=17 fidelity_hits=13` on the owner's bundle (Null control). The head reads `replayable=4`.

M7 and M8 are the survivors prepr's diff-mutant draw found at the first commit (caaf096d61), with `round(value, 3)` to `4` in `_cell`. The second commit kills both: the swap-log check drives a `SwapLog` through 33 hourly swaps of six passes, then a lone pass at 2.5 settle spans, and expects the last 32 swaps (192 rows, the oldest at swap 1) and no tail row. It also drops `_cell`'s rounding, so a row carries the record's own floats and that site is gone.

At the head both blocks pass: `ALL 13 FEATURES BLOCK PASSED` (STEP-KICK) and `ALL 1 FEATURES BLOCK PASSED` (T11).

## Null control

At `origin/main` production with this head's `tests/features.py` (scratch worktree `stepkick-base`), both blocks fail on `AttributeError: 'ArbiterState' object has no attribute 'swaps'`. That is the failing test first. In the same run, the STEP-KICK block's earlier checks (T1 to T9, the I1/I2 census on its one product loop, end to end) all print `ok` against main's production, so the census rewrite keeps its cells (`_sk_cells == 7 * 4 * 3 * 6 * 6`).

The harness at `origin/main` on the owner's latest private bundle (14, which predates this log) prints `replayable=17 fidelity_hits=13 hot_inlet_after=13`. At the head it prints `replayable=4 fidelity_hits=0 fidelity_ok=False leg_r_pass=False`, with no `log_` lines because that bundle has no `swap_passes`. Leg R is void on every bundle downloaded so far. It needs a bundle downloaded after this part deploys, which is also leg S's bundle (owner soak, accepted 2026-11-22).

## Figures

- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_step_kick.py` (the synthetic self-test, seed 3881, 4 days) prints every `EXPECTED RESULT` line in the header. The new log arm reads `log_swaps=88 log_replayable=88 log_fidelity_hits=88 log_hot_inlet_before=40 log_hot_inlet_after=0 log_i1_violations=0 log_i2_violations=0 log_leg_r_pass=True`. Its two perturbations read `log_perturb_anchor_delta=5`: setting 5 kicked swaps' remembered inlet to their hot live inlet removes the anchor, and `log_hot_inlet_after` rises by exactly 5. They also read `log_perturb_write_fidelity_delta=-5`: raising 5 logged first writes by 2 K drops fidelity by exactly 5. The series arm's lines are unchanged from `origin/main`.
- The same command with `--bundle <owner bundle 14>` (private, never committed, counts only) gives `swaps=17 hot_inlet=13 other=2 none=2` at both ends; `replayable` 17 at `origin/main` and 4 at the head; `fidelity_hits` 13 and 0. The 13 rows that drop out are the 13 `hot_inlet` swaps, whose first write fell under a cycle row of `action_kw` 0.0 (`hot_water`). No recorded series holds the level the arbiter mapped at those swaps.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED after `--record`. `module_excess_loc` went from 21598 to 21597 (`pump_arbiter.py` 2363 to 2362 lines: +2 for the field and the call, -3 from reflowing `_flow_target`'s ragged docstring paragraph and shortening `_map_inputs`' settle sentence). No other row moved. The reason is in the commit message.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py` stays at 105810 lines. The new check and the T11 extension (+14) are paid by the I1/I2 census as one `itertools.product` loop (-5), the unused `_SK_MAX_AGE`, one import line, three shorter comments and `_sk_e2e`'s later passes in one comprehension. The second commit's survivor kills (+6) are paid in `_sk_e2e` (`held` and `t_a` bound in place, a comment onto its line) and by packing the check's description and condition lines.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`. The first cut read `computed_attr_access 27 -> 28` (a `getattr(rec, name)` over a field list). The row is now built from named attributes, and that is the score above.
- Gate scope: `python3 tests/closure.py select --diff b34a7a2386 --workdir D` prints `MODE: SCOPED -- 25 script(s) run, 10 scoped out.` The full scoped `tests/run.sh` was not run here: the first attempt stopped on `No space left on device` on a shared seat host, and the remaining run is left to CI. Run by hand at caaf096d61: `tests/doc_claims.py` rc 0, `ALL 445 checks PASSED`. The rest of the subset was stopped unfinished under the heavy-seat ticket rule (entities.py had run over an hour). The two blocks that hold this diff's checks pass at the head (above).
- `tools/pr/prepr.sh` (scoped, `PREPR_SKIP_CLOSURES=1`) at caaf096d61: every arm ok except three. `diff mutants` found the survivors fixed above. `unpinned sites` and `pr-body` asked for the two sections below. `self-test` failed 4 of 576: three are the reds-arm fixtures (`an ancestry no commit of which carries any check run skips`, its skip line, and `reds_arm refuses a body that leaves an ancestry red unanswered`). They test `tools/pr/prepr.sh` itself, which this diff does not touch. `ci predict` at the head: `no closures, fast, governance or instrument red predicted`, and 5 unpinned sites.
- At the head 15355ba3d2: `structure.py` STRUCTURE RATCHET PASSED, features freeze HOLDS at 105810, archscore `dS +0.0000 NULL`, and the harness self-test prints all 30 `EXPECTED RESULT` values.

## Red checks

- `mutation` at 15355ba3d2: red by construction on the 5 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

Each is killed by the two blocks of `tests/features.py` that `mutant_cmd.sh` runs: prepr's diff-mutant draw at caaf096d61 drove that command and named only the three survivors fixed above. Pins are owed to `mutation-autofix` after the push: unmeasured by `--pin-killed` here.

- `custom_components/heatpump_optimizer/flow_anchor.py:83 CONST`: killed by `STEP-KICK swap log` (M7); pinned by `mutation-autofix`, unmeasured.
- `custom_components/heatpump_optimizer/flow_anchor.py:187 GUARD_OFF`: killed in prepr's diff-mutant draw (at caaf096d61, line 189); pinned by `mutation-autofix`, unmeasured.
- `custom_components/heatpump_optimizer/flow_anchor.py:189 GUARD_OFF`: killed in prepr's diff-mutant draw (at caaf096d61, line 191); pinned by `mutation-autofix`, unmeasured.
- `custom_components/heatpump_optimizer/flow_anchor.py:190 GUARD_OFF`: killed in prepr's diff-mutant draw (at caaf096d61, line 192) and by M3; pinned by `mutation-autofix`, unmeasured.
- `custom_components/heatpump_optimizer/flow_anchor.py:206 RETURN_DEL`: killed in prepr's diff-mutant draw (at caaf096d61, line 208); pinned by `mutation-autofix`, unmeasured.

## Forward-carry

- Carry 0, c0547df3 (Leg R, Leg S): leg R is built here: the swap log, its diagnostics row and the harness's log replay. The run on the owner's bundle is void until a bundle carries `swap_passes`: the harness header and `docs/configuration.md` say where the log is, and leg S, the owner's post-merge soak (accepted 2026-11-22), takes that bundle. Carry: dismissed: built here; leg S is the owner's soak (items c0547df3)
- Carry 1, Carry 2 and Carry 3, c22c0c0e, 3bb11bf7, ba8f0ab3 (T11, frost entry): #3882 built the pin in 988be6a450, and this PR extends it with the swap log's side (above). Carry: dismissed: built by #3882 and extended here (items c22c0c0e, 3bb11bf7, ba8f0ab3)
- Carry 4, f6ad2e1b (two fixer seats built part 1): a record of part 1's cost. All four heads are ancestors of the merged code, so there is nothing to build or port. Carry: dismissed: a cost record with nothing to build (items f6ad2e1b)

## Friction

- local-instrument: cost: `features_block.py --emit-prelude` re-runs the block once per missing name, which took about 20 minutes each for the T11 and STEP-KICK blocks on this seat. The preludes were emitted once and reused for the head, base and mutant runs. Carry: dismissed: a one-off seat cost, no defect
- local-instrument: cost: `tools/pr/prepr.sh --self-test` failed 4 of 576 on this seat at caaf096d61, three of them the reds-arm fixtures (Figures); this diff does not touch `tools/`, and the failure was sent to the coordinator. Carry: dismissed: outside this group's seam, reported to the coordinator

