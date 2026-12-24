#!/usr/bin/env python3
"""#4596 companion: drive a tree's own agy_cloud_admin_merge.verify_verdict over a
round's cached merges (OFFLINE).

The finding's harness (round12/D11/s2/conformance.py) counts merges already made,
which no fix moves. This one applies the TREE's verdict rule -- the ruleset-toggle
merge path's `verify_verdict` -- to the same cached inputs, so it reads the defect
at a tree that has it and not at one that does not.

Input set: every cached pr_<n>.json of the window that is non-exempt by
conformance.py's own EXEMPT_VERDICT_AUTHORS / EXEMPT_VERDICT_REFS (loaded from the
--conformance file, never copied) and whose refs/verdict/<n> history holds
`Fix review: merge <merged head>` (verdict_refs.json): the PRs the ref channel would
have let that path merge at the head. Each is driven through verify_verdict with
a fake runner: the ref's VERDICT.md is that merge line, the comments are the cached
comments_<n>.json.

Metrics:
  RESULT ref_verdict_at_head=<k>       the input set's size
  RESULT admitted=<a>/<k>              verify_verdict returned (it would merge)
  RESULT admitted_without_app_verdict=<b>/<k>
        admitted, while the approver App's newest `Fix review:` comment (login
        hpo-approver[bot], type Bot, id 330097732, newest by created_at, id) is not
        `Fix review: merge <merged head>`: the merge the finding names.
  RESULT refused_with_app_verdict=<r>/<k>
        the null control: refused although that App comment IS present. Owed 0.

Command:
  python3 dev/audit/harnesses/r12_4596_admin_merge_verdict.py --tree <checkout> \\
      --cache <export>/dev/audit/rounds/round12/D11/s2/cache \\
      --conformance <export>/dev/audit/rounds/round12/D11/s2/conformance.py
--tree is the checkout whose tools/audit/seat/agy_cloud_admin_merge.py and
tools/pr/app_approve.sh are measured (a worktree at the base, or at the head).
"""
import argparse
import importlib.util
import inspect
import json
import re
import sys
from pathlib import Path

APP = ({"hpo-approver[bot]"}, 330097732)  # app_approve.sh VERDICT_AUTHORS / VERDICT_AUTHOR_ID


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def app_merge_at(comments, head):
    """The approver App's newest `Fix review:` first line is `Fix review: merge <head>`."""
    vs = [c for c in comments if (c.get("user") or {}).get("login") in APP[0]
          and (c.get("user") or {}).get("type") == "Bot" and (c.get("user") or {}).get("id") == APP[1]
          and (c.get("body") or "").split("\n", 1)[0].strip().lower().startswith("fix review:")]
    if not vs:
        return False
    c = max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0))
    return (c.get("body") or "").split("\n", 1)[0].strip() == f"Fix review: merge {head}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, type=Path)
    ap.add_argument("--cache", required=True, type=Path)
    ap.add_argument("--conformance", required=True, type=Path)
    a = ap.parse_args()
    conf = load_module("conformance_4596", a.conformance)
    sys.path.insert(0, str(a.tree / "tools" / "audit" / "seat"))
    agy = load_module("agy_4596", a.tree / "tools" / "audit" / "seat" / "agy_cloud_admin_merge.py")
    takes_repo = "repo" in inspect.signature(agy.verify_verdict).parameters
    refs = json.loads((a.cache / "verdict_refs.json").read_text())
    k = adm = adm_no_app = ref_app = 0
    for p in sorted(a.cache.glob("pr_*.json"), key=lambda p: int(re.sub(r"\D", "", p.name))):
        pr = json.loads(p.read_text())
        n, head = pr["number"], pr["head"]["sha"]
        if conf.EXEMPT_VERDICT_AUTHORS.get(pr["user"]["login"]) or conf.EXEMPT_VERDICT_REFS.get(pr["head"]["ref"]):
            continue
        if not any(x["ref"] == f"refs/verdict/{n}" and (x.get("line") or "") == f"Fix review: merge {head}"
                   for x in refs.get(str(n), [])):
            continue
        k += 1
        cpath = a.cache / f"comments_{n}.json"
        comments = json.loads(cpath.read_text()) if cpath.exists() else []

        def run(argv, cwd=None, stdin=None, n=n, head=head, comments=comments):
            if "ls-remote" in argv:
                return 0, f"{'0' * 40}\trefs/heads/verdict/{n}\n", ""
            if "fetch" in argv:
                return 0, "", ""
            if "show" in argv:
                return 0, f"Fix review: merge {head}\n", ""
            if argv[:2] == ["gh", "api"] and f"issues/{n}/comments" in " ".join(argv):
                return 0, json.dumps(comments), ""
            return 1, "", f"unexpected {argv}"

        try:
            if takes_repo:
                agy.verify_verdict(a.tree, "tvofi/heatpump_optimizer", n, head, run_fn=run)
            else:
                agy.verify_verdict(a.tree, n, head, run_fn=run)
            ok = True
        except SystemExit:
            ok = False
        has_app = app_merge_at(comments, head)
        adm += ok
        adm_no_app += ok and not has_app
        ref_app += (not ok) and has_app
    print(f"RESULT ref_verdict_at_head={k}")
    print(f"RESULT admitted={adm}/{k}")
    print(f"RESULT admitted_without_app_verdict={adm_no_app}/{k}")
    print(f"RESULT refused_with_app_verdict={ref_app}/{k}")


if __name__ == "__main__":
    main()
