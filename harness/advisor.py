"""cwd = tree. What the sensor advisor tells a plain house (no valve) and what an idle buffer does in one day."""
import sys, json, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
import golden
for n in ('coord_minimal', 'coord_two_zone', 'coord_dhw'):
    cap = golden.capture_coordinator(golden.coordinator_scenarios()[n])
    def walk(x, p=''):
        if isinstance(x, dict):
            for k, v in x.items():
                if 'advisor' in str(k): print(n, p + '/' + k, json.dumps(v)[:1500])
                else: walk(v, p + '/' + str(k))
    walk(cap)
