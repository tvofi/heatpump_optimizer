#!/usr/bin/env python3
"""Metric: per site of D3-s2, the check that went red on the mutant, or that none did.

Reads the logs forkdrive.py and plain.py wrote (OUT/fork-*.jsonl, OUT/p*/plain.jsonl).
A plain (on-disk) red or a fork red is a kill; a site with neither is OPEN, listed
with every script that ran on it whole.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/merge.py OUT [--write]
      --write puts the table in prescreen.json beside this file.
Expected: RESULT sites=1383 (exact).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sites  # noqa: E402


def lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def build(out):
    rows = sites.load()
    table = [dict(id=i, key=r["key"], line=r["line"], kind=r["kind"], old=r["old"], new=r["new"],
                  recorded=r["recorded"], triage=(r["triage"] or {}).get("verdict"),
                  killed_by=None, why=None, how=None, fork_green=[], plain_green=[], plain_timeout=[])
             for i, r in enumerate(rows)]
    for log in sorted([*out.glob("p*/plain.jsonl"), *out.glob("stale/plain.jsonl")]):
        for d in lines(log):
            if d["id"] < 0:
                continue
            t = table[d["id"]]
            if d["red"]:
                if t["how"] != "plain":
                    t.update(killed_by=d["script"], why=(d["fails"] or [d["err"]])[0][:200], how="plain")
            else:
                t["plain_timeout" if d["rc"] == 124 else "plain_green"].append(d["script"])
    for sid, script, pool, check in json.loads((HERE / "pool_kills.json").read_text()):
        if not table[sid]["killed_by"]:  # attributed by hand from pool.py's logs: the check names the mutant
            table[sid].update(killed_by=script, why=check, how="pool " + pool)
    for log in sorted(out.glob("fork-*.jsonl")):
        null = lines(out / log.name.replace("fork-", "null-"))
        broken = {why.split(" [")[0] for _k, _v, why in null}
        raises = any(v == "KILLED-EXC" for _k, v, _w in null)  # then no exception counts there
        for d in lines(log):
            if d["id"] < 0:
                continue
            t = table[d["id"]]
            if d["verdict"].startswith("KILLED") and (
                    d["why"].split(" [")[0] in broken or raises and d["verdict"] == "KILLED-EXC"):
                t["fork_green"].append("%s:FORK-BROKEN" % d["script"])
            elif d["verdict"].startswith("KILLED"):
                if not t["killed_by"]:
                    t.update(killed_by=d["script"], why=d["why"][:200], how="fork")
            else:
                t["fork_green"].append("%s:%s" % (d["script"], d["verdict"]))
    for sid, ruling in json.loads((HERE / "rulings.json").read_text()).items():
        table[int(sid)]["ruling"] = ruling
    for t in table:
        if not t["killed_by"] and "ruling" not in t and t["triage"] == "equivalent":
            t["ruling"] = "equivalent, as its triage row argues; its windows were green in every script driven"
    return table


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]).resolve()
    table = build(out)
    print("RESULT sites=%d count" % len(table))
    print("RESULT killed=%d count" % sum(bool(t["killed_by"]) for t in table))
    for who, n in collections.Counter((t["killed_by"], t["how"]) for t in table).most_common():
        print("  %5d %s" % (n, who))
    openers = [t for t in table if not t["killed_by"]]
    tried = [t for t in openers if t["fork_green"] or t["plain_green"] or t["plain_timeout"]]
    print("RESULT open=%d count (tried %d)" % (len(openers), len(tried)))
    print("RESULT survivors=%d count" % sum("SURVIVOR" in t.get("ruling", "") for t in openers))
    print("RESULT unruled=%d count" % sum("ruling" not in t for t in openers))
    for t in tried:
        print("OPEN %d %s L%d %s | %s | fork=%s plain=%s to=%s" % (
            t["id"], t["key"].split("heatpump_optimizer/")[1], t["line"], t["new"].strip()[:70], t["triage"],
            [x.replace("tests/", "") for x in t["fork_green"]], [x.replace("tests/", "") for x in t["plain_green"]],
            t["plain_timeout"]))
    for name in ("p1", "p2", "p3", "p4", "p5"):
        for d in lines(out / name / "plain.jsonl"):
            if d["id"] < 0:
                print("NULL", d["script"], "red=%s rc=%s %.0fs" % (d["red"], d["rc"], d["seconds"]), d["fails"][:4])
    if "--write" in sys.argv:
        (HERE / "prescreen.json").write_text(json.dumps(table, indent=0) + "\n")
