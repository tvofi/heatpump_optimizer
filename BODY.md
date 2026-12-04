The Nightly's `nightly-ha (stable)` lane has been red since Home Assistant 2026.12.0 (runs 46965669175, 47008881806). Two contracts fail on the real package: `helpers.typing.UndefinedType` and `helpers.typing.UNDEFINED`. 2026.12.0 replaced that Enum sentinel with `typing_extensions` `Undefined` and kept the two old names only as deprecated aliases, which go in 2027.12. `config_flow.py` imported both names, so every install on 2026.12 logs "The deprecated alias UNDEFINED was used from heatpump_optimizer ... please report it to the author", and at 2027.12 the module would fail to import. The 2025.6 floor has no `Undefined`.

- `config_flow.identity_update` now returns the `unique_id=` keyword to spread into `async_update_entry`: `{"unique_id": ...}`, or `{}` when the id stays. Before, it returned the id or Home Assistant's sentinel. Its three callers spread the result, so production no longer reaches `homeassistant.helpers.typing`.
- The stub `helpers/typing.py`, its two fidelity rows and contracts, and `harness.py`'s sentinel skip no longer have a reader, so they are deleted. `tests/closure.py prune` removes the phantom path from 29 closures. `case_closures.json` and `selftest_closures.json` lose the same line by hand, because neither has a prune command.
- `tests/nightly_ha.py`'s `log:no_deprecated_member` read "0 line(s)" while that warning was in the log. The check only knew the entity-member wording. `deprecation_reports()` now also reads `helpers.deprecation`'s report on this package. It is pinned in `tests/entities.py` on the recorded line, with a foreign-integration copy and a clean log as null controls.
- Owner ruling, 12-03: nightly-ha runs exactly the floor and the latest stable. Both matrices are `["floor", "stable"]`, and the composite action resolves `floor` from `hacs.json`. Three literals are gone. The check names become `nightly-ha (floor)` and `nightly-ha (stable)`.

The `slow` red (stress 268x and 52.44x, replay ref31 2.0841) is not changed here. Its cause is #3805's solver-work increase, and the answer belongs to the owner. Details are in the note on `handoff-body/r11-nightly-reds-1203` (RESUME.md).

## Head

`d9b9830a9cffe946d2339b178b3fe8854bbf7401`: the previous head `8779b578` plus the merge of origin/main `6c57eb2ee6` (merge `9c5b0bf658`; git's merge resolved every path, no conflict and no hand resolution) and one commit recording `tests/structure_budgets.json` `class_excess_loc` 17045 -> 17044. Measured 2026-12-04 against origin/main `6c57eb2ee620db3000a8732ba3af5a8645a89745`.

`8779b57824865a981519b32aea1936c023b1cbc5` merges main `e648b60` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`73ce3c7d220f89676809ddf7b108ca605c3d7204` merges the authored code head `a2fd9beb464e8125a32d24112d98944d3584c6b8`.

a2fd9beb464e8125a32d24112d98944d3584c6b8: the reviewed 185454bb9f plus the merge of origin/main 69c36b4448 (#4048), the delivery row, mutation-autofix's pins (be04087eab) and one typing commit. Merge base 69c36b44489d7f647ab64725fc361f0b33a6f4a2, 2026-12-03.

- Typing commit: `identity_update` returned `dict[str, str]`, and mypy checks a `**dict[str, str]` spread against every keyword of `async_update_entry`, none of them `str`-only. The return type is now `_IdentityWrite`, a `total=False` TypedDict holding only `unique_id`, so the spread is checked per key. Alternatives: returning `str | None` and branching at each of the three callers adds lines against a budget at zero headroom and restores the per-caller branch the spread removed; a `cast` or `# type: ignore` at each caller hides the check rather than typing it.

## Mutation proof

Each mutant was planted on the head in a scratch copy:
- M1, `identity_update` writes the id even when another entry holds it: `tests/entities.py` FAIL "an identity edit whose id another entry holds leaves the id alone; a free id is still written (#1799 B1)" `[held={'unique_id': 'aa6d...'} free={'unique_id': 'aa6d...'}]`. `tests/config_flow_steps.py` passes it (ALL 763), so entities.py is the check that kills it.
- M2, an unchanged identity still returns `{"unique_id": ...}`: `tests/config_flow_steps.py` 1 of 763 FAILED, "the after-save close choice creates the entry result with the same keys".
- M3, `_save` writes the identity whatever `identity_update` returns: the same check fails, 1 of 763.
- The log check: origin/main's matcher (`DEPRECATED_MEMBER` and the package name) does not flag the recorded 2026.12 line, which is what job 143921244402 showed: the warning was in the log and `log:no_deprecated_member` read 0 lines. The head's `deprecation_reports()` returns 1 for that line and 0 for the same line naming another integration (the recorded line from `tests/entities.py` passed through both matchers).

## Unpinned sites

Both sites replace lines whose `killed_by` pins this branch deletes (`f48a0b1c`, `0d6fe5c3`). Each mutant was planted by hand at the head and is left for `mutation-autofix` to pin (`ci-autofix.md`).
- custom_components/heatpump_optimizer/config_flow.py:635 RETURN_DEL: pinned by mutation-autofix. Killed by `tests/config_flow_steps.py`: it stops with `TypeError: ... argument after ** must be a mapping, not NoneType` at the reauth caller.
- custom_components/heatpump_optimizer/config_flow.py:3431 GUARD_OFF: pinned by mutation-autofix. Killed by `tests/config_flow_steps.py`, 1 of 763 FAILED: "the after-save close choice creates the entry result with the same keys".

## Null control

- Real Home Assistant 2026.12.0, `tests/ha_contract.py --contracts-only`: origin/main e5428f39dc gives 2 of 70 FAILED (the two above); the head gives ALL 68 PASSED.
- The nightly deprecation check: a clean log passes it, and the same 2026.12 report naming another integration passes it (tests/entities.py).
- The floor check, on the head with both matrices set back to `["2025.2.0", "stable"]`, gives FAIL "both nightly-ha matrices run exactly the floor and the latest stable ...". On the head as committed it passes. On origin/main with the same planted pin, the existing check gives FAIL "nightly-ha re-asks the floor-names snapshot in the floor's own image [1 verify step(s); floor 2025.6.0]". Main already refused that pin; the new check also refuses any literal that happens to equal the floor.

## Figures

- `python3 tests/structure.py` at d9b9830a9c's parent (merge 9c5b0bf658): `class_excess_loc` budget 17045, measured 17044, BETTER, the one row printed; at origin/main 6c57eb2ee6 (null control) measured 17045, `STRUCTURE RATCHET PASSED`. The row is `HeatPumpOptimizerOptionsFlow` in `config_flow.py`: 779 lines at origin/main, 778 at the head (`ast` class spans over 300 lines, both trees). `--record` moved that row alone, downward.
- `bash tools/pr/prepr.sh --self-test` (venv-ci python3) at merge 9c5b0bf658: `580 passed, 0 failed`, rc 0; at origin/main 6c57eb2ee6 (control): `580 passed, 0 failed`, rc 0.
- `python3 tests/ha_contract.py --contracts-only` with real `homeassistant==2026.12.0` (Python 3.14 venv): base 2 of 70 FAILED, head ALL 68 PASSED. Stub provider at the head: ALL 112 PASSED. `--compare`: ALL 22 PASSED.
- The same at the floor, `homeassistant==2025.6.0` (Python 3.13, `pycares<5`): head ALL 68 PASSED. The container lane did not run locally because there is no Docker daemon here. This pull request's `nightly-ha (floor)` arm is the first run of the lane at 2025.6.0.
- Every integration module imported under 2026.12.0 (a scratch probe that imports each module and keeps every warning `helpers.deprecation` logs; 104 of 113 import, the rest need packages not installed): base logs 2 deprecation reports, head logs 0.
- `python3 tests/structure.py --record`: `class_excess_loc` 17046 -> 17045 and `module_excess_loc` 21798 -> 21795. Both go down; nothing is raised.
- `tests/typing_ruler.py --mypy` (mypy 2.4.1, homeassistant 2026.11.3, `/opt/hpo/venv-ha`): at be04087eab `errors` 0 -> 15 and `by_code[arg-type]` 0 -> 15 (config_flow.py 11, services.py 4), 2 of 10 checks FAILED, matching CI job 144334928918; at a2fd9beb46 ALL 9 checks PASSED. The TypedDict first cost `module_excess_loc` 21802 > 21795 (+7) in `tests/structure.py`; tightening `identity_update`'s docstring and the one-line functional TypedDict paid it back to 21795, at budget, no row moved.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at a2fd9beb46: rc=0; merged structure passed, CI predict no red.
- `GATE_SCOPE=auto` prints `MODE: FULL` because `.github/actions/nightly-ha/action.yml` changes the gate itself. The full suite was not run locally, so CI is the authority for the code gate. Run locally at the head: `tests/config_flow_steps.py` ALL 763 PASSED; `tests/entities.py` 1 of 2857 FAILED, "a measured script's late-writing descendant is waited for, not recorded as nodata". That check fails the same way on origin/main and is a timing check; the machine was at load average 120-145.

## Red checks

- `tests / fast (3.14, 3/4)` (job 144684848678, run 47222908467, at `8779b578`): `tests/structure.py` exited 2 with `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, `class_excess_loc` 17045 measured 17044. Re-measured after the merge with main: the same row, the same delta. Recorded in d9b9830a9c, downward only (Figures). Cheaper detector: `python3 tests/structure.py` before every push, which `fixer.md` step 5 already requires and `prepr.sh` runs; it ran clean at the authored head and the row moved at a later merge. The finding is recorded, nothing built.
- `governance / instrument-self-tests` (job 144673574495, run 47222908467, at `8779b578`), step "Show the pre-PR self-check refusing its own fixtures": `572 passed, 4 failed`, the four body_push arms (`fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'`). The same self-test at the merged head reads `580 passed, 0 failed`, and at origin/main 6c57eb2ee6 the same (Figures): the red was the stale base `e648b60a`, which main's later merges repair. This diff touches neither `prepr.sh` nor `body_push.sh`; no code changed for it. Not in the `merge_train.py owed-reds` set.
- `tests / mutation` (run 47222908467, at `8779b578`): `MUTATION TABLE REFUSED -- nothing was measured: ... 2 not started for --budget-minutes`. That is the #4034 class: the mutation lane's time budget, not this diff's sites. Owner #4069 (r11-hotfix-mutation-budget); no code change here.
- `pr-contract / pr-contract` (job 144725021849, run 47222908467, at `8779b578`): the step "Wait for code scanning and list its open alerts" failed with `FAIL closed: ApiError: repos/tvofi/heatpump_optimizer/actions/runs/47222908467/jobs: HTTP 502 Server Error`. That is a GitHub API outage inside the job's read of the run, outside this repository and this diff; every later contract step passed (`CARRY-AUDIT: 0 finding item(s)`). It clears on a rerun of the job.

`nightly-ha (stable)` and `slow` on the Nightly, both on main. The first is closed by this diff. The cheapest detector for an upstream deprecation is a run against the upstream package, which this lane already is. The second is not changed here. Its measured cause is in RESUME.md: #3805 (274078eab0) raised `shoulder/tariff+pv+cycle`'s solver work 2.6x (evaluations 1518 -> 3922), and #3960 (958c1df78f) raised the 2z/space scenarios'. Neither pull request ran stress.py, because #3885 removed it from pull requests.
- `tests / typing` at 2a3466cdd2: 15 `arg-type` errors from the `**identity_update(...)` spread of a `dict[str, str]` (Head above). Fixed in a2fd9beb46: the ruler reads 0. Cheaper detector: the ruler itself, run locally on a production diff before the handoff; it ran in CI only. It needs the typing venv no gate lane has, so no edit-time hook is built: the finding is recorded, and a fixer runs `tests/typing_ruler.py --mypy` before a handoff that changes a signature.
- `tests / mutation` at 2a3466cdd2: red by construction on the 2 sites under `## Unpinned sites`, replacing the deleted pins. mutation-autofix pinned them in be04087eab (`ci: pin killed mutants`), which this head carries; the head's run is the measurement. No cheaper detector: the pins are written by the job that finds them, as `ci-autofix.md` assigns.
- `tests / nightly-status`: grades main's last Nightly, red on its `nightly-ha (stable)` and `slow` lanes (the paragraph above), not on this head. The first is the lane this diff repairs and turns green at the first Nightly after the merge; the second is #3805's, the owner's. No cheaper detector than the Nightly for an upstream release: the finding is recorded, nothing built.

## Forward-carry

none

## Friction

none
