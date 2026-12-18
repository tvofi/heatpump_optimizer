#!/usr/bin/env python3
"""Prototype (P-R11-MUTATION-VACUOUS): confront a PR body's mutation claims with its head.

    python3 vacuous_probe.py --repo <checkout> --head <sha|WORKTREE> --base <ref> --body <file> \
        [--spec-out mutants.json] [--json]
    python3 vacuous_probe.py --self-test

Reads git objects and the body only; no driver runs, so it costs seconds.
`--head WORKTREE` reads --repo's working tree (the "once fixed" run, before a
commit exists). `tests/mutation_table.py` is imported from --repo.

Three rules, each the shape of a fix review's `mutation-vacuous` block in R11:

  A  DELETED-BUT-DRAWN. A body sentence says a mutant site, cap or guard
     in/from/inside backticked function `f` was deleted/removed or "no longer
     exists" (null control #3731: "removed at the source: `f` returns early"
     names no site in `f` and does not count), and
     the head still draws a mutant (mutation_table.candidates) on a changed
     line inside `f`. (#3866: `_boost_ceiling_c`, pump_arbiter.py:936.)
  B  SURVIVOR-PINNED-BY-AUTOFIX. A body line records a mutant in/inside/from
     `f` as equivalent or surviving every/all checks (a block-only survivor
     is autofix's to measure, so it does not count), `f` holds exactly one
     drawn changed-line site (else the survivor is ambiguous), and `## Unpinned sites` disposes a changed
     site in `f` as "pinned by mutation-autofix". Autofix pins killed mutants
     only (ci-autofix.md: `mutation_table.apply_pins`), so that disposition
     cannot come true. (#3866.)
  C  LINE-REVERT UNMEASURED. A production line the diff modifies one-for-one
     (a `-` line paired with a `+` line) gets the mutant neither generator
     draws: the line restored to its base text -- fix-review.md step 1 by hand.
     mutation_table's seven operators and mutant_run.py's STMT_DEL reach such
     a line only by deleting the whole statement or return, which a test kills
     for a reason unrelated to the edit. Each revert is written to
     `--spec-out` as a mutant_run.py `--spec` entry. A revert whose base text
     names a package `module.attr` the head no longer defines would die of
     NameError (a vacuous kill), so it is listed HAND-OWED instead. Skipped:
     docstring lines, import/def/class/decorator lines, and a revert that does
     not parse. C fires for a pair the body never names as
     `<file>:<line> LINE_REVERT` (basename form counts): naming the same line
     under another operator (#3873's `coordinator.py:4126 RETURN_DEL`) does
     not answer it.
     (#3873: coordinator.py:4126 `of(self, self.mode)` -> `of(self)`;
     #3838: coordinator.py:6311 and 11334, HAND-OWED: `rooms.lifted` is gone.)

Exit 0 clean, 1 a rule fired, 2 usage.
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

PKG = "custom_components/heatpump_optimizer/"
# Rule C's reach (--revert-path, repeatable). Rules A and B stay on PKG: they
# read mutation_table's inventory, which is custom_components/-only.
REVERT_PATHS = [PKG]
DELETE_RE = re.compile(r"\b(deleted|removed|no longer exists|was dropped|is gone)\b", re.I)
SITE_WORD_RE = re.compile(r"\b(mutant|site|cap|guard|check|clamp|branch)\b", re.I)
SURVIVE_RE = re.compile(r"\b(equivalent|surviv\w* (?:every|all)\b)", re.I)
TICK_RE = re.compile(r"`([A-Za-z_][A-Za-z0-9_]*)(?:\(\))?`")
IN_FUNC_RE = re.compile(r"\b(?:in|inside|within|from)\s+`([A-Za-z_][A-Za-z0-9_]*)(?:\(\))?`")
UNPINNED_LINE_RE = re.compile(r"^\s*-\s*(\S+\.py):(\d+) ([A-Z_]+)(\*\d+)?:\s*(.*)$")
AUTOFIX_RE = re.compile(r"pinned by\s+`?mutation-autofix`?", re.I)
DOTTED = re.compile(r"\b([a-z_][a-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\b")


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True,
                          capture_output=True, text=True).stdout


def load_mutation_table(repo: Path):
    spec = importlib.util.spec_from_file_location("mt_proto", repo / "tests" / "mutation_table.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_head(repo: Path, head: str, rel: str) -> str | None:
    if head == "WORKTREE":
        p = repo / rel
        return p.read_text() if p.exists() else None
    try:
        return git(repo, "show", f"{head}:{rel}")
    except subprocess.CalledProcessError:
        return None


def diff_text(repo: Path, base: str, head: str, paths: list[str] | None = None) -> str:
    mb = git(repo, "merge-base", base, "HEAD" if head == "WORKTREE" else head).strip()
    args = ["diff", "-U0", "--no-renames", "--no-ext-diff", mb]
    if head != "WORKTREE":
        args.append(head)
    return git(repo, *args, "--", *(paths or [PKG]))


def pairs(diff: str) -> list[tuple[str, int, str, str]]:
    """(file, head line, base text, head text) for each 1:1 modified code line."""
    out: list[tuple[str, int, str, str]] = []
    path, start, old, new = None, 0, [], []

    def flush() -> None:
        if path and path.endswith(".py") and old and len(old) == len(new):
            for i, (o, n) in enumerate(zip(old, new)):
                if o.split("#")[0].strip() != n.split("#")[0].strip():
                    out.append((path, start + i, o, n))

    for line in diff.splitlines():
        if line.startswith("+++ ") or line.startswith("@@"):
            flush()
            old, new = [], []
            if line.startswith("+++ "):
                path = line[6:] if line.startswith("+++ b/") else None
            else:
                start = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1))
        elif line.startswith("-") and not line.startswith("--- "):
            old.append(line[1:])
        elif line.startswith("+"):
            new.append(line[1:])
    flush()
    return out


def gone_names(repo: Path, head: str, old: str, new: str) -> list[str]:
    """Package `module.attr` names the base line uses, the head line does not,
    and the head module does not define: a revert to them is a NameError."""
    missing = []
    for mod, attr in sorted(set(DOTTED.findall(old)) - set(DOTTED.findall(new))):
        src = read_head(repo, head, f"{PKG}{mod}.py")
        if src is None:
            continue  # not a package module (self.x, math.inf): resolves at runtime
        if not re.search(rf"^(?:async def|def|class) {attr}\b|^{attr}\s*[:=]", src, re.M):
            missing.append(f"{mod}.{attr}")
    return missing


SKIP_HEAD = re.compile(r"^\s*(?:from\s+\S+\s+import|import\s|def\s|async\s+def\s|class\s|@)")


def string_lines(tree: ast.AST) -> set[int]:
    """Lines of a multi-line string constant, and of a bare-string statement
    (a docstring, one line or many): no behaviour to revert."""
    out: set[int] = set()
    for n in ast.walk(tree):
        if (isinstance(n, ast.Constant) and isinstance(n.value, str)
                and n.end_lineno and n.end_lineno > n.lineno):
            out.update(range(n.lineno, n.end_lineno + 1))
        if (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)
                and isinstance(n.value.value, str)):
            out.update(range(n.lineno, (n.end_lineno or n.lineno) + 1))
    return out


def revert_parses(src: str, ln: int, old: str) -> bool:
    lines = src.splitlines()
    lines[ln - 1] = old
    try:
        ast.parse("\n".join(lines))
    except SyntaxError:
        return False
    return True


def functions(tree: ast.AST) -> list[tuple[str, int, int]]:
    return [(n.name, n.lineno, n.end_lineno) for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def enclosing(funcs, line: int) -> str | None:
    best = None
    for name, a, b in funcs:
        if a <= line <= b and (best is None or a > best[1]):
            best = (name, a)
    return best[0] if best else None


def sentences(body: str) -> list[str]:
    out = []
    for para in body.split("\n"):
        out.extend(s for s in re.split(r"(?<=[.;])\s+", para) if s.strip())
    return out


def unpinned(body: str) -> list[tuple[str, int, str, str]]:
    on, rows = False, []
    for line in body.splitlines():
        if line.startswith("## "):
            on = re.fullmatch(r"## Unpinned sites\s*", line) is not None
            continue
        m = on and UNPINNED_LINE_RE.match(line)
        if m:
            rows.append((m.group(1), int(m.group(2)), m.group(3), m.group(5)))
    return rows


def named(body: str, key: str) -> bool:
    """`key` (`path:line LINE_REVERT`) or its basename form appears whole."""
    short = key.rsplit("/", 1)[-1]
    return key in body or re.search(rf"(?<![\w/.]){re.escape(short)}\b", body) is not None


def probe(repo: Path, base: str, head: str, body: str) -> dict:
    mt = load_mutation_table(repo)
    kinds = frozenset(mt.RATCHETED) | {"CMP_BOUND"}
    diff = diff_text(repo, base, head)
    touched = {f: s for f, s in mt.hunk_lines(diff).items() if f.endswith(".py")}
    fires: list[str] = []
    drawn_in: dict[str, list[str]] = {}
    site_func: dict[tuple[str, int], str] = {}
    for rel, lines in sorted(touched.items()):
        src = read_head(repo, head, rel)
        if src is None:
            continue
        try:
            funcs = functions(ast.parse(src))
        except SyntaxError:
            continue
        for m in mt.candidates(Path(rel), kinds, src):
            if m["line"] not in lines:
                continue
            f = enclosing(funcs, m["line"])
            site_func[(rel, m["line"])] = f
            if f:
                drawn_in.setdefault(f, []).append(f"{rel}:{m['line']} {m['kind']}")
    # Rule A
    for s in sentences(body):
        if DELETE_RE.search(s) and SITE_WORD_RE.search(s):
            for f in IN_FUNC_RE.findall(s):
                if f in drawn_in:
                    fires.append(f"A DELETED-BUT-DRAWN: the body says a site in `{f}` was deleted "
                                 f"({s.strip()[:100]!r}); the head still draws "
                                 f"{', '.join(sorted(set(drawn_in[f])))}")
    # Rule B
    survived = {f for ln in body.splitlines() if SURVIVE_RE.search(ln) for f in IN_FUNC_RE.findall(ln)}
    for path, ln, kind, disp in unpinned(body):
        f = site_func.get((path, ln))
        # only when the function holds exactly one drawn changed-line site, so the
        # body's surviving mutant can be no other (null control #3670: four sites)
        if f and f in survived and len(set(drawn_in.get(f, []))) == 1 and AUTOFIX_RE.search(disp):
            fires.append(f"B SURVIVOR-PINNED-BY-AUTOFIX: {path}:{ln} {kind} is disposed 'pinned by "
                         f"mutation-autofix', but the body records a mutant in `{f}` surviving; autofix "
                         "pins killed mutants only -- a killing check, a survivor_triage, or delete the site")
    # Rule C
    reverts, hand = [], []
    strings: dict[str, set[int]] = {}
    for rel, ln, old, new in pairs(diff_text(repo, base, head, REVERT_PATHS)):
        key = f"{rel}:{ln}"
        src = read_head(repo, head, rel) or ""
        if rel not in strings:
            try:
                strings[rel] = string_lines(ast.parse(src))
            except SyntaxError:
                strings[rel] = set()
        if (ln in strings[rel] or SKIP_HEAD.match(new) or SKIP_HEAD.match(old)
                or not revert_parses(src, ln, old)):
            continue
        gone = gone_names(repo, head, old, new)
        if gone:
            hand.append([key, gone])
            if not named(body, key + " LINE_REVERT"):
                fires.append(f"C LINE-REVERT HAND-OWED: {key} -- its base text names {', '.join(gone)}, "
                             "gone at the head, so no generated mutant undoes this edit; record a hand "
                             "mutant of it and its kill")
            continue
        reverts.append({"name": f"{rel.rsplit('/', 1)[-1]}:{ln}:LINE_REVERT", "file": rel,
                        "old": new, "new": old})
        if not named(body, key + " LINE_REVERT"):
            fires.append(f"C LINE-REVERT UNMEASURED: {key} -- no result in the body for the line "
                         f"restored to its base text ({old.strip()[:70]!r}); run it (--spec-out) and "
                         "record killed-by or a disposition")
    return {"changed_files": len(touched), "reverts": reverts, "hand_owed": hand,
            "fires": list(dict.fromkeys(fires))}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--head")
    ap.add_argument("--base")
    ap.add_argument("--body")
    ap.add_argument("--spec-out")
    ap.add_argument("--revert-path", action="append", default=[],
                    help="rule C also reaches .py files under this prefix (e.g. tools/)")
    ap.add_argument("--rules", default="ABC", help="the rules that may fail the run (C alone is the costly one)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not (a.head and a.base and a.body):
        ap.error("--head, --base and --body are required")
    REVERT_PATHS.extend(a.revert_path)
    r = probe(Path(a.repo).resolve(), a.base, a.head, Path(a.body).read_text())
    if a.spec_out:
        Path(a.spec_out).write_text(json.dumps(r["reverts"], indent=1) + "\n")
    if a.json:
        print(json.dumps(r, indent=1))
    r["fires"] = [f for f in r["fires"] if f[0] in a.rules]
    for f in r["fires"]:
        print("VACUOUS-PROBE " + f)
    by = {k: sum(1 for f in r["fires"] if f.startswith(k + " ")) for k in "ABC"}
    print(f"VACUOUS-PROBE: {'FAIL' if r['fires'] else 'PASS'} -- {r['changed_files']} changed production "
          f"file(s); rule A {by['A']}, B {by['B']}, C {by['C']} ({len(r['reverts'])} line revert(s), "
          f"{len(r['hand_owed'])} hand-owed)")
    return 1 if r["fires"] else 0


def self_test() -> int:
    ok = True
    body = ("## Mutation proof\n\n- M7 inside `g`. **Survived**: equivalent, because `h` caps. The cap "
            "was deleted from `g`, so the mutant site no longer exists.\n\n## Unpinned sites\n\n"
            "- a/x.py:3 GUARD_OFF: pinned by mutation-autofix\n")
    ok &= unpinned(body) == [("a/x.py", 3, "GUARD_OFF", "pinned by mutation-autofix")]
    ok &= any(DELETE_RE.search(s) and "g" in TICK_RE.findall(s) for s in sentences(body))
    ok &= {f for ln in body.splitlines() if SURVIVE_RE.search(ln) for f in IN_FUNC_RE.findall(ln)} == {"g"}
    d = ("+++ b/custom_components/heatpump_optimizer/c.py\n@@ -5 +5 @@\n-    return f(self)\n"
         "+    return f(self, self.mode)\n@@ -9,0 +10,2 @@\n+x = 1\n+y = 2\n")
    ok &= pairs(d) == [("custom_components/heatpump_optimizer/c.py", 5, "    return f(self)",
                        "    return f(self, self.mode)")]
    ok &= named("- c.py:4126 LINE_REVERT: killed", "x/c.py:4126 LINE_REVERT")
    ok &= not named("c.py:4126 RETURN_DEL: pinned", "x/c.py:4126 LINE_REVERT")
    ok &= revert_parses("a = 1\nb = f(a)\n", 2, "b = f()") and not revert_parses("if x:\n    y\n", 1, "if x")
    ok &= string_lines(ast.parse('def f():\n    """a\n    b"""\n')) == {2, 3}
    ok &= string_lines(ast.parse('def f():\n    """a"""\n    return 1\n')) == {2}
    print("SELF-TEST", "PASSED" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
