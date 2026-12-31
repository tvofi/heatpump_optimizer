#!/usr/bin/env python3
"""Per dimension brief, what round 12's records say, read where round 12 left them (decision 0018 section 3, dimension row).

Usage: python3 -I dev/audit/rounds/round13/evaluation/dimension_bus_read.py --repo . --ref <graded sha> --roster <SHA:PATH> [--remote origin]

Round 12 put no reports-B*.json and no JUDGE.json under dev/audit/rounds/round12/ on main, so round 11's
dimension_read.py and round 12's coverage_read.py print zero rows at v12.0.0. This reads, git only:
  the judged register   dev/audit/rounds/round12/plan/REGISTER-r12.json at --ref (`verdicts`: id, dimension, verdict,
                        stop_rule_class), which holds the intake sweep's rows and round 12's own;
  the roster            each group's `findings` and resume.stage: an id in a group at stage done is removed;
  the finder seats      every dev/audit/rounds/round12/<D>/<seat>/REPORT.json on <remote>/handoff/audit-r12-find-* and
                        <remote>/handoff/audit-r12-catchup-*: its `coverage` rows (step, examined, universe, not_reached).
One line per dimension of dev/audit/config/rotation.json at --ref. A step's figure sums examined over universe across the
seat rows that report it (two seats over one universe sum to no union: the row count is beside it); a step with no row
counts 0, as 0018 section 2 counts it. `least` is a lead for `coverage`, never the term: no tracked enumerator of 0018
aggregates rows that live on refs, and the intake sweep's cells (r12pre/find/*: CELLS.md, prose) are not read here.
Null control: a register with no row of a dimension prints judged 0 for it; a seat ref with no REPORT.json adds no row.
"""
import argparse, collections, json, re, subprocess


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--roster", required=True)
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args()
    reg = json.loads(git(a.repo, "show", f"{a.ref}:dev/audit/rounds/round12/plan/REGISTER-r12.json"))["verdicts"]
    ros = json.loads(git(a.repo, "show", a.roster))
    ros = ros if isinstance(ros, list) else ros.get("groups", ros)
    stage = {}
    for g in ros:
        st = (g.get("resume") or {}).get("stage")
        for f in g.get("findings") or []:
            fid = f if isinstance(f, str) else (f.get("id") if isinstance(f, dict) else None)
            if fid:
                stage.setdefault(fid, set()).add(st)
    rot = json.loads(git(a.repo, "show", f"{a.ref}:dev/audit/config/rotation.json"))
    dims = [d for d, e in rot.items() if not d.startswith("_") and isinstance(e, dict)]
    refs = [r.strip() for r in (git(a.repo, "branch", "-r") or "").split("\n")
            if re.match(rf"\s*{a.remote}/handoff/audit-r12-(find|catchup)-", r)]
    cov = collections.defaultdict(lambda: [0, 0, 0, 0])
    seats = collections.defaultdict(set)
    for ref in refs:
        for f in (git(a.repo, "ls-tree", "-r", "--name-only", ref, "dev/audit/rounds/round12/") or "").split("\n"):
            m = re.fullmatch(r"dev/audit/rounds/round12/(DX?\d+)/([^/]+)/REPORT\.json", f)
            if not m:
                continue
            rep = json.loads(git(a.repo, "show", f"{ref}:{f}"))
            seats[m.group(1)].add(m.group(2))
            for c in rep.get("coverage") or []:
                s = cov[(m.group(1), c.get("step"))]
                s[0] += c.get("examined") or 0
                s[1] += c.get("universe") or 0
                s[2] += len(c.get("not_reached") or [])
                s[3] += 1
    print("dimension\tjudged\tverified\tweakened\tbug\tremoved\topen_in_group\tin_no_group\tseats\tsteps\tsteps_no_row\tleast\tbelow_1")
    tot = collections.Counter()
    for d in sorted(dims, key=lambda x: (len(x), x)):
        rows = [r for r in reg if r.get("dimension") == d and r.get("verdict") in ("verified", "weakened")]
        bug = sum(r.get("stop_rule_class") == "bug" for r in rows)
        rem = sum("done" in stage.get(r["id"], ()) for r in rows)
        nog = sum(r["id"] not in stage for r in rows)
        opn = len(rows) - rem - nog
        steps = [f"{d}.{m}" for m in (rot[d].get("steps") or [])]
        fig = {st: cov.get((d, st), [0, 0, 0, 0]) for st in steps}
        for (dd, st), v in cov.items():
            if dd == d:
                fig.setdefault(st, v)
        ratio = lambda v: v[0] / v[1] if v[1] else 0.0
        norow = [st for st, v in fig.items() if v[3] == 0]
        least = min((ratio(v) for v in fig.values()), default=0.0)
        below = [f"{st} {v[0]}/{v[1]}" + (f" ({v[3]} rows)" if v[3] > 1 else "") for st, v in fig.items() if v[3] and v[0] < v[1]]
        print("\t".join(map(str, [d, len(rows), sum(r["verdict"] == "verified" for r in rows),
                                  sum(r["verdict"] == "weakened" for r in rows), bug, rem, opn, nog, len(seats[d]), len(fig),
                                  len(norow), f"{least:.3f}", "; ".join(below) or "-"])))
        tot.update(judged=len(rows), bug=bug, removed=rem, open=opn, nogroup=nog, seats=len(seats[d]))
    print(f"REGISTER_ROWS {len(reg)} JUDGED {tot['judged']} BUG {tot['bug']} REMOVED {tot['removed']} OPEN_IN_GROUP {tot['open']} "
          f"IN_NO_GROUP {tot['nogroup']} SEAT_REPORTS {tot['seats']} SEAT_REFS {len(refs)} COVERAGE_ROWS {sum(v[3] for v in cov.values())}")


if __name__ == "__main__":
    main()
