"""Prototype of R13-PLAN-one-date, version 3: the closing list, no date. Run from the root of a full clone.

facts.py --self-test   a round-13 roster history in a temporary repository, drawn once and taken through plan_public.stage
facts.py --mutants     each planted fault must fail the self-test
facts.py --now REF     the block for the newest roster at REF, read at that roster's own commit time
SEAT=<folder>          where roster_lib.py is read from (default tools/audit/seat, whole tools/ beside it); the self-test needs derived-done's
"""
import datetime as dt
import html
import json
import os
import pathlib
import subprocess
import sys
import tempfile

SEAT = os.environ.get("SEAT", "tools/audit/seat")
sys.path[:0] = [SEAT, os.path.dirname(SEAT)]
import roster_lib as R  # noqa: E402

WINDOW_H = 72


# ---- tools/plan/replan.py: the one producer
def _state(roster, legacy):
    """(open batches, finished batches). Post-closure and discharged batches are not open."""
    G = R.groups_of(roster)
    fin = {k for k, g in G.items() if g["resume"]["stage"] in R.DONE_STAGES or R.discharged(g, legacy)}
    op = {k for k, g in G.items() if R.is_open(g)}
    return op - R.post_closure_groups(G, op) - fin, fin


def _chain(G, todo):
    best = {}

    def walk(k, seen=()):
        if k not in best:
            best[k] = max((walk(a, (*seen, k)) for a in G[k].get("after") or [] if a in todo and a not in (*seen, k)), key=len, default=[]) + [k]
        return best[k]
    return max((walk(k) for k in sorted(todo)), key=len, default=[])


def closing_facts(repo, ref, path, roster, at):
    """Facts only, each a value or None ("not known"). `roster` is show_roster's; the state 72 h back is read through show_roster too."""
    G, legacy = R.groups_of(roster), R.read_legacy(repo, path)
    todo, fin = _state(roster, legacy)
    log = R._git(repo, "log", "--first-parent", f"--until=@{at}", "--format=%ct %H", ref, "--", path).stdout.split("\n")
    log = [(int(t), sha) for t, sha in (x.split() for x in log if x)]
    old = next((sha for t, sha in log if t <= at - WINDOW_H * 3600), None)
    out = {"read_at": at, "roster_at": log[0][0] if log else None, "roster_commit": log[0][1][:12] if log else None,
           "open": [[k, G[k]["resume"]["stage"]] for k in G if k in todo], "chain": _chain(G, todo),
           "carries": {"closed": len(R.stranded(roster, legacy)),
                       "merged": sum(len(R.pending_carries(g, legacy)) for g in G.values() if g["resume"]["stage"] == "carries-open")},
           "unchecked": sum(not G[k]["resume"].get("checked") for k in todo),
           "flow": None, "estimate": roster.get("closing_estimate")}
    if old:
        was, was_fin = _state(R.show_roster(repo, old, path), legacy)
        moved, done = len(was - todo - fin), len(fin - was_fin)
        out["flow"] = {"then": len(was), "in": len(todo) - len(was) + done + moved, "finished": done, "moved": moved}
    return out


# ---- tools/audit/seat/plan_page.py: the one place that draws it
def closing_block(c):
    e, n = html.escape, len(c["open"])
    when = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%a %d %b %H:%M UTC")
    f, x = c["flow"], c["estimate"]
    age = f"written {(c['read_at'] - c['roster_at']) / 3600:.1f} h before it was read" if c["roster_at"] else "age not known"
    rows = [("Open batches", f"{n}: " + (", ".join(f"{k} ({s})" for k, s in c["open"]) or "none")),
            ("Longest chain", f"{len(c['chain'])}: " + (" → ".join(c["chain"]) or "none")),
            ("Last 72 hours", f"{f['then']} open then, {n} now ({n - f['then']:+d}): {f['in']} came in, {f['finished']} finished, {f['moved']} moved out of the round"
             if f else "not known: the roster has no state that old"),
            ("Unmarked carries", f"{c['carries']['closed']} on closed batches, {c['carries']['merged']} on batches that read carries-open"),
            ("Open batches with no recorded check against main", f"{c['unchecked']} of {n}"),
            ("Roster", f"{c['roster_commit'] or 'commit not known'}, {age} ({when(c['read_at'])})")]
    if x:
        rows.append(("Estimate, by hand", f"{x['text']} (an estimate by the {x['by']}, {when(x['at'])}, on the roster at {x['facts']})"))
    return ('<section id="closing">\n  <h2>What is left before the round can close</h2>\n  <p>No closing date is given.</p>\n  <dl>\n'
            + "".join(f"    <dt>{e(a)}</dt><dd>{e(b)}</dd>\n" for a, b in rows) + "  </dl>\n</section>\n")


# ---- the fixture
def fixture(td, now):
    def g(*a, at=now):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_AUTHOR_DATE": f"{at} +0000", "GIT_COMMITTER_DATE": f"{at} +0000"}
        return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True, check=True, env=env).stdout.strip()
    path = f"{R.ROSTERS_DIR}/wave-r13-groups.json"

    def put(rows, h, **top):
        f = pathlib.Path(td, path)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"session": "r13", **top, "groups": [{"group": k, "files": ["src"], "carry": c, "after": a, "resume": {"stage": s, "commit": m}} for k, s, m, c, a in rows]}))
        g("add", "-A"); g("commit", "-qm", f"roster {h}", at=now - h * 3600)
    g("init", "-q", "-b", "main")
    pathlib.Path(td, "src").mkdir(); pathlib.Path(td, "src/a").write_text("a")
    g("add", "-A"); g("commit", "-qm", "work", at=now - 99 * 3600)
    sha = g("rev-parse", "HEAD"); g("update-ref", "refs/remotes/origin/main", "main"); g("checkout", "-qb", "roster")
    w = "in-progress"
    put([("A", w, None, [], []), ("B", w, None, [], []), ("C", w, None, [], []), ("E", "not-started", None, [], [])], 80)
    put([("A", "done", sha, [f"x [implemented: {sha}]"], []),            # finished
         ("B", "done", None, [], []),                                    # done, no commit: open
         ("C", w, None, [], []), ("D", "not-started", None, [], ["C"]),  # a chain of two
         ("E", "deferred", None, ["left"], []),                                # moved out of the round
         ("H", "done", None, ["owed"], []),                              # done with an unmarked carry: open
         ("R13-STAMP-ROUND-MAJOR", "not-started", None, [], ["D"]), ("Z", "not-started", None, [], ["R13-STAMP-ROUND-MAJOR"])], 5,
        closing_estimate={"by": "orchestrator", "at": now - 3600, "facts": sha[:12], "text": "around the weekend"})
    return path, sha


def self_test():
    import plan_public
    bad = []

    def ok(name, x):
        print("ok  " if x else "FAIL", name)
        if not x: bad.append(name)
    now = 1_800_000_000
    with tempfile.TemporaryDirectory() as td:
        path, sha = fixture(td, now)
        read = lambda at, ref="roster": closing_facts(td, ref, path, R.show_roster(td, ref, path), at)
        c = read(now)
        op = dict(c["open"])
        ok("a round-13 done with no commit is in the list, as carries-open", op.get("B") == "carries-open")
        ok("a done whose carry names a commit on main is not in the list", "A" not in op)
        ok("a batch after the closing stamp is not in the list", "Z" not in op)
        ok("the list is B C D H and the stamp, the chain C D stamp", list(op) == ["B", "C", "D", "H", "R13-STAMP-ROUND-MAJOR"] and c["chain"] == ["C", "D", "R13-STAMP-ROUND-MAJOR"])
        ok("72 h: 4 then, 3 in, 1 finished, 1 moved, 5 now", c["flow"] == {"then": 4, "in": 3, "finished": 1, "moved": 1})
        ok("unmarked carries: one on a closed batch, one on a done that reads carries-open", c["carries"] == {"closed": 1, "merged": 1})
        ok("every open batch without a check is counted", c["unchecked"] == 5)
        ok("the roster's age is 5 h", c["read_at"] - c["roster_at"] == 5 * 3600)
        young = closing_facts(td, "roster", path, R.show_roster(td, "roster", path), now - 9 * 3600)
        ok("a roster younger than 72 h says not known, and the list still stands", young["flow"] is None and "not known" in closing_block(young) and "B (carries-open)" in closing_block(young))
        ok("same commits, same bytes", closing_block(read(now)) == closing_block(c))
        block = closing_block(c)
        ok("no date is given, said in words", "No closing date is given." in block)
        ok("the hand estimate carries the word, the role, the time and the roster", all(s in block for s in ("an estimate by the orchestrator", "UTC, on the roster at " + sha[:12])))
        ok("null: no hand estimate, no line", "stimate" not in closing_block({**c, "estimate": None}))
        # both pages: one drawing, then plan_public.stage on the same bytes
        cut = lambda t: t[t.index('<section id="closing">'):t.index("</section>") + 10]
        page = f"<!DOCTYPE html>\n<html><body>\n{block}</body></html>\n"

        def run(text):
            return lambda repo, *a: (0, "refs/remotes/origin/handoff/audit-r13-plan\n") if a[0] == "for-each-ref" else (0, text)
        rc, _ = plan_public.stage(pathlib.Path("."), pathlib.Path(td, "site"), run=run(page))
        out = pathlib.Path(td, "site/plan/index.html")
        ok("the public page carries the block byte for byte", rc == 0 and cut(out.read_text()) == cut(page) == block.rstrip("\n"))
        host = "/" + "Users/someone/x"
        leak = page.replace("around the weekend", host)
        rc, _ = plan_public.stage(pathlib.Path("."), pathlib.Path(td, "s2"), run=run(leak))
        ok("a host path in the hand estimate refuses the public page", rc == 1 and not pathlib.Path(td, "s2").exists())
    print("RESULT", "FAILED" if bad else "ok")
    return 1 if bad else 0


MUT = [("post-closure kept in", "op - R.post_closure_groups(G, op) - fin", "op - fin"),
       ("read past show_roster", 'read = lambda at, ref="roster": closing_facts(td, ref, path, R.show_roster(td, ref, path), at)', 'read = lambda at, ref="roster": closing_facts(td, ref, path, json.loads(R._git(td, "show", f"{ref}:{path}").stdout), at)'),
       ("moves counted as finished", "len(was - todo - fin), len(fin - was_fin)", "0, len(was - todo)"),
       ("carries only on closed batches", 'if g["resume"]["stage"] == "carries-open")', "if False)"),
       ("window ignored", "if t <= at - WINDOW_H * 3600", "if t <= at"),
       ("estimate without its word", "(an estimate by the", "(by the"),
       ("missing 72 h shown as zero", "if f else \"not known", "if f else \"0")]


def mutants():
    src, left = pathlib.Path(__file__).read_text(), 0
    for name, a, b in MUT:
        body, tail = src.split("\nMUT = ", 1)
        assert body.count(a) == 1, name
        with tempfile.TemporaryDirectory() as td:
            f = pathlib.Path(td, "m.py"); f.write_text(body.replace(a, b) + "\nMUT = " + tail)
            p = subprocess.run([sys.executable, str(f), "--self-test"], capture_output=True, text=True)
        hit = [x[5:] for x in p.stdout.splitlines() if x.startswith("FAIL")]
        left += not hit
        print(f"{'refused' if hit else 'SURVIVED'}: {name}" + (f" -> {hit[0]}" if hit else ""), *p.stderr.strip().splitlines()[-1:])
    return left


def shown(ref):
    path = R.roster_path(".", ref)
    at = int(R._git(".", "log", "-1", "--format=%ct", ref, "--", path).stdout)
    c = closing_facts(".", ref, path, R.show_roster(".", ref, path), at)
    print(json.dumps({k: (len(v) if k in ("open", "chain") else v) for k, v in c.items()}))
    print(closing_block(c))


if __name__ == "__main__":
    a = sys.argv[1:] or ["--self-test"]
    sys.exit(shown(a[1]) if a[0] == "--now" else {"--self-test": self_test, "--mutants": mutants}[a[0]]())
