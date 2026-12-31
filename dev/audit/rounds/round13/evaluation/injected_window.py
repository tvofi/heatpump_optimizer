#!/usr/bin/env python3
"""Round 12's bugs by the window their recorded cause merged in (a lead for decision 0018's `injected`, never the term).

Usage: python3 -I dev/audit/rounds/round13/evaluation/injected_window.py --repo . --roster <SHA:PATH> --this v11.0.0..v12.0.0 --last v10.0.0..v11.0.0

Reads each roster group's `bugs` (finding id -> caused_by.cause, confirmed_by, note): a cause `#N` is dated by the first-parent
commit on the --this range's end whose subject names pull request N (`Merge pull request #N ` or a squash's `(#N)`); `original`
is the bug's own first writing. Prints the counts per window, the 0018 figure (this window plus the last, per 100 production
merges of this window, the denominator given by --production), how the cause was confirmed, and the groups whose several bugs
share one cause. A lead: 0018 section 5 wants the cause from the root-cause seat per bug; this prints who confirmed it.
Null control: a bug whose cause names no pull request on main prints under `undated`, never in a window.
"""
import argparse, collections, json, re, subprocess


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--roster", required=True)
    ap.add_argument("--this", required=True)
    ap.add_argument("--last", required=True)
    ap.add_argument("--production", type=int)
    a = ap.parse_args()
    ros = json.loads(git(a.repo, "show", a.roster))
    ros = ros if isinstance(ros, list) else ros["groups"]
    end = a.this.split("..")[1]
    when = {}
    for line in git(a.repo, "log", "--first-parent", "--format=%ct\t%s", end).split("\n"):
        if "\t" not in line:
            continue
        t, s = line.split("\t", 1)
        for n in re.findall(r"Merge pull request #(\d+) |\(#(\d+)\)$", s):
            when.setdefault(n[0] or n[1], int(t))
    bound = lambda r: [int(git(a.repo, "log", "-1", "--format=%ct", x).strip()) for x in r.split("..")]
    t0, t1 = bound(a.this)
    l0, l1 = bound(a.last)
    win, how, shared, multi = collections.Counter(), collections.Counter(), 0, 0
    for g in ros:
        bugs = g.get("bugs") or {}
        causes = set()
        for b in bugs.values():
            cb = b.get("caused_by") or {}
            c = cb.get("cause")
            causes.add(c)
            how[(cb.get("confirmed_by") or "unconfirmed") + " / " + ((cb.get("note") or "").split(" for ")[0].split("(")[0] or "no note")] += 1
            if c == "original":
                win["original"] += 1
            elif isinstance(c, str) and c.lstrip("#") in when:
                t = when[c.lstrip("#")]
                win["this window" if t0 < t <= t1 else "last window" if l0 < t <= l1 else "before the last window"] += 1
            else:
                win["undated"] += 1
        if len(bugs) > 1:
            multi += 1
            shared += len(causes) == 1
    n = sum(win.values())
    print(f"BUGS {n} " + " ".join(f"{k.replace(' ', '_')}={v}" for k, v in sorted(win.items())))
    inj = win["this window"] + win["last window"]
    if a.production:
        print(f"INJECTED_LEAD {inj} of {n} bugs with a cause in this window or the last; {100 * inj / a.production:.1f} per 100 production merges ({a.production})")
    for k, v in how.most_common():
        print(f"CONFIRMED_BY {v}\t{k}")
    print(f"GROUPS_WITH_SEVERAL_BUGS {multi} OF_THEM_ONE_CAUSE_FOR_ALL {shared}")


if __name__ == "__main__":
    main()
