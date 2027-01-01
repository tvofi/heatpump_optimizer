# R13-INPUT-RANKING: one list of what to add next (draft, in progress)

Base `handoff-wip/r13-settings-table-wip` b98e37619a with `handoff-wip/r13-card-helpers-wip` 013acfd5ac (they merge cleanly). Findings #5101, #5183, #5207, #5466, #5488, #5506; ADR-R13-009.

- `setting_ranges.py` owns what is mandatory: a row that is required and has no default. New `input_rank.py` owns the optional inputs in the order they help: key, rank, gain, what is lost, measured or estimated.
- The first setup, its last page, the overview, the card and the Sensor-Gap Advisor read that one list. Gone: `topology.rank_sensor_gaps`, `topology.rank_sensor_advisor`, `thermal_model.feedback_gaps`, the gap terms in `sensor.py`, the typed "recommended".
- One order for money and comfort: a month's electricity plus comfort at the plan's own comfort price, measured in a closed loop over kinds of house (`worth.py`, running).
