#!/usr/bin/env python3
"""prepr.sh's receipt: what a passing run measured, and what that covers at a later head.

WHY THIS EXISTS. The owner's rulings (dev/programme/RULINGS.md, 2026-11-04 and 2026-11-15) are
that a fixer's prepr is not repeated at the opening and that an opener or a relay update runs
scoped at most. The `Prepr:` trailer proved a run by commit sha, so a clean merge of main, a
second clone or a conflict resolution lost it and the code lane ran again (R11-INSTR-prepr-once).
A receipt is keyed by the TREE prepr measured, so it survives all three; this module is the one
reader of coverage and the one owner of how a push carries a receipt.

A receipt is a parentless commit R over the empty tree whose trailers say what ran:
`Prepr-key` (HEAD^{tree} at the run's start), `Prepr-lanes`, `Prepr-run` and `Prepr-wall-s`.
Its ref is `refs/prepr-receipts/<T>-<lanes>-<R>`: in the clone's shared ref store, so every
worktree sees it and gc keeps R; unique per receipt, so a publish only ever creates a ref.
The lane token's alphabet ([a-z] words joined by `.`; ref_privacy refuses a `+`) has no `-`, and a name parses only anchored on both 40-hex ends, so
the prototype's two-part `<sha>-code+closures` names are never candidates.

  write    prepr.sh, on a passing run over a clean, unmoved tree: the receipt and its local ref
  cover    prepr.sh, before its code lane: covered (rc 0), uncovered paths (rc 1), none (rc 2)
  publish  the refspec a push carries: the covering receipt when origin's listing lacks it
  push     body_push.sh and app_push.sh: a push carrying that refspec, atomically; a refused
           receipt costs the receipt, never the branch push
  --self-test

Invariants: a receipt never covers a path it did not measure; one without the code lane covers
no code; a deleted or unpublished receipt costs one re-run of the code lane, never a wrong skip.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

NS = "refs/prepr-receipts/"
NAME_RE = re.compile(r"^([0-9a-f]{40})-([a-z]+(?:\.[a-z]+)*)-([0-9a-f]{40})$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CODE_LANE = "code"
MAX_TREES = 64  # the trees of BASE..H a receipt may sit at, nearest first
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
ROW_ENV = "PREPR_RECEIPT_ROW"  # the pull request's own delivery row, which no lane measures


def git(cwd: str, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr.strip()[:160]}")
    return r.stdout if r.returncode == 0 else ""


def parse(name: str):
    """A ref name (with or without the namespace) -> (tree, lanes, receipt) or None."""
    m = NAME_RE.match(name[len(NS):] if name.startswith(NS) else name)
    return (m.group(1), tuple(m.group(2).split(".")), m.group(3)) if m else None


def local_receipts(cwd: str) -> dict:
    """tree -> [(lanes, refname)], each ref's R checked to carry its own Prepr-key."""
    out: dict = {}
    for line in git(cwd, "for-each-ref", "--format=%(refname) %(objectname)", NS, check=False).splitlines():
        ref, _, obj = line.partition(" ")
        p = parse(ref)
        if not p or p[2] != obj:
            continue
        key = git(cwd, "log", "-1", "--format=%(trailers:key=Prepr-key,valueonly)", obj, check=False).strip()
        if key == p[0]:
            out.setdefault(p[0], []).append((p[1], ref))
    return out


def remote_receipts(cwd: str, remote: str):
    """tree -> [(lanes, refname)] from ONE listing of origin, or None when it is unreadable."""
    r = subprocess.run(["git", "-C", cwd, "ls-remote", remote, NS + "*"], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    out: dict = {}
    for line in r.stdout.splitlines():
        ref = line.split("\t")[-1]
        p = parse(ref)
        if p:
            out.setdefault(p[0], []).append((p[1], ref))
    return out


def legacy_receipts(cwd: str, remote: str, topic: str) -> dict:
    """The legacy `Prepr: <sha> <tree>` trailer on handoff-body/<topic>, as a source only."""
    if not topic:
        return {}
    ref = f"refs/heads/handoff-body/{topic}"
    if subprocess.run(["git", "-C", cwd, "fetch", "-q", remote, ref], capture_output=True).returncode != 0:
        return {}
    tr = git(cwd, "log", "-1", "--format=%(trailers:key=Prepr,valueonly)", "FETCH_HEAD", check=False)
    out: dict = {}
    for line in tr.splitlines():
        f = line.split()
        if len(f) == 2 and SHA_RE.match(f[0]) and SHA_RE.match(f[1]) \
                and git(cwd, "rev-parse", "-q", "--verify", f[0] + "^{tree}", check=False).strip() == f[1]:
            out.setdefault(f[1], []).append(((CODE_LANE,), f"legacy:{f[0]}"))
    return out


def candidate_trees(cwd: str, head: str, base: str) -> list:
    """The trees of base..head, all parents, nearest first, at most MAX_TREES; head's own first."""
    trees = [git(cwd, "rev-parse", head + "^{tree}").strip()]
    for t in git(cwd, "log", "--topo-order", f"--max-count={MAX_TREES}", "--format=%T", head, "^" + base,
                 check=False).split():
        if t not in trees:
            trees.append(t)
    return trees[:MAX_TREES]


def nearest(trees: list, sources: list):
    """The nearest tree holding a receipt with the code lane -> (tree, lanes, ref, source) or None."""
    for t in trees:
        for name, src in sources:
            for lanes, ref in (src or {}).get(t, []):
                if CODE_LANE in lanes:
                    return t, lanes, ref, name
    return None


def topic_of(cwd: str) -> str:
    br = git(cwd, "rev-parse", "--abbrev-ref", "HEAD", check=False).strip()
    return br[len("fix/"):] if br.startswith("fix/") else ""


def cover(cwd: str, head: str = "HEAD", remote: str = "origin", main: str = "", topic=None,
          row: str = "") -> tuple:
    """-> (rc, line, uncovered paths). rc 0 covered, 1 uncovered, 2 none (the line says why)."""
    main = main or f"refs/remotes/{remote}/main"
    h = git(cwd, "rev-parse", head).strip()
    base = git(cwd, "merge-base", h, main, check=False).strip()
    if not base:
        return 2, "RECEIPT: none: main-off-chain", []
    if base not in git(cwd, "rev-list", "--first-parent", main, check=False).split():
        return 2, "RECEIPT: none: main-off-chain", []
    trees = candidate_trees(cwd, h, base)
    loc = local_receipts(cwd)
    rem = remote_receipts(cwd, remote)
    leg = legacy_receipts(cwd, remote, topic_of(cwd) if topic is None else topic)
    hit = nearest(trees, [("local", loc), ("origin", rem), ("legacy", leg)])
    if not hit:
        anywhere = set(loc) | set(rem or {}) | set(leg)
        why = "code-lane-absent" if anywhere & set(trees) else (
            "not-ancestor" if anywhere and rem is not None else "no-receipt")
        return 2, f"RECEIPT: none: {why}", []
    t, lanes, ref, src = hit
    # U: a path the receipt did not measure (H differs from T) that main did not bring (H differs from M).
    from_t = set(git(cwd, "diff", "--no-renames", "--name-only", t, h).split("\n")) - {""}
    from_m = set(git(cwd, "diff", "--no-renames", "--name-only", base, h).split("\n")) - {""}
    u = sorted((from_t & from_m) - ({row} if row else set()))
    caller = src if src != "local" else "local"
    if not u:
        return 0, f"RECEIPT: covered by {t[:12]} ({caller}, {'.'.join(lanes)})", []
    return 1, f"RECEIPT: uncovered {len(u)} path(s): {' '.join(u[:3])}", u


def publish(cwd: str, head: str = "HEAD", remote: str = "origin", main: str = "") -> str:
    """The refspec of the covering receipt, local or new, when origin's listing lacks one at its tree."""
    loc = local_receipts(cwd)
    if not loc:  # a clone holding no receipt publishes nothing, and reads nothing more
        return ""
    main = main or f"refs/remotes/{remote}/main"
    h = git(cwd, "rev-parse", head).strip()
    base = git(cwd, "merge-base", h, main, check=False).strip() or h
    rem = remote_receipts(cwd, remote)
    if rem is None:
        rem = {}
    hit = nearest(candidate_trees(cwd, h, base), [("local", loc), ("origin", rem)])
    if not hit or hit[3] != "local":
        return ""
    if any(CODE_LANE in lanes for lanes, _ in rem.get(hit[0], [])):  # mut:listed
        return ""
    return f"{hit[2]}:{hit[2]}"


def write(cwd: str, tree: str, lanes: str, run: str, wall_s: int) -> str:
    """The receipt commit and its local ref -> the ref name."""
    if not SHA_RE.match(tree) or not re.fullmatch(r"[a-z]+(?:\.[a-z]+)*", lanes):
        raise ValueError(f"not a receipt: tree {tree!r}, lanes {lanes!r}")
    msg = (f"prepr receipt\n\nPrepr-key: {tree}\nPrepr-lanes: {lanes}\nPrepr-run: {run}\n"
           f"Prepr-wall-s: {int(wall_s)}\n")
    r = subprocess.run(["git", "-C", cwd, "-c", "user.name=prepr", "-c", "user.email=prepr@invalid",
                        "commit-tree", EMPTY_TREE, "-m", msg], capture_output=True, text=True, check=True)
    sha = r.stdout.strip()
    ref = f"{NS}{tree}-{lanes}-{sha}"
    git(cwd, "update-ref", ref, sha)
    return ref


def guard_refusal(cwd: str, ref: str):
    """ref_privacy's verdict on publishing this receipt ref and its commit message, or None."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit" / "seat"))
    import ref_privacy  # noqa: E402  the push guard every publishing pusher calls
    msg = git(cwd, "log", "-1", "--format=%B", ref, check=False)
    return ref_privacy.refusal(ref[len("refs/"):], messages=[(f"the receipt {ref[len(NS):][:12]}", msg)])


def push(cwd: str, cmd: list, head: str = "HEAD", remote: str = "origin") -> int:
    """Run a `... git ... push ...` command carrying the receipt refspec, --atomic; on a refusal,
    re-push without it. Returns the branch push's rc; prints `RECEIPT: ...` on stderr."""
    try:
        spec = publish(cwd, head, remote)
    except RuntimeError as e:
        spec = ""
        print(f"RECEIPT: not published: {e}", file=sys.stderr)
    if spec:  # the receipt's name and message, judged as any published commit is (#2310)
        why = guard_refusal(cwd, spec.split(":")[0])
        if why:
            print(f"RECEIPT: not published: {why}", file=sys.stderr)
            spec = ""
    if not spec:
        return subprocess.run(cmd).returncode
    i = cmd.index("push")
    r = subprocess.run(cmd[:i + 1] + ["--atomic"] + cmd[i + 1:] + [spec], capture_output=True, text=True)
    if r.returncode == 0:
        sys.stderr.write(r.stderr)
        print(f"RECEIPT: published {spec.split(':')[0][len(NS):][:12]}", file=sys.stderr)
        return 0
    rc = subprocess.run(cmd).returncode  # mut:bare
    if rc == 0:
        why = (r.stderr.strip().splitlines() or ["refused"])[-1][:200]
        print(f"RECEIPT: not published: {why}", file=sys.stderr)
    return rc


def self_test() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init

    fails: list = []
    n = [0]

    def check(name: str, got, want) -> None:
        n[0] += 1
        ok = got == want
        print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f" (got {got!r}, want {want!r})"))
        if not ok:
            fails.append(name)

    def sh(cwd: str, *a: str) -> str:
        return git(cwd, *a).strip()

    def commit(cwd: str, path: str, text: str, msg: str) -> str:
        Path(cwd, path).parent.mkdir(parents=True, exist_ok=True)
        Path(cwd, path).write_text(text)
        sh(cwd, "add", path)
        sh(cwd, "commit", "-qm", msg)
        return sh(cwd, "rev-parse", "HEAD")

    def rec(cwd: str, lanes: str = "code") -> str:
        return write(cwd, sh(cwd, "rev-parse", "HEAD^{tree}"), lanes, "caller=self-test", 1)

    def rc_of(cwd: str, **kw) -> int:
        return cover(cwd, **kw)[0]

    with throwaway_git_environ(), tempfile.TemporaryDirectory() as td:
        o, a, b = f"{td}/o.git", f"{td}/a", f"{td}/b"
        throwaway_git_init(o, "-q", "--bare", "-b", "main")
        throwaway_git_clone(o, a, "-q")
        commit(a, "src/x.py", "x = 1\n", "base")
        sh(a, "push", "-q", "origin", "HEAD:main")
        sh(a, "checkout", "-q", "-b", "fix/t")
        k = commit(a, "src/y.py", "y = 1\n", "the fix")
        sh(a, "push", "-q", "origin", "HEAD:refs/heads/fix/t")
        sh(a, "fetch", "-q", "origin")

        # (g) no receipt anywhere: the code lane runs.
        check("(g) no receipt: none, the code lane runs", cover(a)[1], "RECEIPT: none: no-receipt")
        # (f) a receipt without the code lane covers no code.
        rec(a, "closures")
        check("(f) a receipt without the code lane covers nothing", cover(a)[1], "RECEIPT: none: code-lane-absent")
        # (a) H == T.
        ref = rec(a)
        check("(a) a receipt at H's own tree covers it", rc_of(a), 0)
        check("(a) ... and names the tree and lanes", cover(a)[1], f"RECEIPT: covered by {sh(a, 'rev-parse', 'HEAD^{tree}')[:12]} (local, code)")
        # (h) the prototype's two-part name is never a candidate; a lane list of two parses.
        check("(h) a two-part legacy name does not parse", parse(NS + k + "-code+closures"), None)
        check("(h) a three-part name with two lanes parses", parse(NS + k + "-code.closures-" + k), (k, ("code", "closures"), k))
        # (e) one byte of production code past T: uncovered, that path alone (the brief's null control).
        commit(a, "src/y.py", "y = 2\n", "one byte")
        r = cover(a)
        check("(e) one byte of code past T is uncovered", (r[0], r[2]), (1, ["src/y.py"]))
        sh(a, "reset", "-q", "--hard", k)
        check("(e) null control: the same head without that byte is covered", rc_of(a), 0)
        # (d) row-only: the pull request's own delivery row is no lane's.
        commit(a, "dev/programme/delivery/7.md", "| #7 |\n", "row")
        check("(d) a row past T is uncovered without the row named", rc_of(a), 1)
        check("(d) ... and covered with it named", rc_of(a, row="dev/programme/delivery/7.md"), 0)
        sh(a, "reset", "-q", "--hard", k)

        # main moves; clone B (no local receipt) merges it cleanly past T.
        throwaway_git_clone(o, b, "-q")
        sh(b, "checkout", "-q", "main")
        commit(b, "src/m.py", "m = 1\n", "main moves")
        sh(b, "push", "-q", "origin", "main")
        sh(b, "checkout", "-q", "-b", "fix/t", "origin/fix/t")
        sh(b, "merge", "-q", "--no-edit", "origin/main")
        check("(b) second clone, no receipt published yet: none", cover(b)[1], "RECEIPT: none: no-receipt")
        # (p1) the push from A publishes the covering receipt, atomically with the branch.
        spec = publish(a)
        check("(p1) publish names A's local receipt while origin lacks it", spec, f"{ref}:{ref}")
        check("(p1) push carries it", push(a, ["git", "-C", a, "push", "-q", "origin", "HEAD:refs/heads/fix/t"]), 0)
        check("(p1) ... and origin lists it", bool(sh(o, "for-each-ref", ref)), True)
        check("(b) a clean merge of main past T, from a second clone, is covered by origin's copy", cover(b)[0], 0)
        # (p3) a tree origin already lists with the code lane adds no refspec.
        check("(p3) a listed receipt adds no refspec (mut:listed)", publish(a), "")
        # (p2) a second receipt at the same tree, a distinct R, publishes too.
        sh(a, "commit", "-q", "--allow-empty", "-m", "noop")  # the same tree, another commit
        ref2 = write(a, sh(a, "rev-parse", "HEAD^{tree}"), "code.closures", "caller=again", 2)
        r2 = subprocess.run(["git", "-C", a, "push", "-q", "--atomic", "origin", "HEAD:refs/heads/fix/t", f"{ref2}:{ref2}"],
                            capture_output=True).returncode
        check("(p2) a second receipt at one tree, a distinct R, is created beside the first", r2, 0)
        check("(p2) ... both names listed", bool(sh(o, "for-each-ref", ref)) and bool(sh(o, "for-each-ref", ref2)), True)
        sh(o, "update-ref", "-d", ref)
        sh(o, "update-ref", "-d", ref2)
        # (h2) a covered run publishes the covering receipt (not only a new one): A's HEAD is a merge
        # of main past T, with no receipt of its own, and origin lacks T's.
        sh(a, "fetch", "-q", "origin")
        sh(a, "merge", "-q", "--no-edit", "origin/main")
        check("(h2) A at a merge past T is covered by its local receipt", rc_of(a), 0)
        check("(h2) and the push publishes the covering receipt", push(a, ["git", "-C", a, "push", "-q", "origin", "HEAD:refs/heads/fix/t"]), 0)
        sh(b, "fetch", "-q", "origin")
        sh(b, "reset", "-q", "--hard", "origin/fix/t")
        check("(h2) clone B at the same head is covered from origin", cover(b)[1].split(" (")[1].split(",")[0], "origin")
        # (p4) a hook refusing the receipt namespace: the branch lands, the receipt is not published.
        hook = Path(o, "hooks", "pre-receive")
        hook.write_text("#!/bin/sh\nwhile read o n r; do case $r in refs/prepr-receipts/*) exit 1;; esac; done\n")
        hook.chmod(0o755)
        for x in (ref, ref2):
            git(o, "update-ref", "-d", x, check=False)
        commit(a, "src/z.py", "z = 1\n", "more")
        rec(a)
        check("(p4) a refused receipt costs the receipt, not the push (mut:bare)",
              push(a, ["git", "-C", a, "push", "-q", "origin", "HEAD:refs/heads/fix/t"]), 0)
        check("(p4) ... the branch landed", sh(o, "rev-parse", "refs/heads/fix/t"), sh(a, "rev-parse", "HEAD"))
        check("(p4) ... and no receipt did", sh(o, "for-each-ref", NS), "")
        # The guard: a receipt whose message would publish this host is never pushed; the branch is.
        commit(a, "src/z.py", "z = 9\n", "guarded")
        bad = write(a, sh(a, "rev-parse", "HEAD^{tree}"), "code", "caller=" + "/".join(["", "home", "alice", "x"]), 3)
        check("(guard) a receipt naming this host's home is refused by ref_privacy",
              guard_refusal(a, bad) is not None, True)
        check("(guard) null control: a plain receipt passes the guard",
              guard_refusal(a, write(a, sh(a, "rev-parse", "HEAD^{tree}"), "code", "caller=fixer", 3)), None)
        for x in (bad,):
            git(a, "update-ref", "-d", x, check=False)
        # (p5) a hook refusing the branch: the push fails.
        hook.write_text("#!/bin/sh\nexit 1\n")
        commit(a, "src/z.py", "z = 2\n", "more2")
        rec(a)
        check("(p5) a refused branch push is non-zero", push(a, ["git", "-C", a, "push", "-q", "origin", "HEAD:refs/heads/fix/t"]) != 0, True)
        hook.unlink()
        # (c) a conflict resolution: U is the resolved paths only.
        sh(a, "reset", "-q", "--hard", "origin/fix/t")
        ra = rec(a)
        sh(a, "push", "-q", "origin", f"{ra}:{ra}")
        sh(b, "checkout", "-q", "main")
        sh(b, "pull", "-q", "--no-rebase", "origin", "main")
        commit(b, "src/x.py", "x = 3\n", "main edits x")
        sh(b, "push", "-q", "origin", "main")
        sh(a, "checkout", "-q", "-B", "side", "HEAD")
        commit(a, "src/x.py", "x = 2\n", "branch edits x")
        ra = rec(a)
        sh(a, "fetch", "-q", "origin")
        subprocess.run(["git", "-C", a, "merge", "-q", "--no-edit", "origin/main"], capture_output=True)
        Path(a, "src/x.py").write_text("x = 23\n")
        sh(a, "add", "src/x.py")
        sh(a, "commit", "-qm", "resolved")
        r = cover(a, topic="")
        check("(c) a conflict resolution leaves only the resolved path uncovered", (r[0], r[2]), (1, ["src/x.py"]))
        # write refuses a name the parser would not read back.
        try:
            write(a, k, "code-x", "r", 0)
            check("write refuses a lane token holding '-'", "wrote", "refused")
        except ValueError:
            check("write refuses a lane token holding '-'", "refused", "refused")
        # Second fixture: the legacy trailer, local-ref validation, an unreadable remote, MAX_TREES.
        o2, c = f"{td}/o2.git", f"{td}/c"
        throwaway_git_init(o2, "-q", "--bare", "-b", "main")
        throwaway_git_clone(o2, c, "-q")
        commit(c, "src/x.py", "x = 1\n", "base")
        sh(c, "push", "-q", "origin", "HEAD:main")
        sh(c, "checkout", "-q", "-b", "fix/t2")
        h2 = commit(c, "src/y.py", "y = 1\n", "the fix")
        sh(c, "fetch", "-q", "origin")
        t2 = sh(c, "rev-parse", "HEAD^{tree}")
        base_t = sh(c, "rev-parse", "main^{tree}")

        def handoff(trailers: list) -> None:
            body = "handoff\n\n" + "".join(f"Prepr: {x}\n" for x in trailers)
            sha = sh(c, "-c", "user.name=t", "-c", "user.email=t@invalid", "commit-tree", EMPTY_TREE, "-m", body)
            sh(c, "push", "-q", "-f", "origin", f"{sha}:refs/heads/handoff-body/t2")

        try:
            git(c, "rev-parse", "--verify", "no-such-ref")
            check("git raises on a failing command", "returned", "raised")
        except RuntimeError:
            check("git raises on a failing command", "raised", "raised")
        check("legacy: no handoff-body ref is no source", legacy_receipts(c, "origin", "t2"), {})
        handoff([f"{h2} {t2}"])
        check("legacy: a valid trailer covers, source named legacy",
              cover(c, topic="t2")[1], f"RECEIPT: covered by {t2[:12]} (legacy, code)")
        check("legacy: fix/<topic> is the default topic", cover(c)[0], 0)
        check("legacy: no topic reads no handoff ref", cover(c, topic="")[1], "RECEIPT: none: no-receipt")
        check("legacy: an absent topic ref is no source", legacy_receipts(c, "origin", "nope"), {})
        handoff([f"{h2} {base_t}"])
        check("legacy: a trailer whose tree is not its sha's tree is ignored",
              cover(c, topic="t2")[1], "RECEIPT: none: no-receipt")
        handoff([h2])
        check("legacy: a one-field trailer is ignored", legacy_receipts(c, "origin", "t2"), {})
        handoff([f"{h2} {t2} {t2}"])
        check("legacy: a three-field trailer is ignored", legacy_receipts(c, "origin", "t2"), {})
        handoff([f"{'0' * 40} {t2}", f"{h2} {t2}"])
        check("legacy: two trailers, an unknown sha then a valid one, yield the valid one",
              legacy_receipts(c, "origin", "t2"), {t2: [(("code",), f"legacy:{h2}")]})
        # local receipts: a ref's name must match its object, and the object its own Prepr-key.
        r_other = write(c, base_t, "code", "caller=x", 1)
        sha_other = r_other.rsplit("-", 1)[1]
        sh(c, "update-ref", "-d", r_other)
        for name, obj, why in ((f"{NS}{t2}-code-{sha_other}", sha_other, "a Prepr-key differing from its tree"),
                               (f"{NS}{base_t}-code-{'1' * 40}", sha_other, "a name whose R is not its object")):
            sh(c, "update-ref", name, obj)
            check(f"local: a ref with {why} is no candidate", local_receipts(c), {})
            sh(c, "update-ref", "-d", name)
        # an unreadable remote
        check("remote: an unreadable remote lists None", remote_receipts(c, f"{td}/missing.git"), None)
        check("remote: a readable one with no receipts lists {}", remote_receipts(c, "origin"), {})
        rc2 = rec(c)
        check("publish: an unreadable remote still publishes the local receipt",
              publish(c, remote=f"{td}/missing.git", main="refs/remotes/origin/main"), f"{rc2}:{rc2}")
        sh(c, "update-ref", "-d", rc2)
        write(c, base_t, "code", "caller=y", 1)
        check("cover: a receipt outside base..H, readable origin: not-ancestor",
              cover(c, topic="")[1], "RECEIPT: none: not-ancestor")
        check("cover: ... an unreadable remote cannot say not-ancestor",
              cover(c, remote=f"{td}/missing.git", main="refs/remotes/origin/main", topic="")[1],
              "RECEIPT: none: no-receipt")
        # MAX_TREES: the 64th nearest tree is a candidate, the 65th is not.
        for x in sh(c, "for-each-ref", "--format=%(refname)", NS).split():
            sh(c, "update-ref", "-d", x)
        sh(c, "checkout", "-q", "-B", "long", "main")
        tr = []
        for i in range(65):
            commit(c, "f.txt", f"{i}\n", f"c{i}")
            tr.append(sh(c, "rev-parse", "HEAD^{tree}"))
        ct = candidate_trees(c, "HEAD", "main")
        check("candidate_trees: at most MAX_TREES, head's tree first", (len(ct), ct[0]), (64, tr[-1]))
        write(c, tr[0], "code", "caller=z", 1)
        check("MAX_TREES: a receipt at the 65th tree is no candidate", rc_of(c, topic=""), 2)
        write(c, tr[1], "code", "caller=z", 1)
        check("MAX_TREES: a receipt at the 64th tree is", rc_of(c, topic=""), 1)
    print(f"prepr_receipt self-test: {n[0]} checks, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(prog="prepr_receipt.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cover")
    c.add_argument("--uncovered", help="write the uncovered paths here, one per line")
    c.add_argument("--topic", help="the handoff-body/<topic> holding a legacy Prepr: trailer (default: fix/<topic>)")
    sub.add_parser("publish")
    w = sub.add_parser("write")
    w.add_argument("--tree", required=True)
    w.add_argument("--lanes", required=True)
    w.add_argument("--run", default="")
    w.add_argument("--wall-s", type=int, default=0)
    p = sub.add_parser("push")
    p.add_argument("--worktree", required=True)
    p.add_argument("--head", default="HEAD")
    p.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    cwd = os.getcwd()
    try:
        if a.cmd == "cover":
            rc, line, u = cover(cwd, topic=a.topic, row=os.environ.get(ROW_ENV, ""))
            if a.uncovered:
                Path(a.uncovered).write_text("".join(p + "\n" for p in u))
            print(line)
            return rc
        if a.cmd == "publish":
            print(publish(cwd))
            return 0
        if a.cmd == "write":
            print(write(cwd, a.tree, a.lanes, a.run, a.wall_s))
            return 0
        cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
        return push(a.worktree, cmd, a.head)
    except (RuntimeError, ValueError, subprocess.CalledProcessError) as e:
        print(f"RECEIPT: none: unreadable ({e})" if a.cmd == "cover" else f"prepr_receipt: {e}", file=sys.stderr)
        return 2 if a.cmd == "cover" else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
