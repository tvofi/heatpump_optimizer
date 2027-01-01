"""V2 for D14-s2-02 and D14-s2-73. Run from the worktree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D14-3/v2_02_73_attribution.py
Metrics: (a) in_class verdict per canceller credential, for a live head; (b) from the committed snapshot, class attempts that the
pause's own rule (one victim pull request per pass, passes >= 5 min apart) cannot have made all of; (c) leave-one-out on the minutes."""
import importlib.util, json, re, datetime as dt
from pathlib import Path
s = importlib.util.spec_from_file_location("L", "dev/audit/harnesses/livehead_cancels.py"); L = importlib.util.module_from_spec(s); s.loader.exec_module(L)
for by in ("@operator", "timeout+@operator", f"@{L.BOT.lstrip('@')}", "concurrency"):
    for live in (True, False): print("RESULT in_class", by, "live" if live else "superseded", L.in_class({"live": live, "by": by}))
src = Path("dev/audit/harnesses/livehead_cancels.py").read_text()
print("RESULT detector_mentions_pause=", len(re.findall(r"paused\.json|ci_pause|PAUSED", src)))
it = [x for x in json.load(open("dev/audit/rounds/round13/D14/s2-twin/livehead_snapshot.json"))["items"] if L.in_class(x)]
T = lambda x: dt.datetime.fromisoformat(x["cancel"].replace("Z", "+00:00"))
it.sort(key=T); ev = []
for x in it:
    if ev and ev[-1]["b"] == x["branch"] and (T(x) - ev[-1]["t"]).total_seconds() < 60: ev[-1]["n"] += 1; ev[-1]["t1"] = T(x)
    else: ev.append({"b": x["branch"], "t": T(x), "t1": T(x), "n": 1, "m": 0})
    ev[-1]["m"] = round(ev[-1]["m"] + x["minutes"], 1)
close = [(a["b"], b["b"], round((b["t"] - a["t1"]).total_seconds())) for a, b in zip(ev, ev[1:]) if (b["t"] - a["t1"]).total_seconds() < 300]
last, possible = None, 0
for e in ev:
    if last is None or (e["t"] - last).total_seconds() >= 300: possible += 1; last = e["t"]
print("RESULT attempts=", len(it), "events=", len(ev), "events_a_5_min_paced_pause_could_have_made_at_most=", possible, "closer_than_5_min=", close)
m = [x["minutes"] for x in it]; print("RESULT minutes=", round(sum(m), 1), "without_largest=", round(sum(m) - max(m), 1), "by_kind=", {k: round(sum(x["minutes"] for x in it if x["pr_kind"] == k), 1) for k in {x["pr_kind"] for x in it}}, "median=", sorted(m)[len(m)//2])
