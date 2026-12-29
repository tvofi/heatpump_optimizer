#!/usr/bin/env python3
"""pulse.py -- is the programme still being driven? Read from origin alone.

    python3 -I tools/audit/seat/pulse.py [--repo OWNER/REPO] [--remote R]
        [--checkout DIR] [--opener-h H] [--verdict-h H] [--state-min M]
        [--seat-queue SEAT=FILE[:MIN]]... [--seat-alive SEAT=FILE[:MIN]]...
        [--launch-ledger FILE] [--dump FILE]
    python3 -I tools/audit/seat/pulse.py --snapshot FILE [--now EPOCH] [bounds]
    python3 -I tools/audit/seat/pulse.py --self-test

WHY THIS EXISTS (R10-RCA-ORCH-CONTINUITY, dev/audit/rca/R10-RCA-ORCH-CONTINUITY.md).
Every consumer the programme runs -- the opener, the verdict router, the
merge train, the state beat -- is a process or a turn on one host. Each is launched by
hand and recorded nowhere durable (daemonize.py keeps no bookkeeping by
design). And the one watchdog, the sweep's tick watcher, runs in the session
it would have to watch. So when the session or its host stops, the output is
silence, and silence reads exactly like "nothing owed": round 10 lost four
sessions that way (10-16, 10-17, 10-20, 10-21), each found by the next
session's hand survey.

THE RULE. A consumer is judged by its owed input, never by a process: an input
an off-host producer already delivered to origin that the consumer's own
footprint on origin has not answered within a bound. Every input and every
footprint is a ref or a REST fact, so the verdict is the same from the
orchestrator's host, a cloud seat or a runner where the host is not. That
is what makes it usable after the host is gone. Three arms:

  opener      a handoff with no pull request -- `bus.sh orphans`, whose
              predicate is invoked, never re-derived (the orphan record itself
              is R10-RCA-HANDOFF-SLIP's) -- aged at least --opener-h (default
              3 h), that arrived after the newest pull request opened from a
              `fix/` or `handoff/` head. The opener produced nothing since that
              input arrived. A standing backlog older than the last opening is
              the orphan record's, not a stop: counted in the detail only;
  verdict     a `review/<N>` verdict (`verdict: #N Fix review: <kind> <sha>`)
              whose pull request is still open at exactly that head, older
              than --verdict-h (default 2 h): a merge verdict the train has not
              landed, or a blocked one nobody routed back to its fixer;
  state-beat  the oldest main first-parent commit newer than the round's state
              ref's last commit (`handoff/audit-r<N>-plan`, the newest N) is
              older than --state-min (default 45 min): the beat regenerates on
              every main move, so a main that keeps moving cannot hide it.

THE STANDING SEATS (decision 0015). The two standing seats the orchestrator
keeps alive -- dispatch and merge, each a contract under
dev/governance/roles/standing-*.md -- are judged the same way. Tick and roster
are beat rows that `beatd status` judges (tools/audit/seat/beatd.py). Each origin arm
names the seat that consumes its input: opener -> dispatch, verdict -> merge
for a merge verdict and dispatch for any other, state-beat -> merge. A seat
whose input is session-local is judged on its queue file, one arm per
`--seat-queue SEAT=FILE[:MIN]`. Each non-blank line is `<epoch> <text>`, an
input the orchestrator queued and the seat removes when it acts. The seat
is STOPPED when the oldest line has waited past its cadence (STANDING below, or
MIN). An empty file is an idle seat with nothing owed: ok. A missing or
unparseable file is UNREADABLE.

Each arm prints one line, `PULSE <arm> ok|STOPPED|UNREADABLE <detail>`, a
STOPPED detail opening `seat <name>:`, then
`pulse: N arms, S stopped, U unreadable at <utc>`. Exit 1 when any arm is
STOPPED, else 2 when any is UNREADABLE, else 0. An input it could not read is
UNREADABLE and never ok: a shut fetch or a refused API call is not a clean
board. A stamp ahead of the reading clock is an unknowable age (fixer.md step
16): never aged, and named `skew` in the detail.

WHO BEAT (R10-ORCH-BEATD; P46, P97, P299). A seat whose liveness is an alive
file is judged by `--seat-alive SEAT=FILE[:MIN]`, one arm `seat-alive-<seat>`.
FILE is the per-role file; each seat process also touches its own entry
`FILE.d/<id>` (a role's file `merge.alive` has its entries in `merge.alive.d/`;
the id is the launch nonce). Round 10 found, four times, a process other than the
seat the board names keeping the per-role file fresh (a 41 h orphan loop kept
merge.alive fresh with no merge seat and the board printed `ok` across a
session handover). So the per-role file alone never makes a role live:
  missing FILE                  UNREADABLE
  FILE older than MIN (or the   STOPPED, `seat <name>: alive file ...`
    seat's STANDING cadence)
  two or more fresh ids         STOPPED, `DUPLICATE seat <role>: <id> <id>`
  FILE fresh, no id fresh       STOPPED, `FOREIGN <role>: unattributed beat`
  `--launch-ledger FILE` given  a fresh id that is not the newest launch line
    (`<ts> <nonce> <role> ...` for the role without a stop line (`<ts> <nonce>
    and `<ts> <nonce> stop`)    stop`) is STOPPED, `FOREIGN <role>: <id> (newest
                                launch <nonce>)`; a role with no unstopped launch
                                has no newest, and its fresh id is foreign too.
Everything else is ok. That includes a fresh id under the newest unstopped launch,
however many older launches have no stop line (they are the ledger's, not a
beat). One stale id beside one fresh is ok: only fresh ids are counted.

What it does not see, stated. A programme with nothing owed reads ok however long it
has been stopped: no cost accrues there but time. Also unseen are a consumer whose
input no off-host producer writes (a local seat's work before its push), and
the record duty of a record-issue comment per merge.

Run it where the host is not (a scheduled cloud probe seat), and at a
takeover before the hand survey. --dump writes the snapshot it judged, so a
STOPPED line is re-judgeable with --snapshot. Self-test: offline fixtures.
"""
from __future__ import annotations

import argparse
import calendar
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ("opener", "verdict", "state-beat")
#: The standing seats and their cadences in minutes: the longest a queued input
#: may wait before the seat counts as stopped. merge matches the verdict arm's
#: default bound; dispatch acts within a sweep, so one hour is two missed sweeps.
STANDING = {"merge": 120, "dispatch": 60}
#: Retired into beat rows of beatd.jobs.json; their standing-*.md are stubs.
RETIRED = ("tick", "roster")
ARM_SEAT = {"opener": "dispatch", "state-beat": "merge"}
NS = "refs/hpo-pulse"
VERDICT_RE = re.compile(r"^verdict: #(\d+) Fix review: (\S+) ([0-9a-f]{7,40})\b")
ORPHAN_RE = re.compile(r"^ORPHAN (\S+) (\S+) (\S+?)h? ")
SUMMARY_RE = re.compile(r"^orphans: (\d+) stranded")
PLAN_RE = re.compile(r"^refs/heads/handoff/audit-r(\d+)-plan$")


class Unreadable(Exception):
    pass


def bounds_s(opener_h: float, verdict_h: float, state_min: float) -> dict:
    return {"opener": opener_h * 3600, "verdict": verdict_h * 3600, "state-beat": state_min * 60}


def _age(now: float, t: float) -> float | None:
    """Seconds since t; None when t is ahead of the clock (unknowable)."""
    return None if t > now else now - t


def judge_opener(snap: dict, now: float, bound: float) -> tuple[str, str]:
    o, last = snap.get("orphans"), snap.get("last_open_t")
    if not isinstance(o, dict) or o.get("rc") not in (0, 1):
        return "UNREADABLE", f"bus.sh orphans did not report (rc={o.get('rc') if isinstance(o, dict) else None})"
    lines = str(o.get("out", "")).splitlines()
    if not any(map(SUMMARY_RE.match, lines)):
        return "UNREADABLE", "bus.sh orphans printed no summary line"
    if last is None:
        return "UNREADABLE", "the newest pull-request opening could not be read"
    owed, backlog, unknown = [], 0, 0
    for m in filter(None, map(ORPHAN_RE.match, lines)):
        try:
            h = float(m.group(3))
        except ValueError:
            unknown += 1
            continue
        if h * 3600 < bound:
            continue
        if now - h * 3600 > last:
            owed.append((h, m.group(1)))
        else:
            backlog += 1
    extra = "".join([f"; {backlog} older than the last opening" if backlog else "",
                     f"; {unknown} of unknown age" if unknown else ""])
    if owed:
        owed.sort(reverse=True)
        return "STOPPED", (f"{len(owed)} handoff(s) with no pull request for >= {bound / 3600:g} h and none "
                           f"opened since they arrived ({(now - last) / 3600:.1f} h), "
                           f"oldest {owed[0][1]} {owed[0][0]:.1f} h{extra}")
    return "ok", f"no handoff waiting >= {bound / 3600:g} h on an opener that has opened nothing since{extra}"


def _merge_train():
    if str(Path(__file__).resolve().parent) not in sys.path:  # -I leaves the script's directory off
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    import merge_train
    return merge_train


HELD = ("spooled for the live train's next batch", "still to run in this train")


def train_holds(train: dict | None, pr: int, sha: str) -> bool:
    """True when the live merge train holds <pr> at <sha>: merge_train's own
    already_held rule, answered over the train's record, only for the two
    answers that mean a batch will run it. A skip at this verdict, a merge, a
    run or no record stays owed to a seat; a dead train holds nothing."""
    if not isinstance(train, dict) or not train.get("alive"):
        return False
    merge_train = _merge_train()  # the train's rule, never a copy of it
    return merge_train.already_held(pr, sha, train.get("seen") or {},
                                    {int(n) for n in train.get("spooled") or []}) in HELD


def read_train(state: str | None) -> dict | None:
    """The merge train's holdings through merge_train's own readers, or None."""
    if not state:
        return None
    merge_train = _merge_train()
    st = Path(state)
    try:
        spooled, _ = merge_train.spool_read(st)
        return {"alive": merge_train.pid_alive(merge_train.read_pid(st / "train.pid")),
                "seen": merge_train.queue_seen_read(st), "spooled": sorted({int(e["pr"]) for e in spooled})}
    except (OSError, ValueError, KeyError, TypeError):
        return {"alive": False, "seen": {}, "spooled": [], "unreadable": True}


def judge_verdict(snap: dict, now: float, bound: float) -> tuple[str, str]:
    vs, heads = snap.get("verdicts"), snap.get("open_heads")
    if not isinstance(vs, list) or not isinstance(heads, dict):
        return "UNREADABLE", "the review refs or the open pull requests could not be read"
    owed, skew, held = [], 0, 0
    for v in vs:
        head = heads.get(str(v["pr"]))
        if not head or not (head.startswith(v["sha"]) or v["sha"].startswith(head)):
            continue  # merged, closed, or its head moved: the verdict was consumed
        age = _age(now, v["t"])
        if age is None:
            skew += 1
        elif age > bound:
            if train_holds(snap.get("train"), int(v["pr"]), v["sha"]):
                held += 1
            else:
                owed.append((age, v))
    extra = (f"; {skew} skew" if skew else "") + (f"; {held} held by train" if held else "")
    if owed:
        owed.sort(key=lambda x: -x[0])
        lines = [f"#{v['pr']} {v['kind']} {v['sha'][:8]} {age / 3600:.1f} h" for age, v in owed]
        head = f"{len(owed)} verdict(s) unconsumed at their head for > {bound / 3600:g} h, oldest {lines[0]}{extra}"
        return "STOPPED", "\n".join([head, *lines[1:]])
    return "ok", f"every verdict at an open head is under {bound / 3600:g} h{extra}"


def judge_state(snap: dict, now: float, bound: float) -> tuple[str, str]:
    ref, mt, st = snap.get("state_ref"), snap.get("main_t"), snap.get("state_t")
    if not ref or mt is None or st is None:
        return "UNREADABLE", "main or the round's state ref could not be read"
    age = _age(now, mt)
    if st < mt and age is not None and age > bound:
        return "STOPPED", (f"main moved {age / 60:.0f} min ago and {ref} has not followed "
                           f"(its last commit {(mt - st) / 60:.0f} min before that move)")
    # main_t is the oldest main commit the state ref has not followed, or main's tip.
    return "ok", f"{ref} follows main within {bound / 60:g} min" + ("; skew" if age is None else "")


JUDGES = {"opener": judge_opener, "verdict": judge_verdict, "state-beat": judge_state}


def judge_queue(q: dict | None, now: float, seat: str) -> tuple[str, str]:
    """One standing seat's local queue: STOPPED when its oldest owed input has
    waited past the seat's cadence; an empty queue is an idle seat, ok."""
    if not isinstance(q, dict) or not isinstance(q.get("entries"), list):
        return "UNREADABLE", f"seat {seat}: its queue could not be read"
    cadence = float(q.get("cadence_min") or STANDING[seat]) * 60
    ages = [a for a in (_age(now, t) for t in q["entries"]) if a is not None]
    skew = len(q["entries"]) - len(ages)
    extra = f"; {skew} skew" if skew else ""
    if ages and max(ages) > cadence:
        return "STOPPED", (f"seat {seat}: {sum(a > cadence for a in ages)} queued input(s) past its "
                           f"{cadence / 60:g} min cadence, oldest {max(ages) / 60:.0f} min{extra}")
    if not q["entries"]:
        return "ok", f"seat {seat}: idle, nothing queued"
    return "ok", f"seat {seat}: {len(q['entries'])} queued, each under its {cadence / 60:g} min cadence{extra}"


def newest_launch(ledger: dict, role: str) -> str | None:
    """The nonce of the role's newest launch line that has no stop line."""
    stops = set(ledger.get("stops") or [])
    live = [(t, n) for t, n, r in ledger["launches"] if r == role and n not in stops]
    return max(live, key=lambda x: x[0])[1] if live else None


def judge_alive(a: dict | None, ledger: dict | None, now: float, seat: str) -> tuple[str, str]:
    """One standing seat's alive file, attributed: the per-role file is fresh
    only as the seat's own beat when a fresh id entry stands beside it (and,
    given the launch ledger, that entry is the role's newest launch)."""
    if not isinstance(a, dict) or a.get("role_t") is None or not isinstance(a.get("ids"), dict):
        return "UNREADABLE", f"seat {seat}: its alive file could not be read"
    if ledger is not None and ledger.get("launches") is None:
        return "UNREADABLE", f"seat {seat}: the launch ledger could not be read"
    cadence = float(a.get("cadence_min") or STANDING[seat]) * 60
    age = _age(now, a["role_t"])
    if age is None:
        return "UNREADABLE", f"seat {seat}: its alive file is stamped ahead of the clock (skew)"
    if age > cadence:
        return "STOPPED", f"seat {seat}: alive file {age / 60:.0f} min old, past its {cadence / 60:g} min cadence"
    fresh = sorted(i for i, t in a["ids"].items() if (g := _age(now, t)) is not None and g <= cadence)
    if len(fresh) > 1:
        return "STOPPED", f"DUPLICATE seat {seat}: {' '.join(fresh)}"
    if not fresh:
        return "STOPPED", f"FOREIGN {seat}: unattributed beat"
    if ledger is not None:
        newest = newest_launch(ledger, seat)
        if fresh[0] != newest:
            return "STOPPED", f"FOREIGN {seat}: {fresh[0]} (newest launch {newest or 'none'})"
        gen_t = a.get("gen_t")
        launched = max((t for t, n, r in ledger["launches"] if n == newest), default=None)
        if gen_t is not None and launched is not None and launched < gen_t:
            # seat_gen.py bump ran after this launch and no replacement is launched yet:
            # the fresh beat is the superseded seat's own pass, which DUPLICATE (two fresh ids) cannot see.
            return "STOPPED", f"SUPERSEDED {seat}: {fresh[0]} still beats; launched {(gen_t - launched) / 60:.0f} min before the gen bump"
    return "ok", f"seat {seat}: beat {age / 60:.0f} min ago by {fresh[0]}"


def seat_of(arm: str, snap: dict, now: float, bound: float) -> str:
    """The standing seat an origin arm's owed input waits on. The verdict arm's
    is the merge seat when any owed verdict is a merge and dispatch when any is not."""
    if arm != "verdict":
        return ARM_SEAT[arm]
    heads = snap.get("open_heads") or {}
    owed = [v for v in snap.get("verdicts") or []
            if (h := heads.get(str(v["pr"]))) and (h.startswith(v["sha"]) or v["sha"].startswith(h))
            and (a := _age(now, v["t"])) is not None and a > bound]
    kinds = {v["kind"] == "merge" for v in owed}
    return "merge and dispatch" if len(kinds) == 2 else "merge" if kinds == {True} else "dispatch"


def judge(snap: dict, bounds: dict) -> list[tuple[str, str, str]]:
    now = snap["now"]
    rows = []
    for arm in ARMS:
        word, detail = JUDGES[arm](snap, now, bounds[arm])
        if word == "STOPPED":
            detail = f"seat {seat_of(arm, snap, now, bounds[arm])}: {detail}"
        rows.append((arm, word, detail))
    for seat, q in (snap.get("seat_queues") or {}).items():
        rows.append((f"seat-{seat}", *judge_queue(q, now, seat)))
    for seat, a in (snap.get("seat_alives") or {}).items():
        rows.append((f"seat-alive-{seat}", *judge_alive(a, snap.get("launch_ledger"), now, seat)))
    return rows


def report(rows: list[tuple[str, str, str]], now: float) -> int:
    for arm, word, detail in rows:
        for ln in detail.split("\n"):  # one line per owed item, each a full PULSE line
            print(f"PULSE {arm} {word} {ln}")
    stopped = sum(w == "STOPPED" for _, w, _ in rows)
    unread = sum(w == "UNREADABLE" for _, w, _ in rows)
    print(f"pulse: {len(rows)} arms, {stopped} stopped, {unread} unreadable at "
          f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))}")
    return 1 if stopped else 2 if unread else 0


# --- the live adapters: each returns its input, or None when unreadable ---

def _git(cwd: str, *args: str) -> str:
    return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True).stdout


def read_orphans(cwd: str, remote: str) -> dict | None:
    env = dict(os.environ, HPO_BUS_REMOTE=remote)
    try:
        p = subprocess.run(["bash", str(HERE / "bus.sh"), "orphans", "--min-age-h", "0"],
                           cwd=cwd, env=env, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return {"rc": p.returncode, "out": p.stdout}


def read_verdicts(cwd: str, remote: str) -> list | None:
    try:
        _git(cwd, "fetch", "-q", "--prune", remote, f"+refs/heads/review/*:{NS}/review/*")
        out = _git(cwd, "for-each-ref", "--format=%(committerdate:unix)%09%(subject)", f"{NS}/review/")
    except subprocess.CalledProcessError:
        return None
    vs = []
    for line in out.splitlines():
        t, _, subj = line.partition("\t")
        m = VERDICT_RE.match(subj)
        if m:
            vs.append({"pr": int(m.group(1)), "kind": m.group(2), "sha": m.group(3), "t": int(t)})
    return vs


def read_last_open(repo: str) -> int | None:
    """Epoch of the newest pull request opened from a fix/ or handoff/ head."""
    for page in range(1, 6):
        try:
            p = subprocess.run(["gh", "api", f"repos/{repo}/pulls?state=all&sort=created&direction=desc"
                                f"&per_page=100&page={page}", "--jq", ".[] | [.head.ref, .created_at] | @tsv"],
                               capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if p.returncode != 0 or not p.stdout.strip():
            return None
        for head, created in (l.split("\t") for l in p.stdout.splitlines()):
            if head.startswith(("fix/", "handoff/")):
                return calendar.timegm(time.strptime(created, "%Y-%m-%dT%H:%M:%SZ"))
    return None


def read_open_heads(repo: str) -> dict | None:
    heads: dict = {}
    for page in range(1, 11):
        try:
            p = subprocess.run(["gh", "api", f"repos/{repo}/pulls?state=open&per_page=100&page={page}",
                                "--jq", '.[] | "\\(.number) \\(.head.sha)"'],
                               capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if p.returncode != 0:
            return None
        rows = [l.split() for l in p.stdout.splitlines() if l.strip()]
        heads.update({n: s for n, s in rows})
        if len(rows) < 100:
            return heads
    return None  # more than ten pages is not a board this reads whole


def read_state(cwd: str, remote: str) -> dict:
    try:
        plans = [(int(m.group(1)), m.group(0)) for m in
                 (PLAN_RE.match(l.split("\t")[-1]) for l in
                  _git(cwd, "ls-remote", remote, "refs/heads/handoff/audit-r*-plan").splitlines()) if m]
        if not plans:
            return {"state_ref": None, "main_t": None, "state_t": None}
        ref = max(plans)[1]
        _git(cwd, "fetch", "-q", remote, f"+refs/heads/main:{NS}/main", f"+{ref}:{NS}/state")
        st = int(_git(cwd, "log", "-1", "--format=%ct", f"{NS}/state").strip())
        main = [int(x) for x in _git(cwd, "log", "--first-parent", "-200", "--format=%ct", f"{NS}/main").split()]
        mt = oldest_unfollowed(main, st)
    except (subprocess.CalledProcessError, ValueError):
        return {"state_ref": None, "main_t": None, "state_t": None}
    return {"state_ref": ref[len("refs/heads/"):], "main_t": mt, "state_t": st}


def oldest_unfollowed(main_times: list[int], state_t: int) -> int:
    """The oldest main commit time newer than the state ref's last commit, else
    main's newest: a main that keeps moving past a dead beat cannot reset the age."""
    return min((t for t in main_times if t > state_t), default=max(main_times))


def repo_of(cwd: str, remote: str) -> str | None:
    try:
        url = _git(cwd, "remote", "get-url", remote).strip()
    except subprocess.CalledProcessError:
        return None
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url)
    return m.group(1) if m else None


def split_spec(spec: str) -> tuple[str, str, str]:
    """`SEAT=FILE[:MIN]` -> (seat, file, min-or-empty)."""
    seat, _, rest = spec.partition("=")
    path, _, mins = rest.partition(":") if re.search(r":\d+(\.\d+)?$", rest) else (rest, "", "")
    return seat, path, mins


def read_queue(spec: str) -> tuple[str, dict | None]:
    """`SEAT=FILE[:MIN]` -> (seat, {"entries": [epoch...], "cadence_min": MIN}),
    the entries None when the file is missing or a line is not `<epoch> <text>`."""
    seat, path, mins = split_spec(spec)
    try:
        entries = [int(l.split()[0]) for l in Path(path).read_text().splitlines() if l.strip()]
    except (OSError, ValueError):
        entries = None
    return seat, {"entries": entries, "cadence_min": float(mins) if mins else None}


def read_alive(spec: str) -> tuple[str, dict | None]:
    """`SEAT=FILE[:MIN]` -> (seat, {"role_t", "ids": {id: mtime}, "cadence_min"}).
    role_t is None when FILE is missing; the ids are `FILE.d/*` mtimes, none
    when that directory is absent (a fresh FILE with no id is then foreign)."""
    seat, path, mins = split_spec(spec)
    try:
        role_t = int(os.stat(path).st_mtime)
    except OSError:
        role_t = None
    ids = {}
    d = Path(path + ".d")
    if d.is_dir():
        for e in d.iterdir():
            try:
                ids[e.name] = int(e.stat().st_mtime)
            except OSError:
                pass
    out = {"role_t": role_t, "ids": ids, "cadence_min": float(mins) if mins else None}
    sd = os.environ.get("HPO_STATE_DIR")
    if sd:  # the generation token seat_gen.py bump wrote: `<n> <epoch>`
        try: out["gen_t"] = int((Path(sd) / f"{seat}.gen").read_text().split()[1])
        except (OSError, ValueError, IndexError): pass
    return seat, out


def read_ledger(path: str) -> dict:
    """The launch ledger: `<ts> <nonce> <role> ...` launches and `<ts> <nonce>
    stop` stops; launches None when the file is missing or a line is malformed."""
    launches, stops = [], []
    try:
        for line in Path(path).read_text().splitlines():
            f = line.split()
            if not f:
                continue
            ts, nonce, what = int(f[0]), f[1], f[2]
            (stops.append(nonce) if what == "stop" else launches.append((ts, nonce, what)))
    except (OSError, ValueError, IndexError):
        return {"launches": None, "stops": []}
    return {"launches": launches, "stops": stops}


def snapshot_live(cwd: str, remote: str, repo: str | None, train_state: str | None = None) -> dict:
    snap = {"now": int(time.time()), "orphans": read_orphans(cwd, remote),
            "last_open_t": read_last_open(repo) if repo else None,
            "verdicts": read_verdicts(cwd, remote),
            "open_heads": read_open_heads(repo) if repo else None}
    if train_state:
        snap["train"] = read_train(train_state)
    snap.update(read_state(cwd, remote))
    return snap


# --- self-test ---

def self_test() -> int:
    passed = failed = 0

    def check(name: str, ok: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + ok, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    now = 1_792_568_400  # 2026-10-21T07:40:00Z, the 10-21 takeover
    H, B = 3600, bounds_s(3, 2, 45)
    s_head, s_blk = "baa75f58ae7f9c00334d92da24d3285e1b047277", "de28f656ba17e2e381471d8d3a50dffdf2840cfc"
    clean = "orphans: 0 stranded, 0 superseded; skipped no-body=3 named=40 ancestor=60 young=1; origin main df6ca4b\n"

    def snap(**kw) -> dict:
        s = {"now": now, "orphans": {"rc": 0, "out": clean}, "last_open_t": now - 9 * H,
             "verdicts": [{"pr": 2526, "kind": "merge", "sha": s_head, "t": now - 20 * 60}],
             "open_heads": {"2526": s_head, "2531": "f" * 40},
             "state_ref": "handoff/audit-r10-plan", "main_t": now - 50 * 60, "state_t": now - 49 * 60}
        s.update(kw)
        return s

    def words(s: dict, b: dict = B) -> dict:
        return {arm: w for arm, w, _ in judge(s, b)}

    # Null control: a driven programme reads ok on every arm, and exits 0.
    healthy = snap()
    check("null control: a healthy board is ok on all three arms",
          words(healthy) == dict.fromkeys(ARMS, "ok"))
    # The 10-21 shape, as measured at the takeover: the #2527 blocked verdict
    # 7.7 h at its head, and nine stranded handoffs that all predate the last
    # opening (23:44Z, 7.9 h before) -- the backlog the orphan record owns.
    stranded = ("ORPHAN r10-merge-pr-mandate 1a2b3c4 110.0h uncovered=3 repair=opener\n"
                "ORPHAN r10-roster-sync 5d6e7f8 10.7h uncovered=1 repair=opener\n" + clean.replace("0 stranded", "2 stranded"))
    d1021 = snap(orphans={"rc": 1, "out": stranded}, last_open_t=now - int(7.9 * H),
                 verdicts=[{"pr": 2527, "kind": "blocked", "sha": s_blk, "t": now - int(7.7 * H)}],
                 open_heads={"2527": s_blk})
    r = {arm: (w, d) for arm, w, d in judge(d1021, B)}
    check("the 10-21 shape: the blocked #2527 verdict 7.7 h at its head is STOPPED",
          r["verdict"][0] == "STOPPED" and "#2527 blocked de28f656 7.7 h" in r["verdict"][1])
    check("the 10-21 shape: a backlog older than the last opening is counted, not a stop",
          r["opener"][0] == "ok" and "2 older than the last opening" in r["opener"][1])
    check("the 10-21 shape: a beat that died with the train is not blamed while main is still",
          r["state-beat"][0] == "ok")
    # The opener stopped: a handoff arrived 4 h ago and nothing was opened since (6 h).
    starved = snap(orphans={"rc": 1, "out": "ORPHAN r10-new 1a2b3c4 4.0h uncovered=1 repair=opener\n"
                            "ORPHAN r10-old 5d6e7f8 50.0h uncovered=1 repair=opener\n" + clean},
                   last_open_t=now - 6 * H)
    ro = {arm: (w, d) for arm, w, d in judge(starved, B)}
    check("a handoff 4 h old with no opening since it arrived: opener STOPPED, the rest ok",
          ro["opener"][0] == "STOPPED" and "oldest r10-new 4.0 h; 1 older than the last opening" in ro["opener"][1]
          and ro["verdict"][0] == ro["state-beat"][0] == "ok")
    check("the same handoff with an opening after it arrived is ok",
          words(snap(orphans=starved["orphans"], last_open_t=now - 1 * H))["opener"] == "ok")
    # The beat dead while the train still merges (10-19 14:11Z-16:45Z).
    beat = snap(main_t=now - 60 * 60, state_t=now - 155 * 60)
    check("main moved 60 min ago, the state ref did not follow: state-beat STOPPED, the rest ok",
          words(beat) == {"opener": "ok", "verdict": "ok", "state-beat": "STOPPED"})
    # Main moved at 60, 30 and 5 min ago past a beat last seen 70 min ago: the
    # age is the oldest unfollowed move's, so the newer moves cannot hide it.
    mts = [now - 5 * 60, now - 30 * 60, now - 60 * 60, now - 90 * 60]
    check("the state-beat age is the oldest main move the state ref has not followed",
          oldest_unfollowed(mts, now - 70 * 60) == now - 60 * 60
          and oldest_unfollowed(mts, now - 2 * 60) == now - 5 * 60)
    # The bounds are honoured: young inputs are not a stop.
    young = snap(orphans={"rc": 1, "out": "ORPHAN r10-x 1a2b3c4 0.5h uncovered=1 repair=opener\n" + clean},
                 verdicts=[{"pr": 2526, "kind": "merge", "sha": s_head, "t": now - 30 * 60}],
                 main_t=now - 10 * 60, state_t=now - 70 * 60)
    check("inputs younger than their bounds are ok on every arm", words(young) == dict.fromkeys(ARMS, "ok"))
    # Perturbation: the same 7.7 h verdict under a 9 h bound is ok -- the bound is what decides.
    check("perturbation: a --verdict-h above the verdict's age reads it ok",
          words(d1021, bounds_s(3, 9, 45))["verdict"] == "ok")
    # Consumed verdicts never fire, however old: merged (absent) or head moved.
    old = [{"pr": 2526, "kind": "merge", "sha": s_head, "t": now - 50 * H},
           {"pr": 2531, "kind": "blocked", "sha": "a" * 40, "t": now - 50 * H}]
    check("a verdict whose pull request merged or whose head moved is consumed",
          words(snap(verdicts=old, open_heads={"2531": "f" * 40}))["verdict"] == "ok")
    # A live merge train holds verdicts the pulse used to count STOPPED (11-11 01:10Z).
    def held(alive: bool, seen: dict, spooled: list) -> dict:
        v = [{"pr": n, "kind": "merge", "sha": f"{n:040x}", "t": now - 5 * H} for n in (1, 2, 3)]
        return {arm: w for arm, w, _ in judge(snap(verdicts=v, open_heads={str(n): f"{n:040x}" for n in (1, 2, 3)},
                 train={"alive": alive, "seen": seen, "spooled": spooled}), B)}["verdict"]
    seen = {"1": {"verdict": f"{1:040x}", "state": "pending"}, "3": {"verdict": f"{3:040x}", "state": "skipped"}}
    check("a spooled and a pending PR are held by a live train; the one it skipped at this verdict is STOPPED",
          held(True, seen, [2]) == "STOPPED"
          and judge(snap(verdicts=[{"pr": 1, "kind": "merge", "sha": f"{1:040x}", "t": now - 5 * H},
                                   {"pr": 2, "kind": "merge", "sha": f"{2:040x}", "t": now - 5 * H}],
                         open_heads={"1": f"{1:040x}", "2": f"{2:040x}"},
                         train={"alive": True, "seen": seen, "spooled": [2]}), B)[1][1] == "ok")
    check("a dead train pid holds nothing: the same pending and spooled PRs are STOPPED",
          held(False, seen, [2]) == "STOPPED"
          and judge(snap(verdicts=[{"pr": 1, "kind": "merge", "sha": f"{1:040x}", "t": now - 5 * H}],
                         open_heads={"1": f"{1:040x}"},
                         train={"alive": False, "seen": seen, "spooled": []}), B)[1][1] == "STOPPED")
    check("null control: a PR skipped at its current verdict stays STOPPED under a live train",
          judge(snap(verdicts=[{"pr": 3, "kind": "merge", "sha": f"{3:040x}", "t": now - 5 * H}],
                     open_heads={"3": f"{3:040x}"}, train={"alive": True, "seen": seen, "spooled": []}), B)[1][1] == "STOPPED")
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "queue-add.jsonl").write_text(json.dumps({"pr": 7, "verdict": "a" * 40}) + "\n")
        (Path(td) / "queue.seen.json").write_text(json.dumps({"8": {"verdict": "b" * 40, "state": "pending"}}))
        (Path(td) / "train.pid").write_text(f"{os.getpid()}\n")
        tr = read_train(td)
        check("read_train reads the spool, the QUEUE_SEEN record and the pid through merge_train's readers",
              tr == {"alive": True, "seen": {"8": {"verdict": "b" * 40, "state": "pending"}}, "spooled": [7]})
    # The live path: main() --train-state -> snapshot_live -> judge_verdict, the readers of git and REST stubbed.
    with tempfile.TemporaryDirectory() as td:
        st, dump = Path(td) / "train", Path(td) / "dump.json"
        st.mkdir()
        (st / "queue-add.jsonl").write_text(json.dumps({"pr": 7, "verdict": "7" * 40}) + "\n")
        (st / "train.pid").write_text(f"{os.getpid()}\n")
        stubs = {"read_orphans": lambda c, r: {"rc": 0, "out": ""}, "read_last_open": lambda r: int(time.time()),
                 "read_verdicts": lambda c, r: [{"pr": 7, "kind": "merge", "sha": "7" * 40, "t": int(time.time()) - 5 * H}],
                 "read_open_heads": lambda r: {"7": "7" * 40}, "read_state": lambda c, r: {"state_ref": None}}
        saved = {k: globals()[k] for k in stubs}
        globals().update(stubs)
        try:
            def live(*extra):
                import contextlib, io
                with contextlib.redirect_stdout(io.StringIO()) as buf:
                    rc = main(["--checkout", td, "--repo", "o/r", "--dump", str(dump), *extra])
                return rc, json.loads(dump.read_text()), buf.getvalue()
            rc, dumped, out1 = live("--train-state", str(st))
            check("main --train-state reads the live train into the snapshot and the spooled verdict is not STOPPED",
                  dumped.get("train", {}).get("spooled") == [7] and dumped["train"]["alive"] is True
                  and "held by train" in out1)
            rc0, none, out0 = live("--train-state", str(Path(td) / "absent"))
            check("null control: a train state with no spool and no pid holds nothing, so the verdict is STOPPED",
                  rc0 == 1 and none.get("train", {}).get("spooled") == [] and none.get("train", {}).get("alive") is False)
        finally:
            globals().update(saved)
    # Fail closed: an input not read is UNREADABLE, never ok, and the exit is 2.
    shut = snap(orphans={"rc": 3, "out": "bus: orphans: could not fetch"}, verdicts=None,
                state_ref=None)
    check("an unread last opening is UNREADABLE, never ok",
          words(snap(last_open_t=None))["opener"] == "UNREADABLE")
    check("unreadable inputs read UNREADABLE on every arm, never ok",
          words(shut) == dict.fromkeys(ARMS, "UNREADABLE"))
    check("a state ref with main or its own commit unread is UNREADABLE",
          words(snap(main_t=None))["state-beat"] == words(snap(state_t=None))["state-beat"] == "UNREADABLE")
    check("bus.sh rc 0 with no summary line is UNREADABLE",
          words(snap(orphans={"rc": 0, "out": ""}))["opener"] == "UNREADABLE")
    check("bus.sh rc 2 or more is UNREADABLE even beside a summary line",
          words(snap(orphans={"rc": 3, "out": clean}))["opener"] == "UNREADABLE")
    # A stamp ahead of the clock is unknowable: never aged, named skew.
    sk = {arm: (w, d) for arm, w, d in judge(snap(
        verdicts=[{"pr": 2526, "kind": "merge", "sha": s_head, "t": now + 600}],
        main_t=now + 600, state_t=now - 50 * H), B)}
    check("a stamp ahead of the clock is never aged and is named skew",
          sk["verdict"] == ("ok", sk["verdict"][1]) and "skew" in sk["verdict"][1]
          and sk["state-beat"][0] == "ok" and "skew" in sk["state-beat"][1])
    # The parsers read the real shapes the bus and the reviewer write.
    m = VERDICT_RE.match("verdict: #2527 Fix review: blocked de28f656ba17e2e381471d8d3a50dffdf2840cfc root-cause-unanswered: x")
    check("the verdict subject parser reads a blocked verdict's PR, kind and head",
          bool(m) and m.groups() == ("2527", "blocked", s_blk))
    check("a design-review subject is not a verdict",
          VERDICT_RE.match("design review round 3: orchestration machinery rev 3 (APPROVE)") is None)
    unk = snap(orphans={"rc": 1, "out": "ORPHAN r10-y 1a2b3c4 unknown-age uncovered=? repair=review\n" + clean})
    rr = {arm: (w, d) for arm, w, d in judge(unk, B)}
    check("an orphan of unknown age is named, never aged", rr["opener"][0] == "ok" and "1 of unknown age" in rr["opener"][1])
    # The standing seats (decision 0015). Each origin arm's STOPPED line names the
    # seat its input waits on: the 10-21 blocked verdict is dispatch's to route,
    # a merge verdict and a dead state beat are the merge seat's, a starved
    # opener is dispatch's.
    check("a STOPPED blocked verdict names the dispatch seat",
          r["verdict"][1].startswith("seat dispatch: 1 verdict(s)"))
    mv = snap(verdicts=[{"pr": 2526, "kind": "merge", "sha": s_head, "t": now - 5 * H}])
    check("a STOPPED merge verdict names the merge seat",
          dict((a, d) for a, _, d in judge(mv, B))["verdict"].startswith("seat merge: "))
    two = snap(verdicts=[{"pr": 2527, "kind": "blocked", "sha": s_blk, "t": now - 9 * H},
                         {"pr": 2526, "kind": "merge", "sha": s_head, "t": now - 5 * H}],
               open_heads={"2527": s_blk, "2526": s_head})
    d2 = dict((a, d) for a, _, d in judge(two, B))["verdict"]
    check("two owed verdicts name both PRs on two lines and both seats",
          d2.startswith("seat merge and dispatch: ") and "#2527 blocked" in d2 and "\n#2526 merge" in d2)
    check("one owed verdict prints one line", "\n" not in r["verdict"][1])
    check("a STOPPED state beat names the merge seat, a starved opener the dispatch seat",
          dict((a, d) for a, _, d in judge(beat, B))["state-beat"].startswith("seat merge: ")
          and ro["opener"][1].startswith("seat dispatch: "))
    check("an ok arm names no seat", not r["opener"][1].startswith("seat "))
    roles = HERE.parents[2] / "dev/governance/roles"
    check("every standing seat pulse judges is a tracked contract, and every contract a seat",
          sorted(p.name for p in roles.glob("standing-*.md")) == sorted(f"standing-{s}.md" for s in (*STANDING, *RETIRED))
          and not set(STANDING) & set(RETIRED))
    # Null control: an idle seat with nothing owed is not STOPPED, however long idle.
    idle = snap(seat_queues={"dispatch": {"entries": []}, "merge": {"entries": []}})
    wi, di = words(idle), {a: d for a, _, d in judge(idle, B)}
    check("null control: idle standing seats with nothing queued are ok, and add one arm each",
          wi["seat-dispatch"] == wi["seat-merge"] == "ok" and len(wi) == len(ARMS) + 2
          and di["seat-dispatch"] == "seat dispatch: idle, nothing queued")
    late = snap(seat_queues={"dispatch": {"entries": [now - 61 * 60, now - 5 * 60]},
                             "merge": {"entries": [now - 119 * 60]}})
    rl = {a: (w, d) for a, w, d in judge(late, B)}
    check("a queued input older than the seat's cadence is STOPPED, naming the seat",
          rl["seat-dispatch"][0] == "STOPPED"
          and rl["seat-dispatch"][1].startswith("seat dispatch: 1 queued input(s) past its 60 min cadence, oldest 61 min"))
    check("a queued input under the seat's cadence is ok", rl["seat-merge"][0] == "ok")
    check("perturbation: a 90 min override reads the 61 min input ok",
          words(snap(seat_queues={"dispatch": {"entries": [now - 61 * 60], "cadence_min": 90}}))["seat-dispatch"] == "ok")
    check("an unread queue is UNREADABLE, never ok",
          words(snap(seat_queues={"merge": {"entries": None, "cadence_min": None}}))["seat-merge"] == "UNREADABLE")
    check("a queued stamp ahead of the clock is never aged",
          words(snap(seat_queues={"merge": {"entries": [now + 600]}}))["seat-merge"] == "ok")
    with tempfile.TemporaryDirectory() as td:
        qf, mf = Path(td) / "dispatch.q", Path(td) / "gone.q"
        qf.write_text(f"{now - 61 * 60} append-carry R10-X\n\n")
        seat, q = read_queue(f"dispatch={qf}")
        check("read_queue reads `<epoch> <text>` lines and skips blanks",
              seat == "dispatch" and q == {"entries": [now - 61 * 60], "cadence_min": None})
        check("read_queue takes a :MIN override and reads a missing file as unreadable",
              read_queue(f"merge={qf}:90")[1]["cadence_min"] == 90.0
              and read_queue(f"merge={mf}")[1]["entries"] is None)
        f = Path(td) / "late.json"
        f.write_text(json.dumps(late))
        out = subprocess.run([sys.executable, "-I", __file__, "--snapshot", str(f)], capture_output=True, text=True)
        check("--snapshot judges the seat queues: exit 1, the STOPPED line names the seat, five arms",
              out.returncode == 1 and "PULSE seat-dispatch STOPPED seat dispatch:" in out.stdout
              and "pulse: 5 arms, 1 stopped" in out.stdout)
        bad = subprocess.run([sys.executable, "-I", __file__, "--snapshot", str(f), "--seat-queue", f"janitor={qf}"],
                             capture_output=True, text=True)
        check("--seat-queue refuses a seat no contract defines", bad.returncode == 2 and "janitor" in bad.stderr)
        for gone in RETIRED:
            ret = subprocess.run([sys.executable, "-I", __file__, "--snapshot", str(f), "--seat-queue", f"{gone}={qf}"],
                                 capture_output=True, text=True)
            check(f"--seat-queue refuses the retired seat {gone}, a beat row now",
                  ret.returncode == 2 and "retired into beat rows" in ret.stderr)
    # WHO BEAT: the per-role alive file alone never makes a seat live.
    def alive(role_min=1, ids=None, mins=None):
        return {"seat_alives": {"merge": {"role_t": now - role_min * 60, "cadence_min": mins,
                "ids": {i: now - m * 60 for i, m in (ids or {}).items()}}}}

    def one(extra, led=None):
        s = snap(**extra)
        if led is not None:
            s["launch_ledger"] = led
        return {a: (w, d) for a, w, d in judge(s, B)}["seat-alive-merge"]

    L = {"launches": [(now - 9 * H, "old", "merge"), (now - 3 * H, "new", "merge"), (now - 2 * H, "x", "tick")],
         "stops": []}
    check("a fresh per-role file with no id entry is FOREIGN, STOPPED-class (the P299 orphan loop)",
          one(alive(1, {})) == ("STOPPED", "FOREIGN merge: unattributed beat"))
    check("a stale per-role file is STOPPED, and a stale id entry beside it cannot save it",
          one(alive(130, {"new": 1}))[0] == "STOPPED"
          and one(alive(130, {"new": 1}))[1].startswith("seat merge: alive file 130 min old"))
    check("a per-role file fresh beside only a stale id entry is FOREIGN, never ok",
          one(alive(1, {"new": 130}))[1] == "FOREIGN merge: unattributed beat")
    check("one fresh id entry beside a fresh per-role file is ok", one(alive(1, {"new": 1}))[0] == "ok")
    check("null control: one fresh id and one stale id is not DUPLICATE",
          one(alive(1, {"new": 1, "old": 300}))[0] == "ok")
    check("two fresh ids of one role print DUPLICATE seat <role>: <id> <id>",
          one(alive(1, {"b": 1, "a": 2})) == ("STOPPED", "DUPLICATE seat merge: a b"))
    check("a missing alive file is UNREADABLE, never skipped",
          one({"seat_alives": {"merge": {"role_t": None, "ids": {}, "cadence_min": None}}})[0] == "UNREADABLE")
    check("a MIN override widens the cadence: a 90 min old file is ok at :120",
          one(alive(90, {"new": 90}, mins=120))[0] == "ok")
    check("with the ledger, a fresh id that is the newest unstopped launch is ok even when an older launch has no stop line (null)",
          one(alive(1, {"new": 1}), L)[0] == "ok")
    check("with the ledger, a fresh id under an older launch is FOREIGN naming the newest",
          one(alive(1, {"old": 1}), L) == ("STOPPED", "FOREIGN merge: old (newest launch new)"))
    stopped = {"launches": L["launches"], "stops": ["new"]}
    check("a stop line retires a launch: the next-newest becomes the one a beat must come from",
          one(alive(1, {"old": 1}), stopped)[0] == "ok" and one(alive(1, {"new": 1}), stopped)[0] == "STOPPED")
    check("a role with every launch stopped has no newest: its fresh id is FOREIGN (newest launch none)",
          one(alive(1, {"new": 1}), {"launches": L["launches"], "stops": ["old", "new"]})[1]
          == "FOREIGN merge: new (newest launch none)")
    gl = lambda gt, ids=None: one({"seat_alives": {"merge": {**alive(1, ids or {"new": 1})["seat_alives"]["merge"], "gen_t": gt}}}, L)
    check("a gen bump after the newest launch, with that launch still beating, is SUPERSEDED (DUPLICATE sees one id)",
          gl(now - 1 * H) == ("STOPPED", "SUPERSEDED merge: new still beats; launched 120 min before the gen bump"))
    check("null control: a gen bump before the newest launch is ok", gl(now - 4 * H)[0] == "ok")
    check("null control: no gen token is ok", one(alive(1, {"new": 1}), L)[0] == "ok")
    check("an unreadable launch ledger is UNREADABLE", one(alive(1, {"new": 1}), {"launches": None, "stops": []})[0] == "UNREADABLE")
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        af, lf = t / "merge.alive", t / "ledger"
        af.write_text("")
        (t / "merge.alive.d").mkdir()
        (t / "merge.alive.d" / "new").write_text("")
        lf.write_text(f"{now - 9 * H} old merge x\n{now - 3 * H} new merge y\n\n{now - 2 * H} old stop\n")
        seat, al = read_alive(f"merge={af}:30")
        check("read_alive reads the per-role mtime, the FILE.d entries and the :MIN override",
              seat == "merge" and al["role_t"] == int(af.stat().st_mtime) and list(al["ids"]) == ["new"]
              and al["cadence_min"] == 30.0)
        check("read_alive reads a missing file as role_t None", read_alive(f"merge={t / 'gone'}")[1]["role_t"] is None)
        check("read_ledger pairs a stop with its nonce and a malformed line is unreadable",
              read_ledger(str(lf)) == {"launches": [(now - 9 * H, "old", "merge"), (now - 3 * H, "new", "merge")],
                                       "stops": ["old"]}
              and read_ledger(str(t / "gone"))["launches"] is None)
        (t / "bad").write_text("12 onlytwo\n")
        check("a ledger line with fewer than three fields is unreadable", read_ledger(str(t / "bad"))["launches"] is None)
        live = subprocess.run([sys.executable, "-I", __file__, "--seat-alive", f"merge={af}", "--launch-ledger", str(lf),
                               "--repo", "x/y", "--checkout", td], capture_output=True, text=True)
        check("the CLI accepts --seat-alive and --launch-ledger and prints a seat-alive-merge arm",
              "PULSE seat-alive-merge" in live.stdout)
        (t / "merge.gen").write_text(f"2 {int(time.time())}\n")  # seat_gen.py bump's `<n> <epoch>`, after every launch
        gen = subprocess.run([sys.executable, "-I", __file__, "--seat-alive", f"merge={af}", "--launch-ledger", str(lf),
                              "--repo", "x/y", "--checkout", td], capture_output=True, text=True,
                             env={**os.environ, "HPO_STATE_DIR": td})
        check("the CLI reads $HPO_STATE_DIR/<seat>.gen: a bump after the newest launch prints SUPERSEDED",
              "SUPERSEDED merge: new still beats" in gen.stdout and "SUPERSEDED" not in live.stdout)
        badseat = subprocess.run([sys.executable, "-I", __file__, "--snapshot", str(t / "none"), "--seat-alive", f"janitor={af}"],
                                 capture_output=True, text=True)
        check("--seat-alive refuses a seat no contract defines", badseat.returncode == 2 and "janitor" in badseat.stderr)
    # The CLI: --snapshot judges a dumped board, and the exit codes are 1 / 2 / 0.
    with tempfile.TemporaryDirectory() as td:
        codes = []
        for i, s in enumerate((d1021, shut, healthy)):
            f = Path(td) / f"s{i}.json"
            f.write_text(json.dumps(s))
            out = subprocess.run([sys.executable, "-I", __file__, "--snapshot", str(f)],
                                 capture_output=True, text=True)
            codes.append(out.returncode)
            if i == 0:
                last = out.stdout.splitlines()[-1] if out.stdout else ""
        check("--snapshot exits 1 on a stop, 2 on unreadable, 0 on a healthy board", codes == [1, 2, 0])
        check("the summary line counts the arms", last.startswith("pulse: 3 arms, 1 stopped, 0 unreadable at 2026-10-21T07:40:00Z"))
    print(f"pulse self-test: {passed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--repo", help="OWNER/REPO for the REST read (default: from the remote's URL)")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--checkout", default=".", help="a clone of the repository (default: the cwd)")
    ap.add_argument("--opener-h", type=float, default=3.0)
    ap.add_argument("--verdict-h", type=float, default=2.0)
    ap.add_argument("--state-min", type=float, default=45.0)
    ap.add_argument("--snapshot", type=Path, help="judge this dumped snapshot instead of origin")
    ap.add_argument("--now", type=int, help="with --snapshot: the reading clock (epoch seconds)")
    ap.add_argument("--dump", type=Path, help="write the live snapshot judged here")
    ap.add_argument("--seat-queue", action="append", default=[], metavar="SEAT=FILE[:MIN]",
                    help="judge a standing seat on its local queue file (repeatable)")
    ap.add_argument("--seat-alive", action="append", default=[], metavar="SEAT=FILE[:MIN]",
                    help="judge a standing seat on its alive file and per-id entries FILE.d/ (repeatable)")
    ap.add_argument("--launch-ledger", metavar="FILE",
                    help="with --seat-alive: the launch ledger the fresh id must be the newest unstopped launch of")
    ap.add_argument("--train-state", default=os.path.join(os.environ.get("HPO_STATE_DIR") or "", "merge_train") if os.environ.get("HPO_STATE_DIR") else None,
                    help="the merge train's state dir (default $HPO_STATE_DIR/merge_train): a verdict its live train holds is not STOPPED")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    for flag, specs in (("--seat-queue", a.seat_queue), ("--seat-alive", a.seat_alive)):
        bad = [s for s in specs if s.partition("=")[0] not in STANDING or not s.partition("=")[2]]
        if bad:
            ap.error(f"{flag} takes SEAT=FILE[:MIN], SEAT one of {', '.join(STANDING)} (tick and roster are retired into beat rows): {bad}")
    if a.self_test:
        return self_test()
    b = bounds_s(a.opener_h, a.verdict_h, a.state_min)
    if a.snapshot:
        snap = json.loads(a.snapshot.read_text())
        if a.now is not None:
            snap["now"] = a.now
    else:
        snap = snapshot_live(a.checkout, a.remote, a.repo or repo_of(a.checkout, a.remote), a.train_state)
        snap["seat_queues"] = dict(map(read_queue, a.seat_queue))
        snap["seat_alives"] = dict(map(read_alive, a.seat_alive))
        if a.launch_ledger:
            snap["launch_ledger"] = read_ledger(a.launch_ledger)
        if a.dump:
            a.dump.write_text(json.dumps(snap, indent=1) + "\n")
    return report(judge(snap, b), snap["now"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
