"""What counting dismissed and moved carries changes, on the real rosters (repository root)."""
import json, subprocess, sys, types
sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl
BASE = "cbb8ba20643d44a5ae7fc987263977e7d053bbcd"; P = "dev/programme/rosters/wave-r12-groups.json"
old = types.ModuleType("old"); old.__file__ = rl.__file__
exec(compile(subprocess.check_output(["git", "show", f"{BASE}:tools/audit/seat/roster_lib.py"], text=True), "old", "exec"), old.__dict__)
for c in ("df66eba7823", "959f9dc24d8", "370822a417", "origin/handoff/audit-r12-roster"):
    G = rl.groups_of(json.loads(subprocess.check_output(["git", "show", f"{c}:{P}"], text=True)))
    done = [n for n, g in G.items() if g["resume"]["stage"] in rl.DONE_STAGES]
    t = rl._touched(".", rl._implemented(G.values()))
    a = {n for n in done if old.done_why(G[n], ".") is None}
    b = {n for n in done if rl.done_why(G[n], ".", groups=G, touched=t) is None}
    print(f"{c}: {len(done)} marked done; proven before {len(a)}, now {len(b)}; changed: {sorted(a ^ b)}")
