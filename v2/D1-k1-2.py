"""V2 harness for D1-k1-2: production pump_arbiter.note_supply / release_supply / arbiter_record.STATES
with a stand-in coordinator whose SupplyWiring is built from bound methods exactly as
coordinator.py:7640-7642 builds it. Metric: of N coordinators that went through
note_supply -> release_supply and lost every outside reference, how many survive gc.collect()
(weakref alive), and len(STATES). Also prints the referrer chain for one survivor.
Arm 'nowiring': the same, but note_supply never ran (state_for only) -- null control.
Usage: PYTHONPATH=tests/hastub:custom_components python3 _v2/D1-k1-2.py [N] [arm]
"""
import functools, gc, sys, types, weakref
sys.path.insert(0, "custom_components")
from heatpump_optimizer import pump_arbiter, arbiter_record

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
ARM = sys.argv[2] if len(sys.argv) > 2 else "wired"
cancelled = []
def fake_interval(hass, cb, interval):
    box = [cb]
    def unsub(): box.clear(); cancelled.append(1)
    return unsub
pump_arbiter.async_track_time_interval = fake_interval

class Coord:
    def __init__(self):
        self.hass = types.SimpleNamespace()
        self.payload = bytearray(1 << 20)   # 1 MiB stand-in for plan/history state
    def arbiter_inputs(self): return types.SimpleNamespace(hass=self.hass)
    async def _write_supply(self, on): pass
    def _cut_action(self): pass
    async def _async_step_tail(self, flag): return False

refs = []
for _ in range(N):
    c = Coord()
    held = pump_arbiter.state_for(c)
    if ARM == "wired":
        pump_arbiter.note_supply(held, pump_arbiter.SupplyWiring(
            c.arbiter_inputs, None, c._write_supply, c._cut_action,
            functools.partial(c._async_step_tail, True)), True)
    pump_arbiter.release_supply(held)       # what pump_arbiter.release runs at unload
    refs.append(weakref.ref(c))
    del c, held
gc.collect()
alive = [r for r in refs if r() is not None]
print(f"RESULT v2_arm={ARM} N={N} unsub_called={len(cancelled)}")
print(f"RESULT v2_alive_after_release={len(alive)}/{N}")
print(f"RESULT v2_states_len={len(arbiter_record.STATES)}")
if alive:
    o = alive[0]()
    st = arbiter_record.STATES[o]
    print("chain: STATES[coord] -> ArbiterState.wiring =", type(st.wiring).__name__,
          "-> inputs.__self__ is coord:", st.wiring.inputs.__self__ is o)
