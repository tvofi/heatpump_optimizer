"""The rule on real rosters of handoff/audit-r12-roster (run from the repository root)."""
import json, subprocess, sys
sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl
P = "dev/programme/rosters/wave-r12-groups.json"
TIP = "origin/handoff/audit-r12-roster"
def load(c): return rl.groups_of(json.loads(subprocess.check_output(["git", "show", f"{c}:{P}"])))
tip = load(TIP)
# groups marked done at each commit that the branch later set back to carries-open
bad = []; total = 0
for c in ("df66eba7823", "959f9dc24d8", "370822a417"):
    at = load(c)
    wrong = [n for n, g in at.items() if g["resume"]["stage"] == "done" and tip[n]["resume"]["stage"] == "carries-open"]
    still = [n for n in wrong if rl.done_why(at[n], ".", groups=at) is None]
    print(f"{c}: {len(wrong)} groups marked done and later reopened; the rule says open for {len(wrong)-len(still)}; done: {still}")
    bad += still; total += len(wrong)
proven = [n for n, g in tip.items() if g["resume"]["stage"] == "done" and g.get("carry")
          and all((rl.carry_mark(x) or ("",))[0] == "implemented" for x in g["carry"])]
kept = [n for n in proven if rl.done_why(tip[n], ".", groups=tip) is None]
for n in proven: print(f"  every carry implemented: {n}: {rl.done_why(tip[n], '.') or 'done'}")
print(f"{len(kept)} of {len(proven)} groups with every carry on main read done")
ok = total > 0 and not bad and kept == proven and proven
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
