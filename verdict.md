Fix review: merge d7bd2488e2c120f28673ec6a77ea4eaccef149d7

Second review round, a delta review: `24f868b24820a04685caf64474847012704322b1...d7bd2488e2c120f28673ec6a77ea4eaccef149d7`, plus each item of the first round's block. Both heads share the merge base 7aaeca63.

## The first round's block, item by item

1. **mutation-vacuous: resolved.** My own mutants, each an exact-text edit in a private copy of the head, null control green (`ev/mutants.txt`):
   - `_month_coverage` `and` to `or`: killed by `R12-SCEN-PIN-2`.
   - `_month_coverage` `or` to `and`: `features_surface.py` stops on a division by zero, rc 1. A crash, not a named check, as the body says.
   - The `_external_installed` caller guard off: killed by `R12-SCEN-PIN-3`.
   - `_resolve_entity_price`, `if entity_state is None` off: survives, and is triaged `equivalent`. The triage holds by reading: a None state gives an empty `raw_state` and no attributes, so the next guard returns the same value.
2. **class-open (#4708): resolved.** The finder's `M8-C --list` returns 4 sites at the reviewed head and 3 at this one.
   - `wood_fuel._scan_wood_night` now prices through `heat_price.raw_heat_prices` and skips `None`. The first round's probe, a None or NaN price tomorrow, moves from `(0, True)` to `(0, False)`; the two known prices do not move (`ev/night_both_ends.txt`).
   - `dhw_planner._plan_dhw_min_cost` and `optimizer.row_cost` are dispositioned in the body. I read the path: `_known_prices_for` drops non-finite rows, `_price_series` returns None when no row covers now, the stored price shapes and variances are bounded on load, and an entity fee that is not finite becomes 0. The new `finite_boundary.py` checks drive this; with `_raw_value` keeping non-finite rows both fail (`ev/finite_drive.txt`).
3. **class-open (#4700): resolved.** `M5_pin.py --list-unpinned` reads 135 sites at the reviewed head and 73 at this one (scenario_savings 31, scenario_offer 13, room_source 29, process_plant 0). The body states the 73 as residue and says `Refs #4700`, so the issue stays open for them.
   - I drove 8 of the 60 added pins, a seeded sample of those whose recorded mutant text applies to one place: all 8 are killed by the driver the row names, 2 of them by a crash.

## The delta's production change

One function, `_scan_wood_night`, 3 lines in and 3 out. I did not widen the review beyond it.

- Mutants: the fix reverted, `None` read as free heat, and the cooling flag flipped are all killed by `wood_advisor.py`.
- Null control, mine and not the body's: 20000 seeded all-finite plans, with numeric text, zero and negative prices, bad COPs and short COP lists, give the same digest at both heads, `b928230149b8658bdcff77fc85fb42c4a7248698`. All four answers occur. I did not re-run the body's own digest.

## Finding

- The first round's `scenario_offer._extract_series` display-unit finding is untouched here. It is not introduced by this PR and does not block. Carry: #4732

## Evidence

- RESULT M8-C: seams_heat_price 4 to 3, disagreements 55 to 55.
- RESULT M5_currency_owners at the head: inline_copies 0, shared_helper_callers 3, disagreements 0.
- RESULT M5_pin --list-unpinned: ledger_unpinned_sites 135 to 73.
- `mutation_table.py --max 0` against the merge base: 586 unpinned sites, 654 at the base, as the body says. This run counts sites and drives no mutant.
- Unmutated at the head: `features_surface.py` 852, `wood_advisor.py` 33, `finite_boundary.py` 140 and `config_flow_steps.py` 1041 checks, all passed.
- Architecture score `dS +0.0000 NULL` against the reviewed head and against the merge base. `structure.py` passes.
- `env_drift.py --all` against the merge base: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57` (`ev/env_drift.txt`).
- `VERSION`, the manifest, `RELEASE_NOTES.md`, every `*_budgets.json`, `tests/closures.json` and the golden and claim files are untouched against the merge base.
- `git merge-tree --write-tree origin/main` is clean at main 733cc7fc.
- The CI proxy seat's result for this head (`ciproxy/4842-d7bd2488`) reads `VERDICT: PASS`, scoped gate and 83 self-tests on the merge with main 733cc7fc. I cite it and did not repeat it.
- The failed `gate` run at 24f868b2 was the gate refusing while another run at that head was still being judged; a later `gate` run there succeeded.
- `carry_audit.py check` on the PR body: 0 findings, 0 unrouted, rc 0 (`ev/carry_audit.txt`).

## Not settled when this was written

- Live CI at this head is unfinished: `tests / mutation`, `tests / coverage`, `tests / closures` and the four `tests / fast` shards had no conclusion. This verdict does not vouch for them.
- `gate` shows one failure at this head, at 2026-12-23T10:10Z. Its log says only `run(s) [51284313211] at this head are still being judged; their gate decides`. It reports no failed check, but it needs a green `gate` before merge.
- Not re-derived: the body's typing figures, its scoped gate and its `mutant_run.py` PROOF line; that 73 undispositioned sites survive their drivers is the body's measurement, not mine.
