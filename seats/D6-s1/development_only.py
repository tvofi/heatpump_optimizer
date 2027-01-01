#!/usr/bin/env python3
"""RELEASE_NOTES.md bullets listed as development-only whose merge changed how the integration runs.

Metric: pull requests under a development-only heading (or a version sentence saying the integration does not change) whose merge changes the
abstract syntax tree, docstrings removed, of a module under custom_components/heatpump_optimizer, or a non-Python file shipped there.
Key: git trees at the merge and its first parent, never the notes' wording.
Run: python3 dev/audit/rounds/round13/D6/s1/development_only.py REPO RELEASE_NOTES.md [--rows] [--perturb]
--perturb reads every merge against itself; the count falls to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import ast, re, subprocess, sys
repo, notes = sys.argv[1:3]
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
DEV = re.compile(r"development|no change to the integration|for developers|under the hood|internal|tooling|does not change|nothing changes", re.I)


def git(*a, ok=True):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 or not ok else ""


merge = {}
for rec in git("log", "--first-parent", "--format=%H%x09%s%x1e", BASE).split("\x1e"):
    sha, _, subj = rec.strip().partition("\t")
    m = re.search(r"#(\d+)\)?\s*$", subj) or re.match(r"Merge pull request #(\d+)", subj)
    if m:
        merge.setdefault(m[1], sha)


def shape(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return text
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
            body[0].value.value = ""
    return ast.dump(tree)


ver = head = ""
rows = []
for n, line in enumerate(open(notes), 1):
    if m := re.match(r"## (v\d+\.\d+\.\d+)", line):
        ver, head = m[1], ""
    elif re.match(r"#{3,} |\*\*[^*]+\*\*:?\s*$", line):
        head = line.strip("#* \n")
    elif (m := re.match(r"\s*- #(\d+)\b", line)) and DEV.search(head) and m[1] in merge:
        sha = merge[m[1]]
        old = sha if "--perturb" in sys.argv else f"{sha}^1"
        moved = []
        for f in git("diff", "--name-only", old, sha, "--", "custom_components/").split():
            if f.endswith("manifest.json"):
                continue
            a, b = git("show", f"{old}:{f}"), git("show", f"{sha}:{f}")
            if (shape(a) != shape(b)) if f.endswith(".py") else a != b:
                moved.append(f.split("/", 2)[-1])
        if moved:
            rows.append((ver, n, m[1], head[:60], moved, line.strip()[:110]))
if "--rows" in sys.argv:
    for r in rows:
        print("ROW", *r, sep="\t")
print(f"RESULT development_only_bullets_changing_the_integration={len(rows)}")
