#!/usr/bin/env python3
"""Which refusals of a tool does its own self-test drive, and which does it miss when they are emptied?

metric: per tool, refusal sites (sites()), sites the self-test drives (each site logs its line before it refuses; one
        run), and surviving sites (the statement made to pass, one at a time, and the self-test still exits 0)
run:    python3 -I dev/audit/harnesses/r12_refusal_reach.py [--rev REV] [--jobs 4] [--reach-only] [--list] <tool>...
expect: `RESULT tool=<path> sites=<n> driven=<n> surviving=<n>` per tool. At 638ef80fdb ci_priority.py reads 13 3 10.
null:   each tool's self-test is run with a trailing comment added first; a tool that is not green then is refused.

A site is one statement that refuses: a non-zero return or exit, a raise, or an append to a problem list, outside the
self-test's own code. "driven, surviving" wants an assertion; "undriven, surviving" wants a row, or is unreachable.
A refusal that is a computed value is not drawn. The enumerator is the audit's (D11-s3-01, refusal_sites.py at 032db8c471).

Each run sees a clone of REV in its own mount, pid and network namespace: read-only root, no network, no credential in
the environment, an origin that does not exist. That needs root on Linux (unshare, overlayfs); elsewhere it refuses,
because an emptied refusal in a tool that pushes must not run on a live checkout.
"""
import argparse
import ast
import concurrent.futures as cf
import os
import re
import shutil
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


SELF = re.compile(r"self_?-?test|selftest|(^|_)tests?(_|$)|^_?(arm|expect|plant|mutant|case|check_arm)s?(_|$)", re.I)
PROB = re.compile(r"^(_?(problems?|errors?|errs|failures?|fails?|failed|bad|refus\w*|violations?|issues|reds?|missing|out_of\w*|complaints?|defects?|faults?|breaches|offen\w*))$", re.I)
USAGE = re.compile(r"usage|unknown (arg|opt|command|flag)|unrecogni[sz]ed|needs? an? (arg|value)|__doc__|argparse", re.I)

def _name(n):
    return n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else ""

def _nonzero(n):
    if isinstance(n, ast.Constant): return n.value is not None and n.value is not False and n.value != 0 and (type(n.value) in (int, str))
    if isinstance(n, ast.IfExp): return _nonzero(n.body) or _nonzero(n.orelse)
    return False

def py_sites(src):
    tree = ast.parse(src); lines = src.splitlines(keepends=True); out = []
    def edit(node, text):
        # byte offsets -> replace the statement's span
        a, b = node.lineno - 1, node.end_lineno - 1
        la, lb = lines[a].encode(), lines[b].encode()
        new = la[:node.col_offset].decode() + text + lb[node.end_col_offset:].decode()
        return "".join(lines[:a]) + new + "\n" * (b - a) + "".join(lines[b + 1:])
    def visit(node, fn):
        for ch in ast.iter_child_nodes(node):
            f = fn
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if SELF.search(ch.name): continue
                f = (fn + "." if fn else "") + ch.name
            k = t = None
            if isinstance(ch, ast.Return) and ch.value is not None and isinstance(ch.value, (ast.Constant, ast.IfExp)) and _nonzero(ch.value):
                vals = [ch.value] if isinstance(ch.value, ast.Constant) else [ch.value.body, ch.value.orelse]
                if all(isinstance(v, ast.Constant) and type(v.value) is int for v in vals): k, t = "return", "return 0"
            elif isinstance(ch, ast.Raise) and ch.exc is not None:
                e = ch.exc; nm = _name(e.func) if isinstance(e, ast.Call) else _name(e)
                if nm == "SystemExit":
                    a = e.args[0] if isinstance(e, ast.Call) and e.args else None
                    if a is not None and (_nonzero(a) or isinstance(a, ast.JoinedStr) or isinstance(a, ast.BinOp)): k, t = "exit", "raise SystemExit(0)"
                elif nm: k, t = "raise", "pass"
            elif isinstance(ch, ast.Expr) and isinstance(ch.value, ast.Call):
                c = ch.value
                if isinstance(c.func, ast.Attribute) and c.func.attr == "exit" and _name(c.func.value) == "sys" and c.args and (_nonzero(c.args[0]) or isinstance(c.args[0], (ast.JoinedStr, ast.BinOp))): k, t = "exit", "sys.exit(0)"
                elif isinstance(c.func, ast.Attribute) and c.func.attr in ("append", "extend") and PROB.match(_name(c.func.value)): k, t = "problem", "pass"
            if k:
                ctx = "".join(lines[max(0, ch.lineno - 2):ch.end_lineno])
                out.append((ch.lineno, f or "<module>", k, bool(USAGE.search(ctx)), lines[ch.lineno - 1].strip()[:150], edit(ch, t)))
            visit(ch, f)
    visit(tree, ""); return out

def sh_selftest_lines(src):
    """Lines of a `--self-test` block: from `if ... --self-test ... then` to its `fi`, or a `--self-test)` arm to its `;;`, by indent."""
    L = src.splitlines(); out = set(); i = 0
    # and everything from the self-test function's definition to the line that dispatches it (a `}` at column 0 inside a fixture string ends no function)
    for a, l in enumerate(L):
        if re.match(r"(function\s+)?\w*self_?test\w*\s*\(\)", l):
            d = next((k for k in range(a + 1, len(L)) if re.match(r"\S.*(--self-?test|\bself_?test\b)", L[k]) and not L[k].startswith("#")), None)
            if d: out.update(range(a + 1, d + 1))
    while i < len(L):
        m = re.match(r"(\s*)(if|elif)\b.*self-?test", L[i]) or re.match(r"(\s*)\S*self-?test\S*\)()", L[i])
        if m and not re.search(r";\s*fi\s*$|;;\s*$", L[i]):
            end = re.compile(re.escape(m.group(1)) + (r"(fi|else|elif)\b" if m.group(2) else r"\s*;;")); k = i + 1
            while k < len(L) and not end.match(L[k]) and not (not m.group(2) and L[k].rstrip().endswith(";;")): k += 1
            out.update(range(i + 1, k + 2)); i = k
        elif re.match(r"\S.*self-?test.*&&\s*\{\s*(#.*)?$", L[i]):
            k = i + 1
            while k < len(L) and not L[k].startswith("}"): k += 1
            out.update(range(i + 1, k + 2)); i = k
        i += 1
    return out

def own_verdict(lines, i, fn):
    """The statement that turns the self-test's own failure count into its exit: emptying it cannot be seen by a passing run."""
    ctx = "".join(lines[max(0, i - 4):i + 1])
    return fn.split(".")[-1] in ("main", "<module>", "<main>", "run", "") and bool(re.search(r"self_?-?test", ctx, re.I))

def sh_sites(src):
    lines = src.splitlines(keepends=True); out = []; fn = ""; here = None
    for i, l in enumerate(lines):
        if here:
            if l.strip() == here: here = None
            continue
        m = re.match(r"\s*(?:function\s+)?([\w-]+)\s*\(\)\s*[{(]", l)
        if m and not l[0].isspace(): fn = m.group(1)
        one = m and re.search(r"[})]\s*(#.*)?$", l.rstrip())
        h = re.search(r"<<-?\s*[\"']?(\w+)[\"']?", l)
        code = l.split(" #")[0]
        if not l.lstrip().startswith("#") and not SELF.search(fn) and not re.search(r"--self-?test", "".join(lines[max(0, i - 1):i + 1])):
            if re.search(r"printf '#!|FAIL fixture|\btrap '|^\s*(ck|expect|st|check) ", l): continue  # a stub written by a fixture, a fixture's own failure, a signal trap
            for x in re.finditer(r"\b(exit|return) ([1-9]\d*)\b", code):
                ctx = "".join(lines[max(0, i - 1):i + 1])
                out.append((i + 1, fn or "<main>", x.group(1), bool(USAGE.search(ctx)), l.strip()[:150],
                            "".join(lines[:i]) + l[:x.start(2)] + "0" + l[x.end(2):] + "".join(lines[i + 1:])))
        if h and "<<<" not in l: here = h.group(1)
        if l.startswith("}") or one: fn = ""
    return out

def js_sites(src):
    lines = src.splitlines(keepends=True); out = []; fn = ""
    pats = [("exit", re.compile(r"process\.exit\(\s*([1-9]\d*|[^()]*\?\s*[1-9]\s*:\s*0|[^()]*\?\s*0\s*:\s*[1-9])\s*\)"), "process.exit(0)"),
            ("exit", re.compile(r"process\.exitCode\s*=\s*[1-9]\d*"), "process.exitCode = 0"),
            ("return", re.compile(r"\breturn [1-9]\b(?=\s*[;}])"), "return 0"),
            ("raise", re.compile(r"\bthrow new\b"), "void new"),
            ("problem", re.compile(r"\b(problems?|errors?|errs|failures?|fails?|failed|bad|refusals?|violations?|issues|missing|out|findings)\.push\("), "[].push(")]
    for i, l in enumerate(lines):
        m = re.match(r"(?:export\s+)?(?:async\s+)?function\s+(\w+)|(?:export\s+)?const\s+(\w+)\s*=\s*(?:async\s*)?(?:\(|\w+\s*=>)", l)
        if m: fn = m.group(1) or m.group(2)
        if l.lstrip().startswith(("//", "*", "/*")) or SELF.search(fn): continue
        for k, p, t in pats:
            for x in p.finditer(l):
                out.append((i + 1, fn or "<main>", k, bool(USAGE.search("".join(lines[max(0, i - 1):i + 1]))), l.strip()[:150],
                            "".join(lines[:i]) + l[:x.start()] + t + l[x.end():] + "".join(lines[i + 1:])))
        if re.match(r"\}\)?;?\s*$", l): fn = ""
    return out


def sites(path):
    src = open(path, encoding="utf-8").read(); lines = src.splitlines(keepends=True)
    st = sh_selftest_lines(src) if path.endswith(".sh") else set()
    return [x for x in all_sites(path, src) if x[0] not in st and not own_verdict(lines, x[0] - 1, x[1])]

def all_sites(path, src):
    return (py_sites if path.endswith(".py") else sh_sites if path.endswith(".sh") else js_sites)(src)


CONTROL = {  # a tool whose control is not `<file> --self-test`
    "tools/ci/selftest_step.sh": ["python3", "tools/ci/selftest_scope.py", "--self-test"],
    "tools/audit/seat/scorecard.py": ["python3", "tools/audit/seat/scorecard.py", "self-test"],
}
BOX = r"""
P=$1; T=$2; B=$3; shift 3
mount --make-rprivate /
mount -t tmpfs tmpfs "$B"; mkdir -p "$B"/u "$B"/w "$B"/t "$B"/tmp "$B"/home "$B"/p
cp -a "$P/." "$B/p/"
mount -t overlay overlay -o lowerdir="$CLONE",upperdir="$B/u",workdir="$B/w" "$B/t" || exit 97
cp -a "$B/p/." "$B/t/"
mount -o remount,ro,bind / || exit 97
ip link set lo up 2>/dev/null
cd "$B/t"
env -i PATH="$PATH" HOME="$B/home" TMPDIR="$B/tmp" LANG=C.UTF-8 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 \\
  REACH_LOG="$B/tmp/reach.log" timeout -k 5 "$T" "$@" > "$B/tmp/out" 2>&1
rc=$?; echo "RC=$rc"; tail -c 300 "$B/tmp/out" | sed "s/^/#/"; echo; [ ! -f "$B/tmp/reach.log" ] || sort -un "$B/tmp/reach.log" | sed "s/^/HIT=/"
"""


def control(f):
    return CONTROL.get(f) or [{"py": "python3", "sh": "bash", "mjs": "node"}[f.rsplit(".", 1)[1]], f, "--self-test"]


def boxed(clone, work, f, text, limit=900):
    """(exit code, lines hit, output tail) of the tool's control with <text> in place of <f>."""
    d = Path(tempfile.mkdtemp(dir=work)); (d / "p" / f).parent.mkdir(parents=True); (d / "box").mkdir()
    (d / "p" / f).write_text(text, encoding="utf-8"); shutil.copymode(clone / f, d / "p" / f)
    r = subprocess.run(["unshare", "-m", "-p", "-n", "-f", "--mount-proc", "bash", "-c", BOX, "_", str(d / "p"), str(limit),
                        str(d / "box"), *control(f)], capture_output=True, text=True, errors="replace", env={**os.environ, "CLONE": str(clone)})
    shutil.rmtree(d, ignore_errors=True)
    m = re.search(r"^RC=(\d+)$", r.stdout, re.M)
    if not m:
        raise SystemExit(f"r12_refusal_reach: the box did not start (rc {r.returncode}): {r.stderr.strip()[-300:]}")
    return int(m[1]), {int(x) for x in re.findall(r"^HIT=(\d+)$", r.stdout, re.M)}, r.stdout


def logged(f, src, lines):
    """<src> with every site line writing its number before it refuses. A line that is not a plain statement is left out."""
    L = src.splitlines(keepends=True)
    if f.endswith(".py"):
        at = {}
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.stmt) and n.lineno in lines and not hasattr(n, "body"):
                at[n.lineno] = max(at.get(n.lineno, 0), n.col_offset)
        for ln, c in at.items():
            b = L[ln - 1].encode()
            L[ln - 1] = (b[:c] + f"open(__import__('os').environ.get('REACH_LOG', '/dev/null'), 'a').write('{ln}\\n'); ".encode() + b[c:]).decode()
    elif f.endswith(".sh"):
        for ln in lines:
            L[ln - 1] = re.sub(r"\b(exit|return) ([1-9]\d*)\b", lambda m: f'{{ echo {ln} >> "${{REACH_LOG:-/dev/null}}"; {m[1]} {m[2]}; }}', L[ln - 1], count=1)
    return "".join(L)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("tools", nargs="+"); a.add_argument("--rev", default="HEAD"); a.add_argument("--jobs", type=int, default=4)
    a.add_argument("--reach-only", action="store_true"); a.add_argument("--list", action="store_true", help="only list the sites")
    a = a.parse_args(); root = repo_root(__file__)
    if not a.list and (sys.platform != "linux" or os.geteuid()):
        raise SystemExit("r12_refusal_reach: needs root on Linux for the sandbox")
    work = Path(tempfile.mkdtemp(prefix="reach-"))
    try:
        clone = work / "clone"; git = lambda *x, at=clone: subprocess.run(["git", "-C", str(at), *x], check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
        rev = git("rev-parse", f"{a.rev}^{{commit}}", at=root)
        sys.path.insert(0, str(Path(root) / "tests"))
        from throwaway_git import throwaway_git_clone  # noqa: E402  (the one way to build a scratch repo)
        throwaway_git_clone(root, clone, "-q", "--shared", "--no-checkout")
        git("config", "user.name", "t"); git("config", "user.email", "t@example.invalid"); git("checkout", "-q", "-B", "main", rev)
        git("update-ref", "refs/remotes/origin/main", rev); git("remote", "set-url", "origin", "/nonexistent/origin.git")
        print(f"r12_refusal_reach: rev {rev}")
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            plan = []
            for f in a.tools:
                src = (clone / f).read_text(encoding="utf-8"); st = [x for x in sites(str(clone / f)) if not x[3]]
                if a.list:
                    print(*(f"{f}:{x[0]}\t{x[1]}\t{x[4]}" for x in st), sep="\n"); continue
                null = src + ("" if src.endswith("\n") else "\n") + ("//" if f.endswith("mjs") else "#") + " null\n"
                plan.append((f, st, ex.submit(boxed, clone, work, f, null), ex.submit(boxed, clone, work, f, logged(f, src, {x[0] for x in st})),
                             [] if a.reach_only else [ex.submit(boxed, clone, work, f, x[5]) for x in st]))
            bad = 0
            for f, st, null, reach, cut in plan:
                if null.result()[0] or reach.result()[0]:
                    nrc, _, nout = null.result()
                    lrc, _, lout = reach.result()
                    tail = " | ".join(l[1:].strip() for l in (nout if nrc else lout).splitlines() if l.startswith("#") and l[1:].strip())[-240:]
                    bad = 1; print(f"REFUSED tool={f}: not green unmutated (null rc {nrc}, logged rc {lrc}){f' ({tail})' if tail else ''}"); continue
                hit = reach.result()[1]; left = 0
                for x, c in zip(st, cut):
                    if c.result()[0] == 0:
                        left += 1; print(f"SURVIVED {f}:{x[0]} {x[1]} {'driven, not asserted' if x[0] in hit else 'undriven'}: {x[4]}")
                print(f"RESULT tool={f} sites={len(st)} driven={sum(x[0] in hit for x in st)} surviving={'-' if a.reach_only else left}", flush=True)
        return bad
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
