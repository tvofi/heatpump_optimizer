"""Print page.py as the note's table: python3 table.py. Reads and proofs are taken from each row's own source."""
import inspect, json, pathlib, re
import page
from texts import TEXTS
src = inspect.getsource(page)
def sources(judge): return inspect.getsource(judge) + (inspect.getsource(page.linked) if "linked(" in inspect.getsource(judge) else "")
def codes(judge):
    """code -> its results, from the calls that write it."""
    out, body = {}, sources(judge)
    for m in re.finditer(r'(?:part|one)\(((?:LOOK|CANNOT|SHOWN|FINE|NOT)(?: if [^,]+? else (?:LOOK|CANNOT|SHOWN|FINE|NOT))?), ([^,)]+)', body):
        kinds, names = re.findall(r"LOOK|CANNOT|SHOWN|FINE|NOT", m[1]), re.findall(r'"([a-z_]+)"', re.sub(r"if .*? else", " ", m[2])) or re.findall(r'"([a-z_]+)"', m[2])
        for i, name in enumerate(names): out.setdefault(name, []).extend(kinds if len(kinds) != len(names) else [kinds[i]])
    return out
FREE = {"pump": {"online": ["LOOK"], "fault": ["LOOK"], "online_ok": ["FINE"], "fault_ok": ["FINE"], "space_blocked": ["LOOK"], "dhw_blocked": ["LOOK"]},
        "prices": {"known": ["FINE"]}, "forecast": {"reaches": ["FINE"], "sun": ["FINE"]}, "why_heat": {"heat": ["SHOWN"]}, "why_water": {"water": ["SHOWN"], "no_tank": ["NOT"]},
        "your_choice": {c: ["FINE", "SHOWN"] for c in ("no_away", "no_own_plan", "none_asked", "no_test")}, "learned": {"as_learned": ["FINE"]},
        "holds": {"frost": ["LOOK", "SHOWN"], "frost_no_reading": ["LOOK", "SHOWN"]}, "rooms": {"silent": ["CANNOT"], "no_sensor": ["CANNOT"]}, "hot_water": {"silent": ["CANNOT"], "no_sensor": ["CANNOT"]}}
PROOF = json.load(open(pathlib.Path(__file__).with_name("proofs.json")))  # written by test_page.py from the parts it saw
# reads whose name the source builds at run time
BUILT = {"sensors": ["H.*"], "pump": ["H.heat_pump_online_entity", "H.heat_pump_fault_entity"], "electric": ["H.heat_pump_backup_heater_entity", "H.heat_pump_dhw_booster_entity"],
         "rooms": ["D.upper_floor_temperature", "D.lower_floor_temperature", "D.reading_ok.upper_floor_temperature"], "why_heat": ["D.current_action.space_reason"], "why_water": ["D.current_action.dhw_reason"],
         "plan_cold": ["D.predictive_info.power_cap_breach_c", "C.low_room", "D.min_temperature"], "plan_dhw": ["D.dhw_enabled", "D.predictive_info.dhw_floor_breach_c", "C.low_tank", "D.dhw_idle_min_temperature"]}
def rows():
    for rid, symptoms, name, judge in page.ROWS:
        found = codes(judge); found.update(FREE.get(rid, {}))
        if "no_tank" in TEXTS[rid]: found["no_tank"] = ["NOT"]
        yield rid, symptoms, name, sources(judge), {c: found.get(c, []) for c in TEXTS[rid]}
if __name__ == "__main__":
    print("| symptoms | row | reads | a Fine is proved by | result and text |\n|---|---|---|---|---|")
    for rid, symptoms, name, body, found in rows():
        reads = sorted(set(re.findall(r'"!?([DHVCR]\.[a-z0-9_.]*[a-z0-9])[".]', body)) | set(BUILT.get(rid, [])))
        reads = [r for r in reads if not any(o != r and o.startswith(r + ".") for o in reads)]
        cell = "<br>".join(f"**{getattr(page, k)}:** " + " / ".join(TEXTS[rid][c] for c, ks in found.items() if k in ks) for k in ("LOOK", "CANNOT", "SHOWN", "FINE", "NOT") if any(k in ks for ks in found.values()))
        print(f"| {symptoms} | {name} (`{rid}`) | {', '.join(f'`{r}`' for r in reads)} | {', '.join(f'`{p}`' for p in PROOF.get(rid, [])) or 'never Fine'} | {cell} |")
