"""Each member's defect alone put back in the joined tree (names and signatures kept), run against its own test file.
pure.py <procs> [name ...]"""
import os, sys
sys.argv, ARGS = [sys.argv[0], "none", "1"], sys.argv[1:]
src = open(os.environ["JOIN_OUT"] + "/mut.py").read().split("\nSET, N = ")[0]
exec(src)
SET = "pure"
C0 = "custom_components/heatpump_optimizer/"
PURE = {
    "null (nothing put back)": ([], ["guard_pins.py", "features_actuation.py", "features_model.py"]),
    "null, features.py": ([], ["features.py"]),
    # 5188: only the first home is read
    "tibber: first home only": ([("price_model.py", "    if 1 not in held and len(held) > 1:", "    if False:"),
                                 ("price_model.py", "    return next(iter(held.values()), None)\n", "    return held.get(1)\n")],
                                ["features.py"]),
    "tibber: several homes guessed": ([("price_model.py", "    if 1 not in held and len(held) > 1:", "    if False:")], ["features.py"]),
    # 5108: the release line is the constant 15 again; then the house's floor for a zone house
    "block: constant 15": ([("boost.py", "    economy_floor_c = max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,)))",
                             "    economy_floor_c = ECONOMY_ABSOLUTE_FLOOR")], ["features_actuation.py"]),
    "block: the house's floor, not the zone's": ([("boost.py", "coord.comfort_floors_c(now)[0], snap, now, resume)",
                                                   "getattr(coord, '_ctx', coord)._opt_config.min_temp, snap, now, resume)")], ["features_actuation.py"]),
    "block: rails judge a form zone at the house's floor": ([("away.py", "for own in zone_configs(opt_config))",
                                                              "for own in [opt_config] * len(opt_config.zones))")], ["features_actuation.py"]),
    # 5176: the loop sensor reads whichever slab the house has
    "loop: any slab is the sensor's": ([("emitters.py", "    return tuple(slab.field for slab in slabs(p) if slab.field == \"slab_temperature\")",
                                         "    return tuple(slab.field for slab in slabs(p))")], ["features_model.py", "guard_pins.py"]),
}


def one(name):
    edits, scripts = PURE[name]
    d = tree("pure-" + re.sub(r"[^a-z0-9]+", "-", name), HEAD)
    for f, a, b in edits:
        edit(d, f, a, b)
    for s in scripts:
        report(name, s, d)
    shutil.rmtree(d)


names = ARGS[1:] or list(PURE)
open(f"{OUT}/mut-{SET}.txt", "a").close()
with ThreadPoolExecutor(int(ARGS[0])) as px:
    list(px.map(one, names))
with open(f"{OUT}/mut-{SET}.txt", "a") as f:
    f.write("END " + "; ".join(names) + "\n")
