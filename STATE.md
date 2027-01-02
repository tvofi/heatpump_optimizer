# State at the stop, 2 January 2027
The run ended at its time limit, 01:50Z. RESULT.md holds every answer found, and its last line names what is left.
The scripts run again, with HASTUB_TZ=Europe/Stockholm set:
- `trial_shape.py <checkout of the feed branch> <home-assistant/core at 2026.12.4, with tests>`: answers 2, 4, 5 and 6, the Oslo date, clock changes, the notices.
- `trial_state.py <the same two>`: answer 2, the source that looks like a price sensor.
- `trial_when.py <checkout of the feed branch>`: answer 3.
- `trial_dead.py <folder holding pynordpool>`, with `python -I`, once for each library version: what a dead service costs.
Their last output is in the `.txt` file of the same name. No production code was changed.
