#!/usr/bin/env python3
"""Runs one harness, echoes its output, adds `RESULT v=<value> unit` for one printed value."""
import os, re, subprocess, sys
fid, mode, harness = sys.argv[1], sys.argv[2], sys.argv[3]
cmd = [sys.executable, harness] + (["--perturb"] if mode == "perturb" and "/s2-twin/" not in harness else [])
p = subprocess.run(cmd, capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
r = {}
for m in re.finditer(r"RESULT ([A-Za-z0-9_.]+)=(\S+)", p.stdout):
    r[m.group(1)] = m.group(2)
pick = {  # id: (main, perturb, null)
 "01": ("receipts_sent_default", "receipts_sent_default", "receipts_sent_no_quiet"),
 "02": ("saved_inert", "saved_inert", "live_when_filled"),
 "03": ("cells_cycling", "cells_cycling", "control_0kW_cycling"),
 "04": ("days_switching_SEK", "days_switching_SEK", "days_switching_pct"),
 "05": ("rates_accepted", "rates_accepted", None),
 "06": ("false_heating_claim", "false_heating_claim", "messages_for_one_plan_no_reload"),
 "07": ("english_cells", "english_cells", "@translated"),
 "08": ("dead_places", "dead_places", "card_path_steps_dead"),
 "09": ("formal", "formal", None),
 "71": ("stale_error_page_refs_all_langs",), "72": ("english_ui_slots_non_en",),
 "73": ("placeholder_dash_errors",), "74": ("unqualified_entry_id_blueprints",),
 "75": ("untranslated_service_select_fields",), "76": ("mislabelled_entities_fields",),
 "77": ("nan_accepted_fields",),
}[fid]
i = {"main": 0, "perturb": 1, "null": 2}[mode]
if "/s2-twin/" in harness:
    v = r.get(("perturbed_" if mode == "perturb" else "") + pick[0])
elif pick[i] == "@translated":
    v = str(int(r["worded_cells"]) - int(r["english_cells"])) + "/" + r["worded_cells"]
else:
    v = r.get(pick[i])
if v is not None:
    print(f"RESULT v={v} value")
sys.exit(p.returncode)
