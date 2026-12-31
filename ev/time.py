"""One timed load of the roster file <argv 1>, in a fresh process at the repository root."""
import sys, time
sys.path.insert(0, "tools/audit/seat")
t = time.time()
import roster_lib as rl
text = open(sys.argv[1]).read(); calls = []; real = rl._git
rl._git = lambda *a, **k: (calls.append(a[1]), real(*a, **k))[1]
rl.parse_roster(text, ".", "wave-r13-groups.json")
print(f"load {time.time()-t:.2f} s, {len(calls)} git calls")
