#!/usr/bin/env python3
"""D14 detector, class N-postreview-merge-red.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-postreview-merge-red/detect.py --repo .
Property: an instrument publishes a merge of main into a pull-request head
that may already hold a review verdict, and no local instrument grades the
merged tree before the push -- so a main that shipped a detector over a file
the head also edited publishes a red head that CI finds after the review.
Count key: seams = every non-self-test site under tools/, .claude/workflows/
and .github/ that builds a main merge (shell: `merge_main_with_drivers <wt>
origin/main`, `git merge ... origin/main`; Python AST: a git call with
"merge" and the exact arg "origin/main", or "commit-tree" with two -p) in a
file that also pushes. Each seam is classified:
  instance  = it publishes through `app_push.sh --recarry` and that path,
              driven for real (recarry_verdict extracted from the tree's
              app_push.sh, run in a scratch repo where main ships a check
              the clean merge fails), SKIPS prepr with no other grade in
              app_push.sh (no selftest_owed / --self-test / structure.py on
              the recarry path);
  guarded   = it pushes through app_push without a skip flag (prepr runs),
              or refuses a head holding a merge verdict (merge_verdict);
  not-applicable = pre-review publish (open_pr.sh) or a batch proof.
Writes only under tempfile.mkdtemp. Baseline 20d2f3a9e5. The probe needs git.
"""
import argparse, ast, json, os, re, subprocess, tempfile
from pathlib import Path

ROOTS = ("tools", ".claude/workflows", ".github")
SH_MERGE = re.compile(r"(?:merge_main_with_drivers|merge_or_conflict)\s+\S+\s+origin/main|\bgit\b(?:\s+-C\s+\S+)?\s+merge\s+(?!-base)[^|;&]*origin/main")
SH_PUSH = re.compile(r"app_push\.sh|\$_push|push_app|\bgit\b[^|;&]*\spush\b")


def probe_recarry(repo):
    """rc of recarry_verdict on a clean merge whose tree fails main's own check, and the check's rc."""
    src = (repo / "tools/pr/app_push.sh").read_text()
    m = re.search(r"^recarry_verdict\(\) \{.*?^\}", src, re.M | re.S)
    if not m:
        return None, None
    d = Path(tempfile.mkdtemp(prefix="d14-recarry-"))
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    g = lambda *a, cwd=d / "w": subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True, text=True)
    g("init", "-q", "--bare", "-b", "main", str(d / "o"), cwd=d)
    g("clone", "-q", str(d / "o"), str(d / "w"), cwd=d)
    w = d / "w"
    (w / "a.txt").write_text("base\n"); g("add", "."); g("commit", "-qm", "base"); g("push", "-q", "origin", "HEAD:main")
    g("checkout", "-qb", "fix")
    (w / "b.txt").write_text("BAD site the reviewed head added\n"); g("add", "."); g("commit", "-qm", "fix")
    live = g("rev-parse", "HEAD").stdout.strip()
    g("checkout", "-q", "main")
    (w / "check.sh").write_text("! grep -l BAD *.txt\n"); g("add", "."); g("commit", "-qm", "main ships a detector")
    g("push", "-q", "origin", "main")
    g("checkout", "-q", "fix"); g("fetch", "-q", "origin"); g("merge", "-q", "--no-edit", "origin/main")
    (d / "body.md").write_text("## Head\nbody\n")
    listing = json.dumps([{"head": {"sha": live}, "body": "## Head\nbody\n"}])
    script = m.group(0) + '\nrecarry_verdict "$1" "$2" "$3"\n'
    rv = subprocess.run(["bash", "-c", script, "rv", str(w), listing, str(d / "body.md")], env=env,
                        capture_output=True, text=True).returncode
    chk = subprocess.run(["sh", "check.sh"], cwd=w, capture_output=True).returncode
    return rv, chk


def recarry_path_grades(repo):
    src = (repo / "tools/pr/app_push.sh").read_text()
    body = src[: src.find('if [ "${1:-}" != "--self-test" ]')] if "--self-test" in src else src
    return any(k in body for k in ("selftest_owed", "prepr.sh --self-test", "structure.py"))


def shell_seams(p, text):
    lines = text.splitlines()
    pushes = [l for l in lines if SH_PUSH.search(l) and not l.lstrip().startswith("#")]
    if not pushes:
        return
    in_selftest = False
    for i, l in enumerate(lines, 1):
        s = l.lstrip()
        if re.match(r"^\w*self_?test\w*\s*\(\)", s):
            in_selftest = True
        elif in_selftest and re.match(r"^\)\s*$|^\}\s*$", l):
            in_selftest = False
            continue
        if in_selftest or s.startswith("#") or "throwaway_git" in l or not SH_MERGE.search(l):
            continue
        flags = " ".join(pushes)
        if "--recarry" in flags:
            kind = "recarry"
        elif "--reuse" in flags or any(re.search(r"^\s*[^#]*=--reuse\b", x) for x in lines):
            kind = "reuse"
        else:
            kind = "app_push"
        yield i, kind


def py_seams(p, text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return
    if not re.search(r'"push"', text):
        return
    verdict_guard = "merge_verdict" in text
    def visit(n, chain):
        for c in ast.iter_child_nodes(n):
            ch = chain + [c.name] if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)) else chain
            if isinstance(c, ast.Call) and not any(k in x for x in ch for k in ("test", "blast", "probe")):
                s = [a.value for a in c.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                joined = " ".join(str(a.value) for a in ast.walk(c) if isinstance(a, ast.Constant) and isinstance(a.value, str))
                if "merge" in s and "origin/main" in s:
                    yield c.lineno, "verdict-guard" if verdict_guard else "raw"
                elif "commit-tree" in s and s.count("-p") >= 2:
                    yield c.lineno, "batch" if "batch proof" in joined else ("verdict-guard" if verdict_guard else "raw")
            yield from visit(c, ch)
    yield from visit(tree, [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    repo = Path(ap.parse_args().repo).resolve()
    rv = chk = None
    grades = recarry_path_grades(repo) if (repo / "tools/pr/app_push.sh").is_file() else False
    seams = inst = 0
    for root in ROOTS:
        base = repo / root
        if not base.is_dir():
            continue
        for p in sorted(q for q in base.rglob("*") if q.is_file() and q.suffix in (".sh", ".py", ".yml", ".yaml")):
            rel = p.relative_to(repo).as_posix()
            if "/fixtures/" in rel or "selftest" in p.name:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            for line, kind in (py_seams(p, text) if p.suffix == ".py" else shell_seams(p, text)):
                seams += 1
                if kind == "recarry":
                    if rv is None:
                        rv, chk = probe_recarry(repo)
                    st = (f"instance (recarry_verdict rc={rv} skips prepr; merged tree's own check rc={chk}; "
                          f"recarry path grades={'yes' if grades else 'no'})") if rv == 0 and chk != 0 and not grades \
                        else f"guarded (recarry_verdict rc={rv}, grades={'yes' if grades else 'no'})"
                elif kind in ("app_push", "verdict-guard"):
                    st = f"guarded ({kind})"
                elif kind == "reuse":
                    st = ("not-applicable (pre-review open)" if p.name == "open_pr.sh" else
                          "guarded (--reuse: prepr runs, incl. its owed self-test step; only the code lane may be receipt-covered)")
                elif kind == "batch":
                    st = "not-applicable (batch proof)"
                else:
                    st = "instance (raw main merge pushed, no grade, no verdict guard)"
                inst += st.startswith("instance")
                print(f"{rel}:{line} {st}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
