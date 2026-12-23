#!/usr/bin/env python3
"""Collect the D13-s2 window from the API into window.json, the fixture block_classes.mjs and friction_keys.mjs read.

Metric: none; the population. One record per merged pull request whose merge commit is first-parent in SINCE..BASE,
  resolved from /commits/<sha>/pulls (the entry whose merge_commit_sha is the commit, else the first merged one). A
  first-parent commit with no such pull request is listed under `no_pull`, a failed read under `api_failures`.
Kept per pull request: title, author; every issue comment and review whose trimmed first line opens `Fix review:`
  (endpoint, time, author, first line, position in its list); the list lengths; the body's `## Friction` section.
  A verdict's reason and an entry's evidence are cut to `-`, since no count here reads them.
  Session links, e-mail addresses and absolute host paths are replaced by a placeholder; nothing else is edited.
Run (repository root, `gh` authenticated): python3 dev/audit/rounds/round12/D13/s2/collect.py
  [SINCE=v10.0.0] [BASE=3b7bae2f984dbdc4b29666e326816db30af4c2ce] ; about 4 reads per merge, 2782 over this window, 12 at a time
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SINCE = os.environ.get("SINCE", "v10.0.0")
BASE = os.environ.get("BASE", "3b7bae2f984dbdc4b29666e326816db30af4c2ce")
REPO = "tvofi/heatpump_optimizer"
OUT = Path(os.environ.get("OUT", Path(__file__).with_name("window.json")))
calls = [0]


def api(path):
    for i in range(5):
        calls[0] += 1
        r = subprocess.run(["gh", "api", f"repos/{REPO}{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        time.sleep(1 + 2 * i)
    raise RuntimeError(f"{path}: {r.stderr.strip()[:120]}")


def pages(path):
    out, n = [], 1
    while True:
        got = api(f"{path}?per_page=100&page={n}")
        out += got
        if len(got) < 100:
            return out
        n += 1


def scrub(t):
    t = re.sub(r"https://claude\.ai/\S+", "<link>", t)
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<address>", t)
    return re.sub(r"(?<![\w.])/(?:Users|home|private|root|tmp|var)/[^\s`)]*", "<path>", t)


def verdict_line(t):
    """The line's grammar without its prose: the text after a class word's colon, or after a bare colon, is `-`."""
    return re.sub(r"^(fix review:\s*blocked\s+[0-9a-f]{40}(?:\s+[a-z][a-z0-9-]*)?\s*:\s*).+$", r"\1-", t, flags=re.I)


def entry_heads(t):
    """`<id>: <event>: <evidence>` with the evidence replaced by `-`; its wrapped continuation lines are dropped."""
    out, cut = [], False
    for line in t.split("\n"):
        m = re.match(r"^(\s*[-*]?\s*`?[A-Za-z.][A-Za-z0-9_.#/-]*`?\s*:\s*`?[a-z-]+`?\s*:\s*)\S.*$", line)
        opens = re.match(r"^\s*(?:[-*]\s|`?[A-Za-z.][A-Za-z0-9_.#/-]*`?\s*:)", line)
        if m:
            out.append(m[1] + "-")
        elif opens or not cut:
            out.append(line)
        cut = bool(m) or (cut and not opens)
    return "\n".join(out)


def friction(body):
    """policy_lint.mjs `sections`: a `## ` heading outside a code fence opens a section."""
    cur, fence, got = None, False, []
    for line in (body or "").split("\n"):
        if re.match(r"^\s*```", line):
            fence = not fence
        m = None if fence else re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m[1]
            if cur == "Friction":
                got = []
            continue
        if cur == "Friction":
            got.append(line)
    return "\n".join(got).strip() if re.search(r"(?m)^##\s+Friction\s*$", body or "") else None


def one(c):
    sha, subject = c
    try:
        ps = [p for p in api(f"/commits/{sha}/pulls") if p.get("merged_at")]
        p = next((p for p in ps if p["merge_commit_sha"] == sha), ps[0] if ps else None)
        if p is None:
            return ("no_pull", {"sha": sha, "subject": scrub(subject)})
        n = p["number"]
        pr = api(f"/pulls/{n}")
        rows, counts = [], {}
        for origin, path, at in (("issue comment", f"/issues/{n}/comments", "created_at"), ("review", f"/pulls/{n}/reviews", "submitted_at")):
            got = pages(path)
            counts[origin] = len(got)
            for i, x in enumerate(got):
                first = str(x.get("body") or "").strip().split("\n")[0]
                if re.match(r"fix review:", first, re.I):
                    rows.append({"origin": origin, "at": x[at], "by": (x.get("user") or {}).get("login"), "index": i, "first": scrub(verdict_line(first))})
        rows.sort(key=lambda r: r["at"])
        f = friction(pr["body"])
        return ("prs", {"pr": n, "sha": sha, "title": scrub(pr["title"]), "author": pr["user"]["login"], "merged_at": pr["merged_at"],
                        "listed": counts, "verdicts": rows, "friction": None if f is None else scrub(entry_heads(f))})
    except Exception as e:  # every failure is counted and printed, never dropped
        return ("api_failures", {"sha": sha, "why": str(e)})


def main():
    log = subprocess.run(["git", "log", "--first-parent", "--reverse", "--format=%H%x09%s", f"{SINCE}..{BASE}"], capture_output=True, text=True, check=True).stdout
    commits = [tuple(l.split("\t", 1)) for l in log.splitlines()]
    out = {"since": SINCE, "base": BASE, "first_parent_commits": len(commits), "prs": [], "no_pull": [], "api_failures": []}
    with ThreadPoolExecutor(12) as ex:
        seen = set()
        for kind, row in ex.map(one, commits):
            if kind == "prs":
                if row["pr"] in seen:
                    continue
                seen.add(row["pr"])
            out[kind].append(row)
    OUT.write_text(json.dumps(out, indent=0, ensure_ascii=False) + "\n")
    print(f"RESULT first_parent_commits={len(commits)} count")
    print(f"RESULT merges={len(out['prs'])} count")
    print(f"RESULT no_pull={len(out['no_pull'])} count")
    print(f"RESULT api_failures={len(out['api_failures'])} count")
    print(f"RESULT api_calls={calls[0]} count")


main()
