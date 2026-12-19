"""D6 harness (seat D6-s10, part G): time-window examples the Finnish UI text
offers must parse with the production window grammar.

Run from the worktree root: python3 -I <this> [translations/<lang>.json]
Instrumented symbol: custom_components.heatpump_optimizer.dhw_schedule:parse_windows
Count key: one example = a literal of the form `[selector ]HH:MM-HH:MM[, ...]`
found after 'esimerkiksi'/'esim.' or inside quotes in a translation string whose
key names a windows/hours field or a windows_* exception; counted when
parse_windows raises on it.
"""
import json, re, sys, os
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests", "hastub")]
from custom_components.heatpump_optimizer import dhw_schedule  # noqa: E402

lang = sys.argv[1] if len(sys.argv) > 1 else "translations/fi.json"
path = "custom_components/heatpump_optimizer/" + lang
data = json.load(open(path, encoding="utf-8"))

def flat(d, p=""):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from flat(v, f"{p}/{k}")
    elif isinstance(d, str):
        yield p, d

RANGE = r"\d{1,2}:\d{2}-\d{1,2}:\d{2}"
EX = re.compile(r"(?:esimerkiksi|esim\.)\s+((?:[^\s\d\"'(),]+\s+)?" + RANGE + r")"
                r"|[\"']((?:[A-Za-zåäöÅÄÖ,\- ]+\s+)?" + RANGE + r"(?:,\s*(?:[A-Za-zåäöÅÄÖ,\-]+\s+)?" + RANGE + r")*)[\"']")
KEY = re.compile(r"(windows|_hours|silent_mode_windows|windows_)", re.I)
seen = bad = 0
for key, text in flat(data):
    if not KEY.search(key):
        continue
    for m in EX.finditer(text):
        ex = next(g for g in m.groups() if g)
        seen += 1
        try:
            dhw_schedule.parse_windows(ex)
        except Exception as err:  # DHWWindowError
            bad += 1
            print(f"REJECTED {key}: {ex!r} -> {getattr(err, 'reason', type(err).__name__)}")
        else:
            print(f"ok       {key}: {ex!r}")
print(f"RESULT examples={seen} rejected={bad}")
