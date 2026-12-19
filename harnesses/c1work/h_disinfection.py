# DisinfectionSwitch.failed is documented "True while the most recent write attempt raised".
# Drives _write with a service call that returns normally (no raise) while the switch reads
# back unchanged; prints 1 when `failed` is then True (set without a raise), else 0.
# NULL=1: the switch reads back the commanded state, so the write lands and failed stays False.
import asyncio, os, sys; sys.path.insert(0, sys.path[0])
from load import load
m = load('disinfection', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
state = {'switch.dis': 'off'}
async def service(domain, svc, data, blocking=False):
    if os.environ.get('NULL'):
        state[data['entity_id']] = 'on' if svc == 'turn_on' else 'off'
sw = m.DisinfectionSwitch({}, service, lambda e: state.get(e))
raised = False
try:
    asyncio.run(sw._write('switch.dis', 'turn_on'))
except Exception:
    raised = True
print(int(sw.failed and not raised))
