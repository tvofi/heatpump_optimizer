#!/usr/bin/env python3
"""Read every ref that arrived on origin since the last pass, and name those whose content publishes a host or a credential.

    python3 -I tools/audit/seat/origin_scan.py scan --state DIR [-C <repo>] [--remote origin] [--budget 90] [--refs 400]
    python3 -I tools/audit/seat/origin_scan.py seed --state DIR [-C <repo>] [--remote origin]
    python3 -I tools/audit/seat/origin_scan.py accept --state DIR --ref <ref> --why <text>
    python3 -I tools/audit/seat/origin_scan.py --self-test

content_guard.py refuses a push before it leaves; it cannot stop one that never met it: a cloud seat's direct `git push
--no-verify`, a commit made through the GitHub API, a fork's pull request. This reads what arrived, whoever sent it.

WHAT IT READS: the refs `git ls-remote` lists (branches, tags, pull request heads, receipts) whose commit it has not judged.
Each is fetched under refs/origin-scan/, judged by content_guard.judge_push against main and every commit already judged, and
the fetched ref is dropped. `seed` records the refs as they stand without reading them: for the day a full scan was done by hand.

The name of every ref is judged too, each pass, whether its commit is new or not.

OUTPUT: `ORIGIN-LEAK <ref> <sha8> <class> <path> <n>` for each finding, never the matched text, the path `(ref name)` for the
name itself, and `ORIGIN-UNREAD <ref> <why>`
for a ref it could not judge. A finding stands until its ref is gone or moved, or is accepted by `accept` at that commit.
Exit 0 with nothing to say, 1 with lines, 2 when origin could not be listed. Unread refs are tried again next pass.
A pass ends at --refs or on its --budget, keeps what it judged, and says `ORIGIN-LEFT <n>`; the next goes on behind the last ref it judged.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content_guard as cg  # noqa: E402
import ref_privacy as rp  # noqa: E402

BATCH = 20
SCRATCH = "refs/origin-scan/"


def git(repo: str, *a: str, stdin: str | None = None, check: bool = True, timeout: float = 200) -> str:
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, input=None if stdin is None else stdin.encode(), timeout=timeout)
    if check and r.returncode:
        raise cg.Unread(f"git {a[0]} rc={r.returncode}")
    return r.stdout.decode("utf-8", "replace")


def listed(repo: str, remote: str) -> dict[str, str]:
    """{ref: sha} on the remote; a pull request's /merge ref is GitHub's own composition of two judged commits."""
    out = {}
    for ln in git(repo, "ls-remote", remote).splitlines():
        sha, _, ref = ln.partition("\t")
        if ref.startswith("refs/") and not ref.endswith(("^{}", "/merge")):
            out[ref] = sha
    if not out:
        raise cg.Unread("the remote lists no ref")
    return out


def load(state: Path) -> dict:
    try:
        d = json.loads((state / "origin-scan.json").read_text())
    except FileNotFoundError:
        return {"seen": {}, "found": {}, "accepted": {}, "cursor": "", "names": {}}
    return {"seen": d["seen"], "found": d["found"], "accepted": d.get("accepted", {}), "cursor": d.get("cursor", ""), "names": d.get("names", {})}


def save(state: Path, d: dict) -> None:
    state.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=state, prefix=".origin-scan.")
    with os.fdopen(fd, "w") as fh:
        json.dump(d, fh, indent=0, sort_keys=True)
    os.replace(tmp, state / "origin-scan.json")


def leaking_names(live: dict[str, str], ident) -> dict[str, dict]:
    """{ref: its commit and one line per class} for each ref whose own name publishes a host. A clean chunk is judged once."""
    refs, out = sorted(live), {}
    for i in range(0, len(refs), cg.CHUNK):
        part = refs[i:i + cg.CHUNK]
        if rp.leaks("\n".join(part), ident):
            out.update({r: {"sha": live[r], "lines": [f"{c} (ref name) 1" for c in got]} for r in part if (got := rp.leaks(r, ident))})
    return out


def scan(repo: str, remote: str, state: Path, budget: float, out=print, limit: int = 400) -> int:
    t0 = time.monotonic()
    d = load(state)
    try:
        live = listed(repo, remote)
        git(repo, "fetch", "-q", "--no-tags", "--refmap=", remote, "+refs/heads/main:" + SCRATCH + "main")
    except (cg.Unread, subprocess.TimeoutExpired) as e:
        out(f"ORIGIN-UNREAD all {e if isinstance(e, cg.Unread) else 'timed out'}")
        return 2
    ident = rp.Identity.of_host()
    judged = {s for s in d["seen"].values()}
    todo = [(r, s) for r, s in sorted(live.items()) if d["seen"].get(r) != s and r != "refs/heads/main"]
    unread = {}
    main = git(repo, "rev-parse", SCRATCH + "main").strip()
    stands = {f["sha"]: f for f in d["found"].values()}  # as the last pass left it: refs may trade commits in one pass
    for ref, sha in [x for x in todo if x[1] in judged]:  # the same commit under a new name: what was found there, or nothing
        d["seen"][ref] = sha
        d["found"].pop(ref, None)
        if sha in stands:
            d["found"][ref] = {**stands[sha]}
    todo = sorted((x for x in todo if x[1] not in judged), key=lambda x: (x[0] <= d["cursor"], x[0]))  # on from where the last pass ended
    waiting, saved = len(todo), t0
    todo = todo[:limit]
    for i in range(0, len(todo), BATCH):
        if time.monotonic() - t0 > budget:
            break
        part = todo[i:i + BATCH]
        specs = "".join(f"+{r}:{SCRATCH}n/{r[5:]}\n" for r, _ in part)
        fetched = subprocess.run(["git", "-C", repo, "fetch", "-q", "--no-tags", "--refmap=", "--stdin", remote],
                                 input=specs.encode(), capture_output=True, timeout=200).returncode == 0
        for ref, sha in part:
            if time.monotonic() - t0 > budget:
                break
            waiting -= 1
            d["cursor"] = ref
            if time.monotonic() - saved > 10:  # a pass that is stopped keeps what it did
                save(state, d)
                saved = time.monotonic()
            name = f"{SCRATCH}n/{ref[5:]}"
            if not fetched:
                subprocess.run(["git", "-C", repo, "fetch", "-q", "--no-tags", "--refmap=", remote, f"+{ref}:{name}"], capture_output=True, timeout=200)
            got = git(repo, "rev-parse", "--verify", "--quiet", name, check=False).strip()
            if not got:
                unread[ref] = "not fetched"
                continue
            try:
                was = d["seen"].get(ref)  # what was judged vouches only for work on top of it: a ref moved elsewhere is judged against main alone
                on_top = bool(was) and subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", was, got], capture_output=True).returncode == 0
                known = [main, *([was] if on_top else [])]
                hits = cg.judge_push(repo, [got], known, ident)
            except (cg.Unread, OSError, ValueError, IndexError, subprocess.TimeoutExpired) as e:
                unread[ref] = str(e) if isinstance(e, cg.Unread) else e.__class__.__name__
                continue
            d["seen"][ref] = got
            old = d["found"].pop(ref, None)
            lines = [ln.removeprefix("CONTENT ") for ln in cg.named(hits, ident)]
            if old and on_top:
                lines = sorted({*old["lines"], *lines})  # built on top of the leak: still published
            if lines:
                d["found"][ref] = {"sha": got, "lines": lines}
        drop = git(repo, "for-each-ref", "--format=delete %(refname)", SCRATCH + "n/")
        git(repo, "update-ref", "--stdin", stdin=drop)
        save(state, d)
    d["found"] = {r: f for r, f in d["found"].items() if r in live}
    d["seen"] = {r: s for r, s in d["seen"].items() if r in live}
    d["names"] = leaking_names(live, ident)
    save(state, d)
    n = 0
    for ref, f in sorted([*d["found"].items(), *d["names"].items()], key=lambda x: x[0]):
        if d["accepted"].get(ref, {}).get("sha") == f["sha"]:
            continue
        shown = "(name withheld)" if ref in d["names"] else ref
        for ln in f["lines"]:
            n += 1
            out(f"ORIGIN-LEAK {shown} {f['sha'][:8]} {ln}")
    for ref, why in sorted(unread.items()):
        n += 1
        out(f"ORIGIN-UNREAD {'(name withheld)' if ref in d['names'] else ref} {why}")
    if waiting:
        n += 1
        out(f"ORIGIN-LEFT {waiting} ref(s) that moved are not judged yet")
    return 1 if n else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=("scan", "seed", "accept"))
    ap.add_argument("--state", required=True, type=Path)
    ap.add_argument("-C", dest="repo", default=".")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--budget", type=float, default=90)
    ap.add_argument("--refs", type=int, default=400)
    ap.add_argument("--ref")
    ap.add_argument("--why")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        return scan(a.repo, a.remote, a.state, a.budget, limit=a.refs)
    d = load(a.state)
    if a.cmd == "seed":
        d["seen"] = listed(a.repo, a.remote)
    else:
        stands = d["found"].get(a.ref) or d["names"].get(a.ref)
        if not a.why or not stands:
            print("origin_scan: REFUSE: accept names a ref that stands as a finding, and why", file=sys.stderr)
            return 1
        d["accepted"][a.ref] = {"sha": stands["sha"], "why": a.why}
    save(a.state, d)
    print(f"origin_scan: {a.cmd}: {len(d['seen'])} ref(s) recorded, {len(d['found'])} standing, {len(d['accepted'])} accepted")
    return 0


def self_test() -> int:
    """A bare repository made here stands for origin; no network transport is allowed."""
    bad = 0

    def ok(name, got, want):
        nonlocal bad
        good = got == want
        bad += not good
        print(f"{'PASS' if good else 'FAIL'} {name}" + ("" if good else f": {got!r}, expected {want!r}"))

    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_environ, throwaway_git_init
    path = "/Users/" + "somebody"
    with tempfile.TemporaryDirectory() as t, throwaway_git_environ():
        os.environ["GIT_ALLOW_PROTOCOL"] = "file"
        bare, seat, here, state = t + "/origin.git", t + "/seat", t + "/here", Path(t, "state")
        throwaway_git_init(bare, "-q", "--bare", "-b", "main")
        for w in (seat, here):
            throwaway_git_init(w, "-q", "-b", "main")
            git(w, "remote", "add", "origin", bare)

        def commit(name, text, msg="c"):
            Path(seat, name).write_text(text)
            git(seat, "add", "-A")
            git(seat, "commit", "-q", "-m", msg)

        def run(**k):
            got = []
            rc = scan(here, k.get("remote", "origin"), state, k.get("budget", 60), got.append, limit=k.get("limit", 400))
            return rc, got

        commit("a", path + "/old\n")
        git(seat, "push", "-q", "origin", "main")
        ok("main alone says nothing: what it holds is published", run(), (0, []))
        git(seat, "checkout", "-q", "-b", "x")
        commit("b", "clean\n")
        git(seat, "push", "-q", "origin", "HEAD:refs/heads/handoff-wip/clean")
        ok("a clean new branch says nothing", run(), (0, []))
        commit("c", "at " + path + "/x\n")
        commit("c", "gone\n")
        sha = git(seat, "rev-parse", "HEAD").strip()[:8]
        git(seat, "push", "-q", "--no-verify", "origin", "HEAD:refs/heads/handoff-wip/leak")
        want = [f"ORIGIN-LEAK refs/heads/handoff-wip/leak {sha} host-path c 1"]
        ok("a leak pushed past the hook, and taken out in a later commit, is named", run(), (1, want))
        ok("... and stands on the next pass", run(), (1, want))
        git(seat, "push", "-q", "--no-verify", "origin", "HEAD:refs/tags/kept")
        ok("the same commit under a tag is named too", run(), (1, [*want, want[0].replace("heads/handoff-wip/leak", "tags/kept")]))
        git(seat, "push", "-q", "origin", ":refs/tags/kept")
        commit("d", "more\n")
        sha2 = git(seat, "rev-parse", "HEAD").strip()[:8]
        git(seat, "push", "-q", "--no-verify", "origin", "HEAD:refs/heads/handoff-wip/leak")
        want = [want[0].replace(sha, sha2)]
        ok("work on top of the leak does not clear it", run(), (1, want))
        ok("accept needs a reason", main(["accept", "--state", str(state), "--ref", "refs/heads/handoff-wip/leak"]), 1)
        main(["accept", "--state", str(state), "--ref", "refs/heads/handoff-wip/leak", "--why", "ruled"])
        ok("an accepted commit is quiet", run(), (0, []))
        commit("d", "still more\n")
        git(seat, "push", "-q", "--no-verify", "origin", "HEAD:refs/heads/handoff-wip/leak")
        ok("... until the ref moves", run()[0], 1)
        git(seat, "push", "-q", "-f", "origin", "main:refs/heads/handoff-wip/leak")
        ok("a rebuilt branch clears it", run(), (0, []))
        for name, move in (("whose clean top commit is amended", ("commit", "-q", "--amend", "--allow-empty", "-m", "another top")),
                           ("moved back to the leaking commit", ("reset", "-q", "--hard", "HEAD~1"))):
            git(seat, "checkout", "-q", "-B", "moved", "main")
            commit("m", "at " + path + "/m\n")
            git(seat, "commit", "-q", "--allow-empty", "-m", "a clean top")
            git(seat, "push", "-q", "-f", "--no-verify", "origin", "HEAD:refs/heads/handoff-wip/moved")
            first = run()[1]
            git(seat, *move)
            git(seat, "push", "-q", "-f", "--no-verify", "origin", "HEAD:refs/heads/handoff-wip/moved")
            ok(f"a branch {name} still publishes the leak and is still named", (len(first), [ln.split()[1] for ln in run()[1]]), (1, ["refs/heads/handoff-wip/moved"]))
        git(seat, "commit", "-q", "--allow-empty", "-m", "a commit no other ref is at")
        git(seat, "push", "-q", "-f", "--no-verify", "origin", "main:refs/heads/a-ok", "HEAD:refs/heads/a-one", "main:refs/heads/a-two")
        leaks = {ln.split()[1] for ln in run()[1]}
        git(seat, "push", "-q", "-f", "--no-verify", "origin", "main:refs/heads/a-one", "HEAD:refs/heads/a-two")
        ok("a branch rebuilt on a commit judged clean under another name is cleared, and the leak it left is named where it went",
           (leaks, {ln.split()[1] for ln in run()[1]}),
           ({"refs/heads/a-one", "refs/heads/handoff-wip/moved"}, {"refs/heads/a-two", "refs/heads/handoff-wip/moved"}))
        git(seat, "push", "-q", "origin", ":refs/heads/a-ok", ":refs/heads/a-one", ":refs/heads/a-two")
        git(seat, "push", "-q", "origin", ":refs/heads/handoff-wip/moved")
        git(seat, "checkout", "-q", "x")
        git(seat, "commit", "-q", "--allow-empty", "-m", "from " + path)
        git(seat, "push", "-q", "--no-verify", "origin", "HEAD~3:refs/heads/late", "HEAD:refs/heads/z")
        left = "ORIGIN-LEFT {} ref(s) that moved are not judged yet"
        ok("a pass out of budget judges nothing and says how many are left", run(budget=-1), (1, [left.format(2)]))
        ok("a bounded pass judges its number and says the rest", ([ln.split()[1] for ln in run(limit=1)[1]]), ["refs/heads/late", "1"])
        git(seat, "push", "-q", "-f", "--no-verify", "origin", "HEAD:refs/heads/late")
        git(seat, "commit", "-q", "--allow-empty", "-m", "at " + path)
        git(seat, "push", "-q", "-f", "--no-verify", "origin", "HEAD:refs/heads/late")
        ok("... and the next goes on behind it, though the first has moved again", list(dict.fromkeys(ln.split()[1] for ln in run(limit=1)[1])), ["refs/heads/late", "refs/heads/z", "1"])
        ok("... and the next pass has them", {ln.split()[1] for ln in run()[1]}, {"refs/heads/late", "refs/heads/z"})
        ok("nothing is left behind here", git(here, "for-each-ref", SCRATCH + "n/"), "")
        for r in ("late", "z"):
            git(seat, "push", "-q", "origin", f":refs/heads/{r}")
        os.environ.update(HOME=path, USER="somebody", LOGNAME="somebody")
        git(seat, "push", "-q", "--no-verify", "origin", "main:refs/heads/h0", "main:refs/heads/-Users-" + "somebody-x")
        tip = git(seat, "rev-parse", "main").strip()
        rc, got = run()
        ok("a ref whose own name is the finding is named by its commit, never spelled, though that commit was judged before",
           (rc, {ln.rsplit(" ", 4)[0] for ln in got}, {ln[-13:] for ln in got}, "somebody" in "".join(got)),
           (1, {f"ORIGIN-LEAK (name withheld) {tip[:8]}"}, {" (ref name) 1"}, False))
        ok("... and stands on the next pass", run(), (rc, got))
        stuck, real = [], git
        try:
            globals()["git"] = lambda repo, *a, **k: "" if a[0] == "rev-parse" and a[-1].startswith(SCRATCH + "n/") else real(repo, *a, **k)
            scan(here, "origin", Path(t, "s3"), 60, stuck.append)
        finally:
            globals()["git"] = real
        ok("... nor spelled when it cannot be read", (sum(ln.startswith("ORIGIN-UNREAD (name withheld)") for ln in stuck), "somebody" in "".join(stuck)), (1, False))
        main(["accept", "--state", str(state), "--ref", "refs/heads/-Users-" + "somebody-x", "--why", "ruled"])
        ok("... is quiet once accepted", run(), (0, []))
        git(seat, "push", "-q", "origin", ":refs/heads/-Users-" + "somebody-x")
        ok("... and gone with the ref", (run(), load(state)["names"]), ((0, []), {}))
        got = []
        ok("a remote that does not answer is not a clean pass", (scan(here, t + "/none", state, 60, got.append), got[0].split()[0]), (2, "ORIGIN-UNREAD"))
        main(["seed", "--state", str(Path(t, "s2"))] + ["-C", here])
        got = []
        ok("seeded refs are not read again", (scan(here, "origin", Path(t, "s2"), 60, got.append), got), (0, []))
    print(f"SELF-TEST {'FAIL ' + str(bad) if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
