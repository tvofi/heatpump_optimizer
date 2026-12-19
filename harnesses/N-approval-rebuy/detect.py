"""D14 detector, class N-approval-rebuy.

Property: an instrument that decides whether an approving review still holds
keys that decision on the diff the review saw, not on the exact head SHA: a
head move that leaves the branch's own diff unchanged (a merge of main, a
ci:/record bot commit) does not re-buy the approval.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-approval-rebuy/detect.py --repo .
Count key: each equality/inequality test between a review's `commit_id` and
          another value, in Python under tools/ and .claude/workflows/, and in
          `python3 -c` one-liners inside tools/**/*.sh and
          .github/workflows/*.yml run: blocks
          (AST of the Compare node; self-test/fixture functions excluded).
Seam:     every such Compare.
Classification of a seam, by its enclosing function (or the yml step):
  guarded/readback  the same function posts the review it tests (`--approve`,
                    `"event": "APPROVE"`, a POST to .../reviews): verifying its
                    own write, not judging a held approval;
  guarded/app-repost the statement holding the test scopes it to the approver
                    App's own review (APPROVER*/hpo-approver): that review is
                    re-posted per head by tools/pr/app_approve.sh, whose
                    --carry gates on the diff (tools/audit/seat/review_carry.py);
  guarded/carry     the same function consults a diff-carry predicate for the
                    approval (`_carry_owner_approval`, `carried_chain`,
                    review_carry, `patch-id`);
  instance          neither: a held approval is judged by exact head SHA.
Output:   `SEAM <file>:<line> <func> <class>`, then `RESULT seams=<N> instances=<M>`.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import ast
import re
import shlex
import sys
import warnings

SCAN = ("tools", ".claude/workflows")
SKIP = {".git", "__pycache__", "node_modules", "fixtures"}
TEST_FN = re.compile(r"self_?test|^_?test|_world$|^fake|^_fake|^arm$|^check$")
POSTS = re.compile(r"--approve\b|[\"']event[\"']\s*:\s*[\"']APPROVE|\"APPROVE\"|POST.{0,80}/reviews\b|/reviews.{0,80}POST")
CARRY = re.compile(r"_carry_owner_approval|carried_chain|review_carry|patch-id|patch_id")
APP = re.compile(r"APPROVER|hpo-approver")


def is_commit_id(node):
    if isinstance(node, ast.Subscript):
        s = node.slice
        return isinstance(s, ast.Constant) and s.value == "commit_id"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get":
        return bool(node.args) and isinstance(node.args[0], ast.Constant) and node.args[0].value == "commit_id"
    return False


def scan_py(src, rel, ctx_text=None, line_off=0, fn_name=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(src, rel)
        except SyntaxError:
            return []
    lines = src.splitlines()
    out = []

    def visit(node, fn):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                visit(child, child)
                continue
            if isinstance(child, ast.Compare) and any(isinstance(o, (ast.Eq, ast.NotEq)) for o in child.ops):
                sides = [child.left, *child.comparators]
                if any(is_commit_id(s) for s in sides) and not all(isinstance(s, ast.Constant) or is_commit_id(s) for s in sides):
                    name = fn.name if fn is not None else (fn_name or "<module>")
                    if fn is not None and any(TEST_FN.search(f) for f in chain(fn)):
                        pass
                    else:
                        body = ctx_text if ctx_text is not None else (
                            "\n".join(lines[fn.lineno - 1:fn.end_lineno]) if fn is not None else src)
                        expr = stmt_text(child)
                        if POSTS.search(body):
                            cls = "guarded/readback"
                        elif APP.search(expr):
                            cls = "guarded/app-repost"
                        elif CARRY.search(body):
                            cls = "guarded/carry"
                        else:
                            cls = "instance"
                        out.append((f"{rel}:{child.lineno + line_off}", name, cls))
            visit(child, fn)

    par = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            par[c] = n

    def chain(fn):
        names, p = [], fn
        while p is not None:
            if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.append(p.name)
            p = par.get(p)
        return names

    def stmt_text(node):
        p = node
        while par.get(p) is not None and not isinstance(par[p], (ast.stmt,)):
            p = par[p]
        p = par.get(p, p)
        seg = lines[p.lineno - 1:getattr(p, "end_lineno", p.lineno)]
        return "\n".join(seg)

    visit(tree, None)
    return out


def scan_yml(src, rel):
    """`python3 -I -c '<code>'` one-liners in run: blocks; the step is the context
    (in a .sh file, the 25 lines either side of the one-liner)."""
    out = []
    if rel.endswith(".sh"):
        allines = src.splitlines()
        for m in re.finditer(r"python3?(?: -I)? -c '([^']*)'", src):
            line = src.count("\n", 0, m.start()) + 1
            ctx = "\n".join(allines[max(0, line - 26):line + 25 + m.group(1).count("\n")])
            out.extend(scan_py(m.group(1), rel, ctx_text=ctx, line_off=line - 1, fn_name="<sh>"))
        return out
    steps = re.split(r"\n\s*- (?:name|uses|run):", src)
    pos = 0
    for step in steps:
        start = src.find(step, pos)
        pos = start + len(step)
        for m in re.finditer(r"python3?(?: -I)? -c '([^']*)'", step):
            code = m.group(1)
            line = src.count("\n", 0, start + m.start()) + 1
            for where, name, cls in scan_py(code, rel, ctx_text=step, line_off=line - 1, fn_name="<run-step>"):
                out.append((where, name, cls))
    return out


def files(repo):
    for top in SCAN:
        for dp, dns, fns in os.walk(os.path.join(repo, top)):
            dns[:] = sorted(d for d in dns if d not in SKIP)
            for fn in sorted(fns):
                if fn.endswith((".py", ".sh")):
                    yield os.path.relpath(os.path.join(dp, fn), repo)
    wf = os.path.join(repo, ".github", "workflows")
    if os.path.isdir(wf):
        for fn in sorted(os.listdir(wf)):
            if fn.endswith((".yml", ".yaml")):
                yield os.path.join(".github", "workflows", fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    seams = instances = 0
    for rel in files(a.repo):
        with open(os.path.join(a.repo, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        if "commit_id" not in src:
            continue
        got = scan_py(src, rel) if rel.endswith(".py") else scan_yml(src, rel)
        for where, name, cls in got:
            seams += 1
            instances += cls == "instance"
            print(f"SEAM {where} {name} {cls}")
    print(f"RESULT seams={seams} instances={instances}")


if __name__ == "__main__":
    sys.exit(main())
