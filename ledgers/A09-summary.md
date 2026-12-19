# A09 (D5-s7): tests/features.py, unit lines 52604-80390

units=1114 rowed=1114. The ledger is `ledger.tsv`. Every item id is rowed once, with 0 missing, 0 extra and 0 malformed rows.

## Verdict counts
- claim 991, no-claim 123 (blocks holding only `noqa` tags or ruled separators)
- true 976, false 7, stale 6, unverifiable 2

## How the units were checked
- **Behaviour.** I ran `PYTHONPATH=tests/hastub python3 -u tests/features.py` in full on a detached baseline worktree, past line 86200. Each claim was tied to the first `R.check` after the unit (for a docstring: after its function), within 200 lines.
  - 983 of those adjacent checks printed `ok`. The run printed 0 `FAIL` lines.
  - For 8 blocks the checks sit further than 200 lines away. Their checks were matched by hand, and all passed.
- **Names (C2).** Three passes over the whole range:
  - `c2s.py`: every backticked identifier, `_private` name and repository path, counted as whole words across the tree.
  - Every `module.symbol` (77 references) and `Class.method` (16 references) was checked against the production AST.
  - Every backticked name was checked against the definitions in production and in tests/tools.
- **Numbers.** About 45 numeric or structural claims were checked by evaluating the constant or arithmetic against production (listed in the `true` rows, e.g. BUFFER_COOLING_ALPHA_UP/DOWN, `% 10` persist cadence, MIN_EVENT_SPACING_S=10, adoption weight 1-hw/BAR and int(20w), 0.43 L / 43.1 L / 8.62 L volumes, DHW_COOLING_ALPHA_DOWN=0.25, 12 defrost buckets, FOLLOW_* constants, float exactness claims, weekday/date claims).
- **C5.** I measured sentence length mechanically for every unit.

## Findings (3, all low, hygiene)
- A09-1 C1: four comments are contradicted by executing the code. `RESULT false_units=4`.
  - L53373: the comment says "six times a day / same mean"; the curve peaks 4 times, and the means are 1.333 against 1.0.
  - L70089: the comment gives FREQ_MAX_KW_PER_HZ as 1.5; it is 1.0.
  - L52977: the comment describes a start_delta guard that is gone from fold_buffer_cooling.
  - L52740: the comment places two except-ValueError arms in _async_learn_price_shape; it now has 0 (the arm moved to price_model._noon).
- A09-2 C2: 7 units name symbols or paths that do not exist. `RESULT unresolved_units=7`.
  - `_wind_speed_scale`; the real helper is `_wind_speed_scale_of`.
  - `idle_reason`, named 4 times; the real function is optimizer.idle_codes.
  - `coordinator._observe_compressor_start`.
  - `tools/audit/w5-partition/partition.py`.
- A09-3 C5: 124 of 1114 units have a sentence over 40 words. The longest is 177 words, at L55969.

## Non-findings (checks that held)
- 983 adjacent checks ok, 0 FAIL (full-run log `features_run2.txt`).
- module.symbol: 77 refs. 73 resolve, and 3 are false hits (stdlib `datetime` and two Home Assistant service names). The 1 left unresolved is `_observe_compressor_start`, which is in A09-2.
- Class.method: 16 refs, 16 resolve.
- The "a Saturday" / "a Monday" comments against their datetime literals: 3 of 3 correct. 2026-11-09 is a Monday.
- The "eleven measured ones" defrost buckets: 6x2=12 buckets, so 11 beside the unreadable one. Correct.
- `ss_tot` of [0, sqrt(2e-9)] is exactly 1e-9 (numpy). 0.8*3.0 == 2.4000000000000004. 1.5/5.0 == 0.3.

## Stale but not filed as findings
These are rowed `stale` or `unverifiable`:
- L73301: `p_range` is an illustrative local; no production method binds it now.
- L56957: "tranche 5 of 5" while a tranche 6 of 6 follows. The tranche headers are mostly round history (C4 territory). C4 was not measured mechanically.
- L61560: the docs/modbus path is in another repository.
- L79943: design/R11-OUTSIDE-SELF-SETTING-PUMP is a branch.
- The last two are unverifiable without GitHub.

## Coverage gaps
- not_reached: none. Every unit was rowed against an executed check.
- Limit: for most rationale sentences ("why" comments), the executed check is the adjacent assertion passing. That supports the comment's description of what the test builds and asserts. It does not independently prove each causal sentence.
- The heavy history-narrative headers (R9/R10 rounds) were not re-measured. Examples: L55785, L55969, L56027, L56264, L72247, with figures such as "-98.5/+117.1 p5/p95" and "+0.830461 on Apple M1". They name off-box platforms and other trees.

## for D6
None met.

## exposure
- While grepping C2 names, `rg -l` printed the file names `dev/audit/rounds/round11/D5/s7/{ledger,detail,triage}.tsv`. I did not open them.
- No docs/ were read.
