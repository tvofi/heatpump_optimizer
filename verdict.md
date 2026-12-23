Fix review: merge 5817ec64f9407692b1a6d04a64680b9a13a85938
pending-ci: gate

Full review, first verdict on this head. The branch is `handoff/r12-eval-regret-installs`, merge base `9f0a815d3c`; main was read at `d92805c868`. No CI has run on the head, so every CI-owned result is pending. Nothing here blocks on code, tests or harness.

## Ancestor check

I listed the open pull requests with `gh api repos/tvofi/heatpump_optimizer/pulls?state=open` (50), fetched every head, and ran `git merge-base --is-ancestor <PR head> <this head>` on each. None is an ancestor. `git merge-tree --write-tree origin/main <head>` exits 0.

## Measured here

- **Diff mutants (step 1).** `mutant_run.py --diff 9f0a815d3c...HEAD` with `tests/debug_collect.py`, run per module over `coordinator.py`, `debugger.py`, `open_meteo.py` and `issued_forecasts.py`. Two survive, the same two the body names, and both are equivalent: `coordinator.py:7020 LINE_REVERT` (a return annotation) and `issued_forecasts.py:378 CONST_SWAP` (eps 1e-9 to 1e-10; the encoder writes prices to four decimals, so a non-zero spread is at least about 1e-4).
- **My own mutants**, against the same script, 11 in all. Ten are killed: raw solar taken after roof damping, raw rain taken after the liquid fraction, the fee-tuple length test at 2 and at 4, the fabricated flag inverted, the prior-price mask off, restart keeping rows, rows not persisted, the final guard off, unload keeping the listener. One survives; see note 1.
- **Finder's harness at both ends (step 2).** The card has none beyond the oracle's own self-test: 64 arms pass at base, 71 at head. On one generated 1-day v3 bundle, `installs` reads the same `C_real=3.0984`, `C_model=3.2300` and `model_gap=0.1316` at both ends. Head adds `decisions=48,published=3958,price_spread=1.0756`; `C_same` stays NO-READ at both. `debug_ingest.py` fails the bundle's schema at base and passes 20 of 20 stages at head.
- **Suites.** At the head `debug_collect.py` (232), `finite_boundary.py` (138) and `structure.py` pass, as do the gate checks of `debug_ingest.py` (24 of 24) and `dbg_bundle_gen.py` (7 of 7). `ci_predict.py` predicts no closures, fast, governance or instrument red, and lists the same 92 unpinned sites as the body.
- **Fixtures.** `env_drift.py --all` on the merge base: 57 scenarios, no unclaimed drift, no stale fixture. The claim files, goldens, `VERSION`, manifest version and notes are untouched.
- **Solve path.** The listener runs inside the solve's `try`, so an exception from it would count as a failed solve. I looked for a production input that raises and found none: prices are always extended to the full horizon, the weather series are padded, and non-finite cells become gaps.
- **Ledger.** None of the nine deleted pins' anchor lines occurs in the head's `coordinator.py`.
- **Budgets (step 14).** Score dS +0.0620, from four fewer copies of the empty-array literal, which one shared constant replaces. `class_excess_loc` falls by 15 through code that really moved to its owners. For `module_excess_loc` see note 5.
- **Not re-run, cited from the body:** `features.py`, `entities.py`, `class_ratchet.py`, `arch_score.py`, `typing_ruler.py` and the rest of the gate.

## Notes, none blocking

1. Note: test-gap: replacing `rows[gone:]` with `rows[:-gone]` in `debugger._trace_cuts` drops the newest forecast rows while the manifest says "the oldest", and `debug_collect.py` stays green. The trace blocks beside it have the same gap (`days[:-gone]` also survives), and that one predates this branch. One check on which rows remain would pin both.
   Carry: R12-HARN-D15-INPUTS
2. Note: figure: `docs/configuration.md` says a forecast row is about 1 kB and adds roughly 8 MB on the seventh day. The 1.1 kB behind it comes from the synthetic bundle. A row I built with quarter-hour prices, hourly weather and 26 prior-priced steps is 1.76 kB, which gives about 13 MB; a column that changes every step costs more. "About 1 to 2 kB" and "8 to 13 MB" would be safer, best corrected on any later push.
   Carry: R12-HARN-D15-INPUTS
3. Note: tool-refusal: `regret_oracle.read_issued_forecasts` lets `decode_row`'s `ValueError` escape on a malformed row, so the oracle ends in a traceback instead of the `Refuse` it gives for a non-list section.
   Carry: R12-HARN-D15-INPUTS
4. Note: robustness: `issued_forecasts._is_nonneg_finite` raises `OverflowError` on an integer too large for a float (`weather_stale_h = 10**400`), so `repair_row` raises instead of dropping the row; `_fmt_num` and `_is_positive_real` in the same file handle it. The encoder writes only floats there.
   Carry: dismissed: no writer produces it, only hand-edited files
5. Note: instrument: `module_excess_loc` falls by 3, but wrapping the branch's added `coordinator.py` lines at 120 characters would add 6, so that small fall depends on long lines. The base file already has 123 lines over 120 characters. The movement comes with a sound extraction, so it is not blocked.
   Carry: dismissed: existing file style, sound extraction underneath
6. Note: cost: with debug collection on and a bundle still over the 8 MiB cap, the download tries one more serialisation per forecast row. On this machine, with other jobs running, 336 rows took 9.9 to 12.1 s against 2.5 to 3.8 s without them; it runs in the executor.
   Carry: dismissed: opt-in diagnostics, off the event loop
7. Note: owner-gate: the diff changes `D15.md` step 9, which needs @tvofi's approving review. The design verdict asked for the owner's ruling between options (a) and (b) to be quoted before a fixer was dispatched. The body says it was not quoted, and builds (a).
   Carry: dismissed: the owner's approving review decides it

RESULT verdict=merge blocking=0 notes=7
