#!/usr/bin/env python3
"""After a merge: the bookkeeping no contract hands an agent (`standing-merge.md`).

    python3 tools/audit/seat/postmerge.py [--repo O/R] [--queue-state Q] [--dry-run] [--retry] <PR>
    python3 tools/audit/seat/postmerge.py --defer [--repo O/R] [--queue-state Q] <PR>
    python3 tools/audit/seat/postmerge.py drain [--queue-state Q]
    python3 tools/audit/seat/postmerge.py close-group [--repo O/R] [--dry-run] <GROUP>...
    python3 tools/audit/seat/postmerge.py --self-test [--no-mutants]

Both merge paths call it once the merge is confirmed: `merge_pr.sh` runs it
synchronously; `merge_train.py`'s landing spools it (`--defer`) and spawns a
`drain`, so the next merge never waits on the roster write (DEFERRED below).
Q, the QUEUE STATE, is `--queue-state` (`--state-dir` is the same option),
default `$HPO_STATE_DIR`: the beat's S, never the train's own state dir. It
runs, in order, and a failure in any is printed as
`OWED <step>: <why>` and never undoes the merge or stops the next step:

  record   `record_beat.py`: one record-issue line from the fixed template, posted by
           `tools/pr/gh_comment.py` with a byte-identical read-back.
  stage    `roster_sync.py --apply` derives the group's `done` stage from the
           merged pull request, the group resolved from the roster
           (`record_beat.resolve_group`), never guessed. A refused or raced
           sync queues `set-stage <GROUP> done --at-sha <merge sha>` on the
           beat's roster drain (below) and prints `stage QUEUED <line>`. The
           direct push is still tried first. The drain retries nothing it refused but
           records each refusal in its events, and it is the one writer of the
           retry (a second push loop here lost every race against a
           backlogged drain). With no group, or a queue it cannot write, it
           prints `set-stage owed <GROUP>|no-group <merge sha>` and is owed.
  marks    each merged-body line `Carry N: built here (<KEY>, ...)` or `Carry
           N: dismissed (<KEY>, <reason>)` is one `mark-carry <GROUP> --match
           <KEY> implemented <merge sha>|dismissed <reason>` op on the drain,
           keyed on KEY because the body counts carries from 1 and the roster
           from 0. KEY must be contained in exactly one carry of the group; a
           line naming no key, or one hitting zero or two carries, prints
           `OWED mark: ...` and queues nothing. A carry already marked is
           skipped. The drain applies gating ops first, so the stage op lands
           first, written `carries-open` over the pending marks, and the last
           mark closes it to `done` (roster_edit.close_discharged).

THE QUEUE is `Q/roster-drain.queue`, the file beat_jobs.py's
roster-drain row drains. Each line goes through roster_queue.py's `enqueue`.
The editor's own refusal at the roster tip refuses it now (owed, with the
reason). Its key is `postmerge_key(<merge sha>, <op>)`, so a line already
queued for the merge -- keyed, marked, or the older `# postmerge <sha>` form --
is not appended again. Each line is one newline-terminated `O_APPEND` write.
  main     `merge_train.py classify <merge sha> --main`: main's own suite
           state, the one rule the train and the sweep read (no third). RED or
           unreadable is owed; WAIT (the push's checks still running) is not.

The state docs are the plan-beat's alone (beat_jobs.py `plan-beat`): a second
writer here raced it and its rejected push printed `OWED docs: rc 2: hi`.

DEFERRED (R11-TRAIN-THROUGHPUT). `--defer` writes `Q/postmerge.spool/<ns>-<pr>.json`
= `{v: 1, pr, repo, spooled_at}` with O_EXCL (a PR already pending appends
nothing) and exits 0, or 2 when it cannot write, the caller's cue to run the
synchronous form. `drain` takes `Q/postmerge.drain.lock` non-blocking (held:
exit 0) and runs one pass over the spool, oldest first:
  1. each record's steps but the sync (record, marks, main), once: their
     outcome is kept in the record (`stepped`), so a pending record re-runs
     none of them; a record of a version it does not know is left in place;
  2. ONE `roster_sync.py --apply` for the whole pass (it reconciles every
     merged pull request), under one roster_lib writer lease waited for at
     most LEASE_WAIT_S. No lease, or a sync that exits non-zero: no fallback
     op is queued. A stage the queue closes first is never a transition, so
     the sync would append no `Carry: <GROUP>` item. Every record stays
     pending, and the pass is counted in `Q/postmerge.sync-refusals`;
  3. after a clean sync, the CARRY DETECTOR. Every `Carry: <GROUP>` item of a
     merged body (carry_audit's parser, as roster_sync's carry_plan) must be in
     its destination's carries, or named by that sync's `REFUSED Carry:` lines;
     else `OWED carry #<pr> <GROUP> <text>`;
  4. each record moves to `done/`, or to `owed/` with the ledger event open;
     then unlock, re-list, and run again while a record not yet seen waits.
SIGTERM finishes the current step and leaves the rest in the spool. Every
drain run ends with the board lines beat_jobs.py's postmerge-drain row relays.
`postmerge-drain: BACKLOG <n> oldest <m>m` past BACKLOG_AGE_S names the last
sync refusal. The others are `postmerge-drain: OWED sync refused <n> passes in a row: <why>`
from REFUSED_PASSES_OWED on, and `postmerge-drain: OWED #<pr> <sha8> <why>` per
`owed/` record whose ledger event is open.

An owed step is opened in the ledger as the event `postmerge-owed`
(`ledger.py open postmerge-owed <pr> <merge-sha40> <why>`); `--retry` after a
fully clean run closes it (`ledger.py close postmerge-owed ... <how>`), the
only closer that kind has. Exit 0 when nothing is owed, else 1, after the
lines. `--dry-run` prints the exact comment and every command and runs none.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import shlex
import signal
import sys
import time
from pathlib import Path

SEAT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEAT))
import record_beat as rb  # noqa: E402
import roster_lib  # noqa: E402  the carry-mark grammar

QUEUE = "roster-drain.queue"
#: A body's carry disposition line: bullet optional, the key the first comma-separated
#: field inside the parentheses. "Carry N: not built here" does not match.
DISPOSED = re.compile(r"^[ \t]*(?:[-*][ \t]+)?Carry (\d+): (built here|dismissed)\b(?: \(([^)\n]*)\))?", re.M)

ROOT = rb.ROOT
PY = [sys.executable, "-I"]
SPOOL, DRAIN_LOCK, SYNC_REFUSALS = "postmerge.spool", "postmerge.drain.lock", "postmerge.sync-refusals"
SPOOL_V = 1
LEASE_WAIT_S = 600  # one pass's wait for the roster writer lease, then every record stays pending
BACKLOG_AGE_S = 600  # a spool whose oldest record waited longer is a board line
REFUSED_PASSES_OWED = 3  # passes in a row with no sync that make the board line OWED
REFUSED_CARRY = re.compile(r"^roster_sync: REFUSED Carry: (\S+) from #(\d+):", re.M)


def steps(pr: int, repo: str, state_dir: Path, sha: str, group: str) -> "list[tuple[str, list, bool]]":
    """(name, argv, mutating): the commands after the comment, in order."""
    seat = str(SEAT)
    return [
        ("stage", [*PY, f"{seat}/roster_sync.py", "--repo", repo, "--apply"], True),
        ("main", [*PY, f"{seat}/merge_train.py", "classify", sha, "--repo", repo, "--main"], False),
    ]


def refusal_detail(o: str) -> str:
    """The step's last line, led by the lint ERROR lines a refusal printed: the
    TOTAL line alone never named what the gate refused (P435)."""
    lines = [ln.strip() for ln in o.strip().splitlines()]
    if not lines:
        return "no output"
    errs = [ln for ln in lines if ln.startswith("ERROR")][:3]
    return " | ".join(errs + [lines[-1]])[:300]


def derive_marks(body: str, roster: "dict | None", group: str, sha: str) -> "tuple[list[str], list[str]]":
    """(mark-carry op lines, owed reasons) for the body's DISPOSED lines,
    each keyed on its quoted text and checked to hit exactly one carry."""
    lines = list(DISPOSED.finditer(body or ""))
    g = next((x for x in (roster or {}).get("groups", []) if x.get("group") == group), None)
    if lines and g is None:
        return [], [f"{len(lines)} carry disposition line(s) and no roster group {group}"]
    ops, owed = [], []
    for m in lines:
        n, kind, inner = m.groups()
        key, _, why = (inner or "").partition(",")
        key, why = key.strip(), why.strip()
        hits = [c for c in g.get("carry", []) if key and key in c]
        if not key or len(hits) != 1:
            owed.append(f"Carry {n}: {kind} key {key!r} hits {len(hits)} carries of {group}, not one")
            continue
        if roster_lib.carry_mark(hits[0]):
            continue  # marked already: a second mark is refused, so none is queued
        if kind == "dismissed" and (not why or "]" in why):
            owed.append(f"Carry {n}: dismissed names no reason a mark can hold: {why!r}")
            continue
        mark = f"implemented {sha}" if kind == "built here" else f"dismissed {shlex.quote(why)}"
        ops.append(f"mark-carry {group} --match {shlex.quote(key)} {mark}")
    return ops, owed


def enqueue(state_dir: Path, ops: "list[str]", sha: str, check) -> "tuple[list[str], list[str]]":
    """(appended lines, refusals): each op through roster_queue's validated
    enqueue, keyed per merge and op (`postmerge_key`). So an op already queued
    for this merge -- keyed, or the legacy `# postmerge <sha>` form -- appends
    nothing, and an op the editor refuses at the roster tip is refused now
    with its reason. Raises OSError when the queue cannot be written."""
    import roster_queue
    new, refused = [], []
    for op in ops:
        rc, msg = roster_queue.enqueue(state_dir, op, "postmerge", check,
                                       key=roster_queue.postmerge_key(sha, op))
        if rc:
            refused.append(f"{op}: {msg}")
        elif msg.startswith("QUEUED "):
            new.append(msg.split(" ", 2)[2])
    return new, refused


def roster_check(checkout="."):
    """The editor's refusal at the roster tip (roster_queue.editor_check),
    built once per run; a tip that cannot be read refuses every op."""
    import roster_queue
    try:
        return roster_queue.editor_check(argparse.Namespace(editor=None, edit_checkout=checkout, branch=None))
    except Exception as e:  # noqa: BLE001 - said in each refusal, never a silent pass
        return lambda argv, why=f"the roster tip is unreadable: {e}"[:300]: why


def _gh_check_runs(run, path: str) -> "tuple[list[dict] | None, str]":
    """All check_runs pages from `gh api --paginate <path>`, or (None, why)."""
    code, o = run(["gh", "api", "--paginate", path])
    if code != 0:
        return None, (o.strip().splitlines() or [f"rc={code}"])[-1][:160]
    dec, s, i, runs = json.JSONDecoder(), o.strip(), 0, []
    while i < len(s):
        try:
            obj, j = dec.raw_decode(s, i)
        except ValueError:
            return None, "bad JSON"
        if not isinstance(obj, dict) or not isinstance(obj.get("check_runs"), list):
            return None, "unexpected check-runs shape"
        runs.extend(obj["check_runs"])
        i = j
        while i < len(s) and s[i].isspace():
            i += 1
    return runs, ""


def nonreq_reds(pr: int, repo: str, sha: str, body: str, state_dir: Path, run=rb.sh, out=print,
                head_sha: "str | None" = None) -> "list[tuple[str, str]]":
    """Mark every non-required red on #<pr>'s head INHERITED, OWNED or OWED (P809).
    Never greens by skipping: unreadable head, ruleset, parent or check runs owe."""
    import gh_read
    import head_ready as hr
    import merge_train as mt
    if head_sha is None:
        code, o = run(["gh", "pr", "view", str(pr), "--repo", repo, "--json", "headRefOid"])
        try:
            d = json.loads(o) if code == 0 else None
        except ValueError:
            d = None
        h = d.get("headRefOid") if isinstance(d, dict) else None
        if not isinstance(h, str) or not rb.SHA.match(h):
            out(f"nonreq UNREADABLE headRefOid for #{pr}")
            return [("nonreq", f"unreadable headRefOid for #{pr}")]
        head_sha = h
    ok, params = gh_read.ruleset_checks(run, repo, mt.RULESET, cache=state_dir / "etag")
    req_names = sorted(gh_read.required_contexts(params)) if ok else []
    req = set(mt.judged(mt.gating_names(req_names))) if req_names else set()
    if not ok or not req:
        out(f"nonreq UNREADABLE ruleset {mt.RULESET}")
        return [("nonreq", f"unreadable ruleset {mt.RULESET}")]
    head_runs, why = _gh_check_runs(run, f"repos/{repo}/commits/{head_sha}/check-runs?per_page=100")
    if head_runs is None:
        out(f"nonreq UNREADABLE head check-runs {head_sha[:12]}: {why}")
        return [("nonreq", f"unreadable head check-runs {head_sha[:12]}: {why}")]
    last = mt.latest_runs(head_runs)
    for name in sorted(n for n, c in last.items() if mt.run_state(c) == "pending" and n not in req):
        out(f"nonreq PENDING {name}")
    reds = sorted(n for n, c in last.items() if mt.run_state(c) == "red" and n not in req)
    if not reds:
        return []
    code, po = run(["git", "rev-parse", "--verify", "--quiet", f"{sha}^1^{{commit}}"])
    parent = po.strip() if code == 0 else ""
    main_map, parent_why = None, f"parent of {sha[:12]} unreadable"
    if rb.SHA.match(parent):
        p_runs, p_why = _gh_check_runs(run, f"repos/{repo}/commits/{parent}/check-runs?per_page=100")
        if p_runs is not None:
            done = mt.latest_runs([c for c in p_runs if c.get("status") == "completed"])
            main_map = {n: "cancelled" if c.get("conclusion") == "cancelled" else mt.run_state(c)
                        for n, c in done.items()}
        else:
            parent_why = f"parent check-runs {parent[:12]}: {p_why}"
    owed: "list[tuple[str, str]]" = []
    named = hr.named_in(body or "", reds)
    for name in reds:
        concl = last[name].get("conclusion") or ""
        cls = hr.class_red(name, concl, main_map, mt.PR_ONLY)
        if cls == hr.INHERITED:
            out(f"nonreq INHERITED {name} (red at parent {parent[:12]})")
        elif name in named:
            out(f"nonreq OWNED {name} (named in ## Red checks)")
        else:
            if cls == hr.UNREAD:
                detail = (f"head concluded {concl}" if concl in hr.UNREAD_HEAD
                          else parent_why if main_map is None
                          else f"absent or cancelled at parent {parent[:12]}")
                reason = f"unread ({detail})"
            else:
                reason = "introduced, unanswered in ## Red checks"
            out(f"nonreq OWED {name} ({reason})")
            owed.append(("nonreq", f"{name}: {reason}"))
    return owed


def batch_issues_owed(pr: int, repo: str, body: str, roster: "dict | None",
                      run=rb.sh, out=print) -> "list[tuple[str, str]]":
    """Verify every constituent group's declared issues closed on GitHub after a
    Track B / joined-batch merge (`## What it holds`). Unclosed or unreadable
    issues emit `OWED batch-issues` (fail-closed)."""
    import roster_sync as rs
    gids = rs.resolve_batch_groups(roster or {"groups": []}, body or "")
    if not gids:
        return []
    groups = roster_lib.groups_of(roster or {"groups": []})
    declared: "list[tuple[int, str]]" = []
    seen_nums: "set[int]" = set()
    for gid in gids:
        g = groups.get(gid) or {}
        for raw_n in (g.get("fixes") or g.get("issues") or []):
            if isinstance(raw_n, bool):
                continue
            if isinstance(raw_n, int):
                num = raw_n
            elif isinstance(raw_n, str) and raw_n.isdigit():
                num = int(raw_n)
            else:
                continue
            if num not in seen_nums:
                seen_nums.add(num)
                declared.append((num, gid))
    if not declared:
        return []
    owed: "list[tuple[str, str]]" = []
    for num, gid in declared:
        code, o = run(["gh", "issue", "view", str(num), "--repo", repo, "--json", "state"])
        try:
            d = json.loads(o) if code == 0 else None
        except ValueError:
            d = None
        state = d.get("state") if isinstance(d, dict) else None
        if not isinstance(state, str) or not state:
            why = f"#{num} ({gid}) unreadable state"
            out(f"batch-issues OWED {why}")
            owed.append(("batch-issues", why))
        elif state.upper() != "CLOSED":
            why = f"#{num} ({gid}) still {state.lower()} after batch #{pr}"
            out(f"batch-issues OWED {why}")
            owed.append(("batch-issues", why))
    if not owed:
        out(f"batch-issues ok: {len(declared)} constituent issue(s) closed")
    return owed


def close_group(gids: "list[str]", repo: str, roster: "dict | None", run=rb.sh,
                out=print, dry: bool = False, why=None) -> int:
    """Close the issues of each group that READS done (`roster_lib.done_why`,
    asked here whatever the roster's round or stage word says). An issue a group
    that does not read done also lists stays open. 0 when nothing was held or
    failed."""
    groups = roster_lib.groups_of(roster or {"groups": []})
    why = why or (lambda g: roster_lib.done_why(g, str(ROOT), groups=groups))
    listed = lambda g: {int(n) for n in (g.get("fixes") or g.get("issues") or [])
                        if not isinstance(n, bool) and str(n).isdigit()}
    rc = 0
    for gid in gids:
        g = groups.get(gid)
        stage = ((g or {}).get("resume") or {}).get("stage")
        held = ("no such group" if g is None else why(g)
                or (None if stage in roster_lib.DONE_STAGES else f"stage is {stage}"))
        if held:
            out(f"close-group HELD {gid}: {held}")
            rc = 1
            continue
        for num in sorted(listed(g)):
            other = sorted(n for n, o in groups.items() if n != gid and num in listed(o)
                           and roster_lib.is_open(o))
            if other:
                out(f"close-group kept #{num} open: {', '.join(other)} lists it and is open")
                continue
            code, o = run(["gh", "issue", "view", str(num), "--repo", repo, "--json", "state"])
            try:
                state = json.loads(o)["state"].upper() if code == 0 else ""
            except (ValueError, KeyError, TypeError, AttributeError):
                state = ""
            if not state:
                out(f"close-group OWED #{num} ({gid}): unreadable state")
                rc = 1
            elif state != "CLOSED" and dry:
                out(f"close-group would close #{num} ({gid})")
            elif state != "CLOSED":
                code, o = run(["gh", "issue", "close", str(num), "--repo", repo, "--reason", "completed"])
                out(f"close-group closed #{num} ({gid})" if code == 0
                    else f"close-group OWED #{num} ({gid}): {o.strip()[-160:]}")
                rc = rc or int(code != 0)
    return rc


def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = False,
              run=rb.sh, out=print, roster=None, check=None, sync: bool = True, kept=None) -> int:
    """The steps for one merge. `sync=False` is the drain's: the roster sync is
    left to its one pass, and `kept` receives sha, group, body and owed."""
    owed: "list[tuple[str, str]]" = []
    kept = {} if kept is None else kept
    kept["owed"] = owed
    try:
        f = rb.facts(pr, repo, run)
    except rb.Owed as e:
        out(f"OWED record: {e}")
        owed.append(("record", str(e)))
        return 1  # no full sha: nothing below can name its subject
    sha = f["sha"]
    roster_now = roster if roster is not None else rb.load_roster(run)
    group = rb.resolve_group(roster_now, f["branch"], pr)
    kept.update(sha=sha, group=group, body=f.get("body", ""))
    try:
        rb.record(pr, repo, state_dir, f, group, dry, run, out)
    except rb.Owed as e:
        owed.append(("record", str(e)))
    marks, unkeyed = derive_marks(f.get("body", ""), roster_now, group, sha) if group != rb.NO_GROUP else ([], [])
    owed += [("mark", why) for why in unkeyed]
    for name, argv, mutating in steps(pr, repo, state_dir, sha, group):
        if dry:
            out(f"DRY-RUN {name}: " + " ".join(argv))
            continue
        code, o = (0, "the drain's one sync") if name == "stage" and not sync else run(argv)  # mut:defer-sync
        last = refusal_detail(o)
        if name == "main":
            out(f"main {last}")
            if code == 3:  # WAIT: the push's own checks are still running
                continue
        if name == "stage":
            queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])
            if not queued:
                continue  # a clean sync and no mark: nothing to queue, nothing owed
            try:
                if group == rb.NO_GROUP:
                    raise OSError("no group to queue")
                new, refused = enqueue(state_dir, queued, sha, check or roster_check())
            except OSError as e:
                if code == 0:
                    owed.append(("mark", f"queue: {e}"))
                    continue
                owed.append((name, f"rc {code}: {last}"))
                out(f"set-stage owed {group} {sha}" if group != rb.NO_GROUP else f"set-stage owed no-group {sha}")
                continue
            if code != 0:
                out(f"stage refused rc {code}: {last}")
            for line in new:
                out(f"{'stage' if line.startswith('set-stage ') else 'mark'} QUEUED {line}")
            owed += [("stage" if why.startswith("set-stage ") else "mark", f"queue refused {why}"[:300])
                     for why in refused]
            continue
        if code != 0:
            owed.append((name, f"rc {code}: {last}"))
    if dry:
        for op in marks:
            out(f"DRY-RUN queue: {op}  # postmerge {sha}")
        out(f"DRY-RUN nonreq: classify non-required reds for #{pr} against parent {sha}^1")
        import roster_sync as rs
        if rs.resolve_batch_groups(roster_now or {"groups": []}, f.get("body", "")):
            out(f"DRY-RUN batch-issues: verify constituent issue closures for #{pr}")
    else:
        owed += nonreq_reds(pr, repo, sha, f.get("body", ""), state_dir, run, out)  # mut:nonreq-call
        owed += batch_issues_owed(pr, repo, f.get("body", ""), roster_now, run, out)  # mut:batch-issues-call
    for name, why in owed:
        out(f"OWED {name}: {why}")
    ledger = [*PY, f"{SEAT}/ledger.py"]
    if owed and not dry:
        run([*ledger, "open", "postmerge-owed", str(pr), sha, "; ".join(f"{n}: {w}" for n, w in owed)[:300]])
    elif not owed and retry and not dry:
        run([*ledger, "close", "postmerge-owed", str(pr), sha, "a clean postmerge rerun"])
    if not owed:
        out(f"postmerge #{pr} {sha}: nothing owed")
    return 1 if owed else 0


# ------------------------------------------------------------------ deferred

def queue_state(value=None) -> Path:
    """Q: the value given, else `$HPO_STATE_DIR`, else ~/.local/state/hpo."""
    return Path(value or os.environ.get("HPO_STATE_DIR") or Path.home() / ".local/state/hpo")


def utc(t: "float | None" = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if t is None else t))


def spool(q: Path, pr: int, repo: str, now_ns: "int | None" = None) -> "Path | None":
    """Write one record for <pr>, O_EXCL; None when one is already pending."""
    d = q / SPOOL
    d.mkdir(parents=True, exist_ok=True)
    if any(d.glob(f"*-{pr}.json")):
        return None
    path = d / f"{now_ns or time.time_ns()}-{pr}.json"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump({"v": SPOOL_V, "pr": pr, "repo": repo, "spooled_at": utc()}, fh)
    return path


def pending(q: Path) -> "list[Path]":
    """The spool's records, oldest first (the name leads with the spool time in ns)."""
    def key(p: Path):
        head = p.name.split("-", 1)[0]
        return (int(head) if head.isdigit() else 0, p.name)
    return sorted((p for p in (q / SPOOL).glob("*.json") if p.is_file()), key=key)


def read_record(path: Path) -> "tuple[dict | None, str]":
    """(record, "") or (None, why): unreadable, or a version this drain does not know."""
    try:
        d = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return None, f"unreadable ({e.__class__.__name__})"
    if not isinstance(d, dict) or d.get("v") != SPOOL_V or not isinstance(d.get("pr"), int):  # mut:version
        return None, f"record version {d.get('v') if isinstance(d, dict) else None!r} unknown"
    return d, ""


def rewrite(path: Path, d: dict) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump(d, fh)
    os.replace(tmp, path)


def carry_owed(body: str, roster: "dict | None", pr: int, refused: "set[tuple[int, str]]") -> "list[tuple[str, str]]":
    """(GROUP, text) of each `Carry: <GROUP>` item of <body> that its destination
    does not hold and the sync's REFUSED lines do not name: roster_sync's own
    parser, normalisation and same-finding rule (`carry_plan`, `already_carried`)."""
    import roster_sync as rs
    groups = roster_lib.groups_of(roster or {"groups": []})
    owed = []
    for row in rs.carry_audit.audit(body or "", [], rs.carry_audit.Dests(roster or {"groups": []}, set()))["rows"]:
        for dest in row["dests"]:
            if not rs.carry_audit.GROUP_TOK.match(dest) or (pr, dest) in refused:
                continue
            text = " ".join(rs.BULLET.sub("", row["text"], count=1).split())
            carries = (groups.get(dest) or {}).get("carry") or []
            if text in carries or rs.already_carried(carries, text, row["id"]) is not None:
                continue
            owed.append((dest, text))
    return owed


def fresh_roster(run=rb.sh) -> "dict | None":
    """The round's roster after a fetch of its branch: the sync just pushed it."""
    ref = roster_lib.round_ref(lambda argv: run(["git", *argv]))
    if ref:
        run(["git", "fetch", "-q", "origin", ref.split("/", 1)[1]])
    return rb.load_roster(run)


def refusals(q: Path) -> dict:
    try:
        d = json.loads((q / SYNC_REFUSALS).read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def no_sync(q: Path, why: str, out) -> str:
    """Count one pass with no clean sync; every record stays pending."""
    n = int(refusals(q).get("n") or 0) + 1
    rewrite(q / SYNC_REFUSALS, {"n": n, "why": why[:300], "at": utc()})
    out(f"sync not done ({n} pass(es) in a row): {why[:300]}; every record stays pending")
    return "pending"


def drain_pass(q: Path, recs: "list[Path]", run=rb.sh, out=print, lease=None, roster_load=None,
               check=None, stop=None) -> str:
    """One pass over <recs> (see DEFERRED): 'done', 'pending', 'stopped' or 'none'."""
    lease = lease or roster_lib.writer_lease
    roster_load = roster_load or fresh_roster
    stop = stop or [False]
    roster, chk = None, check
    stepped = []
    for path in recs:
        if stop[0]:
            return "stopped"
        d, why = read_record(path)
        if d is None:
            continue
        if "stepped" not in d:
            if roster is None:
                roster, chk = roster_load(run), chk or roster_check()
            kept: dict = {}
            lines: list = []
            postmerge(d["pr"], d.get("repo") or rb.DEFAULT_REPO, q, False, run=run, out=lines.append,
                      roster=roster, check=chk, sync=False, kept=kept)
            for ln in lines:
                out(f"#{d['pr']} {ln}")
            d["stepped"] = {k: kept.get(k) for k in ("sha", "group", "body")}
            d["stepped"]["owed"] = [list(o) for o in kept.get("owed", [])]
            rewrite(path, d)
        stepped.append((path, d))
    if not stepped:
        return "none"
    if stop[0]:
        return "stopped"
    fd = lease(q, LEASE_WAIT_S)
    if fd is None:
        return no_sync(q, f"the roster writer lease was not obtained in {LEASE_WAIT_S}s", out)
    try:
        said = []
        for repo in dict.fromkeys(d.get("repo") or rb.DEFAULT_REPO for _, d in stepped):  # mut:one-sync
            code, o = run([*PY, f"{SEAT}/roster_sync.py", "--repo", repo, "--apply"])
            said.append(o)
            if code != 0:
                return no_sync(q, f"roster_sync rc {code}: {refusal_detail(o)}", out)
    finally:
        os.close(fd)
    if (q / SYNC_REFUSALS).exists():
        (q / SYNC_REFUSALS).unlink()
    out("sync clean: one roster_sync for " + " ".join(f"#{d['pr']}" for _, d in stepped))
    refused = {(int(n), dest) for t in said for dest, n in REFUSED_CARRY.findall(t)}
    after = roster_load(run)
    for path, d in stepped:
        st, pr = d["stepped"], d["pr"]
        owed = [tuple(o) for o in st.get("owed") or []]
        for dest, text in carry_owed(st.get("body") or "", after, pr, refused):  # mut:detector
            out(f"OWED carry #{pr} {dest} {text[:200]}")
            owed.append(("carry", f"#{pr} {dest} {text[:120]}"))
        if owed and st.get("sha") and any(n == "carry" for n, _ in owed):
            run([*PY, f"{SEAT}/ledger.py", "open", "postmerge-owed", str(pr), st["sha"],
                 "; ".join(f"{n}: {w}" for n, w in owed)[:300]])
        d["stepped"]["owed"] = [list(o) for o in owed]
        rewrite(path, d)
        dest_dir = q / SPOOL / ("owed" if owed else "done")
        dest_dir.mkdir(exist_ok=True)
        path.rename(dest_dir / path.name)
        out(f"#{pr} {'OWED' if owed else 'done'} {path.name}")
    return "done"


def drain(q: Path, run=rb.sh, out=print, lease=None, roster_load=None, check=None, stop=None,
          hook=None, now=time.time) -> int:
    """Lock, pass, unlock, re-list: again while a record this run has not seen waits."""
    stop = stop or [False]
    (q / SPOOL).mkdir(parents=True, exist_ok=True)
    seen: set = set()
    while not stop[0]:
        fd = os.open(q / DRAIN_LOCK, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            out("drain: another drainer holds the lock; it re-lists before it exits")
            break
        try:
            recs = pending(q)
            if any(p.name not in seen for p in recs):
                seen |= {p.name for p in recs}
                drain_pass(q, recs, run, out, lease, roster_load, check, stop)
            if hook:
                hook()  # the self-test's seam: a record spooled after the listing, before the unlock
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
        if not any(p.name not in seen for p in pending(q)):  # mut:relist
            break
    for ln in board(q, now()):
        out(ln)
    return 0


def open_owed(q: Path) -> "set | None":
    """{(pr, sha)} of the open postmerge-owed events in Q's ledger; None when unreadable."""
    try:
        import ledger
        rows, _ = ledger.fold(ledger.events(q, str(q / "cloud-relay.log")))
    except Exception:  # noqa: BLE001 - an unreadable ledger reports every owed record
        return None
    return {(subj, sha) for kind, subj, sha, *_ in rows if kind == "postmerge-owed"}


def board(q: Path, now: float) -> "list[str]":
    """The postmerge-drain row's lines: BACKLOG, a refusal streak, owed records."""
    lines = []
    recs, ref = pending(q), refusals(q)
    for p in recs:
        d, why = read_record(p)
        if d is None:
            lines.append(f"postmerge-drain: UNREADABLE {p.name} {why}; left in place")
    if recs:
        head = recs[0].name.split("-", 1)[0]
        age = now - int(head) / 1e9 if head.isdigit() else float("inf")
        if age > BACKLOG_AGE_S:  # mut:backlog
            lines.append(f"postmerge-drain: BACKLOG {len(recs)} oldest {int(min(age, 1e9) // 60)}m"
                         + (f"; last sync: {ref.get('why')}" if ref else ""))
    if int(ref.get("n") or 0) >= REFUSED_PASSES_OWED:
        lines.append(f"postmerge-drain: OWED sync refused {ref['n']} passes in a row: {ref.get('why')}")
    owed_dir = q / SPOOL / "owed"
    live = open_owed(q) if owed_dir.is_dir() else set()
    for p in sorted(owed_dir.glob("*.json")) if owed_dir.is_dir() else ():
        try:
            d = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        st = d.get("stepped") or {}
        sha = st.get("sha") or ""
        pr = str(d.get("pr"))
        # sha known: its event; none and stepped: the merge was unreadable, so no event names
        # it and it is always reported; not stepped: a record the overlay drainer moved.
        if live is not None and not ((pr, sha) in live if sha else bool(st) or any(s == pr for s, _ in live)):
            continue
        why = "; ".join(f"{n}: {w}" for n, w in st.get("owed") or []) or "owed by the drain"
        lines.append(f"postmerge-drain: OWED #{pr} {sha[:8] or '-'} {why[:200]}")
    return lines


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv[:1] == ["drain"]:
        dp = argparse.ArgumentParser(prog="postmerge.py drain")
        dp.add_argument("--queue-state", "--state-dir", dest="q")
        q = queue_state(dp.parse_args(argv[1:]).q)
        os.environ["HPO_STATE_DIR"] = str(q)  # the ledger and every step read the one Q
        stop = [False]
        signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__(0, True))
        print(f"drain {utc()} pid={os.getpid()} Q={q}", flush=True)
        return drain(q, out=lambda ln: print(ln, flush=True), stop=stop)
    if argv[:1] == ["close-group"]:
        cp = argparse.ArgumentParser(prog="postmerge.py close-group")
        cp.add_argument("group", nargs="+")
        cp.add_argument("--repo", default=rb.DEFAULT_REPO)
        cp.add_argument("--dry-run", action="store_true")
        c = cp.parse_args(argv[1:])
        return close_group(c.group, c.repo, rb.load_roster(), dry=c.dry_run)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pr", nargs="?", type=int)
    ap.add_argument("--repo", default=rb.DEFAULT_REPO)
    ap.add_argument("--queue-state", "--state-dir", dest="state_dir", default=None)
    ap.add_argument("--defer", action="store_true", help="spool the merge for `drain`; exit 2 when it cannot")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--retry", action="store_true", help="a rerun of an owed merge: a clean run closes the event")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--no-mutants", action="store_true", help="the self-test without its mutant pass")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test(mutants=not a.no_mutants)
    if a.pr is None:
        ap.error("give the merged <PR>")
    q = queue_state(a.state_dir)
    if a.defer:
        try:
            path = spool(q, a.pr, a.repo)
        except OSError as e:
            print(f"postmerge #{a.pr} NOT SPOOLED: {e}")
            return 2
        print(f"postmerge #{a.pr} SPOOLED {path.name}" if path else f"postmerge #{a.pr} already spooled")
        return 0
    return postmerge(a.pr, a.repo, q, a.dry_run, a.retry)


#: (site, replacement, the case it must turn red), each run on a temp copy.
MUTANTS = {
    "null": ("", "", ""),  # no edit: the copy must pass whole, or a crash would read as every kill
    "queue_unvalidated": ("                new, refused = enqueue(state_dir, queued, sha, check or roster_check())",
                          "                new, refused = enqueue(state_dir, queued, sha, lambda argv: None)",
                          "a queued op the editor refuses at the roster tip is owed with its reason, never queued"),
    "no_idempotence_key": ("                                       key=roster_queue.postmerge_key(sha, op))",
                           "                                       key=None)",
                           "(ii) a second postmerge run for that merge queues nothing, the first line marked or not"),
    "marks_by_index": ('        hits = [c for c in g.get("carry", []) if key and key in c]',
                       '        hits = [c for c in g.get("carry", [])[int(n):int(n) + 1]]\n        key = hits[0][:20] if hits else key',
                       "(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text"),
    "two_hits_taken": ('        if not key or len(hits) != 1:', '        if not key or not hits:',
                       "a key hitting two carries, none, or no key is OWED and queues nothing; a marked carry is skipped"),
    "empty_queue_owed": ("            if not queued:\n                continue", "            if False:\n                continue",
                         "a clean sync with no roster group owes nothing, queues nothing and opens no ledger event"),
    "stage_not_queued": ('            queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])',
                         '            queued = marks',
                         "(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing"),
    "defer_syncs_per_record": ("if name == \"stage\" and not sync else run(argv)  # mut:defer-sync",
                               "if False else run(argv)  # mut:defer-sync",
                               "1 one sync: three records, exactly one roster_sync for the pass, none per record"),
    "defer_fallback_queued": ("        code, o = (0, \"the drain's one sync\") if",
                              "        code, o = (1, \"the drain's one sync\") if",
                              "1 lease: no lease in its wait -> no sync, no set-stage queued, every record pending"),
    "sync_per_record": ("        for repo in dict.fromkeys(d.get(\"repo\") or rb.DEFAULT_REPO for _, d in stepped):  # mut:one-sync",
                        "        for repo in [d.get(\"repo\") or rb.DEFAULT_REPO for _, d in stepped]:  # mut:one-sync",
                        "1 one sync: three records, exactly one roster_sync for the pass, none per record"),
    "no_relist": ("        if not any(p.name not in seen for p in pending(q)):  # mut:relist",
                  "        if True:  # mut:relist",
                  "1 re-list: a record spooled between the listing and the unlock is drained in the same run"),
    "no_detector": ("in carry_owed(st.get(\"body\") or \"\", after, pr, refused):  # mut:detector",
                    "in []:  # mut:detector",
                    "1 detector: a Carry: <GROUP> item its destination lacks after the sync is OWED carry, ledger opened"),
    "no_version_check": ("d.get(\"v\") != SPOOL_V or not isinstance(d.get(\"pr\"), int):  # mut:version",
                         "not isinstance(d.get(\"pr\"), int):  # mut:version",
                         "1 version: a v2 record is left in place and reported; the v1 beside it drains"),
    "backlog_inverted": ("        if age > BACKLOG_AGE_S:  # mut:backlog", "        if age <= BACKLOG_AGE_S:  # mut:backlog",
                         "1 board null control: a fresh spool prints no BACKLOG line"),
    "q_ignored": ("    return Path(value or os.environ.get(", "    return Path(os.environ.get(",
                  "Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)"),
    "nonreq_skipped": ("        owed += nonreq_reds(pr, repo, sha, f.get(\"body\", \"\"), state_dir, run, out)  # mut:nonreq-call",
                       "        pass  # mut:nonreq-call",
                       "nonreq OWED: introduced red unanswered in ## Red checks exits 1, marks OWED and opens ledger"),
    "nonreq_no_inherited": ("        if cls == hr.INHERITED:", "        if False:",
                            "nonreq INHERITED: red at both head and merge parent marks INHERITED and owes nothing"),
    "nonreq_no_owned": ("        elif name in named:", "        elif False:",
                        "nonreq OWNED: introduced red named in ## Red checks marks OWNED and owes nothing"),
    "nonreq_unread_skipped": ("        elif name in named:", "        elif name in named or cls == hr.UNREAD:",
                              "nonreq OWED (unread parent): absent at parent and unanswered marks OWED, never skipped green"),
    "nonreq_cancelled_inherited": ("        if cls == hr.INHERITED:", "        if cls == hr.INHERITED or concl in hr.UNREAD_HEAD:",
                                   "nonreq OWED (cancelled head): cancelled head is OWED even if parent was red"),
    "nonreq_ruleset_unreadable_clean": ("        return [(\"nonreq\", f\"unreadable ruleset {mt.RULESET}\")]",
                                        "        return []",
                                        "nonreq unreadable: failed ruleset read is OWED, never skipped green"),
    "nonreq_head_runs_unreadable_clean": ("        return [(\"nonreq\", f\"unreadable head check-runs {head_sha[:12]}: {why}\")]",
                                          "        return []",
                                          "nonreq unreadable: failed head check-runs read is OWED, never skipped green"),
    "nonreq_head_oid_unreadable_clean": ("            return [(\"nonreq\", f\"unreadable headRefOid for #{pr}\")]",
                                         "            return []",
                                         "nonreq unreadable: failed headRefOid read is OWED, never skipped green"),
    "batch_issues_skipped": ("        owed += batch_issues_owed(pr, repo, f.get(\"body\", \"\"), roster_now, run, out)  # mut:batch-issues-call",
                             "        pass  # mut:batch-issues-call",
                             "batch-issues OWED: unclosed constituent issue marks OWED and exits 1"),
}


def _close_group_self_test(check) -> None:
    def g(name, stage, fixes):
        return {"group": name, "fixes": fixes, "resume": {"stage": stage}}

    ros = {"groups": [g("R13-A", "done", [1, 2]), g("R13-B", "in-progress", [2]),
                      g("R13-C", "done", [3]), g("R13-D", "carries-open", [4])]}

    def go(gids, dry=False, states=None):
        log, lines = [], []

        def run(argv):
            log.append(argv)
            return (0, json.dumps({"state": (states or {}).get(argv[3], "OPEN")})) if argv[2] == "view" else (0, "")

        rc = close_group(gids, "o/r", ros, run, lines.append, dry,
                         lambda grp: "no carry names a commit" if grp["group"] == "R13-C" else None)
        return rc, lines, [a[3] for a in log if a[2] == "close"]

    rc, lines, closed = go(["R13-A"])
    check("close-group closes a done group's issues, keeping one an open group lists",
          rc == 0 and closed == ["1"], (rc, lines))
    rc, lines, closed = go(["R13-C", "R13-D", "R13-X"])
    check("close-group holds a group not proven done, one not at done, and an unknown one",
          rc == 1 and closed == [] and len(lines) == 3, lines)
    check("close-group --dry-run and an already closed issue close nothing",
          go(["R13-A"], dry=True)[2] == [] and go(["R13-A"], states={"1": "CLOSED"})[2] == [])


def self_test(mutants: bool = True) -> int:
    import json
    import subprocess
    import tempfile
    fails, n = [], [0]

    def check(name, ok, got=""):
        n[0] += 1
        if not ok:
            fails.append(f"{name} (got: {got})")
            print("FAIL", fails[-1], flush=True)

    full = "c" * 40
    roster = {"groups": [{"group": "R10-X", "resume": {"branch": "fix/r10-x"}}]}
    det = refusal_detail("x\n  ERROR   [G-1] cite: a.py:9 moved\nTOTAL: 1 error(s)\n")
    check("refusal_detail leads with the lint ERROR line", "G-1" in det and det.endswith("TOTAL: 1 error(s)"), det)
    check("refusal_detail of plain output is its last line (null control)",
          refusal_detail("a\nb\n") == "b" and refusal_detail("") == "no output")

    def fake(rc=None, said=None, head_runs=None, parent_runs=None, ruleset_ok=True, head_oid=None, parent_oid=None,
             issue_states=None):
        rc, said = rc or {}, said or {}
        head_oid = full if head_oid is None else head_oid
        parent_oid = full if parent_oid is None else parent_oid
        log = []

        def run(argv, stdin=None, cwd=None):
            log.append(list(argv))
            j = " ".join(map(str, argv))
            if argv[:3] == ["gh", "issue", "view"]:
                num = int(argv[3])
                if rc.get(f"issue:{num}") or rc.get("issue"):
                    return rc.get(f"issue:{num}", rc.get("issue", 1)), "boom"
                st_val = (issue_states or {}).get(num, "CLOSED")
                return 0, json.dumps({"state": st_val})
            if argv[:3] == ["gh", "pr", "view"]:
                if "headRefOid" in j:
                    if rc.get("headRefOid"):
                        return rc["headRefOid"], said.get("headRefOid", "boom")
                    return 0, json.dumps({"headRefOid": head_oid})
                return 0, json.dumps({"state": "MERGED", "mergeCommit": {"oid": full},
                                      "headRefName": "fix/r10-x",
                                      "closingIssuesReferences": [{"number": 5}]})
            if argv[:3] == ["gh", "api", "-i"]:
                if not ruleset_ok:
                    return 1, "HTTP/1.1 500 Internal Server Error\r\n\r\nboom"
                if argv[-1].endswith("/rulesets"):
                    return 0, "HTTP/1.1 200 OK\r\n\r\n" + json.dumps([{"id": 1, "name": "main-protect-checks"}])
                if argv[-1].endswith("/rulesets/1"):
                    return 0, "HTTP/1.1 200 OK\r\n\r\n" + json.dumps({"rules": [
                        {"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "gate"}]}}]})
            if argv[:3] == ["gh", "api", "--paginate"] and "check-runs" in argv[-1]:
                if head_oid and f"/commits/{head_oid}/" in argv[-1]:
                    if rc.get("head_runs"):
                        return rc["head_runs"], said.get("head_runs", "boom")
                    return 0, json.dumps({"check_runs": [] if head_runs is None else head_runs})
                if parent_oid and f"/commits/{parent_oid}/" in argv[-1]:
                    if rc.get("parent_runs"):
                        return rc["parent_runs"], said.get("parent_runs", "boom")
                    return 0, json.dumps({"check_runs": [] if parent_runs is None else parent_runs})
                return 1, "unexpected check-runs sha"
            if "rev-parse" in j:
                if "^1" in j:
                    if rc.get("parent"):
                        return rc["parent"], ""
                    return 0, parent_oid + "\n"
                return 0, full + "\n"
            for key in ("gh_comment.py", "roster_sync.py", "classify", "ledger.py"):
                if key in j:
                    return rc.get(key, 0), said.get(key, f"{key} said" + (" REFUSED" if rc.get(key) else ""))
            return 0, ""
        return run, log

    def go(rc=None, dry=False, retry=False, said=None, state=None, body="", ros=None, chk=lambda argv: None, **fkw):
        run, log = fake(rc, said, **fkw)
        lines = []
        real = rb.facts
        rb.facts = lambda *a, **k: {**real(*a, **k), "body": body}  # the fake's gh answer carries no body
        try:
            with tempfile.TemporaryDirectory() as td:
                code = postmerge(7, rb.DEFAULT_REPO, Path(state or td), dry, retry, run, lines.append,
                                 roster if ros is None else ros, chk)
        finally:
            rb.facts = real
        return code, lines, [" ".join(map(str, a)) for a in log]

    code, lines, log = go()
    check("a clean run owes nothing, exits 0 and says so", code == 0 and lines[-1].endswith("nothing owed"), lines)
    check("a clean run runs the comment, the sync and the main read, once each",
          [sum(k in c for c in log) for k in ("gh_comment.py post", "roster_sync.py",
                                              "merge_train.py classify")] == [1, 1, 1], log)
    check("postmerge runs no state_docs.py (the plan-beat owns the state docs)",
          not any("state_docs.py" in c for c in log), log)
    code, lines, log = go(dry=True)
    check("the dry run prints the exact comment and every command, runs none, exits 0",
          code == 0 and lines[0] == f"DRY-RUN comment: Merged #7 {full} (R10-X). Closed issues: #5. Leaves #{rb.RECORD_ISSUE} open."
          and [l.split(":")[0] for l in lines[1:4]] == ["DRY-RUN command", "DRY-RUN stage", "DRY-RUN main"]
          and not any(k in c for c in log for k in ("gh_comment", "roster_sync", "classify", "ledger")),
          lines)
    for key, step in (("gh_comment.py", "record"), ("classify", "main")):
        code, lines, log = go({key: 1})
        owed = [l for l in lines if l.startswith("OWED ")]
        check(f"a refused {step} step prints OWED {step}, exits non-zero, after the other steps ran",
              code == 1 and len(owed) == 1 and owed[0].startswith(f"OWED {step}:")
              and sum("roster_sync.py" in c or "gh_comment" in c for c in log) >= 2, lines)
        check(f"... and opens postmerge-owed for the pull request and the full merge sha ({step})",
              any(f"ledger.py open postmerge-owed 7 {full} " in c for c in log), log)
    import roster_queue as rq
    stage_op = f"set-stage R10-X done --at-sha {full}"
    stage_key = rq.postmerge_key(full, stage_op)
    with tempfile.TemporaryDirectory() as st:
        q = Path(st) / QUEUE
        code, lines, _ = go({"roster_sync.py": 1}, state=st)
        first = q.read_text() if q.exists() else ""
        check("(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing",
              code == 0 and first.count("\n") == 1 and first.endswith("\n")
              and first.startswith(f"{stage_op}  # key={stage_key} class=gating by=postmerge at=")
              and f"stage QUEUED {first.strip()}" in lines
              and not any(l.startswith("OWED") for l in lines), (first, lines))
        check("... and that line parses as the set-stage op it names, replay-safe",
              rq.parse_line(first) == ("set-stage", "R10-X", "done", ["--at-sha", full])
              and rq.replay_unsafe("set-stage", ["--at-sha", full]) is None, rq.parse_line(first))
        code, lines, _ = go({"roster_sync.py": 1}, state=st)
        unmarked = q.read_text() == first and not any("QUEUED" in l for l in lines)
        q.write_text(f"#done {stage_op}  # postmerge {full}\n" + "set-stage R10-Y done\n")
        code, lines, _ = go({"roster_sync.py": 1}, state=st)
        check("(ii) a second postmerge run for that merge queues nothing, the first line marked or not",
              unmarked and q.read_text() == f"#done {stage_op}  # postmerge {full}\nset-stage R10-Y done\n"
              and not any("QUEUED" in l for l in lines), lines)
    with tempfile.TemporaryDirectory() as st:
        code, lines, _ = go({"roster_sync.py": 1}, state=st, chk=lambda argv: "no roster group 'R10-X'")
        check("a queued op the editor refuses at the roster tip is owed with its reason, never queued",
              code == 1 and not (Path(st) / QUEUE).exists()
              and any(l.startswith("OWED stage: queue refused set-stage R10-X") and "no roster group" in l
                      for l in lines), lines)
    with tempfile.TemporaryDirectory() as st:
        code, lines, _ = go(state=st)
        check("(iii) null control: a sync that landed queues nothing and creates no queue",
              code == 0 and not (Path(st) / QUEUE).exists() and not any("QUEUED" in l for l in lines), lines)
    with tempfile.TemporaryDirectory() as st:
        (Path(st) / QUEUE).mkdir()  # a queue that cannot be written
        code, lines, log = go({"roster_sync.py": 1}, state=st)
        check("a refused stage whose queue cannot be written is owed: set-stage owed <GROUP> <merge sha>",
              code == 1 and f"set-stage owed R10-X {full}" in lines
              and any(l.startswith("OWED stage: rc 1:") for l in lines)
              and any(f"ledger.py open postmerge-owed 7 {full} " in c for c in log), lines)
    with tempfile.TemporaryDirectory() as st:
        code, lines, _ = go({"roster_sync.py": 1}, state=st, ros={"groups": []})
        check("a refused stage with no roster group queues nothing and is owed as no-group",
              code == 1 and f"set-stage owed no-group {full}" in lines and not (Path(st) / QUEUE).exists(), lines)
    with tempfile.TemporaryDirectory() as st:
        code, lines, log = go(state=st, ros={"groups": []}, body="- x. Carry 1: built here")
        check("a clean sync with no roster group owes nothing, queues nothing and opens no ledger event",
              code == 0 and lines[-1].endswith("nothing owed") and not any(l.startswith("OWED") for l in lines)
              and not (Path(st) / QUEUE).exists() and not any("ledger.py open" in c for c in log), lines)
    gate = ("roster_edit: LINT GATE REFUSED the push\n  ERROR   [G-1] cite: a.py:9 moved\n\n"
            "TOTAL: 1 error(s) across 1 file(s)\nthe commit is local at 0123 in /w; nothing pushed\n")
    code, lines, _ = go({"roster_sync.py": 3}, said={"roster_sync.py": gate})
    check("a stage refused by the lint gate prints its ERROR line, not only the last line (P435)",
          any(l.startswith("stage refused rc 3: ") and "[G-1] cite: a.py:9" in l for l in lines), lines)
    # (v) replay of #3447 (merge ceb3070ccb, group R10-OUTSIDE-DIAG-REDACT-LOCATION), whose stage was routed by hand
    merged = "ceb3070ccb49fe6dfc9d403458e8a3cc03c5595e"
    with tempfile.TemporaryDirectory() as st:
        old_umask = os.umask(0o022)
        try:
            enqueue(Path(st), [f"set-stage R10-OUTSIDE-DIAG-REDACT-LOCATION done --at-sha {merged}"], merged,
                    lambda argv: None)
        finally:
            os.umask(old_umask)
        got = (Path(st) / QUEUE).read_text()
        mode = (Path(st) / QUEUE).stat().st_mode & 0o777
    check("the queue enqueue creates is owner-only under umask 022", mode == 0o600, oct(mode))
    parsed = rq.parse_line(got)
    check("(v) #3447's derived stage op passes roster_queue.parse_line and replay_unsafe",
          parsed == ("set-stage", "R10-OUTSIDE-DIAG-REDACT-LOCATION", "done", ["--at-sha", merged])
          and rq.replay_unsafe(parsed[0], parsed[3]) is None, got)
    # marks: the #3470 replay (merge be86e36a56, R10-TRAIN-RESIDUE-P2; triage batch 236 queued its two marks by hand)
    m3470 = "be86e36a560fde88cc758cefcee322b9087a5deb"
    owed_key = "Carry 3: left for a later part; it stays on the roster."
    body3470 = ("Builds carries 17 and 18.\n\n" + "".join(f"- Carry {i}: left for a later part; it stays on the roster.\n"
                                                       for i in range(1, 17))
                + "- Carry 17: built here (TRAIN-POLICY-REASON-STALE-CONTEXT, `rollup_states`).\n"
                "- Carry 18: built here (TRAIN-UNDRAFT-EVERY-ROUTE, `record_drafts` and the `land` draft arm).\n")
    carries = [f"C{i} owed text" for i in range(16)] + [
        "TRAIN-POLICY-REASON-STALE-CONTEXT (triage: x#P608), in merge_train.py policy_refusal",
        "TRAIN-UNDRAFT-EVERY-ROUTE (triage: x#P609), in merge_train.py undraft()"] + [f"C{i} tail" for i in range(18, 23)]
    r3470 = {"groups": [{"group": "R10-TRAIN-RESIDUE-P2", "carry": carries}]}
    ops, why = derive_marks(body3470, r3470, "R10-TRAIN-RESIDUE-P2", m3470)
    want = [f"mark-carry R10-TRAIN-RESIDUE-P2 --match TRAIN-POLICY-REASON-STALE-CONTEXT implemented {m3470}",
            f"mark-carry R10-TRAIN-RESIDUE-P2 --match TRAIN-UNDRAFT-EVERY-ROUTE implemented {m3470}"]
    check("(i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text", ops == want and not why,
          (ops, why))
    check("... each passes roster_queue.parse_line and replay_unsafe as a --match op",
          all(rq.parse_line(o)[:2] == ("mark-carry", "R10-TRAIN-RESIDUE-P2")
              and rq.replay_unsafe("mark-carry", rq.parse_line(o)[3]) is None for o in ops), ops)
    check("(iii) null control: a body with no built or dismissed line yields no op and owes nothing",
          derive_marks("Carry 1: left for a later part.\n- Carry 2: not built here. Carry: R10-X\n" + owed_key,
                        r3470, "R10-TRAIN-RESIDUE-P2", m3470) == ([], []))
    two = {"groups": [{"group": "G", "carry": ["KEY-A one", "KEY-A two", "KEY-B [implemented: abc1234]", "plain"]}]}
    ops, why = derive_marks("- Carry 1: built here (KEY-A, x)\n- Carry 2: built here.\n- Carry 3: built here (NONE)\n"
                            "- Carry 4: built here (KEY-B)\n- Carry 5: dismissed (plain, superseded by #12)\n"
                            "- Carry 6: dismissed (plain)\n", two, "G", m3470)
    check("a key hitting two carries, none, or no key is OWED and queues nothing; a marked carry is skipped",
          ops == ["mark-carry G --match plain dismissed 'superseded by #12'"]
          and [w.split(":")[0] for w in why] == ["Carry 1", "Carry 2", "Carry 3", "Carry 6"], (ops, why))
    check("a dismissed op's reason survives roster_queue's grammar whole, its '#' inside quotes",
          rq.parse_line(ops[0] + f"  # postmerge {m3470}") == ("mark-carry", "G", "", ["--match", "plain", "dismissed",
                                                                                       "superseded by #12"]),
          rq.parse_line(ops[0]))
    with tempfile.TemporaryDirectory() as st:
        code, lines, _ = go({"roster_sync.py": 1}, state=st, body=body3470,
                            ros={"groups": [{**r3470["groups"][0], "group": "R10-X", "resume": {"branch": "fix/r10-x"}}]})
        got = (Path(st) / QUEUE).read_text().splitlines()
        check("the marks and the stage op queue one terminated line each, each keyed on the merge",
              [g.split()[0] for g in got] == ["mark-carry", "mark-carry", "set-stage"]
              and all(f"  # key=pm-{full[:12]}-" in g for g in got)
              and sum(l.startswith("mark QUEUED ") for l in lines) == 2, (got, lines))
    code, lines, _ = go(body="- Carry 1: built here (NOPE)\n")
    check("an unkeyed body line is owed as `OWED mark:` and the run exits non-zero",
          code == 1 and any(l.startswith("OWED mark: Carry 1:") for l in lines), lines)
    code, lines, log = go({"classify": 3})
    check("main WAIT (checks still running) is printed, not owed", code == 0 and
          any(l.startswith("main ") for l in lines) and not any(l.startswith("OWED") for l in lines), lines)
    code, lines, log = go(retry=True)
    check("--retry after a clean run closes the event, the only closer",
          any(f"ledger.py close postmerge-owed 7 {full} " in c for c in log), log)
    code, lines, log = go()
    check("without --retry a clean run closes nothing (null control)",
          not any("ledger.py" in c for c in log), log)
    # CARRY 3: a beat this tool runs is never also handed to an agent by the
    # contract owning the post-merge bookkeeping, or it runs twice. The beats are
    # read from `steps()` itself, so a step added there is checked here unedited.
    beats = {f"{rb.__name__}.py", "gh_comment.py"} | {
        Path(argv[2]).name + ("" if argv[3].startswith("-") else " " + argv[3])
        for _, argv, _ in steps(1, "o/r", Path("."), full, "R10-X")}
    check("the beats are read from steps(): a subcommand is kept, an option is not",
          {"roster_sync.py", "merge_train.py classify"} <= beats, sorted(beats))

    def handed(text: str) -> "list[str]":
        return sorted(b for b in beats if b in text)
    orch = (ROOT / "dev/governance/roles/orchestrator.md").read_text()
    sec = orch.split("\n## 11.")[1].split("\n## ")[0] if "\n## 11." in orch else ""
    owner = sec + (ROOT / "dev/governance/roles/standing-merge.md").read_text()
    check("orchestrator.md section 11 still holds the after-each-merge duty this pin reads",
          "After each merge" in sec, sec[:80])
    check("orchestrator.md section 11 and standing-merge.md hand an agent no beat this tool runs (CARRY 3)",
          handed(owner) == [], handed(owner))
    check("a contract handing an agent `roster_sync.py --apply` is caught (null control)",
          handed(owner + "\n- After each merge: run `roster_sync.py --apply`.") == ["roster_sync.py"])
    _drain_self_test(check, fake, full)
    _nonreq_self_test(check, go, full)
    _batch_issues_self_test(check, go, full)
    _close_group_self_test(check)
    if mutants:
        src = Path(__file__).read_text()
        code_part, sep, table = src.partition("\n#: (site, replacement")  # sites are counted in the code, not this table
        for name, (old, new, case) in MUTANTS.items():
            n[0] += 1
            if old and code_part.count(old) != 1:
                check(f"mutant {name}: its site appears once", False, code_part.count(old))
                continue
            with tempfile.TemporaryDirectory() as td:
                mp = Path(td) / "postmerge.py"
                mp.write_text(code_part.replace(old, new) + sep + table)
                r = subprocess.run([sys.executable, str(mp), "--self-test", "--no-mutants"],  # not -I: PYTHONPATH finds the seat modules
                                   capture_output=True, text=True, cwd=str(ROOT),
                                   env={**os.environ, "PYTHONPATH": str(SEAT)})
            killed = f"FAIL {case}" in r.stdout if case else ("0 failed" in r.stdout and "FAIL" not in r.stdout)
            print(f"  {'ok  ' if killed else 'FAIL'} mutant {name} " + (f"killed by: {case}" if case else "passes whole"), flush=True)
            if not killed:
                fails.append(f"mutant {name}")
    print(f"postmerge self-test: {n[0]} checks, {len(fails)} failed")
    return 1 if fails else 0


def _drain_self_test(check, fake, full) -> None:
    """R11-TRAIN-THROUGHPUT item 1: --defer, the drain pass and its board lines."""
    import tempfile
    import ledger
    ros = {"groups": [{"group": "R10-X", "resume": {"branch": "fix/r10-x"}, "carry": ["held one"]},
                      {"group": "R10-G2", "resume": {"branch": "fix/r10-g2", "stage": "in-progress"},
                       "carry": ["G2 already holds this finding text. Carry: R10-G2"]}]}
    bodies = {}
    real = rb.facts

    def facts(pr, repo, run):
        if pr == 99:
            raise rb.Owed("#99 could not be read (HTTP 502)")
        return {"sha": full, "branch": "fix/r10-x", "issues": [], "body": bodies.get(pr, "")}

    def drained(st, rc=None, said=None, lease=lambda q, w: os.open(os.devnull, os.O_RDONLY), hook=None,
                stop=None, now=None, roster=ros):
        run, log = fake(rc, said)
        lines: list = []
        rb.facts = facts
        try:
            code = drain(Path(st), run, lines.append, lease, lambda r: roster, lambda argv: None, stop, hook,
                         (lambda: now) if now else time.time)
        finally:
            rb.facts = real
        return code, lines, [" ".join(map(str, a)) for a in log]

    def spooled(st, *prs, ns=None):
        return [spool(Path(st), pr, rb.DEFAULT_REPO, (ns or time.time_ns()) + i) for i, pr in enumerate(prs)]

    def where(st):
        d = Path(st) / SPOOL
        return {k: sorted(int(x.name.split("-")[1][:-5]) for x in (d / k if k else d).glob("*.json"))
                for k in ("", "done", "owed")}

    old_env = os.environ.get("HPO_STATE_DIR")
    os.environ["HPO_STATE_DIR"] = "/x/beat-s"
    try:
        check("Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)",
              queue_state("/q") == Path("/q") and queue_state(None) == Path("/x/beat-s"))
    finally:
        if old_env is None:
            os.environ.pop("HPO_STATE_DIR", None)
        else:
            os.environ["HPO_STATE_DIR"] = old_env
    with tempfile.TemporaryDirectory() as st:
        said: list = []
        import contextlib
        import io
        for _ in range(2):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(["7", "--repo", "o/r", "--queue-state", st, "--defer"])
            said.append((rc, buf.getvalue().strip()))
        recs = pending(Path(st))
        d0, _ = read_record(recs[0]) if recs else (None, "")
        check("--defer spools one v1 record {v, pr, repo, spooled_at}; a second defer for the PR appends nothing",
              [r for r, _ in said] == [0, 0] and len(recs) == 1 and set(d0 or {}) == {"v", "pr", "repo", "spooled_at"}
              and said[0][1].startswith("postmerge #7 SPOOLED ") and said[1][1] == "postmerge #7 already spooled",
              (said, recs))
        code, lines, log = drained(st)
        check("1 one dir: a record the train path spooled under Q is drained by the drain the beat row runs",
              code == 0 and where(st) == {"": [], "done": [7], "owed": []}
              and sum("roster_sync.py" in c for c in log) == 1, (where(st), lines))
    with tempfile.TemporaryDirectory() as st:
        (Path(st) / "q").write_text("a file, not a directory")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["7", "--queue-state", str(Path(st) / "q"), "--defer"])
        check("a spool that cannot be written exits 2, the caller's cue for the synchronous form",
              rc == 2 and "NOT SPOOLED" in buf.getvalue(), buf.getvalue())
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 11, 12, 13)
        code, lines, log = drained(st)
        syncs = sum("roster_sync.py" in c for c in log)
        check("1 one sync: three records, exactly one roster_sync for the pass, none per record",
              syncs == 1 and where(st)["done"] == [11, 12, 13] and not (Path(st) / QUEUE).exists(), (syncs, lines))
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 11)
        code, lines, log = drained(st)
        check("1 one sync null control: one record, one roster_sync",
              sum("roster_sync.py" in c for c in log) == 1, log)
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 21)
        late = []
        code, lines, log = drained(st, hook=lambda: late or late.append(spooled(st, 22)))
        check("1 re-list: a record spooled between the listing and the unlock is drained in the same run",
              where(st)["done"] == [21, 22] and sum("roster_sync.py" in c for c in log) == 2, (where(st), lines))
    with tempfile.TemporaryDirectory() as st:
        code, lines, log = drained(st)
        check("1 re-list null control: an empty spool exits 0, runs nothing and writes no record",
              code == 0 and not log and where(st) == {"": [], "done": [], "owed": []} and lines == [], (lines, log))
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 31, 32)
        code, lines, log = drained(st, rc={"roster_sync.py": 1}, lease=lambda q, w: None)
        check("1 lease: no lease in its wait -> no sync, no set-stage queued, every record pending",
              not any("roster_sync.py" in c for c in log) and not (Path(st) / QUEUE).exists()
              and where(st)[""] == [31, 32] and refusals(Path(st)).get("n") == 1, (lines, log))
        code, lines, log = drained(st)
        steps = sum("gh_comment.py" in c for c in log)
        check("... the next pass with the lease free syncs at once, re-running no record step",
              where(st)["done"] == [31, 32] and sum("roster_sync.py" in c for c in log) == 1 and steps == 0
              and not (Path(st) / SYNC_REFUSALS).exists(), (lines, log))
    gate = "roster_edit: LINT GATE REFUSED the push\n  ERROR   [G-1] cite: a.py:9 moved\nTOTAL: 1 error(s)\n"
    with tempfile.TemporaryDirectory() as st:
        t0 = time.time_ns()
        spooled(st, 41, ns=t0)
        for i in range(REFUSED_PASSES_OWED):
            code, lines, log = drained(st, rc={"roster_sync.py": 3}, said={"roster_sync.py": gate},
                                       now=t0 / 1e9 + 60)
            if i == 0:
                first = list(lines)
        late = board(Path(st), t0 / 1e9 + BACKLOG_AGE_S + 120)
        check("sync refused: records stay pending, nothing is queued, one refusal is no OWED line",
              where(st)[""] == [41] and not (Path(st) / QUEUE).exists()
              and not any("OWED sync" in l for l in first) and not any("BACKLOG" in l for l in first), first)
        check(f"sync refused {REFUSED_PASSES_OWED} passes in a row: OWED; BACKLOG names the refusal's ERROR line",
              any(l.startswith(f"postmerge-drain: OWED sync refused {REFUSED_PASSES_OWED} passes") for l in late)
              and any(l.startswith("postmerge-drain: BACKLOG 1 oldest 12m") and "[G-1] cite" in l for l in late),
              late)
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 51)
        check("1 board null control: a fresh spool prints no BACKLOG line",
              board(Path(st), time.time()) == [], board(Path(st), time.time()))
    with tempfile.TemporaryDirectory() as st:
        bodies[61] = "## Forward-carry\n\n- the drain leaves a carry. Carry: R10-G2\n"
        bodies[62] = "## Forward-carry\n\n- G2 already holds this finding text. Carry: R10-G2\n"
        bodies[63] = "## Forward-carry\n\n- a carry the sync refused. Carry: R10-G2\n"
        spooled(st, 61, 62, 63)
        said = {"roster_sync.py": "roster_sync: REFUSED Carry: R10-G2 from #63: the destination is done\n"}
        code, lines, log = drained(st, said=said)
        check("1 detector: a Carry: <GROUP> item its destination lacks after the sync is OWED carry, ledger opened",
              where(st)["owed"] == [61] and any(l.startswith("OWED carry #61 R10-G2 ") for l in lines)
              and any("ledger.py open postmerge-owed 61 " in c and "carry: #61 R10-G2" in c for c in log), (lines, log))
        check("1 detector null control: a carry its destination holds, or one the sync's REFUSED line names, owes nothing",
              where(st)["done"] == [62, 63] and not any(l.startswith(("OWED carry #62", "OWED carry #63")) for l in lines),
              lines)
        home = Path(st)
        ledger.record(home, str(home / "cloud-relay.log"), "open", "postmerge-owed", "61", full, "carry")
        open_lines = board(home, time.time())
        ledger.record(home, str(home / "cloud-relay.log"), "close", "postmerge-owed", "61", full, "fixed")
        check("board: an owed record whose ledger event is open is OWED #<pr> <sha8>; closed, none",
              any(l.startswith(f"postmerge-drain: OWED #61 {full[:8]} carry: #61 R10-G2") for l in open_lines)
              and not any("OWED #61" in l for l in board(home, time.time())), open_lines)
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 99)
        code, lines, log = drained(st)
        got = board(Path(st), time.time())
        check("board: a merge the drain could not read is owed with no ledger event, and reported all the same",
              where(st)["owed"] == [99] and not any("ledger.py open" in c for c in log)
              and got == ["postmerge-drain: OWED #99 - record: #99 could not be read (HTTP 502)"], got)
    with tempfile.TemporaryDirectory() as st:
        (Path(st) / SPOOL).mkdir(parents=True)
        (Path(st) / SPOOL / "1-71.json").write_text(json.dumps({"v": 2, "pr": 71, "repo": "o/r"}))
        spooled(st, 72)
        code, lines, log = drained(st)
        check("1 version: a v2 record is left in place and reported; the v1 beside it drains",
              where(st) == {"": [71], "done": [72], "owed": []}
              and any(l.startswith("postmerge-drain: UNREADABLE 1-71.json record version 2") for l in lines), lines)
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 81, 82)
        stop = [False]
        run0, _ = fake()

        def stopping(argv, stdin=None, cwd=None):
            stop[0] = True  # SIGTERM lands during the first record's steps
            return run0(argv, stdin, cwd)
        rb.facts = facts
        try:
            drain(Path(st), stopping, [].append, lambda q, w: os.open(os.devnull, os.O_RDONLY), lambda r: ros,
                  lambda argv: None, stop)
        finally:
            rb.facts = real
        check("SIGTERM: the current step finishes, the rest stay in the spool, no sync runs",
              where(st)[""] == [81, 82] and "stepped" in json.loads(pending(Path(st))[0].read_text())
              and "stepped" not in json.loads(pending(Path(st))[1].read_text()), where(st))
    with tempfile.TemporaryDirectory() as st:
        spooled(st, 91)
        fd = os.open(Path(st) / DRAIN_LOCK, os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            code, lines, log = drained(st)
        finally:
            os.close(fd)
        check("a held drain lock: exit 0, nothing run, the record left for the holder's re-list",
              code == 0 and not log and where(st)[""] == [91] and lines[0].startswith("drain: another drainer"), lines)


def _nonreq_self_test(check, go, full) -> None:
    """P809 (P-R11-80-nonreq-red-owner): non-required red classification."""
    head = "e" * 40
    parent = "d" * 40
    cr = lambda name, concl="failure", status="completed": {
        "name": name, "status": status, "conclusion": concl, "started_at": "2026-12-01T00:00:00Z"}

    # Null control: green non-required check and required red (handled by ruleset) -> nothing owed, no parent read
    code, lines, log = go(head_runs=[cr("tests / replay", "success"), cr("gate", "failure")],
                          head_oid=head, parent_oid=parent)
    check("nonreq null: green non-required check owes nothing and skips parent check-runs read",
          code == 0 and not any(l.startswith("nonreq ") for l in lines)
          and not any(f"/commits/{parent}/check-runs" in c for c in log), (lines, log))

    # Pending non-required check: informational only, never claimed green
    code, lines, _ = go(head_runs=[cr("tests / replay", None, "in_progress")], head_oid=head, parent_oid=parent)
    check("nonreq: pending non-required check prints PENDING and owes nothing",
          code == 0 and "nonreq PENDING tests / replay" in lines and not any(l.startswith("OWED") for l in lines), lines)

    # OWED (introduced, #3602 shape): red at head, green at parent, absent from ## Red checks
    code, lines, log = go(head_runs=[cr("tests / replay", "failure")],
                          parent_runs=[cr("tests / replay", "success")],
                          head_oid=head, parent_oid=parent,
                          body="## Red checks\n\nnone\n\n## Figures\ntests / replay mentioned here\n")
    check("nonreq OWED: introduced red unanswered in ## Red checks exits 1, marks OWED and opens ledger",
          code == 1 and any(l.startswith("nonreq OWED tests / replay (introduced") for l in lines)
          and any(l.startswith("OWED nonreq: tests / replay:") for l in lines)
          and any(f"ledger.py open postmerge-owed 7 {full} " in c and "nonreq:" in c for c in log), (lines, log))

    # INHERITED: red at head and red at parent -> INHERITED, not owed
    code, lines, _ = go(head_runs=[cr("tests / replay", "failure")],
                        parent_runs=[cr("tests / replay", "failure")],
                        head_oid=head, parent_oid=parent, body="## Red checks\n\nnone\n")
    check("nonreq INHERITED: red at both head and merge parent marks INHERITED and owes nothing",
          code == 0 and f"nonreq INHERITED tests / replay (red at parent {parent[:12]})" in lines
          and not any(l.startswith("OWED") for l in lines), lines)

    # OWNED: red at head, green at parent, named in ## Red checks -> OWNED, not owed
    code, lines, _ = go(head_runs=[cr("tests / replay", "failure")],
                        parent_runs=[cr("tests / replay", "success")],
                        head_oid=head, parent_oid=parent,
                        body="## Red checks\n\n- tests / replay: tracked in #9999\n")
    check("nonreq OWNED: introduced red named in ## Red checks marks OWNED and owes nothing",
          code == 0 and "nonreq OWNED tests / replay (named in ## Red checks)" in lines
          and not any(l.startswith("OWED") for l in lines), lines)

    # OWED (unread at parent: absent from parent check runs, unanswered) -> never green by skipping
    code, lines, _ = go(head_runs=[cr("tests / replay", "failure")], parent_runs=[],
                        head_oid=head, parent_oid=parent, body="## Red checks\n\nnone\n")
    check("nonreq OWED (unread parent): absent at parent and unanswered marks OWED, never skipped green",
          code == 1 and any(l.startswith("nonreq OWED tests / replay (unread") for l in lines), lines)

    # OWED (head cancelled, unanswered) -> never green or inherited
    code, lines, _ = go(head_runs=[cr("tests / replay", "cancelled")],
                        parent_runs=[cr("tests / replay", "failure")],
                        head_oid=head, parent_oid=parent, body="## Red checks\n\nnone\n")
    check("nonreq OWED (cancelled head): cancelled head is OWED even if parent was red",
          code == 1 and any(l.startswith("nonreq OWED tests / replay (unread") and "cancelled" in l for l in lines),
          lines)

    # Unreadable arms: headRefOid, ruleset, head_runs, parent commit, parent_runs
    code, lines, _ = go(rc={"headRefOid": 1}, head_oid=head, parent_oid=parent)
    check("nonreq unreadable: failed headRefOid read is OWED, never skipped green",
          code == 1 and any(l.startswith("OWED nonreq: unreadable headRefOid") for l in lines), lines)
    code, lines, _ = go(ruleset_ok=False, head_oid=head, parent_oid=parent)
    check("nonreq unreadable: failed ruleset read is OWED, never skipped green",
          code == 1 and any(l.startswith("OWED nonreq: unreadable ruleset") for l in lines), lines)
    code, lines, _ = go(rc={"head_runs": 1}, head_oid=head, parent_oid=parent)
    check("nonreq unreadable: failed head check-runs read is OWED, never skipped green",
          code == 1 and any(l.startswith("OWED nonreq: unreadable head check-runs") for l in lines), lines)
    code, lines, _ = go(rc={"parent": 1}, head_runs=[cr("tests / replay", "failure")],
                        head_oid=head, parent_oid=parent, body="## Red checks\n\nnone\n")
    check("nonreq unreadable: unresolvable merge parent is OWED, never skipped green",
          code == 1 and any(l.startswith("nonreq OWED tests / replay (unread") for l in lines), lines)
    code, lines, _ = go(rc={"parent_runs": 1}, head_runs=[cr("tests / replay", "failure")],
                        head_oid=head, parent_oid=parent, body="## Red checks\n\nnone\n")
    check("nonreq unreadable: failed parent check-runs read is OWED, never skipped green",
          code == 1 and any(l.startswith("nonreq OWED tests / replay (unread") for l in lines), lines)
    # Dry run prints DRY-RUN nonreq and calls no gh api
    code, lines, log = go(dry=True, head_oid=head, parent_oid=parent)
    check("nonreq dry-run: prints DRY-RUN nonreq and makes no check-runs API call",
          code == 0 and any(l.startswith("DRY-RUN nonreq:") for l in lines)
          and not any("check-runs" in c for c in log), (lines, log))


def _batch_issues_self_test(check, go, full) -> None:
    """R12-OWNER-MERGE-METHODS: Track B / batch constituent post-merge issue closure audit."""
    batch_body = (
        "Joined batch.\n\n"
        "## What it holds\n\n"
        "| item | reviewed sha | merged by | its body | its verdict |\n"
        "|---|---|---|---|---|\n"
        "| R12-A | `1111111111111111111111111111111111111111` | `aaaa11112222` | hb | v1 |\n"
        "| R12-B | `2222222222222222222222222222222222222222` | `bbbb11112222` | hb | v2 |\n"
    )
    b_ros = {"groups": [
        {"group": "R12-A", "issues": [400, 401], "fixes": [401], "resume": {"branch": "fix/r12-a"}},
        {"group": "R12-B", "issues": [402], "fixes": [], "resume": {"branch": "fix/r12-b"}},
    ]}
    # Null control: all constituent declared issues are CLOSED (and #400 outside fixes is not checked)
    code, lines, log = go(body=batch_body, ros=b_ros, issue_states={401: "CLOSED", 402: "CLOSED", 400: "OPEN"})
    check("batch-issues null: all constituent closing issues closed owes nothing (fixes narrows issues)",
          code == 0 and "batch-issues ok: 2 constituent issue(s) closed" in lines
          and not any(l.startswith("OWED") for l in lines)
          and not any("gh issue view 400 " in c for c in log), (lines, log))
    # Unclosed constituent issue -> OWED + rc=1 + ledger open
    code, lines, log = go(body=batch_body, ros=b_ros, issue_states={401: "CLOSED", 402: "OPEN"})
    check("batch-issues OWED: unclosed constituent issue marks OWED and exits 1",
          code == 1 and "OWED batch-issues: #402 (R12-B) still open after batch #7" in lines
          and any("ledger.py open postmerge-owed 7 " in c and "batch-issues:" in c for c in log), (lines, log))
    # Unreadable issue read -> fail-closed OWED
    code, lines, _ = go(rc={"issue:401": 1}, body=batch_body, ros=b_ros, issue_states={402: "CLOSED"})
    check("batch-issues unreadable: failed issue read is OWED, never skipped green",
          code == 1 and "OWED batch-issues: #401 (R12-A) unreadable state" in lines, lines)
    # Dry-run prints DRY-RUN batch-issues and calls no gh issue view
    code, lines, log = go(dry=True, body=batch_body, ros=b_ros)
    check("batch-issues dry-run: prints DRY-RUN batch-issues and makes no issue API call",
          code == 0 and "DRY-RUN batch-issues: verify constituent issue closures for #7" in lines
          and not any("gh issue view" in c for c in log), (lines, log))
    # Single PR (no What it holds) makes no gh issue view call
    code, lines, log = go(body="Fixes #401\n", ros=b_ros)
    check("batch-issues single PR null: no What-it-holds table makes no issue view call",
          code == 0 and not any("gh issue view" in c for c in log), (lines, log))


if __name__ == "__main__":
    sys.exit(main())
