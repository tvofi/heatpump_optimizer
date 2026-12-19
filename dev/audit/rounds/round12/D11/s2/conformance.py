#!/usr/bin/env python3
"""D11 M3 conformance over every merged pull request of the window (OFFLINE).

Metric (one line each, per merged PR of the window, PR set = API mode of
policy_lint.mjs enumerateMerges over the cached /commits/<sha>/pulls answers):
  O1 verdict     share of non-exempt PRs with an issue comment or PR review whose
                 first line is `Fix review: merge <merged head sha40>` (VERDICT_RE,
                 .claude/workflows/web-fix-wave.js:307) by a login != the PR author.
                 Count key: the verdict line's sha == pulls/<n>.head.sha.
  O2 contract    share of PRs whose FIRST concluded `pr-contract / pr-contract` check
                 run at the merged head (commits/<head>/check-runs?filter=all,
                 earliest started_at) concluded `success`. Key: run conclusion.
  O3 disposition share of PRs with a #3394 comment starting `Merged #<n> <merge sha>`
                 (record_beat.py TEMPLATE). Key: comment prefix + merge sha.
  O1w verdict-any share of non-exempt PRs with `Fix review: merge <head>` in ANY channel:
                 comment/review, refs/heads/verdict/<pr> history, probe/rev-<pr>-* history
                 (cached by conformance_refs.py); O1wc adds a carry: a merge verdict at an
                 earlier head plus the approver App's APPROVED review at the merged head
                 (app_approve.sh:21-27 approves an earlier-head verdict only on a carry), or a
                 range-only carry: the verdicted sha is an ancestor of the head and every
                 branch-only commit between them is a 2-parent merge or a github-actions `ci:`
                 commit (carry.json; an approximation of review_carry.py, which refuses to
                 answer after the merge: "a head that is no branch tip of origin").
  O5 ruleset     share of PRs whose merge met main-protect-checks at merge time: a `gate`
                 check run concluded success at the head before merged_at AND an APPROVED
                 review submitted before merged_at. An unmet one counts as SUBSTITUTED when
                 O1wc holds and a ciproxy/<pr>-<head8> ref's RESULT.md reads `VERDICT: PASS` with head=<merged head> (the
                 "ruleset path": agy_cloud_admin_merge.py:1-9, RULINGS.md:42-43).
  O4 red-checks  share of PRs with an owed red at the head (a check run concluded
                 `failure` whose name is in merge_train.py owed-reds, less
                 `gate` and `pr-contract / pr-contract`, policy_lint.mjs
                 OWN_VERDICT_CHECKS) whose body's `## Red checks` section contains
                 every such name (checkPrBody's substring rule). Key: run name.
Command (from the worktree root):
  python3 dev/audit/rounds/round12/D11/s2/conformance.py [--cache DIR] [--table OUT.md]
     [--perturb verdict:<pr> | contract:<pr> | disposition:<pr> | redans:<pr> | gate:<pr>]
Cache default: <this dir>/cache (written by conformance_fetch.py). No network.
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (machine: shared
sandbox, contention-immune counts): exact counts, tolerance 0.
Perturbations act in memory on one cached record:
  verdict:<pr>      every `Fix review: merge <head>` line of <pr> -> `Fix review: blocked <head> x: y`
  contract:<pr>     the first pr-contract run at <pr>'s head flips success<->failure
  disposition:<pr>  the #3394 `Merged #<pr> ` comment(s) are dropped
  redans:<pr>       the body's `## Red checks` section of <pr> is emptied to `none`
  gate:<pr>         every `gate` run at <pr>'s head reads conclusion `failure`
  (verdict:<pr> also rewrites <pr>'s ref-channel merge lines at the head)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, json, re, sys, time

VERDICT_RE = re.compile(r"^Fix review:\s+(?:(merge)\s+([0-9a-f]{40})|(blocked)\s+([0-9a-f]{40})"
                        r"(?:\s+([a-z][a-z0-9-]*)\s*:\s*(.+)|\s*:\s*(.+)|\s*))$")
LOOSE_RE = re.compile(r"^Fix review:\s*(merge|blocked)")
SUBJECT_RE = re.compile(r"^Merge pull request #(\d+)\b")
CONTRACT = "pr-contract / pr-contract"
OWN_VERDICT = {CONTRACT, "gate"}
# Exemptions a rule states (cite beside each):
EXEMPT_VERDICT_AUTHORS = {
    # .github/workflows/dependabot-automerge.yml:3-17 (tvofi 2026-10-24 quoted):
    # a Dependabot patch/minor bump is approved by tools/pr/dependabot_merge.py
    # with no Fix review verdict.
    "dependabot[bot]": "dependabot-automerge.yml:3-17",
}
# By head ref: the record and absorb automerge paths review by predicate, no reviewer.
EXEMPT_VERDICT_REFS = {
    # .github/workflows/nightly.yml:866-873 (tvofi 2026-10-07): "THE REVIEW IS A
    # PREDICATE": a record PR the automerge guard passes is approved by the approver App.
    "record/autofix": "nightly.yml:866-873",
    # tools/audit/seat/selftest_absorb.py:53-68 (owner ruling 2026-11-29, D2): the
    # table-only PR "merges on its word"; `verify` is the review (fix-review.md, absorb bullet).
    "handoff/selftest-absorb": "selftest_absorb.py:53-68",
}
EXEMPT_REDANS_AUTHORS = {
    # tools/policy/dependabot_contract.mjs:21: a red keeps a Dependabot PR for a
    # seat; no `## Red checks` is owed by a bot body.
    "dependabot[bot]": "dependabot_contract.mjs:21",
}


def load(cache, name, default=None):
    p = os.path.join(cache, name)
    if not os.path.exists(p):
        return default
    with open(p) as f:
        return json.load(f)


def section(body, heading):
    m = re.search(r"^## " + re.escape(heading) + r"[ \t]*\n(.*?)(?=^## |\Z)", body or "", re.S | re.M)
    return m.group(1).strip() if m else None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=os.path.join(here, "cache"))
    ap.add_argument("--table")
    ap.add_argument("--perturb", default="")
    a = ap.parse_args()
    t0 = time.process_time(); import threading; tt0 = time.thread_time()
    C = a.cache
    pk, _, pn = a.perturb.partition(":")
    merges = load(C, "merges.json")
    pulls_by_sha = load(C, "pulls_by_sha.json", {})
    api_failures = load(C, "api_failures.json", [])

    # ---- enumeration: API mode (enumerateMerges), with subject-gap recovery ----
    api_prs, gap, nonpr, sub_prs = [], [], [], set()
    for sha, subj in merges:
        m = SUBJECT_RE.match(subj)
        if m:
            sub_prs.add(int(m.group(1)))
        rows = pulls_by_sha.get(sha)
        if rows is None:
            nonpr.append(sha); continue
        if rows:
            n = rows[0]["number"]  # policy_lint.mjs resolvePrFromCommit: rows[0]
            exact = [r["number"] for r in rows if r.get("merge_commit_sha") == sha]
            if exact and exact[0] != n:
                print(f"NOTE rows[0]=#{n} but #{exact[0]} owns merge {sha[:12]}; using the owner")
                n = exact[0]
            api_prs.append((n, sha))
        elif m:
            pr = load(C, f"pr_{m.group(1)}.json")
            if pr and pr.get("merge_commit_sha") == sha:
                api_prs.append((int(m.group(1)), sha)); gap.append(sha)
            else:
                nonpr.append(sha)
        else:
            nonpr.append(sha)
    api_set = {n for n, _ in api_prs}
    print(f"RESULT window_merges={len(merges)} count")
    print(f"RESULT api_failures={len(api_failures)} count")
    for f in api_failures:
        print("API_FAILURE", f)
    print(f"RESULT enum_api_prs={len(api_set)} count")
    print(f"RESULT enum_subject_gap_recovered={len(gap)} count")
    print(f"RESULT enum_subject_prs={len(sub_prs)} count")
    print(f"RESULT enum_set_api_minus_subject={len(api_set - sub_prs)} count {sorted(api_set - sub_prs)}")
    print(f"RESULT enum_set_subject_minus_api={len(sub_prs - api_set)} count {sorted(sub_prs - api_set)}")

    # ---- #3394 record lines ----
    rec = load(C, "issue_3394_comments.json", [])
    rec_lines = {}
    for c in rec:
        b = (c.get("body") or "")
        m = re.match(r"^Merged #(\d+) ([0-9a-f]{7,40})\b", b)
        if m:
            rec_lines.setdefault(int(m.group(1)), []).append(m.group(2))
    owed = set()
    try:
        with open(os.path.join(C, "owed_reds.txt")) as f:
            owed = {l.strip() for l in f if l.strip()}
    except OSError:
        pass
    owed_eff = owed - OWN_VERDICT

    rows, tallies = [], {k: [0, 0] for k in ("O1", "O1w", "O1wc", "O2", "O3", "O4", "O5", "O5s")}
    for n, msha in sorted(api_prs):
        pr = load(C, f"pr_{n}.json") or {}
        head = (pr.get("head") or {}).get("sha", "")
        author = (pr.get("user") or {}).get("login", "")
        body = pr.get("body") or ""
        comments = load(C, f"comments_{n}.json", []) or []
        reviews = load(C, f"reviews_{n}.json", []) or []
        runs = load(C, f"checks_{head}.json", []) or []
        # O1
        verdicts = []
        for src, items in (("comment", comments), ("review", reviews)):
            for x in items:
                fl = (x.get("body") or "").split("\n", 1)[0].strip()
                if not LOOSE_RE.match(fl):
                    continue
                if pk == "verdict" and int(pn) == n:
                    fl = fl.replace(f"Fix review: merge {head}", f"Fix review: blocked {head} x: y")
                mm = VERDICT_RE.match(fl)
                verdicts.append({"src": src, "login": (x.get("user") or {}).get("login", ""),
                                 "merge": bool(mm and mm.group(1)), "sha": (mm.group(2) or mm.group(4)) if mm else None,
                                 "grammar": bool(mm), "nonce": "bus-nonce:" in (x.get("body") or "")})
        at_head = [v for v in verdicts if v["merge"] and v["sha"] == head and v["login"] != author]
        other = [v for v in verdicts if v["merge"] and v["sha"] != head]
        approved_at_head = any(r.get("state") == "APPROVED" and r.get("commit_id") == head for r in reviews)
        app_approved_at_head = any(r.get("state") == "APPROVED" and r.get("commit_id") == head
                                   and (r.get("user") or {}).get("login") == "hpo-approver[bot]" for r in reviews)
        hr = (pr.get("head") or {}).get("ref", "")
        vrefs = (load(C, "verdict_refs.json", {}) or {}).get(str(n), [])
        ref_merge = []
        for x in vrefs:
            line = x.get("line") or ""
            if pk == "verdict" and int(pn) == n:
                line = line.replace(f"Fix review: merge {head}", f"Fix review: blocked {head} x: y")
            mm = VERDICT_RE.match(line)
            if mm and mm.group(1):
                ref_merge.append((mm.group(2), x["ref"], x["author_name"]))
        any_head = bool(at_head) or any(sha == head for sha, _, _ in ref_merge)
        any_other = bool(other) or any(sha != head for sha, _, _ in ref_merge)
        cj = (load(C, "carry.json", {}) or {}).get(str(n), {})
        mech = any(d["ancestor"] and all(x["parents"] == 2 or (x["author"].startswith("github-actions") and x["subject"].startswith("ci:"))
                                         for x in d["commits"]) for d in cj.values())
        if pk == "verdict" and int(pn) == n:
            mech = False
        carry = (not any_head) and any_other and (app_approved_at_head or mech)
        exempt1 = EXEMPT_VERDICT_AUTHORS.get(author) or EXEMPT_VERDICT_REFS.get(hr)
        if not exempt1:
            for k, v in (("O1w", any_head), ("O1wc", any_head or carry)):
                tallies[k][1] += 1; tallies[k][0] += int(v)
        o1w = "exempt" if exempt1 else ("y" if any_head else "carry" if carry else "n")
        # O5: the ruleset at merge time
        ma = pr.get("merged_at") or ""
        gates = [r for r in runs if r.get("name") == "gate" and r.get("status") == "completed"
                 and (r.get("completed_at") or "") <= ma]
        gate_ok = any(r.get("conclusion") == "success" for r in gates)
        if pk == "gate" and int(pn) == n:
            gate_ok = False
        appr_before = any(r.get("state") == "APPROVED" and (r.get("submitted_at") or "") <= ma for r in reviews)
        cip = [x for x in (load(C, "ciproxy.json", {}) or {}).get(str(n), [])
               if x["ref"].startswith(f"refs/ciproxy/{n}-{head[:8]}")]
        cip_pass = any(x.get("verdict", "").startswith("VERDICT: PASS") and x.get("head") == head for x in cip)
        tallies["O5"][1] += 1
        if gate_ok and appr_before:
            o5 = "y"; tallies["O5"][0] += 1
        else:
            what = ",".join(w for w, bad in (("gate-not-green", not gate_ok), ("no-approval", not appr_before)) if bad)
            subst = (any_head or carry or bool(exempt1)) and (cip_pass or gate_ok)
            tallies["O5s"][1] += 1; tallies["O5s"][0] += int(subst)
            o5 = f"n({what}; substitute={'yes' if subst else 'NO'}: verdict={'y' if (any_head or carry) else 'n'} ciproxy@head={'PASS' if cip_pass else ('seen' if cip else 'none')})"
        if exempt1:
            o1 = "exempt(" + exempt1 + ")"
        else:
            tallies["O1"][1] += 1
            if at_head:
                o1 = "y"; tallies["O1"][0] += 1
            elif other:
                o1 = "n(merge@other:" + ",".join(v["sha"][:7] for v in other) + ")"
            elif verdicts:
                o1 = "n(blocked-only)"
            else:
                o1 = "n(none)"
        # O2
        cr = sorted([r for r in runs if r.get("name") in (CONTRACT, "pr-contract") and r.get("status") == "completed"
                     and r.get("conclusion") not in ("skipped", "cancelled", "neutral", "stale")],
                    key=lambda r: (r.get("started_at") or "", r.get("id", 0)))
        tallies["O2"][1] += 1
        if not cr:
            o2 = "n(no run)"
        else:
            first = cr[0]["conclusion"]
            if pk == "contract" and int(pn) == n:
                first = "failure" if first == "success" else "success"
            if first == "success":
                o2 = "y"; tallies["O2"][0] += 1
            else:
                o2 = f"n(first={first};runs={len(cr)};last={cr[-1]['conclusion']})"
        # O3
        tallies["O3"][1] += 1
        lines = [] if (pk == "disposition" and int(pn) == n) else rec_lines.get(n, [])
        if any(msha.startswith(s) for s in lines):
            o3 = "y"; tallies["O3"][0] += 1
        elif lines:
            o3 = "n(sha mismatch " + ",".join(s[:7] for s in lines) + ")"
        else:
            o3 = "n(no line)"
        # O4
        reds = sorted({r["name"] for r in runs if r.get("conclusion") == "failure"})
        owed_red = [x for x in reds if x in owed_eff or any(o.split(" / ")[-1] == x for o in owed_eff)]
        gate_red = "gate" in reds
        rs = section(body, "Red checks")
        if pk == "redans" and int(pn) == n:
            rs = "none"
        if author in EXEMPT_REDANS_AUTHORS:
            o4 = "exempt(" + EXEMPT_REDANS_AUTHORS[author] + ")"
        elif not owed_red:
            o4 = "n/a" + ("(gate red only)" if gate_red else "")
        else:
            tallies["O4"][1] += 1
            miss = [x for x in owed_red if x not in (rs or "")]
            if not miss:
                o4 = "y"; tallies["O4"][0] += 1
            else:
                o4 = "n(unnamed: " + ", ".join(miss) + ")"
        rows.append((n, head[:7], hr[:28], o1, o1w, o2, o3, o4, o5,
                     "approver@head" if app_approved_at_head else ("approved@head" if approved_at_head else "no-approval@head")))

    for k, name in (("O1", "verdict_merge_at_head"), ("O1w", "verdict_merge_at_head_any_channel"),
                    ("O1wc", "verdict_merge_at_head_any_channel_or_carry"), ("O2", "first_pr_contract_green"),
                    ("O3", "disposition_line_3394"), ("O4", "red_required_answered"),
                    ("O5", "ruleset_met_at_merge"), ("O5s", "ruleset_unmet_with_substitute")):
        y, d = tallies[k]
        print(f"RESULT {name}={y}/{d} fraction {y / d if d else float('nan'):.4f}")
    nogrammar = sum(1 for n, _ in api_prs for x in (load(C, f"comments_{n}.json", []) or [])
                    if LOOSE_RE.match((x.get("body") or "").split("\n", 1)[0].strip())
                    and not VERDICT_RE.match((x.get("body") or "").split("\n", 1)[0].strip()))
    print(f"RESULT verdicts_outside_grammar={nogrammar} count")
    if a.table:
        with open(a.table, "w") as f:
            f.write("| PR | head | head ref | O1 verdict@head (comment/review) | O1w any channel | O2 first pr-contract green | O3 #3394 line | O4 red answered | O5 ruleset met at merge | approval@head |\n")
            f.write("|---|---|---|---|---|---|---|---|---|---|\n")
            for r in rows:
                f.write("| #" + " | ".join(str(x) for x in r) + " |\n")
    pc, tc = time.process_time() - t0, time.thread_time() - tt0
    print(f"RESULT thread_factor={pc / tc if tc > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = 0
    try:
        for l in open("/proc/vmstat"):
            if l.startswith("pswpin"):
                sw = int(l.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
