#!/usr/bin/env python3
"""Read what a push publishes, and refuse it when the content would publish this host or a credential.

    python3 -I tools/audit/seat/content_guard.py -C <repo> --head <rev> [--tree <tree>] [--over <base>] [--strict]
    python3 -I tools/audit/seat/content_guard.py --pre-push <remote> <url>     (git's pre-push hook, ref lines on stdin)
    python3 -I tools/audit/seat/content_guard.py --install [-C <repo>]         (write that hook into this clone)
    python3 -I tools/audit/seat/content_guard.py --self-test

ref_privacy.py's `guard` judges a ref's name, its commits' messages and their identities. This judges what the commits hold,
and `guard --commits` calls it, so each path that pushes through the guard is read here too.

WHAT IT READS: every blob that <head>'s commits, or <tree>, hold and <base> (default origin/main) does not. A line that a later
commit takes out is still seen, and so is the name of each file one of those commits adds, whatever the file holds. Another branch that holds a commit clears nothing: nobody may have judged it there. A line
main holds in any file is public already and is not charged. A gzip blob is judged decompressed.

THE HOOK judges a push no script of ours makes: a `git push` typed in a cloud seat or here. It charges only what the push
adds: the names of the refs it writes, blobs and commit messages no ref of that remote holds, and in them lines that the commits the push builds on do not
hold in the same file. .claude/hooks/session-start.sh installs it in each clone, as it does the merge drivers. `--no-verify`
and a push through the GitHub API pass it by; origin_scan.py reads what arrived.

CLASSES: ref_privacy.py's, and
  credential   a private key block, a known token prefix, or a quoted value given to a key, token, secret or password
and under --strict, for a push that no pull request's checks will read:
  email        an address outside GitHub's noreply domain, the reserved example domains and noreply@
  archive      a zip, xz, bzip2, zstd or 7z blob, whose text is not read

Exit 0 when nothing is refused; 1 with one `CONTENT <class> <path> <distinct lines>` line each, never the matched text; 2 when
the content could not be read, which a caller treats as refused.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
#: Only main clears a commit. Another remote branch holding it is no proof that it was judged.
BASE = "refs/remotes/origin/main"
CHUNK = 400
EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})(?![\w-])")
EMAIL_OK = re.compile(r"(?:^|\.)(?:users\.noreply\.github\.com|example(?:\.(?:com|org|net))?|invalid|test)$", re.I)
EMAIL_FIXED = ("git@github.com", "noreply@", "no-reply@")
CREDENTIAL = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY|(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{20}|github_pat_[A-Za-z0-9_]{20}|sk-[A-Za-z0-9_-]{20}"
    r"|AKIA[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{30}|xox[abprs]-[A-Za-z0-9-]{10}|eyJ[A-Za-z0-9_-]{16,}\.eyJ)"
    r"|(?:api[_-]?key|token|secret|password)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9_/+=-]{20,}[\"']", re.I)
#: A quoted value that says it is made up, as a test's does, and a path whose account is an ellipsis: neither is anybody's.
MADE_UP = re.compile(r"[\"'](?:syn|synthetic|fake|dummy|example|sample|placeholder|test|mock|stub|x{4}|your)", re.I)
ELLIPSIS = re.compile(r"/(?:Users|home|var/folders)/(?:\.{3}|\u2026)")
ARCHIVE = (b"PK\x03\x04", b"\xfd7zXZ\x00", b"BZh", b"\x28\xb5\x2f\xfd", b"7z\xbc\xaf")


class Unread(Exception):
    pass


def git(repo: str, *a: str) -> bytes:
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True)
    if r.returncode:
        raise Unread(f"git {a[0]} rc={r.returncode}")
    return r.stdout


def text_of(raw: bytes) -> str:
    return raw.decode("utf-8", "replace") + ("" if b"\x00" not in raw else "\n" + raw.replace(b"\x00", b"").decode("latin-1"))


def new_blobs(repo: str, tree: str | None, head: str, base: str | None) -> list[tuple[str, bytes]]:
    """(path, bytes) of each blob reachable from <head> or in <tree> that <base> does not reach."""
    return read_new(repo, tree, [head], [base] if base else [])[0]


def read_new(repo: str, tree: str | None, heads: list[str], known: list[str], messages: bool = False):
    """([(path, bytes)], [commit]): what <heads> or <tree> hold and <known> does not, and the known commits they build on.
    With <messages>, each new commit's or tag's message too, under the path `commit <sha8>`."""
    want: dict[str, str] = {}
    built_on = []
    revs = "\n".join([*heads, "--not", *known] if known else heads) + "\n"
    r = subprocess.run(["git", "-C", repo, "rev-list", "--objects", "--boundary", "--stdin"], input=revs.encode(), capture_output=True)
    if r.returncode:
        raise Unread(f"git rev-list rc={r.returncode}")
    for ln in r.stdout.decode("utf-8", "replace").splitlines():
        sha, _, path = ln.partition(" ")
        if sha.startswith("-"):
            built_on.append(sha[1:])
        elif path or messages:
            want.setdefault(sha, path)
    names = added_names(repo, revs)
    raw = git(repo, "diff", "--raw", "--no-abbrev", "--no-renames", heads[0], tree) if tree else b""
    for ln in raw.decode("utf-8", "replace").splitlines():
        m = re.match(r":\d+ (\d+) \w+ (\w+) ([AMT])\t(.*)", ln)
        if m and m[3] == "A":
            names.append(m[4])
        if m and m[1] != "160000":
            want.setdefault(m[2], m[4])
    r = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="\n".join(want).encode() + b"\n" * bool(want),
                       capture_output=True)
    if r.returncode:
        raise Unread("git cat-file")
    out, at, raw = [], 0, r.stdout
    for sha, path in want.items():
        end = raw.index(b"\n", at)
        kind, *size = raw[at:end].split()[1:]
        if kind == b"missing":
            raise Unread("an object is missing")
        at = end + 1 + int(size[0]) + 1
        if kind == b"blob":
            out.append((path or "(blob)", raw[end + 1:at - 1]))
        elif messages and kind in (b"commit", b"tag"):  # the headers' identities are ref_privacy.py's own arm
            out.append((f"{kind.decode()} {sha[:8]}", raw[end + 1:at - 1].partition(b"\n\n")[2]))
    judged = {path for path, _ in out}
    return out + [(n, b"") for n in dict.fromkeys(names) if n not in judged], built_on


def added_names(repo: str, revs: str) -> list[str]:
    """Each path a commit of <revs> (rev-list's stdin) holds and none of its parents does. A blob is listed once, under one
    path, and not at all when it is known: a second name of it, an empty file and a rename are seen only here."""
    new = subprocess.run(["git", "-C", repo, "rev-list", "--stdin"], input=revs.encode(), capture_output=True)
    diff = subprocess.run(["git", "-C", repo, "diff-tree", "--stdin", "--no-commit-id", "-r", "--root", "-c", "--no-renames", "--raw", "-z"],
                          input=new.stdout, capture_output=True)
    if new.returncode or diff.returncode:
        raise Unread(f"git {'rev-list' if new.returncode else 'diff-tree'} rc={new.returncode or diff.returncode}")
    part = iter(diff.stdout.decode("utf-8", "replace").split("\0"))
    return [path for head, path in zip(part, part) if set(head.rsplit(" ", 1)[-1]) == {"A"}]


def on_main(repo: str, lines: list[str], paths: list[str] | None = None) -> set[str]:
    """Those of `lines` that main holds exactly, in any file: published already, a move or an old file's stock.
    NUL-bearing lines cannot be passed via `git grep -f -`, so they stay unexcused (fail-closed) rather than
    aborting the scan with no path; CRLF endings are stripped before matching both directions."""
    ask = [ln for ln in lines if ln.strip() and "\x00" not in ln]
    if not ask:
        return set()
    ask_bytes = {ln: ln.rstrip("\r").encode("utf-8", "replace") for ln in ask}
    r = subprocess.run(["git", "-C", repo, "grep", "-hF", "--text", "-f", "-", BASE], capture_output=True,
                       input=b"\n".join(dict.fromkeys(ask_bytes.values())))
    if r.returncode not in (0, 1):
        where = f" ({', '.join(sorted(set(paths)))})" if paths else ""
        raise Unread(f"git grep{where}")
    have = {raw.rstrip(b"\r") for raw in r.stdout.split(b"\n")}
    return {ln for ln, b in ask_bytes.items() if b in have}


def classes(line: str, ident, strict: bool) -> list[str]:
    import ref_privacy
    # The tool directory under `~` in a file names no user and no host; the full path does, and its own class refuses it
    out = [c for c in ref_privacy.leaks(ELLIPSIS.sub("/", line), ident) if c != "local-tool-path"]
    if strict and any(not m[0].lower().startswith(EMAIL_FIXED) and not EMAIL_OK.search(m[1]) for m in EMAIL.finditer(line)):
        out.append("email")
    if any(not MADE_UP.search(m[0]) for m in CREDENTIAL.finditer(line)):
        out.append("credential")
    return out


def judge(repo: str, tree: str | None, head: str, ident, base: str | None = BASE, strict: bool = True) -> Counter:
    if base:
        git(repo, "rev-parse", "--verify", "--quiet", base + "^{commit}")
    return charge(repo, new_blobs(repo, tree, head, base), ident, strict, bool(base))


def judge_push(repo: str, heads: list[str], known: list[str], ident, strict: bool = False) -> Counter:
    """What a push of <heads> adds to a remote that already holds <known>."""
    blobs, built_on = read_new(repo, None, heads, known, messages=True)
    main = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", BASE + "^{commit}"], capture_output=True).returncode == 0
    return charge(repo, blobs, ident, strict, main, built_on)


def held_before(repo: str, commits: list[str], path: str) -> set[str]:
    """The lines <path> had at the commits a push builds on."""
    old: set[str] = set()
    for c in commits[:40]:
        r = subprocess.run(["git", "-C", repo, "cat-file", "blob", f"{c}:{path}"], capture_output=True)
        if r.returncode == 0:
            old |= set(text_of(r.stdout).splitlines())
    return old


def charge(repo: str, blobs, ident, strict: bool, main: bool, built_on=()) -> Counter:
    hits: Counter = Counter()
    lines: list[tuple[str, str]] = []
    for path, raw in blobs:
        lines.append((path, path))
        if raw.startswith(ARCHIVE):
            hits["archive", path] += strict
        elif raw[:2] == b"\x1f\x8b":
            import gzip
            try:
                raw = gzip.decompress(raw)
            except (OSError, EOFError):
                hits["archive", path] += strict
        lines += [(path, ln) for ln in text_of(raw).splitlines()]
    lines = list({ln: (path, ln) for path, ln in reversed(lines)}.values())  # each text once: versions of a file repeat it
    found = []
    for i in range(0, len(lines), CHUNK):  # a clean chunk is judged once, only a refused one line by line
        part = lines[i:i + CHUNK]
        if classes("\n".join(ln for _, ln in part), ident, strict):
            found += [(path, ln, got) for path, ln in part if (got := classes(ln, ident, strict))]
    before = {path: held_before(repo, built_on, path) for path in {p for p, _, _ in found}} if built_on else {}
    found = [x for x in found if x[1] not in before.get(x[0], ())]
    known = on_main(repo, [ln for _, ln, _ in found], [p for p, _, _ in found]) if main else set()  # the slow question, asked for what is left
    for path, ln, got in found:
        if ln not in known:
            for c in got:
                hits[c, path] += 1
    return +hits


def refusal(repo: str, head: str, *, tree: str | None = None, over: str | None = None, strict: bool = False, ident=None) -> list[str]:
    """One `CONTENT ...` line per class and path the push must not publish; [] when it may go. For the callers in python,
    and `ref_privacy.py guard --commits`. Without <over>, origin/main is the base; a repository that has none is read whole."""
    import ref_privacy as rp
    has_main = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", BASE + "^{commit}"], capture_output=True).returncode == 0
    ident = ident or rp.Identity.of_host()
    try:
        hits = judge(repo, tree, head, ident, over or (BASE if has_main else None), strict)
    except (Unread, OSError, ValueError, IndexError) as e:
        return [f"CONTENT unreadable {e if isinstance(e, Unread) else e.__class__.__name__}"]
    return named(hits, ident)


def pushed(repo: str, heads: list[str], known: list[str], strict: bool = False) -> list[str]:
    """What a push of <heads> adds to a remote that holds <known>, one `CONTENT ...` line each; [] when it may go."""
    import ref_privacy as rp
    ident = rp.Identity.of_host()
    try:
        return named(judge_push(repo, heads, known, ident, strict), ident)
    except (Unread, OSError, ValueError, IndexError) as e:
        return [f"CONTENT unreadable {e if isinstance(e, Unread) else e.__class__.__name__}"]


def named(hits: Counter, ident) -> list[str]:
    """One line per class and path, a path that is itself refused withheld."""
    import ref_privacy as rp
    return [f"CONTENT {c} {'(name withheld)' if rp.leaks(path, ident) else path} {n}" for (c, path), n in sorted(hits.items())]


ZERO = re.compile(r"^0+$")
HOOK = """#!/bin/sh
# installed by tools/audit/seat/content_guard.py --install: refuses a push whose content names a host or holds a credential
top=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
at=tools/audit/seat
[ ! -f "$top/$at/content_guard.py" ] || exec python3 -I "$top/$at/content_guard.py" --pre-push "$@"
# A checkout older than the guard: main's own copy judges.
d=$(mktemp -d) || exit 1
trap 'rm -rf "$d"' EXIT
mkdir -p "$d/$at" || exit 1
for f in content_guard.py ref_privacy.py; do
  git show "refs/remotes/origin/main:$at/$f" > "$d/$at/$f" 2>/dev/null \\
    || { echo "pre-push: neither this checkout nor origin/main has the content guard; nothing was judged" >&2; exit 0; }
done
python3 -I "$d/$at/content_guard.py" --pre-push "$@"
"""


def tracked(repo: str, remote: str) -> list[str]:
    """The commits known to be on the remote: those one of its branches is at now, as far as a ref here holds them, with what
    lies under them. A tracking ref alone vouches for nothing: its branch may be gone, or rebuilt without the commit it still
    names. Main is the one exception, since it is never rewritten: an older tip of it is still published."""
    now = dict(ln.split("\t")[::-1] for ln in git(repo, "ls-remote", "--heads", remote).decode("utf-8", "replace").splitlines())
    known = set(now.values()) & set(git(repo, "for-each-ref", "--format=%(objectname)").decode().split())
    main = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/{remote}/main"], capture_output=True, text=True)
    return sorted(known | ({main.stdout.strip()} if main.returncode == 0 and "refs/heads/main" in now else set()))


def pre_push(remote: str, repo: str = ".") -> int:
    """git's pre-push contract: `<local ref> <local sha> <remote ref> <remote sha>` lines on stdin; not 0 stops the push."""
    rows = [ln.split() for ln in sys.stdin.read().splitlines() if ln.strip()]
    heads = [r[1] for r in rows if len(r) == 4 and not ZERO.match(r[1])]
    if not heads:
        return 0
    import ref_privacy as rp
    ident = rp.Identity.of_host()
    bad = [f"REF-NAME {c} (name withheld)" for r in rows if len(r) == 4 and not ZERO.match(r[1]) for c in rp.leaks(r[2], ident)]
    if bad:  # a deletion is let through: it is how such a ref goes away
        print("\n".join([*bad, "pre-push: refused. The name of a ref is published as its content is: push to another name."]), file=sys.stderr)
        return 1
    try:
        known = tracked(repo, remote)
        have = [r[3] for r in rows if len(r) == 4 and not ZERO.match(r[3])
                and subprocess.run(["git", "-C", repo, "cat-file", "-e", r[3] + "^{commit}"], capture_output=True).returncode == 0]
        out = pushed(repo, heads, [*known, *have])
    except (Unread, OSError, ValueError) as e:
        out = [f"CONTENT unreadable {e if isinstance(e, Unread) else e.__class__.__name__}"]
    if out:
        print("\n".join([*out, "pre-push: refused. Take those lines out of every commit this push adds (rebuild them, a commit on top "
                         "still publishes the first), then push again."]), file=sys.stderr)
    return 1 if out else 0


def install(repo: str) -> int:
    hook = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-path", "hooks/pre-push").decode().strip())
    if hook.exists() and "content_guard.py --install" not in hook.read_text(errors="replace"):
        print(f"content_guard: REFUSE: {hook.name} exists and is not ours; nothing is installed", file=sys.stderr)
        return 1
    if not hook.exists() or hook.read_text() != HOOK:
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_text(HOOK)
    hook.chmod(0o755)
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] == ["--pre-push"]:
        return pre_push(argv[1] if len(argv) > 1 else "origin")
    if argv[:1] == ["--install"]:
        return install(argv[2] if argv[1:2] == ["-C"] else ".")
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("-C", dest="repo", default=".")
    ap.add_argument("--head", required=True)
    ap.add_argument("--tree")
    ap.add_argument("--over")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    out = refusal(a.repo, a.head, tree=a.tree, over=a.over, strict=a.strict)
    print("\n".join(out)) if out else None
    return 0 if not out else 2 if out[0].startswith("CONTENT unreadable") else 1


def self_test() -> int:
    """Each class planted alone is refused and the same tree without it passes. Shapes are built here, never spelled."""
    import gzip
    import tempfile
    import ref_privacy
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init
    ident = ref_privacy.Identity.made({"/Users/" + "somebody"}, {"somebody"}, 501)
    bad = 0

    def ok(name, got, want):
        nonlocal bad
        good = got == want
        bad += not good
        print(f"{'PASS' if good else 'FAIL'} {name}" + ("" if good else f": {got!r}, expected {want!r}"))

    with tempfile.TemporaryDirectory() as d:
        env = throwaway_git_init(d, "-q", "-b", "main")

        def g(*a):
            return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, check=True, env=env).stdout.strip()

        def put(name, data):
            Path(d, name).write_bytes(data if isinstance(data, bytes) else data.encode())

        def seen():
            g("add", "-A")
            return {c for c, _ in judge(d, g("write-tree"), "HEAD", ident)}

        put("old", "/Users/" + "somebody/kept\n")
        g("add", "-A")
        g("commit", "-qm", "base")
        g("update-ref", "refs/remotes/origin/main", "HEAD")
        put("a", "plain text, git@github.com, me@example.com, uses: actions/checkout@v4\n")
        ok("clean tree passes", seen(), set())
        put("p", "du -sh ~/.cl" + "aude/projects\n")
        ok("a tool directory under ~ names nobody and passes", seen(), set())
        put("p", "token = 'SYNTH" + "Zx9" * 9 + "'\nsee /Users" + "/.../notes, /var" + "/folders/.../x\n")
        ok("a value that says it is synthetic, and an elided account, pass", seen(), set())
        for name, text, want in (
                ("the same directory under a named home", "du -sh /Users/" + "somebody/.cl" + "aude/projects\n", "home-directory"),
                ("home path", "x /Users/" + "somebody/y\n", "home-directory"),
                ("another host's home path", "x /home/" + "alice/y\n", "host-path"),
                ("mail address", "to " + "alice@" + "mail.se\n", "email"),
                ("token prefix", "gh" + "p_" + "a1" * 18 + "\n", "credential"),
                ("quoted secret", "pass" + "word: '" + "Zx9" * 9 + "'\n", "credential"),
                ("archive", b"PK\x03\x04rest", "archive"),
                ("gzip", gzip.compress(("/Users/" + "somebody/z").encode()), "home-directory")):
            put("p", text)
            ok(f"{name} refused", want in seen(), True)
            if want in ("email", "archive"):
                loose = judge(d, g("write-tree"), "HEAD", ident, BASE, False)
                ok(f"{name} passes where a pull request's checks read it", want in {c for c, _ in loose}, False)
        os.remove(Path(d, "p"))
        put("p", "x\n")
        os.replace(Path(d, "old"), Path(d, "moved"))
        ok("a moved line is not charged", seen(), set())
        put("p", "/Users/" + "somebody/q\n")
        g("add", "-A")
        g("commit", "-qm", "unpushed leak")
        put("p", "gone\n")
        ok("a leak only an unpushed commit holds is refused", "home-directory" in seen(), True)
        side = g("commit-tree", "HEAD~1^{tree}", "-p", "HEAD~1", "-m", "side")
        plain = g("rev-parse", "HEAD~1")
        blob = subprocess.run(["git", "-C", d, "hash-object", "-w", "--stdin"], input="/Users/" + "somebody/m\n", text=True,
                              capture_output=True, env=env).stdout.strip()
        evil = subprocess.run(["git", "-C", d, "mktree"], input=g("ls-tree", plain) + f"\n100644 blob {blob}\tzz\n", text=True,
                              capture_output=True, env=env).stdout.strip()
        for label, body, want in (("a leak only a merge commit adds is refused", evil, True),
                                  ("a plain merge is not charged", g("rev-parse", plain + "^{tree}"), False)):
            m = g("commit-tree", body, "-p", plain, "-p", side, "-m", "merge")
            after = g("commit-tree", plain + "^{tree}", "-p", m, "-m", "after")
            ok(label, any(c == "home-directory" for c, _ in judge(d, plain + "^{tree}", after, ident)), want)
        g("update-ref", "refs/remotes/origin/fix/x", "HEAD")
        ok("another branch holding the leak does not clear it", "home-directory" in seen(), True)
        g("update-ref", "refs/remotes/origin/main", "HEAD")
        ok("main's own commits are not charged", seen(), set())
        put("crlf.txt", ("ref /Users/" + "somebody/crlf\r\n").encode())
        g("add", "crlf.txt"); g("commit", "-qm", "crlf base"); g("update-ref", "refs/remotes/origin/main", "HEAD")
        put("crlf_copy.txt", ("ref /Users/" + "somebody/crlf\r\n").encode())
        ok("unchanged CRLF line on main is not charged again", seen(), set())
        os.remove(Path(d, "crlf_copy.txt"))
        put("lf.txt", ("ref /Users/" + "somebody/lfonly\n").encode())
        g("add", "lf.txt"); g("commit", "-qm", "lf base"); g("update-ref", "refs/remotes/origin/main", "HEAD")
        put("lf_copy.txt", ("ref /Users/" + "somebody/lfonly\r\n").encode())
        ok("CRLF copy of unchanged LF line on main is not charged again", seen(), set())
        os.remove(Path(d, "lf_copy.txt"))
        put("nul.bin", ("ref /Users/" + "somebody/nul\x00tail\n").encode())
        g("add", "nul.bin"); g("commit", "-qm", "nul line")
        got_nul = refusal(d, g("rev-parse", "HEAD"))
        ok("NUL-bearing matching line fails closed with path, not unreadable git grep",
           (any("unreadable" in x for x in got_nul), any("nul.bin" in x for x in got_nul)), (False, True))
        g("update-ref", "refs/remotes/origin/main", "HEAD")
        name_test(g, d, ident, ok)
        hook_test(d, g, put, env, ok)
        g("update-ref", "-d", "refs/remotes/origin/main")
        try:
            seen()
            got = "judged"
        except Unread:
            got = "refused"
        ok("no origin/main refuses", got, "refused")
    print(f"SELF-TEST {'FAIL ' + str(bad) if bad else 'PASS'}")
    return 1 if bad else 0


def name_test(g, d: str, ident, ok) -> None:
    """A file's name is judged at the commit that adds it, whatever the file holds: each case's content is on main or is empty."""
    tip, bad = g("rev-parse", "HEAD"), "-Users-" + "somebody-n/x"

    def commit(paths, *parents):
        """A commit on <parents> whose tree is main's and <paths>, {path: blob}."""
        g("read-tree", tip)
        for path, blob in paths.items():
            g("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        return g("commit-tree", g("write-tree"), *(x for p in parents or (tip,) for x in ("-p", p)), "-m", "c")

    held, empty = g("rev-parse", "HEAD:a"), g("hash-object", "-w", "--stdin")
    plain, named = (g("commit-tree", g("rev-parse", c + "^{tree}"), "-m", "a root") for c in (tip, commit({"z/" + bad: held})))
    twice = subprocess.run(["git", "-C", d, "hash-object", "-w", "--stdin"], input="new here\n", capture_output=True, text=True).stdout.strip()
    named_once = commit({bad: held})
    for label, head, want in (("a leaking name on content main holds", named_once, True), ("null: a plain name on it", commit({"n/x": held}), False),
                              ("a leaking name on an empty file", commit({bad: empty}), True), ("null: a plain name on one", commit({"n/x": empty}), False),
                              ("the second name of one new blob", commit({"-A": twice, bad: twice}), True),
                              ("a leaking name a later commit takes out", commit({}, named_once), True),
                              ("a leaking name only a merge adds", commit({bad: held}, commit({"b": held}), commit({"c": held})), True),
                              ("null: a merge that adds plain names", commit({"b": held, "c": held}, commit({"b": held}), commit({"c": held})), False),
                              ("a leaking name in a root commit", named, True), ("null: a root commit of plain names", plain, False)):
        said = refusal(d, head, ident=ident)
        ok(f"name: {label}", ([ln.split()[1] for ln in said if "(name withheld)" in ln] != [], "somebody" in "".join(said)), (want, False))
    g("read-tree", tip)
    for path in ("-A", bad):
        g("update-index", "--add", "--cacheinfo", f"100644,{twice},{path}")
    said = refusal(d, tip, tree=g("write-tree"), ident=ident)
    ok("name: the second name of one new blob in a tree not committed yet", (len(said) > 0, "somebody" in "".join(said)), (True, False))
    g("update-ref", "refs/heads/named", named_once)
    on_top = commit({bad: held, "n/y": held}, named_once)
    ok("name: null: a commit on top of a published name is not charged for it", judge_push(d, [on_top], [named_once], ident), Counter())
    g("update-ref", "-d", "refs/heads/named")
    g("read-tree", tip)


def hook_test(d: str, g, put, env, ok) -> None:
    """The installed hook against a bare repository made here: a real `git push`, no network transport allowed."""
    import shutil
    from throwaway_git import throwaway_git_init  # on sys.path: self_test put it there
    env.update(GIT_ALLOW_PROTOCOL="file", HOME="/Users/" + "somebody", USER="somebody", LOGNAME="somebody")
    bare = d + "/.git/bare.git"
    seat = Path(d, "tools/audit/seat")
    seat.mkdir(parents=True)
    for f in ("content_guard.py", "ref_privacy.py"):
        shutil.copy(Path(__file__).resolve().parent / f, seat / f)
    Path(d, ".git/info").mkdir(exist_ok=True)
    Path(d, ".git/info/exclude").write_text("tools/\n")
    path = "/Users/" + "somebody"
    g("checkout", "-q", "-B", "work")
    put("stock", path + "/stock\n")
    g("add", "-A")
    g("commit", "-qm", "a branch the remote holds already")
    throwaway_git_init(bare, "-q", "--bare")
    g("remote", "add", "origin", bare)
    g("push", "-q", "origin", "HEAD:refs/heads/held")
    g("fetch", "-q", "origin")
    py = str(Path(sys.executable).parent)

    def push(name, want, *a):
        r = subprocess.run(["git", "-C", d, "push", *a], capture_output=True, text=True, env={**env, "PATH": py + ":" + env.get("PATH", "")})
        ok(f"hook: {name}", ("sent" if r.returncode == 0 else "refused" if "pre-push: refused" in r.stderr else r.stderr[-200:]), want)

    ok("the hook installs", install(d), 0)
    put("stock", path + "/stock\nmore\n")
    g("commit", "-qam", "edit beside an old line")
    push("an edit beside an old line of the same file", "sent", "origin", "HEAD:refs/heads/one")
    good = g("rev-parse", "HEAD")
    put("stock", path + "/stock\nmore\n" + path + "/new\n")
    g("commit", "-qam", "adds one")
    push("a line the push adds", "refused", "origin", "HEAD:refs/heads/two")
    put("stock", "clean\n")
    g("commit", "-qam", "takes it out again")
    push("a line a later commit takes out", "refused", "origin", "HEAD:refs/heads/two")
    push("a deletion", "sent", "origin", ":refs/heads/one")
    named_ref = "refs/heads/-Users-" + "somebody-x"
    r = subprocess.run(["git", "-C", d, "push", "origin", f"{good}:{named_ref}"], capture_output=True, text=True, env={**env, "PATH": py + ":" + env.get("PATH", "")})
    ours = [ln for ln in r.stderr.splitlines() if ln.startswith(("REF-NAME", "pre-push:"))]
    ok("hook: a ref whose own name is the finding is refused, and the name is not in what the hook says",
       (r.returncode != 0, len(ours) > 1, "somebody" in "".join(ours)), (True, True, False))
    push("null: the same commit under a plain name", "sent", "origin", good + ":refs/heads/h0")
    push("one such name among plain ones", "refused", "origin", good + ":refs/heads/h1", f"{good}:{named_ref}")
    g("push", "-q", "--no-verify", "origin", f"{good}:{named_ref}")
    push("the deletion of such a ref, beside a plain push", "sent", "origin", ":" + named_ref, good + ":refs/heads/h1")
    g("push", "-q", "--no-verify", "origin", ":refs/heads/h1")
    g("push", "-q", "--no-verify", "origin", ":refs/heads/h0")
    g("reset", "-q", "--hard", good)
    g("commit", "-q", "--allow-empty", "-m", "from " + path)
    push("a commit message", "refused", "origin", "HEAD:refs/heads/two")
    g("reset", "-q", "--hard", good)
    push("the same branch without it", "sent", "origin", "HEAD:refs/heads/two")
    # A clone that fetched a tag before it was cleaned on the remote still holds the old object under the same name.
    put("old", "at " + path + "/run\n")
    g("add", "-A")
    g("commit", "-qm", "an archived run")
    g("tag", "archive/run")
    g("tag", "-a", "archive/noted", "-m", "an annotated one")
    g("tag", "archive/file", g("rev-parse", "HEAD:old"))
    g("reset", "-q", "--hard", good)
    g("tag", "archive/clean")
    g("tag", "-a", "archive/said", "-m", "ran at " + path + "/run")
    push("a clean tag", "sent", "origin", "refs/tags/archive/clean")
    push("its cleaned copy under the old name", "sent", "origin", "refs/tags/archive/clean:refs/tags/archive/run")
    push("the old tag forced over its cleaned one", "refused", "--force", "origin", "refs/tags/archive/run")
    push("an annotated tag of the same commit", "refused", "origin", "refs/tags/archive/noted")
    push("a tag on the file itself", "refused", "origin", "refs/tags/archive/file")
    push("a tag's own message", "refused", "origin", "refs/tags/archive/said")
    push("every tag at once", "refused", "--force", "origin", "--tags")
    push("every tag, by a pattern", "refused", "origin", "+refs/tags/*:refs/tags/*")
    g("update-ref", "refs/remotes/origin/gone", "archive/run")
    push("what only a branch deleted on the remote still tracks", "refused", "--force", "origin", "archive/run:refs/heads/back")
    g("push", "-q", "--no-verify", "origin", "archive/run:refs/heads/gone")
    push("null: the same while the remote has that branch", "sent", "--force", "origin", "archive/run:refs/heads/back")
    g("push", "-q", "--no-verify", "origin", ":refs/heads/back", ":refs/heads/gone")
    g("push", "-q", "--no-verify", "origin", good + ":refs/heads/gone")
    g("update-ref", "refs/remotes/origin/gone", "archive/run")
    push("the old commits of a branch rebuilt on the remote, still tracked here", "refused", "origin", "archive/run:refs/heads/back")
    g("reset", "-q", "--hard", "archive/run")
    g("push", "-q", "--no-verify", "origin", "HEAD:refs/heads/seen")
    for r in ("seen", "gone", "back"):
        g("update-ref", "-d", "refs/remotes/origin/" + r)
    for t in ("run", "noted", "file"):
        g("tag", "-d", "archive/" + t)
    g("commit", "-q", "--allow-empty", "-m", "on top")
    push("work on a remote commit no ref here holds, under that branch", "sent", "origin", "HEAD:refs/heads/seen")
    g("reset", "-q", "--hard", good)
    put("-Users-" + "somebody-notes", "clean\n")
    g("add", "-A")
    g("commit", "-qm", "a name")
    push("a file whose name alone is the finding", "refused", "origin", "HEAD:refs/heads/two")
    said = refusal(d, "HEAD", over=good, ident=__import__("ref_privacy").Identity.made({path}, {"somebody"}, 501))
    ok("a refused path is withheld, not echoed", (len(said) > 0, [ln for ln in said if "somebody" in ln or "(name withheld)" not in ln]), (True, []))
    g("reset", "-q", "--hard", good)
    # Main's history holds a line its tip does not, and main has moved on since this clone fetched it.
    was = g("rev-parse", "refs/remotes/origin/main")
    leak = g("commit-tree", "archive/clean^{tree}", "-p", good, "-m", "from " + path)
    old = g("commit-tree", good + "^{tree}", "-p", leak, "-m", "main as fetched here")
    g("push", "-q", "--no-verify", "origin", g("commit-tree", good + "^{tree}", "-p", old, "-m", "newer") + ":refs/heads/main")
    g("update-ref", "refs/remotes/origin/main", old)
    top = g("commit-tree", good + "^{tree}", "-p", old, "-m", "work")
    push("work on main as this clone last fetched it, main's own history not charged", "sent", "origin", top + ":refs/heads/behind")
    g("push", "-q", "--no-verify", "origin", ":refs/heads/behind")
    subprocess.run(["git", "-C", bare, "update-ref", "-d", "refs/heads/main"], check=True, env=env)
    push("null: the same when the remote has no main", "refused", "origin", top + ":refs/heads/behind")
    # A checkout older than the guard is judged by origin/main's copy of it.
    g("push", "-q", "--no-verify", "origin", old + ":refs/heads/main")
    g("add", "-f", "tools")
    guarded = g("commit-tree", g("write-tree"), "-p", old, "-m", "main holds the guard")
    g("reset", "-q", "--hard", good)
    ok("the checkout has no guard of its own", seat.exists(), False)
    leaky = g("commit-tree", good + "^{tree}", "-p", good, "-m", "seen at " + path)
    g("update-ref", "refs/remotes/origin/main", old)
    push("null: a leak from a checkout without the guard, main without it too", "sent", "origin", leaky + ":refs/heads/older")
    g("push", "-q", "--no-verify", "origin", ":refs/heads/older")
    g("update-ref", "refs/remotes/origin/main", guarded)
    push("a leak from a checkout without the guard, main holding it", "refused", "origin", leaky + ":refs/heads/older")
    push("null: clean work from that checkout", "sent", "origin", g("commit-tree", good + "^{tree}", "-p", good, "-m", "work") + ":refs/heads/older")
    g("update-ref", "refs/remotes/origin/main", was)
    g("checkout", "-q", guarded, "--", "tools")
    g("rm", "-rq", "--cached", "tools")
    hook = Path(d, ".git/hooks/pre-push")
    hook.write_text("#!/bin/sh\nexit 0\n")
    ok("a hook of somebody else's is not replaced", install(d), 1)
    put("stock", path + "/stock\n" + path + "/new\n")
    g("commit", "-qam", "adds one")
    push("null control: without our hook the same line goes out", "sent", "origin", "HEAD:refs/heads/three")
    hook.unlink()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
