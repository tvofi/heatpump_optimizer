import os, re, subprocess, sys, json
from pathlib import Path
sys.path.insert(0, "tests")
from throwaway_git import throwaway_git_env, throwaway_git_init
def _copy_policy_lint_tree(dst):
    """`policy_lint.mjs` and everything its import lines reach, into `dst`.

    WALKED FROM ITS OWN IMPORT LINES, NOT LISTED HERE. A hand-kept list of a
    script's dependencies is a second copy of its dependency graph, and this one
    went stale the first time it met a moving main: #721 added `render_md.mjs`
    to `policy_lint.mjs`, the list did not have it, node raised
    ERR_MODULE_NOT_FOUND, and four arms below fell into the `NOT compared` arm
    at once. Loud rather than silent -- that is the sentinel probe working --
    but broken all the same, and the walk is what stops it recurring.
    """
    import shutil

    wf = Path("tools/policy")
    need, seen = ["policy_lint.mjs"], set()
    while need:
        f = need.pop()
        if f in seen:
            continue
        seen.add(f)
        need += re.findall(r"""from ['"]\./([\w.-]+\.mjs)['"]""", (wf / f).read_text())
    for f in sorted(seen):
        shutil.copy(wf / f, dst / f)
    # render_md.mjs reaches its vendored markdown-it through `createRequire`,
    # which no import line names, so the walk above cannot see it.
    shutil.copytree(wf / "vendor", dst / "vendor")


def _recarry_head_fixture():
    import shutil
    import tempfile

    d = Path(tempfile.mkdtemp(prefix="hpo-recarry-head-"))
    w, o = d / "w", d / "o.git"
    seat, rec = ("seat", "seat@e"), ("tvofi", "70032254+tvofi@users.noreply.github.com")

    def g(*a, who=seat):
        return subprocess.run(
            ["git", "-C", str(w), *a], capture_output=True, text=True,
            env={**throwaway_git_env(), "GIT_AUTHOR_NAME": who[0], "GIT_AUTHOR_EMAIL": who[1],
                 "GIT_COMMITTER_NAME": who[0], "GIT_COMMITTER_EMAIL": who[1]},
        ).stdout.strip()

    def commit(msg, edits, parent=None, who=seat):
        if parent:
            g("checkout", "-q", "--detach", parent)
        for rel, text in edits.items():
            (w / rel).write_text(text)
        g("add", "-A")
        g("commit", "-q", "-m", msg, who=who)
        return g("rev-parse", "HEAD")

    def recarry(onto, push=True, hand=None):
        g("checkout", "-q", "--detach", onto)
        g("merge", "-q", "--no-ff", "--no-edit", "origin/main", who=rec)
        if hand:
            (w / "other.txt").write_text(hand)
            g("commit", "-q", "--amend", "-a", "--no-edit", who=rec)
        h = g("rev-parse", "HEAD")
        if push:
            g("push", "-q", "-f", "origin", f"{h}:refs/heads/fix/x")
        return h

    def body(names):
        return "".join(f"## {h}\n\n{names if h == 'Head' else 'none'}\n\n"
                       for h in ("Head", "Mutation proof", "Null control", "Figures",
                                 "Red checks", "Forward-carry", "Friction"))

    def run(head, named):
        (w / "body.md").write_text(body(f"`{named}`"))
        p = subprocess.run(["node", str(w / "tools/policy/policy_lint.mjs"), "--pr-body", str(w / "body.md"),
                            "--head", head], cwd=str(w), capture_output=True, text=True,
                           env={**os.environ, **throwaway_git_env()})
        q = subprocess.run(["python3", str(w / "tools/audit/seat/review_carry.py"), named, head],
                           cwd=str(w), capture_output=True, text=True, env={**os.environ, **throwaway_git_env()}) \
            if (w / "tools/audit/seat/review_carry.py").exists() else None
        return p.returncode, p.stdout, None if q is None else q.returncode

    try:
        for sub in ("tools/policy", "tools/audit/seat", "tools/pr", "tests/golden"):
            (w / sub).mkdir(parents=True)
        _copy_policy_lint_tree(w / "tools/policy")
        for f in ("tools/audit/seat/review_carry.py", "tools/audit/seat/gh_read.py", "tools/pr/app_approve.sh"):
            shutil.copy(f, w / f)
        (w / "tests/closures.json").write_text('{"closures": {}}\n')
        (w / "tests/golden/claimed_drift.txt").write_text("# claims-for: 1.0\n")
        (w / "tests/golden/card_claimed_drift.txt").write_text("# claims-for: 1.0\n")
        (w / "other.txt").write_text("v1\n")
        (w / ".gitignore").write_text("body.md\n")
        throwaway_git_init(o, "-q", "--bare", "-b", "main")
        throwaway_git_init(w, "-q", "-b", "main")
        g("remote", "add", "origin", str(o))
        base = commit("base", {})
        g("push", "-q", "origin", f"{base}:refs/heads/main")
        fixhead = commit("fix: own", {"other.txt": "fix\n"}, parent=base)
        g("push", "-q", "origin", f"{fixhead}:refs/heads/fix/x")
        mainline = commit("main moved", {"main.txt": "m\n"}, parent=base)
        g("push", "-q", "origin", f"{mainline}:refs/heads/main")
        g("fetch", "-q", "origin")
        out = {}
        out["clean"] = run(recarry(fixhead), fixhead)
        out["unpushed"] = run(recarry(fixhead, push=False), fixhead)
        out["hand"] = run(recarry(fixhead, hand="hand\n"), fixhead)
        own = commit("fix: more", {"other.txt": "more\n"}, parent=recarry(fixhead))
        g("push", "-q", "-f", "origin", f"{own}:refs/heads/fix/x")
        out["own_commit"] = run(own, fixhead)
        out["names_main"] = run(recarry(fixhead), base)
        clean = recarry(fixhead)
        (w / "tools/audit/seat/review_carry.py").unlink()
        out["mutant_no_predicate"] = run(clean, fixhead)
        return out
    finally:
        shutil.rmtree(d, ignore_errors=True)


out = _recarry_head_fixture()
for k, v in out.items(): print(k, "contract_rc=%s carry_rc=%s" % (v[0], v[2]), "|", v[1].strip().splitlines()[-1][-200:] if v[1].strip() else "")
_RH = out
_RH_WANT = {"clean": 0, "unpushed": 0, "hand": 1, "own_commit": 1, "names_main": 1}
_RH_WRONG = {k: (_RH[k][0], _RH[k][2]) for k, want in _RH_WANT.items() if _RH[k][0] != want or _RH[k][2] != want}
c1 = not _RH_WRONG and "review_carry.py carries it to" in _RH["clean"][1] and all("Nor does the review carry to it" in _RH[k][1] for k in ("hand", "own_commit", "names_main"))
c2 = _RH["mutant_no_predicate"][0] == 1 and "Nor does the review carry to it" in _RH["mutant_no_predicate"][1]
print("CHECK1", "ok" if c1 else "FAIL", _RH_WRONG, "CHECK2", "ok" if c2 else "FAIL")
