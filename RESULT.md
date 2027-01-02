INCOMPLETE
Job c-nzone-publish: second reader from the home's side, R13-NZONE-PUBLISH at a74a6be3df (merge base 4989674191).

Findings: none proven yet beyond what the first reviewer already has (F1 to F7, not repeated here).

Followed and found right (by reading)
- D5-s4-01, schema half: a moved zone box passes schema, handler, options, describe_setup and the card unchanged; the check "layout: every box a zone group draws can be moved" calls the real schema and fails without the change. The comment half is the first reviewer's F7.
- The exemption for `zones` and `zone_forecast` in the card comparison is gone; the roster group holds no open carry.
- `held_at` uses the bands, the widening and the holiday dates the solve uses.
- `zone_forecast` has the offset and the length of the room series on both solve paths; no reader of the horizon walks over all columns.
- No store or entry version changes, so the first day after the update from v12.0.0 needs no migration.

Unread: a thermometer that arrives a cycle late after a restart; going back to v12.0.0 with a stored zone position; the verdict codes' words in six languages.
