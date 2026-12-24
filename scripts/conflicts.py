"""Count conflicted merges inside each merged pull request, with local git.

Usage: conflicts.py RAW_DIR OUT.jsonl [REPO_DIR]

RAW_DIR holds m9.json and touch.jsonl. Only pull requests that changed
production code are read. Every two-parent commit of a pull request's branch is
replayed with `git merge-tree`; exit status 1 means it conflicted. The replay
runs in a temporary shared clone, so REPO_DIR is never written to. The merge
drivers set in REPO_DIR are passed on to the replay; no config is changed.
"""
import json
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

PROD = "custom_components/"


def git(where, *args, ok=(0,)):
    """Run git in a directory and return the finished process."""
    done = subprocess.run(["git", "-C", where, *args], capture_output=True,
                          text=True, errors="replace")
    if done.returncode not in ok:
        raise RuntimeError(f"git {args[0]} exit {done.returncode}: "
                           f"{done.stderr.strip()[:200]}")
    return done


def measure(job):
    """Build the output row for one pull request."""
    number, merge, clone, drivers = job
    empty = dict.fromkeys(("commits", "main_merges", "conflicted_merges",
                           "conflict_files", "conflict_files_other"))
    try:
        parents = git(clone, "rev-list", "--parents", "-n1", merge).stdout.split()[1:]
        if len(parents) == 1:
            return {"pr": number, **empty, "squash": True}
        if len(parents) != 2:
            raise RuntimeError(f"{len(parents)} parents")
        listing = git(clone, "rev-list", "--parents", f"{merge}^1..{merge}^2")
        commits = [line.split() for line in listing.stdout.splitlines()]
        merges = [c for c in commits if len(c) == 3]
        conflicted, files = 0, set()
        for _, first, second in merges:
            done = git(clone, *drivers, "merge-tree", "--write-tree",
                       "--name-only", first, second, ok=(0, 1))
            if done.returncode:
                conflicted += 1
                for line in done.stdout.split("\n")[1:]:
                    if not line:
                        break
                    files.add(line)
        named = sorted(f for f in files if f.startswith(PROD))
        return {"pr": number, "commits": len(commits), "main_merges": len(merges),
                "conflicted_merges": conflicted, "conflict_files": named,
                "conflict_files_other": len(files) - len(named), "squash": False}
    except Exception as exc:  # recorded in the row
        return {"pr": number, **empty, "squash": None,
                "error": f"{type(exc).__name__}: {exc}"[:250]}


def main():
    raw, out = sys.argv[1], sys.argv[2]
    repo = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else ".")
    with open(os.path.join(raw, "m9.json")) as f:
        merged = {int(p["number"]): p for p in json.load(f)}
    with open(os.path.join(raw, "touch.jsonl")) as f:
        wanted = [t["pr"] for t in map(json.loads, f) if t["touched"] or t["new"]]

    config = git(repo, "config", "--get-regexp", r"^merge\..*\.driver$", ok=(0, 1))
    drivers = []
    for line in config.stdout.splitlines():
        drivers += ["-c", "=".join(line.split(" ", 1))]
    # Keep the drivers from leaving bytecode caches behind.
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

    with tempfile.TemporaryDirectory() as tmp:
        clone = os.path.join(tmp, "clone")
        git(repo, "clone", "--quiet", "--shared", repo, clone)
        jobs = [(n, merged[n]["merge_commit_sha"], clone, drivers) for n in wanted]
        with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool, open(out, "w", buffering=1) as sink:
            for row in pool.imap(measure, jobs, chunksize=4):
                sink.write(json.dumps(row) + "\n")
    print(f"{len(jobs)} rows, {len(drivers) // 2} merge drivers passed on")


if __name__ == "__main__":
    main()
