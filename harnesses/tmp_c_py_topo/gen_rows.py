import sys, os, subprocess, json
SP = "/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad"
W = SP + "/wt"; sys.path.insert(0, W); sys.path.insert(0, W + "/tests/hastub")
from custom_components.heatpump_optimizer import topology as T
CHK = SP + "/tmp_c_py_topo/checks.py"
res = {}
for line in subprocess.run(["python3", CHK], cwd=W, env=dict(os.environ, PYTHONPATH="tests/hastub"), capture_output=True, text=True, check=True).stdout.splitlines():
    cid, verdict, ev = line.split(" ", 2); res[cid.split("=")[1]] = (verdict, ev)
L = T.LAYOUTS; P = T._LAYOUT_TEXT_POSITIONAL; C = T.C if hasattr(T, "C") else None
from custom_components.heatpump_optimizer import const as K
claims = {
 "unknown layout {}": "UNKNOWN", "not configured": "NOTCONF", "House: two zones": "ZONES", "House: one zone": "ZONES",
 "used as a store up to": "STORE", "too small to store": "SMALL", "none (delivery is not throttled)": "NOVALVE",
 "(refilled through a coil in the wood tank)": "COIL", "modelled as its own store": "OWNSTORE",
 "(modelled as heat into the heat-pump tank)": "FOLD",
 L[K.TOPOLOGY_NO_VALVE].description: "D_NOVALVE", L[K.TOPOLOGY_SINGLE_TANK_VALVE].description: "D_SINGLE",
 L[K.TOPOLOGY_TWO_TANK_4WAY].description: "D_TWO", L[K.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB].description: "D_DIRECT",
 P[K.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB][1]: "D_DIRECT", L[K.TOPOLOGY_SLAB_SHUNT].description: "D_SHUNT", P[K.TOPOLOGY_SLAB_SHUNT][1]: "D_SHUNT",
 L[K.TOPOLOGY_NO_VALVE].requirement: "R_NOVALVE", L[K.TOPOLOGY_SINGLE_TANK_VALVE].requirement: "R_SINGLE",
 L[K.TOPOLOGY_TWO_TANK_4WAY].requirement: "R_TWO", L[K.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB].requirement: "R_DIRECT",
 P[K.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB][2]: "R_DIRECT", L[K.TOPOLOGY_SLAB_SHUNT].requirement: "R_SHUNT",
 "Sensor-gap cost (empty slots, estimated extra / month)": "GAP",
 "top-up to curve": "HY_HOLD", "always available": "HY_AVAIL", "(configured, not modelled)": "HY_REFUSE", "owns hot water": "HY_OWNS",
}
truths = {
 "FOLD": "only behind a valve is external/wood heat added to the heat-pump tank; with no mixing valve (topology no_valve, 1 or 2 zones) simulate_step routes it straight to the emitters and the tank temperature does not move, yet render_text_summary prints this caption whenever wood is present and the two-tank model is off",
 "D_NOVALVE": "true for two-zone installs (tank cools by its loss coefficient); the one-zone unvalved step (_simulate_step_single) keeps the buffer temperature constant, so no standing loss is modelled there",
 "R_TWO": "topology_layout_valid's wood_probe is ThermalParameters.wood_tank_configured = wood furnace on AND (top OR bottom probe); a bottom-probe-only install validates and runs two_tank_4way",
}
rev = {}
for lg, tab in T._TRANSLATIONS.items():
    for en, tr in tab.items():
        if tr in rev and rev[tr] != en: print("COLLISION", tr, rev[tr], en, file=sys.stderr)
        rev[tr] = en
english = set(claims) | {en for tab in T._TRANSLATIONS.values() for en in tab}
out = []; n = 0
cmd_t = "PYTHONPATH=tests/hastub python3 " + CHK + " {}"
for line in open(SP + "/ledger/c_py_topo"):
    uid, ln, kind, text = line.rstrip("\n").split("\t", 3); n += 1
    en = text if text in english else rev.get(text)
    cid = claims.get(en) if en else None
    if en is None and text not in ("Room heat source {} {}", "surface temperature", "firing or on/off"):
        print("UNMAPPED", ln, text, file=sys.stderr)
    if cid is None:
        out.append([uid, ln, "no-claim", "", "", "-", ""]); continue
    verdict, ev = res[cid]
    tr_note = "" if en == text else f" [translation of: {en}]"
    truth = "" if verdict == "true" else truths[cid] + tr_note
    out.append([uid, ln, "claim", cmd_t.format(cid), (f"CLAIM={cid} {verdict} {ev}")[:400], verdict, truth])
with open(SP + "/ledger/rows_c_py_topo.tsv", "w") as f:
    for r in out:
        assert all("\t" not in x and "\n" not in x for x in r); f.write("\t".join(r) + "\n")
from collections import Counter
print("units", n, "rows", len(out), Counter(r[2] for r in out), Counter(r[5] for r in out))
byc = {}
for r in out:
    if r[2] == "claim": byc.setdefault(r[3].split()[-1], []).append(r[0])
json.dump(byc, open(SP + "/tmp_c_py_topo/units_by_claim.json", "w"), indent=0)
print({k: len(v) for k, v in byc.items()})
