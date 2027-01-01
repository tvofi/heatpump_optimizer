#!/usr/bin/env python3
"""Merged pull requests outside the exempt classes that no reviewer's `merge` verdict reaches.

Exempt (dev/governance/decisions/0011): dependabot, selftest-absorb, ha-typing-bump and record/autofix pull requests.
Metrics: no_verdict = non-exempt merges with no `Fix review: merge <40 hex>` line anywhere in a comment or review of the
        pull request before the merge by a login other than its author, and no origin ref verdict/<pr>.
        ref_blocked = of those, the ones whose newest review ref (probe/rev-<pr>-*, probe/pre-<pr>-*, archived or not)
        committed before the merge opens its verdict with `Fix review: blocked`; ref_merge = opens with `merge`.
        last_blocked = non-exempt merges whose newest first-line verdict before the merge is `blocked`.
        no_approval = merges (any class) with no APPROVED review before the merge.
Run:    python3 dev/audit/rounds/round13/D11/s2/unreviewed.py --prs <dir> --repo <full clone> [--perturb]
--perturb: in memory, one hex digit is dropped from every verdict SHA -> no_verdict rises to every merge without a ref.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact for the fixed window.
"""
import argparse, collections, glob, json, os, re, subprocess

ANY = re.compile(r"Fix review:\W{0,4}merge\W{1,4}[0-9a-f]{40}\b", re.I)
LINE = re.compile(r"^\W*Fix review:\W*(merge|blocked)\b", re.I)


def exempt(p):
    r, t = p["pr"]["head_ref"], p["pr"]["title"]
    return (p["pr"]["author"] == "dependabot[bot]" or "selftest-absorb" in r or "ha-typing" in r
            or r.startswith(("record/", "records/")) or t.startswith("record:"))


def ref_verdict(git, refs, n, before):
    """(committed, sha12, first verdict line) of the newest review ref of pull request n committed before `before`."""
    out = []
    for sha, r in refs:
        if not re.search(rf"probe/(?:rev|pre)-{n}-", r):
            continue
        git("fetch", "-q", "--no-tags", "--depth=1", "origin", r)
        at = git("log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%dT%H:%M:%SZ", sha).stdout.strip()
        text = git("log", "-1", "--format=%B", sha).stdout
        for f in ("VERDICT.md", "verdict.md", "RESULT.md"):
            text += "\n" + git("show", f"{sha}:{f}").stdout
        m = re.search(r"^\W*Fix review:\W*(merge|blocked)\b.*", text, re.I | re.M)
        if m and at <= before:
            out.append((at, r, m[0][:260], m[1].lower()))
    return max(out) if out else None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prs", required=True); a.add_argument("--repo", required=True)
    a.add_argument("--perturb", action="store_true")
    a = a.parse_args()
    P = sorted((json.load(open(f)) for f in glob.glob(a.prs + "/*.json")), key=lambda p: p["pr"]["number"])
    refs = subprocess.run(["git", "-C", a.repo, "ls-remote", "origin"], capture_output=True, text=True, check=True).stdout
    pairs = [l.split() for l in refs.splitlines()]
    git = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True, errors="replace",
                                    env={**os.environ, "TZ": "UTC"})
    refk = collections.Counter()
    vref = {int(x) for x in re.findall(r"/verdict/(\d+)(?:\b|-)", refs)}
    n_ex, none, blocked, noapp, stale = 0, [], [], [], 0
    for p in P:
        pr = p["pr"]
        app = [r for r in p["reviews"] if r["state"] == "APPROVED" and r["at"] <= pr["merged_at"]]
        if not app:
            noapp.append(pr["number"])
        elif not any(r["sha"] == pr["head"] for r in app):
            stale += 1
        if exempt(p):
            n_ex += 1
            continue
        c = sorted((c for c in p["comments"] + p["reviews"] if c["user"] != pr["author"]
                    and (c["at"] or "") <= pr["merged_at"]), key=lambda c: c["at"] or "")
        bodies = [re.sub(r"[0-9a-f]([0-9a-f]{39})\b", r"\1", c["body"] or "") if a.perturb else (c["body"] or "") for c in c]
        fl = [m[1].lower() for b in bodies for m in [LINE.match(b)] if m]
        if not any(ANY.search(b) for b in bodies) and pr["number"] not in vref:
            none.append(pr["number"])
            print(f"NO-VERDICT #{pr['number']} +{p['detail']['additions']}-{p['detail']['deletions']} "
                  f"{p['detail']['changed_files']}f merged_by={p['detail']['merged_by']} approvals="
                  f"{sorted({r['user'] for r in app})} {pr['title'][:70]!r}")
            v = ref_verdict(git, pairs, pr["number"], pr["merged_at"])
            refk[v[3] if v else "none"] += 1
            print(f"    merged {pr['merged_at']}; newest review ref before it: {v[:3] if v else None}")
        if fl and fl[-1] == "blocked":
            blocked.append(pr["number"])
    print("LAST-BLOCKED", blocked)
    print("NO-APPROVAL", noapp)
    print(f"RESULT merged_prs={len(P)} count")
    print(f"RESULT exempt={n_ex} count")
    print(f"RESULT no_verdict={len(none)} count")
    for k in ("blocked", "merge", "none"):
        print(f"RESULT ref_{k}={refk[k]} count")
    print(f"RESULT last_blocked={len(blocked)} count")
    print(f"RESULT no_approval={len(noapp)} count")
    print(f"RESULT approval_not_at_head={stale} count")


if __name__ == "__main__":
    main()
