INCOMPLETE

Interim, the review of f7d6eeece8bff8b983dfed4678d42699336c720b is still running. Seen so far, by the reviewer's own scripts:

1. pump_arbiter.py `_feedback_bounds`: the power-feedback loop does not read the combi stop; with a 45 °C limit it writes 46 to 55 °C.
2. pump_arbiter.py `_map_inputs`: a disinfection step on a limited combi store writes 45 °C where the base wrote the configured 65 °C.
3. off_restore.py `async_restore`: a restore cut off between two keys writes the first original a second time after a restart (same on the base).
