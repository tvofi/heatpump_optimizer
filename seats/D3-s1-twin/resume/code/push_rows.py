#!/usr/bin/env python3
"""Copy the D3 twin rows off the rented box and commit each part's on its results ref.

usage: push_rows.py            rows only
       push_rows.py DIR s2     also every file under DIR as seats/D3-s2-twin/<relpath>
Git plumbing only: no checkout's files or branch change.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOX = HERE / "box"
REPO = "@CLONE@"
ID = dict(GIT_AUTHOR_NAME="hpo-fixer", GIT_COMMITTER_NAME="hpo-fixer",
          GIT_AUTHOR_EMAIL="@MAIL@",
          GIT_COMMITTER_EMAIL="@MAIL@")
PATHS = re.compile(r"(/private)?/tmp/d3/(w|tmp)\d+/?|@BOX@/[\w./-]*?/(?=tests|custom|dev|tools)|@BOX@/[^\s\"']*|/home/runner/[^\s\"']*")


def git(*a, env=None, data=None):
    r = subprocess.run(["git", "-C", REPO, *a], env={**os.environ, **(env or {})}, input=data,
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {a[0]}: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def pull():
    BOX.mkdir(exist_ok=True)
    subprocess.run(["scp", "-q", "@FIRSTHOST@:@ROOT@/work/*.json*", str(BOX)], check=True)


def lines(name):
    p = BOX / name
    out = []
    if p.exists():
        for l in open(p):
            try:
                out.append(json.loads(l))
            except ValueError:
                pass
    return out


def push(part, files):
    ref = f"refs/heads/handoff-wip/finder-r13-D3-{part}-twin"
    tip = git("ls-remote", "origin", ref).split("\t")[0]
    if tip:
        git("fetch", "-q", "--no-tags", "origin", ref)
    with tempfile.TemporaryDirectory() as d:
        env = {"GIT_INDEX_FILE": f"{d}/index"}
        if tip:
            git("read-tree", tip, env=env)
        for path, text in files.items():
            blob = git("hash-object", "-w", "--stdin", data=PATHS.sub("", text))
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
        tree = git("write-tree", env=env)
    if tip and git("rev-parse", tip + "^{tree}") == tree:
        return "unchanged"
    parent = ["-p", tip] if tip else []
    c = git("commit-tree", tree, *parent, "-m", f"round 13 D3-{part}-twin: rows and results", env=ID)
    git("push", "-q", "origin", f"{c}:{ref}")
    return c[:10]


def main():
    pull()
    sites = {s["id"]: s for s in json.loads((BOX / "sites.json").read_text())}
    early = {e["site"]: e for e in json.loads((BOX / "early.json").read_text())}
    rows = lines("rows.jsonl")
    extra = sys.argv[1:]
    for n in range(1, 5):
        part = f"s{n}"
        mine = lambda i: sites[i]["seat"] == n
        files = {}
        for name in ("rows", "verify", "check"):
            l = [r for r in lines(name + ".jsonl") if mine(r["site"])]
            if l:
                files[f"seats/D3-{part}-twin/{name}.jsonl"] = "".join(json.dumps(r) + "\n" for r in l)
        l = [e for i, e in early.items() if mine(i)]
        if l:
            files[f"seats/D3-{part}-twin/earlier_rows.jsonl"] = "".join(json.dumps(r) + "\n" for r in l)
        if extra and extra[1] == part:
            for f in Path(extra[0]).rglob("*"):
                if f.is_file():
                    files[f"seats/D3-{part}-twin/{f.relative_to(extra[0])}"] = f.read_text()
        if files:
            print(part, len(rows), push(part, files))


if __name__ == "__main__":
    main()
