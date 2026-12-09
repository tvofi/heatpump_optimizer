Mutation-test debt for `custom_components/heatpump_optimizer/sensor.py` (R11-MUTPIN-sensor), built as the approved design plans (`design/r11-mutpin-sensor` at 1c3e7482, `Design review: approve` at 060718f79b94). Test-only: no production line changes.

- Lands the 30 kills the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/sensor` of 1c07ebc107), applied with `mutation_table.apply_drained(<dir>, HEAD, drain_changed(<head>, HEAD))`; `drain_changed` does not list sensor.py, so all 30 rows were written unchanged. `git diff --stat 004f30d3f5 4ef23b9b -- custom_components/heatpump_optimizer/sensor.py` prints nothing: no site moved and none is out of scope.
- Kills 17 of the box's 19 survivors with new checks: 13 in `tests/entities.py` (one block, `# R11-MUTPIN-sensor: the entity-state behaviours`, appended before the close) and 4 in `tests/features_surface.py` (the Sensor-Gap Advisor helpers `_gap_energy_rate` / `_gap_probe_terms`, called directly). `tests/features.py` gets no line (frozen).
- Two survivors are triaged `equivalent` under `tests/mutation_ledger/survivor_triage/sensor.py/`: `DHWScheduleSensor.native_value RETURN_DEL 1eff6f8d` (line 1304: the deleted inner `return "no schedule"` falls to the next statement, `return "no schedule"`) and `SensorGapAdvisorSensor.native_value BOOLOP eb2894b7` (line 2973: `topology.rank_sensor_gaps` gives each configured row 0.0 and each row `max(0.0, …)` (`peak_miss_sek`, `outdoor_cop_miss_sek`, `dhw_coast_miss_sek`), sorted descending, so `empty and sek` and `empty or sek` give the same leading number; separating them needs a negative row, which production cannot produce).
- The design's optional conversion is taken: the `gap` row `_gap_energy_rate CMP_BOUND 6c88eaac` (line 2851) is now killed by `tests/features_surface.py` (recent 0.0 + current 5.0 → 5.0; the mutant keeps 0.0 and falls to the contract), its triage file deleted.
- 423 RAISE_DEL pins the `_WaitsForEvidenceMixin` contract: a subclass that does not override `_waiting_for` fails loud on `available` (NotImplementedError). The mixin is a base other code subclasses, so a subclass without the override is a reachable input, unlike the negative gap row rejected for 2973, which no production path can produce. The same check asserts every in-tree subclass (the census set `_wfe_classes`) overrides it.
- The 7 sensor.py rows of `tests/mutation_survivors.json` are retired; each anchor now has a disposition (6 RETURN_DEL rows in the drained `typing_ruler` pins, `PredictiveInsightSensor.native_value CMP_BOUND 27dd2bb8` the new 1383 kill).

**The 24 drained `killed_by: tests/typing_ruler.py` pins (a finding from the design, stated before handoff).** Each is a `return None`/`return {}` → `pass` (and `if TYPE_CHECKING:` → `if False:`) that `typing_ruler.py` kills only through its mypy census, i.e. with `HPO_TYPING_PYTHON` set to the pinned interpreter. With it unset, all 24 SURVIVE (figures below). CI's `typing` job runs the census; `tests / mutation` / `mutation-pins` set no such variable, so if they re-drive these pins they will read them alive. They are not re-triaged `equivalent`: a pinned grader does refuse each mutant. This matches the ledger's existing `typing_ruler` rows.

D12 combination matrix (no production change: unconfigured keys behave as before, goldens byte-identical by construction; every row below is a check in this diff):
- DHW present/absent: 1524/1537 driven on both `SpaceHeatingPlanSensor` and `DHWHeatingPlanSensor`.
- prices published/absent, contract price configured/unconfigured: 2822/2855/2851/2853 (four `_gap_energy_rate` arms).
- heat-pump power series present (idle and running samples): 2910.
- contract comparison configured/unconfigured: 2457 (unconfigured arm; the configured arm is the existing contract-comparison checks).
- solar diagnostics present/empty: 873.
- buffer, mixing valve, secondary heat, zones, cooling, emitters, control surface: not reached (no site reads them).

## Head

`cda4aff440f4718a29b3647e83404984cb869c1f` merges origin/main `11409a606b93b5972910688360c0a1b252dcc870` into `066dc0cbebf3800de68583bd774013a1733680fc`, measured 2026-12-09T08:32Z (UTC), by `git merge --no-commit origin/main` under the clone's configured merge drivers in a detached worktree (`remerge_main.sh` pushes the merged head to the pull request, which this seat does not; the head moves from `handoff/r11-mutpin-sensor-4149-conflict`). `git merge-tree --write-tree origin/main 066dc0cb` reported a content conflict in `tests/mutation_survivors.json` only; every other path merged without a hand edit (main's new `killed_by` ledger files and delivery records). `git diff --stat 066dc0cb cda4aff4 -- custom_components/ tests/features_surface.py tests/entities.py tests/typing_ruler.py` prints nothing: no production line and no pinning check moved, so every line number below holds.
- `tests/mutation_survivors.json`: resolved as a key-level three-way merge over the merge base `2d1d24a4` (a key either side deleted is deleted, a key either side added is added; keys changed on both sides: 0). This branch deleted the 16 sensor.py rows it pins; main's nightly kills deleted 16 other rows and added 47. Two of main's 47 are sensor.py rows recorded at `2d1d24a4`, before this branch's pins: `sensor.py:<module> GUARD_OFF e1433e05` and `sensor.py:CurrentPowerSensor.native_value RETURN_DEL d7923b87`. Both have a `tests/mutation_ledger/killed_by/sensor.py/` record this branch adds (`killed_by: tests/typing_ruler.py`), so they leave the list too. Rule for that set: every merged key with a matching `killed_by/<file>/<scope>.<KIND>.<digest>[~n].json` record; it printed those two plus `presets.py:derive GUARD_OFF c35136a7`, whose record is `~2` (a second occurrence, on main already), kept as main has it. Merged file: 244 keys, sorted, `json.dumps(indent=2, sort_keys=True)` byte-format equal to main's; `grep -c 'heatpump_optimizer/sensor.py:'` 0 (origin/main: 18).
- Survivor checks, `cd tests && for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 mutation_table.py --list $k; done`: `grep -c 'UNPINNED custom_components/heatpump_optimizer/sensor.py'` origin/main 48 → merged head 0; `grep -c UNPINNED` 759 → 711 (−48, only sensor.py moved). `python3 tests/mutation_table.py` (`PYTHONPATH=tests/hastub`): `MUTATION TABLE PASSED (empty scope)`.
- The two dropped rows re-driven: `cd tests && python3 mutation_table.py --anchor '<anchor>' --scripts tests/typing_ruler.py` (`HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python`), each `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced`, `killed by tests/typing_ruler.py` (sensor.py:63 GUARD_OFF, sensor.py:678 RETURN_DEL), null control `sensor.py:68 NULL_COMMENT survived tests/typing_ruler.py`.
- At `cda4aff4`, `PYTHONPATH=tests/hastub`: `closure.py select --diff 11409a60` prints `MODE: SCOPED -- 4 script(s) run, 36 scoped out`; `tests/entities.py` `ALL 2933 ENTITY CHECKS PASSED` (rc=0); `tests/features_surface.py` `ALL 577 FEATURE CHECKS (surface) PASSED`; `tests/doc_claims.py` `ALL 461 checks PASSED`; `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`; `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `env_drift.py --claims-only origin/main` `claims hygiene: origin/main ok`; `vacuous_probe.py --head HEAD --base 11409a60` `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

`066dc0cbebf3800de68583bd774013a1733680fc` merges the authored code head `f1d0971fcbe9fe29a330d61ae5a3e21655336ade` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`f1d0971fcbe9fe29a330d61ae5a3e21655336ade` merges origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` into `16a78e28fe0c1ba377f1864914ae9639a3ada47f`, measured 2026-12-09 (UTC). `git merge-tree --write-tree --name-only origin/main 16a78e28` reported content conflicts in two files; every other file merged without a hand edit (`tests/closures.json`, `tests/entities.py` by git and the repository's drivers).
- `tests/features_surface.py`: both sides appended a block before the closing `sys.exit(R.close(...))` (this branch `# R11-MUTPIN-sensor`, the `_gap_energy_rate` / `_gap_probe_terms` kills; main `# R11-MUTPIN-snapshots`, the snapshot ring's edges). Resolution: the union, this branch's block then main's, no line edited. Lines of each side's file missing from the merged one (`comm -23` of `sort -u`): `16a78e28` 0, `origin/main` 0.
- `tests/mutation_survivors.json`: this branch deleted the 7 sensor.py rows it pins; main, in the same span, carried them and added 9 more sensor.py survivor rows from later mutation runs (16 in all). Each of the 16 keys has a `tests/mutation_ledger/killed_by/sensor.py/<func>.<op>.<hash>.json` record this branch adds (checked key by key against the branch's added ledger files: 16 of 16 matched, 0 unmatched), so the resolution keeps this branch's side of the hunk (no sensor.py row) and main's rows everywhere else. `grep -c 'heatpump_optimizer/sensor.py:'` on the merged file: 0. Lines missing from the merged file: from `origin/main`, only those 16 sensor.py rows' lines; from `16a78e28`, only the 5 rows main itself retired outside the conflict (`drift.py:Cusum.update CMP_BOUND 6f85c405`, three `optimizer.py` rows, `sysid.py:SystemIdentification._size_step_power CLAMP_DROP 1d68a67f`). JSON valid, 215 keys, 0 duplicate, sorted.
- Conflict markers in both files: 0; `python3 -m py_compile tests/features_surface.py`: ok.
- At `f1d0971f`, `PYTHONPATH=tests/hastub`: `closure.py select` prints `MODE: SCOPED -- 4 script(s) run, 36 scoped out`; `tests/features_surface.py` `ALL 577 FEATURE CHECKS (surface) PASSED` (this file is a superset of both sides' versions, so it runs main's checks and this branch's); `tests/doc_claims.py` `ALL 461 checks PASSED`; `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`; `tests/entities.py` `ALL 2933 ENTITY CHECKS PASSED` (rc=0); `python3 tests/structure.py` `STRUCTURE RATCHET PASSED`; `vacuous_probe.py --head HEAD --base <merge-base>` `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

`16a78e28fe0c1ba377f1864914ae9639a3ada47f` merges origin/main `004cfc9296` into this PR's previous head. The merge conflicted in tests/features_surface.py (a sibling section appended by the main side); it was resolved by keeping both sides' additions (the two blocks are independent), and the budget file and closures were merged by the claimnotes/ledger driver. The reviewed code is otherwise unchanged.

`6aed4682018242dbfc4588c794082571679cae90` merges the authored code head `825f924da2277eefb4a0988555b590ebc27bc176` and then merges origin/main `356e7dca8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`825f924da2277eefb4a0988555b590ebc27bc176` is this PR's head: a merge of origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` into `ba62d6a9242fe7bb991c31cd4c553b4b6c0a356d`, measured 2026-12-07T06:51Z. `git merge-tree --write-tree origin/main ba62d6a924` reported a content conflict in `tests/features_surface.py` only: both sides appended a block before the closing `sys.exit(R.close(...))` (this branch `# R11-MUTPIN-sensor`, main `R.section("R11-MUTPIN-name-match ...")`). Resolution is the union, this branch's block then main's, with no line edited; `tests/closures.json` merged by the ledger driver (`closures.tests/features_surface.py: merged as a set (157 entries)`). No other file changed in the resolution; the PR's own code is as at `ba62d6a924`.

Union check: for each side, `git show <side>:tests/features_surface.py | sort -u` lines missing from the merged file's `sort -u` (`comm -23`): `ba62d6a924` 0, `origin/main` 0; a dropped line would print a non-zero count. `grep -c '^<<<<<<<\|^=======$\|^>>>>>>>'` on the merged file: 0. `python3 -m py_compile`: ok.

Scripts whose closure reads `tests/features_surface.py` (`tests/closures.json` `closures` entries listing it: `tests/doc_claims.py`, `tests/entities.py`, `tests/features_surface.py`), re-run at `825f924d` with `PYTHONPATH=tests/hastub`, plus `tests/harness_headers.py` which `closure.py select` also names (`MODE: SCOPED -- 4 script(s) run, 36 scoped out`):
- `tests/doc_claims.py`: `ALL 449 checks PASSED`.
- `tests/features_surface.py`: `ALL 516 FEATURE CHECKS (surface) PASSED`. Control, same command at each parent: origin/main `3deb75ef` 514, `ba62d6a924` 506 (base `4ef23b9b` 504, so the branch adds 2): 514 + 2 = 516, every check of both sides ran.
- `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `tests/entities.py`: `ALL 2906 ENTITY CHECKS PASSED` (rc=0; the `FAIL` lines in its log are its own self-tests' planted arms, e.g. `a6:list`, under a passing verdict).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`; `closure.py selftest`: `ALL 118 closure shrink pins PASSED`; `layout.py`: `layout self-test: ok`.
- `vacuous_probe.py --head HEAD --base <merge-base>`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

The figures below this section were measured at the authored handoff `72692578bd`; the merge changes none of the branch's lines.

## Mutation proof

Re-run at the merged head `cda4aff4`, same 19 sites, `mutant_run.py --spec <spec> --cmd <cmd>` (`PYTHONPATH=tests/hastub`), each spec entry the site's line mutated by its operator with the fewest surrounding lines that make `old` occur once. `--probe` refuses these sites (`is not a mutant this diff draws`): the diff adds no production line, so there is no drawn mutant to probe. `tests/features_surface.py`: `SURVIVED NULL`, `KILLED` 2822_CONST, 2855_GUARD_OFF, 2855_CMP_BOUND, 2910_CMP_BOUND, 2851_CMP_BOUND, 2853_CMP_BOUND. entities.py's block (a scratch runner executing entities.py's top-level statements through `DATA`, the `_wfe_classes` assignment and everything from `# R11-MUTPIN-sensor` to the close; unmutated `ALL 23 ENTITY CHECKS PASSED`): `SURVIVED NULL`, `KILLED` 480, 912, 925, 873 GUARD_OFF, 1383 CMP_BOUND, 1385 CMP_BOUND, 1385 GUARD_OFF, 1524, 1537, 2457, 2675, 2678 GUARD_OFF, 423 RAISE_DEL. 19 of 19 KILLED, line numbers unchanged.

As measured at the authored handoff:

The new checks, `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd <cmd>` (PYTHONPATH=tests/hastub), each mutant the site's own operator with enough context that `old` occurs once:

`tests/features_surface.py` (whole script), 6 mutants:
```
SURVIVED NULL
KILLED 2822_CONST
KILLED 2855_GUARD_OFF
KILLED 2855_CMP_BOUND
KILLED 2910_CMP_BOUND
KILLED 2851_CMP_BOUND
KILLED 2853_CMP_BOUND
```
`tests/entities.py`, 13 mutants. The whole script takes 978 s here, so the cmd is a scratch runner that executes entities.py's header (through `DATA`), the `_wfe_classes` census set, and the block from its marker to the close (the `features_block.py` method, for entities.py):
```
SURVIVED NULL
KILLED 480_GUARD_OFF
KILLED 912_GUARD_OFF
KILLED 925_GUARD_OFF
KILLED 873_GUARD_OFF
KILLED 1383_CMP_BOUND
KILLED 1385_CMP_BOUND
KILLED 1385_GUARD_OFF
KILLED 1524_GUARD_OFF
KILLED 1537_GUARD_OFF
KILLED 2457_GUARD_OFF
KILLED 2675_GUARD_OFF
KILLED 2678_GUARD_OFF
KILLED 423_RAISE_DEL
```
Each of the 19 kills was re-run by hand on a mutated archive copy and its only `FAIL` line is the `mutpin:` check written for that site (e.g. 480 → `FAIL mutpin: the solver status, next and last optimisation sensors publish the payload's own value ['not_run'…`; 2910 → `FAIL mutpin: a zero sample in the pump's power series is an idle hour…`; 423 → `FAIL mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError…`), no traceback: each fails for the reason the check states.

Alive before: the 19 are the box's `seats/sensor/survivors.txt`, measured SURVIVED against every closure driver at 004f30d3f5, where sensor.py is byte-identical to this base.

The 24 drained typing_ruler pins: `HPO_TYPING_PYTHON=<venv with tests/typing_ruler.py --print-requirements> mutant_run.py --spec <24 mutants> --cmd 'python3 tests/typing_ruler.py'` → `SURVIVED NULL`, 24 `KILLED`. The other 6 drained pins are the box's measurement (`seats/sensor/pins.json`, `drain.log`), not re-driven here.

## Null control

Each `mutant_run.py` run's NULL mutant (no edit) SURVIVED its command, so each kill is the edit's. Unmutated head: `tests/entities.py` `ALL 2903 ENTITY CHECKS PASSED` (rc=0, 978 s), `tests/features_surface.py` `ALL 506 FEATURE CHECKS (surface) PASSED` (base: 504), so every new check passes on the unmutated tree. For the typing pins the null control is the unset-census run: the same 24 mutants SURVIVE with `HPO_TYPING_PYTHON` unset, which is the CI-lane caveat stated above.

## Figures

- sensor.py unpinned sites, base 49 → head 0: `cd tests && for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 mutation_table.py --list $k; done | grep -c 'UNPINNED custom_components/heatpump_optimizer/sensor.py'`. The base reading of 49 is the count's own control (30 drained + 19 survivors, the box's `pins.json` and `survivors.txt`).
- All modules, same command with `grep -c UNPINNED`: base 982 → head 933 (−49, only sensor.py moved).
- Kill rate: 47 killed / 49 in scope; equivalent 2; gap 0. Sites in scope = the base's UNPINNED sensor.py rows of that command. Beside it, one `gap` triage outside the 49 (`_gap_energy_rate CMP_BOUND 6c88eaac`) converted to a kill.
- typing_ruler pins: 24 KILLED with `HPO_TYPING_PYTHON` set, 24 SURVIVED unset (`mutant_run.py --spec <24> --cmd 'python3 tests/typing_ruler.py'`, both runs `SURVIVED NULL`).
- Survivor register rows for sensor.py: `grep -c 'heatpump_optimizer/sensor.py:' tests/mutation_survivors.json` base 7 → head 0.
- Scope: `python3 tests/closure.py select --diff 4ef23b9b` prints `MODE: SCOPED -- 4 script(s) run, 36 scoped out`: `tests/entities.py` (2903 passed), `tests/features_surface.py` (506 passed), `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`, under the gate lease).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `tests / nightly-status` (job 147982821657, run 48209285151, at `066dc0cb`): main's nightly slow-lane red (#4183), not this branch's; it is not in the `merge_train.py owed-reds` set (`tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`), so no answer is owed and it blocks nothing.
- `tests / closures` (job 146116209154, run 47660049676, at `f62e5a0ff3`): step `Fail if tests/closures.json under-approximates` printed `UNDER-SCOPED: tests/features_surface.py really reads 1 file(s) the committed closure does not list: tests/hastub/homeassistant/components/sensor.py` and `1 closure(s) are stale`. Introduced by this branch, not inherited: `72692578bd` added `from heatpump_optimizer import sensor` to tests/features_surface.py (the `_gap_energy_rate` / `_gap_probe_terms` kills), and importing sensor.py loads the hastub's `homeassistant/components/sensor.py`. The features_surface.py closure lists that stub at `ba62d6a924` and not at `f62e5a0ff3` or origin/main (read from each ref's `tests/closures.json`). Repair: the closures-autofix bot's `ba62d6a924 ci: re-record closures` adds exactly that path; `tests / closures` at `ba62d6a924` is job 146131389299, success. Cheaper detector: one exists, prepr.sh's closures step (the scoped scripts recorded under the tracer, then `closure.py check --partial`), which prints this UNDER-SCOPED line before a push. It was skipped by design: prepr runs with `PREPR_SKIP_CLOSURES=1` (owner ruling, tvofi 2026-11-15, restated 2026-12-05), which leaves this red to closures-autofix (ci-autofix.md). Its standing cost is a traced run of every scoped script per handoff: CI's `Re-record the closures` step took 36 min 46 s on this head (14:23:39Z to 15:00:25Z), and tests/entities.py alone took 978 s untraced locally. The bot's repair cost one push and no seat time, so no countermeasure is owed beyond the existing autofix.
- `pr-contract / pr-contract` and `gate` at `ba62d6a924` (jobs 146160201535, 146163754723): red only because this section said none while `tests / closures` was red in the branch's history; the line above answers it.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none




