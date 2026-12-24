fix: admit every learner sample through the one freeze predicate, and carry learned state with its sensor (R12-SEAM-learners-admission-F)

Main b3809bfe1ab79c8c7047722d811c40d2c723494a and the heads of #4914 and #4908 are merged in; the readings below were taken before those merges, at the base 197f4dc99ba65d067d8679bf2585fd6625947284 and at `184f5c22`. Shape: ADR-R12-005, `learning_freeze` is the one predicate. Every finding was measured again at that base; none was already cured.

| finding | reading at the base | at this head | null control |
|---|---|---|---|
| D7-s2-03, charging offsets and coupling share fold before the freeze | 24 contaminated samples over 8 signals (finder: 37 over its own list) | 0 | a clean interval, an open window, away, a room source and a source owning the tank teach all three |
| D14-s3-04, coupling anchor behind the pending gate | a rate spans 1.0 h after a gap, or is lost | 0.5 h always | no gap |
| D7-s2-02, buffer cooling not a store sample | 1 sample while a source charges it | 0 | clean interval 1 |
| D7-s2-05, frequency map ignores reasons | 4 of 4 ignored | 0 | clean interval, open window, room source fold |
| D7-s2-04, aperture on a dead solar sensor | 1 sample | 0 | fresh sensor 1 |
| D2-s3-03, envelope from an estimate | 1 sample | 0 | measured heat 1 |
| D2-s2-02, valved cap read at the space COP | 37.8806 % false shortfall | 0 % | direct plant 0 %; a pump at 60 % still capped 40 % down |
| D2-s2-02, hot-water intervals in the envelope | 31.7140 % false shortfall (own 15 cells) | 0 % | space intervals 0 % |
| D2-s3-04 and the hot-water lead, sensor swap | 25 of 26 sensor and evidence pairs kept | 0 kept | an unchanged install keeps all 15 |
| D17-s1-02, house learner beside an element | 0 of 5 samples, backup or booster | 5 of 5 | no element 5; an unnamed element, or both at once, 0 |
| D14-s3-11, COP notice prices a month too early | a cost after half an hour | no cost under a day of settled hours | from a day on, the ledger's own scale |
| D14-s2-82, restart drops the open day | 13 of 20 cells differ; finder's harness -0.2 K | 0 of 20; 0 K | no restart |
| D6-s1-83 and duty-learner-not-restored | 5 quantities survive a restore | 0 | the four restored quantities of the harness |

The lead on `DhwProfileLearner.payload` reproduces: profile, standby rate and draws all survived a changed tank sensor. It is built here. The survivor 39de6bac (`cost_accuracy`) has its test.

What changed, and what each choice replaced:

- **One new kind, `Sample.STORE`**, for the buffer and for the supply's lift over a charged store. `Sample.PLANT` was refused: since #4843 a source that owns hot water refuses it, which would stop the buffer learner for good on such an install.
- **The frequency map** asks for a metered sample and takes every reason. This reverses a check from #781 that let external heat fold. The finding rules for every reason, and a store heated from outside raises the condensing temperature and so the kW per Hz. The check now states the opposite.
- **A changed sensor** (indoor, lower floor, outdoor, supply, buffer, tank) drops the evidence fitted on it before it is parsed, from the store and from a snapshot. One table, `fabric_learning.SENSOR_LEARNERS`, names what each sensor feeds; it replaces the two-entry heat-loss table. The heat-loss pair keeps its own void path. An existing check used an outdoor swap as its null control; its null is now a comfort-weight edit. An unreadable id voids nothing.
- **An element the pump names** is split off the draw: what exceeds the plan's ask is the element's, and the backup heater's part replays at a COP of 1. Treating the whole draw as compressor heat, the finding's perturbation, was refused: it books the element's kilowatts at the pump's COP.
- **The solar gate** stops the aperture alone. Gating the house learner's dark intervals too was refused: a sensor that goes quiet at night would then stop the only intervals that learner uses.
- **The COP notice** has a second text without a cost, in every language.
- **A snapshot** never brings back the room source's stored heat or the curve learner's open day: both belong to the present.
- **The open day** moved into `CurveLearner`, which now owns its streak and the day that decides it. It is stored when its verdict changes, not on every lower reading.

Combination matrix (D12): one check drives 72 setups over zones, valve, tank, meter and room source through a save and a load, with an unchanged setup as the null. `tests/golden.py` in drift mode against the base reports no drift, so nothing is claimed. `Architecture score: dS +0.0157 IMPROVES` against the base.

Texts corrected with the behaviour: `docs/how-it-works.md`, `docs/configuration.md`, `README.md` (sensor changes, open window, envelope, COP notice). The statements "every learner" (D6-s1-83, D6-s11-14) and "the house learners keep running" (D17-s1-02) are now true as written.

Root cause for D14-s2-82: `N-restart` is barriered, and its barrier did not see this. State (c): the detector was followed and did not produce the result. It enumerates entity actions and `async_` setters, so it holds state a person sets. The open day is learned state that a cycle writes, with no setter to enumerate. No detector is added, under the round's instrument freeze; the check here pins this one seam.

Closes #4408
Closes #4410
Closes #4411
Closes #4436
Closes #4458
Closes #4719

## Head

e418c45ad1fb3ca828f1c48f082181d10790b838

Since `a0fcecb386756d1ebf08e13d0d79550722095b0c` no product file changes. New are:

- `tests/closures.json` and two recordings: `tests/features_actuation.py` reads `process_worker.py`, `tests/guard_pins.py` reads `silent_mode.py`, `tests/features_model.py` reads `strings.json`.
- `tools/audit/enumerate.py`: `d1-inputs` reads an `endswith` that takes a tuple; its self-test covers it.
- `tests/finite_boundary.py`: two mutants of `store.py` made `async_peek` loop for ever, so the script ended on its time limit and neither could be pinned. A store that waits 1000 times for one read now raises in that script, and four checks count the waits of a peek and a save. The script passes at `5bcef59e`: 164 checks, rc 0; only ledger rows follow.
- `tests/mutation_ledger`: 69 rows, one per site this batch adds; see `## Unpinned sites`.

`a0fcecb3` is `324ee832` with main `4230235afb` merged in, so that there is one merge base; no product file changed by that merge and the product line numbers below are unchanged.

324ee832aae81a54ce0133ea46cbb16ec9301b94

`324ee832` (`handoff/r12-batch-a`) is this change with the other heads of batch A merged on top, each at its reviewed head: #4908 `da253ec1`, #4914 `3fc2b8a5`, #4909 `30cde02f`, #4911 `e5f718e3`, #4913 `7b9f96e9`, entry-config-F `12d93629` and harn-d15 `a9e1556f`. Runs and figures named at an earlier head were measured there.

`ab86d4493bc50d3a1df6d2aaaa809ab3aca2e299`

#4908 is on main (`2b1b3b2912b093d75a15c836cec819531dc6226d`). #4914 (at `3fc2b8a5`), #4909, #4913, #4879, #4880, what follows #4911, entry-config-F and harn-d15 are part of this head and close with it.

Three commits on the reviewed head `184f5c2283d17344659b54954fbc5a0c40ae9d8a`. The head commit merges `3fc2b8a5` without a conflict. `23c22b5d99e97b1c280d581b64eeede94b135b33` records one structure row. `a9550790016dc8bfae8ddbca5d4df4d15cd515d7` merges main b3809bfe1ab79c8c7047722d811c40d2c723494a, which brings #4845. Changed by hand in that merge:

- `coordinator.py`, `_fold_flow_lift`, the only conflict: this branch's two gates stay, and `interval_space_heat_kw` gets the tank's capacity as its third argument, as #4845 passes it at every other caller.
- `tests/features_model.py`, `_la_unplanned`: the stub for `HeatEnergyMeter.unplanned_charge` accepts that argument.
- `docs/configuration.md` and `docs/how-it-works.md`: the sentence that a changed sensor resets every learner fitted on it names its one exception. A room heat source keeps its learned surface coefficient and decay time when the indoor sensor changes: `fabric_learning.SENSOR_LEARNERS` holds no room source entry, and `boost.restore_room_source` compares no sensor.

## Contained with no pull request of their own

- entry-config-F, reviewed at `12d93629de2db8c5a1e348295ec056c450e83476`, verdict on `probe/pre-entry-config-f-12d93629-local`. Its findings:

| Item | On main | Here |
|---|---|---|
| D6-s11-14/refused-reset-undo | a reset Home Assistant refuses leaves an undo point, which `restore_learned_snapshot` then applies over what was learned since | the undo point is written once the unload is accepted |
| D6-s6-13/fault-text-reset | a settings reset drops `heat_pump_fault_text_entities` | every entity list is kept, by the rule that keeps every entity slot |
| D17-s3-01 | a settings reset drops the tank coupling, the pump inlet and the hot-water exchanger | the three are kept |
| Lead 4, `room_record.py` | Home Assistant's stop drops up to 11 closed rows | the stop event saves them |
| D1-s2-72 | a declared instant in another spelling, a naive one read in another zone, and the room source's instants load ahead of the clock | each is held to the clock |
| D1-s2-73 | stored flags load the text `"false"` as true (the finding counts eight; seven are driven here through their four loaders) | anything but a boolean reads as absent, in every store |
| D1-s2-74 | a save from a second store object of the same key does not wait for the load | reads are tracked per key |
| D7-s3-04 | text and other non-lists load as sample windows | only a list of numbers in range loads |
| Review note (a) of #4897 | taking the in-flight mark off `async_peek` leaves the checks green | the reviewer's arm is a check |
| Review note (b) of #4897 | a cancelled read blocks later saves with a debug line only | the first save it blocks logs one WARNING |
| D1-s2-71 | does not reproduce: #4897 cured it. Future fault-log and draw-ceiling times load held to the clock, and a fault time of 1e14 s reads | pinned by a check, green at both ends |

- harn-d15, reviewed at `a9e1556fd8cd432f30b15adb318161e84975aa6d`, verdict on `probe/pre-harn-d15-replay-r2-a9e1556f-local`: three corrections to the D15 replay instruments (the release a restart gap leaves, the release and lifecycle per generated row, and the seed of a cut replay window). Its edit to `dev/governance/dimensions/D15.md` is the one under `## Approval`.

Neither carries a closing line of its own.

Not built here, of the findings planned for these groups:

- D10-s1-01 (remove the recalculation-interval option): waits for a ruling, since it takes a working setting away.
- D10-s1-04 (`register_backfill_runtime`): removed by R12-SEAM-config-validation, in the next batch.
- D10-s1-07 (the climate entity's unique id): unchanged. A change needs a migration for existing installs and waits for a ruling.

Ids of these groups without a published section stay open carries on the roster.

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 197f4dc99ba65d067d8679bf2585fd6625947284...HEAD --mutant '<below>' --cmd 'python3 tests/features_model.py'`, taken at 64b916d23cf2cfe1e6101aebd699fa7773acc864. The lines it names are unchanged since:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:5630 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D7-s2-02)
- `PROOF custom_components/heatpump_optimizer/learning_freeze.py:143 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D7-s2-02, D7-s2-03)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:9064 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D2-s2-02)

The same tool over the whole diff, with this branch's check block as the command: what survives is a docstring, an unused-import line, a return annotation, three `null=` declarations of the store and the triaged `1e-6` guard of `_capacity_caps`.

## Null control

The base 197f4dc99ba65d067d8679bf2585fd6625947284 with this branch's check block run on it statement by statement: 15 of the 19 checks that can run there fail, and what the base lacks reads as an error. The four that pass hold at the base too: the mutation survivor's test, the edge of the tracking gate, a draw short of the plan's hot water, and an unread duty-switch record. The D7-s2-03 and D7-s2-05 readings were taken there with this block before two function signatures changed.

Finder harnesses, from `handoff/audit-r12-catchup-d14-m3m4` and `handoff/audit-r12-catchup-d6-m2`:

- `curve_restart.py` (sha1 690d01d0c0f407237805fb30057ec55133bcb5d6): -0.200 K at the base. At the head it is ported to the learner's own fields (sha1 43ce6e59f79a0688f6de86591c9e992676998612): 0.000 K.
- `findings.py --only learners_not_restored` (sha1 cf66a3a07f3abb98037f85e9ef6d22253dd9e4ad): 5 at the base, 2 at the head. The 2 are the duty switch, which the harness fills without marking it read; an unread record is left out of a snapshot on purpose. With that one flag set (sha1 2714f5e87a0e58d18610d69bb567ee49e30d0084): 0.
- The harnesses of D2-s2-02, D2-s3-03, D2-s3-04, D7-s2-02, D7-s2-03, D7-s2-04, D7-s2-05, D14-s3-04 and D17-s1-02 are on no ref this seat found. Their rows above are this branch's own checks, run at both ends. The D2-s2-02 valve reading equals the finder's.

## Figures

At the head, 2026-12-24:

- this branch's section of `tests/features_model.py`, run alone: ALL 32 FEATURE CHECKS (MODEL SEAM) PASSED
- `python3 tests/closure.py no-copies`: exit 0
- `python3 tests/structure.py --record`: the rows the merge driver summed are the rows measured, so nothing is left to record: `class_excess_loc` 16162, `max_class_loc` 7298, `module_excess_loc` 21277; at 3fc2b8a5 they are recorded as 16168, 7315 and 21314
- the whole scripts are left to a cloud run and to CI

## Red checks

- `mutation` (`tests / mutation`): red at `a0fcecb3` for added sites without a row; all are pinned at this head. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`, about a minute.

No pull request run has graded this branch. The scoped gate was run at `184f5c22`, every script green, and not again after the merge; `tests/stress.py` and `tests/harness_headers.py`, which measure the machine, are left to CI.

Carried in from #4914, which this head contains; the answers are its own:

- `tests / mutation` at `7174152c`: red because the head was built before #4908's mutation pins (`da253ec1`); repaired by this merge. Cheaper detector: merging the lower pull request's newest head before the push.
Carried in from #4908's commits, which this head contains; the answers are #4908's own:

- `arch-score / arch-score` at `1a9285d3`: red because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. Cheaper detector: `tools/audit/archscore/gate.py` with the body, run before the push, a few minutes a head.
- `tests / mutation` at `1a9285d3`: added mutation sites unpinned, 559 against 539; `mutation-autofix` pins the killed ones, survivors go to the coordinator. Cheaper detector: `prepr.sh` step 6d, which names unpinned sites before the push.

- `tests / replay` at `a12036a4` (job 159264189784): 1 of 232 checks failed, `install-away.json: cycle_cost`, `loop_cpu_ratio` 0.2724 over its budget 0.2503. Read as runner noise. The ratio divides the loop's CPU time by a ruler timed on the same runner: here the loop took 22.6 ms and the ruler 82.9 ms, against 24.9 ms and 134.2 ms at `3333c944` (#4855's head), so the loop was not slower, the ruler was faster. Counted instead of timed, one install-away replay makes 2 077 225 Python calls on the loop thread at `3333c944` and 2 081 934 at `1a9285d3`, 0.23 % more (solver cut to one iteration at both; time inside numpy is not counted). No code change. Cheaper detector: that call count, `dev/audit/harnesses/r11_replay_loop_span.py`, which does not depend on the runner's speed.

- `tests / nightly-status` at `0437a8e4` (#4845's head, job 159275779820): it reports a failed nightly lane of main, not these changes, and is not a required check.

Carried in from #4845's commits, which this head contains; the answers are #4845's own:

- `tests / nightly-status` at `0437a8e4`: main's scheduled nightly run 51476353030 failed; it is not a required check and this change did not cause it.

Carried in from #4855's commits, which this head contains; the answers are #4855's own:

Carried in from #4907's commits, which this head contains; the answers are #4907's own:

Carried in from #4843's commits, which this head contains; the answers are #4843's own:

- `governance / wave-script` at `c0d43e053a` (job 159140921162): `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904
  repaired it. This head holds #4904, and the same check is green on main `7e94959a` (job 159154055304). The cheaper detector is the script itself, run locally.
- `gate` at `c0d43e053a` (job 159146400444): it aggregates that red and runs that were cancelled before a verdict, `governance / env-matrix` among them.
- `check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): refused this diff merged with main `7e94959a`; repaired as described under `## Head`. That command is
  the cheaper detector; it exists.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
Repair round 1: `tests/entities.py` caught `archscore.shared_inplace_writes` above its `ci_budgets.json` row on a draft of this repair, before any push. The seeding became a method of the class that owns the fields. No CI run exists at the new head.

- `tests / typing`: red on a commit of the batch below this head, not on this group's. Of the 11 commits in `origin/main..3a00e18d32`, the check ran on three and none failed: `3a00e18d32` and `8f4b36f271` success, `74a9878f59` cancelled. `tests/typing_ruler.py` exits 0 at `6acc8043fc`. The cheaper detector is that script, 23 s here, already in the scoped gate.

- `governance / policy-docs` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / closures` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51257626117`, at `3a00e18d32`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: `tests/class_ratchet.py` read N-stale-step-actuation 31 above its record of 30 before this merge. The cause was the enumerator, fixed by #4873, which this head now holds: the script exits 0 here with every count at its record.
- Repaired here, both red at `8f4b36f271` (run 51210915602) and green at main `c2f41ca8ac`:
  - `tests / fast (3.14, 2/4)`: `tests/entities.py` had 3 failures because `ComfortLearner.observe_quiet_period` was not in the N-confounded-learner census. It is registered as guarded.
  - `tests / fast (3.14, 3/4)`: N-silent-zero read 53 above 52. A setpoint override refused by a freeze now logs the reason instead of returning silently.
  - `tests / mutation`: 26 unpinned sites. All 26 are pinned here by `tests/mutation_table.py --pin-killed`, 0 left.
- Cheaper detector: `tests/class_ratchet.py` takes under a minute, and the fixer's scoped gate already names it. The first handoff did not list it.

- `pr-contract / pr-contract`: red at `1959104b71` (job 159182258617, a commit of #4859 that this head holds) because the body then did not name `governance / wave-script`; no code check. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body` with the red list, which answers in seconds.


`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. Main holds #4874's enumerator, and against it this head reads `P11` 19 against 19 and `N-swallowed-failure` 54 against 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of the pull request's history, from the batch once merged into it. At this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` repaired it there; the rebuild records the same entries again with the tool, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict. At this head, one pass on a four-core cloud box against main `d46b45d398`, is green: 136 of 136 checks, the whole-solve CPU median 1.109x of the baseline beside it.

`tests / mutation`: red before the review repair on sites with no ledger row; each now has one, and none is unpinned at this head. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

`check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): red on the earlier rebuild once merged with main, D5 seat `s2` over 4500 units; repaired by the seat move under `### What changes`. That command is the cheaper detector, it exists, and it answers in seconds.


- `arch-score / arch-score`: red at `b1ba6677b1` (job 159226021949) because the body had no line for `coord_footprint`; answered under `## Architecture score`, no code change. The cheaper detector exists: `python3 tools/audit/archscore/score.py --diff <merge base>` before the push names the metric, and it answers in minutes.

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `tests / closures` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: red on the class ratchet, `N-stale-step-actuation` seams=31 above 30 (#3764); the row `tests/class_ratchet.py` below answers it.
- `gate`: the aggregate. Job 158275950279 at `81019ef910` failed because run(s) 51231848083 and 51239601440 at that head were still being judged and their gate decides; its log names no failed lane. It has no cause of its own and no cheaper detector.
- `tests/class_ratchet.py`: was red at `2479d9c289`, `N-stale-step-actuation` 31 against its recorded 30 (#3764). The added row was `_freq_view`, which publishes a dict and writes to no device; the old enumerator joined calls by bare name. #4873 is now on main and resolves the receiver: at `638142e321df70fcb00cc6abe9baf4b22d3987e2` the class reads 26 at its recorded 26, and `python3 tests/class_ratchet.py` ends `failed=0`. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/ratchet.py --class N-stale-step-actuation` before the handoff.
- `tests / typing` (job `158180632437`, at `d78ba59519`): red on a commit of #4842 that the batch tree carries, one mypy error above the recorded 0. It is not this group's: the lane's pinned mypy passes on the base and on this head (`python tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED` at both). No cheaper detector is owed here.
- `tests / mutation`: was red on the 21 unpinned sites, which are now pinned in this diff. Cheaper detector: `tools/pr/ci_predict.py --only mutation`.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.


- `governance / wave-script` at `81a35b0c` and, below #4843, `1959104b` and `c0d43e05`: `UNRECORDED-BARRIER: N-instrument-locator`. Not raised by this change: it came from `main` with #4870, and #4904 repaired it there; this head holds #4904. The cheaper detector is the script itself, run locally.
- `gate` at `81a35b0c`: it aggregates that red and runs that were cancelled before a verdict. It has no cause of its own.
- Reds at commits of the pull requests below this one (#4843, #4859, #4907, #4855): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `tests / mutation` and `tests / mutation-autofix` at `ad1ea5dc9a`: the unpinned sites of finding 1, repaired here. The cheaper detector exists: `tools/pr/ci_predict.py` lists added unpinned sites before a handoff, and it lists none now.
- `tests / fast (3.14, 4/4)` at `ad1ea5dc9a`: `tests/class_ratchet.py`, N-swallowed-failure 56 over 54, inherited from main. Main repaired it in `0c3dbf01`, which this head contains; the script passes here. The same script runs locally before a handoff.
- `tests / closures` at `ad1ea5dc9a`: cancelled, no failing script named. No cheaper detector: the limit is the runner's.
- `gate` at `ad1ea5dc9a`: the aggregate of the above. It has no cause of its own.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: on `main` in `tests/entities.py`, on a line this pull request does not change. The template is rendered in a test and compared as text. No cheaper detector: the alert is CodeQL's own.


- `mutation`: the unpinned sites above, each killed by a check of this diff and pinned by `mutation-autofix`. No cheaper detector: `prepr.sh` step 6d already names them before the push.
- `tests / mutation` at 5d8cfe4d2524: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.


- `arch-score / arch-score`: red on the stack's rise above until those pull requests merge. The gate itself is the cheapest detector, about a minute; there is nothing of this diff to repair.
- Met on the way and repaired here: the typing census (`tests/typing_ruler.py`), the P2 owner registry (`tests/entities.py`), the ten-parameter line (`tests/arch_score_head.py`), the comment ratchet (`tests/doc_claims.py`) and the span-home rule (`dev/audit/harnesses/features_freeze.py`). Each is the cheapest check that reads its fact.
- `tests / mutation` at aed63bc06e27: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

Carried in from #4909, which this head contains; the answers are its own:

- Reds at commits of the pull requests below this one (#4843, #4907, #4855, #4845, #4880, #4879): `governance / wave-script`, `arch-score / arch-score`, `tests / fast (3.14, 2/4)`, `(3.14, 3/4)` and `(3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`, `tests / closures`. This head holds those pull requests' heads. Each red was repaired or answered there, under their own `## Red checks`; none is raised by this change. The cheaper detectors are named there.
- `tests / fast (3.14, 2/4)` at `c93e0369`: `tests/features_plan.py`, 1 of 378, "every live input the kept what-if half is built from re-solves it when it moves, and nothing else does (#4479)", raised by this change. See "The what-if census" below.
- `tests / nightly-status` at #4907's `8fefed0c` and `f57c2603`, #4855's `b1ba6677` and #4843's `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check.
- `gate` at those commits: the aggregate of the jobs above, or of runs cancelled before a verdict. It has no cause of its own and no cheaper detector.
- `tests / mutation`: red until `mutation-autofix` pins the 92 sites under `## Unpinned sites`; `tests/debug_collect.py` kills each in about 3 s. Cheaper detector: `tools/pr/ci_predict.py` names them before the push.

- `tests / replay` is red at `a0fcecb3` and owes no row: it is outside the set `merge_train.py owed-reds` prints. `install-away.json` read `loop_cpu_ratio` 0.2581 against 0.2503 on a runner of the faster kind. This batch does add work on the event loop, 0.39 % more Python calls than main `4230235a` in one replay of that fixture (0.0010 of the figure), part of it the step times for the humidity overlay in a house without Open-Meteo, which R12-SEAM-inputs-freshness-F removes.
- `tests / closures` at `a0fcecb3`: entries missing for `tests/features_actuation.py`, `tests/guard_pins.py` and `tests/features_model.py`, recorded at this head. `closures-autofix` ended in `skip-classifier-disagrees`, so no bot commit came. The cheaper detector exists: `tools/pr/ci_predict.py --only under-scoped`.
- `tests / mutation-pins` at `a0fcecb3`: `store.py:1241 BOOLOP` and `store.py:1367 GUARD_OFF` ended on the time limit; repaired as `## Head` says. No cheaper detector is owed: the lane is the measurement.

### The what-if census

- Cause: this change adds `raw_precipitation`, `raw_solar_radiation` and `grid_fee` to `ForecastArrays`. The census from #4872 moves every field of that tuple, one at a time, and wants the live half of a what-if solved again, unless the field is on its list of inputs no solve reads. The three were not on it. The two sides merged without a text conflict in `bdd0df73`, the first commit that holds both.
- The production code was right, and no what-if shown was stale. `ForecastArrays.series()` builds the solve's input and passes none of the three. The solve gets `precipitation`, `solar_radiation` and `prices` (the fee included), and `whatif.job_key` digests the whole built solve. Moving one of the three changes no solve, so the kept half is right to stay.
- Why three fields only the debug recorder reads are in `ForecastArrays`: they are captured at the same moment, from the same readings, as the solve's input, so a recorded row cannot describe another horizon than the one solved.
- Fix: the three join `_R12SC_UNREAD`. That list is asserted, not skipped: each row on it must solve nothing again. `precipitation`, `solar_radiation` and `prices` stay rows that must solve again. The mutation proof then showed that the `grid_fee` row could not fail: the census house has no grid fee, its series was empty, and moving an empty series changes nothing. The house now has a fee series, and the mover refuses an empty one. The alternative, leaving the three out of the census, lost: a later change that wires one into the solve would then go unseen.
- Mutation proof, the census section run alone on copies of `2aa0c6d0` with one production edit each:

| production edit | census |
|---|---|
| none (null control) | green: 360 rows, none wrong |
| the listed `grid_fee` added to the solve's prices | red: `horizon.grid_fee` solves again, wanted 0. Before the house had a fee series this edit left the census green |
| the listed `raw_solar_radiation` added to the solve's sun | red: `horizon.raw_solar_radiation` solves again, wanted 0 |
| a new field `raw_wind` on `ForecastArrays`, on no list (run at `dd31311c`) | red: `horizon.raw_wind` solves nothing again, wanted 1; 362 rows, so the field is driven without an edit to the census |
| the listed `raw_precipitation` added to the solve's precipitation | red: `horizon.raw_precipitation` solves again, wanted 0 |

- Process state (b): the process existed and was not followed. The gate's scope for a `coordinator.py` change names `tests/features_plan.py`, and `fixer.md` step 6 has it run again after a merge. After `bdd0df73` it was not run; the rest of the list was left to a cloud run and to CI.
- Cheaper detector: that same script on the merged tree before the push. It exists already, so nothing is built.
- `tests/features.py` reads 1 of 6487 failed in the cloud record of `c93e0369`. CI ran the same script at the same commit, in `fast (3.14, 3/4)`, and all 6487 passed. The record keeps the last 40 lines only and not the failing line, so its cause is not established; it is not a red of this head.
- `tests / mutation` at `b0c9bc5c`: 14 of the sites under `## Unpinned sites` were still without a record. The second `mutation-pins` run, on that commit, killed all 14 with `tests/debug_collect.py`; `mutation-autofix` then read `skip-not-allowed`, its loop guard against a second push. `ab8f1d38` carries those 12 pins (two of them cover two sites each), applied from that run's artifacts with `mutation_table.apply_pins`. Unpinned sites are now 539, the ratchet base's count. No cheaper detector is owed: it is the bot's own queue.

## Approval

Pending `@tvofi` approving review: the diff against main shows an edit to `dev/governance/dimensions/D15.md`, carried in by the harn-d15 and R12-EVAL-regret-installs (#4909) heads this head contains.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

None of this batch's own: all 69 sites it adds are pinned under `tests/mutation_ledger/killed_by`. No site survived. The records:

| shard | measured at | record |
|---|---|---|
| 1/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 2/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 3/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 4/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 5/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 6/12 | `a0fcecb3` | run 51584977117, copied to `handoff-wip/r12-pins-a0fcecb3-github` |
| 7/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s7` |
| 8/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s8` |
| 9/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s9` |
| 10/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s10` |
| 11/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s11` |
| 12/12 | `a0fcecb3` | `ciproxy/pins-a0fcecb3-s12` |
| `store.py:1241` | `5bcef59e` | `ciproxy/pins-5bcef59e-store` |
| `store.py:1367`, by hand | `5bcef59e` | `handoff-wip/r12-pins-5bcef59e-store1367` |

The triage of `_capacity_caps`' `max(compute_cop(...), 1e-6)` is re-keyed to the edited line, its reason unchanged. 23 pins whose lines are gone are deleted.
