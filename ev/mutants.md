Mutants on the 88f17c367a resolution hunks, worktree at 93ce210c1e, each restored with git checkout:
M1 desired(): `sweep_floor_c=state_for(coord).sweep_floor_c if _flow_unit(...) else None` -> `sweep_floor_c=None`
   PYTHONPATH=tests/hastub python3 tests/features_surface.py -> rc=1, 2 of 125 FAILED
M2 _map_inputs(): drop ` if sweep_floor_c is None else sweep_floor_c` -> rc=1, 2 of 125 FAILED (same two sweep checks)
M3 desired(): main's `boosted=_boost_live(...)` -> branch's `_boosted(...)`:
   features_surface 125 pass (not its pin); features_block.py from R.section("R11-SEAM-actuation-release ...") to
   "# ---- B14 (D7-s1-05)": unmutated ALL 101 PASSED; mutant 1 of 101 FAILED (D16-s1-03 indoor boost, (21.0, 23.0))
