# P-R11-FREEZE-UNLISTED-MODULES

Instrument: dev/audit/harnesses/features_freeze.py. The functions involved are `home()` and `MOD2SEAM`, and the gap is `MOD2SEAM.get(m, "surface")`.

Defect: a production module that the SEAMS table does not list counts as `surface`, and nothing reports it. A PR that adds a module therefore has its spans homed to `features_surface.py`, whatever the module's real seam is. At #3907 head 4eb26dc4af, `--seam tests/features.py` homes "R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store" to `surface`. That happens because `dhw_charges` and `approach` (both new in the #3805/#3907 stack) are unlisted. By its imports the span belongs to `dhw` or `plan`. A seat that moves the span as `--seam` says would create a wrong seam script, and the only way to correct it later is a `seam_pins` raise. Pins are FROZEN under budget-raise-gate.

Proposal: `--check` refuses, and `--seam` flags, any production module under custom_components/heatpump_optimizer that is neither in SEAMS nor in EXCLUDED. The refusal names the module, so the PR that adds a module also assigns its seam in the same diff. Until it is assigned, `home()` should print `unlisted:<module>` and not `surface`. An explicit `surface` entry in the table replaces the silent default. Mutant proof: put the `.get(m, "surface")` default back, and the self-test case of a span that names only an unlisted module must go red. Null control: a span that names only listed modules homes as it does today.

Second observation, same group: both new spans' `case_select.static_needs` closures are wide. HONEST-DHW-RUNS needs 55 earlier spans and START-APPROACH needs 30, through shared fixtures (Coord/FakeHass, `_r9f13_*`, `_hsr_*`, `_T2`/`_t2_coord`, `_CT_*`). So a freeze-ordered move to a seam script means copying fixtures. That is carried as R11-ARBITER-PLANT (widened). It is noted here because `--seam` could also print the static_needs count, so a seat sees the cost before it builds.

Evidence: repair seat repair-3907, 2026-11-29. Measurements were taken on ~/hpo-seats/r10s6/repair-3907/wt at 4eb26dc4af.

Status: round-end instrument triage (tooling freeze). No overlay is needed: the coordinator's ruling for #3907 (option b, a manifest raise) avoids the move.
