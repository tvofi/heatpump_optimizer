"""Aggregates raw/ (race.py) and raw_dp/ (dhw_dp.py) into the counts and leave-one-out ranges REPORT.md quotes.

RUN  $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/summary.py   (no measurement: it reads the committed rows)
"""
import glob, json, statistics as S  # noqa: E401
from collections import defaultdict
R = "dev/audit/rounds/round13/D0/s1/"


def rows(d):
    return {r["cell"]: r for f in sorted(glob.glob(R + d + "/*.jsonl")) for r in map(json.loads, open(f))}


def spread(name, v):
    v = sorted(v)
    if len(v) >= 5:
        print(f"RESULT {name}_n={len(v)} mean={S.mean(v):.4f} median={S.median(v):.4f} min={v[0]:.4f} max={v[-1]:.4f} drop_best_mean={S.mean(v[:-1]):.4f}")


race, dp = rows("raw"), rows("raw_dp")
good = {c: r for c, r in race.items() if "error" not in r}
for r in good.values():  # parity from the stored feasibility; a peak counts against the pump's 6 kW, not against production's own peak
    a, b = r["starts"]["feas"], r["feas"]
    r["starts"]["ok"] = all(x <= y + 1e-3 for x, y in zip(a[:3], b[:3])) and a[3] <= max(6.0, b[3]) + 2e-3
print(f"RESULT race_cells={len(race)} errors={len(race) - len(good)}")
if good:
    print("status", {s: sum(r["status"] == s for r in good.values()) for s in {r["status"] for r in good.values()}})
    for lim in (0.01, 0.05, 0.1, 0.25):
        hit = [c for c, r in good.items() if r["starts"]["ok"] and r["starts"]["gap"] > lim]
        print(f"RESULT starts_gap_over_{lim}={len(hit)} refused_by_parity={sum(1 for r in good.values() if not r['starts']['ok'] and r['starts']['gap'] > lim)}"
              f" polish_over={sum(r.get('polish', 0) > lim for r in good.values())} de_over={sum(r.get('de', 0) > lim for r in good.values())}")
    by = defaultdict(list)
    for c, r in good.items():
        g = max(r["starts"]["gap"], 0) if r["starts"]["ok"] else 0
        p = c.split("/")
        for k in (p[0], p[1], p[2], p[3], p[4], p[5]):
            by[k].append((g, c))
    for k, v in by.items():
        spread("starts_gap[" + k + "]", [g for g, _ in v])
    print("top starts:")
    for c, r in sorted(good.items(), key=lambda kv: -kv[1]["starts"]["gap"])[:25]:
        s = r["starts"]
        print(f"  {s['gap']:.3f} ok={s['ok']} obj={r['prod']:.2f} cost {r['cost']:.2f}->{s['cost']:.2f} def {r['deferred']:.2f}->{s['deferred']:.2f} "
              f"step0 {s['step0'][0]:.2f}->{s['step0'][1]:.2f} feas {[round(x, 3) for x in r['feas']]}->{[round(x, 3) for x in s['feas']]} {c}")
    for arm in ("polish", "de"):
        print("top", arm, [(round(r[arm], 3), c) for c, r in sorted(((c, r) for c, r in good.items() if arm in r), key=lambda kv: -kv[1][arm])[:8]])
gd = {c: r for c, r in dp.items() if "error" not in r}
print(f"RESULT dp_cells={len(dp)} errors={len(dp) - len(gd)} parity_ok={sum(r['ok'] for r in gd.values())}")
for i, axis in ((0, "price"), (4, "plant"), (5, "horizon")):
    by = defaultdict(list)
    for c, r in gd.items():
        if r["ok"] and r["ship"] > 0.05:
            by[c.split("/")[i]].append(max(r["gain"], 0))
    for k, v in sorted(by.items()):
        spread(f"dp_gain_sek[{axis}={k}]", v)
print("top dp", [(round(r["gain"], 2), round(r["ship"], 2), round(r["cost"], 1), c) for c, r in sorted(((c, r) for c, r in gd.items() if r["ok"]), key=lambda kv: -kv[1]["gain"])[:12]])
print("shipped shortfall cells", sum(r["gaps"] > 0 for r in gd.values()), "bound removes it", sum(r["ok"] and r["breach"][0] > 1 and r["breach"][1] < 1 for r in gd.values()))
print("dp errors", [r["error"][-150:] for r in dp.values() if "error" in r][:3], "race errors", [r["error"][-200:] for r in race.values() if "error" in r][:3])
