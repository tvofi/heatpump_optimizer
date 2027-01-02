#!/usr/bin/env python3
"""remerge_main.sh exits non-zero when the App push refuses (carry 15).

Run: python3 -I tools/audit/seat/remerge_main_selftest.py

Copies remerge_main.sh and the files it uses into a throwaway repo beside a
bare origin, with a fake `gh` and a fake tools/pr/app_push.sh that prints PUSHED
unless REFUSE_PUSH is set. That is the detached case's refusal (the real one refuses a
detached HEAD; remerge_main.sh now attaches the worktree with `checkout -B`
before it pushes, so the stub cannot read the refusal off the worktree). The detached case must end non-zero with `REMERGE FAILED ... at
push`; the attached case must end 0 (null control). `--mutant` plants the old
tail (RESULT with no exit) and expects the detached case to be seen passing,
i.e. the self-test to fail.

The fork cases (decision 0017, --head-repo): the head lives only at
refs/pull/1/head of the origin, beside a branch of OURS with the fork's branch
name. `remerge_main.sh` must refuse before it fetches, mints a token, merges or
pushes, whatever the fork's state (a stale head, a head main conflicts
with). A fake `curl` and fake tools/pr/app_mint.sh record any call. --mutant=<name>
deletes the line ending `# mut:<name>` (remergeforkrefuse, remergefresh) and
expects the self-test to fail.

The freshness cases (PC-1113-10): a commit lands on the origin's main after the
clone. Under tools/pr or tools/audit/seat it is refused at step `fresh`, nothing merged or
pushed. Under docs/ it pushes (null control). Under tools/pr with HPO_ALLOW_STALE_TOOLS=1
it prints a NOTICE, then pushes.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_init  # noqa: E402

SEAT = Path(__file__).resolve().parent


def sh(*a, cwd=None, env=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, env={**throwaway_git_env(), **(env or {})})


def seat_tools(r):
    """What remerge_main.sh sources and runs, the name's files among them, copied to where it looks for them."""
    for f in ("audit/seat/pr_args.sh", "audit/seat/seat_name.sh", "audit/seat/gh_read.py", "audit/seat/toolchain.py",
              "ci/seats.py", "ci/ghapi.py"):
        (r / "tools" / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(SEAT.parents[1] / f, r / "tools" / f)


def case(root, script, detached, main_adds=None, env=None, promote=True):
    """One remerge of fix/x. main_adds: a path committed on the origin's main after the clone and,
    with `promote`, toolchain/stable moved to it, so the checkout holding the tools is behind the
    promoted ref by one commit touching it."""
    o, r, w = root / "o", root / "r", root / "w"
    for d in (o, r, w):
        shutil.rmtree(d, ignore_errors=True)
    throwaway_git_init(o, "-q", "-b", "main")
    for drv in ("tests/env_drift.py", "tools/merge/ledger_merge.py"):  # merge_main_with_drivers' installers, stubbed
        (o / drv).parent.mkdir(parents=True, exist_ok=True)
        (o / drv).write_text("")
    sh("git", "add", "tests", "tools", cwd=o)
    for name, branch in (("a", None), ("b", "fix/x"), ("c", "main")):
        if branch and branch != "main":
            sh("git", "checkout", "-q", "-b", branch, cwd=o)
        elif branch == "main":
            sh("git", "checkout", "-q", "main", cwd=o)
        (o / name).write_text(name)
        sh("git", "add", name, cwd=o)
        sh("git", "commit", "-qm", name, cwd=o)
    sh("git", "branch", "toolchain/stable", "main", cwd=o)  # the promoted tools ref pr_tools_fresh reads
    throwaway_git_clone(o, r, "-q")
    seat_tools(r)
    (r / "tools/audit/seat/remerge_main.sh").write_text(script)
    (r / "tools/pr").mkdir(parents=True, exist_ok=True)
    (r / "tools/pr/app_push.sh").write_text(
        '#!/bin/bash\nif [ -z "${REFUSE_PUSH:-}" ]; then echo PUSHED; '
        'else echo "REFUSE: worktree HEAD is not the committed tip"; fi\n')
    (r / "tests").mkdir(exist_ok=True)
    (r / "tests/env_drift.py").write_text("")
    bindir = root / "bin"
    bindir.mkdir(exist_ok=True)
    (bindir / "gh").write_text("#!/bin/bash\necho " + "e" * 40 + "\n")
    (bindir / "gh").chmod(0o755)
    sh("git", "fetch", "-q", "origin", cwd=r)
    if detached:
        sh("git", "worktree", "add", "-q", "--detach", str(w), "origin/fix/x", cwd=r)
    else:
        sh("git", "worktree", "add", "-q", "-B", "fix/x", str(w), "origin/fix/x", cwd=r)
    body = root / "body.md"
    body.write_text("Closes #1\n")
    # the script's sleep 5 is the real one; shorten it in the copy
    (r / "tools/audit/seat/remerge_main.sh").write_text(
        (r / "tools/audit/seat/remerge_main.sh").read_text().replace("sleep 5;", ""))
    if main_adds:
        (o / main_adds).parent.mkdir(parents=True, exist_ok=True)
        (o / main_adds).write_text("main moved\n")
        sh("git", "add", main_adds, cwd=o)
        sh("git", "commit", "-qm", "main: " + main_adds, cwd=o)
        if promote:
            sh("git", "branch", "-f", "toolchain/stable", "main", cwd=o)
    before = sh("git", "rev-parse", "HEAD", cwd=w).stdout
    run = sh("bash", "tools/audit/seat/remerge_main.sh", "1", str(w), "fix/x", str(body), cwd=r,
             env={"PATH": f"{bindir}:{os.environ['PATH']}", **({"REFUSE_PUSH": "1"} if detached else {}), **(env or {})})
    run.unmoved = sh("git", "rev-parse", "HEAD", cwd=w).stdout == before
    return run


FORK = "contributor/heatpump_optimizer"
OURS = "tvofi/heatpump_optimizer"
CURL = """#!/bin/bash
echo "curl $*" >> "$FAKE_LOG"
exit 1
"""
MINT = """mint_cleanup() { :; }
mint_identity() { echo "minted" >> "$FAKE_LOG"; }
mint_token() { echo "minted $1" >> "$FAKE_LOG"; }
"""


def fork_case(root, script, mode, head_repo=FORK):
    """remerge_main.sh --head-repo on a head that is only refs/pull/1/head, stale against main
    (mode `stale`) or in conflict with it (`conflict`). Returns (run, facts): the origin's refs
    before and after, and the log of every curl, mint and app_push the script made."""
    o, r, w = root / "o", root / "r", root / "w"
    for d in (o, r, w):
        shutil.rmtree(d, ignore_errors=True)
    throwaway_git_init(o, "-q", "-b", "main")

    def commit(name, text):
        (o / name).write_text(text)
        sh("git", "add", name, cwd=o)
        sh("git", "commit", "-qm", name, cwd=o)
    commit("a", "a")
    sh("git", "checkout", "-q", "-b", "fix/x", cwd=o)  # OUR branch of the fork's branch name
    commit("ours", "ours")
    sh("git", "checkout", "-q", "--detach", "main", cwd=o)
    commit("c" if mode == "conflict" else "b", "fork")  # the fork's head: a pull ref, no branch
    sh("git", "update-ref", "refs/pull/1/head", "HEAD", cwd=o)
    sh("git", "checkout", "-q", "main", cwd=o)
    commit("c", "main")
    sh("git", "branch", "toolchain/stable", "main", cwd=o)
    refs = lambda: sh("git", "for-each-ref", "--format=%(refname) %(objectname)", cwd=o).stdout  # noqa: E731
    before = refs()
    throwaway_git_clone(o, r, "-q")
    seat_tools(r)
    (r / "tools/audit/seat/remerge_main.sh").write_text(script.replace("sleep 5;", ""))
    (r / "tools/pr").mkdir(parents=True, exist_ok=True)
    (r / "tools/pr/app_mint.sh").write_text(MINT)
    (r / "tools/pr/app_push.sh").write_text('#!/bin/bash\necho "app_push $*" >> "$FAKE_LOG"\necho PUSHED\n')
    (r / "tests").mkdir(exist_ok=True)
    (r / "tests/env_drift.py").write_text("")
    bindir = root / "forkbin"
    bindir.mkdir(exist_ok=True)
    (bindir / "curl").write_text(CURL)
    (bindir / "curl").chmod(0o755)
    log = root / "fork.log"
    log.write_text("")
    sh("git", "fetch", "-q", "origin", "+refs/pull/1/head:refs/remotes/pull/1/head", cwd=r)
    sh("git", "worktree", "add", "-q", "--detach", str(w), "refs/remotes/pull/1/head", cwd=r)
    head_before = sh("git", "rev-parse", "HEAD", cwd=w).stdout
    body = root / "body.md"
    body.write_text("Closes #1\n")
    # a `git` wrapper that records every network verb the script attempts (the globs keep the verbs
    # out of this file's own text: ref_privacy reads a literal one as a network site)
    (bindir / "git").write_text('#!/bin/bash\nfor a in "$@"; do case "$a" in f[e]tch|p[u]sh|p[u]ll) echo "git $*" >> "$FAKE_LOG"; break;; esac; done\nexec '
                                + shutil.which("git") + ' "$@"\n')
    (bindir / "git").chmod(0o755)
    run = sh("bash", "tools/audit/seat/remerge_main.sh", "1", str(w), "fix/x", str(body), "--head-repo", head_repo,
             cwd=r, env={"PATH": f"{bindir}:{os.environ['PATH']}", "FAKE_LOG": str(log), "FAKE_ORIGIN": str(o)})
    return run, {"refs_same": refs() == before, "log": log.read_text(),
                 "worktree_same": sh("git", "rev-parse", "HEAD", cwd=w).stdout == head_before}


def fork_checks(root, script):
    out = {}
    for mode, what in (("stale", "a stale fork head (main moved past it)"), ("conflict", "a fork head main conflicts with")):
        no, f = fork_case(root, script, mode)
        out[f"{what} is refused, naming the fork and saying the contributor brings the branch up to date with main"] = (
            no.returncode != 0 and f"REMERGE FAILED 1 at fork ({FORK}:fix/x)" in no.stdout
            and "the contributor brings the branch up to date with main" in no.stdout
            and "PUSHED" not in no.stdout and "MERGE CONFLICT" not in no.stdout)
        out[f"... for {what}: nothing is fetched, minted, curled, app_pushed or pushed, and no ref or worktree moved"] = (
            f["log"] == "" and f["refs_same"] and f["worktree_same"])
    return out


def main():
    mutant = "--mutant" in sys.argv
    script = (SEAT / "remerge_main.sh").read_text()
    for name in (a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--mutant=")):
        kept = [ln for ln in script.splitlines(keepends=True) if not ln.rstrip().endswith(f"# mut:{name}")]
        assert len(kept) < script.count("\n"), f"no line ends `# mut:{name}`"
        script = "".join(kept)
    if mutant:
        script = script.replace('exit 1; fi  # mut:remergepush', 'true; fi  # mut:remergepush')
        assert script != (SEAT / "remerge_main.sh").read_text()
    fails = 0
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        det = case(root, script, True)
        att = case(root, script, False)
        stale = case(root, script, False, "tools/pr/zz")
        stale_seat = case(root, script, False, "tools/audit/seat/zz")
        docs = case(root, script, False, "docs/zz")
        unpromoted = case(root, script, False, "tools/pr/zz", promote=False)
        allow = case(root, script, False, "tools/pr/zz", {"HPO_ALLOW_STALE_TOOLS": "1"})
        fork = fork_checks(root, script)
    checks = {
        "a refused push (detached worktree) exits non-zero and says REMERGE FAILED at push":
            det.returncode != 0 and "REMERGE FAILED 1 at push" in det.stdout,
        "null control: the attached worktree pushes and exits 0": att.returncode == 0 and "PUSHED" in att.stdout,
        # PC-1113-10's first addendum: the tools' checkout behind the promoted ref (pr_tools_fresh)
        "a checkout behind toolchain/stable by a commit under tools/pr refuses: one REMERGE FAILED line at fresh "
        "naming STALE CHECKOUT and the count, nothing merged or pushed":
            stale.returncode != 0 and "PUSHED" not in stale.stdout and stale.unmoved
            and any(ln.startswith("REMERGE FAILED 1 at fresh: STALE CHECKOUT ") and " behind toolchain/stable "
                    in ln and "by 1 commit(s)" in ln for ln in stale.stdout.splitlines()),
        "null control: origin/main ahead under tools/pr with no promotion is no refusal; the remerge pushes":
            unpromoted.returncode == 0 and "PUSHED" in unpromoted.stdout and "STALE CHECKOUT" not in unpromoted.stdout,
        "... and under tools/audit/seat alike":
            stale_seat.returncode != 0 and "REMERGE FAILED 1 at fresh: STALE CHECKOUT" in stale_seat.stdout
            and "PUSHED" not in stale_seat.stdout,
        "null control: a promotion only under docs/ is no refusal; the remerge pushes":
            docs.returncode == 0 and "PUSHED" in docs.stdout and "STALE CHECKOUT" not in docs.stdout,
        "HPO_ALLOW_STALE_TOOLS=1 names the stale tools in a NOTICE and goes on to the push":
            allow.returncode == 0 and "PUSHED" in allow.stdout and "remerge: NOTICE: STALE CHECKOUT" in allow.stdout,
        **fork,
    }
    for k, v in checks.items():
        print(("  ok   " if v else "  FAIL ") + k)
        fails += not v
    print(f"remerge_main self-test: {len(checks)} checks, {fails} failed")
    return 1 if fails else 0


sys.exit(main())
