# A10 — D5 seat D5-s7, tests/features.py L80391-end (baseline 20d2f3a9e5)

units=1114 rowed=1114 (text_ledger check over my rows: orphan=0 malformed=0; the seat-wide `unrowed` are other seats' units)

## Verdict counts
claim true=1033, stale=11, false=1, unverifiable=4; no-claim=65 (bare noqa tags).
text_ledger check (seat-wide, my ledger): RESULT units=4456 RESULT rows=1114 RESULT claims=1049 RESULT false=1 RESULT stale=11 RESULT true=1033 RESULT unverifiable=4 RESULT orphan=0 RESULT malformed=0

## Findings: 3 (findings.jsonl)
- A10-1 C1 (low): the 11 early_cutoff.py line citations in the round-5/6 early-cutoff block (L84362-84935, "Line numbers are of early_cutoff.py at this head") all point at other code at baseline; each guard sits 17-25 lines lower; the `0 <= i` chain the 251 comment describes is gone (`plan_step_index`). Harness ec_line_cites.py: stale_citations=11 -> 10 under a comment fix; null: the pinned `sysid.py:1795 at main 78d3b40221` citation resolves (1).
- A10-2 C1 (low): L101154 says the start-counter perturbation is "40 minutes into the second on phase"; perturb=(90+40,5) lands 40 min into the FIRST on phase. Harness sce_perturb_phase.py: mismatch=1 -> 0; null: "between two refreshes" holds (1).
- A10-3 C5 (low): 108 of 1114 units hold a sentence over 40 words (text_ledger's splitter after dropping `#` markers and noqa tags). Harness c5_long.py: 108 -> 107 after splitting one sentence; null: 0 at a 400-word limit.

## Non-findings (checks that held)
- C2: every backticked/snake_case identifier and path in the 1114 units (579 tokens) resolves: `git grep -F` over the tree excluding tests/features.py, then the 29 features.py-local names (fixture helpers, parameters such as `tick_at`, `defrost_from`, `_CF_T0`) each found in non-comment code of features.py. Missing: 0.
- Numeric claims re-derived (all true): 13/32, 3/16, 3/32 bound (L80774); FOLLOW_ASK_SPAN 1.15 -> levels 0.9325/1.0724, MIN_SAMPLES 48, WINDOW 336, COP_HOLD_HORIZON_S 7 d (L80718); clamp bases 0.53619/1.49200 (L80724); 4.8 % over a 2.1 kW ask (L81474); 194.5 (L81906); 5.230461 kW and 5.2325 (L83596); 5.22 / 5.222035 (L83957); flow age limit 30 min (L83687); heat-counter 180 min (L88712); FAULT_HOLD_AFTER 10 min (L91539); return gate 20 degC (L83248); settle tail 3.68/7.84 h (L89220); 14.92 h and 34.32 h (L89276/89278); derate limits 1/6, 4/9 (L87955, L88015); 501 s median from 492/510 s (L97811); 0.27 Hz/min, 2.3x (L96532); draw law 1.2 kW @52 Hz, 1.95 kW @80 Hz (L96493); forecast push 0.2/0.3, 2.625, -0.35 and why-now unclipped percents 75/-25, 88.9/-11.1, 14.3/-85.7 (L95402-95427, slot_drivers.py:116-128 evaluated); refresh period 30 min vs phases >= 60 min (L101147); N_ON 5, PRIOR_N = N_ON (L99447); SLAB_SEED_MAX_ABOVE_ROOM_K 12 (L100995); CLAMPED_DEFAULT_START_PRICE 0.1 (L100682); 2.5 settle spans (L105052); _CP_T0 23:00 UTC (L94725); 2.4 kW configured floor (L88836); sysid.py:1795 at 78d3b40221 (L105381); feedback constants 0.2/0.01/0.1 and 25.8, 1.375 (L97148-97227); step 40 = 22:00 (L102341); -18 s / 36 s jitter (L88452).
- The R.check outcomes of the full script run (`PYTHONPATH=tests/hastub python3 tests/features.py`, log A10/features_run.txt): completed, EXIT 0, 'ALL 6488 FEATURE CHECKS PASSED' (6630 ok lines incl. sub-rows, 0 FAIL); 664 claim rows cite the R.check(s) in their span matched by label in that log, 336 claim rows (inline comments, helper docstrings) have no check in their span and cite the executed run plus the code read.

## Unverifiable (4)
- L96493 and L103401 cite design-note SHAs 1442f906, d3623f5b, 9aa450f5, f10dd418: none is an object in the repository (their design/ branches are absent); the mechanism statements around them hold.
- L100222 "the margin measured on x86_64 is 0.70": the check asserts >= 0.01 and prints no margin.
- L84908 CI shard survivor counts at a15508b7a: CI output, not in the tree.

## Method and coverage gaps
- Every unit was read with the code that follows it (units.json + ctx dump); claim rows cite the following R.check(s) and their ok/FAIL in the full-script run, plus the C2 token resolution. Specific numeric claims were evaluated individually (overrides.json lists the 49 units with their own commands).
- Honest limits: for most behaviour claims the executed check is the test's own assertion passing in the run, not an independent re-derivation of the comment; history sentences (C4) were not measured mechanically and no C4 finding is filed; C3 restatement was judged by reading only (none judged failing).
- not_reached: none.

## Exposure
Comments cite earlier finding ids (D16-s2-*, D7-s3-*, D1-s*, R10-*/R11-* group names, #NNNN issues); none was looked up.

## for D6
- none met in this range (test comments only).
