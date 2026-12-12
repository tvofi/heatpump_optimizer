Design review: revise 62e2e1dae19d58711840f52a83159175e7a787d7 architecture-unsound

Group R11-OUTSIDE-SETTINGS-FIND, note `design.md` at 62e2e1dae19d58711840f52a83159175e7a787d7, judged against base dc0facbae733e874449a7733d8f349964c8c68a0 from a detached worktree at the handoff SHA. Round 1 of at most 3.

## Revise points

1. architecture-unsound: the default bypasses the redaction. Site: `design.md:23` (value state) and `design.md:26` (text page). The index redacts `current` (the input), but a key absent from `current` falls back to "the schema default the page pre-fills". For `CONF_SOLAR_LOCATION` that default is `_Computed(lambda cur, hass: _default_location(hass, cur))` (`config_flow.py:1701`), and `_default_location` (`config_flow.py:1204-1212`) returns `hass.config.latitude`/`longitude` when nothing is stored. So on every install with no stored solar point, the text page prints the household's home coordinates unredacted. `_private_values` (`diagnostics.py:131`) builds its set from `entry.data`/`entry.options` only, so it never sees them either. The brief requires that text leave the integration only through the diagnostics redaction. Fix wanted: apply the redaction to the index output (key -> printed value), not only to its input. That means `async_redact_data` over `TO_REDACT` keys, plus a `private` set that also holds the hass home coordinates. Or never print a computed default for a `TO_REDACT` key. State which one the design takes.
2. harness: the privacy test cannot fail on point 1. Site: `design.md:73`. "A seeded token, entry name, location and `person.` id appear nowhere" seeds a stored location only. Fix wanted: add a row with no stored solar location and a seeded `hass.config` latitude/longitude, where neither number appears in the text or in any option label. Add it to the D12 table (`design.md:62`, optional sensor/slot absent) and to the mutation targets (`design.md:75`: the default-redaction rule).
3. class-open: the note misses a sibling walker. Site: `design.md:68`. The note's own grep (`_OPTION_PAGES`) also hits `tests/nightly_ha.py`, and the note does not list it. In that file, `option_step_ids`/`_async_check_a5_options` (`tests/nightly_ha.py:1038`, `:1923`) open every `_OPTION_PAGES` step in real Home Assistant. `option_resubmit` (`tests/nightly_ha.py:1255`) special-cases only `setup_overview` and `factory_reset`, so for the two new pages it would post `{after_save: close}`, which is `InvalidData` on both. Fix wanted: name `tests/nightly_ha.py` `option_resubmit` as a site to extend (posting `{}` for both new steps, or deriving the no-save set from the registry, not from a third literal). Name its offline twin `nightly_a5_resubmits_fit_every_page` as the pin.

## Checked and holding (no point)

- Seam (step 1): one new owner module, registries passed in, no write path into `entry.options`. `_P` has no predicate column (`config_flow.py:1536-1542`). Both menus are a query over `_OPTION_PAGES.menu` (`config_flow.py:3407-3411`, `:3571`, `:3582`), so no page is conditional. Seven `when` predicates, as stated.
- Shape against the request (step 2): R1 and R2 only. Import is refused with its reason, and no setting changes meaning, default or page.
- Goldens and claims (step 4): claiming and re-recording `tests/golden/config_flow.json` in `claimed_drift.txt` is the tree's practice (413c3113e8, 524a843596). The `coord_*` goldens and `card_claimed_drift.txt` are byte-identical. This is consistent with the brief's null control for an install that never opens the page.
- Sibling designs (step 5): no open `design/*` note without a verdict touches the options menus. The `R11-SEAM-config` and `r11-seam-docs` notes do not claim `_translated_menu`, `_OPTION_PAGES` or a settings read.
- Cost (step 6): six translation files, `strings.json`, `config_flow.py`, one new module, tests and docs fit size L. The ratchet payment of moving `_translated_menu` (`config_flow.py:1320-1345`, used at `:2950`, `:3059`, `:3575`, `:3585`) is plausible. The fixer measures it, and a raise goes to the owner before the push, as the note says.
- D12 (round owner order): the matrix covers the seven predicates, the `_DYNAMIC` row, the optional slots and six languages. The layout, buffer, valve, combi, cooling and modulation axes are asserted per install through `enumerate.py d12-installs`, because no row reads them. The only gap is point 2's absent-location row.

## Notes for the fixer

- `tests/card.mjs:15009-15010` reads `init.menu_options` for the advisor navigation walk. The two new `init` rows must exist in all six translations, or the label lookup there returns undefined. Carry: R11-OUTSIDE-SETTINGS-FIND (item N1)
- The round note's `vacuous_probe.py` was not run: there is no code at this SHA. The fix review owes it. Carry: R11-OUTSIDE-SETTINGS-FIND (item N2)

Seat token count: not reported by the harness.
