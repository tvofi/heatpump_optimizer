Seat: `R12V-D8-1`
Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
Counts: `STILL_OPEN=2`, `FIXED=3`, `HARNESS_BROKEN=2`

- `STILL_OPEN`: `#4363` (`state_reserved_word=27`), `#4366` (`option_gated_enabled_dead=1`, `ha_visible_marker=0`, `enabled_default=64`)
- `FIXED`: `#4360` (`state_raises=0`, `attrs_raise=0`, `2741276bde`), `#4361` (`schedule_step_power_missing_dhw=0`, `9b02fb8330`), `#4362` (`breeze_flat_preheat=0`, `9b02fb8330`)
- `HARNESS_BROKEN`: `#4364` (`m3.py` `const.PLATFORMS` removed by `0fb23b7499`; diagnostic `PLATFORM_LIST` rerun gives `dup_name_global_{da,de,en,fi,nb,sv}=1`), `#4365` (`two_entries.py` `const.PLATFORMS` removed by `0fb23b7499`; diagnostic `PLATFORM_LIST` rerun gives `friendly_name_collisions=84`, `device_name_ignores_conf_name=2`, `requested_entity_id_collisions=84`)

Full report: `refs/heads/handoff/audit-r12-reverify-r12v-d8-1` (`REVERIFY-REPORT.json`, `REVERIFY-REPORT.md`).
