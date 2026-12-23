#!/usr/bin/env python3
"""beat_jobs.py -- the beat's job rows: each writes only actionable lines to one digest.

    python3 -I tools/audit/seat/beat_jobs.py ROW --state S [--repo DIR] [--overlay FILE] [--board FILE]
    python3 -I tools/audit/seat/beat_jobs.py fold --state S
    python3 -I tools/audit/seat/beat_jobs.py --self-test [--no-mutants]

WHY THIS EXISTS (R10-FLY-STANDING-CONTRACTS P1, design note on
design/r10-fly-standing-contracts 21210036). The standing tick and roster
seats, and the sweep runner's loops, ran as out-of-tree stand-ins whose output
lived in private logs. Each is a row of `beatd.jobs.json` here, run by
`beatd.py`, and every row writes into one digest the orchestrator's one wake
reads. This file owns every row's predicate; it calls the instruments it names
and edits none of them.

THE DIGEST, `S/digest/` (S is `--state`, the beat's `$HPO_STATE_DIR`). This
file is its only writer:
  jobs/<row>     the row's actionable lines, stamps and ages normalised,
                 written atomically and only when they changed;
  digest.txt     every jobs file, concatenated in row order;   written by fold()
  new.txt        the lines the last changing fold added (empty when it added none);  by fold()
  gone.txt       the lines the last changing fold dropped (empty when it dropped none); by fold()
  new.stamp      touched (the fold's UTC) only when that fold added a line;
  events.txt     `<utc> HEAD-MOVED #<n> <old12> <new12>` (head-watch),
                 `<utc> STUCK ...` (opener) and `<utc> ROSTER-REFUSED ...`
                 (roster-drain) lines, appended once each;
  heads.tsv      head-watch's last-seen head per open pull request;
  state/         each row's own memory (tick passes, roster marks, holds).
fold() runs under `flock digest/.lock`. A null pass changes no byte; the wake
reads only `new.stamp` and `events.txt`. `S/events.tsv` is ledger.py's and no
row writes it. Outside `digest/` the one write is the pulse row's: pulse.py's
output into `S/beatd/pulse.txt`, the file `beatd.py status` reads.

THE SESSION'S PATHS come from the sweep overlay (`--overlay`, default
`S/sweep-overlay.json`), the same JSON `sweep_render.py` fills the sweep from,
so no second list exists. A row whose key it lacks writes
`<row>: UNREADABLE overlay lacks <key>`, never nothing. The board is
`--board`, else the overlay's `tick_log`, else `S/tick.txt` (`tick_loop.sh
--out`'s default).

ROWS (the job table's `interval_s` in brackets):
  tick-digest [240]  the board's flagged (`-> `) lines of the actionable family
                     (FAMILY); a `NOT REVIEWABLE` or `RED unanswered` line
                     counts only once a second board in a row carries it (a
                     read between open_pr's two pushes is transient). One pass
                     per board: an unchanged provenance line is no pass.
  owed-check [1800]  owed_unactioned.py once per sweep, never per tick pass (the board, and
                     the churn row's level through `--churn`):
                     `UNACTIONED <key> sweeps=<n>` on rc 1, `UNREADABLE` on 2.
  roster-drain [120] one `roster_queue.py pass` over `S/roster-drain.queue`:
                     that module owns the keys, the two op classes (gating
                     first), the holds, the prune baseline and one JSONL record
                     per resolved key in `S/` (`roster_queue.py status KEY`).
                     Every `roster:` line it prints goes to the digest; each
                     `EVENT ROSTER-REFUSED <key> <line> -- <reason>` goes to
                     events.txt. The lint clone is `S/roster-lint`, the
                     orchestrator's to provision; the pass takes roster_lib's
                     writer lease once and starts no single op past
                     ROSTER_PASS_BUDGET_S.
  postmerge-drain [120] one `postmerge.py drain --queue-state S` (the merges the
                     train spooled under `S/postmerge.spool/`; a drain the train
                     started holds the lock and this pass is a no-op): its
                     `postmerge-drain: BACKLOG ...`, `OWED ...` and `UNREADABLE ...`
                     lines to the digest, its other output appended to
                     `S/postmerge.drain.log`; `postmerge-drain: UNREADABLE rc=<n>`
                     when it fails. No spool directory: nothing runs.
  plan-beat [1800]   replan.py `--out --live-refs --in-flight` (its own `git
                     ls-remote` and `gh pr list` reads, or the overlay's files;
                     a failed read is `plan-beat: liveness by stage word: ...`
                     and replan runs without that flag), then state_docs.py
                     `--push --mirror --plan`; `plan-beat: PLAN UNAVAILABLE` on a replan failure
                     or state_docs rc 1, `plan-beat: REFUSED` on its rc 2; on
                     success `plan-beat: PLAN MOVED` when the mirrored PLAN.html
                     differs from the last pass's (a republish is owed). A
                     pass whose state push landed (`pushed ` on rc 0 or 1)
                     dispatches `pages.yml` on main, which publishes the page
                     at plan_public.PLAN_URL; `plan-beat: PAGES NOT DISPATCHED`
                     when gh refuses.
  gantt [1800]       sweep_gantt.py against `plan_json`, its baseline in
                     `state/gantt/`, the `gantt_acks` file, the roster at
                     `gantt_roster` (`<branch>:<path>`), the open pull requests,
                     the handoff tips (fetched to `refs/gantt/`) and the
                     overlay's `fire_ledger`; its GANTT-SLIP, GANTT-BASELINE and
                     GANTT-ACK-STALE lines.
  verdict-audit [1800] verdict_audit.py `--repo` (+ `fire_ledger`, `train_glob`,
                     `unheld_skip`); its UNHELD lines.
  pulse [300]        pulse.py into `S/beatd/pulse.txt`; its STOPPED and
                     UNREADABLE lines to the digest.
  cancel-sweep [600] cancel_superseded.py `sweep --repo R --priority` (+ `--train-state
                     <train_state>` when the overlay has one); failures only (a
                     remembered 409 zombie is no failure).
  disk [900]         worktree_gc.sh when `/` has under `disk_floor_gib` free;
                     a line only if still under afterwards.
  opener [300]       open_driver.py `--board` (one pass; its state stays in
                     `S/open-driver/`); its `OWED ... open-refused`,
                     `NEEDS-TITLE`, `STARVED` and `STUCK` lines, STUCK also
                     to events.txt.
  loop-cwd [900]     the long-lived loops outside the job table, named by the overlay's
                     `loop_cwd_patterns` (`pgrep -f` patterns): per pid `lsof -a -p <pid> -d cwd
                     -Fin`, then `stat` of the named path. A differing inode or a path that
                     does not resolve gives `DEAD <name> pid=<p> cwd gone`; an `lsof` that
                     returns nothing gives `UNREADABLE`, never DEAD. Inodes, never only the
                     path: `lsof` keeps the old path and a recreated checkout resolves.
  head-watch [120]   open pull-request heads from the API against heads.tsv.
  audit-dispatch [1800] review_strength.py `--fetch --guardrail`; each arm line
                     that reads `would-trip` gives one `DISPATCH: planted-defect-audit
                     arm=<arm> cut=<first..last verdict>` line, once per sustained trip of an arm
                     (owner ruling tvofi 2026-11-01: P0 0.28, ALPHA 0.05, never blocks).
                     An arm stays dispatched while it reads `would-trip` and is
                     dispatched again only after it reads `ok` or `insufficient`.
                     The guardrail's exit code is not read as a verdict; a failed run
                     is UNREADABLE until the next readable run clears it.
  outside-intake [1800] outside_intake.py `list --since <intake_since>
                     --cursor state/outside-cursor.json`: its `OUTSIDE` lines
                     (submissions by outside users owed a triage, an answer or
                     a reply this turn), `outside-intake: UNREADABLE` on rc 2.
  darwin-selftest [900] Darwin hosts only (any other host runs nothing, not even git).
                     One cycle per origin/main tip (an unchanged tip is skipped):
                     `prepr.sh --self-test`, then `--self-test` of each script under
                     tools/audit/seat that selftest_wiring.py reports as both
                     self-testing and wired in a workflow, as CI runs it (`python3`,
                     never `-I`). Each pass holds a heavy slot of tests/gate_lock.py
                     around a detached worktree of the cycle's tip it makes under
                     `state/` and removes (it writes into no checkout it tests),
                     starts no self-test past DARWIN_PASS_BUDGET_S, and remembers
                     what ran in `state/darwin-selftest.json`; the next pass resumes
                     the same tip however far main has moved, and only a finished
                     cycle starts the next at the newest tip. A finished cycle writes
                     one line per red, `darwin-selftest: RED <instrument> <first FAIL
                     line>`; the digest has none when every one is green. WHY: CI runs the
                     self-tests on Linux only, so a Darwin-only read (mutant_run.py
                     listing /proc) was found only when an opener failed. It
                     detects after the merge; it does not prevent.
                     A failed slot-take or worktree add is `darwin-selftest: UNREADABLE
                     <step> rc=N: ...`, runs nothing and leaves the cycle where it was, so
                     the next pass retries it.
  cp-owed [300]      owed_watch.py `cp-owed --repo R --fired <fire_ledger> --checkout <repo>`: one
                     `CP-OWED <arm> <subject>` line per critical-path or outside step past its
                     grace (owner directive tvofi 2026-11-09, "never let the critical path or
                     outside PRs slip, ever"); `cp-owed: UNREADABLE` on a non-zero rc, never
                     its partial lines.
  churn [900]        churn_guard.py `scan --repo R --checkout <repo> --memory state/churn.json`: its
                     `LEVEL` lines (every flagged open pull request's CHURN or CHURN-CP line,
                     owed by owed-check through `--churn`) are the row's level, and each
                     CHURN, CHURN-CP, CHURN-CLEAR and CHURN-ACT transition goes to events.txt
                     (each unique by its episode, counts and reminder bucket, so the dedupe
                     never drops one); `churn: UNREADABLE` on a non-zero rc, never its partial
                     lines and no event (R11-CHURN-GUARD, which replaced the overlay's 15-minute loop).
  bottleneck [1800]  bottleneck_check.py `--checkout <repo> --train-log
                     <train_log> --wip-cap <plan_slots> --memory
                     state/bottleneck.json`: its `BOTTLENECK:` and
                     `BOTTLENECK-UNREADABLE:` lines (the flow metrics past the
                     owner's thresholds, 2026-11-07); a held breach re-prints its
                     first line, so it is new once per trip. A line suggests; the
                     orchestrator decides. `bottleneck: UNREADABLE` on a non-zero rc.
  scorecard [86400]  token_ledger.py `collect --out S/scorecard/tokens.tsv --projects <dir>...`
                     (the overlay's `claude_projects`, else the checkout's project dir
                     under ~/.claude/projects; a failure is `scorecard: UNREADABLE
                     token_ledger rc=<n>` and the rest still runs), then
                     round_metrics.py `produce --dir S/scorecard --repo <checkout>
                     --gh-repo <repo>` refreshes the inputs (one REST batch), then
                     scorecard.py `report --dir S/scorecard --train-log <train_log>
                     [--sweep-record <sweep_record>]` into `S/beatd/scorecard.txt`
                     (report-only lines, none a gate); the digest hears only
                     `scorecard: UNREADABLE produce rc=<n>` (the report then does not
                     run, so scorecard.txt keeps its last dated read) or
                     `scorecard: UNREADABLE rc=<n>` when an instrument fails.
  toolchain-promote [600] toolchain.py `promote --repo <repo> --dir <checkout>`: moves the
                     stable tools ref `toolchain/stable` along main to the newest commit
                     whose push run reads MACHINERY green, and keeps the instrument's
                     last answer in `S/beatd/toolchain.txt`. A promotion or nothing newer
                     leaves the digest empty; `PROMOTE-HELD` (the newest three concluded
                     main runs past the ref machinery red or unread) is the row's line, and
                     a refusal or failed read is `toolchain-promote: rc=<n>: <why>`.
  ci-attempt [1800]  one `gh api` read of ci.yml's newest 100 runs: `CI-ATTEMPT: run
                     <id> at attempt >= CI_ATTEMPT_ALARM on <branch> (#<pr>)` per run
                     re-attempted that often (R10-RCA-SWEEP-SETTLE-LOOP countermeasure
                     B: 1089 bot re-attempts on 11-08 were seen about 16 h late); a
                     run below it is silent; `ci-attempt: UNREADABLE gh rc=<n>`.
  selftest-absorb [1800] selftest_absorb.py `beat` over main's push runs, absorbed at
                     origin/main's tip in its own scratch clone under `state/`, pushing nothing:
                     .github/workflows/selftest-absorb.yml is the one actor that pushes the
                     standing ref handoff/selftest-absorb and lands it (R11-SELFTEST-SCOPE-P3),
                     and a second pusher would re-cut its held head on every main merge:
                     `OWED selftest-absorb <n> read(s) <m> step(s) on handoff/selftest-absorb`
                     while main's measured reads wait on that ref (no tip in the line, so a
                     merge that adds none is no new line), `RECORD-OWED: selftest-absorb ...`
                     when the drift step refuses what absorb cannot repair, or `selftest-absorb:
                     UNREADABLE ...`; nothing when main is clean.
No row runs `git checkout`, `reset`, `pull` or `merge` in the checkout it is handed (selftest-absorb
moves only its own scratch clone); main is read as
`git -C <repo> cat-file -e origin/main:<path>`. No row touches a seat's alive
file. Every row exits 0 once its lines are written: the digest is the signal,
and beatd's own outcome stays `ok` unless this file crashed.
"""
from __future__ import annotations

import argparse
import collections
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROWS = ("tick-digest", "owed-check", "roster-drain", "postmerge-drain", "plan-beat", "gantt", "verdict-audit", "pulse",
        "cancel-sweep", "disk", "opener", "loop-cwd", "head-watch", "audit-dispatch", "outside-intake", "cp-owed", "churn", "bottleneck",
        "scorecard", "ci-attempt", "toolchain-promote", "darwin-selftest", "selftest-absorb",
        "designer-owed", "pr-unowned", "carry-base-recheck", "loop-effect")
#: roster-drain starts no op past this many seconds into a pass; the rest wait for the next pass. At
#: most half the row's timeout_s in beatd.jobs.json (the self-test pins it), so an op started just
#: before it has as long again (the orchestrator saw ~45 s an op through roster_queue's lint gate).
ROSTER_PASS_BUDGET_S = 450
#: The board's actionable family (carry 20's list), keyed on the texts
#: orchestrator_tick.py and ledger.py print; the self-test pins each literal there.
FAMILY = re.compile(
    r"^(?:OWED\b|DISPATCH:|OWNER FLAG:|BLOCKED-UNFIXED:|DESIGN-BUILD:|UNREADABLE:|DESIGN OWED:|DESIGN-REVIEW OWED:|DESIGNER OWED:|UNDISPATCHED:|OUTSIDE-CHAIN-IDLE "
    r"|REVIEW OWED:|RECORD-OWED:|REVIEW STALLED:|UNLEVELLED:|APPROVAL-OWED:|MERGE-READY:|main-red "
    r"|main \S+: REQUIRED not green"
    r"|#\d+: (?:RAISE APPROVAL OWED|NOT REVIEWABLE|mergeable state DIRTY|RED unanswered"
    r"|code-owned with no \S+ review))")
TRANSIENT = re.compile(r"^#\d+: (?:NOT REVIEWABLE|RED unanswered)")
PROVENANCE = re.compile(r"^BOARD measured from origin/main at \S+, \S+")
OPENER = re.compile(r"^(?:OWED \S+ open-refused |NEEDS-TITLE |STARVED |STUCK )")
STAMP = re.compile(r"\b\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:\d\d)?")
AGE = re.compile(r"(?<![\w#.])\d+(?:\.\d+)?\s?(?:h|m|min|s)\b(?: ago)?")


def utc(t: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if t is None else t))


def norm(line: str) -> str:
    """A line with its stamps and ages replaced, so a re-print is no change."""
    return AGE.sub("<age>", STAMP.sub("<t>", line.rstrip()))


def sh(argv: list[str], cwd: Path, env: dict) -> tuple[int, str, str]:
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=3000)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, "", f"{e.__class__.__name__}: {e}"
    return p.returncode, p.stdout, p.stderr


def atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def read(path: Path) -> str:
    try:
        return path.read_text()
    except OSError:
        return ""


class Ctx:
    """One row's inputs; `run` and `free_gib` are the edges the self-test replaces."""

    def __init__(self, state: Path, repo: Path, overlay: Path | None = None, board: Path | None = None,
                 run=sh, free_gib=None, now: float | None = None, platform: str | None = None):
        self.state, self.repo, self.run, self.clock = state, repo, run, time.monotonic
        self.platform = sys.platform if platform is None else platform
        self.digest = state / "digest"
        self.now = time.time() if now is None else now
        self.free_gib = free_gib or (lambda: shutil.disk_usage("/").free / 2 ** 30)
        try:
            self.overlay = json.loads((overlay or state / "sweep-overlay.json").read_text())
        except (OSError, ValueError):
            self.overlay = {}
        tick = self.overlay.get("tick_log")
        self.board = board or (Path(tick) if isinstance(tick, str) and tick else state / "tick.txt")
        self.env = dict(os.environ, HPO_STATE_DIR=str(state))

    def py(self, tool: str, *args: str) -> tuple[int, str, str]:
        return self.run([sys.executable, "-I", str(self.repo / tool), *args], self.repo, self.env)

    def need(self, row: str, *keys: str) -> list[str] | None:
        """The overlay's values for keys, or None after writing the row's UNREADABLE line."""
        missing = [k for k in keys if self.overlay.get(k) in (None, "")]
        if missing:
            write_job(self, row, [f"{row}: UNREADABLE overlay lacks {', '.join(missing)}"])
            return None
        return [str(self.overlay[k]) for k in keys]

    def memory(self, name: str, default):
        try:
            return json.loads((self.digest / "state" / name).read_text())
        except (OSError, ValueError):
            return default

    def remember(self, name: str, value, default=None) -> None:
        """Write a row's memory when it changed; an empty memory is never created."""
        text, path = json.dumps(value, sort_keys=True), self.digest / "state" / name
        if value == default and not path.exists():
            return
        if read(path) != text:
            atomic(self.digest / "state" / name, text)


# ---------------------------------------------------------------- the digest

class Locked:
    def __init__(self, ctx: Ctx):
        self.path = ctx.digest / ".lock"

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(self.fd, fcntl.LOCK_EX)

    def __exit__(self, *_):
        fcntl.flock(self.fd, fcntl.LOCK_UN)
        os.close(self.fd)


def write_job(ctx: Ctx, row: str, lines: list[str]) -> None:
    """The row's lines, normalised; nothing is written when they did not change."""
    text = "".join(norm(ln) + "\n" for ln in lines if ln.strip())
    path = ctx.digest / "jobs" / row
    if read(path) == text:
        return
    with Locked(ctx):
        atomic(path, text)
        fold_locked(ctx)


def fold_locked(ctx: Ctx) -> None:
    jobs = ctx.digest / "jobs"
    text = "".join(norm(ln) + "\n" for row in ROWS for ln in read(jobs / row).splitlines() if ln.strip())
    old = read(ctx.digest / "digest.txt")
    if text == old:
        return
    was, now = collections.Counter(old.splitlines()), collections.Counter(text.splitlines())
    new, gone = list((now - was).elements()), list((was - now).elements())
    atomic(ctx.digest / "digest.txt", text)
    atomic(ctx.digest / "new.txt", "".join(ln + "\n" for ln in new))  # empty when the fold added nothing
    atomic(ctx.digest / "gone.txt", "".join(ln + "\n" for ln in gone))
    if new:
        atomic(ctx.digest / "new.stamp", utc(ctx.now) + "\n")


def fold(ctx: Ctx) -> None:
    with Locked(ctx):
        fold_locked(ctx)


def event(ctx: Ctx, line: str) -> None:
    """Append `<utc> line` to events.txt unless that line is already there (HEAD-MOVED: unless it is that PR's last)."""
    with Locked(ctx):
        path = ctx.digest / "events.txt"
        kept = [ln.split(" ", 1)[-1] for ln in read(path).splitlines()]
        if line.startswith("HEAD-MOVED "):  # a head may return to an old sha: dedupe on the PR's last move only
            same = [e for e in kept if e.startswith(" ".join(line.split()[:2]) + " ")]
            if same and same[-1] == line:
                return
        elif line in kept:
            return
        with path.open("a") as f:
            f.write(f"{utc(ctx.now)} {line}\n")


# ---------------------------------------------------------------- the rows

def actionable(board: str) -> list[str]:
    return [ln[3:] for ln in board.splitlines() if ln.startswith("-> ") and FAMILY.match(ln[3:])]


def tick_digest(ctx: Ctx) -> None:
    text = read(ctx.board)
    first = text.splitlines()[0] if text else ""
    seen_before = ctx.memory("tick.json", {"pass": "", "transient": []})
    if not PROVENANCE.match(first):
        why = "absent" if not text else "has no provenance line"
        # forget the pass: the same board returning after an outage is a fresh read, not "already seen"
        ctx.remember("tick.json", {"pass": "", "transient": seen_before["transient"]}, {"pass": "", "transient": []})
        return write_job(ctx, "tick-digest", [f"tick-digest: UNREADABLE board {ctx.board.name} {why}"])
    seen = ctx.memory("tick.json", {"pass": "", "transient": []})
    if seen["pass"] == first:
        return  # the same board read twice is one pass
    keep, transient = [], []
    for ln in actionable(text):
        if TRANSIENT.match(ln):
            transient.append(norm(ln))
            if norm(ln) not in seen["transient"]:
                continue
        keep.append(ln)
    ctx.remember("tick.json", {"pass": first, "transient": transient})
    write_job(ctx, "tick-digest", keep)


def owed_check(ctx: Ctx) -> None:
    got = ctx.need("owed-check", "seat_ledger")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/owed_unactioned.py", "--tick", str(ctx.board),
                          "--state", str(ctx.digest / "state" / "owed-unactioned.json"), "--acks", got[0],
                          "--churn", str(ctx.digest / "jobs" / "churn"))
    if rc == 0:
        return write_job(ctx, "owed-check", [])
    if rc == 1:
        keys = re.findall(r"^  (\S+)  sweeps=(\d+)", out, re.M)
        if keys:
            return write_job(ctx, "owed-check", [f"UNACTIONED {k} sweeps={n}" for k, n in keys])
    why = next((ln for ln in (out + err).splitlines() if ln.startswith("UNREADABLE")), f"rc={rc}")
    write_job(ctx, "owed-check", [f"owed-check: UNREADABLE {why}"])


def roster_drain(ctx: Ctx) -> None:
    """One drain pass through roster_queue.py (`pass`), which owns the queue's
    keys, classes, order, holds and records; this row relays its report lines
    to the digest and each `EVENT` line to events.txt."""
    if not (ctx.state / "roster-drain.queue").exists():
        return
    rc, out, err = ctx.py("tools/audit/seat/roster_queue.py", "pass", "--state", str(ctx.state),
                          "--edit-checkout", str(ctx.repo),
                          "--worktree", str(ctx.digest / "state" / "roster-wt"),
                          "--lint-clone", str(ctx.state / "roster-lint"),
                          "--budget", str(ROSTER_PASS_BUDGET_S))
    lines = []
    for ln in out.splitlines():
        if ln.startswith("EVENT "):
            event(ctx, ln[len("EVENT "):])  # durable past this pass's digest, the reason in it
        elif ln.startswith("roster: "):
            lines.append(ln)
    if rc != 0:
        lines.append(f"roster: pass rc={rc} {(err.strip().splitlines() or [''])[-1][:300]}")
    if lines or "HOLD-STALE" in read(ctx.digest / "jobs" / "roster-drain"):
        write_job(ctx, "roster-drain", lines)  # an idle pass keeps the last drain's lines


def postmerge_drain(ctx: Ctx) -> None:
    """The backstop of the merges the train spooled: one postmerge.py drain pass
    (that module owns the spool, the lock, the sync and the board lines)."""
    if not (ctx.state / "postmerge.spool").is_dir():
        return write_job(ctx, "postmerge-drain", [])
    rc, out, err = ctx.py("tools/audit/seat/postmerge.py", "drain", "--queue-state", str(ctx.state))
    lines = [ln for ln in out.splitlines() if ln.startswith("postmerge-drain: ")]  # mut:pmrelay
    rest = [ln for ln in (out + err).splitlines() if ln and not ln.startswith("postmerge-drain: ")]
    if rest:
        with open(ctx.state / "postmerge.drain.log", "a") as fh:
            fh.write("".join(f"{ln}\n" for ln in [f"beat {utc(ctx.now)}", *rest]))
    if rc != 0:
        lines.append(f"postmerge-drain: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1][:300]}")
    write_job(ctx, "postmerge-drain", lines)


def plan_beat(ctx: Ctx) -> None:
    got = ctx.need("plan-beat", "plan_json", "plan_slots", "plan_seats", "state_mirror", "repo")
    if got is None:
        return
    plan, slots, seats, mirror, repo = got
    # the overlay's plan_coordinator_cap rides to replan.py; absent, replan's own default stands
    cap = ["--coordinator-cap", str(ctx.overlay["plan_coordinator_cap"])] if ctx.overlay.get("plan_coordinator_cap") else []
    evidence, liveness = plan_evidence(ctx, repo)
    rc, _, err = ctx.py("tools/plan/replan.py", "--out", plan, "--slots", slots, "--seats", seats,
                        *cap, *evidence)
    if rc != 0:
        last = (err.strip().splitlines() or [""])[-1]
        return write_job(ctx, "plan-beat", [f"plan-beat: PLAN UNAVAILABLE replan rc={rc}: {last}", *liveness])
    # the train log feeds the page's skip-share and train-skips table (UNAVAILABLE without it)
    train = ["--train-log", str(ctx.overlay["train_log"])] if ctx.overlay.get("train_log") else []
    rc, out, err = ctx.py("tools/audit/seat/state_docs.py", "--push", "--mirror", mirror, "--plan", plan, *train)
    lines = []
    if rc != 0:
        said = [ln for ln in err.splitlines() if "UNAVAILABLE" in ln or "REFUSED" in ln]
        word = "PLAN UNAVAILABLE" if rc == 1 else "REFUSED"
        lines.append(f"plan-beat: {word} rc={rc}: {(said or [''])[-1]}")
    if rc == 0:
        page = read(Path(mirror) / "PLAN.html")
        sha = hashlib.sha256(page.encode()).hexdigest() if page else ""
        moved = sha and sha != ctx.memory("plan-page.json", "")
        ctx.remember("plan-page.json", sha, "")
        # owner ruling (tvofi 2026-11-06): every sweep updates the plan artifact; a changed page owes a republish
        if moved:
            lines.append(f"plan-beat: PLAN MOVED {Path(mirror) / 'PLAN.html'} re-rendered; republish owed")
    if rc in (0, 1) and re.search(r"^pushed ", out, re.M):  # the state ref moved: publish its page
        drc, _, derr = ctx.run(["gh", "workflow", "run", "pages.yml", "--repo", repo, "--ref", "main"],
                               ctx.repo, ctx.env)
        if drc != 0:
            lines.append(f"plan-beat: PAGES NOT DISPATCHED rc={drc}: {(derr.strip().splitlines() or [''])[-1]}")
    write_job(ctx, "plan-beat", lines + liveness)


def plan_evidence(ctx: Ctx, repo: str) -> tuple[list, list]:
    """(replan's liveness flags, one line per failed read). Liveness by evidence, not the
    stage word (a stage-word read priced running groups as not started): the beat's own
    ref listing and open pull requests, saved under state/plan-beat/; an overlay key
    (`plan_live_refs`, `plan_in_flight`) overrides its read. A failed read leaves replan
    without that flag and says so."""
    d = ctx.digest / "state" / "plan-beat"
    reads = (("plan_live_refs", "--live-refs", "refs.txt", "ls-remote",
              ["git", "-C", str(ctx.repo), "ls-remote", "--heads", "origin"]),
             ("plan_in_flight", "--in-flight", "inflight.json", "gh pr list",
              ["gh", "pr", "list", "--repo", repo, "--state", "open", "--limit", "100",
               "--json", "number,headRefOid,headRefName,isDraft"]))
    flags, lines = [], []
    for key, flag, name, label, argv in reads:
        if ctx.overlay.get(key):
            flags += [flag, str(ctx.overlay[key])]
            continue
        rc, out, err = ctx.run(argv, ctx.repo, ctx.env)
        if rc != 0:
            lines.append(f"plan-beat: liveness by stage word: {label} rc={rc}: {(err.strip().splitlines() or [''])[-1]}")
            continue
        atomic(d / name, out)
        flags += [flag, str(d / name)]
    return flags, lines


def gantt(ctx: Ctx) -> None:
    """sweep_gantt.py against the plan plan-beat wrote; its GANTT-SLIP, GANTT-BASELINE and GANTT-ACK-STALE lines."""
    got = ctx.need("gantt", "repo", "plan_json", "gantt_roster", "gantt_acks")
    if got is None:
        return
    repo, plan, roster, acks = got
    branch, _, path = roster.partition(":")
    d, git = ctx.digest / "state" / "gantt", ["git", "-C", str(ctx.repo)]
    d.mkdir(parents=True, exist_ok=True)
    # tips land under refs/gantt/, never refs/heads/ or refs/remotes/: no branch and no tree moves
    rc, _, err = ctx.run([*git, "fetch", "-q", "origin", f"+refs/heads/{branch}:refs/gantt/roster",
                          "+refs/heads/handoff/*:refs/gantt/handoff/*", "+refs/heads/handoff-wip/*:refs/gantt/handoff-wip/*"],
                         ctx.repo, ctx.env)
    if rc != 0:  # refs/gantt/ would still hold the last pass's roster and tips: never read them as current
        return write_job(ctx, "gantt", [f"gantt: UNREADABLE fetch rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    rc, out, _ = ctx.run([*git, "show", f"refs/gantt/roster:{path}"], ctx.repo, ctx.env)
    if rc != 0 or not path:
        return write_job(ctx, "gantt", [f"gantt: UNREADABLE roster {roster} rc={rc}"])
    atomic(d / "roster.json", out)
    _, out, _ = ctx.run([*git, "for-each-ref", "--format=%(objectname)%09%(refname)%09%(committerdate:unix)",
                         "refs/gantt/handoff/", "refs/gantt/handoff-wip/"], ctx.repo, ctx.env)
    atomic(d / "handoff-rows.tsv", out.replace("\trefs/gantt/", "\trefs/heads/"))
    rc, out, _ = ctx.run(["gh", "pr", "list", "--repo", repo, "--state", "open", "--limit", "100",
                          "--json", "number,title"], ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "gantt", [f"gantt: UNREADABLE gh pr list rc={rc}"])
    atomic(d / "prs.json", out)
    ledger = ctx.overlay.get("fire_ledger")
    atomic(d / "fired.txt", read(Path(str(ledger))) if ledger else "")
    rc, out, err = ctx.py("tools/audit/seat/sweep_gantt.py", "--plan", plan, "--baseline", str(d / "baseline.json"),
                          "--acks", acks, "--roster", str(d / "roster.json"), "--open-prs", str(d / "prs.json"),
                          "--handoff-rows", str(d / "handoff-rows.tsv"), "--fired", str(d / "fired.txt"))
    if rc != 0:
        return write_job(ctx, "gantt", [f"gantt: UNREADABLE sweep_gantt rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    write_job(ctx, "gantt", [ln for ln in out.splitlines() if re.match(r"^GANTT-(?:SLIP|BASELINE|ACK-STALE) ", ln)])


def verdict_audit(ctx: Ctx) -> None:
    """verdict_audit.py: one UNHELD line per open pull request whose next step nobody holds."""
    got = ctx.need("verdict-audit", "repo")
    if got is None:
        return
    args = ["--repo", got[0]]
    for key, flag in (("fire_ledger", "--fired"), ("train_glob", "--train-glob"), ("unheld_skip", "--skip")):
        if ctx.overlay.get(key):
            args += [flag, str(ctx.overlay[key])]
    rc, out, err = ctx.py("tools/audit/seat/verdict_audit.py", *args)
    if rc != 0:
        return write_job(ctx, "verdict-audit",
                         [f"verdict-audit: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    write_job(ctx, "verdict-audit", [ln for ln in out.splitlines() if ln.startswith("UNHELD ")])


def pulse(ctx: Ctx) -> None:
    o = ctx.overlay
    args = ["--repo", str(o["repo"])] if o.get("repo") else []
    args += shlex.split(str(o.get("seat_queues") or ""))
    alives = o.get("seat_alives") or []
    for e in (alives if isinstance(alives, list) else str(alives).split()):
        args += ["--seat-alive", e]
    if o.get("launch_ledger"):
        args += ["--launch-ledger", str(o["launch_ledger"])]
    rc, out, err = ctx.py("tools/audit/seat/pulse.py", *args)
    if rc not in (0, 1, 2) or not out:
        return write_job(ctx, "pulse", [f"pulse: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    atomic(ctx.state / "beatd" / "pulse.txt", out)
    write_job(ctx, "pulse", [ln for ln in out.splitlines()
                             if re.match(r"^PULSE \S+ (?:STOPPED|UNREADABLE) ", ln)])


def cancel_sweep(ctx: Ctx) -> None:
    got = ctx.need("cancel-sweep", "repo")
    if got is None:
        return
    extra = ["--priority"]
    if ctx.overlay.get("train_state"):
        extra += ["--train-state", str(ctx.overlay["train_state"])]
    rc, out, err = ctx.py("tools/pr/cancel_superseded.py", "sweep", "--repo", got[0], *extra)
    # A known zombie (a 409 run, remembered in cancel-zombies.json) prints `zombie <id>` once and is
    # no failure; only a cancel or re-run that failed, an unreadable answer or a truncation is.
    bad = [ln for ln in out.splitlines()
           if re.search(r"could not (?:cancel|re-run)| rc=-?\d+|unreadable|truncated", ln)]
    if rc != 0:
        bad.append(f"cancel-sweep: rc={rc}: {(err.strip().splitlines() or [''])[-1]}")
    write_job(ctx, "cancel-sweep", bad)


def disk(ctx: Ctx) -> None:
    got = ctx.need("disk", "repo", "disk_floor_gib")
    if got is None:
        return
    floor = float(got[1])
    if ctx.free_gib() >= floor:
        return write_job(ctx, "disk", [])
    rc, _, _ = ctx.run(["bash", str(ctx.repo / "tools/audit/worktree_gc.sh"), got[0]], ctx.repo, ctx.env)
    free = ctx.free_gib()
    write_job(ctx, "disk", [] if free >= floor else
              [f"disk: {int(free)} GiB free on / under the {got[1]} GiB floor after worktree_gc (rc={rc})"])


def opener(ctx: Ctx) -> None:
    rc, out, err = ctx.py("tools/audit/seat/open_driver.py", "--board", str(ctx.board))
    lines = [ln for ln in out.splitlines() if OPENER.match(ln)]
    if rc != 0:
        lines.append(f"opener: open_driver rc={rc}: {(err.strip().splitlines() or [''])[-1]}")
    for ln in lines:
        if ln.startswith("STUCK "):
            event(ctx, norm(ln))
    write_job(ctx, "opener", lines)


def loop_cwd(ctx: Ctx) -> None:
    got = ctx.need("loop-cwd", "loop_cwd_patterns")
    if got is None:
        return
    pats = ctx.overlay["loop_cwd_patterns"]
    lines = []
    for name in (pats if isinstance(pats, list) else [pats]):
        _, out, _ = ctx.run(["pgrep", "-f", str(name)], ctx.repo, ctx.env)
        for pid in (p for p in out.split() if p.isdigit() and int(p) != os.getpid()):
            _, lo, _ = ctx.run(["lsof", "-a", "-p", pid, "-d", "cwd", "-Fin"], ctx.repo, ctx.env)
            fields = {ln[0]: ln[1:] for ln in lo.splitlines() if ln[:1] in ("i", "n")}
            if not (fields.get("i", "").isdigit() and fields.get("n")):
                lines.append(f"loop-cwd: UNREADABLE {name} pid={pid} lsof returned no cwd")
                continue
            try:
                now = os.stat(fields["n"].removesuffix(" (deleted)")).st_ino  # lsof marks a removed cwd; the path may still resolve
            except OSError:
                now = None
            if now != int(fields["i"]):
                lines.append(f"DEAD {name} pid={pid} cwd gone")
    write_job(ctx, "loop-cwd", lines)


def head_watch(ctx: Ctx) -> None:
    got = ctx.need("head-watch", "repo")
    if got is None:
        return
    rc, out, _ = ctx.run(["gh", "api", "--paginate", f"repos/{got[0]}/pulls?state=open&per_page=100",
                          "--jq", '.[] | "\\(.number) \\(.head.sha)"'], ctx.repo, ctx.env)
    heads = dict(ln.split() for ln in out.splitlines() if re.fullmatch(r"\d+ [0-9a-f]{40}", ln))
    if rc != 0:
        return write_job(ctx, "head-watch", [f"head-watch: UNREADABLE gh rc={rc}"])
    path = ctx.digest / "heads.tsv"
    old = dict(ln.split("\t") for ln in read(path).splitlines() if "\t" in ln)
    for n in sorted(heads, key=int):
        if n in old and old[n] != heads[n]:
            event(ctx, f"HEAD-MOVED #{n} {old[n][:12]} {heads[n][:12]}")
    text = "".join(f"{n}\t{heads[n]}\n" for n in sorted(heads, key=int))
    if read(path) != text:
        atomic(path, text)
    write_job(ctx, "head-watch", [])


GUARD_WINDOW_S = 60 * 24 * 3600  # the bus window handed to --guardrail; the arms cut on the last N PRs, not on this
TRIP = re.compile(r"^GUARDRAIL (\S+) last \d+ PRs \(first verdict (\S+\.\.\S+)\):.* -> would-trip\b")


def audit_dispatch(ctx: Ctx) -> None:
    """One audit DISPATCH line per sustained trip of an arm; the sliding cut of a still-tripped arm gives none."""
    fmt = "%Y-%m-%dT%H:%MZ"
    until = time.strftime(fmt, time.gmtime(ctx.now))
    since = time.strftime(fmt, time.gmtime(ctx.now - GUARD_WINDOW_S))
    rc, out, err = ctx.py("tools/audit/seat/review_strength.py", "--repo", str(ctx.repo), "--fetch",
                          "--window", f"X={since}..{until}", "--guardrail")
    arms = [ln for ln in out.splitlines() if ln.startswith("GUARDRAIL ") and " unclassified " not in ln]
    if rc != 0 or not arms:
        why = (err.strip().splitlines() or [f"rc={rc}, no arm line"])[-1]
        kept = [ln for ln in read(ctx.digest / "jobs" / "audit-dispatch").splitlines() if ln.startswith("DISPATCH:")]
        return write_job(ctx, "audit-dispatch", kept + [f"audit-dispatch: UNREADABLE review_strength {why}"])
    tripped = ctx.memory("audit-dispatch.json", [])  # arms inside a trip already dispatched; the cut slides, the trip does not
    kept = [ln for ln in read(ctx.digest / "jobs" / "audit-dispatch").splitlines() if ln.startswith("DISPATCH:")]
    new = []
    for ln in arms:
        m = TRIP.match(ln)
        arm = ln.split()[1]
        if m and arm not in tripped:
            tripped.append(arm)
            new.append(f"DISPATCH: planted-defect-audit arm={arm} cut={m[2]}")
        elif not m and arm in tripped:  # the arm reads ok or insufficient: the trip is over, the next one dispatches again
            tripped.remove(arm)
    ctx.remember("audit-dispatch.json", tripped, [])
    # a readable pass clears a stale UNREADABLE and keeps the DISPATCH lines, as roster-drain keeps HOLD-STALE until idle
    write_job(ctx, "audit-dispatch", kept + new)


def outside_intake(ctx: Ctx) -> None:
    got = ctx.need("outside-intake", "repo", "intake_since")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/outside_intake.py", "list", "--repo", got[0], "--since", got[1],
                          "--cursor", str(ctx.digest / "state" / "outside-cursor.json"))
    if rc in (0, 1):
        return write_job(ctx, "outside-intake", [ln for ln in out.splitlines() if ln.startswith("OUTSIDE ")])
    why = next((ln for ln in out.splitlines() if ln.startswith("outside-intake: UNREADABLE")), None)
    write_job(ctx, "outside-intake", [why or f"outside-intake: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])


def cp_owed(ctx: Ctx) -> None:
    """owed_watch.py cp-owed: one CP-OWED line per critical-path or outside step past its grace."""
    got = ctx.need("cp-owed", "repo", "fire_ledger")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/owed_watch.py", "cp-owed", "--repo", got[0], "--fired", got[1],
                          "--checkout", str(ctx.repo))
    if rc != 0:
        why = next((ln for ln in out.splitlines() if ln.startswith("cp-owed: UNREADABLE")), None)
        return write_job(ctx, "cp-owed", [why or f"cp-owed: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    write_job(ctx, "cp-owed", [ln for ln in out.splitlines() if ln.startswith("CP-OWED ")])


def churn(ctx: Ctx) -> None:
    """churn_guard.py scan: the flagged set is the level, each transition line an event."""
    got = ctx.need("churn", "repo")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/churn_guard.py", "scan", "--repo", got[0], "--checkout", str(ctx.repo),
                          "--memory", str(ctx.digest / "state" / "churn.json"))
    if rc != 0:
        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE")), None)
        return write_job(ctx, "churn", [why or f"churn: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    for ln in out.splitlines():
        if ln.startswith("CHURN"):
            event(ctx, ln)
    write_job(ctx, "churn", [ln[len("LEVEL "):] for ln in out.splitlines() if ln.startswith("LEVEL CHURN")])


def bottleneck(ctx: Ctx) -> None:
    """bottleneck_check.py: one line per flow metric past its threshold, held once per trip by its memory."""
    got = ctx.need("bottleneck", "train_log", "plan_slots")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/bottleneck_check.py", "--checkout", str(ctx.repo),
                          "--train-log", got[0], "--wip-cap", got[1],
                          "--memory", str(ctx.digest / "state" / "bottleneck.json"))
    if rc != 0:
        return write_job(ctx, "bottleneck", [f"bottleneck: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    write_job(ctx, "bottleneck", [ln for ln in out.splitlines() if ln.startswith(("BOTTLENECK: ", "BOTTLENECK-UNREADABLE: "))])


def scorecard(ctx: Ctx) -> None:
    """round_metrics.py produce, then scorecard.py report into S/beatd/scorecard.txt; report-only,
    so the digest hears only of a failed run."""
    got = ctx.need("scorecard", "train_log", "repo")
    if got is None:
        return
    rc, _, err = ctx.py("tools/audit/seat/token_ledger.py", "collect", "--out", str(ctx.state / "scorecard" / "tokens.tsv"),
                        *[a for p in claude_projects(ctx) for a in ("--projects", p)])
    lines = [] if rc == 0 else [f"scorecard: UNREADABLE token_ledger rc={rc}: {(err.strip().splitlines() or [''])[-1]}"]
    rc, _, err = ctx.py("tools/audit/seat/round_metrics.py", "produce", "--dir", str(ctx.state / "scorecard"),
                        "--repo", str(ctx.repo), "--gh-repo", got[1])
    if rc != 0:
        return write_job(ctx, "scorecard", lines + [f"scorecard: UNREADABLE produce rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    args = ["report", "--dir", str(ctx.state / "scorecard"), "--train-log", got[0], "--repo", str(ctx.repo)]
    if ctx.overlay.get("sweep_record"):
        args += ["--sweep-record", str(ctx.overlay["sweep_record"])]
    rc, out, err = ctx.py("tools/audit/seat/scorecard.py", *args)
    if rc != 0 or not out.strip():
        return write_job(ctx, "scorecard", lines + [f"scorecard: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    atomic(ctx.state / "beatd" / "scorecard.txt", out)
    write_job(ctx, "scorecard", lines)


def claude_projects(ctx: Ctx) -> list[str]:
    """The Claude project directories whose transcripts the token ledger reads: the overlay's
    `claude_projects` (one path or a list), else the one the client names after the checkout
    (every character outside [A-Za-z0-9] a `-`) under ~/.claude/projects."""
    got = ctx.overlay.get("claude_projects")
    if got:
        return [str(p) for p in ([got] if isinstance(got, str) else got)]
    return [str(Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ctx.repo.resolve())))]


def toolchain_promote(ctx: Ctx) -> None:
    """toolchain.py promote; the digest hears a hold, a refusal or a failed read, never a promotion."""
    got = ctx.need("toolchain-promote", "repo")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/toolchain.py", "promote", "--repo", got[0], "--dir", str(ctx.repo))
    if out.strip():
        atomic(ctx.state / "beatd" / "toolchain.txt", out)
    held = [ln for ln in out.splitlines() if ln.startswith("PROMOTE-HELD ")]
    if rc != 0 and not held:
        held = [f"toolchain-promote: rc={rc}: {(err.strip().splitlines() or [''])[-1]}"]
    write_job(ctx, "toolchain-promote", held)


#: ci-attempt flags a run at this attempt or more; gate.py's ATTEMPT_CAP (45) is where the hooks stop.
CI_ATTEMPT_ALARM = 20
CI_RUN = re.compile(r"(\d+) (\d+) (\S+) ?([\d,]*)")


def ci_attempt(ctx: Ctx) -> None:
    """One line per ci.yml run at attempt CI_ATTEMPT_ALARM or more among the newest 100, named with its PR."""
    got = ctx.need("ci-attempt", "repo")
    if got is None:
        return
    rc, out, _ = ctx.run(["gh", "api", f"repos/{got[0]}/actions/workflows/ci.yml/runs?per_page=100", "--jq",
                          '.workflow_runs[] | "\\(.id) \\(.run_attempt) \\(.head_branch) \\([.pull_requests[].number] | join(","))"'],
                         ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "ci-attempt", [f"ci-attempt: UNREADABLE gh rc={rc}"])
    lines = []
    for ln in out.splitlines():
        m = CI_RUN.fullmatch(ln.strip())
        if m and int(m[2]) >= CI_ATTEMPT_ALARM:
            prs = " ".join(f"#{n}" for n in m[4].split(",") if n) or "no pull request"
            lines.append(f"CI-ATTEMPT: run {m[1]} at attempt >= {CI_ATTEMPT_ALARM} on {m[3]} ({prs})")
    write_job(ctx, "ci-attempt", lines)


DARWIN_SEAT = "audit/seat/"
DARWIN_LEASE_LABEL = "darwin-selftest"
#: darwin-selftest starts no self-test past this many seconds into a pass and gives the heavy slot back;
#: the rest of the tip runs next pass. One whole run measured 80 min on an M1 under other seats' load
#: (prepr.sh --self-test alone 1104 s), past the row's timeout_s; at most half of it (the self-test pins it).
DARWIN_PASS_BUDGET_S = 900


def first_fail(out: str, err: str, rc: int) -> str:
    """The first line naming FAIL in the run's output, else its last non-empty line, else the exit code."""
    lines = [ln.strip() for ln in (out + "\n" + err).splitlines() if ln.strip()]
    return next((ln for ln in lines if "FAIL" in ln), lines[-1] if lines else f"rc={rc} with no output")


def darwin_instruments(wt: Path) -> list[str]:
    """Paths under tools/ of the seat scripts that self-test and are wired in a workflow, in the worktree under test."""
    import selftest_wiring
    wired = selftest_wiring.wired(wt)
    return [p for p in selftest_wiring.self_testing(wt)
            if p.startswith(DARWIN_SEAT) and p.endswith((".py", ".sh")) and p in wired]


def darwin_selftest(ctx: Ctx) -> None:
    if ctx.platform != "darwin":
        return
    mem = ctx.memory("darwin-selftest.json", {})
    if mem.get("complete", True):  # no cycle in progress: start one at the newest tip, once per tip
        rc, tip, err = ctx.run(["git", "-C", str(ctx.repo), "rev-parse", "origin/main"], ctx.repo, ctx.env)
        tip = tip.strip()
        if rc != 0 or not re.fullmatch(r"[0-9a-f]{40}", tip):
            return write_job(ctx, "darwin-selftest",
                             [f"darwin-selftest: UNREADABLE origin/main rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
        if mem.get("tip") == tip:
            return
        mem = {"tip": tip, "done": [], "red": [], "complete": False}
    tip = mem["tip"]  # a cycle in progress finishes its own tip, however far main has moved
    gate = [sys.executable, "-I", str(ctx.repo / "tests" / "gate_lock.py")]
    wt = ctx.digest / "state" / "darwin-selftest-wt"
    env = {k: v for k, v in ctx.env.items() if k != "HPO_STATE_DIR"}  # a self-test never reaches this digest
    env["HPO_SLOT_LABEL"] = DARWIN_LEASE_LABEL
    rc, _, err = ctx.run([*gate, "slot-take", "--label", DARWIN_LEASE_LABEL, "--owner-pid", str(os.getpid())], ctx.repo, env)
    if rc != 0:  # no lease, no heavy work; the cycle stays where it was, so the next pass retries
        return write_job(ctx, "darwin-selftest",
                         [f"darwin-selftest: UNREADABLE slot-take rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
    try:
        ctx.run(["git", "-C", str(ctx.repo), "worktree", "remove", "--force", str(wt)], ctx.repo, env)  # a killed pass's
        rc, _, err = ctx.run(["git", "-C", str(ctx.repo), "worktree", "add", "--detach", str(wt), tip], ctx.repo, env)
        if rc != 0:
            return write_job(ctx, "darwin-selftest",
                             [f"darwin-selftest: UNREADABLE worktree rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
        runs = [("tools/pr/prepr.sh", ["bash", "tools/pr/prepr.sh", "--self-test"])]
        # CI's own interpreter line: `-I` would drop the script's directory from sys.path (3.11+, -P)
        runs += [(f"tools/{p}", ["python3" if p.endswith(".py") else "bash", f"tools/{p}", "--self-test"])
                 for p in darwin_instruments(wt)]
        start = ctx.clock()
        for name, argv in runs:
            if name in mem["done"]:
                continue
            if ctx.clock() - start >= DARWIN_PASS_BUDGET_S:
                break  # the slot goes back to other seats; the rest of this tip runs next pass
            rc, out, err = ctx.run(argv, wt, env)
            if rc != 0:
                mem["red"].append(f"darwin-selftest: RED {name} {first_fail(out, err, rc)}")
            mem["done"].append(name)
            ctx.remember("darwin-selftest.json", mem)  # after every run: a killed pass keeps what it ran
        else:
            mem["complete"] = True
    finally:
        ctx.run(["git", "-C", str(ctx.repo), "worktree", "remove", "--force", str(wt)], ctx.repo, env)
        ctx.run([*gate, "slot-release", "--label", DARWIN_LEASE_LABEL], ctx.repo, env)
    ctx.remember("darwin-selftest.json", mem)
    if mem["complete"]:
        write_job(ctx, "darwin-selftest", mem["red"])


ABSORB_OWED = re.compile(r"^SELFTEST-ABSORB OWED (\d+) read\(s\), (\d+) step\(s\)", re.M)


def selftest_absorb(ctx: Ctx) -> None:
    """selftest_absorb.py beat: main's measured self-test reads owed to the standing ref the workflow lands."""
    got = ctx.need("selftest-absorb", "repo")
    if got is None:
        return
    rc, out, err = ctx.py("tools/audit/seat/selftest_absorb.py", "beat", "--repo-dir", str(ctx.repo), "--repo", got[0],
                          "--work", str(ctx.digest / "state" / "selftest-absorb"))
    m = ABSORB_OWED.search(out)
    if rc == 0:
        return write_job(ctx, "selftest-absorb", [])
    if rc == 1 and m:
        return write_job(ctx, "selftest-absorb",
                         [f"OWED selftest-absorb {m[1]} read(s) {m[2]} step(s) on handoff/selftest-absorb"])
    if rc == 4:
        return write_job(ctx, "selftest-absorb", [
            "RECORD-OWED: selftest-absorb main's drift step refuses what absorb cannot repair; re-record the step "
            "with python3 tools/ci/selftest_scope.py record --step ID (Linux)"])
    why = next((ln.split(" ", 2)[2] for ln in out.splitlines() if ln.startswith("SELFTEST-ABSORB UNREADABLE ")),
               f"rc={rc}: {(err.strip().splitlines() or [''])[-1]}")
    write_job(ctx, "selftest-absorb", [f"selftest-absorb: UNREADABLE {why}"])


DESIGN_VERDICT_RE = re.compile(r"^Design review:\s+([a-z-]+)\s+([0-9a-f]{40})(?:\s+(.*))?$")
HEX12 = re.compile(r"[0-9a-f]{12}")
ROSTER_REF_HEAD, ROSTER_REF_TAIL = "refs/heads/handoff/audit-r", "-roster"
CARRY_LOG_LIMIT = 2000
CARRY_UPPER_KEY = re.compile(r"\b(?!R\d+-)[A-Z][A-Z0-9]*(?:-[A-Z0-9]+){2,}\b")
CARRY_ITEM_KEY = re.compile(r"body item [0-9a-f]{8}:\s+([a-z][a-z0-9]*(?:-[a-z0-9]+){2,})\b")


def verdict_entry(names: list[str]) -> tuple[str | None, str]:
    """Match verdict.md case-insensitively inside a design-verdict tree; reject missing or ambiguous."""
    hits = sorted(n for n in names if n.lower() == "verdict.md")
    if len(hits) == 1:
        return hits[0], ""
    if not hits:
        return None, "missing verdict.md"
    return None, f"ambiguous verdict files: {', '.join(hits)}"


def _last_err(err: str, rc: int) -> str:
    return (err.strip().splitlines() or [f"rc={rc}"])[-1][:200]


def _commit_time(ctx: Ctx, sha: str) -> int | None:
    rc, out, _ = ctx.run(["git", "-C", str(ctx.repo), "log", "-1", "--format=%ct", sha], ctx.repo, ctx.env)
    s = out.strip()
    return int(s) if rc == 0 and s.isdigit() else None


def _closed_topics(ctx: Ctx, roster_refs: list[tuple[int, str, str]]) -> tuple[set[str] | None, str]:
    """Lowercased group ids whose stage is in roster_lib.CLOSED_STAGES at the newest roster ref."""
    if not roster_refs:
        return set(), ""
    import roster_lib
    num, sha, ref = max(roster_refs, key=lambda x: x[0])
    rc, _, err = ctx.run(["git", "-C", str(ctx.repo), "fetch", "--no-tags", "-q", "origin", ref], ctx.repo, ctx.env)
    if rc != 0:
        return None, f"fetch {ref} rc={rc}: {_last_err(err, rc)}"
    path = f"dev/programme/rosters/wave-r{num}-groups.json"
    rc, out, err = ctx.run(["git", "-C", str(ctx.repo), "show", f"{sha}:{path}"], ctx.repo, ctx.env)
    if rc != 0:
        return None, f"show {ref}:{path} rc={rc}: {_last_err(err, rc)}"
    try:
        roster = json.loads(out)
    except ValueError:
        return None, f"invalid JSON in {ref}:{path}"
    if not isinstance(roster, dict) or not isinstance(roster.get("groups"), list):
        return None, f"bad roster shape in {ref}:{path}"
    open_ids = {k.lower() for k in roster_lib.open_groups(roster)}
    all_ids = {g["group"].lower() for g in roster["groups"] if isinstance(g, dict) and isinstance(g.get("group"), str)}
    return all_ids - open_ids, ""


def topic_family(key: str) -> str:
    """The topic a design ref belongs to: `dr-<topic>` is its review, `<topic>-r<N>` its N-th revision."""
    return re.sub(r"-r\d+$", "", key.removeprefix("dr-"))


def designer_owed(ctx: Ctx) -> None:
    """DESIGNER OWED on a revise design verdict with no newer design push or designer dispatch (P809)."""
    rc, out, err = ctx.run(
        ["git", "-C", str(ctx.repo), "ls-remote", "origin",
         "refs/heads/design/*", "refs/heads/design-verdict/*", "refs/heads/dispatch/designer-*",
         "refs/heads/handoff/audit-*-roster"],
        ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "designer-owed", [f"designer-owed: UNREADABLE ls-remote rc={rc}: {_last_err(err, rc)}"])
    families: dict[str, dict[str, tuple[str, str, str]]] = {"design": {}, "design-verdict": {}, "designer": {}}
    ambig: set[tuple[str, str]] = set()
    lines: list[str] = []
    roster_refs: list[tuple[int, str, str]] = []
    prefixes = (("refs/heads/design-verdict/", "design-verdict"),
                ("refs/heads/design/", "design"),
                ("refs/heads/dispatch/designer-", "designer"))
    for row in out.splitlines():
        parts = row.split()
        if len(parts) < 2:
            continue
        sha, ref = parts[0], parts[1]
        if ref.startswith(ROSTER_REF_HEAD) and ref.endswith(ROSTER_REF_TAIL):
            mid = ref[len(ROSTER_REF_HEAD):-len(ROSTER_REF_TAIL)]
            if mid.isdigit():
                roster_refs.append((int(mid), sha, ref))
                continue
        for prefix, fam in prefixes:
            if ref.startswith(prefix):
                topic = ref[len(prefix):]
                key = topic.lower()
                if key in families[fam] and families[fam][key][2] != ref:
                    ambig.add((fam, key))
                else:
                    families[fam][key] = (topic, sha, ref)
                break
    for fam, key in sorted(ambig):
        lines.append(f"designer-owed: UNREADABLE ambiguous {fam} refs for {key}")
    verdicts = {k: v for k, v in families["design-verdict"].items() if ("design-verdict", k) not in ambig}
    if not verdicts:
        return write_job(ctx, "designer-owed", lines)
    known = {topic_family(k) for k in verdicts}
    to_fetch = sorted({v[2] for fam in families for k, v in families[fam].items()
                       if topic_family(k) in known and (fam, k) not in ambig})
    rc, _, err = ctx.run(["git", "-C", str(ctx.repo), "fetch", "--no-tags", "--refmap=", "-q", "origin", *to_fetch], ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "designer-owed", lines + [f"designer-owed: UNREADABLE fetch rc={rc}: {_last_err(err, rc)}"])
    candidates = []
    for key in sorted(verdicts):
        orig_topic, vsha, _ = verdicts[key]
        rc, tree_out, err = ctx.run(["git", "-C", str(ctx.repo), "ls-tree", "--name-only", vsha], ctx.repo, ctx.env)
        if rc != 0:
            lines.append(f"designer-owed: UNREADABLE ls-tree {orig_topic} {vsha[:12]} rc={rc}: {_last_err(err, rc)}")
            continue
        entry, why = verdict_entry([ln.strip() for ln in tree_out.splitlines() if ln.strip()])
        if entry is None:
            lines.append(f"designer-owed: UNREADABLE {why} in design-verdict/{orig_topic} {vsha[:12]}")
            continue
        rc, text, err = ctx.run(["git", "-C", str(ctx.repo), "show", f"{vsha}:{entry}"], ctx.repo, ctx.env)
        if rc != 0:
            lines.append(f"designer-owed: UNREADABLE show {orig_topic} {vsha[:12]}:{entry} rc={rc}: {_last_err(err, rc)}")
            continue
        first = (text.splitlines() or [""])[0].strip()
        m = DESIGN_VERDICT_RE.fullmatch(first)
        if not m:
            lines.append(f"designer-owed: UNREADABLE verdict grammar {orig_topic} {vsha[:12]}")
            continue
        kind, rev_sha, tail = m[1], m[2], m[3] or ""
        if kind != "revise" or tail.split()[-1:] == ["seat-refused"]:
            continue
        design = families["design"].get(key)
        if ("design", key) in ambig or ("designer", key) in ambig:
            continue
        if design and design[1] != rev_sha:
            continue
        vct = _commit_time(ctx, vsha)
        if vct is None:
            lines.append(f"designer-owed: UNREADABLE commit time design-verdict/{orig_topic} {vsha[:12]}")
            continue
        disp = families["designer"].get(key)
        if disp and ("designer", key) not in ambig:
            dct = _commit_time(ctx, disp[1])
            if dct is None:
                lines.append(f"designer-owed: UNREADABLE commit time dispatch/designer-{orig_topic} {disp[1][:12]}")
                continue
            if dct >= vct:
                continue
        later = [k for fam in families for k in families[fam] if k != key and topic_family(k) == topic_family(key)
                 and (_commit_time(ctx, families[fam][k][1]) or 0) >= vct]
        if later:  # the topic went on as -r<N>: that revision's own verdict is judged on its own row
            continue
        age = "age unknown" if vct > ctx.now else f"{(ctx.now - vct) / 3600:.1f}h"
        cls = tail.strip() or "-"
        candidates.append((key, f"DESIGNER OWED: {orig_topic} design-verdict/{orig_topic} {vsha[:12]} "
                                f"revise {rev_sha[:12]} {cls} -- no dispatch/designer-{orig_topic} "
                                f"since the verdict ({age})"))
    if candidates:
        closed, rwhy = _closed_topics(ctx, roster_refs)
        if closed is None:
            lines.append(f"designer-owed: UNREADABLE roster {rwhy}")
        else:
            lines.extend(line for key, line in candidates if key not in closed)
    write_job(ctx, "designer-owed", lines)


def pr_unowned(ctx: Ctx) -> None:
    """PR-UNOWNED per open pull request with no live holder (fire ledger, live train log, or skip file; P809)."""
    import glob
    import owed_watch
    import verdict_audit
    got = ctx.need("pr-unowned", "repo", "fire_ledger")
    if got is None:
        return
    repo, fire_path = got[0], Path(got[1])
    try:
        fire_lines = fire_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as e:
        return write_job(ctx, "pr-unowned",
                         [f"pr-unowned: UNREADABLE fire_ledger {fire_path.name}: {e.strerror or e.__class__.__name__}"])
    cut = ctx.now - verdict_audit.HELD_H * 3600
    recent = [ln for ln in fire_lines
              if (w := owed_watch.fire_stamp(ln)) is not None and cut <= w.timestamp() <= ctx.now]
    skip: set[int] = set()
    if ctx.overlay.get("unheld_skip"):
        sp = Path(str(ctx.overlay["unheld_skip"]))
        try:
            skip = verdict_audit.skip_set(sp.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError as e:
            return write_job(ctx, "pr-unowned",
                             [f"pr-unowned: UNREADABLE unheld_skip {sp.name}: {e.strerror or e.__class__.__name__}"])
    trains = ""
    if ctx.overlay.get("train_glob"):
        for path in sorted(glob.glob(str(ctx.overlay["train_glob"]))):
            tp = Path(path)
            try:
                if ctx.now - os.path.getmtime(tp) < verdict_audit.TRAIN_H * 3600:
                    trains += tp.read_text(encoding="utf-8", errors="replace")
            except OSError as e:
                return write_job(ctx, "pr-unowned",
                                 [f"pr-unowned: UNREADABLE train_glob {tp.name}: {e.strerror or e.__class__.__name__}"])
    rc, out, err = ctx.run(
        ["gh", "pr", "list", "--repo", repo, "--state", "open", "--limit", "300",
         "--json", "number,headRefOid,headRefName,title,isDraft"],
        ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "pr-unowned", [f"pr-unowned: UNREADABLE gh pr list rc={rc}: {_last_err(err, rc)}"])
    try:
        prs = json.loads(out)
    except ValueError:
        return write_job(ctx, "pr-unowned", ["pr-unowned: UNREADABLE gh pr list bad JSON"])
    if not isinstance(prs, list):
        return write_job(ctx, "pr-unowned", ["pr-unowned: UNREADABLE gh pr list bad JSON"])
    if len(prs) >= 300:
        return write_job(ctx, "pr-unowned", ["pr-unowned: UNREADABLE gh pr list truncated at 300"])
    bad = [p for p in prs if not (isinstance(p, dict) and isinstance(p.get("number"), int)
                                  and not isinstance(p.get("number"), bool)
                                  and isinstance(p.get("headRefOid"), str)
                                  and isinstance(p.get("headRefName"), str))]
    if bad:
        return write_job(ctx, "pr-unowned", ["pr-unowned: UNREADABLE gh pr list bad PR row"])
    lines = []
    for p in sorted(prs, key=lambda x: x["number"]):
        n, head, br = p["number"], p["headRefOid"], p["headRefName"]
        if n in skip:
            continue
        topic = br.split("/", 1)[-1]
        if any(owed_watch.fire_names(n, [topic], ln) for ln in recent):
            continue
        if re.search(rf"#{n}\b", trains):
            continue
        draft = " (draft)" if p.get("isDraft") else ""
        lines.append(f"PR-UNOWNED #{n} {head[:8]} {br} -- no live holder{draft}")
    write_job(ctx, "pr-unowned", lines)


def carry_keys(text: str) -> list[str]:
    """Candidate finding keys in one unmarked carry text (group ids excluded)."""
    seen: list[str] = []
    for pat in (CARRY_UPPER_KEY, CARRY_ITEM_KEY):
        for m in pat.finditer(text or ""):
            k = m.group(1) if pat.groups else m.group(0)
            if k not in seen:
                seen.append(k)
    return seen


def carry_base_recheck(ctx: Ctx) -> None:
    """Emit each closed-at-base carry once until disposed, pinning the first hit SHA (P846)."""
    import roster_lib
    rc, listed, err = ctx.run(
        ["git", "-C", str(ctx.repo), "ls-tree", "--name-only", roster_lib.MAIN_REF, roster_lib.ROSTERS_DIR + "/"],
        ctx.repo, ctx.env)
    path = roster_lib.newest_roster(listed.split()) if rc == 0 else None
    now = roster_lib.current_round(lambda a: ctx.run(["git", "-C", str(ctx.repo), *a], ctx.repo, ctx.env)[:2]) if path else None
    if now:  # an open round's roster is on its branch, not on main
        path = f"{roster_lib.ROSTERS_DIR}/wave-r{now[0]}-groups.json"
    if rc != 0 or path is None:
        why = _last_err(err, rc) if rc != 0 else "no roster under " + roster_lib.ROSTERS_DIR
        return write_job(ctx, "carry-base-recheck", [f"carry-base-recheck: UNREADABLE ls-tree {why}"])
    rref = "origin/" + roster_lib.round_branch(path)
    rc_rev, _, _ = ctx.run(["git", "-C", str(ctx.repo), "rev-parse", "--verify", "--quiet", rref + "^{commit}"],
                           ctx.repo, ctx.env)
    use_ref = rref if rc_rev == 0 else roster_lib.MAIN_REF
    rc, rtext, err = ctx.run(["git", "-C", str(ctx.repo), "show", f"{use_ref}:{path}"], ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "carry-base-recheck",
                         [f"carry-base-recheck: UNREADABLE roster {use_ref}:{path} rc={rc}: {_last_err(err, rc)}"])
    try:
        roster = json.loads(rtext)
    except ValueError:
        return write_job(ctx, "carry-base-recheck", [f"carry-base-recheck: UNREADABLE roster invalid JSON at {use_ref}:{path}"])
    if not isinstance(roster, dict) or not isinstance(roster.get("groups"), list):
        return write_job(ctx, "carry-base-recheck", [f"carry-base-recheck: UNREADABLE roster bad shape at {use_ref}:{path}"])
    pending: dict[tuple[str, str], None] = {}
    for gid, g in roster_lib.open_groups(roster).items():
        for c in g.get("carry") or ():
            if not isinstance(c, str) or roster_lib.carry_mark(c) is not None:
                continue
            for k in carry_keys(c):
                pending[(gid, k)] = None
    if not pending:
        ctx.remember("carry-base-recheck.json", {}, {})
        return write_job(ctx, "carry-base-recheck", [])
    rc, lout, err = ctx.run(
        ["git", "-C", str(ctx.repo), "log", "-n", str(CARRY_LOG_LIMIT), "--format=%H%x1f%s%x1f%b%x1e", roster_lib.MAIN_REF],
        ctx.repo, ctx.env)
    if rc != 0:
        return write_job(ctx, "carry-base-recheck", [f"carry-base-recheck: UNREADABLE git log rc={rc}: {_last_err(err, rc)}"])
    commits = []
    for rec in lout.split("\x1e"):
        if not rec.strip():
            continue
        sha, sep, msg = rec.partition("\x1f")
        sha = sha.strip()
        if sep and re.fullmatch(r"[0-9a-f]{40}", sha):
            commits.append((sha, msg))
    mem = ctx.memory("carry-base-recheck.json", {})
    if not isinstance(mem, dict):
        mem = {}
    new_mem: dict[str, str] = {}
    lines: list[str] = []
    for gid, key in sorted(pending):
        mk = f"{gid}:{key}"
        hit = mem.get(mk)
        if not (isinstance(hit, str) and HEX12.fullmatch(hit)):
            pat = re.compile(rf"(?<![\w-]){re.escape(key)}(?![\w-])")
            hit = next((sha[:12] for sha, msg in commits if pat.search(msg)), None)
        if hit:
            new_mem[mk] = hit
            lines.append(f"CARRY-CLOSED-CANDIDATE {gid} key={key} hit={hit}")
    ctx.remember("carry-base-recheck.json", new_mem, {})
    write_job(ctx, "carry-base-recheck", lines)


def loop_effect(ctx: Ctx) -> None:
    """loop_effect.py over every scheduled job; a run that says nothing and did not end well is a line, never silence."""
    rc, out, err = ctx.py("tools/audit/seat/loop_effect.py", "check", "--state", str(ctx.state), "--repo", str(ctx.repo))
    lines = [ln for ln in out.splitlines() if ln.startswith("LOOP-EFFECT ")]
    if rc not in (0, 1) or (rc == 1 and not lines):
        lines = [f"LOOP-EFFECT UNREADABLE the check itself rc={rc}: {_last_err(err, rc)}"]
    else:
        atomic(ctx.digest / "state" / "loop-effect.at", f"{int(ctx.now)}\n")
    write_job(ctx, "loop-effect", lines)


RUN = {"tick-digest": tick_digest, "owed-check": owed_check, "roster-drain": roster_drain,
       "postmerge-drain": postmerge_drain,
       "plan-beat": plan_beat, "gantt": gantt, "verdict-audit": verdict_audit, "pulse": pulse, "cancel-sweep": cancel_sweep, "disk": disk,
       "opener": opener, "loop-cwd": loop_cwd, "head-watch": head_watch, "audit-dispatch": audit_dispatch,
       "outside-intake": outside_intake, "cp-owed": cp_owed, "churn": churn, "bottleneck": bottleneck, "scorecard": scorecard,
       "ci-attempt": ci_attempt, "toolchain-promote": toolchain_promote,
       "darwin-selftest": darwin_selftest, "selftest-absorb": selftest_absorb,
       "designer-owed": designer_owed, "pr-unowned": pr_unowned, "carry-base-recheck": carry_base_recheck, "loop-effect": loop_effect}


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        import beat_jobs_selftest  # the cases and mutants live beside this file
        return beat_jobs_selftest.run(Path(__file__), mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("row", choices=(*ROWS, "fold"))
    ap.add_argument("--state", required=True, type=Path)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--overlay", type=Path)
    ap.add_argument("--board", type=Path)
    a = ap.parse_args(argv)
    ctx = Ctx(a.state, a.repo.resolve(), a.overlay, a.board)
    (fold if a.row == "fold" else RUN[a.row])(ctx)
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1:]))
