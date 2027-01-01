#!/usr/bin/env python3
"""Conformance of every merged pull request of the window to the four obligations of D11.M3.

Metrics (one fraction each over the merged pull requests in <dir>):
  verdict_at_head   a `Fix review: merge <40 hex>` first line naming the merged head, by a login that is not the author,
                    and no later `blocked` verdict
  verdict_or_carry  the same, or tools/audit/seat/review_carry.py answers CARRY from the last merge verdict to the head
  first_contract    the earliest completed pr-contract check run at the merged head concluded success
  disposition       a `Merged #<N>` line on the record issue, or a dev/programme/delivery/<N>.md row at the baseline
  red_answered      every head check (aggregates and main-state reporters aside) whose first or last run failed is named under the body's `## Red checks`
Run:  python3 dev/audit/rounds/round13/D11/s2/conformance.py --prs <dir> --record <record.json> [--plant] [--repo DIR]
      (fetch_prs.py fills <dir>; record.json is fetched here on first use)
--plant: in memory, changes one hex digit of every verdict SHA; verdict_at_head must fall to 0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import argparse, collections, glob, json, os, re, subprocess

V = re.compile(r"^Fix review:\s+(merge|blocked)\s+([0-9a-f]{40})")
BAD = {"failure", "timed_out", "action_required", "startup_failure"}


# `gate` only aggregates; the other two report main's state (policy_lint.mjs MAIN_STATE_REPORTERS)
AGGREGATE = {"gate", "tests / nightly-status", "governance / delivery-status"}


def record(path, issues, since):
    if not os.path.exists(path):
        out = []
        for i in issues:
            n = 1
            while True:
                r = subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/issues/{i}/comments"
                                    f"?since={since}&per_page=100&page={n}"], capture_output=True, text=True, check=True)
                d = json.loads(r.stdout)
                out += [{"issue": i, "user": c["user"]["login"], "at": c["created_at"], "body": c["body"]} for c in d]
                if len(d) < 100:
                    break
                n += 1
        json.dump(out, open(path, "w"))
    return json.load(open(path))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prs", required=True); a.add_argument("--record", required=True)
    a.add_argument("--issues", default="3394"); a.add_argument("--since", default="2026-12-21T15:14:23Z")
    a.add_argument("--repo", default="."); a.add_argument("--plant", action="store_true")
    a.add_argument("--samples", type=int, default=0)
    a = a.parse_args()
    rec = record(a.record, a.issues.split(","), a.since)
    rows = set()
    for c in rec:
        rows |= {int(x) for l in c["body"].splitlines() if re.match(r"\W*Merged\b", l) for x in re.findall(r"#(\d+)", l)}
    P = sorted((json.load(open(f)) for f in glob.glob(a.prs + "/*.json")), key=lambda p: p["pr"]["number"])
    ok, miss = collections.Counter(), collections.defaultdict(list)
    approver, carry_out = collections.Counter(), {}
    for p in P:
        n, head, author = p["pr"]["number"], p["pr"]["head"], p["pr"]["author"]
        vs = []
        for c in p["comments"] + p["reviews"]:
            m = V.match(c["body"] or "")
            if m and c["user"] != author and (c["at"] or "") <= p["pr"]["merged_at"]:
                sha = m[2]
                if a.plant:
                    sha = ("1" if sha[0] != "1" else "2") + sha[1:]
                vs.append((c["at"], m[1], sha, c["user"]))
        vs.sort()
        at = bool(vs) and vs[-1][1] == "merge" and vs[-1][2] == head
        carry = at
        if not at and vs and vs[-1][1] == "merge" and not a.plant:
            for s in (vs[-1][2], head):
                subprocess.run(["git", "-C", a.repo, "fetch", "-q", "origin", s], capture_output=True)
            r = subprocess.run(["python3", "tools/audit/seat/review_carry.py", vs[-1][2], head],
                               capture_output=True, text=True, cwd=a.repo)
            carry_out[n] = (r.stdout + r.stderr).strip()[:160]
            carry = "CARRY" in r.stdout and "NO" not in r.stdout.split("CARRY")[0]
        pc = sorted((c for c in p["checks"] if c["name"] in ("pr-contract", "pr-contract / pr-contract")
                     and c["conclusion"] not in (None, "skipped", "cancelled")), key=lambda c: c["at"])
        by = collections.defaultdict(list)
        for c in sorted(p["checks"], key=lambda c: c["at"] or ""):
            if c["conclusion"] not in (None, "skipped", "cancelled", "neutral"):
                by[c["name"]].append(c["conclusion"])
        red = [k for k, v in by.items() if (v[0] in BAD or v[-1] in BAD) and k not in AGGREGATE]
        sec = re.search(r"^## Red checks\s*\n(.*?)(?=^## |\Z)", p["pr"]["body"] or "", re.S | re.M)
        sec = sec[1] if sec else ""
        # a check is answered by its full name or by its last ` / ` segment
        silent = [k for k in red if k not in sec and k.split(" / ")[-1] not in sec]
        res = {"verdict_at_head": at, "verdict_or_carry": carry,
               "first_contract": bool(pc) and pc[0]["conclusion"] == "success",
               "disposition": n in rows or os.path.exists(f"dev/programme/delivery/{n}.md"),
               "red_answered": not silent,
               "gate_green_last": bool(by.get("gate")) and by["gate"][-1] == "success"}
        for k, v in res.items():
            ok[k] += v
            if not v:
                why = {"verdict_at_head": f"{len(vs)} verdicts, last {vs[-1][1:3] if vs else None}",
                       "verdict_or_carry": carry_out.get(n, "no merge verdict"),
                       "first_contract": pc[0]["conclusion"] if pc else "no run at head",
                       "red_answered": silent, "gate_green_last": by.get("gate")}.get(k, "")
                miss[k].append(f"#{n} {p['pr']['title'][:60]!r} {why}")
        approver[tuple(sorted({(r["user"], r["state"]) for r in p["reviews"] if r["state"] == "APPROVED"}))] += 1
    for k in miss:
        print(f"-- {k} missed by {len(miss[k])}")
        for m in miss[k]:
            print("   ", m)
    if a.samples:
        seen = collections.Counter()
        for p in P:
            for r in p["reviews"]:
                key = (r["user"], re.sub(r"[0-9a-f]{7,40}|\d+", "#", (r["body"] or ""))[:160])
                seen[key] += 1
        for k, v in seen.most_common(a.samples):
            print("review-body", v, k)
        for c in rec[: a.samples]:
            print("record-line", c["user"], c["body"][:160].replace("\n", " | "))
    print("approvals", dict(approver))
    print("merged_by", dict(collections.Counter(str(p["detail"]["merged_by"]) for p in P)))
    print("authors", dict(collections.Counter(p["pr"]["author"] for p in P)))
    print(f"RESULT merged_prs={len(P)} count")
    print(f"RESULT record_comments={len(rec)} count")
    for k in ("verdict_at_head", "verdict_or_carry", "first_contract", "disposition", "red_answered", "gate_green_last"):
        print(f"RESULT {k}={ok[k]}/{len(P)} fraction")


if __name__ == "__main__":
    main()
