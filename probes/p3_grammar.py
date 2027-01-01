"""Each setting written in a grammar, fuzzed: does the text the download carries mean to the product what the owner's text meant?
usage: p3_grammar.py SEED COUNT"""
import random, sys, logging
logging.disable(logging.CRITICAL)
from heatpump_optimizer import replay_doc as rd, tariff, grid_fee, dhw_schedule
seed, count = int(sys.argv[1]), int(sys.argv[2])
R = random.Random(seed)
def t():
    h = R.choice([0, 0, 1, 5, 6, 7, 9, 12, 17, 22, 23, 24, 24, 25]); m = R.choice([0, 0, 0, 5, 15, 30, 45, 59, 60])
    return R.choice([f"{h}", f"{h:02d}", f"{h}:{m:02d}", f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}", f"{h:02d}.{m:02d}", f"{h:02d}:{m}"])
DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su", "mo", "SU", "Mon", "Må", "Sun"]
def sel():
    k = R.random()
    if k < .45: return ""
    if k < .6: return R.choice(["daily", "Daily", "everyday", "all", "weekdays", "Weekend", "weekends", "WEEKDAYS"]) + " "
    if k < .8: return f"{R.choice(DAYS)}{R.choice(['-', ' - ', chr(8211)])}{R.choice(DAYS)} "
    if k < .9: return R.choice([",", ", "]).join(R.choice(DAYS) for _ in range(R.randint(1, 4))) + " "
    return f"{R.choice(DAYS)}-{R.choice(DAYS)},{R.choice(DAYS)} "
def win(): return f"{sel()}{t()}{R.choice(['-', '-', '-', ' - ', chr(8211), chr(8212)])}{t()}"
def windows(): return R.choice([", ", ",", "; ", ";", "\n"]).join(win() for _ in range(R.randint(1, 3)))
MON = ["Jan", "feb", "Mar", "Apr", "May", "Maj", "maj", "Jun", "Jul", "Aug", "Sep", "Oct", "Okt", "Nov", "Dec", "November", "January", "sept"]
def mon(): return R.choice([R.choice(MON), f"{R.choice(MON)}{R.choice(['-', ' - ', chr(8211)])}{R.choice(MON)}"])
def months(): return R.choice([", ", ",", "; ", ";"]).join(mon() for _ in range(R.randint(1, 3)))
FD = ["Mon", "tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Mån", "tis", "Lör", "lor", "Sön", "Monday"]
def rate(): return R.choice([f"{R.random():.2f}", f"{R.random():.2f}".replace(".", ","), "0", "-0.1", chr(8722) + "0.2", "1e-1", "+0.3", "0.5 kr"])
def rule():
    parts = []
    if R.random() < .5: parts.append(R.choice([R.choice(MON), f"{R.choice(MON)}-{R.choice(MON)}"]))
    if R.random() < .5: parts.append(R.choice([R.choice(FD), f"{R.choice(FD)}-{R.choice(FD)}"]))
    if R.random() < .7: parts.append(f"{t()}-{t()}" if R.random() < .8 else f"{t()}-{t()},{t()}-{t()}")
    if R.random() < .2: R.shuffle(parts)
    return " ".join(parts) + R.choice([" = ", "=", " ="]) + rate()
def rules(): return R.choice(["; ", ";", "\n", ", ", ","]).join(rule() for _ in range(R.randint(1, 3)))
def num(): return R.choice([str(R.randint(-20, 60)), f"{R.uniform(1, 6):.2f}", f"{R.uniform(1, 6):.1f}".replace(".", ","), chr(8722) + "7"])
def cop():
    n = R.randint(1, 4); rows = [R.choice([";", " ", "\t", "  ", "; "]).join(num() for _ in range(R.choice([3, 3, 3, n]))) for _ in range(R.randint(1, 4))]
    if R.random() < .3: rows.insert(0, "# note")
    return "\n".join(rows)
def both(text):  # what a reader of the weekly grammar takes from it
    return (dhw_schedule.parse_windows(text), dhw_schedule.parse_weekly_windows(text))
import inspect
GF = grid_fee
def fees(text): return GF.parse_rules(text) if hasattr(GF, "parse_rules") else GF.parse_grid_fee_rules(text)
def month_set(text):
    out = set()
    for chunk in text.replace(";", ",").split(","):
        if chunk.strip(): out |= tariff.parse_month_range(chunk.strip())
    return frozenset(out)
from heatpump_optimizer import const
COP = None
for mod in ("cop_map", "performance_map", "heat_pump", "thermal_model", "manufacturer_cop"):
    try: m = __import__("heatpump_optimizer." + mod, fromlist=["x"])
    except Exception: continue
    for a in dir(m):
        if "parse" in a and ("cop" in a or "map" in a): COP = getattr(m, a); print("COP parser", mod, a)
PROD = {"dhw_windows": (windows, both), "holiday_dhw_windows": (windows, both), "silent_mode_windows": (windows, both),
        "quiet_silent_windows": (windows, both), "quiet_off_windows": (windows, both), "peak_tariff_hours": (windows, lambda s: dhw_schedule.parse_windows(s.strip())),
        "dhw_windows_mon": (windows, lambda s: dhw_schedule.parse_windows(s)), "peak_tariff_months": (months, month_set), "grid_fee_rules": (rules, fees)}
if COP: PROD["heat_pump_cop_map"] = (cop, COP)
def run(fn, text):
    try: return ("ok", repr(fn(text)))
    except Exception as err: return ("refused", type(err).__name__)
for key, (make, read) in PROD.items():
    tally = {"same": 0, "both refuse": 0, "ok but dropped": 0, "DIFFERENT": 0, "REFUSED LIVE, READ IN REPLAY": 0}; shown = {}
    for _ in range(count):
        text = make(); live = run(read, text); said = rd.structured(key, text)
        if said is None: k = "ok but dropped" if live[0] == "ok" else "both refuse"
        else:
            again = run(read, said)
            k = "same" if again == live else ("DIFFERENT" if live[0] == "ok" else ("both refuse" if again[0] == "refused" else "REFUSED LIVE, READ IN REPLAY"))
        tally[k] += 1
        if k in ("DIFFERENT", "REFUSED LIVE, READ IN REPLAY", "ok but dropped") and len(shown.setdefault(k, [])) < 4: shown[k].append((text, said, live[1][:150], None if said is None else run(read, said)[1][:150]))
    print("RESULT", key, tally)
    for k, rows in shown.items():
        for row in rows: print("   ", k, row)
