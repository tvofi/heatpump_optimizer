# A11 (seat D5-s10): tests/guard_pins.py, tests/gate_lock.py, tests/golden.py

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. units=930 rowed=930 (guard_pins 726, gate_lock 113, golden 91).

`python3 tools/audit/text_ledger.py check --dim D5 $OUT/A11/ledger.tsv tests/guard_pins.py tests/gate_lock.py tests/golden.py --plant`:
RESULT units=930 rows=930 claims=885 false=10 stale=2 true=864 unverifiable=9 unrowed=0 orphan=0 malformed=0 plant_refused=1.

Verdicts: claim 885 (true 864, false 10, stale 2, unverifiable 9), no-claim 45 (noqa / type-ignore / `>>>`/`<<<` block fences / `---` section banners).

## Findings (3, one per file holding a false or stale row; all C1, low, hygiene)

- **A11-1** tests/guard_pins.py: RESULT false_units=10. The module docstring says the file pins two optimizer residuals that do not live in coordinator.py, but the file builds live coordinators and runs 606 checks. Seven topology comments cite line numbers that fall outside the functions they name (for example `(766)`, where `_slot_lines` now spans 1325-1337). The f55b7c97 comment says "orig 1.307, mutant 0.667"; the code returns 1.2686 and 0.6470. A comment says the CUSUM "judges from the 20th sample"; the code first judges the 21st. Comment-edit perturbation gives 9; production-edit perturbation (COP_BASELINE_MIN_SAMPLES 19) gives 9. Null control 9174794d "0.603" reads 0.
- **A11-2** tests/gate_lock.py: RESULT stale_durations=2. The SLOT_MIN_SECONDS comment says stress.py takes 760 s and harness_headers.py 100 s; `_recorded_seconds` returns 1012.2 s and 176.3 s. Perturbation gives 1. Null control: the 69 s and 1800 s figures in the module docstring read 0.
- **A11-3** tests/golden.py: RESULT building_count_mismatch_modes=4. The comment says "leaves building at 10 fields under all four modes"; each of the 4 modes presents 21. The field set still does not change across modes, but the count is stale. Perturbation gives 0. Null controls: the mode count (4) and the invariance both read 0.

Harnesses are in $OUT/harness/A11/ (guard_pins_comments.py, gate_lock_durations.py, golden_building_fields.py). Each runs from the $WT root with `PYTHONPATH=tests/hastub`. Both readings of every perturbation were run in a private worktree, which was then removed.

## Non-findings (checks that held)

- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` gives ALL 606 GUARD PIN CHECKS PASSED. This is the executed basis for the pin docstrings: each states the outcome its arm asserts.
- `python3 tests/gate_lock.py --accept`, with a private TMPDIR and lock dir, gives ALL 46 gate lock acceptance checks PASSED.
- Reference resolution:
  - c2.py: 351 backticked or path references over 170 units. 3 were suspect, and all 3 resolve by hand: `lock_dir/flock` is a path pattern, `$HPO_HEAVY_SLOTS_OWNER` is SLOTS_OWNER_ENV, and design/R11-D3-PINS-fabric is a local branch.
  - c2b.py: 236 leading function names in pin docstrings, none unresolved.
  - c2c.py: 357 hex anchors and D3-wave ids, unresolved=0.
- Numeric comments re-executed (numchk.py), all matching:
  - ua_profile_halfwidth 0.31963 (comment 0.3196)
  - gains 0.30000005
  - confidence 0.0
  - drift 0.01467 < 0.02
  - capacity 5.01
  - x1 6.76e-4 (comment 6.8e-4)
  - UA 2.0 / C 4.0
  - tau_fast 0.5 / 1.0 / 0.25 h
  - spike rail: peak/floor 4.125 ("near 4")
- Learned default DHW windows: (6,10) and (17,22), matching "06-10 and 17-22".
- golden.py:
  - `_SEED_ROUNDS`: 2 growing rounds, and a third confirms ("two are enough").
  - `env_drift.SENSITIVE` holds 5 ("five fixtures").
  - Two captures of winter_single_dhw are identical ("deterministic").
  - Fractions in the code match the comments: 45% of prices guessed, 60% cap, 0.6 floor, two-hour fade.
  - legionella_due_low_setpoint reaches 60.0.
  - legionella_off fixture: 6.53 kWh.
- gate_lock.py:
  - Module-docstring constants match (600 s aging, 0..2 priority).
  - rolling.py is gated behind `SLOW=1` and has no recording.
  - prepr.sh exports HPO_SLOT_LABEL and HPO_GATE_PRIORITY.

## Unverifiable (9)

- golden.py: the "thirty-four" / "34 of 55" scenarios changed under a foreign BLAS (2 units).
- golden.py: "twenty-five minutes" of capture time (a wall-time figure; not re-taken during the fan-out).
- golden.py: "comfort's eleven fields" and "four releases" (history).
- guard_pins.py: CI history "53 as SKIP-BUDGET".
- gate_lock.py: the seat-Mac timings 735 s / 560 s.
- gate_lock.py: two cases that compare against "origin/main's copy", an unpinned ref that is this tree at the baseline.

## Not filed (one finding per file)

- C5, sentences over 40 words (c5.py): guard_pins 2 units, gate_lock 7, golden 14. Longest: golden.py:1202 at 73 words and golden.py:694 at 70.
- C4: the guard_pins.py module docstring is mostly history (#806/#807/#877 lineage). Its rewrite belongs in the A11-1 fix.

## Coverage, and what is not reached

- All 930 units were read in context: each unit with the code that follows it, or the def it documents. All were rowed.
- Rows with an individual executed check: about 70. The other true rows rest on the file's own executed run, plus the mechanical reference resolution and a read against the code.
- Where a comment gives a "mutant" figure, only the orig figure was executed; mutants were not re-run.
- not_reached: none by unit.
- `GOLDEN_MODE=strict tests/golden.py` was run to exercise the capture functions. It ended rc=1 with "56 of 57 GOLDEN SCENARIOS CHANGED" and no invariant failure. Those fixture diffs are BLAS drift on this box and were not judged. The drift-mode run timed out at 300 s under load 35.

## Leads / for D6

- Lead (tests/run.sh owner): run.sh:105 defaults GOLDEN_MODE to `strict`. golden.py's own comment says "Unset means drift — the CI comparison". Both hold, for golden.py run directly versus through run.sh, but a reader of the two can take either default for the suite.
- for D6: none from docs; no document was in these cells.

## Exposure

- Read: CLAUDE.md, the BRIEF, COMMON.md, D5.md, D5-criteria.md, and D6.md step 3.
- Code comments cite earlier finding ids (D3-wave-*, R11-*, D2-s3-10, D17-s2-02). These were used as context only.
- One `git ls-remote origin` for the design/R11-D3-PINS-fabric ref was run by mistake. It is a remote ref read, and I am disclosing it. The ledger cites the local `git branch -a` check instead.
