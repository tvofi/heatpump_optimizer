Design review: approve 3184a6fdc8166a708de75589e2a18720a1678299

Delta review, round 2: `git diff ab54bcc5..3184a6fd -- design.md`, read against base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a. Nothing was rerun. No full re-review: the delta touches only the three points the bb09c074 verdict raised, plus the projection that follows from them.

## Revise point (1), resolved
- design.md §4, 9584 GUARD_OFF, is now **K**. The killing check stubs `hass.states.get` with HA's own lookup line (`.get(id) or .get(id.lower())`), asserts `_entity_state(None)` returns `(None, {})` and does no lookup, and drives `_resolve_away` with no presence entity. The stub copies the dependency's contract, not the formula under test, so it is not a re-implementation. §6 adds the D12 row "presence sensor absent", with presence-present as the control. Projection: 36 + 7 = 43 killed / 53, 10 equivalent, 0 gap. After the 10187 edit removes one equivalent site, that is 43 / 52 with 9 equivalent, which matches §7's 43 + 9 ledger rows.

## Fixer notes, resolved
- 9931-reason: the reason now states the real bound, `0 < idx < len(trajectory)` (`coordinator.py:9935`), and that `len([]) == 0` leaves the range empty. Resolved.
- fake-vs-ha, 8914: re-checked at base. `_entity` (`entry_config.py:86-88`) gives None exactly when the stored value is falsy. Under the mutant, `_begin` (`inputs.py:1115`) falls back to `config.get(key)`. A non-string becomes None (`inputs.py:1119-1120`), and `""` reaches `if not entity_id` (`inputs.py:1135`), which returns `not_configured` before `hass.states.get` (`inputs.py:1139`). Both paths return None, as the original does. **E** holds. Resolved.

## Step 5, siblings
No other open `design/*` note names `_entity_state`, `_resolve_away`, `_indoor_humidity_value` or `_contract_comparison`.

## Notes for the fixer (carries)
- design.md:9, the "Kit:" line was displaced below §0 as a stray bullet-continuation line. This is cosmetic, and the kit SHA it names is unchanged. Carry: dismissed: cosmetic placement only (item kit-line)
- 8914: the per-instance `InputHealth` claim ("no state outlives the call") rests on `entry_reader` building a fresh reader each call. The fixer re-proves this in the survivor_triage row against `entry_reader`'s body. Carry: R11-MUTPIN-coordinator (item 8914-health)

Carry: none outside scope (D12: no gap beyond the rows in design.md §6).
