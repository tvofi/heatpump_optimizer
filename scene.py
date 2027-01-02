"""A scene turns 20 rooms down while C9 lifts the others at once: whose command is the last at each thermostat?

Each room carries a tenth of the pump's minimum flow and stands 0.6 open, so the sum is 1.2 and 1 is needed. The scene's calls
reach the thermostats one after another over `spread` s in a random order; each reports `answer` s later (half to one and a
half times). Our lift is decided on a report, `wait` s after the last one, and sent room by room, `ours` s a call, reading the
room again just before its call. Metric over 300 seeds: persons' changes written over, of 20 (mean, worst), and calls sent.
Control: answers and calls that take no time, where nothing can be written over.
"""
import random
import statistics

N, SHARE, OPEN = 20, 0.1, 0.6


def run(seed, spread, answer, ours, wait):
    rnd = random.Random(seed)
    order = rnd.sample(range(N), N)
    hit = {r: (k + 1) * spread / N for k, r in enumerate(order)}
    rep = {r: hit[r] + answer * rnd.uniform(.5, 1.5) for r in order}
    clock, lost, sent, level = 0.0, set(), 0, OPEN
    reports = sorted(rep.values())
    for k, e in enumerate(reports):
        if wait and k + 1 < N and reports[k + 1] - e < wait:
            continue  # another change came while we waited
        t = max(clock, e + wait)
        free = [r for r in range(N) if rep[r] > t]
        if not free or SHARE * level * len(free) >= 1 or level >= 1.5:
            continue
        level = 1.0 if level < 1.0 and SHARE * len(free) >= 1 else 1.5  # 1.5: all open, and it does not suffice
        for r in range(N):
            if rep[r] <= t:
                continue  # known to be a person's, or has become so
            sent += 1
            if hit[r] < t + ours:
                lost.add(r)
            t += ours
        clock = t
    return len(lost), sent


print("scene over  report  our call     wait: changes written over, mean and worst of 20; calls sent, mean")
for spread, answer, ours in ((10, 0, 0), (2, 1, .2), (2, 3, 1), (10, 1, .2), (10, 3, 1), (30, 3, 1), (30, 10, 1)):
    row = ""
    for wait in (0, 5, 10, 30):
        rs = [run(s, spread, answer, ours, wait) for s in range(300)]
        row += f"   {wait:2d} s: {statistics.mean(r[0] for r in rs):4.1f} {max(r[0] for r in rs):2d} {statistics.mean(r[1] for r in rs):5.1f}"
    print(f"{spread:7d} s{answer:6d} s{ours:7.1f} s{row}")
print("rooms of 20 persons may hold closed before no lift brings the sum to 1, by the shares' sum with all open:")
print("   " + "   ".join(f"{total}: {max(m for m in range(N + 1) if total / N * (N - m) >= 1 - 1e-9)}" for total in (1.0, 1.25, 1.5, 2.0, 3.0)))
