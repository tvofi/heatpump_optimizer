#!/usr/bin/env python3
"""Merges to main made while the one required check, `gate`, was not green, and whether GitHub evaluated the rule.

Metric: ungated = merged pull requests of the window whose merge commit has the pull-request head as second parent and
        whose newest `gate` check run at that head completed before merged_at did not conclude success (or none did).
        unevaluated = those whose GitHub rule suite for the merge push holds no `required_status_checks` evaluation
        (the ruleset `main-protect-checks` was off at that moment; GitHub reports such a push as `pass`).
Hooks:  the live ruleset 23698884 (`main-protect-checks`) through GitHub's own check runs and rule-suite records.
Run:    python3 dev/audit/rounds/round13/D11/s2/gate_at_merge.py --prs <dir> --suites <cache.json> [--repo DIR] [--perturb]
--perturb: in memory, every head's newest pre-merge gate run reads success -> ungated must fall to 0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact for a fixed window; the records expire at GitHub.
"""
import argparse, collections, concurrent.futures as cf, glob, json, os, subprocess, time

R = "repos/tvofi/heatpump_optimizer"


def api(path):
    for i in range(4):
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
        time.sleep(4 * (i + 1))
    raise RuntimeError(p.stderr[:200])


def suites(cache):
    if not os.path.exists(cache):
        L, n = [], 1
        while True:
            d = api(f"{R}/rulesets/rule-suites?ref=refs/heads/main&time_period=month&per_page=100&page={n}")
            L += d
            if len(d) < 100:
                break
            n += 1
        with cf.ThreadPoolExecutor(6) as ex:
            L = list(ex.map(lambda s: api(f"{R}/rulesets/rule-suites/{s['id']}"), L))
        json.dump(L, open(cache, "w"))
    return {s["after_sha"]: s for s in json.load(open(cache))}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prs", required=True); a.add_argument("--suites", required=True)
    a.add_argument("--repo", default="."); a.add_argument("--perturb", action="store_true")
    a = a.parse_args()
    S = suites(a.suites)
    P = sorted((json.load(open(f)) for f in glob.glob(a.prs + "/*.json")), key=lambda p: p["pr"]["number"])
    t, ungated, n_direct, days = collections.Counter(), [], 0, collections.Counter()
    green_eval = collections.Counter()
    for p in P:
        pr = p["pr"]
        par = subprocess.run(["git", "-C", a.repo, "rev-list", "--parents", "-n1", pr["merge_commit_sha"]],
                             capture_output=True, text=True).stdout.split()[1:]
        if len(par) != 2 or par[1] != pr["head"]:
            t["not a direct merge of the head (batched, squashed or pushed)"] += 1
            continue
        n_direct += 1
        g = sorted((c for c in p["checks"] if c["name"] == "gate" and c["conclusion"] not in ("skipped", "cancelled")
                    and c["done"] and c["done"] <= pr["merged_at"]), key=lambda c: (c["at"], c["id"]))
        state = g[-1]["conclusion"] if g else ("no gate run at the head finished before the merge")
        if a.perturb:
            state = "success"
        s = S.get(pr["merge_commit_sha"])
        ev = [e for e in (s or {}).get("rule_evaluations", []) if e["rule_type"] == "required_status_checks"]
        sv = "no suite" if s is None else ("not evaluated" if not ev else ev[0]["result"])
        res = s["result"] if s else None
        t[f"gate {state} | required_status_checks {sv} | suite {res}"] += 1
        if state == "success":
            green_eval[sv] += 1
            continue
        fails = sorted({c["name"] for c in p["checks"] if c["conclusion"] == "failure" and c["done"] <= pr["merged_at"]})
        ungated.append((pr["number"], state, sv))
        days[pr["merged_at"][:10]] += 1
        print(f"#{pr['number']} {pr['merged_at']} by {p['detail']['merged_by']} gate={state} rule={sv} suite={res} "
              f"red-before-merge={fails[:6]} {pr['title'][:50]!r}")
    print()
    for k, v in t.most_common():
        print(f"{v:4d} {k}")
    print("ungated per day", dict(sorted(days.items())))
    print("rule on green merges", dict(green_eval))
    print(f"RESULT merged_prs={len(P)} count")
    print(f"RESULT direct_merges={n_direct} count")
    print(f"RESULT ungated={len(ungated)} count")
    print(f"RESULT ungated_red={sum(u[1] == 'failure' for u in ungated)} count")
    print(f"RESULT unevaluated={sum(u[2] == 'not evaluated' for u in ungated)} count")


if __name__ == "__main__":
    main()
