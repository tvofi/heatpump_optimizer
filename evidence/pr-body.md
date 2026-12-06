Mutation-test debt for `custom_components/heatpump_optimizer/binary_sensor.py` (R11-MUTPIN-binary-sensor). Kill rate **4/4** sites in scope killed and pinned; **0** equivalent, **0** gap. Sites in scope = the merge base's `UNPINNED` binary_sensor.py rows of `tests/mutation_table.py --list` over every listed operator: 3 CMP_BOUND + 1 RETURN_DEL. The merge base is the drain's measured head (004f30d3f5), so no site moved and no other PR pinned one in between. The survivor register `tests/mutation_survivors.json` holds no binary_sensor.py row at base or head; the one `survivor_triage/binary_sensor.py/` row (`_plan_outdoor_now RETURN_DEL d7923b87`, equivalent, #1497) predates this group and is already a disposition, so it is outside the unpinned stock.

- `InputHealthBinarySensor.is_on RETURN_DEL aa039ef2`: the mutpin box's kill (`seats/binary_sensor` of 104c14c415), landed by `mutation_table.apply_drained(<dir>, HEAD, drain_changed(...))`, which returned `changed` and wrote the one `killed_by` row unedited.
- `MoldFloorBreachBinarySensor._plan_outdoor_now CMP_BOUND 689fc3e1` (two sites: `<=` -> `<` on the step start, `<` -> `<=` on the step end): new check in `tests/entities.py`, "at a step boundary the step starting there covers now, not the one ending". The clock is frozen at the second of three plan labels (+20 °C, -3 °C, +20 °C); the right answer is the -3 °C step's floor (the solve's own `_mold_floor_series`) and an `on` breach. An exclusive start finds no covering step (floor `None`), an inclusive end takes the +20 °C step's floor. The clock is read after the humidity reading is stamped: frozen before it, the reading is from the future and no floor publishes (my first cut did that and read `floor=None` on the unmutated tree).
- `MoldFloorBreachBinarySensor.is_on CMP_BOUND 2837b3da` (`>=` -> `>`): new check "a shortfall exactly at the configured margin fires the breach", with `CONF_MOLD_FLOOR_BREACH_MARGIN` set to the cold damp room's own published `shortfall_c`, asserting `shortfall == _margin_c()` first so the check is the equality case.

The two CMP_BOUND anchors' `killed_by` rows (`tests/mutation_ledger/killed_by/binary_sensor.py/`) are written by hand from the proof below: `--pin-killed` drives only diff-added sites and `--anchor` records nothing.

D12 combination matrix: n/a. The diff is `tests/entities.py` and three ledger files; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction. Behaviour pinned is the existing one.

## Head

`40d5aba76fb97d898a5b809607d38dcd0d44266b` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

4bb9d0c05b774d2a4e9d88e18c4566a5315f3a34, merge base 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (= origin/main at `date -u` 2026-12-05T23:59Z).

## Mutation proof

Full driver, `python3 tools/audit/seat/mutant_run.py --in-place --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'`, the spec the three CMP_BOUND edits above (`old` = the whole line). The default copy-tree mode reads `UNMEASURED NULL` for this driver on this host (`tests/entities.py` exits 1 in a git-archive copy), so `--in-place` under `mutant_guard`, its documented route. Run 1 was stopped by the session's 30-minute background limit after its second line; run 2 re-drove the other two:

```
run 1 (head 02ac5e7c6f, the same tests/entities.py):
mutant_run: per-mutant timeout 7444s = max(60, 3 x max(tests/entities.py recorded 2482s, this host's baseline 829.9s))
SURVIVED NULL
KILLED bs222_start_exclusive
run 2 (bs222_end_inclusive, bs229_margin_strict):
mutant_run: per-mutant timeout 3000s (given)
SURVIVED NULL
KILLED bs222_end_inclusive
KILLED bs229_margin_strict
```

Before (alive at the merge base) and after (killed at the head), on the prefix driver: the head of `tests/entities.py` through the new checks (the base: through the stale-plan check) plus `sys.exit(R.close(...))`, `mutant_run.py --spec <spec> --cmd "bash -c 'head -n N tests/entities.py > tests/_p.py && echo 'sys.exit(R.close(chr(80)))' >> tests/_p.py && PYTHONPATH=tests/hastub python3 tests/_p.py'"`:

```
base 004f30d3f5:          head:
SURVIVED NULL             SURVIVED NULL
SURVIVED bs222_start_exclusive    KILLED bs222_start_exclusive
SURVIVED bs222_end_inclusive      KILLED bs222_end_inclusive
SURVIVED bs229_margin_strict      KILLED bs229_margin_strict
```

The RETURN_DEL pin is the drain's own measurement (`drain.log`: `pinned binary_sensor.py:100 RETURN_DEL -- killed by tests/entities.py`, rc=0 failed=0 -> rc=1 failed=10).

## Null control

The NULL mutant SURVIVED every run above, base and head, prefix and full driver. Unmutated head: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2898 ENTITY CHECKS PASSED`, rc=0, both new checks `ok`. The drain's null control, `binary_sensor.py:37 NULL_COMMENT`, survived every driver (`seats/binary_sensor/drain.log`).

## Figures

- binary_sensor.py unpinned sites, base 4 -> head 0: `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep -c 'UNPINNED custom_components/heatpump_optimizer/binary_sensor\.py:'; done` (run from `tests/`): base CMP_BOUND 3, RETURN_DEL 1, every other operator 0; head every operator 0. The base reading of 4 is the count's null control.
- Kill rate: 4 killed / 4 in scope; equivalent 0; gap 0.
- Survivor rows: `grep -c heatpump_optimizer/binary_sensor.py tests/mutation_survivors.json` reads 0 at base and head.
- Scope: `python3 tests/closure.py select --diff 004f30d3f5` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/entities.py` (`ALL 2898 ENTITY CHECKS PASSED`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`), `tests/doc_claims.py` left to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `gate`: red because the gate found no completed `CI code` run at 40d5aba7 judged against base `main` (`FAIL run(s) [47585957690] at this head are still being judged; their gate decides`): run 47585957690 was cancelled, so nothing was judged. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47585957690. Carry: dismissed: a cancelled run, not a failure on this branch.
- `tests / coverage`: cancelled, not failed, at 40d5aba7: `CI code` run 47585957690 was cancelled at 2026-12-06T01:03Z by the CI-priority cancel that frees runners for critical-path pull requests; no step of the job failed. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47585957690. Carry: dismissed: a cancelled run, not a failure on this branch.
- `tests / coverage-ratchet`: cancelled, not failed, at 40d5aba7: `CI code` run 47585957690 was cancelled at 2026-12-06T01:03Z by the CI-priority cancel that frees runners for critical-path pull requests; no step of the job failed. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47585957690. Carry: dismissed: a cancelled run, not a failure on this branch.

## Forward-carry

none

## Friction

- mutant_run-copy-tree: cost: `mutant_run.py --spec ... --cmd '... tests/entities.py'` in its default git-archive copy read `UNMEASURED NULL` (exit 1 on the unedited tree) while the same tree in the worktree passes, so a full-driver proof costs `--in-place` and a frozen worktree for about 50 minutes. Carry: dismissed: cause not measured here, and `--in-place` is the instrument's documented route for a driver a copy cannot run

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


