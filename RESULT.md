INCOMPLETE

Reviewed head ba491cec00a9198dcaf08e053ddea48e93f0c973, base f7caa76e9c7d. The verdict will be request_changes:
`tests/features_surface.py` is red at the head, 1 of 1479, and green at the base: "the frequency watchdog's stand-down raises one persistent notice naming the entity".
Cause: its driver `_sf_stand_down` replaces `_commanded_split`, which the frequency code no longer reads. Repair: `coord._current_action = {"power": 2.0}` in its place (the same change the branch made in tests/features.py); the check is then ok.
Product code: no fault found so far (finder's harness 365 -> 0 of 1410 minutes, 48 own arms clean). Rest of the scoped gate and the mutation table running.
