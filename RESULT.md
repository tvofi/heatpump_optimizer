INCOMPLETE

Live review of R13-NUMBER-DOOR, state at head 3012fec003e1, merge base 4989674191b5. The head is not frozen.

Findings: five sent, three blocking and two notes. Four are settled by the fixer and closed by my own runs. The fifth, a note that origin/main shares, is open: the heat curve's stored record goes past the door (FOUND.tsv). No blocking finding is open.

Read: every changed line of the 52 production files twice, and every later delta, each followed to its callers and readers: sensor state to plan, weather and price rows to plan and page, stored file through the store's scrub to each learner and back to the file, form to entry, tariff window to peak, snapshot to restore.

How the old and the new reading were compared
- number_door_diff.py BASE HEAD (needs gitpkg.py and NUMBER_DOOR_REPO): 348 places, each asked for a comma, a unit, unknown, unavailable, empty, None, True, False, a list, a dict, nan, both infinities, minus zero, a huge number, 10**400, text with spaces, numpy numbers. Sensors: every key in every unit (degrees C, F, K; W, kW; Wh, kWh, MWh and others) through each of the three sensor readers.
- Every sensor reading answers the same at both ends for every text a Home Assistant state can hold. They differ only for True, False, 10**400 and Decimal, which no state is.
- Other differences outside the group's text are in stored fields and only for values no writer of this integration leaves (numeric text inside a stored list, a count with a fraction, an unreadable cooling_samples that now takes its learned rate with it).
- One difference a person can meet, and it is the better answer: unreadable text in a weather row ("1,23", "unavailable", "") reads as no value when the forecast is fetched. Before, a house without an outdoor sensor showed 5.0 degrees for that hour; now it shows no value, and the humidity comes from the nearest row that has one. The plan's own series are the same.
- life.py TREE HOUSE CYCLES OUT lives a whole house with 6 to 12 per cent of its sensor readings misspoken and compares every published value, call and stored file of the two trees; life_feeds.py adds the price, weather, sun and solar-power sources. Seven kinds of house (plain, two zones, steered curve, pump entities written, frequency, wood stove, duty switch), 96 to 288 quarter-hours from new, 24 to 64 from the files v12.0.0 left, 8 cold: no difference in any.
- damage.py TREE HOUSE FILES OUT damages every kind of stored number one at a time in eleven ways and starts the whole house from it: plain, curve (also with an entity that holds its value), frequency, wood and duty houses, 1706 cases on each tree. Nothing raises, no wild figure that the base does not show too; the differences are counts with a fraction and numbers kept as text, which no writer leaves.

What holds the change
- putback.py puts the old body of each changed function back, one at a time: 97 of 107 turn the new check red (at d68f8e976882). The ten others are old reads the check never counted, or a bare float() under another name, which its text says it cannot see.
- without_fix.py runs the change's own rows over the old code: 35 of 35 and 18 of 85 fail there, all pass here. The other 67 hold what is the same at both ends.
- tests/finite_boundary.py 167 of 167 at dade188d3d0b (the two commits after it add pins and rows only), tests/guard_pins.py at a9043acc9d0f, tests/class_ratchet.py at d68f8e976882. tests/mutation_table.py --list at 3012fec003e1: 0 unpinned in each of the seven ratcheted kinds. Every later delta was read.
- The reason given for each listed site was read against its code and holds. 176 dropped mutation rows were right to drop.

Notes, none of them blocking
- docs/architecture.md:515 says every number from outside is read by finite_float or a reader built on it. The listed sites, replay_doc.py's own reads and the heat curve's record are not.
- zone_learning.stored_splits keeps a second copy of the stored_count rule, which still takes 2.5.
- The solar reading has no plausible range (const.py:2118, origin/main too): one reading of 65535 W/m2 moves the modelled slab by at most 0.16 K and changed no decision.

For the merge order: after a merge the check will refuse new hand-written reads on the branches learner-laws and learn-evidence (accuracy.py _stored_leads, _stored_pending, drift.py DriftDays.from_dict), message-path (notifier.py Told.load), help-page (help_checks.py part) and settings-table (config_flow.py _widget, setting_ranges.py). No branch uses a name this change takes away.

Left: a sample of the 174 new mutation rows, and at the freeze the closures and the scoped gate.
