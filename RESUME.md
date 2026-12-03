# Nightly reds of 12-02 and 12-03: causes, measurements, process state

Seat: fixer, round 11. Branch `handoff/r11-nightly-reds-1203`, cut from
origin/main e5428f39dc. Runs read: 46784374957 (12-02 schedule, 590abfb4),
46965669175 (12-02 20:39Z dispatch, b6220146), 47008881806 (12-03 schedule,
7c9ffb60). Every figure below names the command or log that produced it;
the scratch scripts live in the fixer's scratch directory under `bench/`
(not on origin; the orchestrator can ask for any of them).

## Red 1: `nightly-ha (stable)`, contract:real_provider 2 of 63 FAILED

**The two contracts** (reproduced locally: `homeassistant==2026.12.0` in a
Python 3.14.7 venv, `tests/ha_contract.py --contracts-only --emit-probes`, the
call `_check_contracts` makes in the container):

- `helpers.typing.UndefinedType: a one-member Enum whose member is _singleton`
  -> `TypeError: '_UndefinedTypeMeta' object is not iterable`
- `helpers.typing.UNDEFINED: the sentinel is UndefinedType's one member`
  -> `AttributeError: type object '_UndefinedType' has no attribute '_singleton'`

**Cause: upstream changed the API.** Home Assistant 2026.12.0 (PyPI upload
2026-12-02T19:19Z) replaced the `UndefinedType` Enum with a `typing_extensions`
sentinel `Undefined`, and kept `UNDEFINED` / `UndefinedType` only as
`DeprecatedAlias`es, removed in 2027.12. Timing is the null control: the
stable lane passed at 01:05Z on 12-02 (run 46784374957, HA 2026.11.x) and
failed on the first run after the release (46965669175, 20:39Z), on code the
release did not touch.

**User-facing, not only the probe.** `config_flow.py` imported both names at
module scope, so every install on 2026.12 logs at import, verbatim from job
143921244402's container log:

    WARNING (ImportExecutor_0) [homeassistant.helpers.typing] The deprecated alias UNDEFINED was used from heatpump_optimizer. It will be removed in HA Core 2027.12. Use homeassistant.helpers.typing.Undefined instead, please report it to the author of the 'heatpump_optimizer' custom integration

and the same for `UndefinedType`; at 2027.12 the import fails and the
integration does not load. Behaviour on 2026.12 itself was right
(`UNDEFINED is Undefined` holds; `async_update_entry` defaults to `Undefined`).
The floor (2025.6) has no `Undefined`, so renaming the import breaks the floor.

**Fix (production).** `config_flow.identity_update` returns the keyword to
spread into `async_update_entry`, `{"unique_id": ...}` or `{}`, instead of a
value-or-sentinel; its three callers spread it (`config_flow` reauth and
`_save_or_menu`, `services.assign_entity`) and `_save` tests it for
truthiness. Production no longer reaches `homeassistant.helpers.typing` at
all, so neither upstream shape matters. Alternatives rejected: a
`try: from ...typing import Undefined / except ImportError: UNDEFINED` shim
keeps a dependency on a Home Assistant private-ish sentinel across two
shapes and adds a guarded import P11 must special-case; leaving `UNDEFINED`
until 2027.12 keeps the warning in every user's log.

With production off it, the stub `tests/hastub/homeassistant/helpers/typing.py`,
its two fidelity rows and two contracts in `tests/ha_contract.py`, and
`tests/harness.py`'s "skip an UNDEFINED keyword" branch had no reader left:
deleted. `tests/closure.py prune` dropped the phantom path from 29 recorded
closures; `tests/case_closures.json` and `tools/ci/selftest_closures.json`
(no prune command) lost the same line by hand.

**Second defect, the detector.** That warning stood in the stable lane's log
under `log:no_deprecated_member ... 0 line(s)` (job 143921244402): the check
matched only `"provides the deprecated"`, the entity-member wording.
`tests/nightly_ha.py` now reads both reports through `deprecation_reports()`
(`DEPRECATED_USE` keys on the integration the report names). Pinned in
`tests/entities.py` on the verbatim line above, with a foreign-integration copy
and a clean log as null controls. Residual, not read: `helpers.frame`'s
`"Detected that custom integration ... This will stop working"` report, which
no lane has produced yet, so no recorded specimen exists to pin it on.

**Measured.**
- real provider, 2026.12.0, base (origin/main e5428f39dc): 2 of 70 FAILED (the two above);
  head: `ALL 68 contracts PASSED`; stub provider head: `ALL 112 contracts
  PASSED`; `--compare` stub vs real: `ALL 22 probe comparisons PASSED`.
- real provider, 2025.6.0 floor (`homeassistant==2025.6.0`, Python 3.13,
  `pycares<5` because pycares 5 lacks `ares_query_a_result`, which aiodns 2025.6
  calls): head `ALL 68 contracts PASSED`. The same run on the older 590abfb4
  tree (floor still 2025.2.0 there) gives 4 of 63 FAILED, all four `UPSTREAM_DRIFT`
  entries that hold again at 2025.6.0; #4043 already retired them, so current
  main has no floor breakage at 2025.6.
- import probe (`bench/import_probe.py`, every module of the integration under
  real 2026.12.0, 104 of 113 import; the 9 others need packages not installed):
  base e5428f39dc logs 2 deprecation reports (`UndefinedType`, `UNDEFINED`, both
  "was used from heatpump_optimizer"); head logs 0.
- The full container lane (`tests/nightly_ha.py`) did not run here: no Docker
  daemon on this machine. The pull request's own `nightly-ha (floor)` and
  `nightly-ha (stable)` arms run it (closure-scope selects `nightly_ha` for
  this diff); that is the first run of the lane at the 2025.6.0 floor, since
  no CI run of `nightly-ha (2025.6.0)` exists in the last 60 tests.yml runs.

**Process state (defect-root-cause.md): (d).** The real-package contract run
is the designed detector for an upstream change, and it fired the same
evening the release shipped. Nothing reached a release of ours as a break;
the deprecation warning did reach every user on 2026.12 for the hours since.
The log check's blindness is (c): followed, and did not produce the intended
result, because its unit was one wording of two. Countermeasure built in this
diff (the widened check); standing cost: one regex per log line, under a
millisecond per nightly run. No cheaper detector exists for an upstream
deprecation than a run against the upstream package.

## The floor lane (owner ruling, 12-03)

The 2025.2.0 pin was **not** stale on the night runs: at 7c9ffb60
`hacs.json` itself declared 2025.2.0 (checked with `git show
7c9ffb60:hacs.json`). #4043 (59080c7f8a) moved `hacs.json`, both matrices
and the action's floor conditional to 2025.6.0 in one commit, and the existing
`tests/entities.py` check ("nightly-ha re-asks the floor-names snapshot in the
floor's own image") already refused a matrix without the hacs.json floor.

Under the ruling the floor is now derived instead of carried: both matrices
(`nightly.yml`, `tests.yml`) are `["floor", "stable"]`, and the composite
action's new `Resolve the Home Assistant image tag` step reads `floor` from
`hacs.json`'s `homeassistant`; pull, driver and floor-names verify all use the
resolved tag. Three literals are gone (two matrices and the action's
`inputs.image == '2025.6.0'`). The check names become `nightly-ha (floor)`
and `nightly-ha (stable)`: `nightly_status.py` keys a lane on the name up to
` (` and is unaffected; the `_NS_LIVE` fixture in entities.py is renamed to
match. `tests/entities.py` pins: each matrix is exactly `"floor", "stable"`,
one resolve step reads hacs.json, no image is formed from the raw input, and
the verify step keys on `floor`.

Demonstrations (tests/entities.py, full run each):
- head with both matrices set back to `["2025.2.0", "stable"]` (t-demo-head): `FAIL both nightly-ha matrices run exactly the floor and the
  latest stable ... [matrices ['"2025.2.0", "stable"' x2]; 1 resolve step(s);
  hacs.json floor 2025.6.0]`
- origin/main with both matrices set to `["2025.2.0", "stable"]` while
  hacs.json says 2025.6.0 (t-demo-base, the pre-existing check): `FAIL nightly-ha re-asks the
  floor-names snapshot in the floor's own image [1 verify step(s); floor
  2025.6.0]`. Main already refuses that pin; the new check also refuses any
  literal that happens to equal the floor.
- head as committed: both checks `ok`. The full run ends `1 of 2857 ENTITY
  CHECKS FAILED`: "a measured script's late-writing descendant is waited for,
  not recorded as nodata" (late script `features_plan`). It fails the same way
  on the origin/main copy (t-demo-base), so it predates this diff; it is a
  timing check and this machine was at load average 120-145.

Other floor literals left, each named: `tests/ha_contract.py` `UPSTREAM =
"2025.6.0"` (the container half runs without the tree's hacs.json) and
`tests/ha_floor_names.json` `tag` (a recorded snapshot; entities.py already
refuses a tag that differs from hacs.json).

## Red 2: `slow`, stress.py 2 of 122 and replay 1 of 204

**Not noise, and not in the window the brief named.** The step is one window
earlier: 11-30, at #3805 (274078eab0, R11 outside honest DHW runs), with a
smaller addition from #3960 (958c1df78f, D0 continuation).

Bisected on deterministic solver work, not time (the box ran at load average
120-145 on 8 cores; `bench/sweep_counts.py` runs each tree's own
`stress.sweep_combinations()`/`build_case()` and records evaluations, calls,
simulate steps and a plan digest per scenario):

| from -> to | scenarios differing | sweep evals | sweep simulate steps |
|---|---|---|---|
| da9dee36 (11-30 nightly green) -> 274078eab0 (#3805) | 8 of 54 | 43096 -> 43268 | 187.66M -> 190.35M |
| 274078eab0 -> 958c1df78f (#3960) | 9 of 54 | 43268 -> 44384 | 190.35M -> 195.31M |
| 958c1df78f -> da4b59e381 -> 19a1d283 -> 590abfb4 | 0, 0, 0 | 44384 | 195.31M |

`shoulder/tariff+pv+cycle` at #3805: evals 1518 -> 3922 (2.58x), simulate
steps 6.66M -> 17.55M (2.64x), a different plan (digest abd0a7cbb15f ->
2af9063595cc); four winter cycle scenarios got cheaper by about a third.
#3960 adds 2 calls and 15-50 % evals to the seven 2z/space scenarios with
unchanged plans. Null control for the meter: the same driver on 590abfb4 with
L-BFGS-B `ftol` 1e-6 -> 1e-9 planted (t-null) reads 36 of 54 scenarios
differing, sweep evals 44384 -> 91380.

CI agrees, matched by runner class (ruler ms), main-push `fast` (3.14) stress
tails, `bench/series3.sh`:
- before #3805: worst scenario `shoulder/tariff+cycle` 113.6-120.6x, sweep
  43.27-45.77x (bf747c89da, fd489d1698, 908956ba3c; rulers 23.4-28.6 ms)
- after: worst `shoulder/tariff+pv+cycle` 247-270x at rulers 19-29 ms, sweep
  47.9-52.33x (39c91a61a1 read 52.33x against the 52.44x budget at ruler 18.9)
- nightly `slow` (3.13), `bench/series4.sh`: 42.77-46.79x on 11-26..11-30,
  then 51.92x (12-01, green by 1 %), 54.30x, 53.67x, 53.87x.

The window the brief named (19a1d283..590abfb4) changes no solver work
(0 of 54) and touches five stress-closure files outside the solve
(`bench/closure_window.py`); 12-01 was green by a 1 % margin, not because the
code was cheaper.

**Why the gate did not stop it.** #3885 (dafdd50e1b, 11-25) took stress.py
off pull requests. #3805's PR therefore never met the sweep's "re-planned on
this branch" bookkeeping or its CPU budget; the main push ran it on Python
3.14, which reads about 5 % below the nightly's 3.13 at the same ruler and
stayed under 268x / 52.44x by 0-3 %; the nightly lane went over. Process
state: **(d)**, the gate's precondition (a re-planning PR runs the sweep)
changed under it at #3885 and nothing noticed.

**Replay `synthetic-dhw-only` cpu_ratio 2.1024 over 2.0841.** Class `ref31`
(ruler 31.4 ms). Every ref31 draw in `tests/replay_cost_draws.tsv` predates
the 17bb738485 cut (2026-11-08) and is projected by its 0.6339 factor, a
factor measured on the ref40/ref47 classes (`bench/ref31.py`: 33 draws,
2026-11-01..11-06). The same fixture read 2.1203 and 2.2176 at ruler 23.5 on
12-02 and passed the ref23 class's 2.3796. No code in 19a1d283..7c9ffb60
changes solver work; this is a class budget resting wholly on projected
draws, not a regression of the fixture.

**What is owed, and by whom.** No budget is raised on this branch. Two
answers exist; the second is the owner's:
1. Production: make `shoulder/tariff+pv+cycle`'s engaged solve cheaper under
   committed DHW charge runs (why the space descent needs 2.6x evaluations
   once `dhw_charges.commit_charges` ships the charges as runs). That is a
   solver design question in #3805's seam (optimizer/dhw_charges), not a
   nightly-red fix: it needs a designer, by the L-group rule.
2. Re-record: accept #3805's and #3960's cost as the price of their
   behaviour and re-derive the stress constants (`SOLVE_BUDGET_RATIO`,
   `SWEEP_BUDGET_RATIO` by the file's own sqrt(2) x mean rule over a CI-recorded
   table) and the replay ref31 class from post-cut draws
   (`tools/audit/seat/replay_draws.py`). Both are raises: owner confirmation
   before any push (CLAUDE.md rule 2).
Payments tried for a no-raise answer: reverting nothing is possible (both
commits are behaviour the owner merged); a cheaper solve was not attempted in
this seat (out of the group's size and seam).

## The `_BlockFloorCoord` AttributeError

`tests/features.py`'s `_BlockFloorCoord` fake has no `entry`, so
`boost.set_block`'s `await persist(coord)` raises inside `store.save_held`,
which logs and swallows by design (D1-s3-05). The check it sits under ("a due
cycle refuses the block press and the switch says why") reads the refusal and
the switch attributes, never the store; block persistence is pinned by the
`_BlockMemStore` checks that follow it. It hides no production gap; it is
log noise from an incomplete fake. Left as is.
