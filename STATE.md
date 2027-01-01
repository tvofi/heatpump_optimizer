# State, review-r13-comfort-money
Base 4989674191, looked at to 5c0be48e77 (docs only after 28f623414d).
Done: the production diff read; a home's life through migration, load, cycle, rollback (`harness/life.py`, `harness/roll.py`, run from a tree root); F1 and F2 settled at d6a6c90442; the currency table equals the ECB's list of 15 December 2026, all 29 codes.
Done: `harness/rows.py`, 14 houses at both ends: the krona plans are the same bit for bit in all 14; euro and yen cost what the krona does, most added breach 0.025 K h.
Done: 15 mutants by `harness/section.py` at 28f623414d: 14 killed by the #5184 checks; `comfort/per_currency` out of store_schema.py survives them and is being run against finite_boundary.py.
Done: the designer's 50 houses at the head, no house with more than 0.03 K h added breach; bought energy differs up to 20 % (`capacity_tariff_15min`), but the whole objective stays within -1.5 to +1.4 % (`harness/cap15.py`, `harness/twozone.py`): heat left at the end, the solver tolerance the design states.
Done: the finder's harness at both ends: cost at a tenth of the money 1.09..1.87 before, 0.98..1.05 after; added breach at 20 times 0.350 K h before, 0.000 after; clamped starts -20/+15 before, +3/+4 after.
Done: structure ratchet passes, no raise. F3 settled at 5c0be48e77.
Running: the surviving schema mutant against finite_boundary.py.
Next: at `Fix done`: the delta, scoped gate, mutation table, closures, body and release note.
