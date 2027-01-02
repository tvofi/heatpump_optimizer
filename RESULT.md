INCOMPLETE

Design note 6f20c0ac05e157769dc6158b231d866d328569d4, its prototype run by this seat.

1. (blocking, stands) Commit 2 changes plans of homes that never set a day temperature: an away house with no return inside the plan keeps `away_until` None and has `comfort_temp_day` itself set to 16 (`away.py` `_setback_fields`), so `_band_targets` takes its day steps for ordinary ones and counts the band from 21: 5 K in place of 1. First reading, 1z no tank, cold day: plan differs, room 16.68 to 17.06. design.md says away steps keep theirs. Wider count running.
   Carry: R13-SEAM-OBJECTIVE
