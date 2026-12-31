"""The table of a replay: python3 table.py main.jsonl [each]. Only houses that both trees have lived count."""
import json, statistics as st, sys
rows = [json.loads(x) for x in open(sys.argv[1])]
bad = [r for r in rows if "error" in r]
by = {(r["id"], r["side"]): r for r in rows if "error" not in r}
sides = sorted({s for _, s in by}, reverse=True)
ids = sorted({i for i, _ in by if all((i, s) in by for s in sides)})
print(f"{len(rows)} lives, {len(bad)} failed, {len(ids)} houses whole")
for r in bad:
    print("FAILED", r["id"], r["side"], r["error"][-160:].replace("\n", " "))


def late(r):
    """Hours from each cycle's due time (7 days after the credit before it) to its credit; negative is early."""
    was, out = -144.0, []
    for c in r["credits"]:
        out.append(c - was - 168.0)
        was = c
    return out


print("kind | tree | houses | credited cycles | houses with none | attempts given up | h boost opened to credit, median / worst | worst h past due | longest gap d, median / worst | kWh in 14 d, mean | K left in store, mean")
for kind in ("layered", "uniform", "tank_in_tank", "separate"):
    for s in sides:
        rs = [by[i, s] for i in ids if by[i, s]["kind"] == kind]
        if not rs:
            continue
        took = [c - o for r in rs for o, c in zip(r["opened"], r["credits"])] if all(not r["attempts"] for r in rs) else [
            c - max([o for o in r["opened"] if o <= c] or [c]) for r in rs for c in r["credits"]]
        lates = [x for r in rs for x in late(r)]
        print(kind, "|", s, "|", len(rs), "|", sum(len(r["credits"]) for r in rs), "|", sum(not r["credits"] for r in rs), "|", sum(len(r["attempts"]) for r in rs), "|",
              f"{st.median(took):.2f} / {max(took):.2f}", "|", f"{max(lates):.2f}", "|", f"{st.median(r['gap_d'] for r in rs):.2f} / {max(r['gap_d'] for r in rs):.2f}", "|",
              f"{st.mean(r['kwh'] for r in rs):.1f}", "|", f"{st.mean(r['store'] for r in rs):.1f}")
if len(sys.argv) > 2:
    for i in ids:
        for s in sides:
            r = by[i, s]
            print(i, r["climate"], int(r["vol"]), r["loss"], r["price"], s, "credits", r["credits"], "opened", r["opened"], "attempts", r["attempts"], "gap", r["gap_d"], "kWh", r["kwh"], "peak", r["peaks"], r["last_peak"], "room", r["room"])
