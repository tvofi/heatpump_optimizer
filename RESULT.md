# ciproxy-d2-due-suite: result

VERDICT: PASS

Decision: whether D2's next head 87b3510e holds on its due disinfection cycles and test scripts.

- Command: `bash d2_late/form.sh suite python3` (run detached; log is d2_late/out/box.log)
- Exit code of the script itself: 0 (`form.sh suite ends rc 0`; failed.txt absent, so no FAILED lines)
- Checkout: detached 8df287bd; head 87b3510e, prior bf246c6a, main v11.2.0 ab7f45c2 all present
- Python 3.14.7, numpy 2.5.5 (matches the numpy pin in tests/requirements-ci.txt)

## suite.txt (script, tree, rc, FAIL-line count)

```
features head rc 1 FAIL lines 1
features_dhw head rc 1 FAIL lines 1
features_dhw main rc 0 FAIL lines 0
features_dhw prior rc 1 FAIL lines 4
features_inputs head rc 0 FAIL lines 0
features_model head rc 0 FAIL lines 0
features_plan head rc 1 FAIL lines 3
features_plan main rc 0 FAIL lines 0
features_plan prior rc 1 FAIL lines 2
generality_matrix head rc 0 FAIL lines 0
generality_matrix main rc 0 FAIL lines 0
generality_matrix prior rc 1 FAIL lines 30
guard_pins head rc 0 FAIL lines 0
```

Per the brief, these rc 1 lines are findings for the orderer, not a failed box.

## Expected result

`generality_matrix` on the head: rc 0, no FAIL line.

## Findings on head 87b3510e (rc 1)

- `features`: one FAIL line, plus tracebacks that are injected-failure paths (L-BFGS-B blow-up, disk full, read-only store, etc.), listed in d2_late/out/features-head.txt.
- `features_dhw`: one FAIL, "small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C ..." (kelvin-hours figures in the line; 0.1 kh/day tolerance).
- `features_plan`: three FAIL lines: a valve holding a combi store for the peak; a 1000 L store ceiling case (43.4 at 29.8 SEK); a day with all prices at or below 0.
- Tracebacks in features_plan-head: "number.set_value failed" and "device timeout (injected once)" are the expected injected cases; one at line 539 is `ValueError: cannot reshape array of size 0`, which also appears in features_plan-main and features_plan-prior, so it is inherited from main and not new.

## Findings on prior bf246c6a (rc 1)

- `features_dhw`: four FAIL lines (hot-water limit radiator case; Off-hour cycle; manual plan holds a cycle's time; heating pinned on does not hold a cycle back past its deadline).
- `features_plan`: two FAIL lines (all-off arm's shortfall priced; combi store at 0 C published plan).
- `generality_matrix`: 30 FAIL lines: `row_006` and `row_011` (`opt_fail:savings_oob`) and 28 combi-store rows reporting `house_loss_mismatch want=0.15 got=0.19`, plus the "one zone, limit 50/55 C" rows with `savings_oob`-style results.
- `features_plan-prior` also raises `TypeError: PlanLimits.__init__() takes from 5 to 6 positional arguments but 9 were given` (line 711). This appears only on the prior tree, not on head.

## Main v11.2.0

`features_dhw`, `features_plan` and `generality_matrix` on main: rc 0, no FAIL line. Tracebacks in `features_plan-main` are the same two injected cases plus the inherited reshape error.

## Not verified here

The per-line summaries above were extracted by a subagent reading the output files; the fails.txt entries were truncated by eye, so the full text is in d2_late/out/fails.txt and the per-script logs in d2_late/out/*.txt.
