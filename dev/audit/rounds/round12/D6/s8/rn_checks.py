#!/usr/bin/env python3
"""Check RELEASE_NOTES.md against local git history and the tree at each release's own tag.

Metric: per release section, the stated merge count minus the count of merged pull requests on the first-parent range
prev-tag..tag, pull requests named in the section but merged outside that range, and merged ones the section omits;
per backticked token, whether it occurs in the tree at that tag.
Run from the export root (REPO is a full clone; local objects only, no GitHub):
  REPO=<clone> python3 dev/audit/rounds/round12/D6/s8/rn_checks.py [--counts] [--notes FILE]   (--counts skips the token search)
Hooks RELEASE_NOTES.md and the tag objects; baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
Perturbation: change a stated count, or a #number, in a --notes copy: the matching RESULT rises by one.
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
REPO = os.environ.get("REPO", ".")
NOTES = sys.argv[sys.argv.index("--notes") + 1] if "--notes" in sys.argv else "RELEASE_NOTES.md"

def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)

def sections(text):
    out, cur = [], None
    for i, l in enumerate(text.splitlines(), 1):
        m = re.match(r"## (v[\d.]+)\s*$", l)
        if m: cur = (m[1], i, []); out.append(cur)
        elif cur: cur[2].append((i, l))
    return out

def prs(prev, tag):
    """PR number -> subject, for every pull request merged on the first-parent range."""
    o = {}
    for l in git("log", "--first-parent", "--format=%s", f"{prev}..{tag}").stdout.splitlines():
        m = re.match(r"Merge pull request #(\d+)", l) or re.search(r"\(#(\d+)\)\s*$", l)
        if m: o[int(m[1])] = l
    return o

def survey():
    with ThreadPoolExecutor(3) as ex:
        return list(ex.map(one, sections(open(NOTES, encoding="utf-8").read())))

def one(section):
        tag, line, body = section
        txt = "\n".join(l for _, l in body)
        m = re.search(r"(\d+) merges? since (v[\d.]+)", txt)
        r = {"tag": tag, "line": line, "stated": int(m[1]) if m else None, "prev": m[2].rstrip(".") if m else None}
        if git("rev-parse", "-q", "--verify", tag + "^{commit}").returncode: r["error"] = "tag absent"; return r
        prevtag = git("describe", "--tags", "--abbrev=0", tag + "^").stdout.strip()
        r["prevtag"] = prevtag
        got = prs(r["prev"] or prevtag, tag)
        c = re.search(r"`(git log [^`]+)`", txt)
        if c:
            cmd = c[1].replace("..HEAD", f"..{tag}^")
            r["own"] = int(subprocess.run(["bash", "-c", cmd.replace("git log", f"git -C '{REPO}' log", 1)], capture_output=True, text=True).stdout or -1)
        r["merged"] = len(got)
        bul = {int(x) for l in txt.splitlines() if re.match(r"(- |### )", l) for x in re.findall(r"#(\d{4,})", re.split(r"[A-Za-z(]", l.split("- ", 1)[-1] if l.startswith("- ") else l[4:], maxsplit=1)[0])}
        r["foreign"] = sorted(bul - set(got)); r["omitted"] = sorted(n for n in got if str(n) not in txt)
        toks = {t for t in re.findall(r"`([^`\n]+)`", txt) if re.fullmatch(r"[A-Za-z_][\w./-]{3,}", t)}
        args = [x for t in sorted(toks) for x in ("-e", t.rstrip("/"))]
        hay = git("grep", "-hF", *args, tag, "--", ".", ":!RELEASE_NOTES.md", ":!dev/audit/rounds").stdout if toks and "--counts" not in sys.argv else ""
        miss = [t for t in sorted(toks) if t.rstrip("/") not in hay and not git("ls-tree", "-r", "--name-only", tag, t).stdout
                and git("rev-parse", "-q", "--verify", t + "^{object}").returncode]
        r["tokens"], r["absent"] = len(toks), [] if "--counts" in sys.argv else miss
        return r

if __name__ == "__main__":
    rows = survey(); bad = 0
    for r in rows: print(r)
    print(f"RESULT releases={len(rows)} count")
    print(f"RESULT wrong_count={sum(1 for r in rows if 'merged' in r and r['stated'] is not None and r['stated'] not in (r['merged'], r.get('own')))} count")
    print(f"RESULT foreign_pr={sum(len(r.get('foreign', [])) for r in rows)} count")
    print(f"RESULT omitted_pr={sum(len(r.get('omitted', [])) for r in rows)} count")
    print(f"RESULT absent_token={sum(len(r.get('absent', [])) for r in rows)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
