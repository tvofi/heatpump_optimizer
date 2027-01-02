#!/usr/bin/env python3
"""churn_guard.py -- the loop detector over every open pull request: counts repetitions, ranks by impact.

    python3 -I tools/audit/seat/churn_guard.py scan --repo O/R --checkout DIR --memory FILE [--roster-ref REF] [--now ISO]
    python3 -I tools/audit/seat/churn_guard.py replay --fixture DIR --now ISO
    python3 -I tools/audit/seat/churn_guard.py --self-test

WHY THIS EXISTS (R11-CHURN-GUARD; design/r11-churn-guard f47e3a54, approved at
design-verdict 98c279f1). No instrument counted repetitions: owed_watch.py's cp-owed arm
fires once per step past its grace, so one critical-path pull request drew one owed line
per step, each reading "in flight", while its merge verdicts went stale at moved heads and
its head moved past forty times in ten days (process state (a), defect-root-cause.md).
This module alone decides the five rules, the score, the cause class, the emission and the
one action; beat_jobs.py's `churn` row runs `scan`, owed_unactioned.py `--churn` keys its
lines. It edits no other instrument.

THE RULES, per open pull request, over the window lo = max(created_at, now - WINDOW_S):
nothing older than the pull request counts, and nothing after `now` (replay).
  B72  blocked verdicts on verdict/<n> (`Fix review: blocked <head40> <class>:` in the commit
       subject) at or after lo: >= B72_MIN.
  B24  the same from max(lo, now - DAY_S), of ONE class: >= B24_MIN.
  H72  pushes: first-parent commits of the head not on main, committer time >= lo,
       clustered by PUSH_GAP_S: >= H72_MIN. Only commits that survive on the live head
       count, so a force-push that rewrites history lowers H72.
  RR   first-parent merges whose second parent is on main, in the window, whose failed
       check-runs include a name `merge_train.py owed-reds` prints under RED_PREFIXES (less
       EXCLUDED_REDS), prefix-matched so a matrix leg counts; or whose sha a blocked verdict
       names: >= RR_MIN. The red set is read each pass, never copied.
  LV   the newest merge verdict at or after lo names a head that is not the live head and
       is at least LV_AGE_S old.
Score = 30 x cp + 10 x cp dependents + 3 x other dependents + 2 x held. cp is
`roster_lib.dispatch_rank <= RANK_TOP` (exactly gate_priority's derived priority >= 1, the
critical path included); dependents are open roster groups whose `after` names the group
(a closeout group is a plain one); held is the open pull requests whose group shares a
`hot_files` basename with this one, less a file `.gitattributes` gives a `merge=<driver>` that
resolves (a bare `merge`, `-merge`, `merge=`, `merge=text` and `merge=binary` resolve nothing: NO_DRIVER).
Cause, first match: RR MAIN-ABSORB; LV whose first head move after the verdict is a
github-actions[bot] commit AUTOFIX-RACE; B72/B24 REVIEW-BLOCK; else HEAD-CHURN.

THE LINES, highest score first, then by number:
  CHURN-CP #<n> <head8> ep=<k> score=<s> <CAUSE> <rules> B72=.. B24=..[:<class>] H72=.. RR=.. LV=<v8|->
     [remind=<k>] [hold-owed] [front-owed <why>]          (CHURN for cp 0)
  CHURN-CLEAR #<n> <head8> ep=<k>                          once, when a flagged one closes or drops
  CHURN-ACT #<n> front <head8> rc=<rc> <the add's first line>
`scan` prints every flagged pull request's current line as `LEVEL <line>` (the owed set, no
`remind=`) and each transition plain: a line is new when its key (head8 and the five counts)
is new or changed, again when remind = (now - first) // REMIND_S grows, and `ep` grows on each
unflagged -> flagged transition, so every printed line is unique (beat_jobs.event dedupes on
the whole history). An unreadable read prints exactly one `churn: UNREADABLE <what>` line,
exit 2, and writes no memory: never partial lines. A gh read refused for its rate limit (a
429, or a 403 naming a rate limit: gh_read.refusal_wait, which reads the reset) is the same
one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the
memory; a pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>`,
exit 2, with no read at all, and the first pass at or past it reads and drops the key.

THE ACTION (design section 3). A CHURN-CP line whose newest verdict is `merge <live head40>`,
with no open `train-stop` (merge_train.open_train_stops, the sweep's own read) and a live
train (merge_train.live_train_dir), runs `train.sh add <n> <head40> --repo O/R --state-dir
<live> --front --only --checkout <checkout>` once per (n, head40) that returned rc 0. A failed
precondition, or an add that did not return 0, is the tail `front-owed <why>`, owed as the
line is. The relay hold is never written here: a CHURN-CP MAIN-ABSORB line carries
`hold-owed` and the orchestrator decides (cloud_relay.sh's writer rule stands).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SEAT = Path(__file__).resolve().parent
if str(SEAT) not in sys.path:
    sys.path.insert(0, str(SEAT))
import gh_read  # noqa: E402  the rate rule's one owner: refusal_wait
import roster_lib  # noqa: E402

WINDOW_S, DAY_S = 72 * 3600, 24 * 3600
B72_MIN, B24_MIN, H72_MIN, RR_MIN = 3, 2, 15, 3
LV_AGE_S = 6 * 3600
PUSH_GAP_S = 600       # commits closer than this are one push (design section 5's gap sensitivity)
REMIND_S = LV_AGE_S    # a standing line is printed again once per this
RED_PREFIXES = ("tests / ", "governance / ")
EXCLUDED_REDS = ("tests / mutation", "gate")  # the pin-autofix job and the edit-kind gate
BOT = "github-actions[bot]"
VERDICT = re.compile(r"Fix review: (merge|blocked) ([0-9a-f]{40})(?: ([A-Za-z][\w-]*):)?")
TMP_REF = "refs/churn"
TAIL = 120             # the characters of a failed read's output an UNREADABLE line quotes
NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")  # `merge` values that resolve nothing
NOT_BEFORE = "not_before"  # the memory key a rate-limit refusal writes: the epoch before which a pass reads nothing


class Unreadable(Exception):
    pass


class RateLimited(Unreadable):
    """A read GitHub refused for its rate limit (gh_read.refusal_wait): no read before `wait_s` passes."""
    def __init__(self, what: str, wait_s: float):
        super().__init__(f"{what}: rate limited")
        self.wait_s = wait_s


def refused(what: str, out: str, run) -> None:
    """Raise RateLimited when a gh read's output is a rate-limit refusal; else return. A status
    line is matched at a line's start (gh_read.GH_STATUS), which a page's compact JSON never holds."""
    wait = gh_read.refusal_wait(out, run)
    if wait is not None:
        raise RateLimited(what, wait)


def _t(iso: str) -> float:
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def _utc(epoch: float) -> str:
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ the pure core
def parse_verdict(subject: str):
    """(kind, head40, class) of a verdict commit subject, or None."""
    m = VERDICT.search(subject)
    return (m[1], m[2], m[3] or "") if m else None


def pushes(times: list) -> int:
    """Commit times clustered by PUSH_GAP_S: one push per cluster."""
    ts = sorted(times)
    return sum(1 for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > PUSH_GAP_S)


def red_hit(failed: list, reds: list) -> bool:
    """A failed check-run name under one owed red: equal, or a matrix leg of it."""
    owed = [red for red in reds if red.startswith(RED_PREFIXES) and red not in EXCLUDED_REDS]
    return any(name == red or (name.startswith(red.removesuffix(")"))
                               and name[len(red.removesuffix(")")):][:1] in (",", " ", ")"))
               for red in owed for name in failed)


def counts(pr: dict, reds: list, now: float) -> dict:
    """The five counts of one pull request at `now`; nothing before created or after now counts."""
    lo = max(pr["created"], now - WINDOW_S)
    day = max(lo, now - DAY_S)
    commits = [c for c in pr["commits"] if c[1] <= now]  # [sha, t, author, main_merge], newest first
    head = commits[0][0] if commits else pr["head"]
    vs = [v for v in pr["verdicts"] if lo <= v[0] <= now]  # [t, kind, head40, class]
    blocked = [v for v in vs if v[1] == "blocked"]
    by = collections.Counter(v[3] for v in blocked if v[0] >= day)
    cls, b24 = max(sorted(by.items()), key=lambda kv: kv[1], default=("", 0))
    named = {v[2] for v in blocked}
    rr = sum(1 for c in commits if c[3] and c[1] >= lo
             and (red_hit(pr["failed"].get(c[0], []), reds) or c[0] in named))
    merges = [v for v in vs if v[1] == "merge"]
    newest = max(merges, key=lambda v: v[0]) if merges else None
    lv = newest if newest and newest[2] != head and now - newest[0] >= LV_AGE_S else None
    after = [c for c in commits if lv and c[1] > lv[0]]
    return {"head": head, "B72": len(blocked), "B24": b24, "cls": cls if b24 else "",
            "H72": pushes([c[1] for c in commits if c[1] >= lo]), "RR": rr,
            "LV": lv[2] if lv else "", "bot": bool(after) and min(after, key=lambda c: c[1])[2] == BOT,
            "merge_at_head": newest_is(pr, now, ["merge", head])}


def newest_is(pr: dict, now: float, kind_head: list) -> bool:
    """The newest verdict on verdict/<n> at `now`, whatever its age, is <kind> <head40>."""
    vs = [v for v in pr["verdicts"] if v[0] <= now]
    return bool(vs) and list(max(vs, key=lambda v: v[0])[1:3]) == kind_head


def rules(c: dict) -> list:
    return [r for r, on in (("B72", c["B72"] >= B72_MIN), ("B24", c["B24"] >= B24_MIN),
                            ("H72", c["H72"] >= H72_MIN), ("RR", c["RR"] >= RR_MIN),
                            ("LV", bool(c["LV"]))) if on]


def cause(c: dict, fired: list) -> str:
    if "RR" in fired:
        return "MAIN-ABSORB"
    if "LV" in fired and c["bot"]:
        return "AUTOFIX-RACE"
    if "B72" in fired or "B24" in fired:
        return "REVIEW-BLOCK"
    return "HEAD-CHURN"


def score(pr: dict) -> int:
    return 30 * pr["cp"] + 10 * pr["cp_dependents"] + 3 * pr["other_dependents"] + 2 * pr["held"]


def key_of(c: dict) -> str:
    return " ".join([c["head"][:8], *(str(c[k]) for k in ("B72", "B24", "H72", "RR")), c["LV"][:8] or "-"])


def line(pr: dict, c: dict, fired: list, ep: int) -> str:
    return (f"{'CHURN-CP' if pr['cp'] else 'CHURN'} #{pr['number']} {c['head'][:8]} ep={ep} score={score(pr)} "
            f"{cause(c, fired)} {','.join(fired)} B72={c['B72']} B24={c['B24']}{':' + c['cls'] if c['cls'] else ''} "
            f"H72={c['H72']} RR={c['RR']} LV={c['LV'][:8] or '-'}")


def evaluate(world: dict, now: float) -> list:
    """(pr, counts, fired) per open pull request, flagged or not."""
    return [(pr, c, rules(c)) for pr in world["prs"] for c in [counts(pr, world["reds"], now)]]


def emit(evaluated: list, mem: dict, now: float, act=None) -> "tuple[list, list, dict]":
    """(level lines, event lines, new memory). `act(pr, c, why)` returns the line's action tails."""
    old, new, level, events = mem.get("prs", {}), {}, [], []
    order = sorted(evaluated, key=lambda e: (-score(e[0]), e[0]["number"]))
    for pr, c, fired in order:
        n, m = str(pr["number"]), dict(old.get(str(pr["number"]), {"ep": 0, "flagged": False}))
        if not fired:
            if m["flagged"]:
                events.append(f"CHURN-CLEAR #{n} {c['head'][:8]} ep={m['ep']}")
            new[n] = {"ep": m["ep"], "flagged": False}
            continue
        if not m["flagged"]:
            m.update(ep=m["ep"] + 1, flagged=True, key=None)
        k = key_of(c)
        if m.get("key") != k:
            m.update(key=k, first=now, remind=0)
            tell = ""
        else:
            r = int((now - m["first"]) // REMIND_S)
            tell = f" remind={r}" if r > m["remind"] else None
            m["remind"] = max(r, m["remind"])
        base = line(pr, c, fired, m["ep"])
        tails = act(pr, c, cause(c, fired)) if act else []
        level.append(" ".join([base, *tails]))
        if tell is not None:
            events.append(" ".join([base + tell, *tails]))
        new[n] = m
    for n, m in old.items():  # closed since the last pass
        if n not in new and m.get("flagged"):
            events.append(f"CHURN-CLEAR #{n} {(m.get('key') or '-')[:8]} ep={m['ep']}")
    return level, events, dict(mem, prs=new)


# ------------------------------------------------------------------ the action
def sh(argv, cwd=None):
    try:
        p = subprocess.run(argv, capture_output=True, text=True, cwd=cwd, timeout=240)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, f"{e.__class__.__name__}: {e}"
    return p.returncode, p.stdout + p.stderr


def train_hooks():
    """merge_train's own stop read and live-train read; imported, never copied."""
    import merge_train
    return merge_train.open_train_stops, merge_train.live_train_dir


def actor(repo: str, checkout: str, mem: dict, events: list, run=sh, hooks=train_hooks):
    """The `act` emit calls: the front add on a CHURN-CP line at a merge verdict, else owed tails."""
    tried = set(mem.setdefault("fronted", []))

    def act(pr, c, why):
        tails = ["hold-owed"] if pr["cp"] and why == "MAIN-ABSORB" else []
        if not pr["cp"] or not c["merge_at_head"]:
            return tails
        pair = f"{pr['number']}:{c['head']}"
        if pair in tried:
            return tails
        stops, live_dir = hooks()
        try:
            if stops():
                return tails + ["front-owed train-stop"]
        except Exception as e:  # ledger.Unreadable, whatever module raised it
            if type(e).__name__ != "Unreadable":
                raise
            return tails + ["front-owed ledger-unreadable"]
        live = live_dir(repo)
        if not live or not os.path.isdir(live):
            return tails + ["front-owed no-live-train"]
        rc, out = run(["bash", os.path.join(checkout, "tools/audit/seat/train.sh"), "add", str(pr["number"]),
                       c["head"], "--repo", repo, "--state-dir", live, "--front", "--only", "--checkout", checkout])
        first = next((ln for ln in out.splitlines() if ln.strip() and not ln.startswith("mandate:")), "")
        events.append(f"CHURN-ACT #{pr['number']} front {c['head'][:8]} rc={rc} {first[:160]}".rstrip())
        if rc != 0 or "ADD REFUSED" in out:
            return tails + [f"front-owed add-rc{rc}"]
        tried.add(pair)
        mem["fronted"] = sorted(tried)
        return tails
    return act


# ------------------------------------------------------------------ the reads
def tail(out: str) -> str:
    return out.strip()[-TAIL:]


def gh_pages(run, path: str, what: str, pick=lambda got: got) -> list:
    """Every page of one paginated gh read (per_page=100, from page 1); Unreadable names `what`."""
    items, page = [], 1
    while True:
        rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
        refused(what, out, run)
        try:
            got = pick(json.loads(out)) if rc == 0 else None
            if not isinstance(got, list):
                raise ValueError(tail(out))
        except (ValueError, KeyError, TypeError) as e:
            raise Unreadable(f"{what}: rc={rc} {e}")
        items += got
        if len(got) < 100:
            return items
        page += 1


def git_read(run, checkout: str, what: str, *args) -> str:
    """One git read's output; a nonzero exit is Unreadable naming `what`."""
    rc, out = run(["git", "-C", checkout, *args])
    if rc:
        raise Unreadable(f"{what}: {tail(out)}")
    return out


def standing(roster: dict, crit: set, gids: dict, hot: dict, n: int) -> dict:
    """cp, its dependents split by cp, and held, of pull request n: the score's roster terms."""
    gid = gids[n]
    deps = [g for g in roster_lib.open_groups(roster).values() if gid and gid in (g.get("after") or [])]
    cpd = sum(roster_lib.dispatch_rank(roster, g["group"], crit) <= roster_lib.RANK_TOP for g in deps)
    held = sum(1 for q, qg in gids.items() if q != n and qg and qg != gid and hot.get(gid, set()) & hot.get(qg, set()))
    return {"cp": int(gid is not None and roster_lib.dispatch_rank(roster, gid, crit) <= roster_lib.RANK_TOP),
            "cp_dependents": cpd, "other_dependents": len(deps) - cpd, "held": held}


def read_world(repo: str, checkout: str, roster_ref, cache: dict, now: float, run=sh) -> dict:
    """Every input of one pass, read over gh and git; Unreadable names the first read that failed."""
    git = lambda what, *a: git_read(run, checkout, what, *a)
    prs = gh_pages(run, f"repos/{repo}/pulls?state=open&", "open pull requests")
    rc, out = run([sys.executable, "-I", os.path.join(checkout, "tools/audit/seat/merge_train.py"),
                   "owed-reds", "--repo", repo])
    if rc != 0:
        raise Unreadable(f"owed-reds rc={rc}: {(out.strip().splitlines() or [''])[-1][:TAIL]}")
    reds = [ln.strip() for ln in out.splitlines() if ln.strip()]
    ref = roster_lib.reader_ref(checkout, roster_ref)
    try:
        roster = roster_lib.show_roster(checkout, ref)
    except (roster_lib.RosterNotFound, ValueError) as e:
        raise Unreadable(f"roster at {ref}: {e}")
    crit, why = roster_lib.critical_path_read(checkout, ref)
    if crit is None:
        raise Unreadable(f"critical path: {why}")
    have = {ln.split()[1] for ln in git("ls-remote verdict", "ls-remote", "origin", "refs/heads/verdict/*").splitlines()
            if len(ln.split()) == 2}
    specs = [f"+refs/heads/main:{TMP_REF}/main"]
    for p in prs:
        specs.append(f"+refs/pull/{p['number']}/head:{TMP_REF}/pull/{p['number']}")
        if f"refs/heads/verdict/{p['number']}" in have:
            specs.append(f"+refs/heads/verdict/{p['number']}:{TMP_REF}/verdict/{p['number']}")
    git("fetch", "fetch", "-q", "--no-tags", "origin", *specs)
    world = {"reds": reds, "prs": []}
    gids = {p["number"]: roster_lib.group_for_branch(roster, p["head"]["ref"] or "")
            or roster_lib.group_for_pr(roster, p["number"]) for p in prs}
    hot = hot_files(roster, checkout, run)
    for p in prs:
        n, head = p["number"], p["head"]["sha"]
        commits = []
        for ln in git(f"#{n} commits", "log", "--first-parent", "--format=%H %ct %P%x09%an",
                      f"{TMP_REF}/pull/{n}", f"^{TMP_REF}/main").splitlines():
            meta, _, author = ln.partition("\t")
            sha, t, *parents = meta.split()
            main_merge = len(parents) == 2 and run(["git", "-C", checkout, "merge-base", "--is-ancestor",
                                                    parents[1], f"{TMP_REF}/main"])[0] == 0
            commits.append([sha, float(t), author, main_merge])
        verdicts = []
        if f"refs/heads/verdict/{n}" in have:
            for ln in git(f"verdict/{n}", "log", "--format=%ct%x09%s", f"{TMP_REF}/verdict/{n}").splitlines():
                t, _, subj = ln.partition("\t")
                v = parse_verdict(subj)
                if v:
                    verdicts.append([float(t), *v])
        created = _t(p["created_at"])
        failed = {c[0]: check_reds(repo, c[0], cache, run) for c in commits
                  if c[3] and c[1] >= max(created, now - WINDOW_S)}
        world["prs"].append({"number": n, "created": created, "head": head, "gid": gids[n],
                             **standing(roster, crit, gids, hot, n),
                             "verdicts": verdicts, "commits": commits, "failed": failed})
    return world


def check_reds(repo: str, sha: str, cache: dict, run=sh) -> list:
    """The failed check-run names at one sha, cached once every run there completed."""
    if sha in cache:
        return cache[sha]
    runs = gh_pages(run, f"repos/{repo}/commits/{sha}/check-runs?", f"check-runs {sha[:12]}",
                    lambda got: got["check_runs"])
    failed = sorted({r["name"] for r in runs if r.get("conclusion") in ("failure", "timed_out")})
    if all(r.get("status") == "completed" for r in runs):
        cache[sha] = failed
    return failed


def hot_files(roster: dict, checkout: str, run=sh) -> dict:
    """{group: hot-file basenames no merge driver resolves}, for the open groups."""
    attr, out = {}, {}
    for gid, g in roster_lib.open_groups(roster).items():
        keep = set()
        for base in g.get("hot_files") or []:
            path = next((f for f in g.get("files") or [] if os.path.basename(f) == base), base)
            if path not in attr:
                rc, o = run(["git", "-C", checkout, "check-attr", "merge", "--", path])
                # `merge=` prints "<path>: merge: ": strip() would drop the empty value
                attr[path] = rc == 0 and o.rstrip("\r\n").rsplit(": ", 1)[-1] not in NO_DRIVER
            if not attr[path]:
                keep.add(base)
        out[gid] = keep
    return out


# ------------------------------------------------------------------ the passes
def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh, hooks=train_hooks, out=print) -> int:
    try:
        mem = json.loads(Path(memory).read_text())
    except FileNotFoundError:
        mem = {}
    except (OSError, ValueError) as e:
        out(f"churn: UNREADABLE memory {memory}: {e}")
        return 2
    held = mem.pop(NOT_BEFORE, now)
    if now < held:  # a rate-limit refusal's reset not yet passed: no read at all
        out(f"churn: UNREADABLE held: rate limited, no read before {_utc(held)}")
        return 2
    try:
        cache = dict(mem.get("checks", {}))
        world = read_world(repo, checkout, roster_ref, cache, now, run)
    except RateLimited as e:
        until = now + e.wait_s
        out(f"churn: UNREADABLE {e}, no read before {_utc(until)}")
        save(memory, dict(mem, **{NOT_BEFORE: until}))
        return 2
    except Unreadable as e:
        out(f"churn: UNREADABLE {e}")
        return 2
    mem["checks"] = cache
    events: list = []
    level, emitted, mem = emit(evaluate(world, now), mem, now, actor(repo, checkout, mem, events, run, hooks))
    for ln in level:
        out(f"LEVEL {ln}")
    for ln in emitted + events:
        out(ln)
    save(memory, mem)
    return 0


def save(memory: str, mem: dict) -> None:
    """Write the memory atomically, under a directory it creates."""
    d = os.path.dirname(os.path.abspath(memory))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
    with os.fdopen(fd, "w") as fh:
        json.dump(mem, fh, sort_keys=True)
    os.replace(tmp, memory)


def replay(fixture: str, now: float, out=print) -> int:
    """The rules and the score over a frozen world (world.json); no action, no memory."""
    world = json.loads((Path(fixture) / "world.json").read_text())
    level, events, _ = emit(evaluate(world, now), {}, now)
    for ln in level:
        out(f"LEVEL {ln}")
    for ln in events:
        out(ln)
    return 0


def main(argv=None) -> int:
    if (argv if argv is not None else sys.argv[1:])[:1] == ["--self-test"]:
        import churn_guard_selftest
        return churn_guard_selftest.run(Path(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("scan", "replay"))
    ap.add_argument("--repo")
    ap.add_argument("--checkout", default=".")
    ap.add_argument("--memory")
    ap.add_argument("--roster-ref")
    ap.add_argument("--fixture")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    now = _t(a.now) if a.now else datetime.datetime.now(datetime.timezone.utc).timestamp()
    if a.cmd == "replay":
        if not (a.fixture and a.now):
            ap.error("replay needs --fixture and --now")
        return replay(a.fixture, now)
    if not (a.repo and a.memory):
        ap.error("scan needs --repo and --memory")
    return scan(a.repo, os.path.abspath(a.checkout), a.memory, a.roster_ref, now)


if __name__ == "__main__":
    sys.exit(main())
