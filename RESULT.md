INCOMPLETE

Live review of group R13-BLUEPRINTS. Last head read and run: 056e06037120a80b9202ac392bfd884abb10b26b, not frozen at 01:39Z (the fixer's state still names its suites, mutation pins, closures and the merge with main). Merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. Every finding with the run that settles it: FOUND.tsv. Blocking and open: finding 15, and the unpinned sites.

Open, by severity
- Finding 15 (blocking, tests), found at 19f5c554da2f, the same lines at 056e06037120: faults that pass every check a test lane runs. custom_components/heatpump_optimizer/price_model.py:216 with the fee of now for every step: 6 of 6 in tests/features_plan.py, whose only fee is the same all day; in a home with a grid fee of 0.6 from 06 to 22 and 0.2 at night on a flat spot day the rank at noon goes from 0.667 to 0.0. Line 209 with the date out of the held key: 6 of 6; where today costs twice yesterday the rank at 00:15 goes from 0.0 to 1.0 (probe/rankfault.py).
- The same finding in the blueprints, 12 of 12 in tests/features_surface.py without jinja2, which only tests/requirements-typing.txt names: dear_now and cheap_now reading the reading before, dear_before and cheap_before reading the reading now (after either the automation acts at a start only), the fixed high price or the fixed return price compared the wrong way round, a home's own fixed prices never used, and the EV's stop condition with `false and` in front (the sixth fault of finding 5). One check with a fee by the hour, one over midnight on the same list, and the expressions pinned whole would close them.
- Mutation table: six added sites in price_model.py are unpinned (205, 209, 219, 222, 223, 224), so it refuses. 222 and 223 change no result by reading and need a triage row. My run of whether the suite kills the others did not finish.
- Finding 6 (note): charger power not set counts as 11 kW. An old EV automation charges 44.4 to 0.0 kWh on a 16 A fuse with a 3.7 kW charger, 44.4 to 18.2 on 20 A, 88.8 to 36.4 on 20 A with 7.4 kW, until the power is set. The release line should name it.
- Small, not sent: at every start of Home Assistant in cheap hours the economy automation now sets the normal mode, also over a mode set by hand (the action reads no current mode); the description does not say it.
- Small, not sent: a price list that starts after local midnight gives no day_rank all day, and with the defaults the automation then does nothing (seen with a list from 01:00; not followed to a real source).
- Small, not sent: a charger switch that reads `unknown` is neither started nor stopped.

Followed to the end and found right, in real cores 2025.6.0 and 2026.12.4
- Economy, a day (056e06037120, week.py, econ.py): 7 h in Economy on each of the four winter days, 43 h in the project's seven price days, the same in krona and euro; the old file with its defaults 156 h and 7 h. A flat day is never dear. A day with 16 dear hours never reaches 75 %, so it stays in the normal mode.
- Economy, an automation made from the old file (056e06037120): with its own 1.5/1.2 the new file switches at the same times as the old one on all four day shapes.
- Economy, a restart (056e06037120, realboot.py, the integration itself running): the price turns dear and economy is set; Home Assistant stops and starts with the price cheap; auto is set at the start.
- Economy, an outage of the price sensor over the fall: auto at the first reading after it, as with the old file.
- EV (d872383d291d, only text changed since): an automation without the new input loads and stops; a meter that comes late, no meter, a fall from 6 to 1 and an outage all switch the charger off; no start without a house meter.
- The documented examples (19f5c554da2f, docs.py): nine EV cases and three price days as the text says.
- Manual plan: one message per override, none after a reload or a restart, one for a replacement with the same end. Wood and notifications: receipts come at the end of the quiet hours, a comfort alert at once.
- The rank (ad04bd364d43): held against read anew over 720 readings with two lists, a fee by the hour and a 23-hour day, no difference. The store does not hold the day.
- The price sensor and the two others rewritten answer as at the base to None, empty and wrong data.
- Fixtures: env_drift.py --all at ad04bd364d43, 57 scenarios, the six claimed ones move by the two named leaves only. --claims-only is right at 19f5c554da2f.
- Checks: the two sections pass at the last head (12 of 12 and 6 of 6); features_surface.py whole and structure.py passed at d872383d291d. VERSION, the manifest and the notes heading are untouched; structure_budgets.json only goes down.
- The real-Home-Assistant lane at d872383d291d: 71 of 72 on 2026.12.4, the same one as the base (ffmpeg and turbojpeg are missing on the machine); 70 of 72 on 2025.6.0 (the sampler's own control and the exit status it sets).

Not read or not run
- At the last head: entities.py, doc_claims.py, env_drift.py --all, structure.py (timed out under load), the scoped gate, closures, the real lanes. The pull-request body does not exist yet.

Run a probe with `HEAD_TREE=<tree> BASE_TREE=<tree of the merge base> PROBE_TMP=<folder> PYTHONPATH=probe python probe/econ2.py`; for econ.py and econ2.py run ranks.py at d872383d291d first; realboot.py takes `first` and then `second`, a folder and the blueprint file.
