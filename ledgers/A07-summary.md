# A07 (D5-s7) summary: tests/features.py comment units, lines 1-26775

units=1114 rowed=1114 (claims 961, no-claim 153)
verdicts: true 956, false 1, stale 4, unverifiable 0, no-claim (-) 153
`python3 tools/audit/text_ledger.py --dim D5 --root $WT check $OUT/A07/ledger.tsv tests/features.py`:
RESULT rows=1114 orphan=0 malformed=0 (unrowed=3342 are the A08-A10 units past line 26775).
findings: 4 (all low, hygiene) -- $OUT/A07/findings.jsonl

## Method
- Units: the 1114 ids of $OUT/items/A07.tsv, full text from `text_ledger.units_of` (dump: $OUT/A07/units.pkl).
- Every unit read with its code (context dump $OUT/A07/ctx.txt, all 1114 read).
- Executed check per claim unit: one full run `PYTHONPATH=tests/hastub python3 tests/features.py`
  (log $OUT/A07/features_run.txt); each claim row names the R.check that follows the unit
  (for a helper docstring, the first check after the helper's first call) and its ok/FAIL line.
- C2: every backticked token (322 in 163 units) and every snake_case/CamelCase/`*.py` name
  (533) searched across the tracked tree at the baseline ($OUT/A07/c2.py, c2b.py); paths ls'd.
- Targeted numeric checks (weekday claims, constants, ranges, counts) recorded on their rows.
- C4/C5 measured mechanically ($OUT/harness/A07/history_ratio.py, long_sentences.py).

## Findings
- A07-1 C2: two file:line mutation-site citations point at lines that no longer hold the code
  (tests/features.py:7197 optimizer.py:568; :17333 thermal_model.py:2716). stale_line_citations=2.
- A07-2 C1: two present-tense counts the tree contradicts ("all three language files" -> 7 files
  carry the example; "the two ZERO_ENERGY_REASONS" -> 8). stale_counts=2.
- A07-3 C1: module docstring scopes the file to "the v2.8.0 feature modules"; 22 range units pin
  later-release features, VERSION 10.4.22. later_release_units=22.
- A07-4 C5: 144 sentences over 40 words in 125 units. long_sentences=144.

## Non-findings (checked and held)
- C2 backticked tokens: 322 tokens, unresolved 3, each explained: `tariff.peak_penalty` is named
  as deleted (true), `DhwPlan.next_window_in_hours` resolves (dhw_planner.py:273/288), `cmd-effective`
  is the formula `effective += alpha*(cmd-effective)` (thermal_model.py:3467). Net 0 unresolved.
- C2 bare identifiers: 533 snake/Camel/`.py` names, 0 unresolved (c2b.py, docstrings excluded from self-match).
- Paths: tests/structure.py, tests/README.md, tests/features_model.py, tests/entities.py,
  docs/configuration.md, dev/audit/harnesses/r10_house_grade.py all exist; helpers/storage.py is upstream HA's (labelled so).
- Run: 0 FAIL lines among the checks in the range; every claim row's adjacent check printed ok.
- Weekday claims (L3875, L6466, L6470, L18032, L18034, L20055, L20524): all match `date.strftime('%A')`.
  L6470 "a holiday Wednesday" holds: the holiday date is 2026-01-14 (Wed), driven from Tue and Wed.
- L20404 "default 300 L tank" (golden profiles.house) vs L20633/L20671 "default 200 L tank" (DEFAULT_DHW_TANK_VOLUME):
  both true of their own fixtures.
- Constants quoted in comments: partload limit 4/9 on 1-5 kW (partload_derate_limit(1,5)=0.4444);
  memo cap 8192 (_FACTOR_MEMO_MAX); IMMERSION_FACTOR 1.15 -> 5.75 kW; SCORE_ALPHA 0.05 -> 20;
  QUIET_STORE 360 min, outdoor 180 min, humidity 120 min; buffer floor 10 L; POSITIVE_PARAM_FLOOR 0.01;
  RANGE_SLAB_THERMAL_MASS/HEAT_TRANSFER/HOUSE_THERMAL_MASS as quoted; 0.7/0.3 merge and return+1.0;
  25 detector rows (24+1); five pump modes; daytype blend K=14 -> 2/3; 400-minute stale plan;
  vent CUSUM 19 half-hours ((1.8-0.3)/0.08); sysid UA floor 0.01; 127 day subsets; 72-cell D12 matrix.
- C4 history-dominated units (>half history sentences, none carrying a reason): history_ratio.py RESULT history_dominated_units=0.

## Coverage gaps
- not_reached: none of the 1114 units was skipped; each has a row.
- Issue/PR numbers (#NNNN) named in units were not resolved: the brief forbids GitHub reads (C2 issue
  half unverified for every unit naming one).
- Historical figures (e.g. "measured 97.02 entries", "3660.34 SEK", "544 k evaluations", "-3.45%") recount
  past measurements at earlier bases; they were not re-measured. Rows are judged on the present-tense
  claim beside them, pinned by the adjacent check.
- The full features.py run was stopped by its background time limit well past line 26775 (log ends after the last check printed; 0 FAIL lines); every check the range's rows cite had printed ok before it stopped.
- C3 (restatement) judged by reading only, no mechanical measure; banner headings marked no-claim.

## for D6
- docs/configuration.md:1260 (stove or flue sensor) names the same four domains config_flow offers
  (sensor, binary_sensor, switch, input_boolean) -- consistent; noted only because L3448 cites it.

## Exposure
- Read docs/configuration.md line 1260 region (to check L3448's claim). No earlier findings sought.
