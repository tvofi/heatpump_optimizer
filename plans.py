"""The whole cycle with its plan and sensors, per coordinator scenario of tests/golden.py, as one digest."""
import hashlib, json, sys
sys.path[:0] = ["tests", "."]
import golden
for name, cfg in golden.coordinator_scenarios().items():
    try: got = golden.capture_coordinator(cfg)
    except Exception as err: print(name, "ERROR", type(err).__name__, str(err)[:120], flush=True); continue
    text = json.dumps(got, sort_keys=True, default=str); print(name, hashlib.sha256(text.encode()).hexdigest()[:16], len(text), flush=True)
