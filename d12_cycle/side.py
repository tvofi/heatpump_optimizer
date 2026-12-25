"""side.py: the bookkeeping of side.sh.

whole OUT ROWS_DIR HOUSES COLD PART/OF SETS...   every life and plan that was given has a line, without an error; else exit 1
differ MAIN OUT ROWS_DIR LIST.json SETS...       the ordinary rows whose plans are not main's kept ones, to be solved for main on this machine
bits MAIN OUT LIST.json SETS...                  SAME or DIFFERENT, each differing row by name: against main as kept, or as solved here
share MAIN.lives HEAD.lives K/N OUT              the lives of every Nth house, both trees
"""
import gzip
import json
import sys

what, a = sys.argv[1], sys.argv[2:]
read = lambda p: [json.loads(x) for x in gzip.open(p, "rt")]
key = lambda d: (d["set"], d["row"], d["variant"])
bare = lambda d: {k: v for k, v in d.items() if k not in ("cpu", "floor")}  # floor: follows from the row, and main's side was kept before it was written

if what == "whole":
    out, rows_dir, houses, cold, part, *sets = a
    k, of = map(int, part.split("/"))
    names = lambda p: [r[1] for r in json.load(open(p))]
    want = {"lives": [(n, v) for v in range(4) for n in names(houses)][k::of], "cold": [(n, v) for n in names(cold) for v in range(4)][k::of]}
    bad = 0
    for f, given in want.items():
        got = {(d["row"], d["variant"]): d for d in read(f"{out}/{f}.jsonl.gz")}
        gone, err = [x for x in given if x not in got], [(x[0][:60], x[1], d["error"]) for x, d in got.items() if "error" in d]
        held = sum(d.get("held_at_h") is not None for d in got.values())
        print(f"{f}: {len(got)} of {len(given)}, cycle completed in {held}, errors {len(err)} {err[:4]}, missing {len(gone)} {gone[:2]}")
        bad += len(gone) + len(err)
    for s in sets:
        got, given = read(f"{out}/plans-{s}.jsonl.gz"), 4 * len(json.load(open(f"{rows_dir}/{s}.json"))[k::of])
        err = [(d["set"], d["row"][:60], d.get("error") or d["status"]) for d in got if "error" in d or d["status"].startswith("failed")]
        print(f"{s}: {len(got)} of {given} plans, errors {len(err)} {err[:4]}")
        bad += len(got) != given  # a row the tree refuses is an answer, and is compared as one
    sys.exit(1 if bad else 0)
elif what == "differ":
    main, out, rows_dir, listed, *sets = a
    again = {}
    for s in sets:
        m, h = ({key(d): bare(d) for d in read(f"{x}/plans-{s}.jsonl.gz")} for x in (main, out))
        names = {q[:2] for q in m if m[q] != h.get(q)} | {q[:2] for q in h if q not in m}
        again |= {tuple(r[:2]): r for r in json.load(open(f"{rows_dir}/{s}.json")) if tuple(r[:2]) in names}
    json.dump(list(again.values()), open(listed, "w"))
    print("ORDINARY ROWS THAT DIFFER from main as solved on its own machine:", len(again))
elif what == "bits":
    main, out, listed, *sets = a
    here = {key(d): bare(d) for d in read(f"{out}/main-here.jsonl.gz")}
    again = {tuple(r[:2]) for r in json.load(open(listed))}
    total = 0
    for s in sets:
        m, h = ({key(d): bare(d) for d in read(f"{x}/plans-{s}.jsonl.gz")} for x in (main, out))
        diff = {}
        for q in sorted(set(m) | set(h)):
            x, y = (here.get(q) if q[:2] in again else m.get(q)), h.get(q)
            if x is None or y is None or x != y:
                diff[q] = ["no line"] if x is None or y is None else [f for f in {**x, **y} if x.get(f) != y.get(f)]
        total += len(diff)
        print(s, "solves", len(m), len(h), "differ on one machine", len(diff))
        for q, f in diff.items():
            print("  ", *q, f)
    print("SAME" if not total else "DIFFERENT")
    sys.exit(2 if total else 0)
elif what == "share":
    main, head, part, out = a
    k, n = map(int, part.split("/"))
    lines = [x for p in (main, head) for x in open(p)]
    names = sorted({json.loads(x)["row"] for x in lines})[k::n]
    open(out, "w").writelines(x for x in lines if json.loads(x)["row"] in names)
