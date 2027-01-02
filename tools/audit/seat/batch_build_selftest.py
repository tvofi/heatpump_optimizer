#!/usr/bin/env python3
"""The cases batch_build.py drives itself with; that script is the one to run.

Every case runs the production functions in a throwaway repository with an origin, real branches, verdict refs and a
merge driver of its own; a refusal stands beside the case that passes."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import batch_build as bb
from throwaway_git import throwaway_git_environ, throwaway_git_init

#: Adds up both sides' changes of a number and refuses a sum above 10: of 3, 4 and 5 any two join, all three do not.
DRIVER = """import sys
o, a, b = (int(open(p).read()) for p in sys.argv[1:4])
if a + b - o > 10: sys.exit(1)
open(sys.argv[2], "w").write(f"{a + b - o}\\n")
"""
LINES = [f"line {i}\n" for i in range(1, 13)]


class Lab:
    """A clone with an origin; heads are cut from `base`."""

    def __init__(self, top: Path):
        self.repo, self.origin, self.clock = top / "work", top / "origin", 1_700_000_000
        throwaway_git_init(self.origin, "-q", "--bare")
        throwaway_git_init(self.repo, "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.origin))
        (self.repo / "driver.py").write_text(DRIVER)
        self.git("config", "merge.capsum.driver", "python3 driver.py %O %A %B")
        self.base = self.commit("base", {"a.txt": "".join(LINES), "b.txt": "".join(LINES), "n.txt": "0\n",
                                         ".gitattributes": "# x merge=notadriver\nn.txt merge=capsum\n",
                                         "tests/x_budgets.json": '{"rows": {"size": 9}, "at": "x"}\n'})

    def git(self, *args: str) -> str:
        return bb.out(self.repo, *args)

    def commit(self, subject: str, files: dict[str, str | None]) -> str:
        for name, text in files.items():
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink() if text is None else path.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", subject)
        return self.git("rev-parse", "HEAD")

    def head(self, name: str, files: dict[str, str | None], at: str | None = None) -> str:
        self.git("checkout", "-q", "--detach", at or self.base)
        sha = self.commit(name, files)
        self.git("push", "-q", "origin", f"{sha}:refs/heads/handoff/{name}")
        return sha

    def verdict(self, ref: str, line: str, evidence: str | None = None, name: str = "verdict.md") -> str:
        """Publishes a verdict commit, each a minute younger than the one before."""
        self.clock += 60
        rows = [f"100644 blob {bb.run(self.repo, 'hash-object', '-w', '--stdin', stdin=line + chr(10)).stdout.strip()}\t{name}"]
        if evidence is not None:
            blob = bb.run(self.repo, "hash-object", "-w", "--stdin", stdin=evidence).stdout.strip()
            ev = bb.run(self.repo, "mktree", stdin=f"100644 blob {blob}\tHEAD.txt\n").stdout.strip()
            rows.append(f"040000 tree {ev}\tev")
        tree = bb.run(self.repo, "mktree", stdin="".join(f"{r}\n" for r in rows)).stdout.strip()
        when = f"@{self.clock} +0000"
        commit = bb.run(self.repo, "-c", "user.name=t", "hash-object", "-t", "commit", "-w", "--stdin",
                        stdin=f"tree {tree}\nauthor t <t@e> {when[1:]}\ncommitter t <t@e> {when[1:]}\n\nv\n").stdout.strip()
        self.git("push", "-q", "-f", "origin", f"{commit}:refs/heads/{ref}")
        return commit

    def merge_ok(self, name: str, sha: str) -> bb.Member:
        self.verdict(f"probe/pre-{name}-{sha[:8]}-local", f"Fix review: merge {sha}", f"{sha}\n")
        return bb.Member(name, sha)

    def listing(self) -> str:
        return self.git("ls-remote", "origin")

    def verdicts(self) -> list[bb.Verdict]:
        return bb.read_verdicts(self.repo, self.listing())[0]


def edit(n: int, text: str) -> str:
    return "".join([*LINES[:n - 1], f"{text}\n", *LINES[n:]])


def said(fn, *args, **kw) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*args, **kw)
    return rc, buf.getvalue()


def refuses(fn, *args) -> str:
    try:
        fn(*args)
    except bb.Unavailable as e:
        return str(e)
    return ""


def group(name: str, stage: str, commit: str = "", after=(), branch: str = "", pr=None) -> dict:
    return {"group": name, "after": list(after), "resume": {"stage": stage, "commit": commit, "branch": branch, "pr": pr}}


def verdict_cases(lab: Lab, t) -> None:
    a, b, c = (lab.head(n, {f"{n}.txt": "1\n"}) for n in ("va", "vb", "vc"))
    lab.verdict(f"probe/pre-va-r2-{a[:8]}-local2", f"Fix review: merge {a}", "no hash in here\n")
    lab.verdict("verdict/77", f"Fix review: merge {b}", name="VERDICT.md")
    lab.verdict(f"probe/pre-vc-{c[:8]}", f"Fix review: merge {c}", f"{a}\n")
    lab.verdict("probe/pre-vx-00000000", "looks good to me")
    vs, unread = bb.read_verdicts(lab.repo, lab.listing())
    t("a ref's name gives the item without round and repeat", {v.item for v in vs} == {"va", "77", "vc"})
    t("text outside the grammar is unread, never a verdict", unread == ["refs/heads/probe/pre-vx-00000000"])
    t("a merge verdict holds; evidence that names no head is no fault", bb.ruling(vs, a)[0] is not None)
    t("VERDICT.md of a verdict/<pr> ref is read", bb.ruling(vs, b)[0].ref == "refs/heads/verdict/77")
    t("evidence that names another head refuses the verdict", bb.ruling(vs, c) == (None, f"refs/heads/probe/pre-vc-{c[:8]}: its evidence names {a[:12]}"))
    t("a head nobody judged has no verdict", bb.ruling(vs, lab.base) == (None, "no verdict names this head"))
    lab.verdict("probe/rev-77-abcdef01", f"Fix review: blocked {b} class-open: a seam")
    t("a younger block on the same head wins", bb.ruling(lab.verdicts(), b)[1] == "refs/heads/probe/rev-77-abcdef01 blocks it")
    lab.verdict("probe/rev-77-abcdef02", f"Fix review: merge {b}")
    t("and a younger merge after it wins again", bb.ruling(lab.verdicts(), b)[0].ref.endswith("abcdef02"))
    same = [bb.Verdict("r1", "", "i", w, "s", "", 5) for w in ("blocked", "merge")]
    t("in the same second the block wins, in either order", bb.ruling(same, "s")[0] is None and bb.ruling(same[::-1], "s")[0] is None)
    ghost = f"{'0' * 39}1\trefs/heads/verdict/88\n"
    t("a ref whose commit cannot be fetched is unread", bb.read_verdicts(lab.repo, ghost) == ([], ["refs/heads/verdict/88"]))


def read_cases(lab: Lab, t) -> None:
    """What git, the roster or a tool does not answer is an error or a named gap, never an answer."""
    t("a git call that fails is an error with its reason", "rc 128" in refuses(bb.commit_of, lab.repo, "nosuch"))
    t("so is a failing batch read", "cat-file" in refuses(bb.blobs, lab.origin / "objects" / "info", ["x"])
      or bool(refuses(bb.blobs, Path(tempfile.gettempdir()), ["x"])))
    long, empty = lab.head("rl", {"r1": "x" * 5000, "r2": "", "r3": "end"}), "1" * 40
    got = bb.blobs(lab.repo, [f"{long}:r1", f"{long}:none", f"{long}:r2", f"{long}:r3"])
    t("blobs come back whole and in their places", got == {f"{long}:r1": "x" * 5000, f"{long}:r2": "", f"{long}:r3": "end"})
    # Published by another clone: this one has to fetch it.
    far = lab.repo.parent / "far"
    throwaway_git_init(far, "-q")
    remote = bb.joined(far, *[bb.out(far, "commit-tree", bb.out(far, "mktree"), "-m", "r")] * 2, bb.out(far, "mktree"))  # an empty tree
    bb.run(far, "push", "-q", str(lab.origin), f"{remote}:refs/heads/handoff/remote")
    t("an object only origin holds is fetched, one nobody holds is returned",
      bb.missing(lab.repo, [remote]) == [remote] and bb.fetch_missing(lab.repo, [remote, empty]) == {empty} and not bb.missing(lab.repo, [remote]))
    alone = bb.joined(far, remote, remote, bb.out(far, "mktree"))
    bb.run(far, "push", "-q", str(lab.origin), f"{alone}:refs/heads/handoff/alone")
    lab.merge_ok("alone", alone)
    t("--member: a head only origin holds is fetched", [m.sha for m in bb.named(lab.repo, lab.base, [alone], lab.verdicts(), {}, "")[0]] == [alone])
    roster = {"groups": [group("R1-X", "handoff", "c" * 40), group("R1-PR", "handoff", pr=41), group("R1-M2-SOLVE", "handoff"),
                         group("R1-FOO", "handoff"), group("R1-FOO-BAR", "handoff"), group("R1-BAZ-A", "handoff"), group("R1-BAZ-B", "handoff")]}
    name = lambda item, sha="f" * 40: (bb.group_of(roster, item, sha) or {}).get("group")
    t("group: by its recorded head before its name", name("foo", "c" * 40) == "R1-X")
    t("group: a number is a pull request", name("41") == "R1-PR" and name("42") is None)
    t("group: the id that ends in the item, else the only one that holds it", (name("foo"), name("m2-p4"), name("baz")) == ("R1-FOO", "R1-M2-SOLVE", None))
    t("body: a number is its pull request", bb.body_ref(None, "41", "") == "#41")
    twins = [bb.Member("p", "a" * 40, group="R1-A"), bb.Member("q", "b" * 40, group="R1-B")]
    in_base = {"groups": [group("R1-A", "handoff", lab.base), group("R1-B", "handoff", "b" * 40, ["R1-A"])]}
    t("edges: a predecessor whose head is in the base is met", bb.edges(lab.repo, lab.base, twins, in_base)[1]["b" * 40] == [])


def discover_cases(lab: Lab, t) -> None:
    h = {n: lab.head(f"d{n}", {f"d{n}.txt": "1\n"}) for n in ("free", "taken", "done", "old", "waits", "behind", "part", "lone")}
    h["new"] = lab.head("dnew", {"dold.txt": "2\n"})
    for n in ("free", "taken", "done", "waits", "behind", "lone"):
        lab.merge_ok(f"d{n}", h[n])
    lab.merge_ok("dold", h["old"])
    lab.verdict(f"probe/pre-dold-{h['new'][:8]}-local", f"Fix review: blocked {h['new']} class-open: again")
    lab.merge_ok("dpart-p1", h["part"])
    lab.merge_ok("dmain", lab.base)
    ill = lab.head("dill", {"dill.txt": "1\n"})
    lab.verdict(f"probe/pre-dill-{ill[:8]}", f"Fix review: merge {ill}", f"{lab.base}\n")
    lab.verdict("probe/pre-dghost-00000000", f"Fix review: merge {'1' * 40}")
    lab.merge_ok("dtwin", h["lone"])
    lab.git("push", "-q", "origin", f"{h['taken']}:refs/heads/handoff-wip/r1-batch-z")
    lab.git("push", "-q", "origin", f"{h['free']}:refs/heads/handoff-wip/r1-batch-z-comms")
    lab.git("push", "-q", "origin", f"{h['free']}:refs/heads/handoff-body/x-dpart-p2",
            f"{h['done']}:refs/heads/handoff-body/x-dfree", f"{h['old']}:refs/heads/handoff-body/x-dfree-r2")
    roster = {"groups": [
        group("R1-DOPEN", "in-progress"), group("R1-DWAITS", "handoff", h["waits"], ["R1-DOPEN"]),
        group("R1-DBEHIND", "handoff", h["behind"], ["R1-DWAITS"]), group("R1-DDONE", "done", h["done"]),
        group("R1-DFREE", "handoff", h["free"], ["R1-DDONE", "R1-GONE"]),
        group("R1-DPART-LONG-NAME", "handoff", branch="handoff/x-dpart-p2")]}
    listing = lab.listing()
    found, left = bb.discover(lab.repo, lab.base, roster, lab.verdicts(), listing, [])
    names, why = [m.name for m in found if m.name.startswith("d")], dict(x for x in left if x[0].startswith("d"))
    t("discover: the open heads, in roster order, the unknown one last", names == ["dwaits", "dbehind", "dfree", "dpart-p1", "dlone"])  # and `dtwin`, the same head, once
    t("discover: a head in the base is not listed at all", not any(x.startswith("dmain") for x in [*names, *why]))
    t("discover: a head another batch holds is left out by that batch's name; a comms ref is no batch",
      why[f"dtaken {h['taken'][:12]}"] == "in batch handoff-wip/r1-batch-z")
    t("discover: a faulty verdict and an unreadable head are left out by reason",
      why[f"dill {ill[:12]}"].endswith(f"its evidence names {lab.base[:12]}") and why[f"dghost {'1' * 12}"] == "the head could not be read")
    t("discover: a batch whose head cannot be read is said", ("batch refs/heads/batch/ghost", "its head could not be read, so what it holds is unknown")
      in bb.discover(lab.repo, lab.base, roster, [], f"{'2' * 40}\trefs/heads/batch/ghost\n", [])[1])
    t("discover: named batch refs replace the name rule", "dtaken" in [m.name for m in bb.discover(
        lab.repo, lab.base, roster, lab.verdicts(), listing, ["refs/heads/handoff/none"])[0]])
    t("discover: a closed group's head is left out", why[f"ddone {h['done'][:12]}"] == "R1-DDONE is done")
    t("discover: a blocked newer head hides the older merge", not any(x.startswith("dold") for x in [*names, *why]))
    by = {m.name: m for m in found}
    t("a head without a group says so", by["dlone"].notes == ["no roster group found"] and not by["dfree"].notes)
    t("a part finds its group inside the id", by["dpart-p1"].group == "R1-DPART-LONG-NAME")
    t("a body is the item's last round, and a part never takes another part's",
      by["dfree"].body.startswith("handoff-body/x-dfree-r2 at ") and by["dpart-p1"].body == "")
    successor_cases(lab, t)
    needs, waits = bb.edges(lab.repo, lab.base, found, roster)
    t("edges: an open group with no candidate head is waited for", waits[h["waits"]] == ["R1-DOPEN (in-progress)"])
    t("edges: an open group with a candidate head is an order", needs[h["behind"]] == {h["waits"]} and not waits[h["behind"]])
    t("edges: a closed or unknown group binds nothing", not needs[h["free"]] and not waits[h["free"]])
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "r.json").write_text(json.dumps(roster))
        (Path(d) / "l").write_text(listing)
        at = ["--repo", str(lab.repo), "--base", lab.base, "--roster", f"{d}/r.json", "--listing", f"{d}/l"]
        rc, text = said(bb.main, ["plan", *at])
        t("plan: what waits, and what waits for that, is left out",
          rc == 0 and f"LEFT dwaits {h['waits'][:12]}: waits for R1-DOPEN" in text
          and f"LEFT dbehind {h['behind'][:12]}: waits for a head left out" in text and f"MEMBER dfree {h['free']}" in text)
        rc, text = said(bb.main, ["plan", *at, "--member", f"{h['waits']}=w"])
        t("plan --member: the caller chose, an open edge is a note", rc == 0 and f"MEMBER w {h['waits']}" in text
          and "open `after`: R1-DOPEN (in-progress)" in text)
        rc, text = said(bb.main, ["plan", *at, "--member", f"{h['new']}=n", "--member", h["free"]])
        t("plan --member: an unreviewed or blocked head refuses the plan", rc == 1 and "REFUSE n " in text and "MEMBER" not in text)


def successor_cases(lab: Lab, t) -> None:
    """A head the roster has moved on from, and a branch whose own name says batch."""
    old = lab.head("eold", {"eold.txt": "1\n"})
    lab.merge_ok("eold", old)
    lab.merge_ok("eold-p1", old)
    nxt, apart = lab.head("enext", {"enext.txt": "1\n"}, at=old), lab.head("eapart", {"eapart.txt": "1\n"})
    before = lab.git("rev-parse", f"{old}^")

    def go(item, commit, branch=""):
        vs = [v for v in lab.verdicts() if v.item == item or v.sha == commit]
        found, left = bb.discover(lab.repo, before, {"groups": [group("R1-EOLD", "in-progress", commit, branch=branch)]}, vs, lab.listing(), [])
        return [m for m in found if m.name == item], dict(left)

    where = f"eold {old[:12]}"
    t("discover: a head under its group's recorded one is superseded", go("eold", nxt) == ([], {where: f"superseded by {nxt[:12]}, the head the roster records for R1-EOLD"}))
    t("discover: null, the recorded head itself, and one that already holds it", all(
        len(go("eold", c)[0]) == 1 and not go("eold", c)[0][0].notes for c in (old, before)))
    got = go("eold", apart)[0]
    t("discover: a recorded head apart from it is a note", len(got) == 1 and got[0].notes == [f"the roster records {apart[:12]} for R1-EOLD"])
    t("discover: so is one nobody can read", go("eold", "3" * 40)[0][0].notes == ["the roster records 333333333333 for R1-EOLD, which could not be read"])
    t("discover: a part is not superseded by another part's head, but by its own", len(go("eold-p1", nxt, "handoff/x-eold-p2")[0]) == 1
      and not go("eold-p1", nxt, "handoff/x-eold-p1")[0])
    lab.verdict("verdict/78", f"Fix review: blocked {apart} class-open: x")
    t("discover: a recorded head judged later supersedes, related or not", go("eold", apart)[1].get(where, "").endswith("judged later by verdict/78"))
    mine, other = (bb.Verdict(f"refs/heads/{r}", "", "eold", "merge", x, "", 5) for r, x in (("r1", old), ("r2", apart)))
    t("discover: a verdict of the same second is not a later one", bb.successor(
        lab.repo, group("R1-EOLD", "in-progress", apart), mine, [mine, other]) == ("", f"the roster records {apart[:12]} for R1-EOLD"))
    own = lab.head("r1-ebatch-tool", {"ebatch.txt": "1\n"})
    lab.merge_ok("ebatch-tool", own)
    more = lab.head("ebatch-tool-r2", {"ebatch.txt": "2\n"}, at=own)
    names = lambda: [m.name for m in bb.discover(lab.repo, lab.base, {}, lab.verdicts(), lab.listing(), [])[0]]
    t("discover: an item's own branch is no batch, whatever its name", "ebatch-tool" in names() and more)
    lab.git("checkout", "-q", "--detach", more)
    lab.git("merge", "-q", "--no-ff", "-m", "Merge eold", old)
    lab.git("push", "-q", "-f", "origin", "HEAD:refs/heads/handoff/ebatch-tool-r2")
    t("discover: it is one when it holds another item's reviewed head", "ebatch-tool" not in names())
    for n in ("r1-ebatch-tool", "ebatch-tool-r2"):
        lab.git("push", "-q", "origin", f":refs/heads/handoff/{n}")


def propose_cases(lab: Lab, t) -> None:
    repo, base = lab.repo, lab.base
    one, two = lab.head("one", {"a.txt": edit(2, "ONE")}), lab.head("two", {"a.txt": edit(2, "TWO")})
    far, other = lab.head("far", {"a.txt": edit(11, "FAR")}), lab.head("other", {"b.txt": edit(2, "OTHER")})
    newer = lab.head("newer", {"a.txt": edit(2, "BASE")})
    M = {n: bb.Member(n, s) for n, s in (("one", one), ("two", two), ("far", far), ("other", other))}
    none = {m.sha: set() for m in M.values()}

    def go(names, needs=None, at=base, keep=False):
        got, left = bb.propose(repo, at, [bb.Member(M[n].name, M[n].sha) for n in names], needs or none, keep)
        return [m.name for m in got], {m.name: why for m, why in left}, got

    t("null: one member alone is the batch", go(["one"])[:2] == (["one"], {}))
    t("null: two that collide are one", go(["one", "two"])[:2] == (["one"], {"two": "collides with one: a.txt"}))
    t("heads that touch one file apart join", go(["one", "far", "other"])[:2] == (["one", "far", "other"], {}))
    t("of two that collide the first stays, the other names file and member",
      go(["one", "two", "far"])[:2] == (["one", "far"], {"two": "collides with one: a.txt"}))
    big = lab.head("big", {"a.txt": edit(2, "BIG"), "b.txt": edit(2, "BIG")})
    M["big"], none[big] = bb.Member("big", big), set()
    t("a collision names the member it is with, not each that touched the file",
      go(["one", "far", "two"])[1] == {"two": "collides with one: a.txt"})
    t("the larger set wins over the earlier member", go(["big", "one", "other"])[0] == ["one", "other"])
    t("a need orders the members and leaves out what waits for a member left out",
      go(["other", "far"], none | {other: {far}})[0] == ["far", "other"]
      and go(["far", "two", "other"], none | {other: {two}}, at=newer)[1]
      == {"two": "collides with the base: a.txt", "other": "waits for two"})
    t("a circle of needs is an error", "circle" in refuses(bb.ordered, [M["one"], M["far"]], {one: {far}, far: {one}}))
    three = [lab.head(f"n{i}", {"n.txt": f"{i + 3}\n"}) for i in range(3)]
    for i, s in enumerate(three):
        M[f"n{i}"], none[s] = bb.Member(f"n{i}", s), set()
    t("the repository's driver joins what a text merge cannot", go(["n0", "n1"])[0] == ["n0", "n1"])
    t("three heads that only collide together: two stay, the third names both",
      go(["n0", "n1", "n2"])[:2] == (["n0", "n1"], {"n2": "collides with n0, n1: n.txt"}))
    lab.git("config", "--unset", "merge.capsum.driver")
    t("without the driver nothing is tried", "capsum" in refuses(bb.need_drivers, repo))
    lab.git("config", "merge.capsum.driver", "python3 driver.py %O %A %B")
    t("null: with it, and a driver named in a comment", refuses(bb.need_drivers, repo) == "")
    t("a head that collides with the base names the base", go(["one", "far"], at=newer)[1] == {"one": "collides with the base: a.txt"})
    lab.git("checkout", "-q", "--detach", newer)
    bb.run(repo, "merge", "-q", one, ok=(1,))
    host = lab.commit("host resolves", {"a.txt": edit(2, "BASE and ONE")})
    M["host"], none[host] = bb.Member("host", host), set()
    names, left, got = go(["one", "host", "far"], at=newer)
    t("a head that holds a colliding one brings it in", names == ["one", "host", "far"] and not left and got[0].inside == "host")
    names, left, got = go(["one", "two"], keep=True)
    t("keep: nobody is left out and the collision is a note", names == ["one", "two"] and got[1].notes == ["collides with one: a.txt"])
    sets, inside = [frozenset(x) for x in ("xh", "yh", "ab", "bc", "ac")], {k: frozenset() for k in "abcxy"} | {"h": frozenset("abc")}
    free = {k: set() for k in "abcxyh"}
    t("the largest set counts the members a head brings in, not the heads merged", bb.largest(list("abcxyh"), sets, free, inside)[-1] == "h")
    t("and a smaller set found after it does not replace it", bb.largest(list("abchxy"), sets, free, inside) == ["a", "h"])
    t("null: with one more head beside it, the heads win", bb.largest(list("abcxyzwh"), [*sets, frozenset("zh"), frozenset("wh")], free | {"z": set(), "w": set()},
      inside | {"z": frozenset(), "w": frozenset()}) == list("axyzw"))
    lab.one, lab.two, lab.far, lab.host, lab.newer = one, two, far, host, newer


def build_cases(lab: Lab, t) -> dict:
    repo = lab.repo
    ms = [lab.merge_ok(n, s) for n, s in (("one", lab.one), ("two", lab.two), ("far", lab.far))]
    vs = lab.verdicts()
    for m in ms:
        held = bb.ruling(vs, m.sha)[0]
        m.verdict_ref, m.verdict_commit, m.verdict = held.ref, held.commit, held.line
    plan = {"batch": "batch X", "base": lab.base, "members": [bb.asdict(m) for m in ms]}
    lab.git("checkout", "-q", "-B", "bx", lab.base)
    planted = plan | {"members": [*plan["members"], bb.asdict(bb.Member("sly", lab.newer))]}
    rc, text = said(bb.build, repo, planted, vs)
    t("build: a planted member without a verdict refuses before any merge",
      rc == 1 and "REFUSE sly" in text and lab.git("rev-parse", "HEAD") == lab.base)
    new = lab.merge_ok("new", lab.head("new", {"new.txt": "1\n"}))
    lab.git("checkout", "-q", "bx")
    (repo / "new.txt").write_text("in the way\n")
    t("build: a merge git refuses without a conflict is an error with git's words", "new.txt" in refuses(
        bb.build, repo, plan | {"members": [bb.asdict(new)]}, lab.verdicts()))
    (repo / "new.txt").unlink()
    hook = repo / lab.git("rev-parse", "--git-path", "hooks/commit-msg")
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\necho 'the hook says no' >&2\nexit 1\n")
    hook.chmod(0o755)
    t("build: a hook that refuses the merge is an error, not a conflict", "the hook says no" in refuses(
        bb.build, repo, plan | {"members": [bb.asdict(new)]}, lab.verdicts()))
    hook.unlink()
    lab.git("merge", "--abort")
    (repo / "b.txt").write_text("dirty\n")
    t("build: uncommitted changes stop it", "uncommitted" in refuses(bb.build, repo, plan, vs))
    lab.git("checkout", "-q", "--", "b.txt")
    t("build: a checkout without the base stops it", "does not hold" in refuses(bb.build, repo, plan | {"base": lab.newer}, vs))
    rc, text = said(bb.build, repo, plan, vs)
    t("build: stops at the first conflict and names it", rc == 3 and "MERGE one" in text and "STOPPED at two" in text and "far" not in text)
    t("build: the packet holds the file, both hunks and both verdicts", all(
        x in text for x in ("FILE a.txt", "| ONE", "| TWO", f"here: one: Fix review: merge {lab.one}", f"incoming: Fix review: merge {lab.two}")))
    t("build: an open merge is not run over", "a merge is open" in refuses(bb.build, repo, plan, vs))
    (repo / "a.txt").write_text(edit(2, "ONE and TWO"))
    lab.git("commit", "-q", "-a", "--no-edit")
    rc, text = said(bb.build, repo, plan, vs)
    t("build: goes on after the seat's commit", rc == 0 and "HAVE  one" in text and "HAVE  two" in text and "MERGE far" in text)
    body = lab.git("log", "-1", "--format=%B")
    t("build: a merge names the head and its verdict", lab.far in body and f"Fix review: merge {lab.far}" in body and "probe/pre-far" in body)
    t("build: one merge per member", lab.git("rev-list", "--count", "--first-parent", f"{lab.base}..HEAD") == "3")
    lab.git("checkout", "-q", "--detach", lab.base)
    gone, kept = lab.head("gone", {"b.txt": None}), lab.head("kept", {"b.txt": edit(3, "KEPT")})
    lab.gone = gone
    for first, second, word in ((gone, kept, "deleted here"), (kept, gone, "deleted by the incoming head")):
        lab.git("checkout", "-q", "--detach", first)
        bb.run(repo, "merge", second, ok=(1,))
        t(f"packet: no hunk, {word}", word in bb.packet(repo, lab.base, bb.Member("x", second), [], ["b.txt"]))
        lab.git("reset", "-q", "--hard")
    short = "\n".join(["<<<<<<< a", *["x"] * 38, ">>>>>>> b"])
    (repo / "b.txt").write_text(f"{short}\n" * 6)
    six = bb.packet(repo, lab.base, bb.Member("x", kept), [], ["b.txt"])
    (repo / "b.txt").write_text(f"{short}\n" * 7 + "<<<<<<< open\n")
    seven = bb.packet(repo, lab.base, bb.Member("x", kept), [], ["b.txt"])
    (repo / "b.txt").write_text(short.replace("x\n", "x\nx\n", 1) + "\nafter\n")
    longer = bb.packet(repo, lab.base, bb.Member("x", kept), [], ["b.txt"])
    t("packet: 40 lines a hunk and 6 hunks a file, what is cut is counted", "more" not in six and six.count("| >>>>>>> b") == 6
      and "and 1 more hunks" in seven and "and 1 more lines" in longer and "after" not in longer)
    lab.git("reset", "-q", "--hard")
    lab.git("checkout", "-q", "bx")
    return plan


def command_cases(lab: Lab, t, plan: dict) -> dict:
    """The command line itself: the defaults, the exit codes, the files written."""
    repo, built = lab.repo, lab.git("rev-parse", "HEAD")
    rosters = "dev/programme/rosters/wave-r1-groups.json"
    tip = lab.head("roster", {rosters: json.dumps({"groups": [group("R1-ONE", "handoff", lab.one)]})})
    late = "dev/programme/rosters/wave-r2-groups.json"
    newer = lab.head("roster2", {late: json.dumps({"groups": [group("R2-ONE", "handoff", lab.one)]})}, at=tip)
    lab.git("push", "-q", "origin", f"{lab.base}:refs/heads/main")
    lab.git("fetch", "-q", "origin")
    at = ["--repo", str(repo)]
    (repo / "stray").write_text("x\n")  # an unclean checkout, as in `check_cases`
    ones = [x for s in (lab.one, lab.two, lab.far) for x in ("--member", s)]
    with tempfile.TemporaryDirectory() as d:
        file = f"{d}/plan.json"
        rc, text = said(bb.main, ["plan", *at, "--roster-ref", tip, *ones, "--name", "batch Y", "--keep-colliding", "--json", file])
        got = json.loads(Path(file).read_text())
        t("plan: origin/main is the base, the roster is read from its ref, the plan is written", rc == 0
          and (got["base"], got["batch"], [m["sha"] for m in got["members"]]) == (lab.base, "batch Y", [lab.one, lab.two, lab.far])
          and got["members"][0]["group"] == "R1-ONE")
        t("plan: the roster ref and file read are printed", text.startswith(f"ROSTER {tip}:{rosters}\n"))
        lab.git("push", "-q", "-f", "origin", f"{tip}:refs/heads/main")
        lab.git("fetch", "-q", "origin")
        with contextlib.redirect_stderr(io.StringIO()):
            base = ["plan", *at, "--base", lab.base]
            rc, text = said(bb.main, [*base, "--member", lab.one])
            t("plan: null, without --roster-ref a roster that knows a candidate is read", rc == 0 and f"ROSTER origin/main:{rosters}" in text and "MEMBER" in text)
            rc, text = said(bb.main, [*base, "--member", lab.two])
            t("plan: one that knows no candidate refuses and asks for --roster-ref", rc == 1 and "MEMBER" not in text
              and "REFUSE no candidate has a group in" in text and "--roster-ref" in text)
            rc, text = said(bb.main, [*base, "--roster-ref", tip, "--member", lab.two])
            t("plan: a roster the caller named is read all the same, and that is said", rc == 0 and "NOTE no candidate has a group in" in text and "MEMBER" in text)
            lab.git("push", "-q", "origin", f"{tip}:refs/heads/handoff/audit-r2-roster")
            rc, text = said(bb.main, [*base, "--member", lab.one])
            t("plan: an older round's roster is refused though it knows a candidate, the newer ref named", rc == 1
              and "REFUSE" in text and "--roster-ref origin/handoff/audit-r2-roster" in text and "MEMBER" not in text)
            rc, text = said(bb.main, [*base, "--roster-ref", newer, "--member", lab.one])
            t("plan: null, the newer one named is read", rc == 0 and f"ROSTER {newer}:{late}" in text and "REFUSE" not in text)
        lab.git("push", "-q", "origin", ":refs/heads/handoff/audit-r2-roster")
        lab.git("push", "-q", "-f", "origin", f"{lab.base}:refs/heads/main")
        lab.git("fetch", "-q", "origin")
        rc, text = said(bb.main, ["plan", *at, "--roster-ref", tip, "--member", lab.base])
        t("plan --member: a head without a verdict refuses, the base included", rc == 1 and "no verdict names this head" in text)
        lab.merge_ok("inbase", lab.base)
        text = said(bb.main, ["plan", *at, "--roster-ref", tip, "--member", lab.base, "--member", lab.one])[1]
        t("plan --member: a head already in the base says so, no other does", text.count("already in the base") == 1)
        lab.git("checkout", "-q", "-B", "by", lab.base)
        rc, text = said(bb.main, ["build", *at, "--plan", file])
        t("build from the command line stops with 3", rc == 3 and "STOPPED at two" in text)
        lab.git("merge", "--abort")
        lab.git("checkout", "-q", "bx")
        rc, text = said(bb.main, ["check", *at, "--plan", file])
        t("check: HEAD and origin/main are the defaults; the table names each merge",
          rc == 0 and f"HEAD {built}" in text and all(f"| `{m}` | `" in text for m in (lab.one, lab.two, lab.far)) and "the base" not in text)
        firsts = lab.git("log", "--first-parent", "--reverse", "--format=%h", "--abbrev=12", f"{lab.base}..{built}").split()
        t("check: the table's merge is the one that brought the member",
          all(f"| `{m}` | `{by}` |" in text for m, by in zip((lab.one, lab.two, lab.far), firsts)))
        t("check: a member the base holds is the base's", "| the base |" in said(
            bb.main, ["check", *at, "--roster-ref", tip, "--base", lab.base, "--member", lab.base])[1])
        rc, text = said(bb.main, ["check", *at, "--roster-ref", tip, "--base", lab.base, *ones, "--head", lab.one, "--main", lab.base])
        t("check: members on the command line, another head", rc == 1 and f"two {lab.two[:12]}: not in the head" in text and "one: not" not in text)
        t("check: --join reaches the reading", "REFUSE --join nobody" in said(bb.main, ["check", *at, "--plan", file, "--join", "nobody"])[1])
        rc, text = said(bb.main, ["check", *at, "--roster-ref", tip, "--base", lab.base, "--member", lab.gone])
        t("check: a named member without a verdict refuses at once", rc == 1 and "\nREFUSE" in text and "HEAD" not in text)
        (Path(d) / "body").write_text("nothing\n")
        rc, text = said(bb.main, ["check", *at, "--plan", file, "--body", f"{d}/body"])
        t("check --body: one refusal each for head and verdict", rc == 1 and text.count("the body does not name") == 6)
        old = got["members"][0] | {"verdict_ref": "refs/heads/probe/old", "verdict": "old"}
        (Path(d) / "old").write_text(json.dumps(got | {"members": [old]}))
        t("check: the verdict is read again, not taken from the plan", "probe/old" not in said(bb.main, ["check", *at, "--plan", f"{d}/old"])[1])
        for argv in (["check", *at], ["check", *at, "--base", lab.base], ["build", *at], []):
            with contextlib.redirect_stderr(io.StringIO()) as err:
                try:
                    rc = said(bb.main, argv)[0]
                except SystemExit as e:
                    rc = f"usage {e.code}"
            t(f"misused: {' '.join(argv[:1] + argv[3:4]) or 'no command'}", rc == "usage 2" and "usage" in err.getvalue())
        lab.git("config", "--unset", "merge.capsum.driver")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            codes = [said(bb.main, argv)[0] for argv in (["plan", *at, "--roster-ref", tip, *ones], ["build", *at, "--plan", file],
                                                         ["check", *at, "--plan", file])]
        t("every command refuses a clone without the drivers, exit 2", codes == [2, 2, 2] and err.getvalue().count("not installed: capsum") == 3)
        lab.git("config", "merge.capsum.driver", "python3 driver.py %O %A %B")
    (repo / "stray").unlink()
    return plan


def check_cases(lab: Lab, t, plan: dict) -> None:
    repo = lab.repo
    built = lab.git("rev-parse", "HEAD")

    def go(head, members=None, base=lab.base, **kw):
        ms = [bb.Member(**m) for m in plan["members"]] if members is None else members
        (repo / "stray").write_text("x\n")  # an unclean checkout: `job_cases` has the clean one
        try:
            return said(bb.check, repo, base, head, base, ms, lab.verdicts(), **kw)
        finally:
            (repo / "stray").unlink()

    rc, text = go(built)
    t("check: every member in, exit 0", rc == 0 and "CHECK ok" in text)
    t("check: a machine's merge is mechanical, a resolved one needs review", text.count("MECHANICAL") == 2
      and text.count("NEEDS-REVIEW") == 1 and "resolved by hand: a.txt | Merge two" in text)
    t("check: null, a checkout with a stray file reads no scripts", "SCRIPTS unread" in go(lab.base, [])[1])
    fix = lab.commit("repair", {"c.txt": "c\n"})
    text = go(fix)[1]
    t("check: a repair commit is listed alone", f"NEEDS-REVIEW {fix[:12]} repair: c.txt" in text)
    lab.verdict(f"probe/pre-x-batch-{fix[:8]}", f"Fix review: merge {fix}")
    rc, text = go(fix, join=["x-batch"])
    t("check: the verdict on the join covers what it holds", rc == 0 and "NEEDS-REVIEW" not in text and "UNLISTED" not in text
      and text.count("REVIEWED by probe/pre-x-batch") == 2)
    text = go(fix)[1]
    t("check: a reviewed head nobody listed clears nothing that stands on a member, and is named", "REVIEWED by" not in text
      and text.count("NEEDS-REVIEW unless x-batch's verdict judged the join") == 2 and f"UNLISTED x-batch {fix[:12]} probe/pre-x-batch-" in text)
    top = lab.commit("lane on the batch", {"lane.txt": "l\n"})
    lab.merge_ok("lane", top)
    text = go(top, join=["x-batch"])[1]
    t("check: beside the verdict on the join a lane's own clears only itself, never by silence", text.count("REVIEWED by probe/pre-x-batch") == 2
      and f"NEEDS-REVIEW unless lane's verdict judged the join {top[:12]} repair: lane.txt" in text and text.count("UNLISTED") == 1)
    rc, text = go(fix, join=["nobody"])
    t("check: --join with an item no verdict in the head carries refuses", rc == 1 and "REFUSE --join nobody" in text)
    lab.verdict(f"probe/pre-x-batch-{fix[:8]}-local2", f"Fix review: blocked {fix} class-open: again")
    text = go(fix, join=["x-batch"])[1]
    t("check: a join whose verdict is blocked again clears nothing", "REVIEWED by" not in text and "NEEDS-REVIEW" in text)
    lab.merge_ok("twin", fix)
    lab.merge_ok("x-batch", fix)
    lab.verdict(f"probe/pre-askew-{fix[:8]}", f"Fix review: merge {fix}", f"{lab.one}\n")
    lab.merge_ok("twin", fix)
    t("check: a verdict whose evidence names another head joins nothing", "REFUSE --join askew" in go(fix, join=["askew"])[1])
    t("check: of two items on one commit the one named as the join clears", "NEEDS-REVIEW" not in go(fix, join=["twin"])[1])
    side = lab.head("side", {"side.txt": "1\n"})
    lab.merge_ok("side", side)
    lab.git("checkout", "-q", "--detach", lab.one)
    lab.git("merge", "-q", "--no-ff", "-m", "Merge side", side)
    beside = lab.git("rev-parse", "HEAD")
    text = go(beside, [bb.Member("one", lab.one)])[1]
    t("check: null, a reviewed head that stands on no member clears its own commits", f"REVIEWED by probe/pre-side-{side[:8]}-local {side[:12]}" in text
      and "NEEDS-REVIEW" not in text and "UNLISTED" not in text)
    lab.git("checkout", "-q", "--detach", side)
    over = lab.commit("over side", {"over.txt": "1\n"})
    lab.merge_ok("over", over)
    text = go(over, [])[1]
    t("check: nor does a verdict clear what stands on another item's reviewed head", f"REVIEWED by probe/pre-side-{side[:8]}-local {side[:12]}" in text
      and f"NEEDS-REVIEW unless over's verdict judged the join {over[:12]}" in text)
    lab.verdict(f"probe/pre-side-r2-{over[:8]}", f"Fix review: merge {over}")
    t("check: null, the item's own next round does", "NEEDS-REVIEW" not in go(over, [])[1])
    low = lab.head("low", {"low.txt": "1\n"})
    tall = lab.head("tall", {"tall.txt": "1\n"}, at=low)
    fork = lab.head("fork", {"fork.txt": "1\n"}, at=low)
    lab.git("merge", "-q", "--no-ff", "-m", "Merge tall", tall)
    lab.merge_ok("fork", lab.git("rev-parse", "HEAD"))
    t("check: nor what stands on an older commit of a member", f"NEEDS-REVIEW unless fork's verdict judged the join {fork[:12]} repair: fork.txt"
      in go(lab.git("rev-parse", "HEAD"), [bb.Member("tall", tall)])[1])
    t("check: a member the base holds is under everything and withholds nothing", "NEEDS-REVIEW" not in go(over, [bb.Member("root", lab.base)])[1])
    t("check: a head that main holds is refused, with the way to read it", "--main" in refuses(
        bb.check, repo, lab.base, fix, fix, [], lab.verdicts()))
    lab.git("checkout", "-q", "--detach", lab.one)
    bb.run(repo, "merge", "--no-commit", "--no-ff", lab.far)
    sly = lab.commit("quiet edit", {"b.txt": edit(5, "SLY")})
    text = go(sly, [bb.Member("one", lab.one), bb.Member("far", lab.far)])[1]
    t("check: an edit inside a clean merge is found", f"NEEDS-REVIEW {sly[:12]} edited in a clean merge: b.txt" in text)
    lab.git("checkout", "-q", "--detach", lab.one)
    bb.run(repo, "merge", lab.two, ok=(1,))
    raw = lab.commit("markers stay", {"b.txt": edit(5, "MORE")})
    rc, text = go(raw, [bb.Member("one", lab.one), bb.Member("two", lab.two)])
    t("check: committed conflict markers refuse", rc == 1 and "conflict markers committed in a.txt" in text)
    t("check: an edit beside the conflict is named", "outside the conflict: b.txt" in text)
    rc, text = go(built, [bb.Member("host", lab.host)])
    t("check: a member that is not in the head, and one without a verdict, refuse",
      rc == 1 and "host" in text and "not in the head" in text and "no verdict names this head" in text)
    lab.merge_ok("host", lab.host)
    text = go(lab.host, [bb.Member("one", lab.one), bb.Member("host", lab.host)], base=lab.newer)[1]
    t("check: a member cut from the batch does not hide the batch's merges",
      f"NEEDS-REVIEW unless host's verdict judged it {lab.host[:12]} resolved by hand: a.txt" in text)
    t("check: null, a member that holds no other is not opened", "own commits=0" in go(lab.host, [bb.Member("host", lab.host)], base=lab.newer)[1])
    whole = "".join(f"{m['sha']} {m['verdict_ref'].removeprefix('refs/heads/')}\n" for m in plan["members"])
    t("check: a body that names every head and verdict passes", go(built, body=whole)[0] == 0)
    rc, text = go(built, body=whole.replace(lab.two + " ", ""))
    t("check: a body without a member's head refuses", rc == 1 and "the body does not name two's head" in text)
    x, y = (lab.head(f"row{i}", {"tests/x_budgets.json": f'{{"rows": {{"size": {i}}}, "at": "x"}}\n'}) for i in (8, 11))
    rows = bb.budget_rows(repo, lab.base, y, [bb.Member("x", x), bb.Member("y", y)])
    t("check: a raised budget row, moved by two members", rows == ["tests/x_budgets.json rows.size: 9 -> 11 RAISED moved by 2 members, measure it again"])
    same = [bb.Member("x", x), bb.Member("w", lab.head("row8b", {"tests/x_budgets.json": '{"rows": {"size": 8}, "at": "z"}\n'}))]
    t("check: a row two members moved is printed though the join leaves it", bb.budget_rows(repo, lab.base, lab.commit("back", {
        "tests/x_budgets.json": '{"rows": {"size": 9}, "at": "q"}\n'}), same) == ["tests/x_budgets.json rows.size: 9 -> 9 moved by 2 members, measure it again"])
    t("check: null, a row one member moved and the join left", bb.budget_rows(repo, lab.base, lab.git("rev-parse", "HEAD"), same[:1]) == [])
    t("check: one member's row is not said to be shared", bb.budget_rows(repo, lab.base, x, same[:1]) == ["tests/x_budgets.json rows.size: 9 -> 8"])
    t("a list of files is cut at twelve and counted", bb.some(["f"] * 12) == " ".join("f" * 12) and bb.some(["f"] * 13).endswith(" f and 1 more"))
    t("check: null, a row nobody moved is not printed", bb.budget_rows(repo, lab.base, lab.one, [bb.Member("one", lab.one)]) == [])


def job_cases(lab: Lab, t) -> None:
    pick = json.dumps({"mode": "scoped", "reason": "", "run": ["tests/a.py", "tests/b.py"], "changed": ["b.txt"]})
    split = json.dumps({"n": 2, "s": {"tests/a.py": 1, "tests/b.py": 2, "tests/c.py": 2}})
    head = lab.head("tools", {"tests/closure.py": f"print({pick!r})\n", "tools/ci/shards.py": f"import sys\nassert open(sys.argv[-1]).read() == 'b.txt\\n'\nprint('fast_plan=' + {split!r})\n",
                              "hacs.json": '{"homeassistant": "2025.6.0"}'})
    lab.head("shards", {"tools/ci/shards.py": "import sys\nprint('fast_plan=' + sys.argv[0] * 0)\nsys.exit('no plan today')\n"}, at=head)
    t("jobs: shards that give no plan are an error", "no plan today" in refuses(bb.jobs, lab.repo, lab.base))
    lab.head("closure", {"tests/closure.py": "raise SystemExit('no table')\n"}, at=head)
    t("jobs: a selection that fails is an error", "no table" in refuses(bb.jobs, lab.repo, lab.base))
    lab.git("checkout", "-q", head)
    whole = 'X = 1\nREQUIRED = {"wave": r"^@wave$", "suite": r"tests/run\\.sh"}\n'
    with tempfile.TemporaryDirectory() as d:
        rc, text = said(bb.check, lab.repo, lab.base, head, lab.base, [], [], whole=whole, box_plan=f"{d}/plan",
                        skip_mutation_gate=True)
        lines = (Path(d) / "plan").read_text().splitlines()
    t("jobs: numbered from 1", "JOB 1 fold_ledger" in text and "not held against" not in text)
    t("jobs: the selected scripts by box, one not selected left out", rc == 0 and "SCRIPTS mode=scoped 2 scripts" in text
      and "BOX suite 1/2: tests/a.py\n" in text and "BOX suite 2/2: tests/b.py\n" in text)
    rc, text = said(bb.check, lab.repo, lab.base, head, lab.base, [], [], whole=whole.replace("}", ', "moon": "moon"}'),
                    skip_mutation_gate=True)
    t("jobs: a required step the plan lacks refuses", rc == 1 and "REFUSE the box plan lacks moon" in text)
    t("jobs: without the box script's table that is said", "JOBS not held against" in said(
        bb.check, lab.repo, lab.base, head, lab.base, [], [], skip_mutation_gate=True)[1])
    t("jobs: one real start of Home Assistant, the last job", [x for x in lines if "nightly_ha_local" in x] == lines[-1:] and lines[-1].endswith(" 2025.6.0"))
    t("jobs: the box script's required steps are held against the plan", bb.required_missing(whole, ["@wave"]) == ["suite"]
      and bb.required_missing(whole, lines) == [])
    t("jobs: a file without that table is an error", "REQUIRED" in refuses(bb.required_missing, "X = 1\n", []))




def track_and_gate_cases(lab: Lab, t) -> None:
    """Round 13 Track A/B partitioning, Track S SERIAL exclusion, size caps, closing-ref union & mutation gate."""
    repo = lab.repo
    # Put CODEOWNERS on base so Track S code-owned path detection is tested against a real file.
    base2 = lab.commit("add codeowners", {
        ".github/CODEOWNERS": "/dev/governance/roles/ @tvofi\n",
        "tests/golden/claimed_drift.txt": "claims-for: 1.0.0\n",
        "tests/golden/other.txt": "ok\n",
        "custom_components/heatpump_optimizer/a.py": "x = 1\n",
        "custom_components/heatpump_optimizer/b.py": "y = 1\n",
    })
    lab.git("push", "-q", "-f", "origin", f"{base2}:refs/heads/main")
    lab.git("fetch", "-q", "origin")

    # Track A head (docs/tools outside coverage), Track B heads (production + tests/)
    ha = lab.head("doc-a", {"docs/guide.md": "hello\n"}, at=base2)
    hb1 = lab.head("prod-1", {"custom_components/heatpump_optimizer/a.py": "x = 2\n" + "z = 1\n" * 10}, at=base2)
    hb2 = lab.head("prod-2", {"custom_components/heatpump_optimizer/b.py": "y = 2\n" + "w = 1\n" * 10}, at=base2)
    htest = lab.head("test-1", {"tests/unit_new.py": "assert True\n"}, at=base2)

    # Track S heads: budget raise, code-owned policy, claimed_drift; plus null controls (budget lower, non-claim golden)
    hs_bud = lab.head("ser-bud", {"tests/x_budgets.json": '{"rows": {"size": 12}, "at": "x"}\n'}, at=base2)
    hn_bud = lab.head("ok-bud", {"tests/x_budgets.json": '{"rows": {"size": 7}, "at": "x"}\n'}, at=base2)
    hs_own = lab.head("ser-own", {"dev/governance/roles/orchestrator.md": "rule\n"}, at=base2)
    hs_clm = lab.head("ser-clm", {"tests/golden/claimed_drift.txt": "claims-for: 1.0.0\nfoo +\n"}, at=base2)
    hn_gld = lab.head("ok-gld", {"tests/golden/other.txt": "changed\n"}, at=base2)

    for name, sha in (("doc-a", ha), ("prod-1", hb1), ("prod-2", hb2), ("test-1", htest),
                      ("ser-bud", hs_bud), ("ok-bud", hn_bud), ("ser-own", hs_own),
                      ("ser-clm", hs_clm), ("ok-gld", hn_gld)):
        lab.merge_ok(name, sha)

    # Publish a handoff-body ref for prod-2 carrying Fixes #702
    body_blob = bb.run(repo, "hash-object", "-w", "--stdin", stdin="Summary\n\nFixes #702\n").stdout.strip()
    body_tree = bb.run(repo, "mktree", stdin=f"100644 blob {body_blob}\tBODY.md\n").stdout.strip()
    body_c = bb.run(repo, "-c", "user.name=t", "hash-object", "-t", "commit", "-w", "--stdin",
                    stdin=f"tree {body_tree}\nauthor t <t@e> 1700000100 +0000\ncommitter t <t@e> 1700000100 +0000\n\nb\n").stdout.strip()
    lab.git("push", "-q", "origin", f"{body_c}:refs/heads/handoff-body/prod-2")

    rosters = "dev/programme/rosters/wave-r1-groups.json"
    roster_obj = {"groups": [
        group("R1-DOC-A", "handoff", ha),
        {**group("R1-PROD-1", "handoff", hb1), "issues": [700, 701], "fixes": [701]},
        {**group("R1-PROD-2", "handoff", hb2), "issues": [703], "fixes": []},
        group("R1-TEST-1", "handoff", htest),
        group("R1-SER-BUD", "handoff", hs_bud),
        group("R1-OK-BUD", "handoff", hn_bud),
        group("R1-SER-OWN", "handoff", hs_own),
        group("R1-SER-CLM", "handoff", hs_clm),
        group("R1-OK-GLD", "handoff", hn_gld),
    ]}
    rtip = lab.head("r1-roster", {rosters: json.dumps(roster_obj)}, at=base2)
    at = ["--repo", str(repo), "--base", base2, "--roster-ref", rtip]

    # 1. Cross-track mixing refusal + null controls + --track / --allow-mixed
    rc, text = said(bb.main, ["plan", *at, "--member", ha, "--member", hb1])
    t("track: mixing Track A and Track B refuses by default", rc == 1 and "REFUSE cross-track mix" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", ha, "--member", htest])
    t("track: mixing Track A with tests/ (coverage lane) refuses by default", rc == 1 and "REFUSE cross-track mix" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", ha, "--member", hb1, "--allow-mixed"])
    t("track: --allow-mixed admits both tracks", rc == 0 and "TRACK mixed" in text and "PLAN members=2" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", ha, "--member", hb1, "--track", "A"])
    t("track: --track A keeps only Track A and leaves Track B",
      rc == 0 and "TRACK A" in text and f"MEMBER doc-a {ha}" in text and "track B (excluded by --track A)" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", ha, "--member", hb1, "--track", "B"])
    t("track: --track B keeps only Track B and leaves Track A",
      rc == 0 and "TRACK B" in text and f"MEMBER prod-1 {hb1}" in text and "track A (excluded by --track B)" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", ha])
    t("track: null control, pure Track A passes", rc == 0 and "TRACK A" in text and "PLAN members=1" in text)

    # 2. Track S auto-exclusion + null controls
    rc, text = said(bb.main, ["plan", *at, "--member", hb1, "--member", hs_bud, "--member", hs_own, "--member", hs_clm])
    t("track S: budget raise, code-owned policy, and claimed_drift emit SERIAL and are excluded",
      rc == 0 and f"SERIAL {hs_bud} raises budget cap" in text
      and f"SERIAL {hs_own} touches code-owned path" in text
      and f"SERIAL {hs_clm} modifies claim file" in text
      and "PLAN members=1 left=0 serial=3" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", hn_bud, "--member", hn_gld])
    t("track S: null controls (budget lower, non-claim golden) are NOT excluded as SERIAL",
      rc == 0 and "SERIAL " not in text and "PLAN members=2 left=0 serial=0" in text)

    # 3. Track B size-cap split (--max-prod-files and --max-prod-loc) + null control
    rc, text = said(bb.main, ["plan", *at, "--member", hb1, "--member", hb2, "--max-prod-files", "1"])
    t("size cap: --max-prod-files=1 splits second production member into LEFT",
      rc == 0 and "PLAN members=1 left=1" in text and "exceeds Track B cap" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", hb1, "--member", hb2, "--max-prod-loc", "15"])
    t("size cap: --max-prod-loc=15 splits second production member into LEFT",
      rc == 0 and "PLAN members=1 left=1" in text and "exceeds Track B cap" in text)
    rc, text = said(bb.main, ["plan", *at, "--member", hb1, "--member", hb2, "--max-prod-files", "45", "--max-prod-loc", "3500"])
    t("size cap: null control within default caps keeps both members",
      rc == 0 and "PLAN members=2 left=0" in text)

    # 4. Joined Track B build + check: constituent Fixes #<N> refusal & mutation --max 0 gate
    with tempfile.TemporaryDirectory() as d:
        pfile = f"{d}/bplan.json"
        rc, _ = said(bb.main, ["plan", *at, "--member", hb1, "--member", hb2, "--json", pfile])
        t("track B plan writes json with track=B", rc == 0 and json.loads(Path(pfile).read_text())["track"] == "B")
        lab.git("checkout", "-q", "-B", "tb", base2)
        rc, _ = said(bb.main, ["build", "--repo", str(repo), "--plan", pfile])
        t("track B build succeeds cleanly", rc == 0)

        # Install minimal closure.py / shards.py / hacs.json + failing mutation_table.py to test mutation gate
        pick = json.dumps({"mode": "scoped", "reason": "", "run": ["tests/a.py"], "changed": ["a.py"]})
        split = json.dumps({"n": 1, "s": {"tests/a.py": 1}})
        lab.commit("add stub gates", {
            "tests/closure.py": f"print({pick!r})\n",
            "tools/ci/shards.py": f"print('fast_plan=' + {split!r})\n",
            "hacs.json": '{"homeassistant": "2025.6.0"}\n',
            "tests/mutation_table.py": "import sys; print('1 unpinned site'); sys.exit(1)\n",
        })
        vs = lab.verdicts()
        v1 = bb.ruling(vs, hb1)[0].ref.removeprefix("refs/heads/")
        v2 = bb.ruling(vs, hb2)[0].ref.removeprefix("refs/heads/")
        b_missing = Path(d) / "body_missing.md"
        b_missing.write_text(f"{hb1} {v1}\n{hb2} {v2}\nFixes #701\nR1-B1-EXTRA\n")
        rc, text = said(bb.main, ["check", "--repo", str(repo), "--roster-ref", rtip,
                                  "--plan", pfile, "--body", str(b_missing)])
        b_groups = [m.get("group") for m in json.loads(Path(pfile).read_text())["members"] if m.get("group")]
        t("check: refuses missing constituent Fixes (#702 from handoff-body, #703 from roster), missing roster group, AND failing mutation gate",
          rc == 1
          and bool(b_groups)
          and all(f"omits roster group {g} for " in text for g in b_groups)
          and "omits closing reference for prod-2's issue #702" in text
          and "omits closing reference for prod-2's issue #703" in text
          and "issue #700" not in text
          and "REFUSE mutation gate failed" in text)
        t("message: emits Group trailer when set and omits it when empty",
          "Group: R1-ONE\n" in bb.message(bb.Member("one", hb1, "refs/heads/v", "c" * 40, "Fix review: merge x", group="R1-ONE"), "batch")
          and "Group:" not in bb.message(bb.Member("two", hb2, "refs/heads/v", "c" * 40, "Fix review: merge y"), "batch"))
        t("member_table: includes group column with roster group or '-'",
          "| item | group | reviewed sha |" in text
          and all(f"| {g} | `" in text for g in b_groups))

        # Fix mutation_table.py to exit 0 and complete body with all closing refs and roster groups (null control)
        lab.commit("pin mutants", {
            "tests/mutation_table.py": "import sys; assert '--max' in sys.argv and '0' in sys.argv; sys.exit(0)\n",
        })
        b_ok = Path(d) / "body_ok.md"
        b_ok.write_text(f"{hb1} {v1}\n{hb2} {v2}\n" + "\n".join(b_groups) + "\nFixes #701\nCloses #702\nFixes #703\n")
        rc, text = said(bb.main, ["check", "--repo", str(repo), "--roster-ref", rtip,
                                  "--plan", pfile, "--body", str(b_ok)])
        t("check: null control with all constituent closing refs, roster groups, and clean --max 0 mutation gate passes",
          rc == 0 and "MUTATION ok: 0 unpinned changed sites" in text and "CHECK ok:" in text)
        # Inconclusive mutation_table.py (exit 0 with MUTATION TABLE INCONCLUSIVE) must REFUSE
        lab.commit("inconclusive mutants", {
            "tests/mutation_table.py": "import sys; print('MUTATION TABLE INCONCLUSIVE: baseline red'); sys.exit(0)\n",
        })
        rc, text = said(bb.main, ["check", "--repo", str(repo), "--roster-ref", rtip,
                                  "--plan", pfile, "--body", str(b_ok)])
        t("check: refuses MUTATION TABLE INCONCLUSIVE even when mutation_table.py exits 0",
          rc == 1 and "REFUSE mutation gate inconclusive" in text and "MUTATION ok" not in text)
        # Missing default roster prints explicit NOTE rather than silently skipping
        rc, text = said(bb.main, ["check", "--repo", str(repo), "--plan", pfile, "--skip-mutation-gate"])
        t("check: prints NOTE when default roster is unread", "NOTE roster unread" in text)


def self_test() -> int:
    ran = failed = 0

    def t(name: str, ok: bool) -> None:
        nonlocal ran, failed
        ran, failed = ran + 1, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    with throwaway_git_environ():
        for cases in ((verdict_cases,), (read_cases,), (discover_cases,), (propose_cases, build_cases, command_cases, check_cases), (job_cases,), (track_and_gate_cases,)):
            with tempfile.TemporaryDirectory() as d:
                lab, got = Lab(Path(d)), None
                for fn in cases:
                    got = fn(lab, t, got) if got else fn(lab, t)
    print(f"batch_build self-test: {ran} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(self_test())
