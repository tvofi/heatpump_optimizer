Fix review: merge 3e7dd8f4b75ec05e0268e110c4086301e9201ec2

Second review, handoff head 3e7dd8f4, base 7e94959a, body 7c25ac8d (its head SHA is the one measured). The first verdict blocked 40f28ce0 on three texts. All three now hold against the code, in `strings.json`, `en.json` and the five translations. The delta is those texts and one new check in `tests/features_surface.py`; no production Python line changes.

## The three blocking points of 40f28ce0

1. **Fact 5, pre-fill source: resolved.** `dhw_setpoint` keeps both routes, `heat_pump_capacity_limited_entity` names the published definition only and says it is the switch, and the other four name the name match only. That is what `device_prefill._SOURCES` and `name_match.ROLE_FILTERS` hold. The new check derives the routes from those tables and from `modbus_prefill.infer`: 878 of 878 pass at the head, and 7 fail over the catalogues of 40f28ce0, one per catalogue. Three plants of my own are each refused: a false definition route in sv, a dropped route in de, and one of the set-point's two routes removed in en.
2. **Fact 11, reset action: resolved.** The action now also lists the operating mode and what was learned about a room heat source. `_FACTORY_VOID` names neither `mode` nor `peaks` in the accuracy store, and the room-source store (`boost._room_source_store`) is not in `_restored_stores`. The action and the options page now agree.
3. **Fact 6, hand switch-off: resolved.** The text says the next planning cycle that asks for the pump, or earlier where the plan switches it from off to on. `pump_arbiter._supply_half` writes on `on != last` or a held write. The finder's `exec_fault.py` (sha1 eafca022) at the head: plan already on, back at minute 30, 27 min after the switch-off; plan going from off to on at 15, back at 15, 12 min; no fault, 27 min. Switched off at 28, the minute 30 cycle is held and the pump returns at 38, which is the minimum pause the text puts first.

The translated texts were compared with the English by reading the word diff: same routes, same kept items, same conditions in da, de, fi, nb and sv.

## Contract steps

- Merge: `git merge-tree --write-tree origin/main` at main 29be5a78 exits 0; main merges cleanly. Main's own later change to these catalogues is one added error text.
- Mutation proof: the 21 text checks of `tests/entities.py` pass at the head and all 21 fail over the base's catalogues.
- `f_false_rows.py wizard` (sha1 f84c2e73) runs at the head, rc 0. It drives the code and not the text, so it cannot see this delta; the new check does.
- Drift: `env_drift.py --all 7e94959a` checked 57 scenarios, no unclaimed drift, rc 0. The branch claims nothing.
- `structure.py` passes, `policy_lint.mjs` reports 0 errors. `VERSION`, manifest, release notes and `tests/golden` are untouched.
- Previous notes 5 (the `findings2.py` figure) and 6 (no enumeration rule) are answered in the body.
- `tests/entities.py` at the head: all 3314 checks pass, rc 0.
- Not re-run: the scoped gate and the architecture score, taken from the body. The nine facts that held at 40f28ce0 were not re-measured, since this delta leaves their texts alone.

## Notes

1. Note: carry-missing: the user pages that still state facts 1, 2, 4, 6, 7 and 8 the old way are listed in the body, but R12-TEXT-docs-mechanics, not started at handoff/audit-r12-roster a7401b45, names none of them in its brief or carry. The roster has an entry elsewhere for the README's "every 5 minutes" sentence of fact 6. The body's list belongs in that group's brief.
   Carry: R12-TEXT-docs-mechanics
