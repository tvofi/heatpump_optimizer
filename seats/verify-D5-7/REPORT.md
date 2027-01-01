# verify-D5-7, dimension D5, round 13

Seat D5-s7, 2 findings: 1 verify, 1 weaken, 0 refute, 0 unresolved.

## D5-s7-01: verify, low

- **value**: 58
- **metric_definition**: units of tests/features.py, among those the finder lists, whose sentence read in full with its context has no true reading, each shown by an executed predicate of recount.py; one per unit
- **method**: Re-ran truths.py and truths.py --corrected; wrote recount.py (own predicate per unit from tokenised production names, AST and runtime objects, strict and arguable tiers, code-side perturbation); wrote name_sweep.py (every backticked name of every unit resolved against the tree); read each listed unit in context.
- **reproduced**: 63 units (exact), --corrected 0, null 0 of 8; load1 2.16, thread_factor 1.00
- **independent_value**: 58 of the 63 have no true reading, 5 are arguable, 0 are true. name_sweep.py finds 7 further false units the finding does not list.
- **attacks**: What the house does wrong: nothing; a developer is misdirected, and no check guards prose. (1) Perturbation: --corrected deletes the phrase that the harness matches, so 0 is guaranteed and proves little; my code-side perturbation (production given the dead names) moves dead-name rows 10 -> 0 and the strict count 58 -> 49. (2) Arguable, so not in my count: L83750 (the lower floor moves by under a tenth of the upper), L46579 (the same comment goes on to name the per-entry record), L87605 and L87630 (omit one returned value), L18332 (true of threshold_kw called without `when`). (3) Aggregate: without the dead-name units 49, without the eight early_cutoff line citations 50; no one kind carries it. (4) Undercount: L2109, L2240, L14525, L29551, L56543, L88259 and L96523 name, in the present tense, symbols that exist nowhere; the finder's own LEDGER_M4 marks three of them false (66 false rows against the 63 claimed) and passes the other four as 'names resolve'. (5) 80 rows are 79 units in both findings together; the harness counts units, correctly. (6) Contention: counts, not affected. Related: D5-s7-02, same file and harness, disjoint units.
- **reachable**: No production path: the units are comments, docstrings and check text in tests/features.py, which Home Assistant never loads. No tests/hastub divergence applies. The reader affected is a developer.
- **class**: I5 (comments drift stale against the code); not the finder's N-comment-style, which is the C5 sentence-length class
- **seam_rule_enumerates**: no: truths.py checks a fixed list of 80 phrases and cannot find an unlisted unit; name_sweep.py finds 7 it misses

## D5-s7-02: weaken, low

- **value**: 13
- **metric_definition**: units of tests/features.py, among those the finder lists, whose sentence read in full with its context has no true reading, each shown by an executed predicate of recount.py; one per unit
- **method**: As D5-s7-01; also compared the AST of the two _baseline_dhw_economics calls behind each refill-coil check, and ran tariff.realised_peak on the burst of L4577.
- **reproduced**: 16 units (exact), --corrected 0, null 0 of 8; load1 2.16, thread_factor 1.00
- **independent_value**: 13 of 16 have no true reading; 1 is true; 2 state a true fact in a check that proves nothing
- **attacks**: What the house does wrong: nothing; a passing check prints a wrong statement to a developer. (1) L4577 is a false positive: the comment above defines the shifted fold as the plan's own [12:30, 13:30) window, and realised_peak with no offset returns 4.0, two half-windows of 4, as the message says; the finder took offset_steps=2 as the shifted one. (2) L38310 and L38374 are true sentences, since _baseline_dhw_economics takes no wood input; their defect is different and real: both arms are the same call (2 of 2 AST-identical), so the comparison cannot fail under any deterministic production mutation. L38310's _de_state_wood is never passed. That part of the finding stands, as a vacuous comparison, not as a contradicted label. (3) Severity stays low; the weakening is of the count, 16 to 13. (4) Perturbation weakness as in D5-s7-01. (5) Leave-one-out: every remaining unit is counted alone, so the total falls by 1 each. Related: D5-s7-01, same harness, disjoint units.
- **reachable**: No production path: the units are comments, docstrings and check text in tests/features.py, which Home Assistant never loads. No tests/hastub divergence applies. The reader affected is a developer.
- **class**: I5 (stale text against the code) for 13; the two self-comparing checks are a vacuous-check matter and not this class
- **seam_rule_enumerates**: no: truths.py checks a fixed phrase list; it does not derive labels from their conditions

## Ledger miss rate, D5-s7

30 rows with verdict `true` drawn with random.Random(13) from each ledger (sample_ledgers.py; the rows are in sample_LEDGER_M3.tsv and sample_LEDGER_M4.tsv).

- LEDGER_M3.tsv: 1/30 (3.3%)
  - L6524 'a flat spec solves identically regardless (deterministic)': both arms are the same call with the same arguments, so 'regardless' is unsupported
- LEDGER_M4.tsv: 2/30 (6.7%)
  - L17478 'cop_scale 0.6 sits +0.091 K above the floor': sample_numbers.py coil measures +0.4645 K; false
  - L77864 '4.081 with no valve': sample_margin.py measures 38.172 on the present code; unsupported

How the 60 were checked: helper seats collected code quotations for each row; I read the text of all 30 sampled comments (M4) and the context of 9 of them, and the text and context of the 11 sampled labels (M3) the helpers left open; the other rows rest on the code the helpers quoted. I executed the numbers of L12011 (31.2 C: the free draw ends between 31.2 and 31.4 C, holds), L17478 and L77864. Statements about history, owner figures and device models in the samples cannot be measured from the tree; they were not counted as misses, so the rates are lower bounds.

## Leads (no new finding)

- L17478 and L77864 state numbers the present code does not give (above).
- L2109, L2240, L14525, L29551, L56543, L88259, L96523 name symbols absent from the tree (name_sweep.py).
- L6524 compares a solve with itself.

## Limits

- The export holds AppleDouble `._*.py` files that stop tests/features.py at line 12360; sample_numbers.py coil and sample_margin.py ran in a scratch copy without them. The measured tree was not changed.
- A full run of tests/features.py in that copy was started and stopped unfinished once its one purpose, the L77864 number, had been measured directly. Its 4 failing checks up to there are listed below and not diagnosed. The same four fail in the measured tree (run on 2027-01-01), so the scratch copy is not their cause.
  - FAIL sustained evidence does move it
  - FAIL the learned derate lowers the COP the optimizer uses
  - FAIL the ambient humidity selects the bucket that was learned  [3.062 vs 3.062]
  - FAIL an explicit humidity still wins over the ambient default

## Harnesses

recount.py (both votes; --code-fixed), name_sweep.py (--strip), ledger_tally.py, sample_ledgers.py, sample_numbers.py (slab, coil), sample_margin.py. Each header says how to run it; recount.py and name_sweep.py need truths.json from `truths.py --out $HOME/work/d5`.
