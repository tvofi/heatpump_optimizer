#!/usr/bin/env python3
"""D14 detector, class N-p2b-assembly-reader (the shipped shape: a run reader keyed on `.name`).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-p2b-assembly-reader/detect.py --repo .
Property: an instrument identifies a GitHub Actions workflow RUN by comparing
the run's `name` field with a workflow's literal `name:`, a key a sibling
unit can rewrite by adding `run-name:` to that workflow (the REST `name` of
such a run then reads the run-name text, R10-RCA-CI-RATCHET-RUN-NAME), so the
reader is correct in its own tree and wrong in the assembly.
Count key: seams = every comparison (==, !=, in, not in; Python AST, or a jq
`.name ==/!=` in .sh/.mjs/.yml/.py strings) under tools/, tests/,
.claude/workflows/ and .github/ whose right side is a string literal (or a
module-level constant resolving to one) equal to some workflow's top-level
`name:` in .github/workflows/*.yml.
instance = the named workflow sets `run-name:` at the baseline and the same
boolean expression does not key on `path`/`workflow_id` first;
guarded = path-keyed in the same expression; latent = the workflow sets no
run-name today (not counted as instance). Baseline 20d2f3a9e5.
"""
import argparse, ast, re
from pathlib import Path

ROOTS = ("tools", "tests", ".claude/workflows", ".github")
JQ = re.compile(r"""\.name\s*(==|!=)\s*\\?["']([^"'\\]+)\\?["']""")


def workflows(repo):
    out = {}
    for f in sorted((repo / ".github" / "workflows").glob("*.y*ml")):
        text = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^name:\s*['\"]?(.+?)['\"]?\s*$", text, re.M)
        if m:
            out[m.group(1)] = (f.name, bool(re.search(r"^run-name:", text, re.M)))
    return out


def is_name_key(node):
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value == "name":
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get" \
            and node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == "name":
        return True
    return False


def strs(node, consts):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return [s for e in node.elts for s in strs(e, consts)]
    if isinstance(node, ast.Name) and node.id in consts:
        return consts[node.id]
    return []


def path_keyed(expr):
    for n in ast.walk(expr):
        if (isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value in ("path", "workflow_id")) or \
           (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args
                and isinstance(n.args[0], ast.Constant) and n.args[0].value in ("path", "workflow_id")):
            return True
    return False


def py_seams(p, rel, wf):
    try:
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
    except (SyntaxError, ValueError):
        return
    consts = {}
    for s in tree.body:
        if isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name):
            v = strs(s.value, {})
            if v:
                consts[s.targets[0].id] = v
    parents = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            parents[c] = n
    for n in ast.walk(tree):
        if not isinstance(n, ast.Compare) or len(n.ops) != 1 or not isinstance(n.ops[0], (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
            continue
        sides = [n.left, n.comparators[0]]
        key = [s for s in sides if is_name_key(s)]
        if not key or "driver" in ast.unparse(key[0]):  # a SARIF tool.driver.name is not a run
            continue
        other = sides[1] if key[0] is sides[0] else sides[0]
        names = [s for s in strs(other, consts) if s in wf]
        if not names:
            continue
        top = n
        while isinstance(parents.get(top), (ast.BoolOp, ast.UnaryOp)):
            top = parents[top]
        yield n.lineno, names, path_keyed(top)
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            for m in JQ.finditer(n.value):
                if m.group(2) in wf:
                    yield n.lineno, [m.group(2)], "path" in n.value and ".path" in n.value


def text_seams(p, wf):
    for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        for m in JQ.finditer(line):
            if m.group(2) in wf:
                yield i, [m.group(2)], ".path" in line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    repo = Path(ap.parse_args().repo).resolve()
    wf = workflows(repo)
    seams = inst = 0
    for root in ROOTS:
        base = repo / root
        if not base.is_dir():
            continue
        for p in sorted(q for q in base.rglob("*") if q.is_file() and q.suffix in (".py", ".sh", ".mjs", ".js", ".yml", ".yaml")):
            rel = p.relative_to(repo).as_posix()
            if "/golden/" in rel or "node_modules" in rel:
                continue
            it = py_seams(p, rel, wf) if p.suffix == ".py" else text_seams(p, wf)
            for line, names, guarded in it:
                seams += 1
                rn = [n for n in names if wf[n][1]]
                st = "guarded" if guarded else ("instance" if rn else "latent")
                inst += st == "instance"
                print(f"{rel}:{line} name in {names} run-name={'yes:' + ','.join(rn) if rn else 'no'} {st}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
