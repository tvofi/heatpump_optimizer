INCOMPLETE

b-text-tests-2: R12-TEXT-comments-tests, D5-k3-141 to D5-k3-168, at main 33fe6194ce6a.

1. tests/hastub/homeassistant/util/dt.py, as_utc: the docstring says "upstream verbatim", and it is not. Home Assistant reads a stamp without a zone in DEFAULT_TIME_ZONE, the stub as UTC. Under HASTUB_TZ=Europe/Stockholm noon on 1 July gives 12:00Z against 10:00Z (stub against upstream's rule). Who meets it: a test run with a home's time zone that hands a naive stamp to production (30 as_utc calls there); it is judged on an instant no home gets. Proven by the stub's run and Home Assistant's own source. Not followed: whether any test depends on it today.
2. tests/stress.py, "the live ceiling covers the measured CI ruler-vs-real expansion": compares with the frozen 255.2 (244.07 x 1.0455). The floor is 352.15 now, so it passes with SOLVE_RATIO_WOBBLE at 1.0, the case it was written to refuse. Should be SOLVE_BUDGET_RATIO x 817.7 / 782.11, 368.2 today. By arithmetic.
3. 20 of the 28 findings are still false at main; the true sentences are in PATCH.diff (files no branch touches) and PATCH-later.diff (files a branch touches). Five are repaired already (142, 148, 149, 157, 162), three are long sentences only (158, 159, 160).
4. New, found beside them: open_meteo.py says drift.py imports nothing from the package; it imports const.

Checked: both patches change no code and move no line (RESULT code_changed_files=0 line_shifted_hunks=0). Long units left per file after the patch: 1 tests/lane_skip.py, 1 tests/ha_floor.py, 4 tests/nightly_status.py, 0 tests/host_probe.py, 0 tests/issue996_count.py, 1 tests/layout.py, 31 tests/env_drift.py, 
Finder's harness after the patch: h143 0 h145 0 h147 0 h151 0 h155 0 
Not run: the suite. A harness's 0 was not taken as proof; each sentence was read beside its code.

Left: the long sentences still in the free files (env_drift 31 units, nightly_status 4, lane_skip, ha_floor and layout 1 each) and all those in the files branches touch; the three places PREP.md lists under "Not written"; PATCH-later.diff, to be applied after those branches.
