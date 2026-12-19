#!/usr/bin/env python3
"""D11 M3 conformance: cache the verdict and cloud-CI refs of the window's PRs.

Purpose: the merge verdict and the cloud-CI receipt also live as git refs on
origin (refs/heads/verdict/<pr> written by bus.sh push-verdict; probe/rev-<pr>-<nonce8>
written by cloud_relay.sh; ciproxy/<pr>-<head8> the cloud CI receipt that
agy_cloud_admin_merge.py and the "ruleset path" merge comments cite). This
reads them (fetch only, into a private bare repo) and writes:
  <cache>/verdict_refs.json  {pr: [{ref, commit, author_name, author_email, line}]}
       line = first line of VERDICT.md / verdict.md at every commit of the ref
  <cache>/ciproxy.json       {pr: [{ref, commit, author_name, subject, verdict, head}]}
       verdict/head = the `VERDICT:` and `head=` lines of the commit's RESULT.md
Command (worktree root):
  python3 dev/audit/rounds/round12/D11/s2/conformance_refs.py --cache <dir> --bare <tmp bare repo>
  <cache>/carry.json  {pr: {verdicted sha: {ancestor, commits:[{c,parents,author,subject}]}}}
       from the worktree's own git history (run from the worktree root)
RESULT lines: refs read, PRs with any verdict ref, PRs with any ciproxy ref.
"""
import argparse, json, os, subprocess


def git(bare, *a):
    return subprocess.run(["git", "-C", bare, *a], capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--bare", required=True)
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.bare):
        subprocess.run(["git", "init", "-q", "--bare", a.bare], check=True)
    if not a.no_fetch:
        url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", a.bare, "fetch", "-q", url, "+refs/heads/verdict/*:refs/verdict/*",
                        "+refs/heads/probe/rev-*:refs/probe/rev-*", "+refs/heads/ciproxy/*:refs/ciproxy/*"], check=True)
    merges = json.load(open(os.path.join(a.cache, "merges.json")))
    pbs = json.load(open(os.path.join(a.cache, "pulls_by_sha.json")))
    prs = sorted({rows[0]["number"] for rows in pbs.values() if rows})
    refs = git(a.bare, "for-each-ref", "--format=%(refname)").split()
    vref, cref, nread = {}, {}, 0
    for n in prs:
        mine = [r for r in refs if r == f"refs/verdict/{n}" or r.startswith(f"refs/probe/rev-{n}-")]
        out = []
        for r in mine:
            nread += 1
            for line in git(a.bare, "log", "--format=%H%x09%an%x09%ae", r).splitlines():
                c, an, ae = line.split("\t")
                first = ""
                for fn in ("VERDICT.md", "verdict.md"):
                    t = git(a.bare, "show", f"{c}:{fn}")
                    if t:
                        first = t.split("\n", 1)[0].strip(); break
                out.append({"ref": r, "commit": c, "author_name": an, "author_email": ae, "line": first})
        vref[str(n)] = out
        cs = []
        for r in [r for r in refs if r.startswith(f"refs/ciproxy/{n}-")]:
            nread += 1
            line = git(a.bare, "log", "-1", "--format=%H%x09%an%x09%s", r).strip()
            c, an, s = line.split("\t", 2)
            res = git(a.bare, "show", f"{c}:RESULT.md")
            vl = [l.strip() for l in res.splitlines() if l.strip().startswith("VERDICT:")]
            hl = [l.strip()[5:] for l in res.splitlines() if l.strip().startswith("head=")]
            cs.append({"ref": r, "commit": c, "author_name": an, "subject": s,
                       "verdict": vl[0] if vl else "", "head": hl[0] if hl else ""})
        cref[str(n)] = cs
    # CARRY RANGES (local git, the worktree's history): for every merge-verdicted
    # sha of a PR, whether it is an ancestor of the merged head and the branch-only
    # commits between them (rev-list <v>..<head> --not <merge>^1), each with its
    # parent count, author and subject. review_carry.py cannot be asked after the
    # merge: it refuses "a head that is no branch tip of origin".
    import re as _re
    vre = _re.compile(r"^Fix review:\s+merge\s+([0-9a-f]{40})")
    carry = {}
    for sha, subj in merges:
        rows = pbs.get(sha) or []
        if not rows:
            continue
        n = rows[0]["number"]
        pr = json.load(open(os.path.join(a.cache, f"pr_{n}.json")))
        head = pr["head"]["sha"]
        cands = set()
        for fn in (f"comments_{n}.json", f"reviews_{n}.json"):
            for x in json.load(open(os.path.join(a.cache, fn))):
                m = vre.match((x.get("body") or "").split("\n", 1)[0].strip())
                if m:
                    cands.add(m.group(1))
        for x in vref.get(str(n), []):
            m = vre.match(x.get("line") or "")
            if m:
                cands.add(m.group(1))
        out = {}
        for v in sorted(cands - {head}):
            anc = subprocess.run(["git", "merge-base", "--is-ancestor", v, head]).returncode == 0
            commits = []
            if anc:
                for l in subprocess.run(["git", "log", "--format=%H%x09%P%x09%an%x09%s", f"{v}..{head}", "--not", f"{sha}^1"],
                                        capture_output=True, text=True).stdout.splitlines():
                    c, par, an, su = l.split("\t", 3)
                    commits.append({"c": c, "parents": len(par.split()), "author": an, "subject": su})
            out[v] = {"ancestor": anc, "commits": commits}
        carry[str(n)] = out
    json.dump(carry, open(os.path.join(a.cache, "carry.json"), "w"))
    json.dump(vref, open(os.path.join(a.cache, "verdict_refs.json"), "w"))
    json.dump(cref, open(os.path.join(a.cache, "ciproxy.json"), "w"))
    print(f"RESULT refs_read={nread} count")
    print(f"RESULT prs_with_verdict_ref={sum(1 for v in vref.values() if v)} count")
    print(f"RESULT prs_with_ciproxy_ref={sum(1 for v in cref.values() if v)} count")


if __name__ == "__main__":
    main()
