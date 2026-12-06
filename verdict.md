Design review: approve a15b43a718f7765f20413e1372b6cf36cd7209b9

Reviewed at a15b43a718 (detached), judged against base 0718b3c629. The note's base 8a9c9a5e54 is an ancestor of 0718b3c629, and sysid.py, tests/guard_pins.py, tests/mutation_table.py and tests/mutation_survivors.json are identical between the two; only an unrelated ledger row file differs.

Checks made:
1. Seam: no production line changes. tests/guard_pins.py is the sysid pin owner (R11-D3-PINS-sysid parts A1, A2, B and C at guard_pins.py:2269, 2380, 2561 and 2824; recut heads 401d23b6dd and bac895f5d1 are ancestors of the base). No second owner.
2. Scope: from the repo root, the enumerator `unpinned_sites(load_budgets(), inventory([sysid.py]))` at 0718b3c629 gives 41 sites on 33 anchors, the same set the §3 table lists. The 5 drained pins in ea7829e1cc:seats/sysid/pins.json are the GUARD_OFF anchors 036bc6d8, d2773033, e0931a59, ebe7af8b and 72abb7dd, all killed_by tests/guard_pins.py, run head 004f30d3f5. tests/mutation_survivors.json holds 6 sysid rows, including f55b7c97, as the note says.
3. Sibling sites: there is nothing unpinned outside the table. Open PRs #4146 and #4134 also append to tests/guard_pins.py, but neither touches a sysid section, so the note's append-only claim holds. No other open design/* ref claims sysid.py.
4. Equivalence rulings, checked site by site against the source:
   - 2136: confirmed. step() returns at 2097 when inactive, so at 2134 the phase is STEP or RELAX; abort() sets PHASE_ABORTED, and execution falls through to the final `return None` at 2151.
   - 2323 and 2381: confirmed. The 2286 guard gives rows ≥ 5, and n_cols is 4.
   - 2382a and 2412: confirmed. At sigma2 = 0 the mutant subtracts 0×finite: col_scale is floored at 1e-12 and dts > 1e-3.
   - 2485 and 2531: confirmed. The solution has 4 rows or 2 (from the a[:, :2] fallback), and drift is set exactly when it has 4.
   - 350: refuted (Carry item 1).
5. D12: the diff is test-only and sysid.py stays byte-identical, so the matrix rows are unchanged and the null control covers them. Accepted.
6. Cost: L, one PR, one test file plus ledger rows. This fits the group's size.
7. vacuous_probe (proto/vacuous-probe) at the base: PASS, 0 changed production files, rules A/B/C all 0. There is no code at a design SHA.

Notes for the fixer:
- 350 (ccc76a52, `while remaining > 1e-12` → `>=`) is NOT equivalent. The note measured it only from a held state with step_hours=1e-12 and q up to 1e6. A tie reached with the slab heated separates it. Measured on the base with venv-ha, calling `_predict_step_excursion_plant(HousePlant(ua=0.2, capacity=2.0, gains=0.3, slab_mass=8.0, slab_transfer=1.0), 20.0, 0.0, q, 1e-12, 2e-12, dt_hours=1e-12)`: the original returns (0.0, 0.0) at every q tried, and the mutant returns (1.25e-10, 1.25e-10) at q=1e15 and (1.28e-13, 1.28e-13) at q=1e12. 2e-12 − 1e-12 == 1e-12 is exact. Pin it as a kill (assert final == 0.0 at q=1e15), with mutant_run --spec proof. The tally becomes 24 killed, 12 equivalent. Carry: R11-MUTPIN-sysid (item 1)
- Every "equiv" ruling that rests on a float tie (2382b, 2470 ×2, 2552b, 2590b) is provisional until the fixer's own nextafter search fails, as the note's §4 rule says. The search must start from a moving state, not only a held or noise-free one: item 1 shows that a held-state search misses the tie. Record each search's inputs and its result in the triage reason. Carry: R11-MUTPIN-sysid (item 2)
- §5 step 2 says `--anchor` confirms "both sites" on every two-mutant anchor. That contradicts §3 for 9174794d and 0eeb79b8, whose b mutant survives. Run the ulp search on those b ties first: a tie that is found makes the anchor fully killed and removes the standing PIN NOT REPRODUCED line in `pin_reverification` (mutation_table.py:3319). Only if the search fails, use the killed_by row with the b equivalence in its reason, as the note designs. Carry: R11-MUTPIN-sysid (item 3)
- 1256 and 1925 were not spiked. If 1256's _valve_drive patch cannot isolate the first two calls, the note's fallback (equivalent, with a measured search) stands. Carry: R11-MUTPIN-sysid (item 4)
