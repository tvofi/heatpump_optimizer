Design review: approve 8896db90f2e5529c6dfee2e0fdf01a5baf0d0cc6

Group R11-OUTSIDE-SETTINGS-FIND, note `design.md` at 8896db90f2e5529c6dfee2e0fdf01a5baf0d0cc6 (revision 2), judged against base dc0facbae733e874449a7733d8f349964c8c68a0 from a detached worktree at the handoff SHA. Round 2 of at most 3. Delta read: `git diff 62e2e1dae19d58711840f52a83159175e7a787d7..8896db90f2e5529c6dfee2e0fdf01a5baf0d0cc6`, `design.md` only.

## Round-1 points, re-checked against the tree

1. architecture-unsound (default bypasses redaction): closed. `design.md` section 3 item 2 now redacts the printed key -> value map, not `current`. `CONF_SOLAR_LOCATION` = "solar_location" is in `LOCATION_KEYS` (`const.py:77`, `:81`), and so in `TO_REDACT` (`diagnostics.py:104`). So the key pass blanks the solar line whatever the source of its value. `_private_values` (`diagnostics.py:131-144`) keeps only the leaves under a `TO_REDACT` key. So feeding it the raw map plus {latitude, longitude} -> `hass.config` adds the home coordinates and the redacted values only, and blanks no ordinary value. The note's re-measured premise holds: `grep "_Computed(" config_flow.py` gives one `hass` reader, `:1701` -> `_default_location` (`:1204-1212`). Every other row (`:1768-1775`, `:1789`, `:1834`, `:1917`) reads `cur` only.
2. harness: closed. `design.md:68` (D12 row) and section 6 add the absent-solar-point test with long and short coordinates. Each half of the redaction gets its own killing row in the mutation targets. The short row kills a dropped key pass below `LEAK_MIN_CHARS`. The long row with a planted second line kills a dropped private-set entry.
3. class-open (nightly walker): closed. `option_resubmit` (`tests/nightly_ha.py:1242-1281`) posts `{}` only for its two-name tuple (`:1255`). Extending that tuple makes both new steps post `{}`, and each returns the first menu, which `check_a5_pages` (`:1209`) accepts as `:menu`. The reason the registry derivation lost holds. The third walker, `tests/entities.py:20565`, skips only init/advanced/setup_overview. It applies `_page_schema` of the new steps to `{}`, as it already does for `factory_reset`.

## Steps 1-6, unchanged parts

The round-1 "checked and holding" list stands for the parts revision 2 did not touch. Import graph of the new edge, config_flow -> settings_index -> diagnostics: no module in the package imports `config_flow` except `services.py:92`, and nothing imports `services`. So the edge closes no cycle at the base (`import_cycle_modules` is at zero headroom).

## Decisions routed (not revise points)

- decision: orchestrator. Sibling design `design/r11-ai-setup-assistant` (f37d7043a1, revision 1, no verdict yet, same base) overlaps this group's hot files. It adds an `_OPTION_PAGES` row and edits `async_step_init`, as this note does. It re-records `tests/golden/config_flow.json` with a claim in `claimed_drift.txt`. It proposes its own `config_flow.py` ratchet payment, and both payments draw on the same zero headroom of `class_excess_loc`/`module_excess_loc`. Its tuning brief and this group's text page also both project registry fields through the diagnostics redaction for a third-party assistant. Neither note claims the other's owner module (`settings_index` vs `assistant`). So this is a merge-order and possible-shared-projection question, not two owners of one seam. The orchestrator orders the two by hot-file merge and tells the second fixer to re-measure its payment at its merge base. No ruling is needed before this fixer starts.

## Notes for the fixer

- Import the diagnostics redaction passes through one named composition, not three private names. The fixer can lift the closure at `diagnostics.py:416-420` into a module-level function that both the download and the index call, so the two outputs cannot drift. Re-run `tests/structure.py` for `import_cycle_modules` once the edge exists. Carry: R11-OUTSIDE-SETTINGS-FIND (item N3)
- The text page's heading and label lines come from translations and carry no values. The value pass in the design runs on map values. Assert in the privacy test that the rendered block, not only the map, holds neither coordinate. Carry: R11-OUTSIDE-SETTINGS-FIND (item N4)
- N1 (`tests/card.mjs:15009` `init.menu_options` in six languages) and N2 (the round note's `vacuous_probe.py`, not run here: there is no code at this SHA, and the fix review owes it) carry forward as the note's section 7 records. Carry: R11-OUTSIDE-SETTINGS-FIND (item N2)

Seat token count: not reported by the harness.
