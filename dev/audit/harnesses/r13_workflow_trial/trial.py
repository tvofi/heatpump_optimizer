#!/usr/bin/env python3
"""The scripted half of the round-13 workflow trial: everything a model must not decide.

    trial.py args  <id> --repo R --base SHA           the arguments small-fix.js is started with
    trial.py show  <id> --repo R --base SHA           the task, the same text for both ways
    trial.py setup <id> --repo R --base SHA           the change's own work tree, made or found again
    trial.py review-tree <id> --repo R --base SHA --head SHA
    trial.py check <id> --repo R --base SHA --round N [--push]
    trial.py plant <id> --repo R --base SHA           is the defect live at the base?
    trial.py greps <max> <command...>                 green when <command> is, with at most <max> `git grep` processes

`check` ends with one line `TRIAL-CHECK <fnv1a> <json>`. Its arms run side by side, each in a tree of its
own. A change that adds a control has three: the test command at the head (green), the stated mutant at
the head (red), the stated mutant at the base (green, the defect). A change without a mutant has two: the
test command at the head (green) and at the base (red, the defect), and both print the same output. Then the scripts the scoped gate names. `--push` publishes the
branch only when nothing failed, and never by force.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ARM_S = 300          # one arm; pairs.json admits only commands measured well under it
TOTAL_S = 540        # the agent's shell call ends at 600
MAX_ADDED = 200      # a small change; more belongs to today's way
LEASED = ("tests/stress.py", "tests/harness_headers.py")  # they measure the machine: left to CI
BOX_PATH = re.compile(r"/tmp/[a-z]+-[0-9]+/|/(?:home|Users)/[a-z]|/(?:root)/")
CRASH = re.compile(r"^(rc=-?\d+ )?(?!AssertionError)[\w.]*(Error|Exception)\b")  # the last line an uncaught exception prints
OUT = re.compile(r"\bOUT=([0-9a-f]{16})\b")
NAME, MAIL = "hpo-fixer", "70032254+tvofi@users.noreply.github.com"


def fnv(text):
    h = 0x811C9DC5
    for b in text.encode("ascii"):
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def git(cwd, *args, ok=True):
    p = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    if ok and p.returncode:
        sys.exit(f"trial: git {' '.join(args[:3])}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip() if ok else p


def load(change_id):
    with open(os.path.join(HERE, "pairs.json"), encoding="utf-8") as fh:
        for pair in json.load(fh)["pairs"]:
            for arm in ("workflow", "today"):
                if pair[arm]["id"] == change_id:
                    c = pair[arm]
                    return dict(c, test=c["test"].replace("{trial}", os.path.join(HERE, "trial.py")))
    sys.exit(f"trial: no change {change_id!r} in pairs.json")


def tree_of(repo, change_id):
    return os.path.join(os.path.dirname(os.path.abspath(repo)), "r13-trial", change_id)


def branch_of(change_id):
    return f"handoff-wip/r13-trial-{change_id}"


def setup(repo, base, c):
    tree, branch = tree_of(repo, c["id"]), branch_of(c["id"])
    if not os.path.isdir(tree):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        have = git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}", ok=False).returncode == 0
        git(repo, "worktree", "add", "-q", tree, *([branch] if have else ["-b", branch, base]))
    # worktree-local, so the lead's own identity is left alone
    git(repo, "config", "extensions.worktreeConfig", "true")
    git(tree, "config", "--worktree", "user.name", NAME)
    git(tree, "config", "--worktree", "user.email", MAIL)
    return tree


def review_tree(repo, c, head):
    tree = tree_of(repo, c["id"]) + "-review"
    if os.path.isdir(tree):
        git(tree, "checkout", "-q", "--force", "--detach", head)
        git(tree, "clean", "-fdq")
    else:
        git(repo, "worktree", "add", "-q", "--detach", tree, head)
    return tree


def show(c):
    if "mutant" in c:
        done = ["Done when the test command passes as it stands and fails, with a named failed check and not a crash, "
                f"under this mutant of {c['mutant']['file']}:", f"  old: {c['mutant']['old']}", f"  new: {c['mutant']['new']}"]
    else:
        done = ["Done when the test command passes, which it does not at the base, and the tool prints what it printed there."]
    return "\n".join([
        f"# {c['title']}", "", f"Issue: #{c['issue']}", "", c["defect"], "",
        "Files you may change: " + ", ".join(c["files"]),
        f"Test command (from the top of the tree): {c['test']}", *done,
        f"At most {MAX_ADDED} added lines. No new file, no version, budget or claim file."])


def run(cmd, cwd, seconds):
    """rc (None on a timeout) and the tail; a scratch folder of its own, so that arms side by side do not meet."""
    tmp = tempfile.mkdtemp(prefix="arm")
    env = dict(os.environ, TMPDIR=tmp, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH="tests/hastub",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    p = subprocess.Popen(cmd, shell=True, cwd=cwd, env=env, text=True, errors="replace", start_new_session=True,
                         executable="/bin/bash", stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        out, _ = p.communicate(timeout=max(1, seconds))
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9)
        out, rc = p.communicate()[0], None
    shutil.rmtree(tmp, ignore_errors=True)
    return rc, " | ".join(x.strip() for x in out.splitlines()[-4:])[-400:]


def arm(repo, commit, c, mutate, seconds):
    top = tempfile.mkdtemp(prefix="trial-")
    tree = os.path.join(top, "t")
    try:
        p = git(repo, "worktree", "add", "-q", "--detach", tree, commit, ok=False)
        if p.returncode:
            return "error", "no tree: " + p.stderr.strip()[-200:]
        if mutate:
            path = os.path.join(tree, c["mutant"]["file"])
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            n = text.count(c["mutant"]["old"])
            if n != 1:
                return "error", f"the mutated text occurs {n} times, not once"
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text.replace(c["mutant"]["old"], c["mutant"]["new"]))
        rc, tail = run(c["test"], tree, seconds)
        return ("timeout" if rc is None else "green" if rc == 0 else "red"), f"rc={rc} {tail}"
    finally:
        git(repo, "worktree", "remove", "--force", tree, ok=False)
        shutil.rmtree(top, ignore_errors=True)


def diff_failures(tree, base, head, c):
    """What reading the diff decides."""
    out = []
    if git(tree, "status", "--porcelain"):
        out.append(("clean-tree", "uncommitted or untracked files are left in the work tree"))
    if git(tree, "merge-base", "--is-ancestor", base, head, ok=False).returncode:
        return out + [("base", "the head does not contain the base")]
    if head == base:
        return out + [("commit", "nothing was committed")]
    changed = git(tree, "diff", "--name-status", "--no-renames", base, head).splitlines()
    for line in changed:
        kind, path = line.split("\t", 1)
        if path not in c["files"] or kind != "M":
            out.append(("files", f"{kind} {path}: only changes to {', '.join(c['files'])} are part of the task"))
    added = [x[1:] for x in git(tree, "diff", "-U0", base, head).splitlines() if x.startswith("+") and not x.startswith("+++")]
    if len(added) > MAX_ADDED:
        out.append(("size", f"{len(added)} added lines, at most {MAX_ADDED}"))
    if any(BOX_PATH.search(x) for x in added):
        out.append(("box-path", "an added line carries a path of this machine"))
    for sha in git(tree, "rev-list", f"{base}..{head}").split():
        body = git(tree, "log", "-1", "--format=%B", sha).strip()
        if "\n" in body or len(body) > 100:
            out.append(("message", f"{sha[:12]}: one subject line of at most 100 characters, no body"))
        if git(tree, "log", "-1", "--format=%an <%ae>", sha) != f"{NAME} <{MAIL}>":
            out.append(("identity", f"{sha[:12]}: not committed as {NAME}"))
    return out


def scoped(tree, base):
    """The scoped gate's mode and the scripts it names."""
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([sys.executable, "tests/closure.py", "select", "--diff", base, "--workdir", d],
                           cwd=tree, capture_output=True, text=True)
        try:
            with open(os.path.join(d, "scope.txt"), encoding="utf-8") as fh:
                mode = re.search(r"MODE: (\w+)", fh.read())
        except OSError:
            mode = None
        if p.returncode or not mode:
            return "UNREAD", []
        names = []
        if os.path.exists(os.path.join(d, "scope.run")):
            with open(os.path.join(d, "scope.run"), encoding="utf-8") as fh:
                names = [x.strip() for x in fh if x.strip()]
        return mode[1], names


def check(repo, base, c, rnd, push):
    t0 = time.time()
    tree = tree_of(repo, c["id"])
    if not os.path.isdir(tree):
        sys.exit("trial: no work tree; the fixer runs `setup` first")
    head = git(tree, "rev-parse", "HEAD")
    fails = diff_failures(tree, base, head, c)
    gate = {"mode": "NOT-RUN", "ran": [], "left_to_ci": []}
    if head != base and not any(k == "base" for k, _ in fails):
        with cf.ThreadPoolExecutor(3) as ex:
            jobs = {"test-at-head": (ex.submit(arm, repo, head, c, False, ARM_S), "green")}
            if "mutant" in c:
                jobs["mutant-at-head"] = (ex.submit(arm, repo, head, c, True, ARM_S), "red")
                jobs["mutant-at-base"] = (ex.submit(arm, repo, base, c, True, ARM_S), "green")
            else:
                jobs["test-at-base"] = (ex.submit(arm, repo, base, c, False, ARM_S), "red")
            for name, (job, want) in jobs.items():
                got, tail = job.result()
                if got != want:
                    fails.append((name, f"expected {want}, got {got}: {tail}"))
                elif name == "mutant-at-head" and CRASH.search(tail.rsplit(" | ", 1)[-1]):
                    fails.append((name, f"red by a crash, not by a named check: {tail}"))
            if "mutant" not in c:
                said = [OUT.search(job.result()[1]) for job, _ in jobs.values()]
                if None in said or said[0][1] != said[1][1]:
                    fails.append(("same-output", "the tool does not print what it printed at the base"))
        mode, names = scoped(tree, base)
        gate["mode"] = mode
        wanted = ["tests/structure.py"] + [n for n in names if n != "tests/structure.py"]
        if mode == "UNREAD":
            fails.append(("gate-scope", "tests/closure.py select gave no mode"))
        for n in wanted:
            left = TOTAL_S - (time.time() - t0)
            if n in LEASED or left < 30:
                gate["left_to_ci"].append(n)
                continue
            rc, tail = run((sys.executable if n.endswith(".py") else "node") + " " + n, tree, left)
            if rc is None:
                gate["left_to_ci"].append(n)
            else:
                gate["ran"].append(n)
                if rc:
                    fails.append((n, f"rc={rc} {tail}"))
        if git(tree, "status", "--porcelain") and not any(k == "clean-tree" for k, _ in fails):
            git(tree, "checkout", "-q", "--", ".")  # a gate script rewrites tracked records; the head is what counts
    if push and not fails:
        p = git(tree, "push", "-q", "origin", f"{head}:refs/heads/{branch_of(c['id'])}", ok=False)
        if p.returncode:
            fails.append(("push", p.stderr.strip()[-200:]))
    return {"id": c["id"], "base": base, "head": head, "round": rnd, "ok": not fails, "at": int(time.time()),
            "seconds": round(time.time() - t0), "gate": gate,
            "failures": [{"check": k, "detail": BOX_PATH.sub("<box>/", d)} for k, d in fails]}


def greps(limit, cmd):
    """Runs <cmd> with a `git` in front that notes each `grep` it is asked for."""
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "log")
        with open(os.path.join(d, "git"), "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/bash\n[ "$1" != grep ] || echo >> "{log}"\nexec "{shutil.which("git")}" "$@"\n')
        os.chmod(os.path.join(d, "git"), 0o755)
        p = subprocess.run(cmd, env=dict(os.environ, PATH=d + os.pathsep + os.environ["PATH"]), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        n = os.path.getsize(log) if os.path.exists(log) else 0
    print(p.stdout.decode("utf-8", "replace")[-600:])
    print(f"rc={p.returncode} git-greps={n} of at most {limit} OUT={hashlib.sha256(p.stdout).hexdigest()[:16]}")
    return 0 if p.returncode == 0 and n <= limit else 1


def seal(result):
    text = json.dumps(result, ensure_ascii=True, separators=(",", ":"))
    return f"TRIAL-CHECK {fnv(text)} {text}"


def main():
    if sys.argv[1:2] == ["greps"]:
        return greps(int(sys.argv[2]), sys.argv[3:])
    ap = argparse.ArgumentParser()
    ap.add_argument("verb", choices=["args", "show", "setup", "review-tree", "check", "plant"])
    ap.add_argument("id")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--head")
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--push", action="store_true")
    o = ap.parse_args()
    c = load(o.id)
    if not re.fullmatch(r"[0-9a-f]{40}", o.base):
        sys.exit("trial: --base is a full commit")
    if o.verb == "args":
        print(json.dumps({"id": o.id, "tool_dir": HERE, "repo": os.path.abspath(o.repo), "base": o.base, "started": int(time.time())}))
    elif o.verb == "show":
        print(show(c))
    elif o.verb == "setup":
        print(setup(o.repo, o.base, c))
    elif o.verb == "review-tree":
        print(review_tree(o.repo, c, o.head or sys.exit("trial: --head")))
    elif o.verb == "plant":
        with cf.ThreadPoolExecutor(2) as ex:
            # a control: green with and without the mutant. No mutant: red twice, saying the same both times
            mutant = "mutant" in c
            one, two = ex.submit(arm, o.repo, o.base, c, False, ARM_S), ex.submit(arm, o.repo, o.base, c, mutant, ARM_S)
            (a, x), (b, y) = one.result(), two.result()
            live = (a, b) == (("green", "green") if mutant else ("red", "red"))
            if not mutant:
                said = OUT.search(x), OUT.search(y)
                live = live and None not in said and said[0][1] == said[1][1]
            print(f"{'LIVE' if live else 'NOT-LIVE'} {o.id}\n   plain: {a} {x}\n   {'mutant' if mutant else 'again'}: {b} {y}")
            return 0 if live else 1
    else:
        print(seal(check(o.repo, o.base, c, o.round, o.push)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
