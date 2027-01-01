"""Hash of a whole plan for a floor house its pump fits (the nameplate is the weaker figure): base and new must be equal."""
import hashlib, json, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import golden as G
s = G.SCENARIOS["valve_storage"]
for two in (False, True):
    for kw, loss in ((3., .2), (5., .3)):
        po = {**s.get("param_overrides", {}), "upper_floor_emitter": "floor" if two else None, "lower_floor_emitter": "floor", "heat_loss_coefficient": loss,
              "upper_floor_heat_loss": loss / 2, "lower_floor_heat_loss": loss / 2, "max_electrical_power": kw}
        c = G.capture("x", {**s, "two_zone": two, "param_overrides": po})
        print("two floors" if two else "one zone", kw, loss, hashlib.sha256(json.dumps(c, sort_keys=True, default=str).encode()).hexdigest()[:12], c["predicted_cost"], flush=True)
