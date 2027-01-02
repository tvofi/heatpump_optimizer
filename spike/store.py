"""The record through the learners' own document: written and read back in a new object, a document of v12.0.0 without it, a
damaged one, and a week-old snapshot taught by the sensor restored while the verdict stands.
COMMAND (a patched tree's root): PYTHONPATH=tests/hastub python3 store.py"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
T = sys.modules[type(M.Rig().co._learned.room_trust).__module__]

r = M.Rig(); L = r.co._learned
L.room_trust.readings = {"sensor.indoor": T.Reading([.2] * 12, [.2] * 12, 40.0, 72.0, True)}
doc = json.loads(json.dumps(L.payload(), default=str)); N = M.Rig().co._learned
N._load_folds(doc); print("read back equal:", N.room_trust == L.room_trust)
for name, stored in (("v12.0.0, no key", {k: v for k, v in doc.items() if k != "room_trust"}),
                     ("damaged row", dict(doc, room_trust={"sensor.indoor": {"rises": "x"}})), ("damaged record", dict(doc, room_trust=7))):
    N._load_folds(stored); print(name + ":", N.room_trust.readings)
old = dict(doc, house_heat_loss_scale=1.6, house_heat_loss_samples=500, room_trust={})
L.restore(old); print("snapshot restored, verdict stands: scale", L.house_heat_loss_scale, "folds", L.house_heat_loss_samples, "misplaced", L.room_trust.readings["sensor.indoor"].misplaced)
L.room_trust.readings["sensor.indoor"].misplaced = False
L.restore(old); print("snapshot restored, no verdict: scale", L.house_heat_loss_scale, "folds", L.house_heat_loss_samples)
