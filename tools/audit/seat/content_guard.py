#!/usr/bin/env python3
"""Read what a push publishes, and refuse it when the content would publish this host or a credential.

    python3 -I tools/audit/seat/content_guard.py -C <repo> --head <rev> [--tree <tree>] [--over <base>] [--strict] [--words FILE]...
    python3 -I tools/audit/seat/content_guard.py --self-test

ref_privacy.py's `guard` judges a ref's name, its commits' messages and their identities. This judges what the commits hold,
and `guard --commits` calls it, so each path that pushes through the guard is read here too.

WHAT IT READS: every blob that <head>'s commits, or <tree>, hold and <base> (default origin/main) does not. A line that a later
commit takes out is still seen. Another branch that holds a commit clears nothing: nobody may have judged it there. A line
main holds in any file is public already and is not charged. A gzip blob is judged decompressed.

CLASSES: ref_privacy.py's, and
  credential   a private key block, a known token prefix, or a quoted value given to a key, token, secret or password
  listed-word  a line of a --words file, or of the files $HPO_WITHHELD_WORDS names (`:` between them), as a whole word.
               The words are never printed. A list that is missing or empty is a refusal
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
    want: dict[str, str] = {}
    for ln in git(repo, "rev-list", "--objects", head, *(["--not", base] if base else [])).decode("utf-8", "replace").splitlines():
        sha, _, path = ln.partition(" ")
        if path:
            want.setdefault(sha, path)
    raw = git(repo, "diff", "--raw", "--no-abbrev", "--no-renames", head, tree) if tree else b""
    for ln in raw.decode("utf-8", "replace").splitlines():
        m = re.match(r":\d+ (\d+) \w+ (\w+) [AMT]\t(.*)", ln)
        if m and m[1] != "160000":
            want.setdefault(m[2], m[3])
    r = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="\n".join(want).encode() + b"\n" * bool(want),
                       capture_output=True)
    if r.returncode:
        raise Unread("git cat-file")
    out, at, raw = [], 0, r.stdout
    for path in want.values():
        end = raw.index(b"\n", at)
        kind, size = raw[at:end].split()[1:3]
        at = end + 1 + int(size) + 1
        if kind == b"blob":
            out.append((path, raw[end + 1:at - 1]))
    return out


def on_main(repo: str, lines: list[str]) -> set[str]:
    """Those of `lines` that main holds exactly, in any file: published already, a move or an old file's stock."""
    ask = [ln for ln in lines if ln.strip()]
    if not ask:
        return set()
    r = subprocess.run(["git", "-C", repo, "grep", "-hF", "--text", "-f", "-", BASE], capture_output=True,
                       input="\n".join(ask).encode("utf-8", "replace"))
    if r.returncode not in (0, 1):
        raise Unread("git grep")
    have = set(r.stdout.split(b"\n"))
    return {ln for ln in ask if ln.encode("utf-8", "replace") in have}


def listed_words(files) -> re.Pattern | None:
    ids = set()
    for f in files:
        got = {w for ln in Path(f).read_text(errors="replace").splitlines() for w in [ln.split("\t")[0].strip()]
               if len(w) > 3 and not w.startswith("#")}
        if not got:
            raise Unread("a word list is empty")
        ids |= got
    return re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(map(re.escape, sorted(ids))) + r")(?![A-Za-z0-9])", re.I) if ids else None


def classes(line: str, ident, ids, strict: bool) -> list[str]:
    import ref_privacy
    out = list(ref_privacy.leaks(line, ident))
    if strict and any(not m[0].lower().startswith(EMAIL_FIXED) and not EMAIL_OK.search(m[1]) for m in EMAIL.finditer(line)):
        out.append("email")
    if CREDENTIAL.search(line):
        out.append("credential")
    if ids is not None and ids.search(line):
        out.append("listed-word")
    return out


def judge(repo: str, tree: str | None, head: str, ident, words=(), base: str | None = BASE, strict: bool = True) -> Counter:
    ids = listed_words(words)
    if base:
        git(repo, "rev-parse", "--verify", "--quiet", base + "^{commit}")
    hits: Counter = Counter()
    lines: list[tuple[str, str]] = []
    for path, raw in new_blobs(repo, tree, head, base):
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
        if classes("\n".join(ln for _, ln in part), ident, ids, strict):
            found += [(path, ln, got) for path, ln in part if (got := classes(ln, ident, ids, strict))]
    known = on_main(repo, [ln for _, ln, _ in found]) if base else set()
    for path, ln, got in found:
        if ln not in known:
            for c in got:
                hits[c, path] += 1
    return +hits


def env_words() -> list[str]:
    return [p for p in os.environ.get("HPO_WITHHELD_WORDS", "").split(":") if p]


def refusal(repo: str, head: str, *, tree: str | None = None, over: str | None = None, strict: bool = False, words=()) -> list[str]:
    """One `CONTENT ...` line per class and path the push must not publish; [] when it may go. For the callers in python,
    and `ref_privacy.py guard --commits`. Without <over>, origin/main is the base; a repository that has none is read whole."""
    import ref_privacy as rp
    has_main = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", BASE + "^{commit}"], capture_output=True).returncode == 0
    ident = rp.Identity.of_host()
    try:
        hits = judge(repo, tree, head, ident, [*words, *env_words()], over or (BASE if has_main else None), strict)
    except (Unread, OSError, ValueError, IndexError) as e:
        return [f"CONTENT unreadable {e if isinstance(e, Unread) else e.__class__.__name__}"]
    return [f"CONTENT {c} {'(name withheld)' if c == 'listed-word' or rp.leaks(path, ident) else path} {n}"
            for (c, path), n in sorted(hits.items())]


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("-C", dest="repo", default=".")
    ap.add_argument("--head", required=True)
    ap.add_argument("--tree")
    ap.add_argument("--over")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--words", action="append", default=[])
    a = ap.parse_args(argv)
    out = refusal(a.repo, a.head, tree=a.tree, over=a.over, strict=a.strict, words=a.words)
    print("\n".join(out)) if out else None
    return 0 if not out else 2 if out[0].startswith("CONTENT unreadable") else 1


def self_test() -> int:
    """Each class planted alone is refused and the same tree without it passes. Shapes are built here, never spelled."""
    import gzip
    import tempfile
    import ref_privacy
    ident = ref_privacy.Identity.made({"/Users/" + "somebody"}, {"somebody"}, 501)
    bad = 0

    def ok(name, got, want):
        nonlocal bad
        good = got == want
        bad += not good
        print(f"{'PASS' if good else 'FAIL'} {name}" + ("" if good else f": {got!r}, expected {want!r}"))

    with tempfile.TemporaryDirectory() as d:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        for who in ("AUTHOR", "COMMITTER"):
            env[f"GIT_{who}_NAME"], env[f"GIT_{who}_EMAIL"] = "t", "1+t@users.noreply.github.com"

        def g(*a):
            return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, check=True, env=env).stdout.strip()

        def put(name, data):
            Path(d, name).write_bytes(data if isinstance(data, bytes) else data.encode())

        def seen(files=()):
            g("add", "-A")
            return {c for c, _ in judge(d, g("write-tree"), "HEAD", ident, files)}

        g("init", "-q", "-b", "main")
        put("old", "/Users/" + "somebody/kept\n")
        g("add", "-A")
        g("commit", "-qm", "base")
        g("update-ref", "refs/remotes/origin/main", "HEAD")
        put("a", "plain text, git@github.com, me@example.com, uses: actions/checkout@v4\n")
        ok("clean tree passes", seen(), set())
        for name, text, want in (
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
                loose = judge(d, g("write-tree"), "HEAD", ident, (), BASE, False)
                ok(f"{name} passes where a pull request's checks read it", want in {c for c, _ in loose}, False)
        os.remove(Path(d, "p"))
        put("ids", "PL-77\tnote\n")
        listed = os.path.join(d, ".git", "ids")
        os.replace(Path(d, "ids"), listed)
        put("p", "see PL-77 here\n")
        ok("a listed word refused", seen([listed]), {"listed-word"})
        put("p", "see PL-770 here\n")
        ok("a longer word is not the listed one", seen([listed]), set())
        Path(listed).write_text("")
        for f, label in ((listed, "empty"), (listed + ".none", "missing")):
            try:
                seen([f])
                got = "judged"
            except (Unread, OSError):
                got = "refused"
            ok(f"{label} word list refuses", got, "refused")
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
        g("update-ref", "-d", "refs/remotes/origin/main")
        try:
            seen()
            got = "judged"
        except Unread:
            got = "refused"
        ok("no origin/main refuses", got, "refused")
    print(f"SELF-TEST {'FAIL ' + str(bad) if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
