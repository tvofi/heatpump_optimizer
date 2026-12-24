"""Write rows/t.tsv: every topology.py and setup_slots.py unit to the probe that decides it (D6-s11).
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/map_t.py"""
import os, sys
sys.path[:0] = ["custom_components", "tools/audit", os.path.dirname(os.path.abspath(__file__))]
import text_ledger as L
from heatpump_optimizer import setup_slots, topology as T
C = "custom_components/heatpump_optimizer/"
slot = {r[2] for r in setup_slots.SLOTS}
by = {}
def put(probe, *texts):
    for t in texts: by[t] = probe
put("slot_labels_name_their_reading", *slot, "Room heat source {} {}", *(v[0] for v in setup_slots._ROOM_ROLE.values()))
put("slot_labels_name_their_reading", *(k for k in T._TRANSLATIONS["sv"] if k.startswith("Room heat source")))
put("loop_return_follows_emitter", "Radiator loop return", "Floor loop return", "System water temperature", "Buffer tank temperature")
for lay in list(T.LAYOUTS.values()):
    put("requirement_matches_validity", lay.label, lay.requirement)
    if lay.key in T._LAYOUT_TEXT_POSITIONAL:
        put("loop_return_follows_emitter", T._LAYOUT_TEXT_POSITIONAL[lay.key][0]); put("requirement_matches_validity", *T._LAYOUT_TEXT_POSITIONAL[lay.key][1:])
put("no_valve_tank_is_pass_through", T.LAYOUTS["no_valve"].description)
put("single_tank_one_shared_flow_and_wood_folded", T.LAYOUTS["single_tank_valve"].description)
put("two_tank_draws_wood_first", T.LAYOUTS["two_tank_4way"].description)
put("direct_slab_bypasses_the_valve", T.LAYOUTS["valve_upper_direct_slab"].description, T._LAYOUT_TEXT_POSITIONAL["valve_upper_direct_slab"][1])
put("requirement_matches_validity", T.LAYOUTS["slab_shunt"].description)
put("zones_and_tanks_titles", "House: two zones", "House: one zone", "Heat pump", "Heat pump tank", "Buffer tank", "Wood furnace tank", "Outside", "not configured",
    "modelled as its own store", "(modelled as heat into the heat-pump tank)", "Mixing valve")
put("too_small_and_not_throttled_words", "System water", "too small to store", "none (delivery is not throttled)")
put("store_ceiling_is_buffer_max", "used as a store up to")
put("coil_refills_from_wood_tank", "(refilled through a coil in the wood tank)")
put("combi_names_a_hot_water_tank", "Hot water tank")
put("sensor_gap_unit", "Sensor-gap cost (empty slots, estimated extra / month)")
put("hybrid_summary_words", *T._HYBRID_TR["sv"])
put("unknown_layout_raises", "unknown layout {}")
back = {}
for t in T._TRANSLATIONS.values():
    for k, v in t.items(): back.setdefault(v, set()).add(k)
rows, miss = {}, []
for f in ("topology.py", "setup_slots.py"):
    for u, line, _k, text in L.units_of(C + f, open(C + f).read(), "D6"):
        h = u.split("#")[1].split(".")[0]
        ks = [text] if text in by else sorted(back.get(text, ()))
        p = {by.get(k) for k in ks} - {None}
        if not p:
            miss.append((f, line, text)); continue
        p = "combi_names_a_hot_water_tank" if "combi_names_a_hot_water_tank" in p else sorted(p)[0]
        bad = p.startswith("combi_names")
        rows[h] = (h, "claim", p, "false" if bad else "true",
                   "on a combi install hot water is made in the buffer store and no separate tank exists (topology.py describe_setup dhw_source=combi; render_text_summary's hot-water section)" if bad else "-")
os.makedirs(os.path.dirname(os.path.abspath(__file__)) + "/rows", exist_ok=True)
open(os.path.dirname(os.path.abspath(__file__)) + "/rows/t.tsv", "w").write("".join("\t".join(r) + "\n" for r in rows.values()))
print("RESULT rows=%d count" % len(rows)); print("\n".join(map(str, miss)))
