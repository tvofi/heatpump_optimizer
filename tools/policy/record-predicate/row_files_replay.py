#!/usr/bin/env python3
"""Replay every Delivery-status row conflict under one file per pull request.

The harness behind the root cause on #201 (comment 5704098870) and the pull
request that built its countermeasure. Read-only: it writes nothing to the tree.

For every pull request merged on `main` since merge commits began (2026-09-14),
and for any extra branch heads named on the command line, it finds each merge of
`main` into the branch and asks `git merge-tree --write-tree` whether that merge
conflicted in the plan of record. Each such conflict is then replayed twice with
`git merge-file` on the plan's three versions (merge base, branch, main):

  as-is   the file as it was -- the null control; it must conflict every time.
  files   a row whose identity is absent at the merge base leaves the plan for
          `dev/programme/delivery/<N>.md`, keyed by the pull request that added it; a row
          re-truthed in place stays in the table. Conflicting means the plan
          still conflicts, or both sides wrote the same row file differently.

    python3 tools/policy/record-predicate/row_files_replay.py [branch-ref ...]
"""
import re
import subprocess
import sys
import tempfile

# The moved path, then the path history still has (tvofi D2). A reader of only
# the new path misses every merge before R9-RO-5.
PLAN_PATHS = (
    "dev/programme/plan-2026-09-open-issues.md",
    "docs/plan-2026-09-open-issues.md",
)
SINCE = "2026-09-14"


def plan_path(rev: str) -> str:
    """The plan's path at `rev`. The new path when that commit has it, else the old."""
    for p in PLAN_PATHS:
        if git("cat-file", "-e", f"{rev}:{p}").returncode == 0:
            return p
    return PLAN_PATHS[-1]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def out(*args):
    return git(*args).stdout.strip()


FIRST_PARENT = set(out("rev-list", "--first-parent", "origin/main").split())


def row_lines(lines):
    """Indices of the two seams: the section's first-table rows, and every
    `- [#N]` item in `## Delivery status`."""
    idx, sec, sub = [], None, None
    for i, line in enumerate(lines):
        if line.startswith("## "):
            sec, sub = line[3:].strip(), None
        elif line.startswith("### "):
            sub = line[4:].strip()
        if sec != "Delivery status":
            continue
        if sub is None and line.startswith("|") and not re.match(r"^\|[\s|:-]+\|\s*$", line) \
                and not line.startswith("| Wave"):
            idx.append(i)
        elif line.startswith("- [#"):
            idx.append(i)
    return idx


def identity(row):
    m = re.match(r"- \[#(\d+)\]", row)
    if m:
        return "L" + m.group(1)
    return "T" + "|".join(c.strip() for c in row.strip("|").split("|")[:2])[:120]


def merge_file(ours, base, theirs):
    with tempfile.TemporaryDirectory() as d:
        for name, text in (("a", ours), ("o", base), ("b", theirs)):
            with open(f"{d}/{name}", "w") as fh:
                fh.write("\n".join(text))
        return subprocess.run(["git", "merge-file", "-p", f"{d}/a", f"{d}/o", f"{d}/b"],
                              capture_output=True, text=True).returncode


def sync_merges(label, number, tip, base):
    for s in out("rev-list", "--merges", f"{base}..{tip}").split():
        p1, p2 = out("rev-parse", f"{s}^1", f"{s}^2").split()
        if p2 in FIRST_PARENT:
            branch, main = p1, p2
        elif p1 in FIRST_PARENT:
            branch, main = p2, p1
        else:
            continue
        r = git("merge-tree", "--write-tree", "--name-only", branch, main)
        conflicted = r.stdout.split("\n\n")[0].split("\n")[1:]
        if r.returncode == 1 and any(p in conflicted for p in PLAN_PATHS):
            yield label, number, s, branch, main


def replay(number, branch, main):
    base = out("merge-base", branch, main)
    O, A, B = (out("show", f"{c}:{plan_path(c)}").split("\n") for c in (base, branch, main))
    known = {identity(O[i]) for i in row_lines(O)}
    introduced = {}
    for mc in reversed(out("rev-list", "--first-parent", f"{base}..{main}").split()):
        m = re.search(r"#(\d+)", out("log", "-1", "--format=%s", mc))
        for d in out("diff", f"{mc}^1", mc, "--", plan_path(mc)).split("\n"):
            if d.startswith("+") and not d.startswith("+++"):
                introduced.setdefault(d[1:], int(m.group(1)) if m else -1)

    def strip(lines, owner):
        rows, keep, files = set(row_lines(lines)), [], {}
        for i, line in enumerate(lines):
            if i in rows and identity(line) not in known:
                files.setdefault(owner(line), []).append(line)
            else:
                keep.append(line)
        return keep, files

    A2, fa = strip(A, lambda line: number)
    B2, fb = strip(B, lambda line: introduced.get(line, -1))
    collisions = [k for k in fa if k in fb and fa[k] != fb[k]]
    return merge_file(A, O, B), merge_file(A2, O, B2), sorted(fa), sorted(fb), collisions


def main():
    targets = []
    for m in out("rev-list", "--first-parent", "--merges", f"--since={SINCE}", "origin/main").split():
        n = re.search(r"#(\d+)", out("log", "-1", "--format=%s", m))
        if n:
            targets.append((f"#{n.group(1)} merged", int(n.group(1)), f"{m}^2", f"{m}^1"))
    for ref in sys.argv[1:]:
        n = re.search(r"(\d+)", ref)
        targets.append((f"{ref} open", int(n.group(1)) if n else -1, ref, "origin/main"))
    pairs = as_is = files = 0
    for label, number, tip, base in targets:
        for label, number, s, branch, main_parent in sync_merges(label, number, tip, base):
            rc_as_is, rc_files, fa, fb, coll = replay(number, branch, main_parent)
            pairs += 1
            as_is += rc_as_is != 0
            files += bool(rc_files or coll)
            print(f"{label:<14} {s[:7]} as-is rc={rc_as_is} files rc={rc_files} "
                  f"ours={fa} theirs={fb} collisions={coll}")
    print(f"PAIRS: {pairs} plan-file conflicts; as-is {as_is} conflicting (null control); "
          f"one file per pull request {files} conflicting")
    return 0 if pairs and as_is == pairs and files == 0 else 1


def self_test() -> int:
    """A historical commit still has the old path. A reader of only the new
    path misses it; plan_path returns the old one. When HEAD has the move,
    plan_path returns the new one.

    The historical commit is derived, never carried: the newest commit on the
    main history that touched the old path is its deletion (`bc0f17ddb`, the
    lift), so its parent still carries it. Reading origin/main itself for that
    arm was true only until the lift merged, and has been red since."""
    tip = out("rev-parse", "origin/main") or out("rev-parse", "HEAD")
    new, old = PLAN_PATHS
    deleted = out("log", "-1", "--format=%H", tip, "--", old)
    hist = out("rev-parse", f"{deleted}~1") if deleted else ""
    if (not hist or git("cat-file", "-e", f"{hist}:{new}").returncode == 0
            or git("cat-file", "-e", f"{hist}:{old}").returncode != 0
            or plan_path(hist) != old):
        print(f"FAIL: no commit on {tip[:7]}'s history still resolves at the old plan path")
        return 1
    print(f"  ok   plan_path({hist[:7]})={plan_path(hist)}; a new-path-only read misses it")
    head = out("rev-parse", "HEAD")
    if git("cat-file", "-e", f"{head}:{new}").returncode == 0:
        if plan_path(head) != new:
            print(f"FAIL: HEAD has {new} and plan_path returned {plan_path(head)}")
            return 1
        print(f"  ok   plan_path(HEAD)={new}")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    sys.exit(main())
