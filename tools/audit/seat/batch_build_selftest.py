#!/usr/bin/env python3
"""The self-test of batch_build.py: `python3 tools/audit/seat/batch_build.py --self-test`.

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


def discover_cases(lab: Lab, t) -> None:
    h = {n: lab.head(f"d{n}", {f"d{n}.txt": "1\n"}) for n in ("free", "taken", "done", "old", "waits", "behind", "part", "lone")}
    h["new"] = lab.head("dnew", {"dold.txt": "2\n"})
    for n in ("free", "taken", "done", "waits", "behind", "lone"):
        lab.merge_ok(f"d{n}", h[n])
    lab.merge_ok("dold", h["old"])
    lab.verdict(f"probe/pre-dold-{h['new'][:8]}-local", f"Fix review: blocked {h['new']} class-open: again")
    lab.merge_ok("dpart-p1", h["part"])
    lab.merge_ok("dmain", lab.base)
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
    t("discover: the open heads, in roster order, the unknown one last", names == ["dwaits", "dbehind", "dfree", "dpart-p1", "dlone"])
    t("discover: a head in the base is not listed at all", not any(x.startswith("dmain") for x in [*names, *why]))
    t("discover: a head another batch holds is left out by that batch's name; a comms ref is no batch",
      why[f"dtaken {h['taken'][:12]}"] == "in batch handoff-wip/r1-batch-z")
    t("discover: a closed group's head is left out", why[f"ddone {h['done'][:12]}"] == "R1-DDONE is done")
    t("discover: a blocked newer head hides the older merge", not any(x.startswith("dold") for x in [*names, *why]))
    by = {m.name: m for m in found}
    t("a head without a group says so", by["dlone"].notes == ["no roster group found"] and not by["dfree"].notes)
    t("a part finds its group inside the id", by["dpart-p1"].group == "R1-DPART-LONG-NAME")
    t("a body is the item's last round, and a part never takes another part's",
      by["dfree"].body.startswith("handoff-body/x-dfree-r2 at ") and by["dpart-p1"].body == "")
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
    t("heads that touch one file apart join", go(["one", "far", "other"])[:2] == (["one", "far", "other"], {}))
    t("of two that collide the first stays, the other names file and member",
      go(["one", "two", "far"])[:2] == (["one", "far"], {"two": "collides with one: a.txt"}))
    big = lab.head("big", {"a.txt": edit(2, "BIG"), "b.txt": edit(2, "BIG")})
    M["big"], none[big] = bb.Member("big", big), set()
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
    for first, second, word in ((gone, kept, "deleted here"), (kept, gone, "deleted by the incoming head")):
        lab.git("checkout", "-q", "--detach", first)
        bb.run(repo, "merge", second, ok=(1,))
        t(f"packet: no hunk, {word}", word in bb.packet(repo, lab.base, bb.Member("x", second), [], ["b.txt"]))
        lab.git("reset", "-q", "--hard")
    lab.git("checkout", "-q", "bx")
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
    text = go(fix)[1]
    t("check: a verdict on the batch's own commit covers what it holds", "NEEDS-REVIEW" not in text and text.count("REVIEWED by probe/pre-x-batch") == 2)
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
    t("check: null, a row nobody moved is not printed", bb.budget_rows(repo, lab.base, lab.one, [bb.Member("one", lab.one)]) == [])


def job_cases(lab: Lab, t) -> None:
    pick = json.dumps({"mode": "scoped", "reason": "", "run": ["tests/a.py", "tests/b.py"], "changed": ["b.txt"]})
    split = json.dumps({"n": 2, "s": {"tests/a.py": 1, "tests/b.py": 2, "tests/c.py": 2}})
    head = lab.head("tools", {"tests/closure.py": f"print({pick!r})\n", "tools/ci/shards.py": f"print('fast_plan=' + {split!r})\n",
                              "hacs.json": '{"homeassistant": "2025.6.0"}'})
    whole = 'X = 1\nREQUIRED = {"wave": r"^@wave$", "suite": r"tests/run\\.sh"}\n'
    with tempfile.TemporaryDirectory() as d:
        rc, text = said(bb.check, lab.repo, lab.base, head, head, [], [], whole=whole, box_plan=f"{d}/plan")
        lines = (Path(d) / "plan").read_text().splitlines()
    t("jobs: the selected scripts by box, one not selected left out", rc == 0 and "SCRIPTS mode=scoped 2 scripts" in text
      and "BOX suite 1/2: tests/a.py\n" in text and "BOX suite 2/2: tests/b.py\n" in text)
    t("jobs: one real start of Home Assistant, the last job", [x for x in lines if "nightly_ha_local" in x] == lines[-1:] and lines[-1].endswith(" 2025.6.0"))
    t("jobs: the box script's required steps are held against the plan", bb.required_missing(whole, ["@wave"]) == ["suite"]
      and bb.required_missing(whole, lines) == [])
    t("jobs: a file without that table is an error", "REQUIRED" in refuses(bb.required_missing, "X = 1\n", []))


def self_test() -> int:
    ran = failed = 0

    def t(name: str, ok: bool) -> None:
        nonlocal ran, failed
        ran, failed = ran + 1, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    with throwaway_git_environ():
        for cases in ((verdict_cases,), (discover_cases,), (propose_cases, build_cases, check_cases), (job_cases,)):
            with tempfile.TemporaryDirectory() as d:
                lab, got = Lab(Path(d)), None
                for fn in cases:
                    got = fn(lab, t, got) if fn is check_cases else fn(lab, t)
    print(f"batch_build self-test: {ran} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(self_test())
