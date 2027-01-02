Fix review: merge ea61fa1b8c0ad220834ce4a046da6c0e8d30302f

Delta review (round after approved `27852e18712c`) of `27852e18712c..ea61fa1b8c0ad220834ce4a046da6c0e8d30302f` on `handoff-wip/r13-honest-saving-2`:
- `e34b063599` `fix(tariff): a month that comes back from a clock stepped back keeps every peak (#5490)`
- `7eca3ea9ae` `Merge origin/main 463533c559bf into R13-HONEST-SAVING`
- `90f02491de` `test(ledger): the month comparison of a month that comes back is an equivalent mutant`
- `3089abc640` `test(ledger): the equivalence record in its canonical form`
- `996ad665a5` `test(tariff): a month that comes back the day of its peak keeps it; one pin`
- `ea61fa1b8c` `test(ledger): the same-day bound's pin`

`dev/governance/roles/` diff between `merge-base origin/main HEAD` and `origin/main` (`5d4513b465`): 0 lines.
`VERSION` (`12.0.0`), `manifest.json` `"version"`, and `RELEASE_NOTES.md` heading are untouched relative to `463533c559bf`; `# claims-for: 12.0.0` matches `VERSION`.

## What was run (logs under `logs/`, SHA first, exit code last)

- `logs/01-probe-dated-back.log` (`rc=0`): independent probe of `PeakTracker` (`observe`, `close_ended`, `billing_statements`, `window_snapshot`, `as_dict`/`from_dict` JSON round-trip) comparing `27852e18712c` vs `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f` across 1 min, 1 h, and 1 d step-backs within a month, across midnight, across month ends, `Europe/Stockholm` autumn DST fold + month-end `-1min`, repeated bounces, legacy stores without `closed_days`, higher step-back readings, list aliasing, and `close_ended`/`window_snapshot`.
  - BASE `27852e18712c`: `SUMMARY passed=34 failed=2` (`hs_strayed_back` `(1.0, 2.0)`, `repeated bounces across month end` `2026-10=1.0 2026-11=4.0`).
  - HEAD `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f`: `SUMMARY passed=36 failed=0`.
- `logs/02-probe-matrix-288.log` (`rc=0`): 288-case matrix at `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f` (`oct->nov`, `dec->jan`, `feb->mar-2026`, `feb->mar-2028` x `1min/1h/1d` x `window_minutes` `15/60/120` x `distinct_days` `True/False` x `peaks_averaged` `1/3` x restart `False/True`), plus 3-peak October `-1min`, `nov1 00:05 -> oct31 23:55 -> nov1 00:00`, and `NaN`/`-1.0` kW dated back.
  - `SUMMARY checked=288 fails=0`.
  - `3-peak-oct-nov-minus1min: [('2026-10', 4.0), ('2026-11', 6.0)]`.
  - `nov1-0005-oct31-2355-nov1-0000: [('2026-10', 3.0), ('2026-11', 4.0)]`.
  - `invalid-kw-dated-back: 2026-11 [] 2026-10 [5.0]`.
- `logs/03-targeted-mutants.log` (`rc=0`): direct mutant evaluation on the three `#5490` sequences (`strayed`, `back`, `same_day`), comparing `27852e18712c`, `ea61fa1b8c`, and six mutants (`SUMMARY cases=8`):
  - `BASE 27852e18712c`: `{'strayed': [5.0, 2.0], 'back': [1.0, 2.0], 'same_day': [5.0, 4.0]}`
  - `HEAD ea61fa1b8c`: `{'strayed': [5.0, 2.0], 'back': [5.0, 2.0], 'same_day': [5.0, 4.0]}`
  - `MUT _dated_by RETURN_DEL 0ca374e5`: `TypeError: cannot unpack non-iterable NoneType object` on all three.
  - `MUT _dated_by CMP_BOUND e3996a05`: `same_day` drops to `[5.0, 1.0]`.
  - `MUT observe CMP_BOUND 743ba3d9`: identical (`[5.0, 2.0]`, `[5.0, 2.0]`, `[5.0, 4.0]`); genuinely equivalent because line 292 is reached only inside `if month != self.month:` (line 284), and neither `month` nor `self.month` changes before line 292.
  - `MUT observe FLIP month > self.month`: `strayed` `[5.0, 9.0]`, `back` `[1.0, 2.0]`.
  - `MUT observe drop month<self.month arm`: `back` `[1.0, 2.0]`.
  - `MUT observe != to ==`: `strayed` `[1.0, 2.0]`, `back` `[1.0, 2.0]`, `same_day` `[1.0, 1.0]`.
- `logs/04-mutation-ledger-checks.log` (`rc=0`): canonical JSON formatting (`indent=2, sort_keys=True`) verified for all three added ledger files, candidate site matching on `tariff.py` lines 199-206 and 282-297 (all 6 sites pinned or triaged equivalent), and `mutation_table.py` form checks:
  - `SUMMARY {'layout_problems': 0, 'ledger_form_problems': 0, 'triage_problems': 0, 'verdict_form_problems': 0, 'stale_pins': 0}`.
- `logs/05-merge-audit.log` (`rc=0`): merge join audit for `7eca3ea9ae` (four conflicted files: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/features_model.py`, `tests/features_plan.py`; auto-merged via drivers: `tests/structure_budgets.json` `16578`, `tests/golden/claimed_drift.txt`, `tests/closures.json`), line-preservation check across all 10 3-way-touched files (`tests/features_model.py`, `tests/features_plan.py`, `tests/golden/claimed_drift.txt`, `tests/closures.json` have `p1_absent=0 p2_absent=0`; `tariff.py` unchanged at `1408` lines vs `27852e18712c`; `setupFrame` identical to `463533c559bf`; zero `setup.assistant`/`assistant_title`/`hpo-suggest` hits), and current `origin/main` `merge-tree` check.

## Notes

- Note: dirty-vs-origin-main: `origin/main` has moved 4 PRs past `463533c559bf` to `5d4513b465e22e06619aaa85cc5be2b5debe917a` (`#5822`, `#5823`, `#5824`, `#5825`); `git merge-tree --write-tree --name-only origin/main ea61fa1b8c0ad220834ce4a046da6c0e8d30302f` exits `1` with conflicts in `tests/features_cycle.py`, `tests/features_surface.py`, and `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (both sides rewrote `coord_dhw` and `coord_all_features`). Carry: fixer/orchestrator merges and hand-resolves against `origin/main` (`5d4513b465`) before landing.
- Note: date-granularity-forward-return: `nov2->oct31->nov1` drops the Nov 2 peak (`6.0 kW`) on forward return to Nov 1, and `fwd+1h` across month end (`Oct 31 23:30 -> Nov 1 00:30 9.0 kW -> Oct 31 23:45 -> Nov 1 00:00`) keeps `9.0 kW` on the same day. dismissed: pre-existing date-granularity behaviour identical at `27852e18712c` and `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f`; without external clock trust `[Nov 2, Oct 31, Nov 1]` is indistinguishable from a wrong forward clock, and same-day `<=` is explicitly pinned by `996ad665a5` + `ea61fa1b8c`.
- Note: distinct-days-false-reopen: stepping back 1 min / 1 h / 1 d across a month end with `distinct_days=False` and `peaks_averaged=3` closes and reopens windows so extra `1.0 kW` samples enter the top-3 mean (`oct 3.0`, `nov 2.5` vs `4.0` under `distinct_days=True`). dismissed: pre-existing `_close_window` behaviour on month change, identical at `27852e18712c` and `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f`.
- Note: single-closed-month-slot: stepping back 2 months (`Dec -> Oct -> Dec`) evicts the intervening month (`Nov`) because `PeakTracker` keeps one `closed_month` slot. dismissed: pre-existing 1-slot design, identical at `27852e18712c` and `ea61fa1b8c0ad220834ce4a046da6c0e8d30302f`.
- Note: docs-dashboard-card-tightening: `docs/dashboard-card.md` keeps `463533c559bf`'s narrow-dialog/editor paragraph verbatim and uses the branch's tightened wording (`Numbers and clock times follow the number and time format of your Home Assistant profile...`), dropping `463533c559bf`'s phrase `like Home Assistant's own cards`. dismissed: intentional sentence-cap tightening already present at approved `27852e18712c`; no substance lost.
- Note: superseded-card-wip: `p1_absent` counts in `heatpump-optimizer-card.js` (`19`), `tests/card.mjs` (`5`), `tests/card_browser.mjs` (`1`), and `tests/features_surface.py` (`2`) come from the branch's earlier WIP merge `f6740a7e47` (`4fca91e5d5`) superseded by `463533c559bf`'s finalized commits (`49ea8306b1`, `21fd6d599d`); `p2_absent` is `0` in all four files, `setupFrame` is identical to `463533c559bf`, `_CP_RULE` is intact, and zero `setup.assistant` strings remain. dismissed: nothing lost from either side's finalized changes.
- Note: empty-self-month-unreachable: with synthetic `self.month=""` and `self.closed_month="2026-10"`, `month < self.month` (`"2026-10" < ""`) evaluates `False` so `_dated_by` runs; unreachable from `PeakTracker.observe` because line 294 only populates `self.closed_month` when `self.month` is truthy. dismissed: unreachable state.

## NOT RUN

Whole runs are green already and were not repeated:
- `tests/run.sh`, `tests/replay.py`, `tests/stress.py`, `tools/pr/prepr.sh` (scoped or unscoped)
- full `tests/features_plan.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/features_cycle.py`
- `tests/mutation_table.py --anchor ...` / `--scope changed`
- `tests/structure.py`, `tests/env_drift.py --all`, `tests/entities.py`
- `tests/card.mjs`, `tests/card_browser.mjs`, Chromium card captures
- `dev/audit/harnesses/r13_honest_saving.py` (whole golden scenario sweep)
- `coordinator._roll_month` / `_on_power_event` end-to-end Home Assistant runtime integration (only `PeakTracker` + `MonthlyLedger` were exercised directly; `coordinator.py` callers were inspected statically)

RESULT delta_probe_head=36/36 passed
RESULT matrix_288=288/288 passed
RESULT targeted_mutants=8/8 checked
RESULT mutation_ledger_problems=0 count
RESULT role_diff_vs_origin_main=0 lines
RESULT merge_tree_origin_main_rc=1 conflict
