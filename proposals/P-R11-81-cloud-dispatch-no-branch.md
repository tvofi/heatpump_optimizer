# P-R11-81 cloud_dispatch refuses a roster group with no branch

Onset 2026-11-19T00:11Z. `cloud_dispatch.py --role fixer --group R11-CARRY-ROOM-LIFT` refused "a published seat needs a topic ... or a --pr", and `--topic` is refused with `--group` ("the roster gives the topic"). A group not yet started has no branch, so neither form publishes a fresh payload.
Workaround: fire the earlier payload (dispatch/fixer-r11-carry-room-lift 2e28d1ce, 2026-11-18T02:57Z) with a trigger note to re-read the roster brief at origin/main. Cost about 3 min per use.
Proposal: derive the topic from the group id (lower-cased) when the roster carries no branch, or accept `--topic` with `--group` when the roster has none.
