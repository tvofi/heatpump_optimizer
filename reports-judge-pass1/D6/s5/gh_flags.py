#!/usr/bin/env python3
"""metric: gh commands and flags web-fragments.md names that gh 2.98's own source registers (1 = all of a row's)
command: python3 dev/audit/rounds/round13/D6/s5/gh_flags.py --src <github.com/cli/cli/v2 v2.98.0 module zip from proxy.golang.org>
expected: RESULT lines as committed in GH_FLAGS.txt, exact; baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
gh itself is not run and GitHub is not read: the module zip is the published package."""
import argparse, re, zipfile
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); z = zipfile.ZipFile(ap.parse_args().src)
pre = z.namelist()[0].split("@")[0] + "@v2.98.0/"
WANT = {"issue_view": ("issue/view", ["comments", "json"]), "issue_comment": ("issue/comment", ["body-file"]), "issue_edit": ("issue/edit", ["add-label", "remove-label"]),
        "issue_close": ("issue/close", ["reason"]), "pr_create": ("pr/create", ["base", "head", "title", "body-file"]), "api": ("api", ["method", "field"]),
        "pr_view": ("pr/view", ["json"]), "pr_diff": ("pr/diff", []), "pr_merge": ("pr/merge", ["merge", "match-head-commit", "delete-branch"]),
        "run_list": ("run/list", ["branch", "workflow", "json"]), "workflow_run": ("workflow/run", ["ref", "raw-field", "field"]), "run_view": ("run/view", ["json", "log-failed"])}
src = {n[len(pre):]: z.read(n).decode("utf8", "ignore") for n in z.namelist() if n.endswith(".go") and not n.endswith("_test.go")}
for k, (d, flags) in WANT.items():
    t = "\n".join(v for n, v in src.items() if n.startswith(f"pkg/cmd/{d}/") and n.count("/") == d.count("/") + 3)
    # --json comes from cmdutil.AddJSONFlags; shared helpers register the editable body flags
    miss = [f for f in flags if not (f'"{f}"' in t or f == "json" and "AddJSONFlags" in t)]
    print(f"RESULT {k}={int(bool(t) and not miss)} bool" + (f" missing {miss}" if miss else ""))
q = "\n".join(v for n, v in src.items() if n.startswith("api/"))
for k, names, text in (("pr_fields", "number state headRefOid mergeable mergeStateStatus body comments files".split(), q), ("issue_fields", "body comments labels".split(), q),
                       ("run_fields", "databaseId headSha status conclusion createdAt jobs".split(), src["pkg/cmd/run/shared/shared.go"])):
    miss = [n for n in names if f'"{n}"' not in text]; print(f"RESULT {k}={int(not miss)} bool" + (f" missing {miss}" if miss else ""))
c = src["pkg/cmd/issue/close/close.go"]; print("close reasons:", re.findall(r'"reason".*', c)[:1])
print("api field:", re.findall(r'"(?:raw-)?field", "\w".*', src["pkg/cmd/api/api.go"])); print("workflow run field:", re.findall(r'"(?:raw-)?field", "\w".*', src["pkg/cmd/workflow/run/run.go"]))
