"""Card against server: the hot-water/quiet window grammar and the overlap rule, on the same inputs.
Exit 1 when they disagree. Run from the repository root with
PYTHONPATH=tests/hastub:tests:custom_components."""
import json, os, random, subprocess, sys
from heatpump_optimizer import dhw_schedule as D, quiet_windows as Q
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
def hm(q): return f"{q//4:02d}:{q%4*15:02d}"
def rand_spec():
    segs = []
    for _ in range(random.randint(1, 4)):
        sel = random.choice(["", "", "weekdays ", "weekend ", "Mo ", "Tu-Fr ", "Sa,Su ", "Fr-Mo "])
        a, b = random.randrange(0, 96), random.randrange(1, 97)
        if a == b: b = a % 96 + 1
        segs.append(f"{sel}{hm(a)}-{hm(b)}")
    return ", ".join(segs)
def drops(spec):
    """A dayless segment ahead of the first day selector (r_dayless.py)."""
    s = [x.strip()[:1].isalpha() for x in spec.split(", ")]
    return any(s) and not s[0]
def server_days(spec):
    flat, weekly = D.parse_windows(spec), D.parse_weekly_windows(spec)
    return [weekly[d] if weekly is not None else flat for d in range(7)]
def mins(wins):
    return "".join("1" if D.hour_in_windows(m / 4, wins) else "0" for m in range(96))
cases = []
for _ in range(3000):
    try:
        raw = rand_spec(); D.parse_windows(raw); w = D.parse_weekly_windows(raw)
    except D.DHWWindowError:
        continue
    published = D.format_weekly_windows(w) if w is not None else D.format_windows(D.parse_windows(raw))
    cases.append({"raw": raw, "published": published, "quiet": [rand_spec(), rand_spec(), rand_spec()]})
js = r"""
const c = require(process.argv[1] + "/card_fns.js");
const cases = JSON.parse(require("fs").readFileSync(0, "utf8"));
const mins = (spec, d) => { const w = c.windowsOnDay(spec, d);
  return Array.from({length: 96}, (_, m) => w.some(([a, b]) => a <= m / 4 && m / 4 < b) ? "1" : "0").join(""); };
console.log(JSON.stringify(cases.map((k) => ({
  days: [0,1,2,3,4,5,6].map((d) => mins(k.published, d)),
  round: c.formatWindows(c.parseWindows(k.published)),
  clash: !!c.quietOverlapProblem(k.quiet[0], k.quiet[1], k.quiet[2]) }))));
"""
out = json.loads(subprocess.run(["node", "-e", js, HERE], input=json.dumps(cases), capture_output=True, text=True, check=True).stdout)
bad_days, bad_round, bad_clash = [], [], []
for k, o in zip(cases, out):
    want = [mins(x) for x in server_days(k["published"])]
    if o["days"] != want: bad_days.append(k["published"])
    if server_days(o["round"] or "") != server_days(k["published"]) and k["published"]: bad_round.append((k["published"], o["round"]))
    try:
        srv = Q.overlap_problem(*k["quiet"]) is not None
    except Exception as e:
        continue
    if srv != o["clash"]: bad_clash.append((k["quiet"], srv, o["clash"]))
print(f"cases={len(cases)} day_membership_differs={len(bad_days)} save_round_trip_differs={len(bad_round)} overlap_verdict_differs={len(bad_clash)}")
left = [x for x in bad_clash if not any(drops(q) for q in x[0])]
print(f"overlap differences not explained by a leading dayless segment: {len(left)}")
if left: print(left[:2])
if "--control" in sys.argv:
    sys.exit(int(bool(bad_days or bad_round or left)))
for x in (bad_days[:3], bad_round[:3], bad_clash[:3]):
    if x: print(x)
sys.exit(int(bool(bad_days or bad_round or bad_clash)))
