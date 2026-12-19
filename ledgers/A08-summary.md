# A08 — D5 sub-finder, seat D5-s7, tests/features.py lines 26776-52604

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Items: `$OUT/items/A08.tsv`.

## Counts

- units=1114 rowed=1114 (unrowed 0, orphan 0, duplicate 0, malformed 0 by a check of ledger ids against the items file)
- kinds: claim 955, no-claim 159 (noqa / type: ignore / pragma directives, `# ----` rules, and noun-phrase section headings)
- verdicts: true 929, false 5, stale 3, unverifiable 18, `-` 159
- findings: 3 (A08-1 C1 stale counts, A08-2 C2 line references, A08-3 C5 long sentences), all low, hygiene

## Method

1. I read every unit with the code under it. `review.txt` holds each unit's text plus the 4 code lines after a comment, or the `def` line before a docstring. I noted each checkable claim as I read.
2. C2 sweep: I pulled every backticked identifier and every path out of all 1114 units (333 tokens) and ran `git grep` on each at the baseline (`A08/c2.py`). Result: 0 unresolved. 12 tokens are local test names that exist only in features.py, all present. Issue numbers: 102 distinct `#NNN`. 100 resolve in git log or in tree text outside features.py. #310 and #319 do not and are rowed unverifiable, because without GitHub I cannot show they are absent.
3. Executed checks of numeric and behavioural claims (commands are in the ledger):
   - constants from const.py, freq_control.py, defrost.py and config_flow.py selectors
   - `ThermalModel.lift_factor(8, 55)=0.621`, `curve_flow_temp(-10)=24.99`
   - defrost `_bucket` centres
   - `spawn_count.py`: `__init__` spawns 14 tasks, 10 of them store loads (the "ten store loads" comment holds)
   - `profiles.prices` values
   - `SysIdConfig.max_excursion_c`
   - the house profile's 6.0 kW
   - tracked-file checks for the harness paths that comments cite
4. Baseline run of `tests/features.py` in `A08/pt` (`PYTHONPATH=tests/hastub`). The run got past line 52604 (W5-G7 t2) with 4877 ok checks and 0 FAIL; the snapshot is `A08/features_run2_snapshot.txt`. A first run from `$WT` was killed by my own 1500 s timeout at the #2257 section. A comment that restates the check below it is rowed true on that check passing.

## Findings

- **A08-1 (C1).** Seven counts in comments contradict the code they describe:
  - services move list (28638): says 12/11, code has 15/14
  - DhwPlan keys (38947): says 14, code has 13
  - golden fixtures (43306): says 55, a full record writes 57
  - ServiceValidationError raise sites (42586): says 13, code has 28
  - R.check call sites (43855): says 1764, code has 5906
  - actions taking no entry_id (42735): says five, code has 4

  Harness `count_claims.py`. Baseline `count_mismatches=7`. Changing the comment at 38947 from fourteen to thirteen gives 6. The null rows (19-method planner core, five cycle writers) read 0.
- **A08-2 (C2).** `climate.py:281` is cited twice for `async_set_temperature`, which spans 316-333. Line 281 is inside `extra_state_attributes`. A third comment cites "the 3825-3920 span" for `DhwPlanner._dhw_window_floors` (dhw_planner.py:884). Harness `line_refs.py`: baseline 2, perturbed 1.
- **A08-3 (C5).** 91 units have a sentence over 40 words (98 sentences). Harness `c5_long.py`: baseline 91, perturbed 90.

## Non-findings (checks that held)

- Backticked identifiers and paths: 333 checked, 0 unresolved (`A08/c2.py`).
- `spawn_count.py`: `RESULT store_loads_in_init=10`, which matches "the ten fire-and-forget store loads" (31821).
- The boot rate limit is "five minutes". `FREQ_WRITE_MIN_INTERVAL_S=300.0`.
- The what-if "three-second interval". `SIMULATE_MIN_INTERVAL_SECONDS=3.0`.
- `lookahead=int(8/0.25)=32` matches optimizer.py:3772.
- `classify_space_steps`:
  - 35th percentile and terminal `max(1, int(0.08 n))`. Code matches.
  - `L=0.62` at a 55 °C tank and 8 °C outdoor. `lift_factor` gives 0.6212.
- Defaults:
  - DHW 55/60 °C and 7 d interval
  - buffer 70 °C, selector 40-90
  - slab 5.0/0.8
  - `CAPACITY_FLOOR_FRACTION` 0.6
  - `DERATE_CONFIDENCE_SAMPLES` 12
  - `IMMERSION_FACTOR` 1.15, which gives 5.75 kW and 0.575 kWh
- Defrost bucket centres (3.5, 85.5)→(3,1) and (3.5, 35)→(3,0). Both held.
- `_EP_CORE`: 19 of 19 methods are on `DhwPlanner`. `_F14_WRITERS`: 5. `_LG_BAND`: 41..49.
- The 2026 DST dates (29 Mar, 25 Oct) and weekday claims (12 Jan Monday, 17 Jan Saturday). Both held.
- The "only writer of that store" claim (away store). Exactly one save site, at away.py:473.
- GOLDEN_MODE claims:
  - CI's fast lane (tests.yml:450) and slow lane (nightly.yml:688) set drift; run.sh:715-720 skips golden.py in drift; run.sh:115 exports both variables.
  - derive_closures.sh:188 records golden.py with `--only __no_such_scenario__`.
- The `dhw_hard_max_temp` cap is `min(70, ...)` (42961).
- Cited harnesses exist: dev/audit/harnesses/r10_advisor_degree.py has `STARTS`, identical to `_ST_STARTS`. Also present: r10_sav_held_capacity_census.py, round11 D8/s1/monthly.py, D2/s3/m4_tariff.py, tests/worker_deadlines.py, tests/dst_checks.py.

## Coverage gaps (honest)

- **Not reached as an executed check, rowed on reading alone:** the bulk of true rows. They are comments that restate the check or rig directly beneath them. I judged them by reading the unit against the code under it (4 lines of context, more where a claim needed it). My only executed support is the baseline run's checks passing. The run was still in progress when the ledger was written; see the note at the end.
- **Unverifiable (18):** past measurements the tree does not reproduce (timings, sweep counts, percentages from earlier rounds), the external Tuya poll period, `BODY.md` (not tracked), and #310/#319.
- **Not checked:**
  - "the length half of the twelve guards" (50179): the guards are now spread over `get_current_action` (7), `_settlement_at` (2) and helpers. Rowed true on its check passing, not on a count.
  - "reads these four besides the pump signals" (39197): `_learning_frozen` now delegates to `learning_freeze.reason(_freeze_facts(self))`. Rowed on the check passing.
- **C3 and C4:** no mechanical sweep was run. Several long units are mostly history (for example 27166 D1-01, 31156 #216, 43214 #341, 43630 #350). Each also carries a reason, so none fails C4's "history over half and deleting it loses no reason" rule on my reading. This is not measured.

## Notes for D6

- tests/features.py:38945 section string "#224 DhwPlan — 14-key return" and check string "DhwPlan is a frozen dataclass of the 14 returned keys": DhwPlan has 13 fields. The check itself passes because it compares to the 13-entry tuple.
- tests/features.py:28727 check string "every service handler and resolver lives at module level in services.py" is true for all 17 names.

## Exposure

Comments in my range cite earlier finding ids and round labels (D1-01, D10-04, D10-17, D2-s2-01, D7-s2-01, D8-s1-01, R10-*, R11-*, W5-G7, #1747, #2257 and others). I read them only as context for the code. I looked up no earlier findings.

## Process note

I ran the baseline `tests/features.py` from the read-only worktree `$WT`. Only ignored `__pycache__` was written there; `git status` stays clean. All perturbations ran in `$OUT/A08/pt` and were reverted with `git checkout`.
