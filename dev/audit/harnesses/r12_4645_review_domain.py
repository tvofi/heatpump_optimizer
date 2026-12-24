#!/usr/bin/env python3
"""#4645 companion: whose approval, and whose CODEOWNERS, the admin merge driver accepts.

Three parts, all offline, over the `agy_cloud_admin_merge.py` of --tree:

1. `check_reviews` over a generated corpus of single reviews: every combination of
   login, id, type, author_association, state and commit, with `gh` and `git` stubbed.
   Only the pinned owner (tvofi, 70032254, User) and the approver App
   (hpo-approver[bot], 330097732, Bot), APPROVED at the head, may be admitted.
2. `run_admin_merge` to a dry run against a REAL clone whose origin/main is one commit
   stale: the missing commit puts the changed path under the owner. An approval by the
   App alone must be refused. The control is the same clone with a current origin/main.
3. `check_reviews` over a second generated corpus, of what an owner-account approval SAYS
   (decision 0013): every combination of review text, state of the cited mandate at the merge,
   its scope, the changed path, and the owner's own earlier review. The answer owed is written
   from the case's own construction, never asked of `budget_raise_gate.approval`.

Metrics:
  RESULT corpus=<n>
  RESULT admitted_uncounted=<n>    admitted, though GitHub counts no such approval; owed 0
  RESULT refused_counted=<n>       the null control: a pinned approval at the head refused; owed 0
  RESULT mandate_corpus=<n>
  RESULT mandate_admitted_unowed=<n>   admitted, though decision 0013 refuses it; owed 0
  RESULT mandate_refused_owed=<n>      the null control: owed admission refused; owed 0
  RESULT stale_main=<ADMITTED|REFUSED>     owed REFUSED
  RESULT current_main=<ADMITTED|REFUSED>   owed REFUSED at every tree
  RESULT unowned_path=<ADMITTED|REFUSED>   the null control; owed ADMITTED at every tree

Command:
  python3 -I dev/audit/harnesses/r12_4645_review_domain.py [--tree <checkout>]
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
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


sys.path.insert(0, str(repo_root(__file__) / "tests"))
from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_init  # noqa: E402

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


CID = 9000001
TEXTS = {  # review body -> (an agent declares itself, ids cited)
    "ok": (False, 0), "": (False, 0), None: (False, 0),
    f"Approved by a seat under mandate {CID}.": (True, 1),
    f"APPROVED BY A SEAT UNDER MANDATE {CID}": (True, 1),
    f"Agent approval (the orchestrator).\n\nMandate comment: #{CID}\n": (True, 1),
    f"By a seat: https://github.com/o/r/issues/3394#issuecomment-{CID}": (True, 1),
    "Approved by a seat.": (True, 0),
    "On behalf of the owner.": (True, 0),
    f"Approved by a seat under mandate {CID} and mandate {CID + 1}.": (True, 2),
}
GRANTS = ("live", "expired_since_review", "expired", "revoked", "agent_posted", "edited", "impostor",
          "other_issue", "not_yet", "absent")
SCOPES = ("all", "code-owned", "budget-raise")
PATHS = {"CLAUDE.md": "policy", "tools/policy/budget_raise_gate.py": "code-owned", "docs/x.md": "free"}
EARLIER = (None, "APPROVED", "CHANGES_REQUESTED")


def mandate_corpus(mod, tree):
    now = datetime.datetime.now(datetime.timezone.utc)

    def at(minutes):
        return (now + datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def grant(kind, scope):
        since, until = (60 if kind == "not_yet" else -600), {"expired": -300, "expired_since_review": -5}.get(kind, 600)
        user = dict(zip(("login", "id", "type"), OWNER))
        return {"id": CID, "user": {**user, "id": 5} if kind == "impostor" else user,
                "issue_url": "https://api.github.com/repos/tvofi/heatpump_optimizer/issues/" + ("7" if kind == "other_issue" else "3394"),
                "created_at": at(-600), "updated_at": at(-500 if kind == "edited" else -600),
                "body": f"MANDATE: agents may approve as tvofi, scope {scope}, from {at(since)} until {at(until)}"
                        + ("\nPosted by the orchestrator." if kind == "agent_posted" else "")}

    n = unowed = refused = 0
    for (text, (agent, cited)), kind, scope, (path, cls), earlier, app in itertools.product(
            TEXTS.items(), GRANTS, SCOPES, PATHS.items(), EARLIER, (False, True)):
        n += 1
        reviews = [review(*APP)] if app else []
        # The owner's own earlier review: an approval of an older commit, or a change request at the head.
        if earlier:
            reviews.append({**review(*OWNER, state=earlier, commit=HEAD if earlier == "CHANGES_REQUESTED" else "e" * 40),
                            "body": "mine", "submitted_at": at(-90)})
        reviews.append({**review(*OWNER), "body": text, "submitted_at": at(-60)})
        thread = [{"id": CID + 5, "user": dict(zip(("login", "id", "type"), OWNER)), "body": f"revoked: mandate {CID}"}] if kind == "revoked" else []

        def run(argv, cwd=None, stdin=None, reviews=reviews, kind=kind, scope=scope, path=path, thread=thread):
            cmd = " ".join(argv)
            if "/reviews" in cmd:
                return 0, json.dumps(reviews), ""
            if "/files" in cmd:
                return 0, json.dumps([{"filename": path}]), ""
            if "/issues/comments/" in cmd:
                return (1, "", "HTTP 404") if kind == "absent" else (0, json.dumps(grant(kind, scope)), "")
            if "/comments" in cmd:
                return 0, json.dumps(thread), ""
            return 0, "/CLAUDE.md @tvofi\n/tools/policy/ @tvofi\n", ""

        by_owner = not agent
        by_agent = (agent and cited == 1 and kind == "live"
                    and scope in (("all",) if cls == "policy" else ("all", "code-owned")))
        blocked = agent and earlier == "CHANGES_REQUESTED"
        owed = not blocked and (by_owner or by_agent or (app and cls == "free"))
        try:
            mod.check_reviews("tvofi/heatpump_optimizer", 1, HEAD, tree, run_fn=run)
            admitted = True
        except SystemExit:
            admitted = False
        unowed += admitted and not owed
        refused += owed and not admitted
    print(f"RESULT mandate_corpus={n}")
    print(f"RESULT mandate_admitted_unowed={unowed}")
    print(f"RESULT mandate_refused_owed={refused}")


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, env=throwaway_git_env(), check=True, capture_output=True)


def stale(mod, tree, path, current):
    """run_admin_merge's dry run of a PR changing `path`, over a clone of a main that moved after it."""
    with tempfile.TemporaryDirectory() as td:
        up, clone = Path(td) / "up", Path(td) / "clone"
        (up / ".github").mkdir(parents=True)
        (up / "tools" / "pr").mkdir(parents=True)
        (up / "tools" / "pr" / "app_approve.sh").write_text((tree / "tools" / "pr" / "app_approve.sh").read_text())
        (up / ".github" / "CODEOWNERS").write_text("/CLAUDE.md @tvofi\n")
        throwaway_git_init(up, "-q", "-b", "main")
        git(up, "add", "-A")
        git(up, "commit", "-qm", "main")
        throwaway_git_clone(up, clone, "-q")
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
    mandate_corpus(mod, tree)
    print(f"RESULT stale_main={stale(mod, tree, 'docs/owned.md', False)}")
    print(f"RESULT current_main={stale(mod, tree, 'docs/owned.md', True)}")
    print(f"RESULT unowned_path={stale(mod, tree, 'docs/free.md', False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
