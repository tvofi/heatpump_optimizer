"""D5-s4-19/20: own C2 and C5 measurement over the 20 cells (argv[1] = tree root)."""
from h_lib import *
import glob, subprocess, io, tokenize, collections
sys.path.insert(0, os.path.join(ROOT, "tools/audit")); import text_ledger as TL
sys.path.insert(0, os.path.join(ROOT, "dev/audit/rounds/round12/D5/s4")) if os.path.isdir("dev/audit/rounds/round12/D5/s4") else None
FILES = ["log_latch", "mixing_valve", "narrative", "off_restore", "optimizer", "payload", "process_plant", "pump_signals", "quiet_windows", "room_history", "room_record", "scenario_offer", "services", "setup_slots", "store", "sysid", "thermal_model", "topology", "valve_store"]
FILES = [f"{PKG}/{f}.py" for f in FILES] + [f"{PKG}/www/heatpump-optimizer-card.js"]
units = TL.enumerate_units(".", FILES, "D5")
# C5: own splitter: drop comment markers; sentences end at . ! ? followed by space, blank lines, or a list bullet / param line
def clean(t):
    return re.sub(r"(?m)^[ \t]*(?:#:?|//+|/\*+|\*/|\*(?=\s|$))[ \t]?", "", t)
def sents(t):
    out = []
    for block in re.split(r"\n[ \t]*\n|\n(?=[ \t]*(?:[*\-•]|\d\.)[ \t])", clean(t)):
        b = " ".join(block.split())
        b = re.sub(r"\b(e\.g|i\.e|vs|cf|etc)\.", r"\1", b)
        out += [s for s in re.split(r"(?<=[.!?])[\"')\]]*[ \t]+(?=[^a-z\s])", b) if s]
    return out
def words(s):
    return [w for w in s.split() if re.search(r"[A-Za-z0-9]", w)]
c5 = collections.defaultdict(list); total = 0
for u, line, kind, t in units:
    n = [len(words(s)) for s in sents(t) if len(words(s)) > 40]
    if n:
        c5[u.split("#")[0].split("/")[-1]].append((line, max(n)))
print("units", len(units), "c5_units", sum(map(len, c5.values())), "files", len(c5), {k: len(v) for k, v in c5.items()})
json.dump(c5, open(f"{OUT}/c5_{TAG}.json", "w"))
# strict variant: also split at semicolons
strict = sum(1 for u, l, k, t in units if any(len(words(x)) > 40 for s in sents(t) for x in s.split("; ")))
print("c5_units_if_semicolon_ends_a_sentence", strict)
# suspicious: over-40 runs that may be artefacts (heading rules, attribute-comment concatenation)
if "-s" in sys.argv:
    for u, line, k, t in units:
        for s in sents(t):
            if len(words(s)) > 40 and (re.search(r"-{4,}|={4,}|°C °C", s) or len(words(s)) > 40 and k != "claim" and "-v" in sys.argv):
                print("SUS", u.split("#")[0].split("/")[-1], line, len(words(s)), s[:400])
        L = [x for x in text(u.split("#")[0]).split("\n")[line-1:line+t.count("\n")] ]
        if u.split("#")[0].endswith(".py") and L and re.match(r"\s*[^#\s\"'].*\s#", L[0]) and any(len(words(s)) > 40 for s in sents(t)):
            print("TRAIL", u.split("#")[0].split("/")[-1], line, L[0][:100])
