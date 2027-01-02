INCOMPLETE

Live review of R13-NUMBER-DOOR, state at head ec64d0546b77, merge base 4989674191b5. The head is not frozen: the builder is at its last run before the handoff.

Findings: five sent, three blocking and two notes. All five are settled by the builder and closed by my own runs (FOUND.tsv). None is open.

Read: every changed line of the 52 production files twice, and every later delta, the last one (heat_curve.py, off_restore.py) too, each followed to its callers and readers: sensor state to plan, weather and price rows to plan and page, stored file through the store's scrub to each learner and back to the file, form to entry, tariff window to peak, snapshot to restore, displace to the curve entity.

How the old and the new reading were compared
- number_door_diff.py BASE HEAD (needs gitpkg.py and NUMBER_DOOR_REPO): 348 places, each asked for a comma, a unit, unknown, unavailable, empty, None, True, False, a list, a dict, nan, both infinities, minus zero, a huge number, 10**400, text with spaces, numpy numbers. Sensors: every key in every unit (degrees C, F, K; W, kW; Wh, kWh, MWh and others) through each of the three sensor readers.
- Every sensor reading answers the same at both ends for every text a Home Assistant state can hold. They differ only for True, False, 10**400 and Decimal, which no state is.
- Other differences outside the group's text are in stored fields and only for values no writer of this integration leaves (numeric text inside a stored list, a count with a fraction, an unreadable cooling_samples that now takes its learned rate with it).
- One difference a person can meet, and it is the better answer: unreadable text in a weather row ("1,23", "unavailable", "") reads as no value when the forecast is fetched. Before, a house without an outdoor sensor showed 5.0 degrees for that hour; now it shows no value, and the humidity comes from the nearest row that has one. The plan's own series are the same.
- life.py TREE HOUSE CYCLES OUT lives a whole house with 6 to 12 per cent of its sensor readings misspoken and compares every published value, call and stored file of the two trees; life_feeds.py adds the price, weather, sun and solar-power sources. Ten kinds of house (plain, two zones, steered curve, pump entities written, frequency, wood stove, duty switch, set-point, combined tank, solar power), 64 to 288 quarter-hours from new; seven of them also from the files v12.0.0 left; nine also in a cold spell: no difference in any.
- damage.py TREE HOUSE FILES OUT damages every kind of stored number one at a time in eleven ways and starts the whole house from it, 1827 cases on each tree. Nothing raises, and no wild figure that the base does not show too; the differences are counts with a fraction and numbers kept as text, which no writer leaves.

What holds the change
- putback.py puts the old body of each changed function back, one at a time: 97 of 107 turn the new check red (at 3012fec003e1). The ten others are old reads the check never counted, or a bare float() under another name, which its text says it cannot see.
- without_fix.py runs the change's own rows over the old code: 35 of 35 and 18 of 85 fail there, all pass here (at dade188d3d0b). The other 67 hold what is the same at both ends.
- mutant_run_rows.py puts the mutants of the new ledger rows in, one at a time: 164 of 164 tried are caught by the group's own rows; ten more rows were not tried. 176 dropped rows were right to drop.
- tests/mutation_table.py --list at ec64d0546b77: 0 unpinned in each of the seven ratcheted kinds.
- Passed: tests/finite_boundary.py 167 of 167 at dade188d3d0b, tests/class_ratchet.py at dade188d3d0b, tests/guard_pins.py at a9043acc9d0f, tests/structure.py at ec64d0546b77.
- tests/structure_budgets.json only goes down against the merge base. The reason given for each listed site was read against its code and holds.

Notes, none of them blocking
- The heat curve's stored record: an unreadable previous now reads as none. If that same write also never landed (a power cut between the save and the send), the entity's reading passes as a hand edit: in my run the baseline moved from 0.0 to 3.0 and the curve stayed 3 K above the plan. A record whose previous is null does the same at the base; text there stopped the writes instead. Only a damaged file holds it.
- docs/architecture.md:515 says every number from outside is read by finite_float or a reader built on it. The listed sites and replay_doc.py's own reads are not.
- zone_learning.stored_splits keeps a second copy of the stored_count rule, which still takes 2.5.
- The solar reading has no plausible range (const.py:2118, origin/main too): one reading of 65535 W/m2 moves the modelled slab by at most 0.16 K and changed no decision.

For the merge order: after a merge the check will refuse new hand-written reads on the branches learner-laws and learn-evidence (accuracy.py _stored_leads, _stored_pending, drift.py DriftDays.from_dict), message-path (notifier.py Told.load), help-page (help_checks.py part) and settings-table (config_flow.py _widget, setting_ranges.py). No branch uses a name this change takes away.

Left: the delta after ec64d0546b77, the closures and the scoped gate (43 scripts) at the frozen head, then the verdict.
