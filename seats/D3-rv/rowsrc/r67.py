import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-67", probe="probe_050fdc4a.py", status="reproduced",
 v1_main="holiday_unset_baseline_{absent,empty,none}=None, mutant=[] each; unset_forms_moved=3 null_delta=0 reach_unset_calls=3 (identical; guard at main thermal_model.py:165)",
 v1_outcome="reproduced",
 pert="GUARD_OFF `    if not spec:` -> `    if False:` in _holiday_dhw_windows, in memory", pert_got="None -> [] for all 3 unset forms", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="SURVIVED D3-s1-67_050fdc4a: stage 1 rc=0, full gate rc=0 (3086 s, load1 1.09). Own probe: moved=4/4 unset forms (absent, '', None, and an empty list), null=0 (a configured '06:00-07:00'); through the public ThermalParameters.from_config({}) the stored dhw_holiday_windows goes None -> []",
 v2_load=1.09, v2_diff="none; my fourth unset form ([]) also moves",
 attacks=attacks("SURVIVED", "SURVIVED there -- holds",
   "dhw_holiday_windows reaches dhw_planner._dhw_windows_at -> dhw_schedule.windows_for_day, where `holiday and holiday_windows is not None` returns the holiday list: under the mutant an install with a holiday calendar (CONF_HOLIDAY_CALENDAR_ENTITY) and the holiday-windows option unset, the common case, gets NO demand windows on holidays instead of its ordinary ones. Without a holiday calendar the flag is never true and nothing moves -- reachable on real HA for holiday-calendar users",
   "the mutant would silently drop holiday hot-water demand windows for holiday-calendar users (a comfort effect if it shipped); as a test gap the cost is bounded to a hypothetical regression, so low as filed is defensible; noted that the consequence of the uncaught regression is a comfort one"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-67", "got": "null=0; gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/thermal_model.py:165 `    if not spec:` -> `    if False:` (main; baseline :169)",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: parsed holiday windows for unset option forms")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
