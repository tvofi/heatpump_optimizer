fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf
hpo-author[bot]
HOTFIX (owner item, 2026-12-18): after a Home Assistant restart the climate entity, and the card with it, stayed unavailable for about 22 minutes on a Raspberry-Pi-class host. It became available again 21 ms after the coordinator logged `Finished fetching heatpump_optimizer data in 808.448 seconds`, the first full refresh after the restart. The indoor reading was fresh minutes earlier. Field evidence from the reporting install: the indoor state was rewritten at startup with fresh timestamps, so a stale restored reading is ruled out and the freshness rule is unchanged. The predecessor seat's measurements stand (handoff-wip/r11-hotfix-climate-restored-reading-1218, BLOCKED.md).

**Cause.** The climate's availability is `last_update_success` and `reading_ok.upper_floor_temperature` of the published payload (`climate.py` `_available_flag`, `entity.py` flag gate). At setup the light first refresh (`_async_first_refresh_light`) read the indoor entity as `missing_entity`, because the sensor's integration was not set up yet, and published `reading_ok` false. The first full cycle (`_async_update_data`) re-read every input before its solve. Its payload, the only thing listeners see, was published only when `_async_update_data` returned, after `async_run_optimization` and actuation. So availability followed the solve's completion, not the reading. An input-return request landing during the solve is absorbed as a solve re-run (`solve_gate.absorb_request`, #1754) and published no earlier.

**Fix (solve gate seam, `solve_gate.py` "THE READS AHEAD").** In AUTO and ECONOMY, a cycle whose fresh reads change the published `reading_ok` publishes them before it solves: `solve_gate.reads_ahead(published, reading_ok)` decides, and the existing uncycled publish (`_publish_uncycled`) carries it. That publish now keeps the published first-solve marker (`solve_gate.keep_first_solve_marker`), because no plan lands on an uncycled publish. The card's startup loading state (R11-OWNER-CARD-STARTUP-LOADING) therefore keeps reading "calculating the first plan" until the solve's own payload, which carries no marker, replaces it. Reads that change no `reading_ok` flag publish nothing early, so a normal cycle publishes exactly as before. The fixed modes solve nothing and publish at their cycle's end, as before.

User-visible effect for the release notes: after a restart where a temperature sensor comes up after this integration, the climate entity and the card become available as soon as the next refresh reads the sensor, no longer only once the first plan has been solved.

Scope: an input that returns while the first solve is already running is still read only after that solve and its #1754 re-run, because the re-run re-solves without re-reading inputs. The field timeline (climate unavailable at +36 s, MPC from about +84 s) does not say when the indoor state reappeared. If it was present when the cycle's reads ran, just before the MPC, this fix makes the climate available then. Not measured by this seat, so not carried as a finding. Carry: dismissed: unmeasured scope limit, the relay routes it if the bundle shows the indoor state appeared after the cycle's reads

Alternatives considered:
- Availability following readable inputs directly (the climate reading the indoor entity's state itself). This would give the entity a second input path beside `InputReader`, the one owner of entity reads and their freshness guards (fixer.md step 17), and the card and the other `reading_ok` consumers (sensor, binary_sensor, battery) would still wait.
- A reads-only publish on every cycle before every solve. This costs zero logic statements, but every install would get one extra listener round and state write per cycle. That breaks the null control the brief asks for.
- A new coordinator.py helper holding the guard. This cost six lines of the coordinator span, and `max_class_loc`, `class_excess_loc` and `module_excess_loc` sit at zero headroom. Withdrawn; see Figures.

## Head

`5cb4b7f5bfd5ff28be8972e1d4d961980fe24a8f` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (the body file is not the live pull-request body), so prepr checked this head.

`5cb4b7f5bfd5ff28be8972e1d4d961980fe24a8f` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (the body file is not the live pull-request body), so prepr checked this head.

`8db4f0d7a8f1fe9ebd05d9c2a0515798aa613723` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

cb63c0c3c5e97eb05fe101b0bc2b9342cddee01b, base 88f91c73b84722dd7296e08ee3b7695c35e15279 (the dispatched base). At 2026-12-18T19:12Z origin/main was c98544d0236123eb73d1920b19c518d5f5190dc8; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so the head is not re-merged (the train re-proves it on main).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site>' --cmd 'python3 tests/manual_plan.py'` (with `PYTHONPATH=tests/hastub`), for each mutant `--list` draws on the production diff, at f696de0f:
- PROOF custom_components/heatpump_optimizer/coordinator.py:851 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/coordinator.py:851 STMT_DEL: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/coordinator.py:5991 GUARD_OFF: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/coordinator.py:5992 CALL_DEL: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/solve_gate.py:98 RETURN_DEL: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit

The guard (5991 `GUARD_OFF`) is killed by the reading-returns check. The marker keep (851 `LINE_REVERT`) is killed by "the early publish keeps the setup refresh's first-solve marker". `solve_gate.keep_first_solve_marker` was rewritten after f696de0f (explicit keys in place of a `type: ignore` that `tests/typing_ruler.py` refused: `FAIL type_ignores did not grow  [recorded 0, measured 1]`). Its sites, probed the same way after that rewrite (production unchanged since):
- PROOF custom_components/heatpump_optimizer/solve_gate.py:103 GUARD_OFF: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/solve_gate.py:104 RETURN_DEL: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/solve_gate.py:105 STMT_DEL: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit
103 and 104 first read `SURVIVED`: no check drove an early publish from a payload without the marker. The row "a steady cycle's dropped input publishes ahead, with no marker to keep" was added and kills both.
`PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 4 pinned, 0 left unpinned`; the four ledger files are committed.

## Null control

Production at the base, with this PR's test (commit 6305b358, the test alone): `PYTHONPATH=tests/hastub python3 tests/manual_plan.py` prints `FAIL the returned indoor reading is published before the solve runs  [at solve=[False] pushes=0]` and `1 of 156 manual plan checks FAILED`. While the slowed solve hook runs, the published payload still reads the indoor reading as unread, and nothing has been published. The same run's null-control row is `ok`: an install whose indoor sensor reads at setup publishes nothing before the solve, and the solve sees the light payload itself. That row stays `ok` at the head. So an install whose first refresh reads its inputs publishes byte-identically: same payloads, same count. No solve input changed, and `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/golden.py` printed `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`.

D12 matrix. The change reads only `reading_ok` (READING_SOURCES) and the control mode. Each row is a check in `test_reads_publish_before_slow_solve` (`tests/manual_plan.py`):
- Each of the 6 distinct input keys READING_SOURCES maps (indoor, lower floor, floor return and the slab it feeds, buffer tank, DHW, outdoor) in three states, checked by "every reading source (6) returning or dropping publishes ahead; unconfigured publishes nothing". The states: configured and absent at setup, then returning (publishes ahead, flags true); configured and reading at setup, then dropping to `unavailable` (publishes ahead, flags false); unconfigured (publishes nothing early). The census asserts it saw every key, and at least 6.
- Control mode: AUTO (the field case) and ECONOMY publish ahead. COMFORT, a fixed mode, solves nothing and publishes once at its cycle's end, as before. Checked by "economy publishes ahead; a fixed mode, which solves nothing, publishes once at its end".
- First-solve marker present (after the setup light refresh) is kept on the early publish, and absent from the cycle's own payload.
No other axis (secondary heat, mixing valve, emitters, zones, cooling) reaches the changed lines. They change neither `reading_ok` nor the mode branch.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: SCOPED -- 32 script(s) run, 11 scoped out`.
- Every script in `scope.run`, each `PYTHONPATH=tests/hastub` (with `GOLDEN_MODE=drift`), at 58374235, production as at f696de0f: 30 passed, among them `tests/entities.py` `ALL 3222 ENTITY CHECKS PASSED`, `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`, `tests/features_inputs.py` `ALL 144`, `tests/features_surface.py` `ALL 823`, `tests/doc_claims.py` `ALL 475 checks PASSED`, `tests/env_drift.py` `NO STALE FIXTURE: 5 committed fixture(s)`. Two were red, both repaired. `tests/typing_ruler.py` refused the type ignore; after the rewrite it prints `ALL 9 typing-ruler checks PASSED` and `ALL 12 typing-ruler source checks PASSED`. `tests/structure.py` exited 2 on `3 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, which was recorded (below).
- At the head: `PYTHONPATH=tests/hastub python3 tests/manual_plan.py` printed `ALL 159 manual plan checks PASSED`.
- `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/manual_plan.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (at f696de0f; 58374235 changes only tests).
- `python3 tests/structure.py` refused the first cut, with its `_publish_reads_ahead` helper: `FAIL class_excess_loc 16421 > 16415 (+6)`, `FAIL max_class_loc 7446 > 7445 (+1)`, `FAIL module_excess_loc 21516 > 21508 (+8)`. It was paid without a raise: the helper was withdrawn for a guarded call on the existing `_publish_uncycled`. The light path's #216 comment repeated the cycle wrapper's own and is now one line. The payment moved three rows down, re-recorded by `python3 tests/structure.py --record` with the rows in the commit message: `class_excess_loc` 16415 -> 16413, `max_class_loc` 7445 -> 7443, `module_excess_loc` 21508 -> 21506. No row rose.

## Architecture score

`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` printed `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2520->2521)`.
- `coord_footprint` 2520 -> 2521: the one added logic statement is the `if solve_gate.reads_ahead(...)` guard in `_async_update_data`. The publish under it is delegation, and the decision itself is in `solve_gate`. Payments tried: a coordinator.py helper (the same statement plus six span lines, refused by the ratchet); folding the guard into `_publish_uncycled` (the same statement, inside a function the coordinator is handed); an unconditional publish before every solve (zero statements, but an extra state write per cycle on every install, against the null control).

## Red checks

- `prelude` and `tests / nightly-status`: runs starved or failed on a GitHub connect error (CI queue starved, owner ruling 2026-12-10); the cloud CI stand-in ciproxy/4350-8db4f0d7 reads VERDICT: PASS. The diff touches no nightly-status REPORTER_INPUTS, so neither red is owed by this pull request.

## Unpinned sites

- `solve_gate.reads_ahead`'s `published is not None` arm: `coord.data` is None only before any refresh succeeded. A failed setup-time refresh fails setup (`async_config_entry_first_refresh`), so no cycle runs with it. No mutant `--list` draws it; the hand mutant (arm removed) is unreachable by every cycle the suite drives. Disposition: value check by construction, no triage.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


