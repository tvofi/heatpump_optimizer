#!/usr/bin/env python3
"""R11-RCA-CLASS-OPEN-AXIS prototype: the D12 axes a diff reaches, by a stated rule.

Rule (one line per reached axis, `REACH <axis> via <file>:<scope>`):
  1. the universe is `tools/audit/enumerate.py d12-cells` at the head, its axes the
     `level <axis>=<x>` lines' names;
  2. an axis is reached when its token -- the axis name, and for a CONF_ name also its
     value in const.py -- occurs in the source of a scope enclosing a line the
     three-dot diff adds or changes under custom_components/ or www/ (Python: the
     innermost def, else the line itself; any other file: the whole file);
  3. a changed strings.json or translations/*.json reaches the `language` axis.
`--body FILE` also prints `UNNAMED <axis>` for a reached axis whose token, value or
any of its level names occurs nowhere in the body (the prepr arm the RCA prices).
Exit 0 always: it prints, it does not gate. `--self-test` plants a one-function diff.
"""
import argparse, ast, json, re, subprocess, sys, tempfile
from pathlib import Path

PKG = "custom_components/heatpump_optimizer"


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout


def axes_at(repo, head):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(f"git -C {repo} archive {head} | tar -x -C {d}", shell=True, check=True)
        out = subprocess.run([sys.executable, "-I", "tools/audit/enumerate.py", "d12-cells", "--repo", "."],
                             cwd=d, capture_output=True, text=True).stdout
        const = Path(d, PKG, "const.py").read_text()
    axes = {}
    for ln in out.splitlines():
        m = re.match(r"level ([^=]+)=(\S+)", ln)
        if m:
            axes.setdefault(m.group(1), []).append(m.group(2))
    if not axes:
        raise SystemExit("REFUSE: enumerate.py d12-cells printed no level at the head")
    values = {}
    for node in ast.parse(const).body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    values[t.id] = node.value.value
    return axes, values


def tokens(axis, values):
    t = {axis}
    if axis in values:
        t.add(values[axis])
    elif "CONF_" + axis.upper() in values:
        t |= {"CONF_" + axis.upper(), values["CONF_" + axis.upper()]}
    return {x for x in t if len(x) >= 4}


def changed_lines(repo, base, head):
    """file -> set of head line numbers the diff adds (a pure deletion marks the line after it)."""
    out, cur, res = git(repo, "diff", "-U0", f"{base}...{head}", "--", PKG, "www"), None, {}
    for ln in out.splitlines():
        if ln.startswith("+++ "):
            cur = None if ln.endswith("/dev/null") else ln[6:]
        elif ln.startswith("@@") and cur:
            m = re.search(r"\+(\d+)(?:,(\d+))?", ln)
            start, n = int(m.group(1)), int(m.group(2) or 1)
            res.setdefault(cur, set()).update(range(start, start + max(n, 1)))
    return res


def scopes(src, lines):
    tree = ast.parse(src)
    defs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    seen = {}
    for ln in lines:
        inner = [d for d in defs if d.lineno <= ln <= d.end_lineno]
        if inner:
            d = min(inner, key=lambda d: d.end_lineno - d.lineno)
            seen[d.name] = ast.get_source_segment(src, d) or ""
        else:
            seen[f"<line {ln}>"] = src.splitlines()[ln - 1] if ln <= len(src.splitlines()) else ""
    return seen


def reach(repo, base, head):
    axes, values = axes_at(repo, head)
    hits = {}
    for f, lines in sorted(changed_lines(repo, base, head).items()):
        src = git(repo, "show", f"{head}:{f}")
        if f.endswith("strings.json") or "/translations/" in f:
            hits.setdefault("language", f"{f}:<catalogue>")
            continue
        try:
            sc = scopes(src, lines) if f.endswith(".py") else {"<file>": src}
        except SyntaxError:
            sc = {"<file>": src}
        for name, text in sc.items():
            for a in axes:
                if a not in hits and any(re.search(r"\b" + re.escape(t) + r"\b", text) for t in tokens(a, values)):
                    hits[a] = f"{f}:{name}"
    return axes, values, hits


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--body")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    axes, values, hits = reach(Path(a.repo), a.base, a.head)
    body = Path(a.body).read_text() if a.body else None
    for ax in sorted(hits):
        print(f"REACH {ax} levels={','.join(axes[ax])} via {hits[ax]}")
    if body is not None:
        for ax in sorted(hits):
            names = tokens(ax, values) | {x for x in axes[ax] if len(x) >= 3}
            if not any(re.search(r"\b" + re.escape(n) + r"\b", body, re.I) for n in names):
                print(f"UNNAMED {ax}")
    print(f"D12-REACH: {len(hits)} of {len(axes)} axes reached")
    return 0


def self_test():
    src = "def f(c):\n    x = 1\n    return c.lower_floor_temp_entity\n\ndef g():\n    return 2\n"
    sc = scopes(src, {2})
    ok = list(sc) == ["f"] and "lower_floor_temp_entity" in sc["f"]
    null = list(scopes(src, {6})) == ["g"] and "lower_floor" not in scopes(src, {6})["g"]
    t = tokens("CONF_LOWER_FLOOR_TEMP_ENTITY", {"CONF_LOWER_FLOOR_TEMP_ENTITY": "lower_floor_temp_entity"})
    out = scopes(src + "X = 'lower_floor_temp_entity'\n", {7})
    null = null and list(out) == ["<line 7>"] and "def f" not in out["<line 7>"]
    print("d12_reach self-test:", "PASS" if ok and null and "lower_floor_temp_entity" in t else "FAIL")
    return 0 if ok and null else 1


if __name__ == "__main__":
    sys.exit(main())
