INCOMPLETE

Review of R13-NZONE-PUBLISH at 29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14; planted faults still running.
- B1, blocking: the head no longer joins main (307d9a2dff, since #5824): conflicts in coordinator.py (`_solve_hubs`, whose `banded` main removed) and tests/features.py. Git also leaves, with no mark, coordinator.py `_solve_readings` calling `coord._floor_widening()`, which this branch deletes, and tests/features_surface.py calling `_solve_hubs(96, banded=True)`. Carry: R13-NZONE-PUBLISH
