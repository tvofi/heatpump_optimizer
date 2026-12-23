#!/usr/bin/env python3
"""#4645 companion: whose approval, and whose CODEOWNERS, the admin merge driver accepts.

Two parts, both offline, over the `agy_cloud_admin_merge.py` of --tree:

1. `check_reviews` over a generated corpus of single reviews: every combination of
   login, id, type, author_association, state and commit, with `gh` and `git` stubbed.
   Only the pinned owner (tvofi, 70032254, User) and the approver App
   (hpo-approver[bot], 330097732, Bot), APPROVED at the head, may be admitted.
2. `run_admin_merge` to a dry run against a REAL clone whose origin/main is one commit
   stale: the missing commit puts the changed path under the owner. An approval by the
   App alone must be refused. The control is the same clone with a current origin/main.

Metrics:
  RESULT corpus=<n>
  RESULT admitted_uncounted=<n>    admitted, though GitHub counts no such approval; owed 0
  RESULT refused_counted=<n>       the null control: a pinned approval at the head refused; owed 0
  RESULT stale_main=<ADMITTED|REFUSED>     owed REFUSED
  RESULT current_main=<ADMITTED|REFUSED>   owed REFUSED at every tree
  RESULT unowned_path=<ADMITTED|REFUSED>   the null control; owed ADMITTED at every tree

Command:
  python3 -I dev/audit/harnesses/r12_4645_review_domain.py [--tree <checkout>]
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


HEAD = "a" * 40
OWNER = ("tvofi", 70032254, "User")
APP = ("hpo-approver[bot]", 330097732, "Bot")
LOGINS = (OWNER[0], APP[0], "outsider", "TVOFI", "hpo-approver", "hpo-author[bot]", None)
IDS = (OWNER[1], APP[1], 2, str(OWNER[1]), None)
TYPES = ("User", "Bot", "Organization", None)
ASSOCIATIONS = ("OWNER", "NONE", "CONTRIBUTOR", "FIRST_TIME_CONTRIBUTOR", None)
STATES = ("APPROVED", "COMMENTED", "DISMISSED", "CHANGES_REQUESTED", "PENDING")
COMMITS = (HEAD, "e" * 40, None)


def review(login, uid, typ, assoc="NONE", state="APPROVED", commit=HEAD):
    return {"user": {"login": login, "id": uid, "type": typ}, "author_association": assoc,
            "state": state, "commit_id": commit}


def corpus(mod, tree):
    uncounted = refused = n = 0
    for login, uid, typ, assoc, state, commit in itertools.product(LOGINS, IDS, TYPES, ASSOCIATIONS, STATES, COMMITS):
        n += 1
        reviews = json.dumps([review(login, uid, typ, assoc, state, commit)])

        def run(argv, cwd=None, stdin=None, reviews=reviews):
            cmd = " ".join(argv)
            if "/reviews" in cmd:
                return 0, reviews, ""
            if "/files" in cmd:
                return 0, json.dumps([{"filename": "docs/x.md"}]), ""
            return 0, "/CLAUDE.md @tvofi\n", ""

        try:
            mod.check_reviews("o/r", 1, HEAD, tree, run_fn=run)
            admitted = True
        except SystemExit:
            admitted = False
        counted = (login, uid, typ) in (OWNER, APP) and state == "APPROVED" and commit == HEAD
        uncounted += admitted and not counted
        refused += counted and not admitted
    print(f"RESULT corpus={n}")
    print(f"RESULT admitted_uncounted={uncounted}")
    print(f"RESULT refused_counted={refused}")


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "init.defaultBranch=main", *args], cwd=cwd, check=True, capture_output=True)


def stale(mod, tree, path, current):
    """run_admin_merge's dry run of a PR changing `path`, over a clone of a main that moved after it."""
    with tempfile.TemporaryDirectory() as td:
        up, clone = Path(td) / "up", Path(td) / "clone"
        (up / ".github").mkdir(parents=True)
        (up / "tools" / "pr").mkdir(parents=True)
        (up / "tools" / "pr" / "app_approve.sh").write_text((tree / "tools" / "pr" / "app_approve.sh").read_text())
        (up / ".github" / "CODEOWNERS").write_text("/CLAUDE.md @tvofi\n")
        git(up, "init", "-q")
        git(up, "add", "-A")
        git(up, "commit", "-qm", "main")
        git(up, "branch", "-M", "main")
        git(td, "clone", "-q", str(up), str(clone))
        (up / ".github" / "CODEOWNERS").write_text("/CLAUDE.md @tvofi\n/docs/owned.md @tvofi\n")
        git(up, "commit", "-qam", "main puts docs/owned.md under the owner")
        if current:
            git(clone, "fetch", "-q", "origin")
        ready = {"schema": 1, "exit_code": 0, "answer": "ready", "ci_source": "ciproxy"}
        comment = {"id": 1, "created_at": "2026-12-01T00:00:00Z", "body": f"Fix review: merge {HEAD}",
                   "user": dict(zip(("login", "id", "type"), APP))}

        def run(argv, cwd=None, stdin=None):
            cmd = " ".join(argv)
            if "verdict/1" in cmd:
                return 0, f"{'b' * 40}\trefs/heads/verdict/1\n", ""
            if ":VERDICT.md" in cmd:
                return 0, f"Fix review: merge {HEAD}\n", ""
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps({"state": "OPEN", "headRefOid": HEAD, "title": "t"}), ""
            if "/comments" in cmd:
                return 0, json.dumps([comment]), ""
            if "/reviews" in cmd:
                return 0, json.dumps([review(*APP)]), ""
            if "/files" in cmd:
                return 0, json.dumps([{"filename": path}]), ""
            if "/rulesets/" in cmd:
                return 0, json.dumps({"enforcement": "active"}), ""
            if "merge_train.py" in cmd:
                return 0, json.dumps(ready), ""
            if "preflight.sh" in cmd:
                return 0, "clean", ""
            if argv[0] == "git":
                p = subprocess.run(argv, capture_output=True, text=True)
                return p.returncode, p.stdout, p.stderr
            raise RuntimeError(f"unexpected {argv}")

        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mod.run_admin_merge("o/r", 1, HEAD, 1, [], clone, Path(td), dry_run=True, run_fn=run)
            return "ADMITTED"
        except SystemExit as exc:
            if "code-owned" not in str(exc):
                raise RuntimeError(f"refused for another reason: {exc}") from exc
            return "REFUSED"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=repo_root(__file__))
    tree = ap.parse_args().tree.resolve()
    spec = importlib.util.spec_from_file_location("agy_4645", tree / "tools" / "audit" / "seat" / "agy_cloud_admin_merge.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    corpus(mod, tree)
    print(f"RESULT stale_main={stale(mod, tree, 'docs/owned.md', False)}")
    print(f"RESULT current_main={stale(mod, tree, 'docs/owned.md', True)}")
    print(f"RESULT unowned_path={stale(mod, tree, 'docs/free.md', False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
