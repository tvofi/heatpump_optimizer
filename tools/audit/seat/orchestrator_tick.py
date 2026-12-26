#!/usr/bin/env python3
"""The heartbeat's dispatch list: one command, read-only, everything needing a decision.

    python3 tools/audit/seat/orchestrator_tick.py [--repo OWNER/REPO] [--checkout DIR]
        [--queue FILE] [--train-log FILE] [--workers-file FILE]
        [--roster-file PATH | --roster-ref GITREF [--roster-path PATH]]
        [--mandate-id N]
        [--stall-hours H] [--behind-max N] [--only TRAIN,PRS,ETA,WORKERS,PLAN,MAIN,STATE,REPLAN,CARRY]
        [--json]
    python3 tools/audit/seat/orchestrator_tick.py --self-test

The orchestrator's heartbeat runs this every few minutes. It prints a DISPATCH
LIST -- everything on the board that needs a decision or a seat -- from repo
state, read back from the live sources at tick time, never from memory: the
GitHub API for PR/CI/mergeability state, the tree for rows/carries/pins, the
log file for train state. It does NOT act: no pushes, no merges, no closes.
The queue file's verdict/head fields are the orchestrator's MEMORY; the tick's
job is to verify them against reality (each queued PR's actual state and head
is re-read from the API and diffed against the queue's claim). A section whose
read fails is reported UNREADABLE, never silently skipped -- a silent skip is
the stall class this instrument exists to kill.

Sections, each measured:
  TRAIN   is `merge_train.py` alive (pgrep, self excluded); the active queue's
          entries vs merged-into-main (an entry whose PR is already MERGED is
          stale, to drop); the log tail (--train-log, last 5 lines) and its
          sibling .rc; prepr.sh slots (gate-scoping.md's heavy-slot cap).
  PRS     every open PR: the latest check-run per name at its head (transport
          truth: lowercase conclusions, latest-run-wins) as GREEN / RUN / RED;
          a RED in `merge_train.py owed-reds`' set not answered in the body's
          ## Red checks (every RED when that set is unreadable); missing
          delivery row in the three-dot diff; a queue verdict with the head moved past it
          and no carry; DIRTY/BLOCKED mergeable state; ZERO check runs at a
          head (the bot-push shape -- approve_held_runs.sh);
          required contexts absent at the head; twin open PRs at one head
          (the shared-head class); a claim-file touch whose `claims-for:` is
          not VERSION; a head left behind main by more than --behind-max
          merges (recarry cost; the default 25 flags only the badly stale --
          the train recarries the rest itself).
  ETA     landing deviations, three sources by precision: the train beat's
          age vs 2x the watcher heartbeat (wedged-or-dead), required lanes
          pending past 2x the recorded critical-path median
          (tests/ci_budgets.json), and the orchestrator's optional ETAS file
          beside the queue (pr=<n> expected-by=<ISO> note=<text>).
  WORKERS the orchestrator's seats file (JSON: seat, pr, head, dispatched_at,
          agent_kind): liveness judged from the WORK the seat was dispatched
          for -- the PR head moved since dispatch (DONE?) or the head is
          unchanged with no new CI completion since dispatch (STALLED?, after a
          --grace-hours window in which no news is normal -- a PR gate runs
          40-55 m). No PR yet is OK inside --stall-hours and STALLED?
          beyond it.
  PLAN    roster groups not done whose predecessors are all done (newly
          unblocked -- start a fixer; orchestrator.md section 5) and groups blocked,
          naming the blocker. Read through roster_lib, the one schema reader.
  STATE   state-doc staleness, read-only: the handover's updated-for sha vs
          origin/main's tip, and merged PRs since it with no delivery row
          (both merge-subject templates, through delivery_status's collect)
          -- each nonzero names the owed action (`state_docs.py --push`), the
          write itself stays in the per-merge beat.
  REPLAN  detection only, the item names the owed action: queued-stale
          (pinned verdict vs live head), merged entries to prune, repeated
          TRAIN STOPPED at one pr+step, roster groups contested by an open
          PR's files, done resumes whose commit is not in main, owner-gated
          age, and the throughput stall (verdicted green entry, no train,
          main idle) -- "fire the train"; and OWED handoffs, every pass:
          `bus.sh orphans --min-age-h 0`'s STRANDED refs, a PR behind its own
          newer handoff included.
  CARRY   opt-in (`--only CARRY`, weekly and at closure; never in the default
          pass): `carry_audit.py sweep --last N --issues` over origin/main and
          the tick's roster ref; exit 1 is one dispatch line and the sweep's
          unowned lines, anything else without its summary is UNREADABLE.
  MAIN    main's tip sha; any non-green required context (the ruleset re-read
          every tick: never a remembered list); EVERY
          completed-with-failure lane at the tip, required or not, becomes a
          fixer DISPATCH BRIEF (context, job id + error line, suspected class,
          dispatch instruction; bot lanes lead with the ci-autofix rule) --
          a main-side issue the orchestrator cannot resolve in one short turn
          is fixer work, and the orchestrator's duty is routing, not
          diagnosing; the
          mandate read (budget_raise_gate's own mandate_state, the one reader
          -- the newest grammar-matching owner comment on a record issue within
          --mandate-since-days, or exactly --mandate-id); action-pin drift
          (one action pinned at two refs across the workflow set); how far
          the checkout sits behind origin/main.

Mechanical here: train status and stale queues, the ruleset re-read, prepr
slots, the zero-runs stall, latest-per-name with pending not a pass, unblocked
groups (deferred stays deferred), and an ancestor checkout not being current.
Left behind as the orchestrator's judgement, not reportable from tree/API
reads: verdict-bus watching, reviewer-owed dispatch, the 15-minute
worktree-recency rules, post-merge duties, stamps, hold overlays.

API cost, measured: a live full tick made 67 calls at 27 open PRs and 84 at
21 -- roughly two to four calls per open PR (list, body reads, check-runs per
head) plus about a dozen fixed reads (ruleset, mandate, quota, issues,
search) plus one check-run output read per red lane at main's tip, capped
at five. Run it at the orchestrator's five-minute cadence, never in a poll
loop. --only limits which sections run (the mandate and required-context
reads land before PRS and are shared).

Output: the first line is provenance ("BOARD measured from origin/main at
<sha>, <UTC>"); then one line per fact, flagged lines prefixed `-> ` (the
orchestrator acts top-down); `--json` for machine use. Exit 0 unless --self-test fails:
the list is a report, not a gate. The null control (an all-clear board)
prints the empty dispatch list and exits 0.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import fnmatch
import functools
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SELF = "tools/audit/seat/orchestrator_tick.py"
SEAT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEAT))
import gh_read  # noqa: E402  the conditional (ETag) read every instrument shares
ROOT = Path(__file__).resolve().parents[3]
RULESET = "main-protect-checks"
STUCK_FACTOR = 2  # a lane pending past this many critical-path medians is stuck (ETA and WAITING share it)
RECUT_BLOCKED = 3          # the owner's three-round rule: the third blocked verdict owes a re-cut
#: Per merge_train.py (its self-test pins the two equal): under the umbrella
#: the one required context, `gate`, is written by a dispatch too, so nothing
#: is PR-only (R10-CI-LAYOUT P2b).
PR_ONLY: "tuple[str, ...]" = ()
ROW_DIR = "dev/programme/delivery/"
CLAIM_FILES = ("tests/golden/claimed_drift.txt",
               "tests/golden/card_claimed_drift.txt")
#: The stamp is a commented line in the fixture ("# claims-for: <VERSION>",
#: env_drift's own rule) -- read it the way env_drift does, commented or not.
CLAIMS_FOR = re.compile(r"^#?\s*claims-for:\s*(\S+)", re.M)
HANDOVER = "dev/programme/HANDOVER.md"
UPDATED_FOR = re.compile(r"^updated-for:\s*([0-9a-f]{40})", re.M)
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s*"
                    r"(#\d+(?:\s*,\s*#\d+)*)")
#: A negation before the keyword ("does not fix #N", "leaves #N open") is
#: the opposite of a declared close -- the repo's own record documents the
#: class (the closing-keyword traps). Searched in the window since the
#: previous sentence end.
CLOSES_NEGATION = re.compile(r"\b(not|never|leaves?|leave|without|avoid"
                             r"|refrain|instead)\b", re.I)
CODEOWNERS = ".github/CODEOWNERS"
OWNER = "@tvofi"
#: Per-item API caps: a tick must stay cheap steady-state; when an item's
#: candidates exceed the cap it says so and takes the oldest first.
CAP_CLOSES = 10
CAP_REVIEWS = 10
#: The mandate-window warning fires inside this remaining time.
MANDATE_WARN = datetime.timedelta(hours=2)
#: The quota warning fires below this fraction of the hour's core budget.
RATE_FLOOR = 0.2
#: Non-standard conclusions: completed, but neither red nor pending, and
#: they block a merge invisibly (wait-ci's GREEN set does not know them).
NONSTANDARD = ("cancelled", "startup_failure", "timed_out")
#: GitHub's annotation on a run its concurrency group cancelled for a newer one.
SUPERSEDED = re.compile(r"Canceling since a higher priority waiting request for \S+ exists")
#: The mandate citation a review body carries (budget_raise_gate's own shape).
MANDATE_CITE = re.compile(r"\bmandate(?: comment)?:?\s*#?(\d{6,})", re.I)
#: The plan's disposition region (record-check keys on the region, not a row).
PLAN = "dev/programme/plan-2026-09-open-issues.md"
PLAN_REGION = "Delivery-status"
#: The body-treadmill: heads younger than this are not re-take items yet.
BODY_GRACE = datetime.timedelta(hours=1)
CAP_ISSUES = 15
#: OWED-handoff lines printed per pass (the earlier list's cap, kept).
CAP_ORPHANS = 20
# A triage or record batch topic is held by design -- no PR opens until the stamp sweep -- so it sorts after
# every other stranded ref before the cap slice (14 of 20 capped lines were held, hiding 26 others).
HELD_TOPIC = re.compile(r"^ORPHAN (?:triage|record)-\S*batch\S*")
#: The OWED-handoff read. DESIGN CHOICE: no age window. bus.sh's default
#: (--min-age-h 2) spares a ref pushed moments ago as a lane's in-flight push,
#: but a handoff whose body ref exists is complete, and a level line that
#: waits two hours is how #2411's handoff sat unapplied from 19:49Z.
BUS_ORPHANS_ARGV = ("orphans", "--min-age-h", "0")
#: The carry sweep's tool and window (CARRY, finding-propagation.md's sweep).
CARRY_AUDIT = "tools/audit/carry_audit.py"
CARRY_LAST = 20
#: Unowned-finding lines printed per sweep.
CAP_CARRY = 20
#: The policy corpus the tick's own session loaded at start: a merge to any
#: of these leaves every live session acting on stale text.
POLICY_PATHS = ("CLAUDE.md", "AGENTS.md", "dev/governance/rules",
                "dev/governance/roles", "dev/governance/dimensions",
                ".claude/skills/steward",
                ".github/PULL_REQUEST_TEMPLATE.md", ".cursor/rules")
USES = re.compile(r"^\s*-?\s*uses:\s*([\w.-]+/[\w.-]+)@(\S+)", re.M)
NIGHTLY_CLASS = re.compile(r"autofix|record|nightly|closures", re.I)
#: A main-red lane becomes a FIXER DISPATCH BRIEF, required or not: a
#: main-side issue the orchestrator cannot resolve in one short turn is
#: fixer work (root-cause per defect-root-cause.md runs beside the fix,
#: never inside it) -- the tick's brief is the dispatch seed, and the
#: orchestrator's remaining duty is routing, not diagnosing.
BRIEF_CAP = 5
#: P-R11-SELFTEST-ABSORB rung 4: a red on instrument-self-tests' drift step
#: ALONE is selftest-absorb's (tools/audit/seat/selftest_absorb.py), never a
#: fixer's: .github/workflows/selftest-absorb.yml lands the standing pull
#: request on SELFTEST_ABSORB_REF, and the beat row's digest line names what is
#: left (OWED: that pull request still open; RECORD-OWED: a Linux re-record). A hand
#: hotfix measured at one sha is outrun by the merges that add reads, and three
#: were once in flight for one red. Literals are governance.yml's (self-test).
SELFTEST_JOB = "instrument-self-tests"
SELFTEST_DRIFT = "Refuse a self-test read set the committed table misses"
SELFTEST_ABSORB_REF = "handoff/selftest-absorb"
#: The watcher heartbeat the tick assumes; a train beat older than 2x this
#: while the python is alive is the wedged-or-dead suspicion (a beat-age
#: check flags at minute 16 what a 4h wedge sat inside a 5-min poll loop).
HEARTBEAT_SECONDS = 480
CI_BUDGETS = "tests/ci_budgets.json"
BOT_LANE = re.compile(r"autofix|nightly|record", re.I)
ANSI_ESC = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
ERR_LINE = re.compile(r"error|FAILED|refused|fail", re.I)
DEFERRED_STAGES = ("deferred", "refused")
UNBLOCKABLE_STAGES = (None, "", "not-started")
#: The shared actions whose pin the whole lane rides; a pin drift on one of
#: these is the class that reddened a composed proof on a twin SHA.
STATE_ACTIONS = ("actions/checkout", "actions/setup-node", "actions/cache",
                 "actions/upload-artifact", "actions/download-artifact",
                 "github/codeql-action/init", "github/codeql-action/analyze")


def _after(done: "str | None", dispatched) -> bool:
    """True when `done` is after `dispatched`: both instants compared as
    instants (a raw string compare breaks on a non-Z zone offset)."""
    if not done:
        return False
    try:
        return (datetime.datetime.fromisoformat(str(done).replace("Z", "+00:00"))
                > datetime.datetime.fromisoformat(
                    str(dispatched).replace("Z", "+00:00")))
    except ValueError:
        return str(done) > str(dispatched)


def _module(name: str, *candidates: str):
    """Import a production module by its tree path -- never a copy of it
    (fixer.md step 17; tests/README.md: a second reading pins nothing)."""
    p = next((ROOT / c for c in candidates if (ROOT / c).is_file()), None)
    if p is None:
        return None
    spec = importlib.util.spec_from_file_location(name, str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


#: The train's state classifier (R10-FLOW-MAIN-GATE, K15): the one owner of
#: "is this head red", read by MAIN and PRS rather than restated here.
mt = _module("merge_train_tick", "tools/audit/seat/merge_train.py")
#: The CI-priority rule (owner, tvofi 2026-10-28): the one order owed PRs print in.
cpri = _module("ci_priority_tick", "tools/audit/seat/ci_priority.py")
#: The owed-event watch (R11-PRE-STANDING-SCRIPTS): the one owner of the fired-ledger read,
#: "a seat is on it" and FIRE-OWED; the methods below delegate to it.
owatch = _module("owed_watch_tick", "tools/audit/seat/owed_watch.py")
#: The open driver: the one class vocabulary (hotfix, outside or critical, the rest) the OWED handoffs sort by.
odrv = _module("open_driver_tick", "tools/audit/seat/open_driver.py")
#: A paused.json record older than this with no train running is owed (P267).
PAUSED_OWED_MIN = 60


def verdict_kind(line: str, head: str) -> "str | None":
    """'merge' or 'blocked' when the approver verdict line names exactly `head`."""
    m = owatch.FIX_VERDICT.match(line)  # the one verdict-line grammar
    return m.group(1) if m and m.group(2) == head else None


class Tick:
    """One heartbeat. Every read goes through the injected runners, so the
    self-test drives every arm offline against stubbed gh/git/pgrep."""

    def __init__(self, repo: str, checkout: str, queue: "list[str] | str | None" = None,
                 policy_state: str | None = None,
                 train_log: str | None = None, workers_file: str | None = None,
                 roster_file: str | None = None,
                 roster_ref: str | None = None,
                 roster_path: str | None = None,
                 mandate_id: int | None = None, stall_hours: float = 2.0,
                 grace_hours: float = 0.5, behind_max: int = 25,
                 mandate_since_days: int = 14,
                 relay_log: str | None = None, state_dir: str | None = None,
                 bus_state: str | None = None,
                 now: datetime.datetime | None = None,
                 gh=None, git=None, proc=None, bus=None, carry=None,
                 carry_last: int = CARRY_LAST, fired_log: "str | None" = None,
                 payload_dir: "str | None" = None) -> None:
        self.fired_log, self.payload_dir = fired_log, payload_dir
        self.repo, self.checkout = repo, checkout
        self.queues = ([queue] if isinstance(queue, str) else list(queue or []))
        self.policy_state = policy_state
        self.train_log = train_log
        self.workers_file = workers_file
        self.roster_file, self.roster_ref = roster_file, roster_ref
        self.roster_path = roster_path
        self.mandate_id, self.mandate_since_days = mandate_id, mandate_since_days
        self.stall_hours, self.grace_hours = stall_hours, grace_hours
        self.behind_max = behind_max
        # cloud_relay.sh's own default log (#2419): POSTED/OWED lines.
        self.state_dir = state_dir or os.environ.get("HPO_STATE_DIR") or os.path.expanduser("~/.local/state/hpo")
        self.relay_log = relay_log or os.path.join(self.state_dir, "cloud-relay.log")
        # bus.sh's dispatch record (`pr head thread nonce`), REVIEW OWED's "no live dispatch".
        self.bus_state = bus_state or os.environ.get("HPO_BUS_STATE") or os.path.expanduser("~/.zcode/bus")
        self.now = now or datetime.datetime.now(datetime.timezone.utc)
        self._gh, self._git, self._proc, self._bus = gh, git, proc, bus
        self._carry, self.carry_last = carry, carry_last
        self.sections: dict[str, list] = {}
        self.findings: list[dict] = []
        self.api_calls = 0

    # ------------------------------------------------------------- runners
    def gh(self, argv: list[str]) -> tuple[int, str]:
        self.api_calls += 1
        if self._gh is not None:
            return self._gh(argv)
        r = subprocess.run(["gh", *argv], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def conditional(self, path: str) -> tuple[int, str]:
        """The body of the single-page GET at <path>, ETag-conditional and shared with every
        process under the same $HPO_STATE_DIR (`gh_read.conditional_get`, `gh_read.etag_dir`;
        a 304 costs no core call)."""
        return gh_read.conditional_get(lambda argv: self.gh(argv[1:]), path)

    def git(self, argv: list[str]) -> tuple[int, str]:
        if self._git is not None:
            return self._git(argv)
        r = subprocess.run(["git", *argv], cwd=self.checkout,
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def git_read(self, *a: str) -> tuple[int, str]:
        """(rc, stdout) by the approval gate's one reader, never `git`, whose answer has stderr behind it."""
        if self._git is not None:
            return self._git(list(a))
        return _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py").git_reader(self.checkout)(*a)

    def proc(self, pattern: str) -> list[tuple[int, str]]:
        if self._proc is not None:
            return self._proc(pattern)
        r = subprocess.run(["pgrep", "-fl", pattern],
                           capture_output=True, text=True)
        out = []
        for line in r.stdout.splitlines():
            pid, _, cmd = line.partition(" ")
            if pid.isdigit() and int(pid) != os.getpid():
                out.append((int(pid), cmd.strip()))
        return out

    def bus(self) -> "tuple[int, list[str]]":
        """bus.sh orphans' read-only output: pushed handoff refs no open PR
        carries. A subprocess over the tree's own instrument, never a copy.
        (rc, stdout lines): stderr is never data -- a subcommand this tree's
        bus.sh does not know (it lands with a PR) prints usage there. The
        argv is BUS_ORPHANS_ARGV, which the stub receives too."""
        if self._bus is not None:
            return self._bus(list(BUS_ORPHANS_ARGV))
        # BUS-LIMIT overlay: no answer in 15 minutes is one unreadable line, not a pass that never ends
        r = subprocess.run(["timeout", "-k", "5", os.environ.get("HPO_BUS_LIMIT", "900"), "bash", str(SEAT / "bus.sh"), *BUS_ORPHANS_ARGV],
                           cwd=self.checkout, capture_output=True, text=True)
        if r.returncode in (124, 137):
            raise OSError("no answer within its time limit")
        return r.returncode, [l.strip() for l in r.stdout.splitlines()
                              if l.strip()]

    def _roster_ref(self, S: str, rl, announce: bool = True) -> str:
        """The ref this tick reads the roster at: --roster-ref, else
        roster_lib's `default_roster_ref` (O17: the round's roster branch,
        else main) through the tick's own git, its note printed in `S`. One
        answer for PLAN and CARRY."""
        if self.roster_ref:
            return self.roster_ref
        ref, note = rl.default_roster_ref(self.git)
        if note and announce:
            self.line(S, f"roster ref: {note}", flag=note.startswith("WARNING"))
        return ref

    def carry_run(self, argv: list[str]) -> "tuple[int, list[str]]":
        """`carry_audit.py <argv>`, a subprocess over the tree's own tool, never
        a copy: (rc, stdout lines). The stub receives the same argv."""
        if self._carry is not None:
            return self._carry(list(argv))
        r = subprocess.run([sys.executable, "-I", str(ROOT / CARRY_AUDIT), *argv],
                           cwd=self.checkout, capture_output=True, text=True)
        return r.returncode, [l.rstrip() for l in (r.stdout + r.stderr).splitlines()
                              if l.strip()]

    # -------------------------------------------------------------- output
    def line(self, section: str, text: str, flag: bool = False) -> None:
        self.sections.setdefault(section, []).append({"flag": flag, "text": text})
        if flag:
            self.findings.append({"section": section, "text": text})

    def unreadable(self, section: str, what: str, detail: str) -> None:
        self.line(section, f"UNREADABLE: {what} ({detail})", flag=True)

    # ------------------------------------------------------------- helpers
    def check_runs(self, sha: str) -> "list[dict] | None":
        """Every check run at <sha>, one object per line across pages; the
        caller judges them through the train's classifier (`mt`)."""
        path = f"repos/{self.repo}/commits/{sha}/check-runs?per_page=100"
        code, raw = self.conditional(path)
        try:  # one conditional page; a head with more runs than it holds is read in full
            page = json.loads(raw) if code == 0 else None
            if isinstance(page, dict) and page.get("total_count", 0) <= len(page.get("check_runs") or []):
                return list(page.get("check_runs") or [])
        except (ValueError, TypeError):
            pass
        code, raw = self.gh(["api", "--paginate", "--jq", ".check_runs[]", path])
        if code:
            return None
        try:
            return [json.loads(x) for x in raw.splitlines() if x.strip()]
        except ValueError:
            return None

    @staticmethod
    def latest(runs: list[dict]) -> dict:
        return mt.latest_runs(runs)

    def critical_median(self) -> "float | None":
        """The recorded critical-path median in minutes (tests/ci_budgets.json,
        the one measured baseline), or None when unreadable. One reader for the
        ETA lane check and for the WAITING bound below."""
        try:
            return json.loads((Path(self.checkout) / CI_BUDGETS).read_text()
                              ).get("critical_path_minutes") or None
        except (OSError, ValueError):
            return None

    def stuck(self, started, med) -> bool:
        """A lane pending past STUCK_FACTOR x the median: the ETA check's own threshold.
        A null or unparseable `started_at` cannot be bounded, so it reads stuck."""
        try:
            st = datetime.datetime.fromisoformat(str(started).replace("Z", "+00:00"))
        except ValueError:
            return True
        return (self.now - st).total_seconds() / 60 > STUCK_FACTOR * med

    def split_absent(self, absent: list[str], latest: dict) -> "tuple[list[str], list[str]]":
        """(waiting, absent): a required job with no check run yet is only
        ABSENT once nothing at the sha is still in flight. While a run is in
        flight the job may be gated on its `needs` (closures waits on coverage
        in the Tests workflow), and "absent" would send a re-dispatch for work
        that is queued behind a sibling. The wait is bounded by the ETA check's
        threshold: a run in flight past 2x the critical-path median is stuck
        and no longer explains the missing job, and an unreadable median cannot
        bound it, so both read ABSENT."""
        med = self.critical_median()
        live = med is not None and any(
            c.get("status") != "completed"
            and not self.stuck(c.get("started_at"), med)
            for c in latest.values())
        return (list(absent), []) if live else ([], list(absent))

    @staticmethod
    def judge(runs_by_name: dict) -> tuple[list[str], list[str], list[str]]:
        """(green, running, red) over every lane, each by the train's
        run_state: latest-run-wins, pending is not a pass."""
        by = {"green": [], "pending": [], "red": []}
        for n, c in runs_by_name.items():
            by[mt.run_state(c)].append(n)
        return sorted(by["green"]), sorted(by["pending"]), sorted(by["red"])

    def fetch_head(self, head: str) -> bool:
        return self.git(["fetch", "-q", "origin", "main", head])[0] == 0

    def three_dot_files(self, head: str) -> "list[str] | None":
        """The PR's own files: merge-base(main, head) -> head. The three-dot
        diff, never two-dot, which shows main's own newer commits."""
        code, o = self.git(["merge-base", "origin/main", head])
        if code:
            return None
        code, o = self.git(["diff", "--no-renames", "--name-only", o.strip(), head])
        return o.split() if code == 0 else None

    @staticmethod
    def body_section(body: str, heading: str) -> str:
        m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)",
                      body, re.M | re.S)
        return m.group(1) if m else ""

    def _queue(self) -> "list[dict] | None":
        out: list[dict] = []
        for path in self.queues:
            try:
                with open(path, encoding="utf-8") as fh:
                    out.extend(json.load(fh))
            except (OSError, ValueError) as e:
                self.unreadable("TRAIN", f"queue {path}", str(e)[:120])
                return None
        return out

    def _open_numbers(self) -> "set[int] | None":
        """The open pull requests' numbers: one `gh pr list` per tick, shared by
        TRAIN and REPLAN. A queue entry is unmerged only when its PR is in this
        set -- never from a `pulls/<n>` `.state`, which reads `closed` for a
        merged PR and never `merged` (2026-10-18: three merged entries, one
        merged outside the train, were reported as a dead train's queue).
        None: the read failed, and is reported."""
        if getattr(self, "_open_set", False) is not False:
            return self._open_set
        code, o = self.gh(["pr", "list", "--repo", self.repo, "--state", "open",
                           "--limit", "200", "--json", "number"])
        try:
            got = {int(p["number"]) for p in json.loads(o)} if code == 0 else None
        except (ValueError, TypeError, KeyError):
            got = None
        if got is None or len(got) >= 200:
            self.unreadable("TRAIN", "the open pull requests",
                            "200 or more, may be truncated" if got else o.strip()[-100:])
            got = None
        self._open_set = got
        return got

    # -------------------------------------------------------------- TRAIN
    @staticmethod
    def _seat_procs(entries: list, needle: str, python_only: bool) -> list:
        """Real seat processes only: a train runs a python binary (an editor
        or grep naming the script is not a train); and no entry may be the
        parent shell wrapper the launcher leaves behind (each live seat
        otherwise counts twice: the zsh -c parent and the child)."""
        out = []
        for pid, cmd in entries:
            if needle not in cmd or "orchestrator_tick" in cmd or "--self-test" in cmd:
                continue
            if python_only and not re.match(r"\S*python3?\S*\s", cmd):
                continue
            if re.search(r"\b(zsh|bash|sh)\s+-c\b", cmd) or \
                    "shell-snapshots" in cmd:
                continue
            out.append((pid, cmd))
        return out

    def train(self) -> None:
        S = "TRAIN"
        live = self._seat_procs(self.proc("merge_train.py"), "merge_train.py",
                                python_only=True)
        if live:
            self.line(S, f"train alive: pid {live[0][0]} ({len(live)} process(es)); "
                         "it holds every merge -- load nothing else")
            if len(live) > 1:
                self.line(S, f"{len(live)} live merge_train processes -- a merge "
                             "race (two trains interleave); kill all but one",
                          flag=True)
        preprs = self._seat_procs(self.proc("prepr.sh"), "prepr.sh",
                                  python_only=False)
        self.line(S, f"prepr slots: {len(preprs)} running (cap 4)"
                  + ("" if len(preprs) < 4 else " -- do not start a fifth"),
                  flag=len(preprs) >= 4)
        queue, open_ = self._queue(), 0
        if not live:
            self.paused_unresumed(S)
        if queue is not None:
            if not queue:
                self.line(S, "queue empty" if self.queues else "no --queue given")
            # An entry is unmerged only when its PR is OPEN; a set it cannot
            # read counts every entry unmerged, so a dead train is never hidden.
            ok = self._open_numbers() if queue else set()
            stale = [i.get("pr") for i in queue if ok is not None and i.get("pr") not in ok]
            open_ = len(queue) - len(stale)
            if stale:
                self.line(S, "stale queue entries (not OPEN: merged or closed, "
                          "drop them): " + ", ".join("#" + str(p) for p in stale),
                          flag=True)
            if open_:
                self.line(S, f"queue holds {open_} unmerged entr(y/ies)"
                          + ("" if live
                             else " -- train not alive: a dead train; load one or merge"),
                          flag=not live)
        if not live and queue is not None and not open_:
            self.line(S, "no train running (the queue holds no OPEN entry)")
        if not self.train_log:
            self.line(S, "no --train-log given: train state unread")
            return
        try:
            with open(self.train_log, encoding="utf-8", errors="replace") as fh:
                lines = [l.rstrip() for l in fh.readlines() if l.strip()]
        except OSError as e:
            self.unreadable(S, f"train log {self.train_log}", str(e)[:120])
            return
        self.line(S, "log tail: " + " | ".join(lines[-5:]))
        last = lines[-1] if lines else ""
        if "TRAIN STOPPED" in last:
            self.line(S, f"last run stopped: {last}", flag=True)
        rc_path = Path(self.train_log).with_suffix(".rc")
        if rc_path.exists():
            try:
                rc = rc_path.read_text(encoding="utf-8").strip()
            except OSError as e:
                self.unreadable(S, f"rc file {rc_path}", str(e)[:120])
                return
            self.line(S, f"rc: {rc}")
            digits = "".join(ch for ch in rc.split("=")[-1]
                             if ch.isdigit() or ch == "-")
            if digits and int(digits) != 0:
                self.line(S, f"last train exited {digits}", flag=True)

    # ---------------------------------------------------------------- PRS
    def prs(self, required: "list[str] | None") -> None:
        S = "PRS"
        code, o = self.gh(["pr", "list", "--repo", self.repo, "--limit", "200",
                           "--json", "number,headRefOid,headRefName,isDraft,"
                           "mergeStateStatus,reviewDecision,title,createdAt,updatedAt,author,body"])
        if code:
            self.unreadable(S, "open pull requests", o.strip()[-120:])
            return
        try:
            prs = json.loads(o)
        except ValueError as e:
            self.unreadable(S, "open pull requests", str(e)[:120])
            return
        self.line(S, f"{len(prs)} open pull request(s)")
        self._live = {str(p["number"]): p.get("headRefOid") or "" for p in prs}
        queue = self._queue() or []
        verdicts = {int(i["pr"]): i.get("verdict") for i in queue if i.get("pr")}
        by_head: dict[str, list[int]] = {}
        self._files: dict = getattr(self, "_files", {})
        for pr in sorted(prs, key=lambda p: p["number"]):
            n, head = pr["number"], pr.get("headRefOid") or ""
            if head:
                by_head.setdefault(head, []).append(n)
            self._last_files = None
            self.one_pr(S, pr, verdicts.get(n), required)
            self._files[n] = self._last_files
        self.owner_reviews(S, prs)
        self.body_staleness(S, prs)
        self.cap_levels(S, prs)
        self.verdict_levels(S, prs)
        self.owed_levels(S, prs)
        self.relay_owed(S)
        for head, ns in sorted(by_head.items()):
            if len(ns) > 1:
                self.line(S, "twin open PRs at one head "
                          f"{head[:12]}: {', '.join('#' + str(x) for x in ns)}"
                          " (duplicate CI, ambiguous red)", flag=True)

    def cap_levels(self, S: str, prs: list) -> None:
        """Two level lines every pass (tvofi, 2026-10-20, moving 2026-10-18's
        open-PR cap to dispatch): `WIP: N/6 (open PRs M)`, N the roster's
        `in-progress` groups through roster_lib (`pr_cap.py`'s dispatch-gate
        count), M `pr_cap.py`'s counted open pull requests, flagged at or over
        HPO_WIP_CAP -- at the cap a new group is not dispatched, while opening
        and merging are always allowed; and the counted PRs whose three-dot
        diff touches the coordinator, against its cap of 2. A diff one_pr
        could not read leaves the second count a floor: flagged. Then the open
        PRs by class against the machinery slots (`pr_cap.class_line`). A roster or a
        cap it cannot read is UNREADABLE, never a clean zero."""
        cap_mod = _module("pr_cap_tick", "tools/audit/seat/pr_cap.py")
        if cap_mod is None:
            self.unreadable(S, "WIP cap", "tools/audit/seat/pr_cap.py absent")
            return
        counted, cap = cap_mod.counted(prs), cap_mod.wip_cap_from_env()
        if cap is None:
            self.unreadable(S, "WIP cap", f"{cap_mod.WIP_CAP_ENV} is not a positive integer")
        else:
            rl, roster = self._roster(S, announce=False)
            if rl is not None:
                n = len(cap_mod.wip_groups(roster))
                self.line(S, f"WIP: {n}/{cap} (open PRs {len(counted)})"
                          + (" (at the cap: do not dispatch a new group; opening "
                             "and merging are always allowed)" if n >= cap else ""),
                          flag=n >= cap)
        files = getattr(self, "_files", {}) or {}
        hit, unread = cap_mod.coordinator_prs({p["number"]: files.get(p["number"]) for p in counted})
        k, kcap = len(hit), cap_mod.COORDINATOR_CAP
        text = f"coordinator.py PRs: {k}/{kcap}" + (f" ({', '.join('#' + str(x) for x in hit)})" if hit else "")
        if unread:
            text += f"; diff UNREADABLE at {', '.join('#' + str(x) for x in unread)}, so at least {k}"
        self.line(S, text, flag=k > kcap or bool(unread))
        rule, slots = cap_mod.product_rule(), cap_mod.open_slots()
        if rule is None or slots is None:
            self.unreadable(S, "PR classes", "machinery_ratchet.is_product or replan.DEFAULT_CAPS")
        else:
            self.line(S, *cap_mod.class_line(cap_mod.by_class(counted, files, rule), slots))

    def _verdict_authors(self, pw) -> "tuple[set, int] | None":
        """The approver App's identity off app_approve.sh, through
        proof_watch.verdict_allowlist, its one reader; None when unreadable."""
        if pw is None or not hasattr(pw, "verdict_allowlist"):
            return None
        for rel in ("tools/pr/app_approve.sh", "tools/audit/app_approve.sh"):
            got = pw.verdict_allowlist(ROOT / rel)
            if got is not None:
                return got
        return None

    def _handoff_newer(self, branch: str, at: str) -> "bool | None":
        """Is there a handoff/<topic> tip committed after `at`? The topic is the
        branch less `fix/`, then less `-pr` (open_pr.sh's two spellings).
        None: a read failed."""
        t = branch[4:] if branch.startswith("fix/") else branch
        for topic in dict.fromkeys([t, t[:-3] if t.endswith("-pr") else t]):
            code, o = self.git(["ls-remote", "origin", f"refs/heads/handoff/{topic}"])
            if code:
                return None
            sha = o.split()[0] if o.split() else ""
            if not sha:
                continue
            if self.git(["fetch", "-q", "origin", f"refs/heads/handoff/{topic}"])[0]:
                return None
            code, ct = self.git(["log", "-1", "--format=%ct", sha])
            try:
                when = datetime.datetime.fromtimestamp(int(ct.strip()), datetime.timezone.utc)
                return code == 0 and when > datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))
            except ValueError:
                return None
        return False

    def verdict_levels(self, S: str, prs: list) -> None:
        """Level lines every pass, state not events: `ledger.verdict_levels` decides
        each (MERGE-READY, carried or at the head, APPROVAL-OWED, UNLEVELLED,
        BLOCKED-UNFIXED, REVIEW STALLED, REVIEW RETURNED); the tick reads the
        approver App's verdicts, the dispatch record and the refs it asks for.
          CARRIED: #N <head8> from <verdict8>
                                       bus.sh confirm carried the merge verdict at
                                       <verdict8> to the current head (its
                                       `carried` record): the verdict holds it.
        A pending, red or absent check at the head (one_pr's `_unsettled`, no
        second API read) prints no merge level."""
        pw = _module("proof_watch_tick", "tools/audit/seat/proof_watch.py")  # the identity and the grammar
        allow = self._verdict_authors(pw)
        if allow is None:
            self.unreadable(S, "verdict levels", "no VERDICT_AUTHORS in app_approve.sh")
            return
        authors, vid = allow
        self._readback = {}  # {pr: [approver verdict first lines]}, the PRs whose comments were read
        self._verdict_at = {}  # {pr: newest approver verdict created_at}
        lg, dispatched = _module("ledger_tick", "tools/audit/seat/ledger.py"), self._dispatched(S)
        carried, newest = self._carried(S), {}
        for pr in sorted(prs, key=lambda p: p["number"]):
            n, head = pr["number"], pr.get("headRefOid") or ""
            if head and carried.get(str(n), ("", ""))[1] == head:  # mut:carriedline
                self.line(S, f"CARRIED: #{n} {head[:8]} from {carried[str(n)][0][:8]}")
            path = f"repos/{self.repo}/issues/{n}/comments?per_page=100"
            code, o = self.conditional(path)
            try:  # the conditional first page; a full page may have a next one: read them all
                cs = json.loads(o) if code == 0 else None
                if not isinstance(cs, list) or len(cs) >= gh_read.PER_PAGE:
                    code, o = self.gh(["api", "--paginate", "--slurp", path])
                    cs = [c for page in json.loads(o) for c in page] if code == 0 else None
            except (ValueError, TypeError):
                cs = None
            if cs is None:
                self.unreadable(S, f"verdicts on #{n}", o.strip()[-100:])
                continue
            vs = [c for c in cs if (c.get("user") or {}).get("login") in authors
                  and (c.get("user") or {}).get("id") == vid
                  and (c.get("body") or "").startswith("Fix review:")]
            self._readback[str(n)] = [(c.get("body") or "").split("\n", 1)[0].rstrip("\r") for c in vs]
            if vs:
                self._verdict_at[n] = max(c.get("created_at") or "" for c in vs)
                v = max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0))
                newest[str(n)] = ((v.get("body") or "").split("\n", 1)[0].rstrip("\r"), v.get("created_at") or "")
        if lg is not None:
            for kind, a, b in lg.verdict_levels(
                    [p for p in prs if str(p["number"]) in self._readback], self._readback, newest, dispatched or {},
                    pw.parse_verdict, self._reviewer_ref_age, self._probe_ref, self._handoff_newer, self._carries,
                    {n for n, u in getattr(self, "_unsettled", {}).items() if u},
                    {n: mt.stage_answer(got[0], "merge").answer for (n, hd), got in getattr(self, "_ready", {}).items()
                     if got[0] is not None and any(p["number"] == n and p.get("headRefOid") == hd for p in prs)}):
                if kind == "unreadable":
                    self.unreadable(S, a, b)
                else:
                    self.line(S, a, flag=kind == "flag")
        if lg is None:
            self.unreadable(S, "REVIEW OWED", "tools/audit/seat/ledger.py absent")
        elif dispatched is not None:
            rr = _module("record_row_tick", "tools/audit/seat/record_row.py")
            for text in lg.review_owed(prs, self._readback, dispatched, self._carries,
                                       getattr(rr, "RECORD_BRANCH", None),
                                       lg.git_recarry(self.checkout or ".", "origin/main")):
                self.line(S, text, flag=not text.startswith("CARRY:"))
            now = getattr(self, "now", None) or datetime.datetime.now(datetime.timezone.utc)
            for text in lg.record_owed(prs, now):
                self.line(S, text, flag=True)
        now = getattr(self, "now", None) or datetime.datetime.now(datetime.timezone.utc)
        for text in mint_unfired_alerts(self.bus_state, now):
            self.line(S, text, flag=True)

    # ------------------------------------------------------- OWED buckets
    def _parked(self) -> "dict[int, str]":
        """{pr: 'step: why'} for the `PARK #N <step>: <why>` lines after the train log's
        last `STARTED` (the latest run only); the log the TRAIN pass already reads."""
        try:
            with open(self.train_log, encoding="utf-8", errors="replace") as fh:
                lines = [l.rstrip() for l in fh]
        except (OSError, TypeError):
            return {}
        start = max((i for i, l in enumerate(lines) if "STARTED" in l), default=-1)
        out = {}
        for l in lines[start + 1:]:
            m = re.search(r"\bPARK #(\d+) (\S+?): (.*)$", l)
            if m:
                out[int(m.group(1))] = f"{m.group(2)}: {m.group(3)}"
        return out

    def _heads(self) -> "dict[str, str] | None":
        """One `ls-remote` over the handoff families: {ref: sha}; None when it fails."""
        if getattr(self, "_handoff_heads", False) is not False:
            return self._handoff_heads
        got = {}
        for fam in ("handoff", "handoff-wip", "handoff-body"):
            code, o = self.git(["ls-remote", "origin", f"refs/heads/{fam}/*"])
            if code:
                got = None
                break
            for l in o.splitlines():
                f = l.split()
                if len(f) == 2:
                    got[f[1].removeprefix("refs/heads/")] = f[0]
        self._handoff_heads = got
        return got

    def _age_min(self, ref: str, sha: str) -> "int | None":
        """Minutes since `sha` (the tip of `ref`) was committed; None: a read failed."""
        if self.git(["fetch", "-q", "origin", f"refs/heads/{ref}"])[0]:
            return None
        code, ct = self.git(["log", "-1", "--format=%ct", sha])
        try:
            return int((self.now.timestamp() - int(ct.strip())) // 60) if code == 0 else None
        except ValueError:
            return None

    def _fired(self) -> "list[tuple]":
        """[(utc or None, line)] for each FIRED line of the dispatch seat's ledger (owed_watch.fired)."""
        return owatch.fired(self.fired_log)

    def _disposed(self, ref: str, sha: str) -> bool:
        """The obligations ledger holds a disposition for `ref` at exactly `sha` (an older sha
        owes still). An unreadable ledger disposes nothing; the design-build pass names it."""
        if getattr(self, "_disp", None) is None:
            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
            try:
                self._disp = lg.dispositions(Path(self.relay_log).parent)
            except lg.Unreadable:
                self._disp = {}
        return self._disp.get(ref, ("",))[0] == sha

    def _blocked_md(self, sha: str) -> "str | None":
        """BLOCKED.md at a handoff-wip tip, None when the tip holds none (or the read failed)."""
        code, text = self.git(["show", f"{sha}:BLOCKED.md"])
        return text if code == 0 else None

    def _seat_on(self, n: int, topics: list, heads: dict, kinds=("handoff-wip", "handoff", "handoff-body")) -> bool:
        """owed_watch.seat_on over this tick's ledger, clock and git reads."""
        return owatch.seat_on(n, topics, heads, self._fired(), self.now, self._age_min, self._blocked_md, kinds)

    @staticmethod
    def _topics(branch: str) -> list:
        t = branch[4:] if branch.startswith("fix/") else branch
        return list(dict.fromkeys([t, t[:-3] if t.endswith("-pr") else t]))

    def owed_levels(self, S: str, prs: list) -> None:
        """Every open pull request this pass can read in exactly one bucket (a draft, a PR with
        no head, the record branch and one whose comments were not read are counted on the
        count line's `not bucketed:` tail instead), from data the pass already read
        (head, checks, mergeable state, the --queue file, the train log, the verdict
        comments) plus git refs; no new GitHub call. Buckets: train | verdict-pending |
        fixer-round | waiting-on #M | owed | verdicted (MERGE-READY and its levels own it)
        | review-owed (REVIEW OWED owns it). `owed` prints one `OWED <kind> #N <head12>
        <reason>` line (kinds in ledger.KINDS, derived each pass, so a moved head closes
        it), hotfix groups' PRs first, then accepted outside groups' and the critical-path
        groups' as one rank, by number (`roster_lib.dispatch_rank`; owner rulings tvofi
        2026-11-07, triage P420, and 2026-11-08), then the rest, then one count line."""
        heads = self._heads()
        if heads is None:
            self.unreadable(S, "owed buckets", "git ls-remote of the handoff refs failed")
            return
        queue = {int(i["pr"]): i.get("verdict") for i in (self._queue() or []) if i.get("pr")}
        parked = self._parked()
        readback = getattr(self, "_readback", {}) or {}
        dispatched = self._dispatched(S) or set()
        rl, roster = self._roster(S, announce=False)
        crit = (set(rl.critical_path(roster)) if rl is not None else set()) if roster else set()
        files = getattr(self, "_files", {}) or {}
        open_n = {p["number"]: p for p in prs}
        counts: dict = {}
        skipped: dict = {}
        owed: list = []
        rr = _module("record_row_tick", "tools/audit/seat/record_row.py")
        record = getattr(rr, "RECORD_BRANCH", None)
        for pr in sorted(prs, key=lambda p: p["number"]):
            n, head = pr["number"], pr.get("headRefOid") or ""
            branch = pr.get("headRefName") or ""
            why = ("draft" if pr.get("isDraft") else "no head" if not head else "record branch"
                   if branch == record else "comments unread" if str(n) not in readback else "")
            if why:
                skipped[why] = skipped.get(why, 0) + 1
                continue
            topics, lines = self._topics(branch), readback[str(n)]
            last = lines[-1] if lines else ""
            ms = (pr.get("mergeStateStatus") or "").upper()
            bucket, reason, kind = self._bucket(n, head, pr, topics, lines, last, ms, queue, parked,
                                                dispatched, heads, files, open_n, roster, rl)
            counts[bucket] = counts.get(bucket, 0) + 1
            if bucket == "unreadable":
                self.unreadable(S, "owed buckets", f"#{n}: {reason}")
            if bucket == "owed":
                # A fork head's branch is no group's; the roster's resume.pr maps it
                # (as merge_train._roster_group does).
                group = (rl.group_for_branch(roster, branch) or rl.group_for_pr(roster, n)) if rl is not None and roster else None
                rank = self._owed_rank(rl, roster, crit, group, files.get(n))
                owed.append((rank, n, f"OWED {kind} #{n} {head[:12]} {reason}"))
        for _, _, text in sorted(owed):
            self.line(S, text, flag=True)
        self.line(S, "buckets: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none")
                  + ("; not bucketed: " + ", ".join(f"{k} {v}" for k, v in sorted(skipped.items()))
                     if skipped else ""))
        self.payloads(S)
        self.blocked_stops(S, heads)

    def _owed_rank(self, rl, roster, crit, group, files) -> tuple:
        """ci_priority.rank of an owed PR: the one CI-priority order (cp/hotfix/outside, then
        production or a major saving, then the rest), each group's mapping read from the roster.
        An unread roster or setting ranks last, as before."""
        last = (99, 0, 0, 0, 0)
        if cpri is None or rl is None or not roster:
            return last
        try:
            setting = cpri.load_setting()
        except cpri.SettingError as e:
            self.unreadable("OWED", "ci_priority setting", str(e)[:120])
            return last
        prod = any(str(f).startswith("custom_components/") for f in files or [])
        return cpri.rank(group, {rl.norm_group(str(c)) for c in crit}, roster, setting,
                         touches_production=prod)

    def paused_unresumed(self, S: str) -> None:
        """`paused.json` beside the train's state (ci_pause.py) holding a record older than
        PAUSED_OWED_MIN while no train runs: that PR's CI is paused and nothing will resume it."""
        dirs = {os.path.dirname(os.path.abspath(q)) for q in self.queues}
        if self.train_log:
            dirs.add(os.path.dirname(os.path.abspath(self.train_log)))
        for d in sorted(dirs):
            path = os.path.join(d, "paused.json")
            try:
                with open(path, encoding="utf-8") as fh:
                    recs = json.load(fh)
            except FileNotFoundError:
                continue
            except (OSError, ValueError) as e:
                self.unreadable(S, f"paused record {path}", str(e)[:120])
                continue
            for r in recs if isinstance(recs, list) else []:
                try:
                    age = (self.now.timestamp() - float(r["paused_at"])) / 60
                except (KeyError, TypeError, ValueError):
                    self.unreadable(S, f"paused record {path}", "a record without a numeric paused_at")
                    continue
                if age > PAUSED_OWED_MIN:
                    self.line(S, f"OWED paused-ci #{r.get('pr')} {str(r.get('head') or '')[:12]} "
                                 f"paused CI never resumed ({int(age)} min, runs {r.get('run_ids')}, "
                                 f"no train running)", flag=True)

    def _dispatch_newer(self, topic: str, sha: str) -> "bool | None":
        """A `dispatch/fixer-<topic>` tip committed after the handoff-wip tip `sha`; None: a read failed."""
        ref = f"refs/heads/dispatch/fixer-{topic}"
        code, o = self.git(["ls-remote", "origin", ref])
        if code:
            return None
        d = o.split()[0] if o.split() else ""
        if not d:
            return False
        if self.git(["fetch", "-q", "origin", ref])[0]:
            return None
        times = []
        for x in (d, sha):
            c, ct = self.git(["log", "-1", "--format=%ct", x])
            try:
                times.append(int(ct.strip()) if c == 0 else None)
            except ValueError:
                times.append(None)
        return None if None in times else times[0] > times[1]

    def blocked_stops(self, S: str, heads: dict) -> None:
        """A fixer stopped on a question: a handoff-wip/<topic> tip holding BLOCKED.md, with no
        dispatch/fixer-<topic> newer than it and no ledger disposition at its sha, owes an answer."""
        for key in sorted(heads):
            if not key.startswith("handoff-wip/"):
                continue
            topic, sha = key[len("handoff-wip/"):], heads[key]
            text = self._blocked_md(sha)
            if text is None or self._disposed(f"refs/heads/{key}", sha):  # mut:blockeddisp
                continue
            newer = self._dispatch_newer(topic, sha)
            if newer is None:
                self.unreadable(S, "blocked stops", f"{topic}: git read of the dispatch ref failed")
                continue
            if newer:  # mut:blockednewer
                continue
            q = next((l.strip() for l in text.splitlines() if l.strip().lower().startswith("question")), "no Question line")
            self.line(S, f"OWED blocked-stop {topic} {sha[:12]} {q}", flag=True)

    def _bucket(self, n, head, pr, topics, lines, last, ms, queue, parked, dispatched, heads, files,
                open_n, roster, rl):
        """(bucket, reason, kind) for one open PR; the first arm that holds wins."""
        if n in parked:
            return "owed", f"train-parked {parked[n]}", "train-parked"
        v = queue.get(n)
        if v and (v == head or self.git(["merge-base", "--is-ancestor", v, head])[0] == 0):
            return "train", "", ""
        m = owatch.FIX_VERDICT.match(last)
        if m and m.group(1) == "merge" and m.group(2) != head and self._carries(m.group(2), head):  # mut:carriedverdict
            return "verdicted", "", ""  # P657: the head only main-remerges a merge-verdicted head
        blocked = sum(1 for l in lines if l.startswith("Fix review: blocked "))
        if blocked >= RECUT_BLOCKED and "## Re-cut" not in (pr.get("body") or ""):
            return "owed", f"{blocked} blocked verdicts, head is not a re-cut or a split", "recut"
        topic = next((t for t in topics if f"handoff/{t}" in heads), None)
        body = next((t for t in topics if f"handoff-body/{t}" in heads), None)
        if topic and body:
            body_age = self._age_min(f"handoff-body/{body}", heads[f"handoff-body/{body}"])
            code, ct = self.git(["log", "-1", "--format=%ct", head])
            try:
                head_age = int((self.now.timestamp() - int(ct.strip())) // 60) if code == 0 else None
            except ValueError:
                head_age = None
            in_head = self.git(["merge-base", "--is-ancestor", heads[f"handoff/{topic}"], head])[0] == 0
            disposed = self._disposed(f"refs/heads/handoff-body/{body}", heads[f"handoff-body/{body}"])  # mut:bodydisp
            if (body_age is not None and head_age is not None and body_age < head_age and in_head
                    and not disposed
                    and not self._seat_on(n, topics, heads, kinds=("handoff-wip", "handoff"))):
                return "owed", f"handoff-body/{body} is newer than the head, repair done and unapplied", "body-ahead"
        if verdict_kind(last, head) == "blocked":
            newer = self._handoff_newer(pr.get("headRefName") or "", self._verdict_at.get(n) or "")
            if newer is None:
                return "unreadable", "git read of the handoff ref failed", ""
            if newer:
                return "fixer-round", "", ""
            at =self._verdict_at.get(n)
            try:
                age_h = (self.now - datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))).total_seconds() / 3600
            except (ValueError, AttributeError):
                return "fixer-round", "", ""
            if age_h >= self.stall_hours:
                return "owed", f"blocked at head, no repair in {age_h:.0f}h", "fixer-round"
            return "fixer-round", "", ""
        if verdict_kind(last, head) == "merge":
            return "verdicted", "", ""
        if (str(n), head) in dispatched:
            return "verdict-pending", "", ""
        mine = {f for f in (files.get(n) or []) if not f.startswith(ROW_DIR) and f not in CLAIM_FILES}
        for m, other in sorted(open_n.items()):
            if m < n and mine & {f for f in (files.get(m) or []) if not f.startswith(ROW_DIR)}:
                return "waiting-on", f"#{m}", ""
        if rl is not None and roster:
            g = rl.group_for_branch(roster, pr.get("headRefName") or "")
            grp = next((x for x in roster.get("groups", []) if x.get("group") == g), None)
            for a in (grp or {}).get("after") or []:
                for m, other in open_n.items():
                    if rl.group_for_branch(roster, other.get("headRefName") or "") == a:
                        return "waiting-on", f"#{m}", ""
        if ms == "DIRTY":
            return "owed", "DIRTY, no repair under way", "dirty"
        if getattr(self, "_red", {}).get(n) and not self._seat_on(n, topics, heads):
            return "owed", f"red {','.join(self._red[n])}, no verdict at head, no seat on it", "red-unowned"
        return "review-owed", "", ""

    def payloads(self, S: str) -> None:
        """FIRE-OWED (owed_watch.fire_owed): a rendered payload past its grace that no FIRED line names."""
        if not self.payload_dir:
            return
        for text in owatch.fire_owed(self.payload_dir, self._fired(), self.now):
            self.line(S, text, flag=True)

    def _reviewer_ref_age(self, n: int) -> "int | None":
        """Minutes since the tip of `dispatch/reviewer-rev-<n>` (cloud_dispatch.py's
        dispatch_ref, re-pushed per dispatch) was committed; git only, never a
        cloud run log (P280). A missing ref is 0, so it never reads as stalled;
        None: a read failed."""
        ref = f"refs/heads/dispatch/reviewer-rev-{n}"
        code, o = self.git(["ls-remote", "origin", ref])
        if code:
            return None
        sha = o.split()[0] if o.split() else ""
        if not sha:
            return 0
        if self.git(["fetch", "-q", "origin", ref])[0]:
            return None
        code, ct = self.git(["log", "-1", "--format=%ct", sha])
        try:
            now = self.now
            return max(0, int((now.timestamp() - int(ct.strip())) // 60)) if code == 0 else None
        except ValueError:
            return None

    def _carries(self, verdict: str, head: str) -> bool:
        """The carry predicate REVIEW OWED, the verdict levels and the buckets ask: `app_approve.sh
        --carry`, the train's, over a fresh main, run once per (verdict, head) per pass; a fetch that
        fails carries nothing, so the head stays owed."""
        memo = self.__dict__.setdefault("_carry_memo", {})
        if (verdict, head) not in memo:  # mut:carrymemo
            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
            memo[(verdict, head)] = not self.git(["fetch", "-q", "origin", "main", verdict, head])[0] and \
                lg.app_approve_carries(self.checkout or ".", "origin/main")(verdict, head)
        return memo[(verdict, head)]

    def _probe_ref(self, n: int, nonce8: str) -> "str | None":
        """The tip of probe/rev-<n>-<nonce8>, the returned review the relay holds; '' when absent,
        None when the read failed (one git read, asked only for a stalled PR)."""
        code, o = self.git(["ls-remote", "origin", f"refs/heads/probe/rev-{n}-{nonce8}"])
        return None if code else (o.split()[0] if o.split() else "")

    def _carried(self, S: str) -> dict:
        """{pr: (verdict head, carried head)}, the newest of bus.sh's automatic carries per pull
        request (`<bus>/carried`, `<pr> <verdict head> <carried head> <utc>`); a missing record is
        none, an unreadable one UNREADABLE and none."""
        try:
            with open(os.path.join(self.bus_state, "carried"), encoding="utf-8") as fh:
                return {l.split()[0]: tuple(l.split()[1:3]) for l in fh if len(l.split()) >= 3}
        except FileNotFoundError:
            return {}
        except OSError as e:
            self.unreadable(S, "bus carry record (CARRIED)", str(e)[:100])
            return {}

    def _dispatched(self, S: str) -> "set | None":
        """{(pr, head): nonce} from bus.sh's dispatch record (`<pr> <head> <kind> <nonce>`, the
        newest row per pair; '' with no nonce column); a missing record is no dispatch yet, an
        unreadable one UNREADABLE (None)."""
        try:
            with open(os.path.join(self.bus_state, "dispatched"), encoding="utf-8") as fh:
                return {tuple(f[:2]): (f[3] if len(f) > 3 else "") for f in map(str.split, fh) if len(f) >= 2}
        except FileNotFoundError:
            return {}
        except OSError as e:
            self.unreadable(S, "bus dispatch record (REVIEW OWED)", str(e)[:100])
            return None

    def last_opening(self, S: str) -> "float | None":
        """Epoch of the newest pull request opened from a fix/ or handoff/ branch, any state
        (the arrival key of `ledger.escalate`); None, reported, when the listing is unreadable."""
        code, o = self.gh(["pr", "list", "--repo", self.repo, "--state", "all", "--limit", "30",
                           "--json", "headRefName,createdAt"])
        try:
            if code:
                raise ValueError(o.strip()[-100:])
            ts = [datetime.datetime.fromisoformat(p["createdAt"].replace("Z", "+00:00")).timestamp()
                  for p in json.loads(o) if p["headRefName"].startswith(("fix/", "handoff/"))]
        except (ValueError, KeyError, TypeError) as e:
            self.unreadable(S, "newest pull-request opening (handoff aging keys on age alone)", str(e)[:100])
            return None
        return max(ts) if ts else None

    def relay_owed(self, S: str) -> None:
        """`OWED: <line>` every pass for what the obligations ledger holds open
        (`ledger.py`, the one schema; R10-ORCH-LEDGER). The relay's DERIVED
        levels are `<log>.level`, which every relay pass rewrites, each line
        printed as is; a line of no ledger kind is REFUSED, never printed as an
        obligation. Its `handoff-no-pr` lines escalate through
        `ledger.escalate` under HPO_LEDGER_AGING: DISPATCH oldest first, then an
        OWNER FLAG. The EVENTS are the ledger's events.tsv folded against this
        pass's reads -- the open PRs' heads and their read-back verdicts -- so a
        moved or closed PR and a posted verdict close them, and the relay's
        POSTED claim does not (K17 4b). With no store yet the log's still-open
        OWED lines are folded in memory, the migration's import; the tick never
        writes it. A missing store is no relay yet; an unreadable one UNREADABLE."""
        lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
        if lg is None:
            self.unreadable(S, "obligations ledger", "tools/audit/seat/ledger.py absent")
            return
        try:
            with open(self.relay_log + ".level", encoding="utf-8", errors="replace") as fh:
                level = [r.strip() for r in fh if r.startswith("OWED ")]
        except FileNotFoundError:
            level = []
            try:
                with open(self.relay_log, encoding="utf-8", errors="replace") as fh:
                    n = sum(1 for r in fh if r.startswith("OWED ") and " handoff-no-pr " in r)
            except OSError:
                n = 0
            if n > 0:
                self.line(S, f"GAP: {self.relay_log} holds {n} handoff-no-pr OWED line(s) but "
                             f"{self.relay_log}.level does not exist: the relay has not published its level",
                          flag=True)
        except OSError as e:
            level = []
            self.unreadable(S, "cloud-relay level", str(e)[:100])
        read: list = []  # the roster, read once and only for a line that escalates or refusals to rank

        def roster():
            if not read:
                read.append(self._roster(S, announce=False) if hasattr(self, "_roster") else (None, None))
            return read[0]

        def rank(n):  # ci_priority's order of the PR a probe/rev-<N> refusal names (critical path first)
            rl, rost = roster()
            return self._owed_rank(rl, rost, rl.critical_path(rost) if rl else (), rl.group_for_pr(rost, n) if rl else None, None)
        for row in lg.refused_order(level, rank):
            f = row.split()
            if len(f) > 2 and f[2] in lg.KINDS:
                self.line(S, f"OWED: {row}", flag=True)
            else:
                self.line(S, f"REFUSED: a level line of no ledger kind: {row}", flag=True)
        try:
            aging = lg.parse_aging(os.environ.get(lg.AGING_ENV))
        except lg.Refused as e:
            aging = None
            self.unreadable(S, "handoff aging", str(e))
        def group_of(t):
            rl, rost = roster()
            return rl.group_for_branch(rost, f"handoff/{t}") if rl else None
        last_open = self.last_opening(S) if aging and any(" handoff-no-pr " in r for r in level) else None
        for text in lg.escalate(level, getattr(self, "now", None) or datetime.datetime.now(datetime.timezone.utc),
                                aging, group_of, last_open):
            self.line(S, text, flag=True)
        home = Path(self.relay_log).parent
        try:
            rows = lg.events(home, self.relay_log)
        except lg.Unreadable as e:
            self.unreadable(S, "obligations ledger", str(e)[:100])
            return
        if not rows and not (home / lg.EVENTS).exists() and not os.path.exists(self.relay_log):
            self.line(S, "obligations ledger: none yet (no OWED to report)")
        open_, closed = lg.fold(rows, getattr(self, "_live", None), getattr(self, "_readback", None))
        for ob in open_:
            self.line(S, f"OWED: {lg.render(ob)}", flag=True)
        if closed:
            self.line(S, "obligations ledger: closed this pass "
                      + " ".join(f"{k}={v}" for k, v in sorted(closed.items())))

    def _train(self):
        """merge_train's Train over this tick's gh and git, one per pass, main's tip read once (`_main_at`)."""
        if "_mt" not in self.__dict__:
            def run(argv, cwd=None, stdin=None):
                if argv[:1] == ["gh"]:
                    return self.gh(argv[1:])
                return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
            self._mt = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None,
                                git_read=self.git_read)
            tip = getattr(self, "_main_sha", "")  # the pass's own read; MAIN re-reads these runs as a 304
            self._main_at = functools.cache(lambda: self._mt.main_reading(self.check_runs(tip) if mt.is_sha(tip) else None))
        return self._mt

    def _classify_reading(self, head: str, runs: list, req: list) -> tuple:
        """merge_train's `classify_at` where no stage is judged (main's tip, the stall listing); unread: raw `classify`."""
        try:
            return self._train().classify_at(head, runs, req)
        except (mt.Stop, OSError, ValueError):
            return mt.classify(self.latest(runs or []), req, mt.FINAL)

    def _readiness(self, pr: dict, runs: list, req: list) -> tuple:
        """`Train.readiness_facts` at <pr>'s head over one_pr's runs and list row (R11-INSTR-head-readiness
        part E), the review and merge readers' one gathering, memoised per (pull request, head) apart from
        `_carries`': (head_ready.Facts | None, classify state, pending, red), the body read through this pass's
        memo; an unfetched head or a failed read is no Facts, `_classify_reading`'s state."""
        key, memo = (pr["number"], pr.get("headRefOid") or ""), self.__dict__.setdefault("_ready", {})
        if key in memo:
            return memo[key]
        red = any(mt.run_state(c) == "red" for c in self.latest(runs).values())
        try:
            got = None if red and self.git(["fetch", "-q", "origin", key[1]])[0] else \
                self._train().readiness_facts(key[1], key[0], runs, req, pr, self._main_at, lambda n: self._body(n)[0])
        except (mt.Stop, OSError, ValueError):
            got = None
        memo[key] = got or (None, *self._classify_reading(key[1], runs, req))
        return memo[key]

    def _body(self, n: int) -> tuple:
        """#<n>'s body, read once per pass: (body, "") or (None, why) unreadable."""
        memo = self.__dict__.setdefault("_bodies", {})
        if n not in memo:
            code, o = self.gh(["pr", "view", str(n), "--repo", self.repo, "--json", "body", "--jq", ".body"])
            memo[n] = (None, o.strip()[-100:]) if code else (o, "")
        return memo[n]

    def one_pr(self, S: str, pr: dict, verdict: "str | None",
               required: "list[str] | None") -> None:
        n, head = pr["number"], pr.get("headRefOid") or ""
        runs = self.check_runs(head)
        self._unsettled = getattr(self, "_unsettled", {})
        req = (getattr(self, "_req_pr", None) or required) if required is not None else None
        got = self._readiness(pr, runs, req) if runs and req is not None else None  # the one gathering
        if runs is None:
            self.unreadable(S, f"check runs at #{n}", "api read failed")
            run, red = [], []
            self._unsettled[n] = True
        else:
            latest = self.latest(runs)
            _, run, red = self.judge(latest)
            self._unsettled[n] = bool(run or red or not runs)
            self.__dict__.setdefault("_red", {})[n] = [] if got and got[1] != "red" else list(red)  # classify keeps
            if not runs:
                self.line(S, f"#{n}: ZERO check runs at head (the bot-push "
                             "shape: run approve_held_runs.sh, not a fixer)",
                          flag=True)
            elif required is not None:
                absent = [r for r in required
                          if r not in latest and r not in PR_ONLY]
                waiting, absent = self.split_absent(absent, latest)
                if waiting:
                    self.line(S, f"#{n}: required contexts not started yet "
                                 f"(WAITING on needs; a run is in flight): "
                                 f"{', '.join(waiting)}")
                if absent:
                    self.line(S, f"#{n}: required contexts ABSENT at head: "
                                 f"{', '.join(absent)} (settled? re-dispatch)",
                              flag=True)
        if run and runs:
            lat = self.latest(runs)
            self.__dict__.setdefault("_pending", {}).update({(n, nm): (lat[nm].get("started_at"), head) for nm in run})
        ans = mt.stage_answer(got[0], "review") if got and got[0] else None
        if red and got:
            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
            text = lg.review_level(n, head, got[0], ans, got[3], run) if lg else None
            if text or lg is None:
                self.line(S, text or "UNREADABLE: review level (tools/audit/seat/ledger.py absent)", flag=True)
        if red:  # judged from `latest`, read above
            for name in red:
                if (latest.get(name, {}).get("conclusion") or "") in NONSTANDARD:
                    self.line(S, f"#{n}: rerun {name} on PR #{n} "
                                 f"({latest[name]['conclusion']}) -- not red, "
                                 "not pending, but it blocks the merge "
                                 "invisibly", flag=True)
        # GREEN is `classify_at`'s reading over the required contexts (P436's barrier;
        # carry 2): every lane concluded green also reads WAIT while a required one has no run.
        reading = got if not run and not red else None
        waits = ans.waits if ans is not None and ans.answer == "pending" else reading[2] if reading else ()
        # RED names only the reds classify keeps (`_red`); a gate red it defers
        # (WAIT beside a busy run) reads RUN, never RED (carry 1 (i)).
        kept = self._red.get(n, red) if runs is not None else red
        busy = run + [r for r in red if r not in kept]
        state = (f"RUN:{','.join(busy)}" if busy else f"RED:{','.join(kept)}" if kept else
                 "GREEN" if reading is not None and reading[1] == "green" and not waits else
                 f"WAIT:{','.join(waits)}" if reading is not None else "UNJUDGED")
        self.line(S, f"#{n} [{pr.get('headRefName')}] {state}")
        # Only a red in the set `merge_train.py owed-reds` prints is owed an
        # answer (defect-root-cause.md); an unreadable set keeps every red.
        owed = mt.judged(mt.gating_names(req)) if req is not None else red
        owed_red = [r for r in red if r in owed]
        if owed_red:
            body, why = self._body(n)
            if body is None:
                self.unreadable(S, f"body of #{n}", why)
            else:
                missing = [r for r in owed_red if r not in self.body_section(body, "Red checks")]
                if missing:
                    self.line(S, f"#{n}: RED unanswered in ## Red checks: "
                                 f"{', '.join(missing)}", flag=True)
        ms = (pr.get("mergeStateStatus") or "").upper()
        if ms == "BLOCKED":
            self.line(S, f"#{n}: mergeable state {ms}", flag=True)
        if not self.fetch_head(head):
            self.unreadable(S, f"fetch of #{n}'s head", "git fetch failed")
            return
        if ms == "DIRTY":
            # K15 (c): the conflicted files first, then the repair they owe.
            files = mt.conflicts(lambda argv: self.git(argv[1:]), "origin/main", head)
            self.line(S, f"#{n}: mergeable state DIRTY -- " + (
                mt.dirty_repair(files, CLAIM_FILES) if files else
                "git merge-tree reads it clean against origin/main: re-read "
                "GitHub's state" if files == [] else
                "git merge-tree could not answer: name the conflicted files "
                "before any repair"), flag=True)
        files = self.three_dot_files(head)
        self._last_files = files
        if files is None:
            self.unreadable(S, f"three-dot diff of #{n}", "git read failed")
        else:
            if not any(f.startswith(ROW_DIR) and f.endswith(".md") for f in files):
                self.line(S, f"#{n}: no delivery row in its three-dot diff",
                          flag=True)
            touched = [f for f in files if f in CLAIM_FILES]
            if touched:
                self.claims(S, n, head, touched)
            code, o = self.git(["rev-list", "--count", f"{head}..origin/main"])
            if code == 0 and o.strip().isdigit() and int(o) > self.behind_max:
                self.line(S, f"#{n}: {o.strip()} commits behind main "
                             "(recarry due before it can merge)", flag=True)
        if verdict and verdict != head:
            code, _ = self.git(["merge-base", "--is-ancestor", verdict, head])
            if code != 0:
                self.line(S, f"#{n}: head moved past the queue's verdict "
                             f"{verdict[:12]} with no carry (re-review or "
                             "re-verdict)", flag=True)
            else:
                self.line(S, f"#{n}: head is verdict {verdict[:12]} plus "
                             "automatic merges (carry is re-checked at merge)")

    def body_staleness(self, S: str, prs: list[dict]) -> None:
        """The body treadmill: a head that moved after the PR's last update.
        One batched GraphQL read for every open PR's updatedAt -- the any-event
        time, an honest PROXY for the body edit (a label-only event between
        the body edit and the head push weakens the signal, never invents it);
        the head commit dates come from the local object db. Heads younger
        than an hour are skipped (the reviewer is still settling)."""
        if not prs:
            return
        owner, name = self.repo.split("/", 1)
        aliases = " ".join(f"p{p['number']}: pullRequest(number: {p['number']})"
                           "{{updatedAt}}" for p in prs[:50])
        code, o = self.gh(["api", "graphql", "-f",
                           "query=query{repository(owner:\"" + owner
                           + "\",name:\"" + name + "\"){" + aliases + "}}"])
        body_at: dict[int, str] = {}
        if code == 0:
            try:
                data = json.loads(o)["data"]["repository"]
                body_at = {int(k[1:]): v.get("updatedAt")
                           for k, v in data.items() if v}
            except (ValueError, KeyError, AttributeError):
                body_at = {}
        head_date: dict[str, str] = {}
        for pr in prs:
            n, head = pr["number"], pr.get("headRefOid") or ""
            at = body_at.get(n)
            if not at:
                continue
            if head not in head_date:
                code2, o2 = self.git(["show", "-s", "--format=%cI", head])
                head_date[head] = o2.strip() if code2 == 0 else ""
            when = head_date[head]
            if not when or when <= at:
                continue
            try:
                age = self.now - datetime.datetime.fromisoformat(
                    when.replace("Z", "+00:00"))
            except ValueError:
                continue
            if age < BODY_GRACE:
                continue
            code3, o3 = self.git(["rev-list", "--count",
                                  f"--since={at}", head])
            k = o3.strip() if code3 == 0 and o3.strip().isdigit() else "?"
            self.line(S, f"#{n}: re-take the body (the head moved {k} "
                         "commit(s) past the PR's last update -- the body-edit "
                         "time is proxied by updatedAt, any PR event)",
                      flag=True)

    def owner_reviews(self, S: str, prs: list[dict]) -> None:
        """Stale owner review: on every open CODE-OWNED PR, the latest tvofi
        APPROVED review's commit_id vs the live head -- a stale one stopped
        the train at approval. Cap {CAP_REVIEWS}, oldest first; a PR whose
        diff is not code-owned costs nothing."""
        lines = self.codeowners()
        if lines is None:
            self.unreadable(S, "CODEOWNERS at origin/main", "git show failed")
            return
        checked, fetched = 0, False
        for pr in sorted(prs, key=lambda p: p.get("createdAt") or ""):
            n, head = pr["number"], pr.get("headRefOid") or ""
            files = (self._files or {}).get(n)
            if files is None or not self.is_code_owned(files, lines):
                continue
            if checked >= CAP_REVIEWS:
                self.line(S, f"owner-review check capped at {CAP_REVIEWS} "
                             "code-owned PRs (oldest first); the rest unchecked "
                             "this tick")
                return
            checked += 1
            code, o = self.gh(["api", f"repos/{self.repo}/pulls/{n}/reviews"])
            if code:
                self.unreadable(S, f"reviews of #{n}", o.strip()[-80:])
                continue
            try:
                reviews = json.loads(o)
            except ValueError:
                self.unreadable(S, f"reviews of #{n}", "bad json")
                continue
            mine = [r for r in reviews
                    if (r.get("user") or {}).get("login") == OWNER[1:]
                    and r.get("state") == "APPROVED"
                    and r.get("commit_id")]
            if not mine:
                self.line(S, f"#{n}: code-owned with no {OWNER} review at any "
                             "head (the approval the ruleset requires is owed)",
                          flag=True)
                continue
            last = mine[-1]
            try:  # the gates' one rule for a review on another commit
                # against an old main a merge of the new one reads as edited
                fetched = fetched or self.git(["fetch", "-q", "origin", "main"])[0] == 0
                g = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py")
                ok, why = g.approval_carries(last["commit_id"], head, "origin/main", self.git_read)
            except Exception as e:  # fail closed: an unread carry is none
                ok, why = False, f"the carry could not be read ({type(e).__name__})"
            if not ok:
                self.line(S, f"#{n}: stale {OWNER} review (at "
                             f"{last['commit_id'][:12]}, head {head[:12]}) -- "
                             f"re-point the owner review at the head: {why}", flag=True)
            live = getattr(self, "_mandate_live", None)
            m = MANDATE_CITE.search(last.get("body") or "")
            if live and m and int(m.group(1)) != int(live):
                self.line(S, f"#{n}: owner review cites mandate {m.group(1)}, "
                             f"not the in-force mandate {live} -- it approves "
                             "nothing; re-post the review citing the "
                             "in-force mandate", flag=True)

    def codeowners(self) -> "list | None":
        code, o = self.git(["show", f"origin/main:{CODEOWNERS}"])
        if code:
            return None
        out = []
        for line in o.splitlines():
            line = line.split("#")[0].strip()
            if not line:
                continue
            parts = line.split()
            out.append((parts[0], parts[1:]))
        return out

    @staticmethod
    def is_code_owned(files: list[str], lines: list) -> bool:
        """Last-matching-pattern-wins, CODEOWNERS' own rule; a pattern with no
        owner or an owner list without the pinned owner leaves the file not
        code-owned. Directory patterns are prefixes; the rest are fnmatch."""
        for f in files or []:
            hit = None
            for pat, owners in lines:
                p = pat.lstrip("/")
                if (pat.endswith("/") and f.startswith(p)) or fnmatch.fnmatch(f, p):
                    hit = owners
            if hit and any(o.startswith(OWNER) for o in hit):
                return True
        return False

    def claims(self, S: str, n: int, head: str, touched: list[str]) -> None:
        """A branch claiming nothing leaves both claim files byte-identical;
        one that touches a claim file must stamp `claims-for:` == VERSION
        (rule 3; VERSION is untouched in branches, rule 4)."""
        try:
            version = (Path(self.checkout) / "VERSION").read_text().strip()
        except OSError as e:
            self.unreadable(S, "VERSION", str(e)[:80])
            return
        for f in touched:
            code, o = self.git(["show", f"{head}:{f}"])
            if code:
                self.unreadable(S, f"{f} at #{n}'s head", "git show failed")
                continue
            m = CLAIMS_FOR.search(o)
            got = m.group(1) if m else "(no claims-for: line)"
            if got != version:
                self.line(S, f"#{n}: {f} claims-for {got} != VERSION {version} "
                             "(stale claim stamp)", flag=True)
            else:
                self.line(S, f"#{n}: claims drift in {f} stamped for VERSION")

    # ------------------------------------------------------------- WORKERS
    def workers(self) -> None:
        S = "WORKERS"
        if not self.workers_file:
            return
        try:
            with open(self.workers_file, encoding="utf-8") as fh:
                workers = json.load(fh)
        except (OSError, ValueError) as e:
            self.unreadable(S, f"workers file {self.workers_file}", str(e)[:120])
            return
        if not workers:
            self.line(S, "no workers dispatched")
        for w in workers:
            self.one_worker(S, w)

    def one_worker(self, S: str, w: dict) -> None:
        seat = w.get("seat") or "?"
        pr, head = w.get("pr"), w.get("head")
        try:
            at = datetime.datetime.fromisoformat(
                str(w.get("dispatched_at", "")).replace("Z", "+00:00"))
        except ValueError:
            self.line(S, f"{seat}: UNREADABLE dispatched_at "
                         f"{w.get('dispatched_at')!r}", flag=True)
            return
        hours = (self.now - at).total_seconds() / 3600.0
        tail = f"({hours:.1f}h since dispatch)"
        if not pr:
            if hours > self.stall_hours:
                self.line(S, f"{seat}: STALLED? no PR pushed after "
                             f"{self.stall_hours}h {tail}", flag=True)
            else:
                self.line(S, f"{seat}: OK (no PR yet, inside stall window) {tail}")
            return
        code, o = self.gh(["api", f"repos/{self.repo}/pulls/{pr}",
                           "--jq", ".head.sha"])
        if code:
            self.unreadable(S, f"head of worker {seat}'s #{pr}", o.strip()[-100:])
            return
        cur = o.strip()
        if head and cur != head:
            self.line(S, f"{seat}: DONE? #{pr}'s head moved since dispatch {tail}",
                      flag=True)
            return
        runs = self.check_runs(cur)
        if runs is None:
            self.unreadable(S, f"check runs at worker {seat}'s #{pr}",
                            "api read failed")
            return
        new_ci = [c.get("name") for c in runs
                  if _after(c.get("completed_at"), w.get("dispatched_at"))]
        if new_ci:
            self.line(S, f"{seat}: OK (CI completed at #{pr}'s head since "
                         f"dispatch: {len(new_ci)} run(s)) {tail}")
        elif hours <= self.grace_hours:
            self.line(S, f"{seat}: OK (recently dispatched, inside the "
                         f"{self.grace_hours}h CI grace) {tail}")
        else:
            self.line(S, f"{seat}: STALLED? head unchanged and no new CI "
                         f"completion since dispatch {tail}", flag=True)

    def _roster(self, S: str, announce: bool = True):
        """The roster through roster_lib, the one schema reader; (rl, roster)
        or (None, None) with the UNREADABLE line already reported.

        `announce=False` for a second reader in the same pass (PRS's WIP line):
        the roster's location is PLAN's fact, printed once there, while a read
        that fails is still reported by the section that needed it."""
        rl = _module("roster_lib_tick", "tools/audit/seat/roster_lib.py")
        if rl is None:
            self.unreadable(S, "roster", "roster_lib.py not found in the tree")
            return None, None
        if self.roster_file:
            try:
                roster = rl.load_roster_file(self.roster_file)
            except (OSError, ValueError) as e:
                self.unreadable(S, f"roster file {self.roster_file}", str(e)[:120])
                return None, None
        else:
            # WHICH roster is roster_lib's answer (newest_roster over the
            # ref's tree, or --roster-path); only the git reads are the
            # tick's, so the self-test drives them through the stub. A fixed
            # round-9 path read round 9's groups at a round-10 ref, whose
            # tree carries both rosters (R10-TICK b).
            # WHICH REF is roster_lib's too (O17): the round's roster
            # branch, else main, through the tick's own git.
            ref = self._roster_ref(S, rl, announce)
            path = self.roster_path
            if not path:
                code, o = self.git(["ls-tree", "--name-only", ref,
                                    rl.ROSTERS_DIR + "/"])
                path = None if code else rl.newest_roster(o.split())
                if path is None:
                    self.unreadable(S, f"roster at {ref}",
                                    o.strip()[-120:] if code else
                                    f"no {rl.ROSTERS_DIR}/wave-r<N>-groups.json")
                    return None, None
            code, o = self.git(["show", f"{ref}:{path}"])
            if code:
                self.unreadable(S, f"roster at {ref}:{path}", o.strip()[-120:])
                return None, None
            try:
                roster = json.loads(o)
            except ValueError as e:
                self.unreadable(S, f"roster at {ref}:{path}", str(e)[:120])
                return None, None
            if announce:
                self.line(S, f"roster {ref}:{path}")
        return rl, roster

    # ---------------------------------------------------------------- PLAN
    def plan(self) -> None:
        S = "PLAN"
        rl, roster = self._roster(S)
        if rl is None:
            return
        groups = rl.groups_of(roster)
        open_g = rl.open_groups(roster)
        self.line(S, f"{len(open_g)} open group(s) of {len(groups)}")
        self.outside_chain_idle(S, rl, roster)
        owed = self.undispatched(S, rl, roster)
        seats = self._seats(S, rl, roster, "undispatched groups") if owed is not None else {}
        for gid, g in groups.items():
            stage = (g.get("resume") or {}).get("stage")
            # roster_lib closes refused and deferred groups (is_open is
            # False), yet the tick still reports them: they stay deferred.
            if gid not in open_g and stage not in DEFERRED_STAGES:
                continue
            blockers = [a for a in (g.get("after") or []) if a in groups and rl.gates(groups[a])]
            if stage in DEFERRED_STAGES or g.get("deferred") or g.get("refused"):
                self.line(S, f"{gid}: deferred/refused (stage {stage}) -- "
                             "stays deferred")
            elif blockers:
                self.line(S, f"{gid}: blocked by {', '.join(blockers)} "
                             f"(stage {stage})")
            elif stage in UNBLOCKABLE_STAGES:
                if gid not in (owed or ()) and gid not in seats:  # UNDISPATCHED names it, or a seat is on it
                    self.line(S, f"{gid}: UNBLOCKED, not started -- start a fixer "
                                 f"on {rl.branch_of(g)}", flag=True)
            else:
                self.line(S, f"{gid}: in progress (stage {stage})")
        self.design_builds(S, rl, roster)
        self.designs_owed(S, rl, roster)

    def undispatched(self, S: str, rl, roster: dict):
        """`UNDISPATCHED:[ CP] <group> <age>`, decided by owed_watch.undispatched over this
        pass's one seat listing (dispatch/fixer-<topic>, handoff/<topic>, handoff-wip/<topic>).
        Returns those groups, or None when the listing failed (UNREADABLE, never an empty list)."""
        seats = self._seats(S, rl, roster, "undispatched groups")
        if seats is None:
            return None
        critical = set(rl.critical_path(roster))
        owed = owatch.undispatched(rl.groups_of(roster), rl.open_groups(roster), seats,
                                   self._commit_at, self._merged_at, self.now)
        for gid, hours in owed.items():
            self.line(S, f"UNDISPATCHED:{' CP' if gid in critical else ''} {gid} {hours:.1f}h -- no dispatch, "
                         "handoff or handoff-wip ref since its gate opened; dispatch the next part", flag=True)
        return owed

    def _opener_last(self, od: Path, topic: str) -> str:
        """` -- opener last: <log line>` (open_driver's own open-driver.log, its newest
        line naming `topic`) and ` -- STUCK after <n>` from fails.json; empty when the
        opener has no state or never touched the topic. Read, never written."""
        try:
            with open(od / "open-driver.log", "rb") as fh:
                fh.seek(0, 2)
                fh.seek(max(0, fh.tell() - 262144))
                last = [x for x in fh.read().decode("utf-8", "replace").splitlines() if f" {topic} " in x or x.endswith(f" {topic}")]
        except OSError:
            last = []
        try:
            fails = [f for k, f in json.loads((od / "fails.json").read_text()).items() if k.split()[0] == topic]
        except (OSError, ValueError, IndexError, AttributeError):
            fails = []
        stuck = f" -- STUCK after {max(f.get('n', 0) for f in fails)}" if any(f.get("n", 0) >= 3 for f in fails) else ""
        return (f" -- opener last: {last[-1]}" if last else "") + stuck

    def _seats(self, S: str, rl, roster: dict, what: str):
        """owed_watch.seats_of over owed_watch.SEAT_REFS, one ls-remote a pass; None (after the
        UNREADABLE line) when it fails, never an empty map."""
        if getattr(self, "_seat_ls", None) is None:  # one listing per pass, however many levels ask
            self._seat_ls = self.git(["ls-remote", "origin", *owatch.SEAT_REFS])
        code, o = self._seat_ls
        if code:
            return self.unreadable(S, what, o.strip()[-100:])
        return owatch.seats_of(o, lambda b: rl.group_for_branch(roster, b))

    def outside_chain_idle(self, S: str, rl, roster: dict) -> None:
        """`OUTSIDE-CHAIN-IDLE <G> (#issue): <path> idle <h>h`, flagged: an open
        `source: outside` group G, each `after` edge walked transitively over
        the groups that still gate (roster_lib.gates), prints one line per
        deepest group of a blocking path that no seat ref (owed_watch.SEAT_REFS) has
        moved inside owed_watch.SEAT_WINDOW_MIN. A path ending in a live seat prints
        nothing; an unreadable ref listing is UNREADABLE, never a clean chain."""
        groups, open_g = rl.groups_of(roster), rl.open_groups(roster)
        outside = [g for g in open_g if open_g[g].get("source") == "outside"]
        seats = self._seats(S, rl, roster, "outside chains") if outside else {}
        if seats is None:
            return
        window = datetime.timedelta(minutes=owatch.SEAT_WINDOW_MIN)

        def idle(gid):
            at = [self._commit_at("origin/" + r) for r in seats.get(gid, [])]
            if any(a is None or self.now - a <= window for a in at):
                return None  # a live seat, or a ref whose time cannot be read: not provably idle
            return (self.now - max(a for a in at if a)).total_seconds() / 3600.0 if at else float("inf")

        for gid in outside:
            deepest, stack = {}, [[gid]]
            while stack:
                path = stack.pop()
                up = [a for a in groups[path[-1]].get("after") or []
                      if a in groups and a not in path and a in open_g and rl.gates(groups[a])]
                if up:
                    stack += [path + [a] for a in sorted(up, reverse=True)]
                else:
                    deepest.setdefault(path[-1], path)
            for last, path in sorted(deepest.items()):
                h = idle(last)
                if h is not None:
                    issues = open_g[gid].get("issues") or ["?"]
                    self.line(S, f"OUTSIDE-CHAIN-IDLE {gid} (#{str(issues[0]).lstrip('#')}): {' <- '.join(path)} idle "
                                 f"{'with no seat ref' if h == float('inf') else f'{h:.1f}h'}", flag=True)

    def _commit_at(self, ref):
        """The committer instant of `ref`, or None (no ref, or unreadable)."""
        code, o = self.git(["log", "-1", "--format=%cI", ref]) if ref else (1, "")
        try:
            return None if code else datetime.datetime.fromisoformat(o.strip().replace("Z", "+00:00"))
        except ValueError:
            return None

    def _merged_at(self, pr):
        code, o = self.gh(["api", f"repos/{self.repo}/pulls/{pr}", "--jq", ".merged_at"])
        try:
            return None if code else datetime.datetime.fromisoformat(o.strip().replace("Z", "+00:00"))
        except ValueError:
            return None

    def designs_owed(self, S: str, rl, roster: dict) -> None:
        """`DESIGN OWED:` an eligible group (size L or XL, decision 0014) whose
        every `after` group is done or dispatched, still undispatched itself,
        with no `design/<group>` ref: the designer starts when the last
        predecessor dispatches, not when it merges. The line names the age
        since that dispatch and a `CP` mark when the group is on the roster
        critical path (`roster_lib.critical_path`). A failed ref read is
        UNREADABLE, never an empty owed list."""
        code, o = self.git(["ls-remote", "origin", "refs/heads/design/*"])
        if code:
            self.unreadable(S, "designs owed", o.strip()[-100:])
            return
        have = {l.split()[1][len("refs/heads/design/"):].lower() for l in o.splitlines()
                if len(l.split()) >= 2 and l.split()[1].startswith("refs/heads/design/")}
        groups, open_g = rl.groups_of(roster), rl.open_groups(roster)
        critical = set(rl.critical_path(roster))
        for gid, g in groups.items():
            stage = (g.get("resume") or {}).get("stage")
            if gid not in open_g or not rl.needs_design(g) or gid.lower() in have:
                continue
            if stage not in UNBLOCKABLE_STAGES + ("design",):
                continue  # already past the design step
            if any(a in open_g and ((groups[a].get("resume") or {}).get("stage") in UNBLOCKABLE_STAGES)
                   for a in (g.get("after") or []) if a in groups):
                continue  # a predecessor is not dispatched yet
            cp = " CP" if gid in critical else ""
            self.line(S, f"DESIGN OWED:{cp} {gid} (size {g.get('size')}) -- last predecessor dispatched "
                         f"{self._dispatch_age(rl, groups, g)}, no design/{gid}; dispatch the designer",
                      flag=True)

    def _dispatch_age(self, rl, groups: dict, g: dict) -> str:
        """The age of the newest predecessor dispatch, read from the committer
        date of `origin/dispatch/fixer-<topic>` (the roster keeps no dispatch
        instant); `age unknown` when no predecessor's dispatch ref is readable
        and `n/a` for a group with no predecessor."""
        preds = [groups[a] for a in (g.get("after") or []) if a in groups]
        if not preds:
            return "(no predecessor)"
        ages = []
        for p in preds:
            topic = rl.branch_of(p).split("/", 1)[-1]
            code, o = self.git(["log", "-1", "--format=%cI", f"origin/dispatch/fixer-{topic}"])
            try:
                if code:
                    raise ValueError(o)
                ages.append(self.now - datetime.datetime.fromisoformat(o.strip()))
            except ValueError:
                continue
        if not ages:
            return "(age unknown)"
        return f"{int(min(ages).total_seconds() // 3600)}h ago"

    def design_builds(self, S: str, rl, roster: dict) -> None:
        """`DESIGN-BUILD:` every pass for an approved design whose roster group
        has no build dispatched (ledger kind `design-build`, the round-10
        orphaned-handoff RCA's section 5.5): `design-verdict/<g>`'s verdict.md
        reads `Design review: approve <sha>` at `design/<g>`'s tip. The verdict
        and design refs are read over git; a read that fails is UNREADABLE."""
        lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
        code, o = self.git(["ls-remote", "origin", "refs/heads/design/*", "refs/heads/design-verdict/*",
                            "refs/heads/dispatch/design-reviewer-*"])
        if lg is None or code:
            self.unreadable(S, "approved designs", "ledger.py absent" if lg is None else o.strip()[-100:])
            return
        designs, verdicts, reviewers, names = {}, {}, {}, {}
        for sha, ref in (l.split()[:2] for l in o.splitlines() if len(l.split()) >= 2):
            for prefix, into in (("refs/heads/design-verdict/", verdicts), ("refs/heads/design/", designs),
                                 ("refs/heads/dispatch/design-reviewer-", reviewers)):
                if ref.startswith(prefix):
                    into[ref[len(prefix):].lower()] = sha
                    names[(prefix, ref[len(prefix):].lower())] = ref
                    break
        if verdicts and self.git(["fetch", "-q", "origin", *(names[("refs/heads/design-verdict/", t)]
                                                            for t in verdicts)])[0]:
            self.unreadable(S, "approved designs", "could not fetch the design-verdict refs")
            return
        firsts = {}
        for t, sha in verdicts.items():
            code, text = self.git(["show", f"{sha}:verdict.md"])
            if code:
                self.unreadable(S, f"design verdict {t}", text.strip()[-100:])
                continue
            firsts[t] = (sha, (text.splitlines() or [""])[0])

        def stage_of(t):
            gid = rl.group_for_branch(roster, f"design/{t}")
            return gid, ((rl.groups_of(roster).get(gid) or {}).get("resume") or {}).get("stage") if gid else None
        try:
            disp = lg.dispositions(Path(self.relay_log).parent)
        except lg.Unreadable as e:
            self.unreadable(S, "obligations ledger", str(e)[:100])
            return
        for text in lg.design_builds(firsts, designs, stage_of, disp):
            self.line(S, text, flag=True)
        self.design_reviews_owed(S, rl, roster, lg, (designs, reviewers, firsts, disp), names)

    def design_reviews_owed(self, S: str, rl, roster: dict, lg, seen: tuple, names: dict) -> None:
        """`DESIGN-REVIEW OWED:` every pass (ledger.design_reviews_owed): the
        design tips and design-reviewer dispatch tips are fetched once for their
        committer times; a failed read is UNREADABLE, never an empty list."""
        designs, reviewers, firsts, disp = seen
        if not designs:
            return
        refs = [names[("refs/heads/design/", t)] for t in designs] \
            + [names[("refs/heads/dispatch/design-reviewer-", t)] for t in reviewers]
        if self.git(["fetch", "-q", "origin", *refs])[0]:
            return self.unreadable(S, "design reviews owed", "could not fetch the design refs")
        times = {}
        for sha in {*designs.values(), *reviewers.values()}:
            code, o = self.git(["log", "-1", "--format=%ct", sha])
            if code or not o.strip().isdigit():
                return self.unreadable(S, "design reviews owed", f"no commit time for {sha[:12]}")
            times[sha] = int(o.strip())
        groups, open_g = rl.groups_of(roster), rl.open_groups(roster)

        def stage_of(t):
            gid = rl.group_for_branch(roster, f"design/{t}")
            if gid not in open_g:
                return gid, "closed"
            return gid, (groups[gid].get("resume") or {}).get("stage")
        for text in lg.design_reviews_owed(designs, firsts, {t: times[s] for t, s in designs.items()},
                                           {t: times[s] for t, s in reviewers.items()}, stage_of, disp,
                                           self.now.timestamp(), set(rl.critical_path(roster))):
            self.line(S, text, flag=True)

    # ---------------------------------------------------------------- MAIN
    def main(self) -> None:
        S = "MAIN"  # the pass's own read of the tip when run() made one (the PRS gathering's too)
        code, o = (0, self._main_sha) if getattr(self, "_main_sha", "") else self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
        tip = o.strip() if code == 0 else ""
        if not tip:
            self.unreadable(S, "main's tip", o.strip()[-120:] or "api read failed")
            return
        req = self.required(S)
        runs = self.check_runs(tip)
        if runs is None:
            self.unreadable(S, f"check runs at main {tip[:12]}", "api read failed")
        else:
            latest = self.latest(runs)
            green, _, red = self.judge(latest)
            # A unit's red is a REQUIRED red once the ruleset is [gate]: the
            # classes below read gate_required too (DESIGN-P2 9, item 11).
            gating = mt.gating_names(req) or []
            sup = [n for n in red
                   if n not in gating and self.superseded(latest[n])]
            if sup:
                red = [n for n in red if n not in sup]
                self.line(S, f"main {tip[:12]}: superseded, not red (GitHub "
                             "cancelled each for a newer run in its own "
                             f"concurrency group): {', '.join(sup)}")
            if req is not None:
                absent = [r for r in req if r not in latest and r not in PR_ONLY]
                waiting, absent = self.split_absent(absent, latest)
                if waiting:
                    self.line(S, f"main {tip[:12]}: required contexts not "
                                 "started yet (WAITING on needs; a run is in "
                                 f"flight): {', '.join(waiting)}")
                if absent:
                    self.line(S, f"main {tip[:12]}: required contexts ABSENT: "
                                 f"{', '.join(absent)}", flag=True)
                req_bad = self._classify_reading(tip, runs or [], req)[2]
            else:
                req_bad = red
            if req_bad:
                self.line(S, f"main {tip[:12]}: REQUIRED not green: "
                             f"{', '.join(req_bad)} -- a red main admits nothing",
                          flag=True)
            else:
                self.line(S, f"main {tip[:12]} green "
                             f"({len(green)} context(s) concluded green)")
            nightly = [n for n in red
                       if n not in gating and NIGHTLY_CLASS.search(n)]
            if nightly:
                self.line(S, f"main {tip[:12]}: non-required red (nightly/record "
                             f"class): {', '.join(nightly)}", flag=True)
            for i, name in enumerate(red):
                if i >= BRIEF_CAP:
                    self.line(S, f"dispatch briefs capped at {BRIEF_CAP} red "
                                 "lanes this tick; the rest are owed", flag=True)
                    break
                self.line(S, self.red_brief(name, latest.get(name, {})),
                          flag=True)
        self.mandate(S)
        self.pins(S)
        self.policy_drift(S)
        code, o = self.gh(["api", "rate_limit", "--jq", ".resources.core"])
        if code == 0:
            try:
                core = json.loads(o)
                remaining, limit = int(core.get("remaining", 0)), int(core.get("limit", 1))
            except (ValueError, TypeError):
                remaining, limit = 0, 1
            if limit and remaining < RATE_FLOOR * limit:
                self.line(S, f"API quota low: {remaining}/{limit} remaining this "
                             "hour -- the 5-min poll discipline degrades next",
                          flag=True)
        code, o = self.git(["rev-list", "--count", "HEAD..origin/main"])
        if code == 0 and o.strip().isdigit() and int(o) > 0:
            self.line(S, f"checkout is {o.strip()} commit(s) behind origin/main "
                         "(an ancestor checkout is not current)", flag=True)
        elif code != 0:
            self.unreadable(S, "checkout staleness", o.strip()[-80:])

    def superseded(self, cr: dict) -> bool:
        """True when GitHub cancelled this run for a newer one in its own
        concurrency group -- its annotation is GitHub's record of why. A
        workflow_run follower of a PR head attaches to main's tip, and one
        with cancel-in-progress is cancelled so by
        design: its successor's conclusion is the status, and counting it red
        sent a fixer after main for a run that never had a runner. Any other
        cancellation, or an annotation list the API did not return, is red;
        main() never asks for a required context, whose tip then has no
        verdict at all."""
        if cr.get("conclusion") != "cancelled" or not cr.get("id"):
            return False
        code, o = self.gh(["api", f"repos/{self.repo}/check-runs/{cr['id']}/annotations"])
        try:
            notes = json.loads(o) if code == 0 else []
        except ValueError:
            return False
        return isinstance(notes, list) and any(
            isinstance(a, dict) and SUPERSEDED.match(a.get("message") or "")
            for a in notes)

    def policy_drift(self, S: str) -> None:
        """The newest commit on main touching any policy path, remembered in
        a one-line state file beside the queue: when it moved since the last
        tick, every live session is acting on the copy it loaded at start --
        re-read the changed policy files before the next owner-facing claim.
        One git log per tick; the state file is the tick's only write, and it
        lives outside the repo."""
        code, o = self.git(["log", "-1", "--format=%H %ct %s", "origin/main",
                            "--", *POLICY_PATHS])
        if code or not o.strip():
            self.unreadable(S, "the policy corpus's newest commit",
                            o.strip()[-80:])
            return
        sha, ct, subject = (o.strip().split(" ", 2) + ["", ""])[:3]
        prev = None
        if self.policy_state and Path(self.policy_state).exists():
            try:
                prev = Path(self.policy_state).read_text().strip() or None
            except OSError:
                prev = None
        if prev is not None and prev != sha:
            self.line(S, f"policy corpus moved at {sha[:12]} ({subject}): "
                         "re-read the changed policy files from fresh "
                         "origin/main before your next owner-facing claim "
                         "or verdict", flag=True)
        elif prev is None:
            self.line(S, f"policy corpus at {sha[:12]} (first tick: baseline "
                         "recorded)")
        else:
            self.line(S, f"policy corpus unchanged at {sha[:12]}")
        if self.policy_state:
            try:
                Path(self.policy_state).write_text(sha + "\n")
            except OSError as e:
                self.unreadable(S, "policy state file", str(e)[:80])

    def required(self, S: str) -> "list[str] | None":
        """The ruleset's required contexts, re-read every tick (never a
        remembered list); merge_train.required's own route. One
        read per tick: MAIN and PRS share it."""
        if getattr(self, "_req", None) is not None:
            return self._req
        ok, params = gh_read.ruleset_checks(lambda argv: self.gh(argv[1:]), self.repo, RULESET)
        every = sorted(gh_read.required_contexts(params))
        names = sorted(set(every) - set(PR_ONLY))
        if ok and names:
            self.line(S, f"required contexts ({RULESET}): "
                         f"{len(names)} read live")
            self._req = names
            # A pull request's head also carries PR_ONLY (K15 (d)).
            self._req_pr = every
            return names
        self.unreadable(S, "required contexts",
                        f"ruleset {RULESET} could not be read; "
                        "required-absence arms skipped, never guessed")
        return None

    def absorb_hold(self, name: str, cid) -> "str | None":
        """None unless `name` is instrument-self-tests and its drift step is its
        one failed step; then the standing ref's sha (12) when it is ahead of
        main, else ''."""
        if not cid or not name.endswith(SELFTEST_JOB):
            return None
        code, o = self.gh(["api", f"repos/{self.repo}/actions/jobs/{cid}", "--jq",
                           '.steps[] | select(.conclusion == "failure") | .name'])
        if code != 0 or [x.strip() for x in o.splitlines() if x.strip()] != [SELFTEST_DRIFT]:
            return None
        code, o = self.gh(["api", f"repos/{self.repo}/compare/main...{SELFTEST_ABSORB_REF}",
                           "--jq", '"\\(.ahead_by) \\(.commits[-1].sha)"'])
        ahead, _, sha = o.strip().partition(" ")
        return sha[:12] if code == 0 and ahead.isdigit() and int(ahead) > 0 else ""

    def red_brief(self, name: str, cr: dict) -> str:
        """The fixer dispatch brief for one red lane at main's tip: four
        fields -- the context, the job id and its error line (the check-run's
        own output, one read, capped), the suspected class, and the dispatch
        instruction. Bot lanes lead with the ci-autofix rule and quote the
        job's summary line. The drift step's red alone is held (absorb_hold)."""
        cid = cr.get("id")
        held = self.absorb_hold(name, cid)
        if held is not None:
            ref = f"{held} ({SELFTEST_ABSORB_REF})" if held else f"(no {SELFTEST_ABSORB_REF} ahead of main)"
            return (f"main-red {name}: job {cid}, the drift step alone | held by selftest-absorb {ref}: "
                    "its digest line is the action (OWED: land the standing pull request on that ref; "
                    "RECORD-OWED: re-record on Linux) | dispatch no fixer to re-derive the table")
        summary = text = ""
        if cid:
            code, o = self.gh(["api", f"repos/{self.repo}/check-runs/{cid}",
                               "--jq", ".output"])
            if code == 0:
                try:
                    out = json.loads(o)
                    summary = (out.get("summary") or "").strip()
                    text = (out.get("text") or "").strip()
                except ValueError:
                    pass
        blob = summary + "\n" + text
        if cid and not blob.strip():  # P541: an Actions job publishes no output; its log holds the error line
            log = mt.job_log(lambda argv: self.gh(argv[1:]), self.repo, cid)  # mut:redlog
            blob = ANSI_ESC.sub("", log or "")
            summary = ""
        err = next((l.strip() for l in blob.splitlines() if ERR_LINE.search(l)),
                   (summary or text or "no error line read"))[:160]
        if re.search(r"closures\.json|UNDER-SCOPED|closure", blob, re.I):
            cls = "gate-file change"
        elif re.search(r"skip-|autofix", blob, re.I):
            cls = "bot-head"
        elif re.search(r"HTTP 4\d\d|API rate|bad credentials", blob, re.I):
            cls = "upstream API shift"
        else:
            cls = "unknown"
        parts = []
        if BOT_LANE.search(name):
            parts.append('ci-autofix: read the bot\'s job summary; a '
                         'repair-in-flight waits, a skip-* summary means the '
                         'repair did not happen and a fixer is dispatched -- '
                         f'summary: "{summary[:160]}"')
        parts.append(f"main-red {name}: job {cid}, error line: \"{err}\"")
        parts.append(f"suspected class: {cls}")
        parts.append("dispatch a fixer seat with this brief; orchestrator "
                     "diagnosis is capped at one short turn (root-cause per "
                     "defect-root-cause.md runs beside the fix, never inside "
                     "it)")
        return " | ".join(parts)

    def mandate(self, S: str) -> None:
        """The one mandate reading, reported for MAIN: the fetch+evaluate
        half is mandate_read(), run BEFORE the PRS section so a stale-review
        or mandate-cite check never reads an unset live id."""
        read = self.mandate_read()
        if read is None:
            return
        g, m, thread, ok, why = read
        self.line(S, f"mandate: {'in force' if ok else 'NOT in force'}: {why}",
                  flag=not ok)
        if ok:
            mm = g.MANDATE_GRAMMAR.fullmatch(
                ((m.get("body") or "").strip().splitlines() or [""])[0].strip())
            until = mm.group(3) if mm else None
            end = None if until in (None, "programme-end") else g._when(until)
            if end is not None:
                left = end - self.now
                if left < MANDATE_WARN:
                    self.line(S, f"mandate window ends in "
                                 f"{left.total_seconds() / 60:.0f} min -- renew "
                                 "with the owner before it lapses mid-train",
                              flag=True)

    def mandate_read(self) -> "tuple | None":
        """The one mandate reading: budget_raise_gate's mandate_state over the
        tracking issue's comments -- the newest grammar-matching owner comment
        within --mandate-since-days, or exactly --mandate-id. The search
        window is stated in the output so a quiet window is never mistaken
        for an all-clear. Cached per tick; (g, m, thread, ok, why), or None
        with the UNREADABLE/no-mandate lines already reported."""
        if getattr(self, "_mandate_cached", None) is not None:
            return self._mandate_cached
        g = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py")
        if g is None or not hasattr(g, "mandate_state"):
            self.unreadable("MAIN", "mandate", "budget_raise_gate.py not importable")
            self._mandate_cached = None
            return None
        S = "MAIN"
        if self.mandate_id:
            code, o = self.gh(["api",
                               f"repos/{self.repo}/issues/comments/{self.mandate_id}"])
            if code:
                self.unreadable(S, f"mandate comment {self.mandate_id}",
                                o.strip()[-100:])
                self._mandate_cached = None
                return None
            try:
                cands, since = [json.loads(o)], None
            except ValueError as e:
                self.unreadable(S, f"mandate comment {self.mandate_id}",
                                str(e)[:100])
                self._mandate_cached = None
                return None
        else:
            start = (self.now - datetime.timedelta(
                days=self.mandate_since_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
            cands = self._thread(g, start)
            if cands is None:
                self._mandate_cached = None
                return None
        cands = [c for c in cands
                 if g._is_owner(c.get("user"))
                 and g.MANDATE_GRAMMAR.fullmatch(
                     ((c.get("body") or "").strip().splitlines()
                      or [""])[0].strip())]
        if not cands:
            self.line(S, "no mandate-grammar comment by the owner on "
                         f"{', '.join(f'#{n}' for n in g.RECORD_ISSUES)} in "
                         f"the last {self.mandate_since_days}d (searched live "
                         "this tick) -- policy and raise merges refuse",
                      flag=self.mandate_id is None)
            self._mandate_cached = None
            return None
        m = cands[-1]
        thread = self._thread(g, m.get("created_at") or "", exclude=m.get("id"))
        self._mandate_live = m.get("id")
        ok, why = g.mandate_state(m.get("id"), m, thread or [], self.now,
                                  self.now.isoformat(), when="tick",
                                  covers=g.MANDATE_COVERS_POLICY,
                                  what="policy merging")
        out = (g, m, thread or [], ok, why)
        self._mandate_cached = out
        return out

    def _thread(self, g, since: str, exclude=None) -> "list | None":
        """The comments a grant or a revocation would live in: every record
        issue's (budget_raise_gate.RECORD_ISSUES, oldest first) comments
        `since` an instant (merge_train._mandate_read's second route). None:
        a read failed and is already reported."""
        out = []
        for n in g.RECORD_ISSUES:
            code, o = self.gh(["api", "--paginate", "--slurp",
                               f"repos/{self.repo}/issues/{n}/comments"
                               f"?per_page=100&since={since}"])
            if code:
                self.unreadable("MAIN", f"#{n}'s comments since {since}",
                                o.strip()[-100:])
                return None
            try:
                out += [c for page in json.loads(o) for c in page]
            except ValueError as e:
                self.unreadable("MAIN", f"#{n}'s comments since {since}", str(e)[:100])
                return None
        return [c for c in out if c.get("id") != exclude]

    def pins(self, S: str) -> None:
        """Action-pin drift: one shared action pinned at two different refs
        across the workflow set (the twin-SHA red class)."""
        wf = Path(self.checkout) / ".github" / "workflows"
        if not wf.is_dir():
            self.unreadable(S, "workflow pins", f"no {wf}")
            return
        seen: dict[str, set[str]] = {}
        try:
            files = sorted(p for p in wf.iterdir() if p.suffix in (".yml", ".yaml"))
        except OSError as e:
            self.unreadable(S, "workflow pins", str(e)[:80])
            return
        for p in files:
            try:
                text = p.read_text(encoding="utf-8")
            except OSError as e:
                self.unreadable(S, f"workflow {p.name}", str(e)[:80])
                continue
            for action, ref in USES.findall(text):
                if action in STATE_ACTIONS:
                    seen.setdefault(action, set()).add(ref)
        for action, refs in sorted(seen.items()):
            if len(refs) > 1:
                self.line(S, f"action-pin drift: {action} pinned at "
                             f"{', '.join(sorted(refs))}", flag=True)

    # --------------------------------------------------------------- STATE
    def state(self) -> None:
        """State-doc staleness as a dispatch item, read-only: the handover's
        `updated-for:` sha vs origin/main's tip, and merged PRs since it that
        lack a delivery row at origin/main. The WRITE stays in the per-merge
        beat (state_docs.py --push): a timer push would race merge beats and
        double the truth -- the tick only names the owed action."""
        S = "STATE"
        self.git(["fetch", "-q", "origin", "main"])
        code, o = self.git(["show", f"origin/main:{HANDOVER}"])
        if code:
            self.unreadable(S, f"{HANDOVER} at origin/main", o.strip()[-100:])
            return
        m = UPDATED_FOR.search(o)
        if not m:
            self.line(S, "no updated-for: line in " + HANDOVER
                      + " at origin/main (the line is manual by design)",
                      flag=True)
            return
        sha = m.group(1)
        code, n = self.git(["rev-list", "--count", f"{sha}..origin/main"])
        if code or not n.strip().isdigit():
            self.unreadable(S, "commit count since updated-for", n.strip()[-80:])
            return
        behind = int(n)
        missing: list[str] = []
        for pr in self.merged_prs(S, "merges since updated-for",
                                  [f"{sha}..origin/main"]) or []:
            rc, _ = self.git(["cat-file", "-e",
                              f"origin/main:{ROW_DIR}{pr}.md"])
            if rc != 0:
                missing.append(pr)
        if behind == 0 and not missing:
            self.line(S, f"state docs current with origin/main "
                         f"(updated-for {sha[:12]})")
            return
        if behind:
            self.line(S, f"HANDOVER updated-for {sha[:12]} is {behind} "
                         "commit(s) behind origin/main", flag=True)
        if missing:
            self.line(S, "merged PRs without a delivery row at origin/main: "
                      + ", ".join("#" + x for x in missing), flag=True)
        self.line(S, "run python3 tools/audit/seat/state_docs.py --push "
                     "(the write stays in the per-merge beat; the tick only "
                     "names it)", flag=True)
        self.unrecorded(S, sha)
        self.closes(S, sha)

    def merged_prs(self, S: str, what: str, rng: list[str]) -> "list[str] | None":
        """`merges`' pull-request numbers, newest first; None when unreadable."""
        got = self.merges(S, what, rng)
        return None if got is None else [str(m["number"]) for m in got]

    def merges(self, S: str, what: str, rng: list[str]) -> "list[dict] | None":
        """The pull-request merges on main's first-parent line over `rng`,
        newest first (`number`, `merge_sha`), as `tests/delivery_status.py` reads them -- its own
        `parse_log` and `collect`, never a copy of the subject grammar. That
        reads both GitHub templates: `Merge pull request #N from ...` and the
        title form `<title> (#N)`, a single-parent squash such as the
        record-autofix merges #2413, #2412 and #2407, which `git log --merges`
        and a merge-only pattern never saw. None, and UNREADABLE, when the
        log or the module cannot be read -- never an empty list."""
        ds = _module("delivery_status_tick", "tests/delivery_status.py")
        if ds is None:
            self.unreadable(S, what, "tests/delivery_status.py absent")
            return None
        code, o = self.git(["log", "--first-parent",
                            f"--format={ds.LOG_FORMAT}", *rng])
        if code:
            self.unreadable(S, what, o.strip()[-80:])
            return None
        merges, _ = ds.collect(ds.parse_log(o))
        return merges

    def unrecorded(self, S: str, since: str) -> None:
        """Merges on main since the last `v*` stamp tag with no record-issue
        comment matching `record_beat.thread_holds`: leading `Merged #<pr> `
        and the full 40-character merge sha. Every merge owes one, a record
        merge too. Reads the record issue's comment thread once rather than
        calling `search/issues` per merge, so no CAP_MERGES ceiling drops
        older misses."""
        code, tag = self.git(["describe", "--tags", "--abbrev=0",
                              "--match", "v*", "origin/main"])
        tag = tag.strip()
        if code or not tag:
            self.unreadable(S, "last stamp tag for unrecorded merges",
                            tag[-80:])
            return
        got = self.merges(S, "merges since last stamp", [f"{tag}..origin/main"])
        if got is None or not got:
            return
        g = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py")
        if g is None:
            self.unreadable(S, "record issue id",
                            "budget_raise_gate.py not importable")
            return
        rec_id = g.RECORD_ISSUE
        code2, o2 = self.gh(["api", "--paginate", "--slurp",
                             f"repos/{self.repo}/issues/{rec_id}/comments"
                             "?per_page=100"])
        if code2:
            self.unreadable(S, f"#{rec_id}'s comments for unrecorded merges",
                            o2.strip()[-80:])
            return
        try:
            comments = [c for page in json.loads(o2) for c in page
                        if isinstance(c, dict)]
        except (ValueError, TypeError) as e:
            self.unreadable(S, f"#{rec_id}'s comments for unrecorded merges",
                            str(e)[:80])
            return
        by_pr: dict[int, list[str]] = {}
        for c in comments:
            body = c.get("body") or ""
            m_rec = re.match(r"^Merged #(\d+) ", body)
            if m_rec:
                by_pr.setdefault(int(m_rec.group(1)), []).append(body)
        unrec = [m["merge_sha"][:12] for m in got
                 if not any(m["merge_sha"] in b
                            for b in by_pr.get(int(m["number"]), ()))]
        if unrec:
            self.line(S, "record beat owed: state_docs.py --push + record-issue "
                         "comment for " + ", ".join(unrec), flag=True)

    def closes(self, S: str, since: str) -> None:
        """Declared Closes vs actually closed, per PR merged in the last 24h
        (the multi-closes-first-only defect: `Closes #A #B` auto-closes only
        #A). Cap 10 PRs, oldest first; 2 calls per PR (stated in the body)."""
        merged = self.merged_prs(S, "merges of the last 24h",
                                 ["--since=24 hours ago", "origin/main"])
        if merged is None:
            return
        # git log is newest-first; "oldest first" is the tail of that list
        prs = merged[-CAP_CLOSES:]
        for n in prs:
            code, body = self.gh(["pr", "view", n, "--repo", self.repo,
                                  "--json", "body", "--jq", ".body"])
            if code:
                self.unreadable(S, f"body of merged #{n}", body.strip()[-80:])
                continue
            clean = re.sub(r"`[^`]*`", " ", body or "")  # code spans are prose
            declared = set()
            for m2 in CLOSES.finditer(clean):
                window = clean[:m2.start()]
                # the clause since the last separator, not the sentence: a
                # negation poisons only the keyword it directly precedes
                sep = max(window.rfind(c) for c in ".;:\n")
                window = window[sep + 1:]
                if CLOSES_NEGATION.search(window):
                    continue  # a negation is the opposite of a declared close
                declared.update(x.lstrip("#")
                                for x in re.findall(r"#(\d+)", m2.group(1)))
            q = ('query{repository(owner:"' + self.repo.split("/")[0]
                 + '",name:"' + self.repo.split("/")[1] + '"){pullRequest(number: '
                 + n + '){closingIssuesReferences(first:10){nodes{number}}}}}')
            code, o2 = self.gh(["api", "graphql", "-f", f"query={q}"])
            if code:
                self.unreadable(S, f"closing issues of merged #{n}",
                                o2.strip()[-80:])
                continue
            try:
                nodes = (json.loads(o2)["data"]["repository"]["pullRequest"]
                         ["closingIssuesReferences"]["nodes"])
            except (ValueError, KeyError) as e:
                self.unreadable(S, f"closing issues of merged #{n}", str(e)[:80])
                continue
            actual = {str(x["number"]) for x in nodes}
            bad = sorted(declared ^ actual, key=lambda x: int(x))
            if bad:
                self.line(S, f"#{n}: closes mismatch (declared {sorted(declared, key=int)} "
                             f"vs closed {sorted(actual, key=int)}) -- check "
                             f"{' '.join('#' + x for x in bad)}", flag=True)

    # -------------------------------------------------------------- REPLAN
    #: A brief path token: a tree path a brief_lint-resolvable citation has
    #: to look like: a known top level, a slash, then path characters.
    BRIEF_PATH = re.compile(
        r"\b((?:tests|tools|dev|custom_components|docs|\.github|\.claude)"
        r"/[\w./-]+)")
    STOP_LINE = re.compile(r"TRAIN STOPPED (\w+): #(\d+)")
    #: The stall class that eats afternoons: green+verdicted queue entries
    #: with no live train and no main progress for this long.
    STALL_AFTER = datetime.timedelta(minutes=20)

    def replan(self) -> None:
        """Detection only -- the item names the owed action, the orchestrator
        replans. Seven triggers: queued-stale (pinned verdict vs live head),
        queue-external-merge (prune), repeated stop (same pr+step twice in
        the log: pull the entry, dispatch a fixer), group-contested (a
        roster group's brief paths intersect an open PR's files),
        group-stale (a done resume whose commit is not in main), owner-gated
        age, and the throughput stall (verdicted green entries, no train,
        no main progress)."""
        S = "REPLAN"
        queue = self._queue()
        if queue is None:
            return
        heads: dict[int, str] = {}
        stale = pruned = 0
        for item in queue:
            pr = item.get("pr")
            code, h = self.gh(["api", f"repos/{self.repo}/pulls/{pr}",
                               "--jq", ".head.sha"])
            if code:
                self.unreadable(S, f"head of queued #{pr}", h.strip()[-80:])
                continue
            heads[pr] = h.strip()
            open_set = self._open_numbers()
            if open_set is not None and pr not in open_set:
                self.line(S, f"#{pr} not OPEN (merged or closed) -- prune it "
                             "from the queue", flag=True)
                pruned += 1
            elif item.get("verdict") and heads[pr] != item["verdict"]:
                self.line(S, f"#{pr} QUEUED-STALE: pinned verdict "
                             f"{item['verdict'][:12]} vs live head "
                             f"{heads[pr][:12]} -- re-admit after re-verdict",
                          flag=True)
                stale += 1
        # repeated stop: same pr and step twice in one log
        if self.train_log:
            try:
                text = Path(self.train_log).read_text(encoding="utf-8",
                                                      errors="replace")
            except OSError as e:
                self.unreadable(S, f"train log {self.train_log}", str(e)[:80])
                text = ""
            stops: dict[tuple, int] = {}
            for step, pr in self.STOP_LINE.findall(text):
                stops[(step, pr)] = stops.get((step, pr), 0) + 1
            for (step, pr), n in stops.items():
                if n >= 2:
                    self.line(S, f"#{pr} stopped {n}x at step '{step}' -- pull "
                                 "the entry, dispatch a fixer instead of "
                                 "re-firing", flag=True)
        rl, roster = self._roster(S)
        if rl is not None and roster:
            groups = rl.groups_of(roster)
            open_g = rl.open_groups(roster)
            files: dict[int, list[str]] = dict(getattr(self, "_files", {}) or {})
            if not files and queue:
                # cap the API fetches to queued PRs only
                for item in queue[:CAP_REVIEWS]:
                    code, o = self.gh(["api", f"repos/{self.repo}/pulls/"
                                       f"{item.get('pr')}/files",
                                       "--jq", ".[].filename"])
                    if code == 0:
                        files[item.get("pr")] = o.split()
            # contested: a brief's tree paths inside an open PR's files
            pr_files = {pr: fs for pr, fs in files.items() if fs}
            for gid, g in groups.items():
                if gid not in open_g:
                    continue
                brief_paths = set(self.BRIEF_PATH.findall(g.get("brief") or ""))
                for pr, fs in pr_files.items():
                    if brief_paths & set(fs):
                        self.line(S, f"group {gid} contested by PR #{pr} "
                                     f"({', '.join(sorted(brief_paths & set(fs)))}) "
                                     "-- order the group after the PR or merge "
                                     "it first", flag=True)
                        break
            # stale done resume: commit not in main's history
            for gid, g in groups.items():
                if gid in open_g:
                    continue
                sha = (g.get("resume") or {}).get("commit")
                if sha and len(sha) == 40:
                    code, _ = self.git(["merge-base", "--is-ancestor",
                                        sha, "origin/main"])
                    if code != 0:
                        self.line(S, f"group {gid} resume is done but commit "
                                     f"{sha[:12]} is not in origin/main's "
                                     "history -- re-derive the resume",
                                  flag=True)
            # owner-gated age: the gate's class is roster_lib's (`gate_kind`);
            # a covered gate is informational, only an owner gate flags and
            # costs the issues read
            kinds = {gid: rl.gate_kind(g.get("owner_gate")) for gid, g in groups.items()
                     if gid in open_g}
            covered = [gid for gid, k in kinds.items() if k == "covered"]
            gated = [groups[gid] for gid, k in kinds.items() if k == "owner"]
            if covered:
                self.line(S, f"{len(covered)} group(s) with an owner gate the "
                             "mandate in force covers (informational)")
            if gated:
                issues = sorted(i for g in gated for i in (g.get("issues") or []))
                age = ""
                if issues:
                    code, o = self.gh(["api", f"repos/{self.repo}/issues/{issues[0]}",
                                       "--jq", ".created_at"])
                    if code == 0:
                        try:
                            at = datetime.datetime.fromisoformat(
                                o.strip().replace("Z", "+00:00"))
                            age = (f"; oldest issue #{issues[0]} is "
                                   f"{(self.now - at).days}d old")
                        except ValueError:
                            pass
                self.line(S, f"{len(gated)} group(s) blocked on owner "
                             f"disposition{age} -- surface them to the owner",
                          flag=True)
            self.roster_invariants(S, rl)
        # throughput stall: verdicted+green entries, no train, no main progress
        if queue and not self._seat_procs(self.proc("merge_train.py"),
                                          "merge_train.py", python_only=True):
            for item in queue:
                pr, v = item.get("pr"), item.get("verdict")
                h = heads.get(pr)
                if not v or h is None or v != h:
                    continue
                runs = self.check_runs(h)
                req = getattr(self, "_req_pr", None) or self.required(S)
                if not runs or req is None or self._classify_reading(h, runs, req)[0] != "green":
                    continue
                code, o = self.git(["log", "-1", "--format=%cI", "origin/main"])
                try:
                    at = datetime.datetime.fromisoformat(
                        o.strip().replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    break
                idle = self.now - at
                if idle > self.STALL_AFTER:
                    self.line(S, f"THROUGHPUT STALL: #{pr} is verdicted and "
                                 f"green at its live head, no train is live, "
                                 f"and main last moved {idle.total_seconds() / 60:.0f}m "
                                 "ago -- fire the train", flag=True)
                break  # one candidate is enough to name the action
        self.dispositions(S)
        self.orphans(S)

    def dispositions(self, S: str) -> None:
        """Every open issue must be disposed in a record artifact: a delivery
        row, a roster group, or the plan's Delivery-status region -- prose and
        comments are not dispositions (the record check keys on the region).
        Cap 15 oldest per tick; local reads after one issues call."""
        code, o = self.gh(["api", "--paginate",
                           f"repos/{self.repo}/issues?state=open&per_page=100",
                           "--jq", '.[] | select(.pull_request == null) | .number'])
        if code:
            self.unreadable(S, "open issues", o.strip()[-80:])
            return
        open_issues = sorted({int(x) for x in o.split() if x.strip().isdigit()})
        if not open_issues:
            return
        rows = set()
        code, o = self.git(["grep", "-oh", r"#[0-9]\+", "origin/main", "--",
                            ROW_DIR.rstrip("/")])
        if code == 0:
            rows = {int(x) for x in re.findall(r"#(\d+)", o)}
        plan = set()
        code, o = self.git(["show", f"origin/main:{PLAN}"])
        if code == 0:
            m = re.search(r"^## " + PLAN_REGION + r"\s*$(.*?)(?=^## |\Z)",
                          o, re.M | re.S)
            if m:
                plan = {int(x) for x in re.findall(r"#(\d+)", m.group(1))}
        roster_ids = set()
        rl, roster = self._roster(S)
        if rl is not None and roster:
            text = json.dumps(roster)
            roster_ids = {int(x) for x in re.findall(r"#?(\d{2,6})", text)
                          if int(x) < 5000}
        unaccounted = [n for n in open_issues
                       if n not in rows and n not in plan and n not in roster_ids]
        if len(unaccounted) > CAP_ISSUES:
            self.line(S, f"{len(unaccounted)} open issue(s) with no disposition; "
                         f"naming the {CAP_ISSUES} oldest", flag=True)
        for n in unaccounted[:CAP_ISSUES]:
            self.line(S, f"disposition #{n}: scheduled, deferred, or refused",
                      flag=True)

    def orphans(self, S: str) -> None:
        """OWED handoffs, a level line every pass: `bus.sh orphans`' STRANDED
        refs -- a complete handoff (code and body refs) that no `fix/*` head
        and no main carries, which includes a pull request whose head is not
        a descendant of its own newer handoff (#2411, 2026-10-18).

        The run's own summary line (`orphans: N stranded, ...`, stdout, on
        every completed run) is what makes its output data. bus.sh exits 1
        both for "a ref is stranded" and for a refusal (`die`), so the exit
        code alone cannot tell them apart: rc 1 with ORPHAN lines and a
        summary is the finding, and any output without a summary is the
        instrument unavailable -- ONE finding, never usage text parsed as
        refs. Each ORPHAN line is printed whole: it carries the topic, tip,
        age and the repair word (`opener`, `update`, `review`)."""
        try:
            rc, out = self.bus()
        except OSError as e:
            self.unreadable(S, "bus.sh orphans", str(e)[:80])
            return
        summary = [l for l in out if l.startswith("orphans: ")]
        stranded = [l for l in out if l.startswith("ORPHAN ")]
        if not summary or rc not in (0, 1) or (rc == 1) != bool(stranded):
            self.line(S, f"bus.sh orphans unavailable (exit {rc}, "
                         f"{'a summary' if summary else 'no summary'} line, "
                         f"{len(stranded)} ORPHAN line(s)): OWED handoffs "
                         "UNCHECKED this pass, not confirmed empty", flag=True)
            return
        stranded = self._class_order(S, stranded)  # mut:orphanorder
        stranded.sort(key=lambda l: bool(HELD_TOPIC.match(l)))  # stable: held last, each class in bus order
        held = sum(bool(HELD_TOPIC.match(l)) for l in stranded)
        od = Path(self.state_dir) / "open-driver"
        if stranded and not od.is_dir():
            self.line(S, "OPENER ABSENT: open_driver.py has no state under $HPO_STATE_DIR -- a session-local "
                         "opener is a defect (orchestrator.md 13)", flag=True)
        for l in stranded[:CAP_ORPHANS]:
            body = l[len('ORPHAN '):]
            if HELD_TOPIC.match(l):
                body = body.replace("repair=opener", "held by ruling")
            self.line(S, f"OWED handoff: {body} -- no PR head "
                         "carries it: open_pr.sh (opener), update_pr.sh "
                         f"(update) or a human decision (review){self._opener_last(od, l.split()[1])}", flag=True)
        if len(stranded) > CAP_ORPHANS:
            # a summary, not an owed item: it opens with no owed-family word (no topic, never
            # acknowledgeable), so owed_unactioned never reads it as an obligation
            self.line(S, f"HANDOFF LIST CAPPED at {CAP_ORPHANS} of "
                         f"{len(stranded)} ({held} held, listed last); the rest print next pass once "
                         "these are discharged", flag=True)
        for l in out:
            if l.startswith("SUPERSEDED "):
                self.line(S, f"superseded handoff ref {l[len('SUPERSEDED '):]}"
                             " -- main carries its change: prune")
        self.line(S, summary[0])

    def _class_order(self, S: str, stranded: list) -> list:
        """The ORPHAN lines in open_driver.order's class order (hotfix, then outside or critical
        path, then the rest), bus order within a class: the cap must not hide a hotfix (#3482).
        The topic's group is open_driver.resolve's; an unread roster keeps bus order."""
        rl, ros = self._roster(S, announce=False) if stranded and odrv is not None else (None, None)
        if not ros:
            return stranded
        groups = set(rl.groups_of(ros))
        items = [(l.split()[1], odrv.resolve(l.split()[1], groups, "")[0], i) for i, l in enumerate(stranded)]
        return [stranded[i] for _, _, i in odrv.order(items, [], *odrv.classes(ros))]

    # --------------------------------------------------------------- CARRY
    def carry_sweep(self) -> None:
        """The weekly and closure carry sweep (finding-propagation.md; #2404's
        carry_audit.py): `sweep --last N --issues` over both roster refs --
        origin/main, then the roster ref this tick reads -- so a carry main
        holds that the roster ref lacks prints ROSTER-DRIFT. Exit 1 is the
        finding: one dispatch line, then the sweep's unowned lines. Any other
        exit, or no `CARRY-SWEEP:` summary, is UNREADABLE, never a clean zero.

        OPT-IN, never in the default pass: the sweep reads every one of N
        merged pull requests' body and comments, so a four-minute tick cannot
        carry it. The orchestrator runs `--only CARRY` weekly and at closure."""
        S = "CARRY"
        if not (ROOT / CARRY_AUDIT).is_file() and self._carry is None:
            self.unreadable(S, "carry sweep", f"{CARRY_AUDIT} absent (it lands with #2404)")
            return
        rl = _module("roster_lib_tick", "tools/audit/seat/roster_lib.py")
        if rl is None:
            self.unreadable(S, "carry sweep", "tools/audit/seat/roster_lib.py absent")
            return
        refs = list(dict.fromkeys([rl.MAIN_REF, self._roster_ref(S, rl)]))
        argv = [a for r in refs for a in ("--roster-ref", r)] + [
            "sweep", "--last", str(self.carry_last), "--issues"]
        try:
            rc, out = self.carry_run(argv)
        except OSError as e:
            self.unreadable(S, "carry sweep", str(e)[:80])
            return
        summary = [l for l in out if l.startswith("CARRY-SWEEP:")]
        if rc not in (0, 1) or not summary:
            self.unreadable(S, "carry sweep", f"exit {rc}, "
                            + (out[-1][:100] if out else "no output"))
            return
        if rc == 1:
            self.line(S, f"carry sweep found unowned findings ({summary[0]}; refs "
                         f"{', '.join(refs)}): dispatch a carry seat to route each "
                         f"(`python3 -I {CARRY_AUDIT} {' '.join(argv)}`)", flag=True)
            rows = [l for l in out if not l.startswith(("CARRY-SWEEP:", "CARRY-AUDIT:"))]
            for l in rows[:CAP_CARRY]:
                self.line(S, f"  {l.strip()[:160]}", flag=True)
            if len(rows) > CAP_CARRY:
                self.line(S, f"  ... {len(rows) - CAP_CARRY} more; run the command above", flag=True)
        self.line(S, f"carry sweep: {summary[0]} (refs {', '.join(refs)}, last {self.carry_last})")

    def roster_invariants(self, S: str, rl) -> None:
        """#2733's routing invariants at tick level: `carry_audit.py roster`
        over the tick's roster ref, with the open issues when `gh issue list`
        answers. A stranded carry (a pending carry on a closed group) or an
        unrouted open issue is flagged with the command, so neither
        accumulates between sweeps. A tool that cannot be read is one
        UNREADABLE line."""
        if self._carry is None and not (ROOT / CARRY_AUDIT).is_file():
            return
        argv = ["--roster-ref", self._roster_ref(S, rl, announce=False), "roster"]
        tmp = None
        code, o = self.gh(["issue", "list", "--repo", self.repo, "--state", "open",
                           "--limit", "500", "--json", "number"])
        if code == 0:
            try:
                json.loads(o)
                fd, tmp = tempfile.mkstemp(suffix=".json")
                with os.fdopen(fd, "w") as fh:
                    fh.write(o)
                argv += ["--open-issues", tmp]
            except ValueError:
                pass
        try:
            rc, out = self.carry_run(argv)
        except OSError as e:
            self.unreadable(S, "roster invariants", str(e)[:80])
            return
        finally:
            if tmp:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
        summary = [l for l in out if l.startswith("CARRY-ROSTER:")]
        if rc not in (0, 1) or not summary:
            self.unreadable(S, "roster invariants", f"exit {rc}, "
                            + (out[-1][:100] if out else "no output"))
            return
        if rc == 1:
            rows = [l for l in out if l.startswith(("STRANDED", "ISSUE"))]
            self.line(S, f"routing invariants broken ({summary[0][:120]}): "
                         "route each with roster_edit.py "
                         f"(`python3 -I {CARRY_AUDIT} {' '.join(argv[:3])}`)",
                      flag=True)
            for l in rows[:CAP_CARRY]:
                self.line(S, f"  {l.strip()[:160]}", flag=True)

    # ----------------------------------------------------------------- ETA
    def eta(self) -> None:
        """ETA deviation, three sources by precision: the train beat's age
        (log mtime vs 2x the watcher heartbeat while the python is alive --
        wedged-or-dead suspicion); required lanes pending past 2x the
        recorded critical-path median (tests/ci_budgets.json -- the one
        measured baseline; per-lane medians are not invented); and the
        orchestrator's optional ETAS file beside the queue
        (`pr=<n> expected-by=<ISO> note=<text>`), absent file, no findings."""
        S = "ETA"
        live = self._seat_procs(self.proc("merge_train.py"), "merge_train.py",
                                python_only=True)
        if live and self.train_log:
            try:
                age = self.now.timestamp() - Path(self.train_log).stat().st_mtime
            except OSError as e:
                self.unreadable(S, f"train log mtime {self.train_log}",
                                str(e)[:80])
                age = None
            if age is not None:
                if age > 2 * HEARTBEAT_SECONDS:
                    self.line(S, f"train beat stale {age / 60:.0f}m "
                                 f"(threshold {2 * HEARTBEAT_SECONDS // 60}m) "
                                 "while the train python is alive -- "
                                 "wedged-or-dead suspicion: read the log, "
                                 "kill or wait, do not diagnose", flag=True)
                else:
                    self.line(S, f"train beat fresh ({age / 60:.0f}m old)")
        pending = getattr(self, "_pending", None)
        if pending:
            med = self.critical_median()
            if not med:
                self.unreadable(S, "critical_path_minutes",
                                f"{CI_BUDGETS} unreadable at the checkout")
            else:
                for (n, name), (started, sha) in list(pending.items())[:20]:
                    try:
                        st = datetime.datetime.fromisoformat(
                            str(started).replace("Z", "+00:00"))
                    except ValueError:
                        continue
                    mins = (self.now - st).total_seconds() / 60
                    if mins > STUCK_FACTOR * med:
                        self.line(S, f"lane {name} at #{n} pending "
                                     f"{mins:.0f}m vs median {med} -- "
                                     "re-run or diagnose", flag=True)
        if self.queues:
            etas = Path(self.queues[0]).parent / "etas.txt"
            if etas.exists():
                try:
                    lines = etas.read_text(encoding="utf-8").splitlines()
                except OSError as e:
                    self.unreadable(S, "etas file", str(e)[:80])
                    lines = []
                for ln in lines:
                    m = re.match(r"\s*pr=(\d+)\s+expected-by=(\S+)\s+note=(.*)",
                                 ln)
                    if not m:
                        continue
                    try:
                        by = datetime.datetime.fromisoformat(
                            m.group(2).replace("Z", "+00:00"))
                    except ValueError:
                        self.line(S, f"etas line unreadable: {ln[:60]}",
                                  flag=True)
                        continue
                    if by < self.now:
                        self.line(S, f"ETA missed for #{m.group(1)}: expected "
                                     f"{m.group(2)}, note: {m.group(3).strip()}",
                                  flag=True)

    # ----------------------------------------------------------------- run
    def run(self, only: "list[str] | None" = None) -> dict:
        # the board's provenance line: the sha and time this tick read
        self.git(["fetch", "-q", "origin", "main"])
        code, o = self.git(["rev-parse", "origin/main"])
        self.provenance = {"sha": o.strip() if code == 0 else "",
                           "at": self.now.isoformat()}
        order = ["TRAIN", "PRS", "ETA", "WORKERS", "PLAN", "MAIN", "STATE",
                 "REPLAN"]
        todo = [s for s in order if not only or s in only]
        if only and "CARRY" in only:  # opt-in: never in the default pass
            todo.append("CARRY")
        for s in todo:  # stable section order in the report
            self.sections.setdefault(s, [])
        req = None
        if "MAIN" in todo and "PRS" in todo:
            code, o = self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
            self._main_sha = o.strip() if code == 0 else ""
            if code == 0 and o.strip():
                req = self.required("MAIN")
            # the mandate read lands before PRS: the stale-review and
            # mandate-cite checks read the live id, and PRS runs first
            self.mandate_read()
        for s in todo:
            if s == "TRAIN":
                self.train()
            elif s == "CARRY":
                self.carry_sweep()
            elif s == "PRS":
                self.prs(req)
            elif s == "ETA":
                self.eta()
            elif s == "WORKERS":
                self.workers()
            elif s == "PLAN":
                self.plan()
            elif s == "MAIN":
                self.main()
            elif s == "STATE":
                self.state()
            elif s == "REPLAN":
                self.replan()
        return self.report()

    def report(self) -> dict:
        return {"repo": self.repo, "generated_at": self.now.isoformat(),
                "measured_from": getattr(self, "provenance", None),
                "api_calls": self.api_calls, "findings": self.findings,
                "sections": self.sections}


def render(report: dict) -> str:
    """The compact text form: one line per fact, `-> ` on a flagged finding.
    The first line is the board's own provenance: a stale board names the
    sha and time it was measured from."""
    out = []
    m = report.get("measured_from") or {}
    out.append("BOARD measured from origin/main at "
               + (m.get("sha") or "?")[:12] + ", " + str(m.get("at") or "?"))
    for section, lines in report["sections"].items():
        out.append(f"== {section} ==")
        for l in lines:
            out.append(("-> " if l["flag"] else "   ") + l["text"])
    if not report["findings"]:
        out.append("DISPATCH LIST: empty (nothing needs a decision)")
    else:
        out.append(f"DISPATCH LIST: {len(report['findings'])} finding(s)")
    return "\n".join(out)


# ------------------------------------------------------------- self-test
class Stub:
    """A stubbed runner: handlers keyed by substrings of the joined argv
    (every string must sit in it) or callables; first match wins; an
    unmatched call fails LOUDLY so an arm cannot pass on a silent default."""

    def __init__(self) -> None:
        self.h: list = []
        self.calls: list[list] = []

    def on(self, match, rc=0, out=""):
        self.h.append((match, rc, out))
        return self

    def on_ruleset_list(self, rid="42"):
        """The ruleset list read, which names RULESET's id (the id read lives at rulesets/<id>)."""
        return self.on(lambda argv: any(a.endswith("/rulesets") for a in argv), out=rid)

    def __call__(self, argv):
        self.calls.append(list(argv))
        hay = " ".join(argv)
        for m, rc, out in self.h:
            if callable(m):
                if m(argv):
                    return self.wire(argv, rc, out)
            elif all(x in hay for x in
                     (m if isinstance(m, (tuple, list)) else (m,))):
                return self.wire(argv, rc, out)
        return 1, f"NO STUB for {' '.join(argv[:5])}"

    @staticmethod
    def wire(argv, rc, out):
        """A conditional read (`gh api -i`) gets the wire form of what a handler holds: the
        handlers state the body in the shape of the older jq/slurp read of the same path.
        An ETag of the body's hash lets a matching If-None-Match answer 304, as gh does (rc 1)."""
        if rc or "-i" not in argv:
            return rc, out
        path = next((a for a in argv if a.startswith("repos/")), "")
        if path.endswith("/rulesets"):
            body = [{"id": int(out), "name": RULESET}]
        elif "/rulesets/" in path:
            body = {"rules": [{"type": "required_status_checks", "parameters": {
                "required_status_checks": [{"context": c} for c in out.splitlines() if c.strip()]}}]}
        elif "/check-runs?" in path:
            runs = [json.loads(x) for x in out.splitlines() if x.strip()]
            # a handler holding one page object (`check_runs` keyed) states that page as is
            one = len(runs) == 1 and "check_runs" in runs[0]
            body = runs[0] if one else {"total_count": len(runs), "check_runs": runs}
        elif "/comments?" in path:
            pages = json.loads(out)
            body = pages[0] if pages and isinstance(pages[0], list) else pages
        else:
            return rc, out
        text = json.dumps(body)
        etag = '"' + hashlib.sha256(text.encode()).hexdigest()[:16] + '"'
        if f"If-None-Match: {etag}" in argv:
            return 1, f"HTTP/2.0 304 Not Modified\nEtag: {etag}\n\ngh: HTTP 304"
        return 0, f"HTTP/2.0 200 OK\nEtag: {etag}\n\n{text}"


NOW = datetime.datetime(2026, 10, 12, 18, 0, 0, tzinfo=datetime.timezone.utc)


def iso(dt: datetime.datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


H1, H2, V = "a" * 40, "b" * 40, "c" * 40


def run_obj(name, status="completed", conclusion="success",
            started=NOW, done=NOW, cid=None) -> dict:
    return {"name": name, "status": status, "conclusion": conclusion,
            "id": cid or (sum(map(ord, name)) * 7 + 4100000000),
            "started_at": iso(started),
            "completed_at": iso(done) if status == "completed" else None}


def pr_obj(n, head, ms="CLEAN", branch=None, rd="", draft=False) -> dict:
    return {"reviewDecision": rd, "isDraft": draft, "number": n, "headRefOid": head, "headRefName": branch or f"fix/{n}",
            "mergeStateStatus": ms, "title": "t", "createdAt": iso(NOW),
            "updatedAt": iso(NOW)}


def check(label: str, arms: list[tuple[str, bool]]) -> tuple[int, int]:
    for name, ok in arms:
        if not ok:
            print(f"  FAIL {label}: {name}")
    return len(arms), sum(1 for _, ok in arms if not ok)


def mint_unfired_alerts(bus_state: str, now: datetime.datetime, max_age_s: int = 300) -> "list[str]":
    """P847: emit MINT-UNFIRED once for any MINTED nonce in mint-events.jsonl aged >= max_age_s
    with no MINT-CONFIRMED/FIRED/MINT-CANCELLED/VERDICT-RETURNED event."""
    events_path = Path(bus_state) / "mint-events.jsonl"
    if not events_path.is_file():
        return []
    dispatched: set[str] = set()
    disp_path = Path(bus_state) / "dispatched"
    if disp_path.is_file():
        for line in disp_path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.split()
            if len(parts) >= 4:
                dispatched.add(parts[3])
    minted: dict[str, tuple[datetime.datetime, object, str]] = {}
    settled: set[str] = set()
    for line in events_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        ev = row.get("event")
        nonce = str(row.get("nonce") or "")
        if not nonce:
            continue
        if ev in ("MINT-CONFIRMED", "FIRED", "MINT-CANCELLED", "VERDICT-RETURNED", "MINT-UNFIRED"):
            settled.add(nonce)
        elif ev == "MINTED":
            try:
                ts = datetime.datetime.fromisoformat(str(row.get("ts") or "").replace("Z", "+00:00"))
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=datetime.timezone.utc)
                minted[nonce] = (ts, row.get("pr"), str(row.get("head") or ""))
            except ValueError:
                continue
    alerts: list[str] = []
    new_rows: list[str] = []
    now_iso = now.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for nonce, (ts, pr, head) in minted.items():
        if nonce in settled:
            continue
        age_s = (now - ts).total_seconds()
        if age_s < max_age_s:
            continue
        in_disp = "yes" if nonce in dispatched else "no"
        alerts.append(f"MINT-UNFIRED: #{pr} {head[:8]} nonce={nonce[:8]} {int(age_s // 60)}m (in_dispatched={in_disp})")
        new_rows.append(json.dumps({"ts": now_iso, "event": "MINT-UNFIRED", "pr": pr, "head": head, "nonce": nonce}))
    if new_rows:
        with events_path.open("a", encoding="utf-8") as fh:
            for r in new_rows:
                fh.write(r + "\n")
    return alerts


def self_test() -> int:
    total = failed = 0
    g = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py")
    gate_ok = g is not None and hasattr(g, "mandate_state")
    owner = ({"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE}
             if gate_ok else {})
    mid = 4100000001

    def mandate_body(start: str, until: str) -> str:
        return (f"MANDATE: agents may approve as {owner.get('login')}, scope all, "
                f"from {start} until {until}")

    MAN = {"id": mid, "user": owner,
           "body": mandate_body(iso(NOW - datetime.timedelta(days=1)),
                                iso(NOW + datetime.timedelta(days=1))),
           "created_at": iso(NOW - datetime.timedelta(days=1)),
           "updated_at": iso(NOW - datetime.timedelta(days=1)),
           f"issue_url": f"https://api.github.com/repos/{g.DEFAULT_REPO}/issues/201"}

    def fp_log(subjects: str) -> str:
        """Subject lines as `git log --first-parent --format=LOG_FORMAT`
        prints them: a `Merge pull request` subject has two parents, any
        other (the squash `<title> (#N)` form) one."""
        recs = []
        for i, subj in enumerate(l for l in subjects.splitlines() if l.strip()):
            sha = f"{i:040x}"
            if re.match(r"[0-9a-f]{40} ", subj):  # an explicit sha prefix
                sha, subj = subj[:40], subj[41:]
            par = f"{'1' * 40} {'2' * 40}" if subj.startswith("Merge ") else "1" * 40
            recs.append(f"{sha}\x1f{par}\x1f{subj}\x1f\x1e")
        return "\n".join(recs)

    bus_calls: list = []  # every argv the bus stub received
    BUS_CLEAR = ("orphans: 0 stranded, 0 superseded; skipped no-body=0 named=0 "
                 "ancestor=0 young=0; origin main b87e8f1")

    def tick(prs=None, runs_at=None, states=None, queue=None, bodies=None,
             train_log=None, workers=None, roster=None, behind=0,
             required_names=("tests", "closures"), gh_extra=None,
             with_mandate=True, handover=H1, merges="", merges24="",
             rows="", behind_handover=0,
             reviews=None, search_counts=None, rate=(4000, 5000),
             graphql=None, procs=None, body_upd=None,
             head_commit_at=None, open_issues="", grep_rows=None,
             plan_text="", bus_refs=None, bus_rc=0, policy_now=None,
             policy_state=None, codeowners_text=None, stamp_tag="v10.0.0",
             record_comments=None, record_rc=0, **kw) -> Tick:
        """A Tick over stubbed gh/git/proc; everything defaults to all-clear."""
        prs = prs if prs is not None else []
        runs_at, states, bodies = runs_at or {}, states or {}, bodies or {}
        gh = Stub()
        for m, rc2, out in (gh_extra or []):
            gh.on(m, rc=rc2, out=out)
        gh.on(("pr", "list"), out=json.dumps(prs))
        gh.on("commits/main", out=H1)
        if required_names is not None:
            gh.on_ruleset_list()
            gh.on("rulesets/42", out="\n".join(required_names))
        else:
            gh.on("rulesets", rc=1, out="no ruleset")
        for sha, runs in runs_at.items():
            gh.on(f"commits/{sha}/check-runs",
                  out="\n".join(json.dumps(r) for r in runs))
        for pr, (state, head) in states.items():
            gh.on((f"pulls/{pr} ", "--jq", ".state"), out=state)
            gh.on((f"pulls/{pr} ", "--jq", ".head.sha"), out=head)
        for n, body in bodies.items():
            gh.on((f"view {n} ", "--jq", ".body"), out=body)
        if record_comments is not None or record_rc:
            rec_id = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py").RECORD_ISSUE
            gh.on(lambda argv, n=rec_id: any(f"issues/{n}/comments?per_page=100" in a and "since=" not in a for a in argv),
                  rc=record_rc, out="API error" if record_rc else json.dumps(record_comments))
        if with_mandate and gate_ok:
            gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
        gh.on("rate_limit", out=json.dumps({"remaining": rate[0],
                                            "limit": rate[1]}))
        for pr, rv in (reviews or {}).items():
            flat = [x for p in rv for x in (p if isinstance(p, list) else [p])]
            gh.on(lambda argv, pr=pr: any(f"pulls/{pr}/reviews" in a and "page=" in a for a in argv),
                  out="".join(json.dumps(x) + "\n" for x in flat))
            gh.on(f"pulls/{pr}/reviews", out=json.dumps(rv))
        # GitHub search answers GET only: a stub that 404s any search call
        # NOT carrying --method GET, so an arm fails loudly on the POST form
        gh.on(lambda argv: "search/issues" in argv and "--method" not in argv,
              rc=1, out="HTTP 404: search is GET-only")
        # and refuses a query naming no `is:issue` with GitHub's 422 (`type:comment` read UNREADABLE every pass)
        gh.on(lambda argv: "search/issues" in argv and not any(a.startswith("q=") and " is:issue " in a + " " for a in argv),
              rc=1, out="HTTP 422: Query must include 'is:issue' or 'is:pull-request'")
        for q, total in (search_counts or {}).items():
            gh.on(("--method", "GET", "search/issues", f"q={q}"),
                  out=str(total))
        gh.on(("--method", "GET", "search/issues"), out="1")
        for q, nodes in (graphql or {}).items():
            gh.on("closingIssuesReferences", out=json.dumps(
                {"data": {"repository": {"pullRequest":
                 {"closingIssuesReferences": {"nodes": nodes}}}}}))
        if body_upd is not None:
            gh.on("updatedAt", out=json.dumps(
                {"data": {"repository": {f"p{n}": {"updatedAt": at}}
                          for n, at in body_upd.items()}}))
        else:
            gh.on("updatedAt", out='{"data":{"repository":{}}}')
        gh.on("issues?state=open", out=open_issues)
        # A pull request's own comments (verdict_levels): none, unless an arm says.
        gh.on(lambda argv: any(x.endswith("/comments?per_page=100") for x in argv), out="[]")
        git = Stub()
        git.on(("fetch",), out="")
        git.on(("ls-remote", "refs/heads/dispatch/fixer-*"), out="")  # UNDISPATCHED: no seat refs unless an arm says
        git.on(("merge-base", "--is-ancestor"), rc=0)
        git.on(("merge-base", "origin/main"), out=V)
        git.on(("diff", "--no-renames", "--name-only"), out=kw.pop("files", "dev/programme/delivery/9.md"))
        git.on(("grep",), rc=0 if grep_rows else 1, out=grep_rows or "")
        git.on(f"origin/main:{PLAN}", out=plan_text)
        git.on(("show", "-s"), out=head_commit_at or iso(NOW - datetime.timedelta(hours=2)))
        git.on(("--format=%H %ct %s",),
               out=f"{policy_now or 'f' * 40} {int(NOW.timestamp())} the policy subject")
        git.on(("rev-list", "--count", f"{handover}..origin/main"),
               out=str(behind_handover))
        git.on(("rev-list", "--count", f"{H1}..origin/main"), out=str(behind))
        git.on(("rev-list",), out="0")
        git.on(f"origin/main:{CODEOWNERS}",
               out=codeowners_text or "/CLAUDE.md @tvofi\n")
        git.on(f"origin/main:{HANDOVER}", out=f"updated-for: {handover}\n")
        git.on(("--first-parent", "--since=24 hours ago"), out=fp_log(merges24))
        git.on(("describe", "--tags", "--abbrev=0", "--match", "v*", "origin/main"),
               rc=0 if stamp_tag else 128, out=stamp_tag or "fatal: No names found")
        if stamp_tag:
            git.on(("--first-parent", f"{stamp_tag}..origin/main"), out=fp_log(merges))
        # `--merges` keeps two-parent commits only, as git does: the reading
        # unrecorded() replaced, in either log form, sees no squash merge
        two = "\n".join(l for l in merges.splitlines() if l[41:].startswith("Merge "))
        git.on(("--merges", "--format=%H %s"), out=two)
        git.on(("--first-parent",), out=fp_log(rows))
        git.on(("cat-file", "-e"), rc=1)  # rows missing unless a stub says otherwise
        kw.setdefault("relay_log", os.devnull)  # hermetic: never the host's relay log
        if "state_dir" not in kw:  # nor its opener's state: a present, empty open-driver dir
            (tmp / "state-ok" / "open-driver").mkdir(parents=True, exist_ok=True)
            kw["state_dir"] = str(tmp / "state-ok")
        kw.setdefault("bus_state", str(tmp / "no-bus"))  # nor its dispatch record
        # hermetic: never the real carry_audit; the routing-invariants read is clean
        kw.setdefault("carry", lambda argv: (0, ["CARRY-ROSTER: stub; 0 stranded carry(ies)"]))
        t = Tick("o/r", str(kw.pop("checkout", ROOT)), queue=queue,
                 train_log=train_log, workers_file=workers, roster_file=roster,
                 gh=gh, git=git, proc=procs or (lambda pattern: []),
                 bus=(lambda argv: bus_calls.append(argv) or (bus_rc, bus_refs))
                 if bus_refs is not None
                 else (lambda argv: (0, [BUS_CLEAR])), now=NOW, policy_state=policy_state,
                 **kw)
        return t

    def git_factory(files="dev/programme/delivery/9.md", show=None, behind="0"):
        show = {"origin/main:" + HANDOVER: f"updated-for: {H1}\n",
                "origin/main:" + CODEOWNERS: "/CLAUDE.md @tvofi\n",
                **(show or {})}

        def git(argv):
            if argv[:1] == ["fetch"]:
                return 0, ""
            if argv[:2] == ["merge-base", "--is-ancestor"]:
                return 1, ""  # every verdict is moved, in these arms
            if argv[:1] == ["merge-base"]:
                return 0, V
            if argv[:1] == ["diff"]:
                return 0, files
            if argv[:1] == ["show"]:
                return (0, show[argv[1]]) if argv[1] in show else (1, "no show")
            if argv[:1] == ["log"]:
                if "--format=%H %ct %s" in argv:
                    return 0, f"{'f' * 40} 0 the policy subject"
                return 0, ""
            if argv[:1] == ["cat-file"]:
                return 1, ""
            if argv[:1] == ["ls-remote"]:
                return 0, ""  # no design or verdict refs
            if argv[:2] == ["rev-list", "--count"]:
                return 0, behind if "origin/main" in argv[2] and \
                    argv[2].startswith(H1) else "0"
            return 1, f"NO STUB git {' '.join(argv[:3])}"

        return git

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        version = tmp / "checkout"
        version.mkdir()
        (version / "VERSION").write_text("7.0.0\n")
        (version / ".github" / "workflows").mkdir(parents=True)
        qfile, wfile, rfile, log = (tmp / "q.json", tmp / "workers.json",
                                    tmp / "roster.json", tmp / "train.log")

        # ---- TRAIN ----
        qfile.write_text(json.dumps([{"pr": 1, "verdict": V},
                                     {"pr": 2, "verdict": V}]))
        t = tick(prs=[pr_obj(2, H1)], states={1: ("merged", H2), 2: ("open", H1)},
                 queue=str(qfile))
        t.train()
        a, f = check("TRAIN", [
            ("dead train reported", any("train not alive" in l["text"]
                                        for l in t.sections["TRAIN"])),
            ("stale merged entry flagged", any("stale queue entries" in x["text"]
                                               and "#1" in x["text"]
                                               for x in t.findings)),
            ("unmerged entry counted", any("holds 1 unmerged" in l["text"]
                                           for l in t.sections["TRAIN"])),
        ])
        total, failed = total + a, failed + f
        # The t16 shape (2026-10-18): every queued PR merged, one outside the
        # train. REST reads `closed` for a merged PR, so the stub says so; the
        # open set (one `gh pr list`) holds only PRs the queue does not name.
        q16 = tmp / "q16.json"
        q16.write_text(json.dumps([{"pr": p, "verdict": V} for p in (2379, 2394, 2416)]))
        t = tick(prs=[pr_obj(2420, H1)], queue=str(q16),
                 states={p: ("closed", H2) for p in (2379, 2394, 2416)})
        t.train()
        tl = [l["text"] for l in t.sections["TRAIN"]]
        t_bad = tick(prs=[], queue=str(q16), gh_extra=[(("pr", "list"), 1, "HTTP 502")])
        t_bad.train()
        t_rp = tick(prs=[pr_obj(2394, H1)], queue=str(q16),
                    states={p: ("closed", H2) for p in (2379, 2394, 2416)})
        t_rp.replan()
        a, f = check("TRAIN queue: OPEN is the only unmerged", [
            ("null control: a queue whose entries are all merged prints no train-not-alive line",
             not any("train not alive" in x or "unmerged" in x for x in tl)),
            ("and says no train runs with no OPEN entry, unflagged",
             "no train running (the queue holds no OPEN entry)" in tl),
            ("and flags the three entries to drop",
             any("stale queue entries" in x["text"] and "#2379, #2394, #2416" in x["text"]
                 for x in t.findings)),
            ("an open set it cannot read counts every entry unmerged, and says so",
             any("holds 3 unmerged" in l["text"] and "train not alive" in l["text"] and l["flag"]
                 for l in t_bad.sections["TRAIN"])
             and any("UNREADABLE: the open pull requests" in x["text"] for x in t_bad.findings)),
            ("REPLAN: a queued PR not OPEN is to prune; an OPEN one is not",
             any("#2379 not OPEN" in x["text"] for x in t_rp.findings)
             and not any("#2394 not OPEN" in x["text"] for x in t_rp.findings)),
        ])
        total, failed = total + a, failed + f
        def gated_tick(gate):
            ro = {"groups": [{"group": "G-OWN", "issues": [7], "owner_gate": gate,
                              "resume": {"stage": "not-started"}},
                             {"group": "G-NONE", "resume": {"stage": "not-started"}}]}
            rf = tmp / f"gate-{abs(hash(gate))}.json"
            rf.write_text(json.dumps(ro))
            tg = tick(prs=[], queue=str(q16), roster=str(rf),
                      states={p: ("closed", H2) for p in (2379, 2394, 2416)})
            tg.replan()
            return tg
        tg_cov = gated_tick("code-owned: .claude/hooks/ (mandate 6329234399)")
        tg_own = gated_tick("owner decision after the probe")
        a, f = check("REPLAN owner gates: only a decision not yet taken flags", [
            ("a mandate-covered gate prints one informational line, no flag",
             any("1 group(s) with an owner gate" in l["text"] and not l["flag"]
                 for l in tg_cov.sections["REPLAN"])
             and not any("blocked on owner" in x["text"] for x in tg_cov.findings)),
            ("a covered gate costs no issues read",
             not any("issues/7" in " ".join(c) for c in tg_cov._gh.calls)),
            ("an owner gate is flagged blocked on owner",
             any("1 group(s) blocked on owner" in x["text"] for x in tg_own.findings)),
        ])
        total, failed = total + a, failed + f
        ri_calls: list = []
        ri_out = ["STRANDED R10-X (absorbed) carry[0]: 'c'",
                  "CARRY-ROSTER: r.json at origin/r10; 1 stranded carry(ies)"]
        tg_roster_path = str(tmp / "ri-roster.json")
        Path(tg_roster_path).write_text(json.dumps({"groups": [
            {"group": "G-RI", "resume": {"stage": "not-started"}}]}))
        tri = tick(queue=str(q16), roster=tg_roster_path, gh_extra=[(("issue", "list"), 0, '[{"number": 5}]')],
                   carry=lambda argv: ri_calls.append(argv) or (1, ri_out))
        tri.replan()
        tri0 = tick(queue=str(q16), roster=tg_roster_path,
                    carry=lambda argv: (0, ["CARRY-ROSTER: r.json; 0 stranded carry(ies)"]))
        tri0.replan()
        a, f = check("REPLAN routing invariants at tick level", [
            ("a stranded carry flags one line naming the command",
             any("routing invariants broken" in x["text"] and "carry_audit.py" in x["text"]
                 for x in tri.findings)),
            ("the row is printed", any("STRANDED R10-X" in x["text"] for x in tri.findings)),
            ("the roster call carries --open-issues when gh answers",
             bool(ri_calls) and "--open-issues" in ri_calls[0] and "roster" in ri_calls[0]),
            ("null: a clean roster flags nothing from the invariant",
             not any("routing invariants" in x["text"] for x in tri0.findings)),
        ])
        total, failed = total + a, failed + f

        def ri_tick(carry, gh_extra=None):
            t_ = tick(queue=str(q16), roster=tg_roster_path, gh_extra=gh_extra or [], carry=carry)
            try:
                t_.replan()
            except OSError:  # an escaped tool error is a missing line, read as a FAIL, not a crash
                pass
            return t_

        def ri_unreadable(t_):
            return (any("UNREADABLE: roster invariants" in x["text"] for x in t_.findings)
                    and not any("routing invariants broken" in x["text"] for x in t_.findings))

        def ri_raise(argv):
            raise OSError("carry_audit.py: cannot exec")

        ri_bad_calls: list = []
        t_os = ri_tick(ri_raise)
        ri_tick(lambda argv: ri_bad_calls.append(argv) or (0, ["CARRY-ROSTER: r.json; 0 stranded carry(ies)"]),
                gh_extra=[(("issue", "list"), 0, "not json")])
        a, f = check("REPLAN routing invariants: an unreadable tool is never clean", [
            ("exit 2 with no summary (a REFUSED roster ref) is one UNREADABLE line",
             ri_unreadable(ri_tick(lambda argv: (2, ["carry_audit: REFUSED cannot list origin/x"])))),
            ("exit 2 with a summary is still UNREADABLE (the rc arm alone)",
             ri_unreadable(ri_tick(lambda argv: (2, ["CARRY-ROSTER: r.json; 0 stranded carry(ies)"])))),
            ("exit 0 with no summary is UNREADABLE (the summary arm alone)",
             ri_unreadable(ri_tick(lambda argv: (0, ["something else"])))),
            ("an OSError from the tool is one UNREADABLE line naming it",
             ri_unreadable(t_os) and any("cannot exec" in x["text"] for x in t_os.findings)),
            ("a non-JSON issue list drops --open-issues and still runs the roster call",
             len(ri_bad_calls) == 1 and "roster" in ri_bad_calls[0]
             and "--open-issues" not in ri_bad_calls[0]),
        ])
        total, failed = total + a, failed + f
        t = tick(procs=lambda pattern: [(11, "python3 merge_train.py"),
                                        (12, "python3 merge_train.py")])
        t.train()
        a, f = check("TRAIN race", [
            ("two trains flagged as a race", any("merge race" in x["text"]
                                                 for x in t.findings)),
            ("one train not flagged",
             True),  # covered by the dead-train arm above (0 procs, no flag)
        ])
        total, failed = total + a, failed + f
        log.write_text("step lines\nTRAIN STOPPED ci: #9 red: x\n")
        (tmp / "train.rc").write_text("TRAIN_RC=1\n")
        t = tick(train_log=str(log))
        t.train()
        a, f = check("TRAIN stop", [
            ("TRAIN STOPPED flagged", any("last run stopped" in x["text"]
                                          for x in t.findings)),
            ("nonzero rc flagged", any("exited 1" in x["text"]
                                       for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- PRS ----
        q13 = tmp / "q13.json"
        q13.write_text(json.dumps([{"pr": 13, "verdict": V}]))
        t = tick(prs=[pr_obj(10, "d" * 40, ms="BLOCKED"), pr_obj(11, H2),
                      pr_obj(12, H2), pr_obj(13, H2), pr_obj(14, H1)],
                 runs_at={H2: [run_obj("tests", conclusion="failure"),
                               run_obj("briefs", conclusion="failure")],
                          "d" * 40: [], H1: [run_obj("tests")]},
                 bodies={11: "## Red checks\n\nbriefs: answered\n"},
                 states={13: ("open", H2)}, queue=str(q13),
                 required_names=("tests", "closures"))
        t.checkout = str(version)
        t.git = git_factory(files="custom_components/x.py")
        t.prs(["tests", "closures"])
        a, f = check("PRS", [
            ("red unanswered flagged (tests)", any("#11" in x["text"]
                                                   and "unanswered" in x["text"]
                                                   and "tests" in x["text"]
                                                   for x in t.findings)),
            ("answered red not flagged", not any(
                "#11" in x["text"] and "briefs" in x["text"]
                and "unanswered" in x["text"] for x in t.findings)),
            ("zero runs flagged", any("#10" in x["text"] and "ZERO check runs"
                                      in x["text"] for x in t.findings)),
            ("dirty/blocked flagged", any("#10" in x["text"] and "BLOCKED"
                                          in x["text"] for x in t.findings)),
            ("twins flagged", any("twin open PRs" in x["text"]
                                  and "#11" in x["text"] and "#12" in x["text"]
                                  for x in t.findings)),
            ("missing row flagged (13)", any("#13" in x["text"]
                                             and "no delivery row" in x["text"]
                                             for x in t.findings)),
            ("verdict moved no carry flagged (13)",
             any("#13" in x["text"] and "no carry" in x["text"]
                 for x in t.findings)),
            ("absent required flagged (14)", any("#14" in x["text"]
                                                 and "ABSENT" in x["text"]
                                                 for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # R10-TICK a: a required job gated on its `needs` has no check run
        # yet; with a sibling in flight (not stuck) it is WAITING, not ABSENT,
        # on the PRS arm and on the MAIN arm. A run in flight past 2x the
        # critical-path median is stuck and explains nothing: ABSENT again.
        (version / "tests").mkdir(exist_ok=True)
        (version / "tests" / "ci_budgets.json").write_text(
            json.dumps({"critical_path_minutes": 61.0}))
        fresh_run = NOW - datetime.timedelta(minutes=10)
        stuck_run = NOW - datetime.timedelta(hours=10)

        def lines(t, section):
            return [x["text"] for x in t.sections.get(section, [])]

        def gated(started, arm):
            runs = [run_obj("coverage", status="in_progress", conclusion=None,
                            started=started), run_obj("tests")]
            t = tick(prs=[pr_obj(17, H1)], runs_at={H1: runs},
                     required_names=("tests", "closures"),
                     checkout=str(version))
            t.git = git_factory(files="custom_components/x.py")
            if arm == "PRS":
                t.prs(["tests", "closures"])
            else:
                t.main()
            return t, lines(t, arm)

        for arm in ("PRS", "MAIN"):
            t, ls = gated(fresh_run, arm)
            a, f = check(f"{arm} needs-gated job", [
                ("waiting named, unflagged", any(
                    "WAITING" in l and "closures" in l for l in ls)
                    and not any("ABSENT" in x["text"] for x in t.findings)),
            ])
            total, failed = total + a, failed + f
            t, ls = gated(stuck_run, arm)
            a, f = check(f"{arm} stuck sibling", [
                ("ABSENT flagged under a stuck run", any(
                    "ABSENT" in x["text"] and "closures" in x["text"]
                    for x in t.findings)),
                ("no WAITING under a stuck run", not any(
                    "WAITING" in l for l in ls)),
            ])
            total, failed = total + a, failed + f
        t = tick(prs=[], runs_at={H1: [run_obj("tests")]},
                 required_names=("tests", "closures"), checkout=str(version))
        t.git = git_factory()
        t.main()
        a, f = check("MAIN settled null control", [
            ("settled + missing -> ABSENT flagged", any(
                "ABSENT" in x["text"] and "closures" in x["text"]
                for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(checkout=str(version))
        inflight = {"c": {"status": "queued", "started_at": iso(fresh_run)}}
        stuck_f = {"c": {"status": "queued", "started_at": iso(stuck_run)}}
        done = {"c": {"status": "completed"}}
        a, f = check("split_absent", [
            ("in flight -> waiting",
             t.split_absent(["closures"], inflight) == (["closures"], [])),
            ("settled -> absent (null control)",
             t.split_absent(["closures"], done) == ([], ["closures"])),
            ("stuck -> absent",
             t.split_absent(["closures"], stuck_f) == ([], ["closures"])),
        ])
        total, failed = total + a, failed + f
        t.checkout = str(tmp / "no-budgets")
        a, f = check("split_absent unbounded", [
            ("unreadable median -> absent",
             t.split_absent(["closures"], inflight) == ([], ["closures"])),
        ])
        total, failed = total + a, failed + f

        # R10-TICK c: no invalid-escape SyntaxWarning when this file compiles
        import warnings
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            compile(Path(__file__).read_text(encoding="utf-8"), __file__, "exec")
        a, f = check("compile clean", [
            ("no SyntaxWarning on compile", not any(
                issubclass(w_.category, (SyntaxWarning, DeprecationWarning))
                for w_ in caught)),
        ])
        total, failed = total + a, failed + f

        # behind-main arm
        t = tick(prs=[pr_obj(15, H1)], runs_at={H1: [run_obj("tests")]},
                 behind=40, behind_max=25)
        t.checkout = str(version)
        t.git = git_factory(behind="40")
        t.prs(["tests"])
        a, f = check("PRS behind", [
            ("badly-behind flagged", any("#15" in x["text"]
                                         and "commits behind main" in x["text"]
                                         for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(prs=[pr_obj(16, H1)], runs_at={H1: [run_obj("tests")]},
                 behind=9)
        t.checkout = str(version)
        t.git = git_factory(behind="9")
        t.prs(["tests"])
        a, f = check("PRS behind default", [
            ("modestly-behind not flagged at the default 25",
             not any("commits behind main" in x["text"] for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # claims arms
        for stamp, want in (("6.9.9", True), ("7.0.0", False),
                            ("7.0.0-commented", False)):
            raw = f"claims-for: {stamp}\n" if not stamp.endswith("commented") \
                else f"# claims-for: {stamp.removesuffix('-commented')}\n"
            t = tick(prs=[pr_obj(14, H1)], runs_at={H1: [run_obj("tests")]})
            t.checkout = str(version)
            t.git = git_factory(
                files="dev/programme/delivery/1.md\ntests/golden/claimed_drift.txt",
                show={f"{H1}:tests/golden/claimed_drift.txt": raw})
            t.prs(["tests"])
            a, f = check("PRS claims", [
                (f"claims-for {stamp} {'flagged' if want else 'not flagged'}",
                 any("#14" in x["text"] and "claims-for" in x["text"]
                     for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # ---- WORKERS ----
        wfile.write_text(json.dumps([
            {"seat": "moved", "pr": 20, "head": H1,
             "dispatched_at": iso(NOW), "agent_kind": "fixer"},
            {"seat": "ciwait", "pr": 21, "head": H2,
             "dispatched_at": iso(NOW - datetime.timedelta(hours=1)),
             "agent_kind": "fixer"},
            {"seat": "fresh-nopr", "pr": None, "head": None,
             "dispatched_at": iso(NOW), "agent_kind": "fixer"},
            {"seat": "old-nopr", "pr": None, "head": None,
             "dispatched_at": iso(NOW - datetime.timedelta(hours=5)),
             "agent_kind": "fixer"},
        ]))
        t = tick(workers=str(wfile),
                 runs_at={H2: [run_obj("tests", started=NOW, done=NOW)]},
                 states={20: ("open", H2), 21: ("open", H2)})
        t.workers()
        txt = [l["text"] for l in t.sections["WORKERS"]]
        a, f = check("WORKERS", [
            ("DONE? on head move", any(x.startswith("moved: DONE?") for x in txt)),
            ("OK on new CI completion", any(x.startswith("ciwait: OK")
                                            for x in txt)),
            ("OK fresh no-pr", any(x.startswith("fresh-nopr: OK") for x in txt)),
            ("STALLED? old no-pr", any(x.startswith("old-nopr: STALLED?")
                                       for x in txt)),
        ])
        total, failed = total + a, failed + f
        t = tick(workers=str(wfile),
                 runs_at={H2: [run_obj("tests", started=NOW - datetime.timedelta(hours=2),
                                       done=NOW - datetime.timedelta(hours=2))]},
                 states={20: ("open", H1), 21: ("open", H2)})
        t.workers()
        txt = [l["text"] for l in t.sections["WORKERS"]]
        a, f = check("WORKERS stalled", [
            ("STALLED? on no new CI", any(x.startswith("ciwait: STALLED?")
                                          for x in txt)),
            ("head-move not re-flagged at same head",
                 not any(x.startswith("moved: DONE?") for x in txt)),
        ])
        total, failed = total + a, failed + f

        # the grace window: no new CI, inside it and past it
        gfile = Path(str(wfile) + ".grace")
        gfile.write_text(json.dumps([
            {"seat": name, "pr": 21, "head": H2, "agent_kind": "fixer",
             "dispatched_at": iso(NOW - datetime.timedelta(hours=h))}
            for name, h in (("inside", 0.2), ("past", 1.0))]))
        old = NOW - datetime.timedelta(hours=2)
        t = tick(workers=str(gfile),
                 runs_at={H2: [run_obj("tests", started=old, done=old)]},
                 states={21: ("open", H2)})
        t.workers()
        txt = [l["text"] for l in t.sections["WORKERS"]]
        a, f = check("WORKERS grace", [
            ("inside the window reads the grace line",
             any(x.startswith("inside: OK") and "CI grace" in x for x in txt)),
            ("past the window reads STALLED?",
             any(x.startswith("past: STALLED?") for x in txt)),
        ])
        total, failed = total + a, failed + f

        # main() passes --grace-hours to the Tick it builds
        seen: list = []

        class _SpyTick(Tick):
            def run(self, only=None):
                seen.append(self.grace_hours)
                return {}

        real_tick, real_argv = Tick, sys.argv
        globals()["Tick"] = _SpyTick
        try:
            for extra in (["--grace-hours", "5"], []):
                sys.argv = [SELF, "--json", *extra]
                with contextlib.redirect_stdout(io.StringIO()):
                    main()
        finally:
            globals()["Tick"], sys.argv = real_tick, real_argv
        a, f = check("main --grace-hours", [
            ("--grace-hours 5 reaches Tick.grace_hours", seen[:1] == [5.0]),
            ("null control: without the flag it is 0.5", seen[1:] == [0.5]),
        ])
        total, failed = total + a, failed + f

        # ---- PLAN ----
        rfile.write_text(json.dumps({"groups": [
            {"group": "A", "resume": {"stage": "done"}},
            {"group": "B", "resume": {"stage": "not-started"}, "after": ["A"]},
            {"group": "C", "resume": {"stage": "not-started"}, "after": ["B"]},
            {"group": "D", "resume": {"stage": "fixing"}, "after": []},
            {"group": "E", "resume": {"stage": "deferred"}},
        ]}))
        t = tick(roster=str(rfile))
        t.plan()
        txt = [l["text"] for l in t.sections["PLAN"]]
        a, f = check("PLAN", [
            ("unblocked B flagged", any(x["text"].startswith("B: UNBLOCKED")
                                        for x in t.findings)),
            ("C blocked by B", any(x.startswith("C: blocked by B") for x in txt)),
            ("in-progress D not flagged", any(x.startswith("D: in progress")
                                              for x in txt)
             and not any(x["text"].startswith("D:") for x in t.findings)),
            ("deferred E stays deferred", any(x.startswith("E: deferred")
                                              for x in txt)
             and not any(x["text"].startswith("E:") for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- PLAN: which roster at a ref (R10-TICK b) ----
        # A round-10 tree carries round 9's roster too. The tick reads the
        # newest round unless --roster-path names one; no roster at all is
        # UNREADABLE, never a silent read of another round's groups.
        r9p = "dev/programme/rosters/wave-r9-groups.json"
        r10p = "dev/programme/rosters/wave-r10-groups.json"
        r9g = json.dumps({"groups": [
            {"group": "R9-X", "resume": {"stage": "not-started"}}]})
        r10g = json.dumps({"groups": [
            {"group": "R10-A", "resume": {"stage": "done"}},
            {"group": "R10-B", "resume": {"stage": "not-started"},
             "after": ["R10-A"]}]})

        def ref_tick(listing, **kw2):
            t2 = tick(roster_ref="origin/r10", **kw2)
            t2._git.on(("ls-tree", "origin/r10"), out=listing)
            t2._git.on(f"origin/r10:{r9p}", out=r9g)
            t2._git.on(f"origin/r10:{r10p}", out=r10g)
            t2.plan()
            return t2, [l["text"] for l in t2.sections["PLAN"]]

        t, txt = ref_tick(f"{r9p}\n{r10p}\n")
        t9, txt9 = ref_tick(f"{r9p}\n{r10p}\n", roster_path=r9p)
        t0, txt0 = ref_tick("dev/programme/rosters/README.md\n")
        a, f = check("PLAN roster", [
            ("two rosters: the newest round's group is unblocked",
             any(x["text"].startswith("R10-B: UNBLOCKED") for x in t.findings)),
            ("two rosters: no round-9 group is read",
             not any("R9-X" in x for x in txt)),
            ("the roster read is named", f"roster origin/r10:{r10p}" in txt),
            ("--roster-path wins over the newest",
             any(x["text"].startswith("R9-X: UNBLOCKED") for x in t9.findings)
             and not any("R10-" in x for x in txt9)),
            ("no roster at the ref is UNREADABLE, loudly",
             any("UNREADABLE: roster at origin/r10" in x["text"]
                 for x in t0.findings) and not any("R9-X" in x for x in txt0)),
        ])
        total, failed = total + a, failed + f

        # ---- PLAN: the default ref is the round's roster branch (O17) ----
        # No --roster-ref: roster_lib.default_roster_ref over the tick's own
        # git. The branch present reads it; absent reads main and says so.
        rb = "origin/handoff/audit-r10-roster"

        def default_tick(branch_rc):
            t2 = tick()
            t2._git.on(("ls-tree", "origin/main"), out=f"{r10p}\n")
            t2._git.on(("rev-parse", "--verify", rb), rc=branch_rc)
            t2._git.on(("diff", "--quiet", f"{rb}...origin/main"), rc=0)
            t2._git.on(("ls-tree", rb), out=f"{r10p}\n")
            t2._git.on(f"{rb}:{r10p}", out=r10g)
            t2._git.on(f"origin/main:{r10p}", out=r9g.replace("R9-X", "MAIN-ONLY"))
            t2.plan()
            return t2, [l["text"] for l in t2.sections["PLAN"]]

        tb, txtb = default_tick(0)
        tm, txtm = default_tick(1)
        a, f = check("PLAN default roster ref", [
            ("the round branch present: it is read", f"roster {rb}:{r10p}" in txtb
             and any(x["text"].startswith("R10-B: UNBLOCKED") for x in tb.findings)),
            ("and no note is printed", not any(x.startswith("roster ref:") for x in txtb)),
            ("the branch absent: main is read (null control)",
             f"roster origin/main:{r10p}" in txtm and not any("R10-B" in x for x in txtm)),
            ("and the note says the branch is absent",
             any(x.startswith("roster ref:") and "absent" in x for x in txtm)),
        ])
        total, failed = total + a, failed + f

        # ---- MAIN ----
        gh = Stub()
        gh.on("commits/main", out=H1)
        gh.on_ruleset_list()
        gh.on("rulesets/42", out="tests\nclosures\n")
        gh.on(f"commits/{H1}/check-runs",
              out=json.dumps(run_obj("tests", conclusion="failure")) + "\n"
              + json.dumps(run_obj("record-autofix", conclusion="failure")))
        gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
        t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
        t.main()
        a, f = check("MAIN", [
            ("red required on main flagged", any("REQUIRED not green" in x["text"]
                                                 and "tests" in x["text"]
                                                 for x in t.findings)),
            ("nightly-class red named", any("record-autofix" in x["text"]
                                            for x in t.findings)),
            ("mandate reported", any(l["text"].startswith("mandate:")
                                     for l in t.sections["MAIN"])),
        ])
        total, failed = total + a, failed + f

        # ---- MAIN: D-1 (R10-CI-LAYOUT PR 1). record-autofix left the Tests
        # push run for nightly.yml, so its red no longer reddens Tests; the
        # tick must still flag it. It reads per-commit check runs, whatever
        # workflow wrote them, so what is pinned is the name: every
        # nightly.yml job that runs on a push to main -- read off the
        # workflow, not listed here -- is one NIGHTLY_CLASS flags, and the
        # tick names it red beside a green required set.
        wf = (ROOT / ".github/workflows/nightly.yml").read_text().split("\njobs:\n", 1)[1]
        on_push = []
        for job in re.findall(r"(?m)^  ([A-Za-z][\w-]*):\n", wf):
            body = re.search(rf"(?ms)^  {re.escape(job)}:\n(.*?)(?=^  [A-Za-z]|\Z)", wf).group(1)
            cond = " ".join((re.search(r"(?ms)^    if: >-\n((?:      .*\n)+)|^    if: (.*)$", body)
                             or re.match("", "")).group(0).split())
            if "'push'" in cond and "!= 'push'" not in cond:
                on_push.append(job)
        gh = Stub()
        gh.on("commits/main", out=H1)
        gh.on_ruleset_list()
        gh.on("rulesets/42", out="tests\nclosures\n")
        gh.on(f"commits/{H1}/check-runs",
              out="\n".join(json.dumps(run_obj(n)) for n in ("tests", "closures"))
              + "".join("\n" + json.dumps(run_obj(j, conclusion="failure")) for j in on_push))
        gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
        t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
        t.main()
        a, f = check("MAIN D-1", [
            ("nightly.yml's push-run jobs are exactly the record beat", on_push == ["record-autofix"]),
            ("each is a name the tick flags", all(NIGHTLY_CLASS.search(j) for j in on_push)),
            ("and its red is named with the required set green",
             any("non-required red" in x["text"] and "record-autofix" in x["text"]
                 for x in t.findings)
             and not any("REQUIRED not green" in x["text"] for x in t.findings)),
            ("null control: a beat renamed out of the class would not be flagged",
             not NIGHTLY_CLASS.search("delivery-beat")),
        ])
        total, failed = total + a, failed + f

        # ---- MAIN under the umbrella (R10-CI-LAYOUT P2b, DESIGN-P2 9 item
        # 11): the ruleset is [gate], so every unit check is non-required to
        # GitHub; `tests / closures` matches NIGHTLY_CLASS and would print as a
        # nightly red. The classes read gate_required as well, so it is not.
        def umbrella(names_red):
            gh = Stub()
            gh.on("commits/main", out=H1)
            gh.on_ruleset_list()
            gh.on("rulesets/42", out="gate\n")
            gh.on(f"commits/{H1}/check-runs", out="\n".join(
                json.dumps(run_obj(n, conclusion="failure" if n in names_red else "success"))
                for n in ("gate", "tests / closures", "tests / fast (3.14)", "record-autofix")))
            gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
            t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
            t.main()
            return [x["text"] for x in t.findings]
        got = umbrella({"gate", "tests / closures", "record-autofix"})
        a, f = check("MAIN umbrella item 11", [
            ("PR_ONLY agrees with merge_train's (empty)", PR_ONLY == mt.PR_ONLY == ()),
            ("a red gate is REQUIRED not green",
             any("REQUIRED not green: gate" in x for x in got)),
            ("a red unit check is never classed nightly/non-required",
             not any("non-required red" in x and "tests / closures" in x for x in got)),
            ("null control: record-autofix, which gate never owes, is still a non-required red",
             any("non-required red" in x and "record-autofix" in x for x in got)),
            ("null control: a green gate with only record-autofix red reads main green on the required set",
             not any("REQUIRED not green" in x for x in umbrella({"record-autofix"}))),
        ])
        total, failed = total + a, failed + f

        # ---- MAIN: a lane GitHub cancelled for a newer run in its own
        # concurrency group is superseded, not red (rerun-stale-contract on
        # f58b14c1: a workflow_run follower of a PR head attaches to main's
        # tip, and R10-FOLLOWER-DEBOUNCE's cancel-in-progress cancels it by
        # design). Its annotation is GitHub's own record of why; any other
        # cancellation, or an unreadable annotation list, stays red.
        sup = ("Canceling since a higher priority waiting request for "
               f"follower-{H2} exists")
        for label, ann, want_red in (
                ("concurrency-superseded", [{"message": sup}], False),
                ("cancelled otherwise (null control)",
                 [{"message": "The operation was canceled."}], True),
                ("annotations unreadable (fails closed)", None, True)):
            gh = Stub()
            gh.on("commits/main", out=H1)
            gh.on_ruleset_list()
            gh.on("rulesets/42", out="tests\n")
            gh.on(f"commits/{H1}/check-runs",
                  out=json.dumps(run_obj("tests")) + "\n" + json.dumps(
                      run_obj("rerun-stale-contract", conclusion="cancelled",
                              cid=119215715286)))
            gh.on("check-runs/119215715286/annotations",
                  rc=0 if ann is not None else 1,
                  out=json.dumps(ann) if ann is not None else "HTTP 502")
            gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
            t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
            t.main()
            txt = [l["text"] for l in t.sections["MAIN"]]
            briefed = any("main-red rerun-stale-contract" in x["text"]
                          for x in t.findings)
            a, f = check(f"MAIN cancelled lane: {label}", [
                (f"brief {'present' if want_red else 'absent'}", briefed == want_red),
                ("superseded line iff superseded",
                 any("superseded" in x and "rerun-stale-contract" in x
                     for x in txt) == (not want_red)),
                ("main still reads green on its required contexts",
                 any(x.startswith(f"main {H1[:12]} green") for x in txt)),
            ])
            total, failed = total + a, failed + f
        # A required context superseded at the tip leaves the tip without its
        # verdict: still REQUIRED not green, and its annotations never read.
        gh = Stub()
        gh.on("commits/main", out=H1)
        gh.on_ruleset_list()
        gh.on("rulesets/42", out="tests\n")
        gh.on(f"commits/{H1}/check-runs", out=json.dumps(
            run_obj("tests", conclusion="cancelled", cid=119215715286)))
        gh.on("check-runs/119215715286/annotations", out=json.dumps([{"message": sup}]))
        gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
        t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
        t.main()
        txt = [l["text"] for l in t.sections["MAIN"]]
        a, f = check("MAIN superseded required context stays red", [
            ("REQUIRED not green", any("REQUIRED not green: tests" in x for x in txt)),
            ("no superseded line", not any("superseded" in x for x in txt)),
            ("annotations not read",
             not any("annotations" in " ".join(c) for c in gh.calls)),
        ])
        total, failed = total + a, failed + f
        # Only a cancelled lane is read: a failure carrying the same note is
        # red, and its annotations are never fetched (one read per cancel).
        gh = Stub()
        gh.on("check-runs/119215715286/annotations", out=json.dumps([{"message": sup}]))
        t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
        a, f = check("MAIN failed lane is never superseded", [
            ("failure: not superseded", not t.superseded(
                run_obj("x", conclusion="failure", cid=119215715286))),
            ("and no annotation read", not gh.calls),
        ])
        total, failed = total + a, failed + f
        # A body that is not a list (null, or an error object carrying the
        # same text) is not GitHub's annotation list: red, never a crash.
        for label, body in (("null", "null"), ("object", json.dumps({"message": sup}))):
            gh = Stub()
            gh.on("check-runs/119215715286/annotations", out=body)
            t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(), now=NOW)
            try:
                got = t.superseded(run_obj("x", conclusion="cancelled", cid=119215715286))
            except Exception as e:  # noqa: BLE001 -- a crash is the failure shown
                got = repr(e)
            a, f = check(f"MAIN annotations body {label}", [
                ("not superseded", got is False)])
            total, failed = total + a, failed + f

        # mandate in force / expired, through the gate's own reader
        if gate_ok:
            for label, body, want_flag in (
                    ("in force", MAN["body"], False),
                    ("expired", mandate_body(iso(NOW - datetime.timedelta(days=1)),
                                             iso(NOW - datetime.timedelta(hours=1))),
                     True)):
                gh = Stub()
                gh.on("issues/comments/", out=json.dumps(dict(
                    MAN, body=body, updated_at=MAN["created_at"])))
                gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
                t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=Stub(),
                         now=NOW, mandate_id=mid)
                t.mandate("MAIN")
                line = next((l for l in t.sections["MAIN"]
                             if l["text"].startswith("mandate:")), None)
                a, f = check("MAIN mandate", [
                    (f"mandate {label}: line flag == {want_flag}",
                     line is not None and line["flag"] == want_flag),
                ])
                total, failed = total + a, failed + f

        # pins drift
        wf = version / ".github" / "workflows"
        s1 = "1" * 40
        s2 = "2" * 40
        (wf / "a.yml").write_text(f"  - uses: actions/checkout@{s1}\n")
        (wf / "b.yml").write_text(f"  - uses: actions/checkout@{s2}\n")
        t = tick(checkout=str(version))
        t.pins("MAIN")
        arms = [("pin drift flagged", any("action-pin drift" in x["text"]
                                          and "actions/checkout" in x["text"]
                                          for x in t.findings))]
        (wf / "b.yml").write_text(f"  - uses: actions/checkout@{s1}\n")
        t = tick(checkout=str(version))
        t.pins("MAIN")
        arms.append(("matching pins not flagged",
                     not any("action-pin drift" in x["text"] for x in t.findings)))
        a, f = check("MAIN pins", arms)
        total, failed = total + a, failed + f

        # ---- read-back discipline ----
        t = tick(gh_extra=[(("pr", "list"), 1, "API exploded")], with_mandate=False)
        t.prs(["tests"])
        a, f = check("read-back", [
            ("unreadable PR list reported", any("UNREADABLE" in x["text"]
                                                and "open pull requests"
                                                in x["text"] for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- STATE stale vs all-clear ----
        old = "e" * 40
        t = tick(handover=old, behind_handover=3,
                 rows="Merge pull request #77 from tvofi/x",
                 merges=f"{'d' * 40} Merge pull request #78 from tvofi/y",
                 record_comments=[[]],
                 files="dev/programme/delivery/9.md")
        t.state()
        a, f = check("STATE stale", [
            ("updated-for behind flagged", any("updated-for" in x["text"]
                                               and "behind" in x["text"]
                                               for x in t.findings)),
            ("record beat owed named", any("record beat owed" in x["text"]
                                           for x in t.findings)),
            ("state_docs --push dispatch item", any("state_docs.py --push"
                                                    in x["text"]
                                                    for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(handover=H1, merges="")
        t.state()
        a, f = check("STATE all-clear", [
            ("current reported, nothing flagged",
             any("state docs current" in l["text"] for l in t.sections["STATE"])
             and not any(x["section"] == "STATE" for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- STATE missing rows: both GitHub subject templates ----
        # The tick's own merge pattern read `Merge pull request #N` only, over
        # `git log --merges`, so a single-parent `<title> (#N)` merge -- the
        # record-autofix merges #2413/#2412/#2407 -- was never checked.
        both = ("Merge pull request #77 from tvofi/x\n"
                "record: delivery rows for #2397 (autofix) (#2413)\n"
                "ci: record nightly kills\n"
                "Merge remote-tracking branch 'origin/main' into x")
        t = tick(handover=old, behind_handover=3, rows=both)
        t._git.h.insert(0, (("cat-file", "-e", f"{ROW_DIR}77.md"), 0, ""))
        t.state()
        missing = [x["text"] for x in t.findings
                   if x["text"].startswith("merged PRs without a delivery row")]
        t2 = tick(handover=old, behind_handover=3, rows=both)
        t2._git.h.insert(0, (("cat-file", "-e"), 0, ""))
        t2.state()
        t3 = tick(handover=old, behind_handover=3, rows=both)
        t3._git.h.insert(0, (("--first-parent",), 128, "fatal: bad revision"))
        t3.state()
        a, f = check("STATE missing rows", [
            ("a squash `<title> (#N)` merge with no row is named; a rowed merge, "
             "a direct push and a numberless merge are not",
             missing == ["merged PRs without a delivery row at origin/main: #2413"]),
            ("null control: every merge rowed names none",
             not any(x["text"].startswith("merged PRs without")
                     for x in t2.findings)),
            ("a log it cannot read is UNREADABLE, never a clean zero",
             any("UNREADABLE: merges since updated-for" in x["text"]
                 for x in t3.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- unrecorded-merge all-clear (record issue holds every merge line) ----
        rec_id = g.RECORD_ISSUE if g is not None else 3394
        d_sha = "d" * 40
        t = tick(handover=old, behind_handover=3,
                 merges=f"{d_sha} Merge pull request #78 from tvofi/y",
                 record_comments=[[{"body": f"Merged #78 {d_sha} (G). Closed issues: none. Leaves #{rec_id} open."}]])
        t.state()
        a, f = check("unrecorded all-clear", [
            ("recorded merge not flagged", not any("record beat owed"
                                                   in x["text"]
                                                   for x in t.findings)),
            ("reads the record issue's full comment thread once, never search/issues",
             not any("record search" in x["text"] or "UNREADABLE" in x["text"] for x in t.findings)
             and any(any(f"issues/{rec_id}/comments?per_page=100" in a and "since=" not in a for a in c)
                     for c in t._gh.calls)
             and not any("search/issues" in c for c in t._gh.calls)),
        ])
        total, failed = total + a, failed + f

        # ---- unrecorded: a single-parent `<title> (#N)` merge owes a record-issue comment ----
        sq, mc, dp = "e" * 40, "d" * 40, "c" * 40
        lines = (f"{sq} record: delivery rows for #2397 (autofix) (#2413)\n"
                 f"{mc} Merge pull request #78 from tvofi/y\n"
                 f"{dp} v7.0.1: stamp")
        t = tick(handover=old, behind_handover=3, merges=lines,
                 record_comments=[[{"body": f"Merged #78 {mc} (G)."},
                                   {"body": f"Correction: Merged #2413 {sq} (no-group)."},
                                   {"body": f"Merged #24130 {sq} (no-group)."}]])
        t.state()
        owed = [x["text"] for x in t.findings if "record beat owed" in x["text"]]
        t2 = tick(handover=old, behind_handover=3, merges=lines,
                  record_comments=[[{"body": f"Merged #2413 {sq} (no-group)."},
                                    {"body": f"Merged #78 {mc} (G)."}]])
        t2.state()
        a, f = check("unrecorded single-parent", [
            ("a single-parent `(#N)` merge with no matching leading line is named; a "
             "recorded merge, a direct push, a quoted line and #24130 are not",
             owed == ["record beat owed: state_docs.py --push + record-issue comment for "
                      + sq[:12]]),
            ("null control: every merge recorded names none",
             not any("record beat owed" in x["text"] for x in t2.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- unrecorded: whole window since last stamp (no 10-merge cap) ----
        win_shas = [f"{i:02x}" + "a" * 38 for i in range(1, 16)]
        win_merges = [f"{sha} Merge pull request #{100 + i} from tvofi/b{i}"
                      for i, sha in enumerate(win_shas, 1)]
        win_comments = [[{"body": f"Merged #{100 + i} {sha} (G)."}
                         for i, sha in enumerate(win_shas[:14], 1)]]
        t_win = tick(handover=old, behind_handover=15, merges="\n".join(win_merges),
                     record_comments=win_comments)
        t_win.state()
        t_win_ok = tick(handover=old, behind_handover=15, merges="\n".join(win_merges),
                        record_comments=[win_comments[0] + [{"body": f"Merged #115 {win_shas[14]} (G)."}]])
        t_win_ok.state()
        t_bad_c = tick(handover=old, behind_handover=1, merges=win_merges[0], record_rc=1)
        t_bad_c.state()
        t_bad_tag = tick(handover=old, behind_handover=1, merges=win_merges[0], stamp_tag="",
                         record_comments=[[]])
        t_bad_tag.state()
        a, f = check("unrecorded full window", [
            ("the 15th (oldest) unrecorded merge since the last stamp is still flagged",
             any("record beat owed" in x["text"] and win_shas[14][:12] in x["text"]
                 for x in t_win.findings)
             and not any(win_shas[0][:12] in x["text"] for x in t_win.findings)),
            ("null control: all 15 recorded flags none",
             not any("record beat owed" in x["text"] for x in t_win_ok.findings)),
            ("an unreadable record-issue thread is UNREADABLE, never clean",
             any("UNREADABLE" in x["text"] and f"#{rec_id}" in x["text"] for x in t_bad_c.findings)),
            ("an unreadable stamp tag is UNREADABLE, never clean",
             any("UNREADABLE" in x["text"] and "stamp tag" in x["text"] for x in t_bad_tag.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- closes mismatch vs all-clear ----
        gql = lambda nodes: nodes
        t = tick(handover=old, behind_handover=3,
                 merges24="Merge pull request #77 from tvofi/x",
                 bodies={77: "Closes #201\n\nproper sentence."},
                 graphql={77: [{"number": 201}, {"number": 202}]})
        t.state()
        a, f = check("closes mismatch", [
            ("declared-vs-closed mismatch flagged",
             any("closes mismatch" in x["text"] and "#202" in x["text"]
                 for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(handover=old, behind_handover=3,
                 merges24="Merge pull request #77 from tvofi/x",
                 bodies={77: "Closes #201\n\nproper sentence."},
                 graphql={77: [{"number": 201}]})
        t.state()
        a, f = check("closes all-clear", [
            ("matching closes not flagged", not any("closes mismatch"
                                                    in x["text"]
                                                    for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- closes over a squash `<title> (#N)` merge ----
        t = tick(handover=old, behind_handover=3,
                 merges24="record: delivery rows (autofix) (#83)",
                 bodies={83: "Closes #301\n\nproper sentence."},
                 graphql={83: [{"number": 301}, {"number": 302}]})
        t.state()
        a, f = check("closes squash", [
            ("a squash merge's declared-vs-closed mismatch is flagged",
             any("closes mismatch" in x["text"] and "#302" in x["text"]
                 for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- stale owner review vs current ----
        rv_old = [{"user": {"login": "tvofi"}, "state": "APPROVED",
                   "commit_id": H2, "submitted_at": iso(NOW)}]
        rv_cur = [{"user": {"login": "tvofi"}, "state": "APPROVED",
                   "commit_id": H1, "submitted_at": iso(NOW)}]
        for rv, want in ((rv_old, True), (rv_cur, False)):
            t = tick(prs=[pr_obj(50, H1)], runs_at={H1: [run_obj("tests")]},
                     reviews={50: rv})
            t.checkout = str(version)
            t._files = {50: ["tools/audit/seat/x.py"]}
            t.git = git_factory(files="tools/audit/seat/x.py",
                                show={"origin/main:" + CODEOWNERS:
                                      "/tools/ @tvofi\n"})
            t.owner_reviews("PRS", [{"number": 50, "headRefOid": H1,
                                     "headRefName": "fix/50",
                                     "mergeStateStatus": "CLEAN",
                                     "title": "t", "createdAt": iso(NOW)}])
            a, f = check("owner review", [
                (f"stale owner review {'flagged' if want else 'not flagged'}",
                 any("owner review" in x["text"] or "tvofi review" in x["text"]
                     for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # ---- an owner review on another commit whose diff is unchanged ----
        def carried_git(tree):
            base = git_factory(files="tools/audit/seat/x.py",
                               show={"origin/main:" + CODEOWNERS: "/tools/ @tvofi\n"})

            def git(argv):
                if argv[:1] == ["cat-file"] or argv[:2] == ["merge-base", "--is-ancestor"]:
                    return 0, ""
                if argv[:1] == ["merge-tree"]:
                    return 0, V + "\n"
                if argv[:1] == ["rev-parse"]:
                    return 0, tree + "\n"
                return base(argv)
            return git

        def raising_git(argv):
            if argv[:1] == ["show"]:
                return carried_git(V)(argv)
            raise OSError("no git")

        for label, git, want in (("a carrying approval", carried_git(V), False),
                                 ("a moved tree", carried_git(H1), True),
                                 ("a raising git", raising_git, True)):
            t = tick(prs=[pr_obj(50, H1)], runs_at={H1: [run_obj("tests")]},
                     reviews={50: rv_old})
            t.checkout = str(version)
            t._files = {50: ["tools/audit/seat/x.py"]}
            t._git = git
            t.owner_reviews("PRS", [{"number": 50, "headRefOid": H1,
                                     "createdAt": iso(NOW)}])
            a, f = check("owner review carry", [
                (f"{label}: stale {'flagged' if want else 'not flagged'}",
                 any("stale" in x["text"] for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # The same line through the tick's own reader, over a real merge whose
        # driver writes to stderr. origin moved after this clone last fetched it,
        # so the tick must fetch it: against the old one the merge reads as edited.
        with tempfile.TemporaryDirectory() as d:
            shas = mt.noisy_driver_merge(d, {CODEOWNERS: "/tools/ @tvofi\n"}, stale=True)
            for name, want in (("merged", False), ("edited", True)):
                head = shas[name]
                t = tick(prs=[pr_obj(50, head)], runs_at={head: [run_obj("tests")]}, checkout=d,
                         reviews={50: [dict(rv_old[0], commit_id=shas["approved"])]})
                t._git = None  # the real runner
                t._files = {50: ["tools/audit/seat/x.py"]}
                t.owner_reviews("PRS", [pr_obj(50, head)])
                lines = [x["text"] for x in t.findings if "stale" in x["text"]]
                a, f = check(f"owner review, real git with a driver on stderr: {name}", [
                    (f"stale {'flagged' if want else 'not flagged'}", len(lines) == int(want)),
                    ("the train this tick builds reads the same checkout and says the same",
                     t._train()._carries_to(head)(shas["approved"])[0] is not want),
                    ("the driver did write", "noisy driver" in shas["stderr"])])
                total, failed = total + a, failed + f

        # ---- mandate expiry warning ----
        if gate_ok:
            man_soon = dict(MAN, body=mandate_body(
                iso(NOW - datetime.timedelta(days=1)),
                iso(NOW + datetime.timedelta(hours=1))))
            gh = Stub()
            gh.on("issues/201/comments", out=json.dumps([[man_soon]])).on("/comments?per_page", out="[[]]")
            gh.on("rate_limit", out=json.dumps({"remaining": 4000, "limit": 5000}))
            t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=lambda p: [],
                     now=NOW)
            t.mandate("MAIN")
            a, f = check("mandate expiry", [
                ("window under 2h flagged", any("renew" in x["text"]
                                                for x in t.findings)),
            ])
            total, failed = total + a, failed + f

        # ---- the record past #201's comment cap: every record issue is read ----
        if gate_ok:
            rec = g.RECORD_ISSUES[-1]
            on_rec = dict(MAN, id=mid + 5, issue_url=MAN["issue_url"][:-3] + str(rec))
            kill = {"id": mid + 9, "user": owner, "body": f"MANDATE REVOKED {mid}",
                    "created_at": iso(NOW), "updated_at": iso(NOW),
                    "issue_url": on_rec["issue_url"]}

            def read(old, new):
                gh = Stub()
                gh.on("issues/201/comments", out=json.dumps([old]))
                gh.on(f"issues/{rec}/comments", out=json.dumps([new]))
                t = Tick("o/r", str(version), gh=gh, git=Stub(), proc=lambda p: [], now=NOW)
                return t.mandate_read(), gh
            got, gh = read([], [on_rec])
            got201, _ = read([MAN], [kill])
            got_ok, _ = read([MAN], [])
            a, f = check("record issues", [
                ("a grant on the continuation issue is found", bool(got) and got[1]["id"] == mid + 5 and got[3]),
                ("both record issues are read", sorted(
                    n for n in g.RECORD_ISSUES if any(f"issues/{n}/comments" in " ".join(c) for c in gh.calls))
                 == sorted(g.RECORD_ISSUES)),
                ("a #201 grant revoked on the continuation issue is not in force",
                 bool(got201) and got201[1]["id"] == mid and not got201[3]),
                ("null control: the same #201 grant with no revocation is in force",
                 bool(got_ok) and got_ok[3]),
            ])
            total, failed = total + a, failed + f

        # ---- rate headroom ----
        for remaining, want in ((500, True), (4000, False)):
            t = tick(rate=(remaining, 5000), with_mandate=False)
            t.main()
            a, f = check("rate headroom", [
                (f"quota {'flagged' if want else 'not flagged'} at {remaining}",
                 any("API quota low" in x["text"] for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # ---- A. body staleness ----
        t = tick(prs=[pr_obj(60, H1)], runs_at={H1: [run_obj("tests")]},
                 body_upd={60: iso(NOW - datetime.timedelta(hours=3))})
        t.body_staleness("PRS", [pr_obj(60, H1)])
        a, f = check("body staleness", [
            ("stale body flagged", any("re-take the body" in x["text"]
                                       and "#60" in x["text"]
                                       for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(prs=[pr_obj(60, H1)], runs_at={H1: [run_obj("tests")]},
                 body_upd={60: iso(NOW - datetime.timedelta(hours=1))})
        t.body_staleness("PRS", [pr_obj(60, H1)])
        a, f = check("body all-clear", [
            ("fresh body not flagged", not any("re-take the body"
                                               in x["text"]
                                               for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- B. undispositioned issues ----
        t = tick(open_issues="777")
        t.dispositions("REPLAN")
        a, f = check("dispositions", [
            ("unaccounted issue flagged", any("disposition #777" in x["text"]
                                              for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(open_issues="201", grep_rows="x #201 y")
        t.dispositions("REPLAN")
        a, f = check("dispositions all-clear", [
            ("rowed issue not flagged", not any("disposition #" in x["text"]
                                                for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- C. OWED handoffs (bus.sh orphans, its real output shape) ----
        # bus.sh exits 1 when a ref is stranded and prints its summary line on
        # every completed run; the old stub (rc 0, bare ref names, no summary)
        # encoded the reading that turned every live finding into "unavailable".
        orph = (f"ORPHAN r10-sav-baseline {'f2' * 20} 3.1h uncovered=2 "
                "repair=update")
        t = tick(bus_refs=[orph, f"SUPERSEDED r9-old {'5' * 40} 30.0h",
                           "orphans: 1 stranded, 1 superseded; skipped no-body=0 "
                           "named=0 ancestor=0 young=0; origin main b87e8f1"], bus_rc=1)
        t.orphans("REPLAN")
        a, f = check("OWED handoffs", [
            ("a stranded ref at bus.sh's rc 1 is OWED, flagged, never 'unavailable'",
             any(x["text"].startswith("OWED handoff: r10-sav-baseline ")
                 and "repair=update" in x["text"] for x in t.findings)
             and not any("unavailable" in x["text"] for x in t.findings)),
            ("a superseded ref is a prune line, unflagged",
             any(l["text"].startswith("superseded handoff ref r9-old")
                 and not l["flag"] for l in t.sections["REPLAN"])),
            ("the read carries no age window (a complete handoff is owed now)",
             bus_calls[-1] == ["orphans", "--min-age-h", "0"]),
        ])
        total, failed = total + a, failed + f
        held14 = [f"ORPHAN {'triage' if i % 2 == 0 else 'record'}-s14-batch{i} {'a1' * 20} 5.0h uncovered=1 repair=opener" for i in range(14)]
        live11 = [f"ORPHAN r10-live-{i} {'b2' * 20} 4.0h uncovered=1 repair=opener" for i in range(11)]
        summ25 = ("orphans: 25 stranded, 0 superseded; skipped no-body=0 named=0 ancestor=0 young=0; "
                  "origin main b87e8f1")
        t = tick(bus_refs=held14 + live11 + [summ25], bus_rc=1)
        t.orphans("REPLAN")
        owed = [x["text"] for x in t.findings if x["text"].startswith("OWED handoff: ")]
        capl = [x["text"] for x in t.findings if x["text"].startswith("HANDOFF LIST CAPPED at")]
        ou_cap = _module("owed_unactioned_cap", "tools/audit/seat/owed_unactioned.py")
        def cap_family(tt):  # every flagged line the orphan section emits, through owed_unactioned's reader
            fl = ["-> " + x["text"] for x in tt.findings]
            keyed, unreadable = [], False
            try:
                keyed = [ou_cap.key_of(l) for l in fl if ou_cap.FAMILY.match(l)]
                ou_cap.board("BOARD measured from origin/main at " + "a" * 40 + ", 2026-11-15T01:00:00Z\n" + "\n".join(fl))
            except ou_cap.Unreadable:
                unreadable = True
            return fl, keyed, unreadable
        a, f = check("OWED handoffs held-last", [
            ("25 stranded with 14 held: all 11 others print within the cap, held ones after them",
             len(owed) == CAP_ORPHANS and all(f"r10-live-{i} " in owed[i] for i in range(11))
             and "triage-s14-batch0 " in owed[11]),
            ("the cap line counts the held refs",
             len(capl) == 1 and "CAPPED at 20 of 25 (14 held" in capl[0]),
            ("the cap line is no owed-family line, and every family line the section emits keys: not UNREADABLE",
             (lambda r: not any(ou_cap.FAMILY.match(l) for l in r[0] if "CAPPED" in l)
              and len(r[1]) == CAP_ORPHANS and not r[2])(cap_family(t))),
            ("null control: exactly CAP_ORPHANS stranded print no cap line and are not UNREADABLE",
             (lambda tt: (tt.orphans("REPLAN"), (lambda r: not any("CAPPED" in l for l in r[0]) and len(r[1]) == CAP_ORPHANS
                                                  and not r[2])(cap_family(tt)))[1])(
                 tick(bus_refs=live11 + held14[:CAP_ORPHANS - 11] + [summ25.replace("25", str(CAP_ORPHANS))], bus_rc=1))),
            ("null control: 11 live refs and no held ones print in bus order, no cap line",
             (lambda t2: [x["text"].split()[2] for x in t2.findings if x["text"].startswith("OWED handoff: ")]
              == [f"r10-live-{i}" for i in range(11)] and not any("capped" in x["text"] for x in t2.findings))(
                 (lambda tt: (tt.orphans("REPLAN"), tt)[1])(
                     tick(bus_refs=live11 + [summ25.replace("25", "11")], bus_rc=1)))),
        ])
        total, failed = total + a, failed + f
        # ---- carry 0 (TICK-ORPHAN-CAP-CLASS-ORDER, #3482): open_driver's class order before the cap ----
        cls_roster = tmp / "orphan-class-roster.json"
        cls_roster.write_text(json.dumps({"groups": [
            {"group": "R11-HOT", "hotfix": True, "resume": {"stage": "in-progress"}},
            {"group": "R11-OUT", "source": "outside", "resume": {"stage": "in-progress"}}]}))
        plain = [f"ORPHAN r10-plain-{i} {'c3' * 20} 6.0h uncovered=1 repair=opener" for i in range(70)]
        seventy = plain[:60] + [f"ORPHAN r11-hot {'d4' * 20} 1.0h uncovered=1 repair=opener"] + plain[61:]
        seventy[62] = f"ORPHAN r11-hotfix-loose {'e5' * 20} 1.0h uncovered=1 repair=opener"
        seventy[65] = f"ORPHAN r11-out {'f6' * 20} 1.0h uncovered=1 repair=opener"
        topics = lambda refs, ros=str(cls_roster): (lambda tt: (tt.orphans("REPLAN"), [
            x["text"].split()[2] for x in tt.findings if x["text"].startswith("OWED handoff: ")])[1])(
            tick(bus_refs=refs + [summ25.replace("25", str(len(refs)))], bus_rc=1, roster=ros))
        cls_got, cls_null = topics(seventy), topics(plain)
        a, f = check("OWED handoffs class order", [
            ("70 orphans with a hotfix group's topic at position 60 print it first, inside the cap of 20",
             len(cls_got) == CAP_ORPHANS and cls_got[0] == "r11-hot"),
            ("an outside group's topic at 65 prints next, then the rest in bus order",
             cls_got[1] == "r11-out" and cls_got[2:] == [f"r10-plain-{i}" for i in range(18)]),
            ("an r11-hotfix- topic naming no roster group is no hotfix: it keeps its bus place (outside the cap)",
             "r11-hotfix-loose" not in cls_got),
            ("null control: with no hotfix, outside or critical-path topic the order is bus order",
             cls_null == [f"r10-plain-{i}" for i in range(CAP_ORPHANS)]),
        ])
        total, failed = total + a, failed + f
        # ---- OWED handoffs carry the opener's last result; OPENER ABSENT; held by ruling ----
        op_dir = tmp / "state-op" / "open-driver"
        op_dir.mkdir(parents=True)
        (op_dir / "open-driver.log").write_text(
            "2026-11-15T01:00:00Z START r10-live-0 bbbbbbbb\n"
            "2026-11-15T01:02:00Z RESULT r10-live-0 bbbbbbbb rc=1 REFUSE: merge conflicts\n"
            "2026-11-15T01:03:00Z NEEDS-TITLE r10-live-1 bbbbbbbb\n")
        (op_dir / "fails.json").write_text(json.dumps({f"r10-live-0 {'b' * 40}": {"n": 3, "rc": 1, "why": "x"}}))
        stk = tmp / "state-stuck"
        stk.mkdir()
        (stk / "fails.json").write_text(json.dumps({f"r10-t{n} {'b' * 40}": {"n": n, "rc": 1, "why": "x"} for n in (1, 2, 3)}))
        mk = lambda sd, refs: (lambda tt: (tt.orphans("REPLAN"), tt)[1])(
            tick(bus_refs=refs + [summ25.replace("25", str(len(refs)))], bus_rc=1, state_dir=str(sd)))
        two = [live11[0], live11[1], held14[0]]
        t_op, t_ab = mk(tmp / "state-op", two), mk(tmp / "state-none", two)
        ow_op = [x["text"] for x in t_op.findings if x["text"].startswith("OWED handoff: ")]
        ow_ab = [x["text"] for x in t_ab.findings if x["text"].startswith("OWED handoff: ")]
        a, f = check("OWED handoffs opener state", [
            ("a line carries the opener's newest log line for its topic and its STUCK count",
             "opener last: 2026-11-15T01:02:00Z RESULT r10-live-0 bbbbbbbb rc=1 REFUSE: merge conflicts" in ow_op[0]
             and ow_op[0].endswith("STUCK after 3")),
            ("a NEEDS-TITLE result is carried and, below three failures, no STUCK",
             "opener last: 2026-11-15T01:03:00Z NEEDS-TITLE r10-live-1" in ow_op[1] and "STUCK" not in ow_op[1]),
            ("a triage topic reads `held by ruling`, not `repair=opener`",
             "held by ruling" in ow_op[2] and "repair=opener" not in ow_op[2]),
            ("a topic the opener never touched carries no opener clause",
             "opener last" not in ow_op[2]),
            ("below three failures there is no STUCK (n=1 and n=2); at three there is",
             not any("STUCK" in t_op._opener_last(stk, f"r10-t{n}") for n in (1, 2))
             and "STUCK after 3" in t_op._opener_last(stk, "r10-t3")),
            ("with the state directory present no OPENER ABSENT prints",
             not any(x["text"].startswith("OPENER ABSENT") for x in t_op.findings)),
            ("null control: with no open-driver directory, one flagged OPENER ABSENT line prints and the owed lines still do",
             sum(x["text"].startswith("OPENER ABSENT: open_driver.py has no state") for x in t_ab.findings) == 1
             and len(ow_ab) == 3),
            ("null control: an all-clear bus prints no OPENER ABSENT with no state directory",
             not any(x["text"].startswith("OPENER ABSENT") for x in
                     (lambda tt: (tt.orphans("REPLAN"), tt)[1])(tick(bus_refs=[BUS_CLEAR], state_dir=str(tmp / "state-none"))).findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(bus_refs=[BUS_CLEAR])
        t.orphans("REPLAN")
        a, f = check("OWED handoffs all-clear", [
            ("null control: 0 stranded prints the summary and flags nothing",
             not any(x["section"] == "REPLAN" for x in t.findings)
             and any(l["text"] == BUS_CLEAR for l in t.sections["REPLAN"])),
        ])
        total, failed = total + a, failed + f
        t = tick(bus_refs=["bus: REFUSE: orphans: could not fetch"], bus_rc=1)
        t.orphans("REPLAN")
        t2 = tick(bus_refs=[orph, BUS_CLEAR], bus_rc=0)
        t2.orphans("REPLAN")
        a, f = check("OWED handoffs refused", [
            ("a refusal (rc 1, no summary) is unavailable, not a clean zero",
             any("bus.sh orphans unavailable" in x["text"] for x in t.findings)
             and not any(x["text"].startswith("OWED handoff") for x in t.findings)),
            ("an exit that contradicts its lines (rc 0 beside an ORPHAN) is unavailable",
             any("bus.sh orphans unavailable" in x["text"] for x in t2.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- CARRY: the weekly and closure carry sweep (#2404's carry_audit.py) ----
        calls: list = []

        def sweep(rc, lines):
            return lambda argv: calls.append(argv) or (rc, lines)
        summ = "CARRY-SWEEP: 20 pull request(s), 2 other unowned finding(s)"
        raised: list = []  # a raise in the section is a failed check, never an abort

        def guarded(fn):
            try:
                fn()
            except Exception as e:
                raised.append(f"{type(e).__name__}: {e}")
        t = tick(roster_ref="origin/r10", carry=sweep(1, [
            "ISSUE-UNOWNED #2409 'an issue no group lists'",
            "ROSTER-DRIFT R10-X: a carry on origin/main is missing on origin/r10: 'c'",
            summ]))
        guarded(t.carry_sweep)
        fl = [x["text"] for x in t.findings if x["section"] == "CARRY"]
        t0 = tick(carry=sweep(0, ["CARRY-SWEEP: 20 pull request(s), 0 other unowned finding(s)"]))
        guarded(t0.carry_sweep)
        t2 = tick(carry=sweep(2, ["carry_audit: REFUSED no roster at origin/main"]))
        guarded(t2.carry_sweep)
        n_before = len(calls)
        t3 = tick(carry=sweep(0, ["CARRY-SWEEP: 0 pull request(s), 0 other unowned finding(s)"]))
        guarded(t3.run)
        default_pass_swept = len(calls) != n_before
        guarded(lambda: t3.run(["CARRY"]))
        a, f = check("CARRY sweep", [
            ("no call into the section raises", not raised),
            ("exit 1 prints one dispatch line, then each unowned line, flagged",
             len(fl) == 3 and fl[0].startswith("carry sweep found unowned findings")
             and "ISSUE-UNOWNED #2409" in fl[1] and "ROSTER-DRIFT R10-X" in fl[2]),
            ("the sweep runs --last N --issues over origin/main, then the tick's roster ref",
             calls[:1] == [["--roster-ref", "origin/main", "--roster-ref", "origin/r10",
                            "sweep", "--last", str(CARRY_LAST), "--issues"]]),
            ("null control: exit 0 prints the summary and flags nothing",
             not any(x["section"] == "CARRY" for x in t0.findings)
             and any(l["text"].startswith("carry sweep: CARRY-SWEEP:")
                     for l in t0.sections.get("CARRY", []))),
            ("one roster ref is passed once, not twice",
             calls[1:2] == [["--roster-ref", "origin/main", "sweep", "--last",
                            str(CARRY_LAST), "--issues"]]),
            ("a refusal (exit 2) is UNREADABLE, never a clean zero",
             any("UNREADABLE: carry sweep" in x["text"] for x in t2.findings)),
            ("opt-in: the default pass never sweeps; --only CARRY does",
             not default_pass_swept and len(calls) == n_before + 1),
        ])
        total, failed = total + a, failed + f

        # ---- CARRY with no --roster-ref: the tick's default ref (O17) ----
        # The sweep's second ref is roster_lib.default_roster_ref's answer,
        # the same one PLAN reads; #2406 removed the constant fold 7 first
        # read, and the self-test then crashed in carry_sweep.
        def carry_default(branch_rc):
            got: list = []
            t = tick(carry=lambda argv: got.append(argv) or (0, [
                "CARRY-SWEEP: 0 pull request(s), 0 other unowned finding(s)"]))
            t._git.on(("ls-tree", "origin/main"), out=f"{r10p}\n")
            t._git.on(("rev-parse", "--verify", rb), rc=branch_rc)
            t._git.on(("diff", "--quiet", f"{rb}...origin/main"), rc=0)
            try:
                t.carry_sweep()
            except Exception as e:  # the arm reports a crash, never hides it
                return t, got, f"{type(e).__name__}: {e}"
            return t, got, ""
        tb, gb, eb = carry_default(0)
        tm, gm, em = carry_default(1)
        tail = ["sweep", "--last", str(CARRY_LAST), "--issues"]
        a, f = check("CARRY default roster ref", [
            ("with no --roster-ref the sweep runs without raising", not eb and not em),
            ("the round branch present: origin/main, then the branch",
             gb == [["--roster-ref", "origin/main", "--roster-ref", rb, *tail]]),
            ("the branch absent: origin/main once, and the note says so (null control)",
             gm == [["--roster-ref", "origin/main", *tail]]
             and any(l["text"].startswith("roster ref:") and "absent" in l["text"]
                     for l in tm.sections.get("CARRY", []))),
        ])
        total, failed = total + a, failed + f

        # ---- K15 (R10-FLOW-MAIN-GATE): the train's classifier, shared ----
        # MAIN on main e7c66485's shape: a required context in flight and the
        # owed record reds read as no REQUIRED red; a failed one still does.
        for label, runs, want in (
                ("in flight plus record reds", [run_obj("tests", status="in_progress"),
                                                run_obj("closures"),
                                                run_obj("record", conclusion="failure"),
                                                run_obj("record-autofix", conclusion="failure")], False),
                ("a failed required context", [run_obj("tests", conclusion="failure"),
                                               run_obj("closures")], True)):
            t = tick(runs_at={H1: runs})
            t.main()
            txt = [l["text"] for l in t.sections["MAIN"]]
            a, f = check(f"K15 MAIN {label}", [
                (f"REQUIRED not green {'present' if want else 'absent'}",
                 any("REQUIRED not green" in x for x in txt) == want)])
            total, failed = total + a, failed + f
        # PRS (d): a required context concluded red makes the head not
        # reviewable; a non-required red does not (null control).
        for label, runs, want in (("required red", [run_obj("tests", conclusion="failure")], True),
                                  ("non-required red", [run_obj("tests"),
                                                        run_obj("codeql", conclusion="failure")], False)):
            t = tick(prs=[pr_obj(71, H1)], runs_at={H1: runs},
                     bodies={71: "## Red checks\n\nnone\n"})
            t.one_pr("PRS", pr_obj(71, H1), None, ["tests"])
            a, f = check(f"K15 (d) PRS {label}", [
                (f"NOT REVIEWABLE {'present' if want else 'absent'}",
                 any(x["text"].startswith("#71: NOT REVIEWABLE") for x in t.findings) == want)])
            total, failed = total + a, failed + f
        # PRS: `RED unanswered` names only a red the body owes an answer (owner
        # ruling tvofi 2026-11-07, defect-root-cause.md): merge_train's
        # judged(gating_names(required)), as review_packet.unanswered_reds reads
        # it. A NOT_GATING name in the ruleset owes none; under GATE a unit name
        # does. An unreadable set keeps every red (the fallback; null control).
        unit = json.loads(mt.REQUIRED_CONTEXTS.read_text())["gate_required"][0]
        for label, req, reds, want in (
                ("required set read", ["tests"], ["tests", "codeql"], {"tests"}),
                ("NOT_GATING in the ruleset", ["tests", "delivery-status"],
                 ["tests", "delivery-status"], {"tests"}),
                ("a gate unit under GATE", [mt.GATE], [unit, "codeql"], {unit}),
                ("unreadable set: every red (null control)", None, ["tests", "codeql"], {"tests", "codeql"})):
            t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj(r, conclusion="failure") for r in reds]},
                     bodies={77: "## Red checks\n\nnone\n"})
            t.one_pr("PRS", pr_obj(77, H1), None, req)
            ru = [x["text"] for x in t.findings if x["text"].startswith("#77: RED unanswered")]
            got = set(ru[0].split("## Red checks: ", 1)[1].split(", ")) if len(ru) == 1 else set()
            a, f = check(f"PRS owed reds: {label}", [(f"RED unanswered names {sorted(want)}", got == want)])
            total, failed = total + a, failed + f
        # PRS (d): a pull request's head is judged on every live required
        # context: a red pr-contract, read live from the ruleset, is not
        # reviewable (null control: the same head with pr-contract green).
        # PR_ONLY is empty under the umbrella, so MAIN grades it too.
        for concl, want in (("failure", True), ("success", False)):
            t = tick(prs=[pr_obj(74, H1)], required_names=("tests", "pr-contract"),
                     runs_at={H1: [run_obj("tests"), run_obj("pr-contract", conclusion=concl),
                                   run_obj("codeql", conclusion="failure")]},
                     bodies={74: "## Red checks\n\ncodeql: x\n"})
            req = t.required("PRS")
            t.one_pr("PRS", pr_obj(74, H1), None, req)
            nr = [x["text"] for x in t.findings if x["text"].startswith("#74: NOT REVIEWABLE")]
            a, f = check(f"K15 (d) PRS PR_ONLY pr-contract {concl}", [
                ("with PR_ONLY empty, every live context is main-graded", req == ["pr-contract", "tests"]),
                (f"NOT REVIEWABLE {'names pr-contract' if want else 'absent'}",
                 (len(nr) == 1 and "pr-contract" in nr[0]) if want else not nr)])
            total, failed = total + a, failed + f
        # carry 9 and P436 through one_pr's one gathering: a classify_at WAIT clears _red[n] and raises no NOT REVIEWABLE
        # or race line; a RED read (null control) and an unread classify (mt.Stop: fail closed) keep and raise it.
        def _stop(self, h, runs, req):
            raise mt.Stop("classify", "unread")
        _was9 = mt.Train.classify_at
        try:
            for label, stub, want in (("WAIT clears the red", lambda self, h, runs, req: ("wait", ["gate"], []), []),
                                      ("RED keeps it (null control)", lambda self, h, runs, req: ("red", [], ["gate"]), ["gate"]),
                                      ("an unread classify keeps it", _stop, ["gate"])):
                mt.Train.classify_at = stub
                t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]},
                         bodies={77: "## Red checks\n\nnone\n"})
                t.one_pr("PRS", pr_obj(77, H1), None, ["gate"])
                line = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#77 [")]
                raised = [x["text"] for x in t.findings if x["text"].startswith(("#77: NOT REVIEWABLE", "#77: gate race"))]
                state = "RED:gate" if want else "RUN:gate"
                a, f = check(f"carry 9 / P436 one_pr: {label}", [
                    (f"_red[77] is {want}", t._red.get(77) == want),
                    (f"the state line reads {state} (carry 1 (i): RED names only the reds classify keeps)",
                     [x.split("] ", 1)[-1] for x in line] == [state]),
                    ("the required red is " + ("raised" if want else "not raised"), bool(raised) == bool(want))])
                total, failed = total + a, failed + f
        finally:
            mt.Train.classify_at = _was9
        # PRS (d), P345: a budget raise is red at budget-raise-gate until the
        # owner's approval names its head, which follows the review. #3045's
        # shape (gate + budget-raise-gate red, one raise, the owner's approval
        # on an older head) is RAISE APPROVAL OWED, not NOT REVIEWABLE; null
        # controls: a second gate unit red, and the same reds with no raise.
        # #3073: owed only when the gate's own log names the raise alone; a gate also red
        # for a SKIPPED unit (absent from the red set) is NOT REVIEWABLE.
        RAISE = "budget-raise-gate / budget-raise-gate"
        bud = "tests/structure_budgets.json"
        glog = lambda *r: "".join(f"2026-10-31T21:40:02.5Z {x}\n" for x in (
            '##[group]Run python3 -I tools/ci/gate.py --pr "$PR"', "##[endgroup]",
            *(("FAIL " if i == 0 else "") + x for i, x in enumerate(r)), "##[error]Process completed with exit code 1."))
        own = f"{RAISE}: failure (this run)"
        for label, extra_red, files, want, why in (
                ("#3045 shape", (), f"{bud}\ntools/x.py\n", True, (own,)),
                ("null: tests / fast (3.14) red too", ("tests / fast (3.14)",), f"{bud}\n", False, (own,)),
                ("null: no raise in the diff", (), "tools/x.py\n", False, (own,)),
                ("null (#3073): the gate also failed a SKIPPED unit", (), f"{bud}\ntools/x.py\n", False,
                 (own, "tests / browser: SKIPPED (this run)"))):
            _gr = [x for x in json.loads(mt.REQUIRED_CONTEXTS.read_text())["gate_required"]
                   if x != RAISE and x not in extra_red]
            runs = [run_obj("gate", conclusion="failure"), run_obj(RAISE, conclusion="failure"),
                    *(run_obj(x) for x in _gr),
                    *(run_obj(x, conclusion="failure") for x in extra_red)]
            t = tick(prs=[pr_obj(75, H1)], required_names=("gate",), runs_at={H1: runs},
                     gh_extra=[(f"actions/jobs/{runs[0]['id']}/logs", 0, glog(*why))],
                     bodies={75: "## Red checks\n\ngate: x\n"},
                     reviews={75: [[{"user": owner, "state": "APPROVED", "commit_id": H2,
                                     "submitted_at": iso(NOW), "body": "ok"}]]})
            t._git.h[:0] = [(("diff", "--no-renames", "--name-only", V, H1), 0, files),
                            (("ls-tree", "-r", "--name-only"), 0, f"{bud}\n"),
                            (("show", f"{V}:{bud}"), 0, '{\n "m": 3\n}\n'),
                            (("show", f"{H1}:{bud}"), 0, '{\n "m": 4\n}\n')]
            t.one_pr("PRS", pr_obj(75, H1), None, t.required("PRS"))
            txt = [x["text"] for x in t.findings]
            owed = [x for x in txt if x.startswith(f"#75: RAISE APPROVAL OWED at {H1[:8]}: review it")]
            nr = [x for x in txt if x.startswith("#75: NOT REVIEWABLE")]
            a, f = check(f"P345 PRS {label}", [
                ("RAISE APPROVAL OWED " + ("present, naming the raise" if want else "absent"),
                 (len(owed) == 1 and f"{bud}: m: 3 -> 4" in owed[0]) if want else not owed),
                ("NOT REVIEWABLE " + ("absent" if want else "present"), bool(nr) != want)])
            total, failed = total + a, failed + f
        # Carry 8 (P82): an early-gate race (gate red while a sibling still runs) is a gate-race
        # line naming the sweep; null: the same red with nothing running stays NOT REVIEWABLE.
        for label, sib, want in (("gate red beside a running sibling", True, True),
                                 ("null: gate red, nothing running", False, False)):
            runs = [run_obj("gate", conclusion="failure")] + (
                [run_obj("coverage", status="in_progress", conclusion=None, started=NOW)] if sib else [])
            t = tick(prs=[pr_obj(76, H1)], required_names=("gate",), runs_at={H1: runs},
                     bodies={76: "## Red checks\n\nnone\n"})
            t.one_pr("PRS", pr_obj(76, H1), None, t.required("PRS"))
            txt = [x["text"] for x in t.findings]
            gr = [x for x in txt if x.startswith("#76: gate race at")]
            nr = [x for x in txt if x.startswith("#76: NOT REVIEWABLE")]
            a_, f_ = check(f"P82 {label}", [
                ("gate race line " + ("names the sweep, not a hand re-run" if want else "absent"),
                 (len(gr) == 1 and "gate-sweep.yml" in gr[0] and "GATE_WAIT_MAX_S" not in gr[0]) if want else not gr),
                ("NOT REVIEWABLE " + ("absent" if want else "present"), bool(nr) != want)])
            total, failed = total + a_, failed + f_
        # R11-INSTR-head-readiness part E: one_pr's review line is head_ready's review answer. #79's red, also
        # red at main's tip and named, is NOT REVIEWABLE under today's row R, reviewable with its review cell
        # flipped; null: #80's red only at the head is NOT REVIEWABLE under both. e1/e2: main's tip read once.
        import head_ready as hr
        _dec, r_ = hr.decide, (lambda x, c="success": run_obj(x, conclusion=c))
        refr = tuple((c, hr._NR("red-inherited")) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
        try:
            for label, table, want79 in (("row R today (ruling 2026-12-22)", None, []), ("row R refusing copy (null)", refr, ["red-inherited)"])):
                hr.decide = _dec if table is None else (lambda f, s, table=table: _dec(f, s, table))
                t = tick(prs=[pr_obj(79, H2), pr_obj(80, V)], runs_at={H2: [r_("tests", "failure"), r_("closures")],
                         V: [r_("tests"), r_("closures", "failure")], H1: [r_("tests", "failure"), r_("closures")]},
                         bodies={79: "## Red checks\n\ntests: x\n", 80: "## Red checks\n\nclosures: x\n"})
                t.run(only=["PRS", "MAIN"])  # PRS runs before MAIN: the gathering reads run()'s own read of main's tip
                t.one_pr("PRS", pr_obj(79, H2), None, t.required("PRS"))  # #79 again: the memo answers
                nr = lambda n: sorted({x["text"].rsplit(" (cause: ", 1)[-1] for x in t.findings
                                       if x["text"].startswith(f"#{n}: NOT REVIEWABLE")})
                reads = [c for c in t._gh.calls if any(a.endswith("/commits/main") or f"commits/{H1}/" in a for a in c)]
                reads += [c for c in t._git.calls if c == ["fetch", "-q", "origin", H2]]  # the gathering's own fetch
                a_, f_ = check(f"part E one_pr reads head_ready's review answer: {label}", [
                    (f"#79 NOT REVIEWABLE causes {want79}", nr(79) == want79),
                    ("null: #80 NOT REVIEWABLE with cause red-introduced", nr(80) == ["red-introduced)"]),
                    ("one commits/main read a pass; main's tip runs read once by the gathering, once by MAIN; #79 fetched "
                     "and gathered once; the memo keyed (pull request, head), apart from _carries'", len(reads) == 4 and sorted(getattr(t, "_ready", {})) ==
                     [(79, H2), (80, V)] and getattr(t, "_ready", None) is not getattr(t, "_carry_memo", None))])
                total, failed = total + a_, failed + f_
        finally:
            hr.decide = _dec
        # Carry 2 (P436 residual a): GREEN on the board and in the throughput stall is classify_at's
        # reading over the required contexts, never the per-lane run_state alone: every lane at the
        # head concluded green while a required context has no run yet is WAIT, not GREEN.
        both = [run_obj("tests"), run_obj("closures")]
        for label, runs, want, unread in (("a required context with no run reads WAIT", [run_obj("tests")], "WAIT:closures", 0),
                                          ("null: every required context green reads GREEN", both, "GREEN", 0),
                                          ("part E, the gathering unread: classify's pending", [run_obj("tests")], "WAIT:closures", 1)):
            t = tick(prs=[pr_obj(78, H1)], runs_at={H1: runs})
            if unread:  # a failed gathering falls to `_classify_reading`: WAIT names its pending, never its reds
                t._train().readiness_facts = lambda *a, **k: (_ for _ in ()).throw(mt.Stop("head", "unread"))
            t.one_pr("PRS", pr_obj(78, H1), None, t.required("PRS"))
            got = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#78 [fix/78] ")]
            a_, f_ = check(f"carry 2 one_pr state line: {label}", [
                (f"the line reads {want}", got == [f"#78 [fix/78] {want}"])])
            total, failed = total + a_, failed + f_
        q78 = tmp / "q78.json"
        q78.write_text(json.dumps([{"pr": 78, "verdict": H1}]))
        for label, runs, want in (("a required context with no run is no stall", [run_obj("tests")], False),
                                  ("null: verdicted and green at the head, no train, main idle: STALL", both, True)):
            t = tick(prs=[pr_obj(78, H1)], queue=str(q78), states={78: ("open", H1)}, runs_at={H1: runs},
                     procs=lambda pattern: [])
            t._git.h[:0] = [(("log", "-1", "--format=%cI", "origin/main"), 0,
                             iso(NOW - datetime.timedelta(hours=2)))]
            t.replan()
            st = [x["text"] for x in t.findings if x["text"].startswith("THROUGHPUT STALL: #78")]
            a_, f_ = check(f"carry 2 throughput stall: {label}", [
                ("STALL " + ("raised" if want else "not raised"), bool(st) == want)])
            total, failed = total + a_, failed + f_
        # Carry 8: a reviewer's `merge_train.py --self-test` is not a second train; a null
        # started_at cannot bound a run, so stuck() reads True (split_absent then reads ABSENT).
        t = tick(procs=lambda pattern: [(11, "python3 merge_train.py"),
                                        (12, "python3 tools/audit/seat/merge_train.py --self-test")])
        t.train()
        a_, f_ = check("carry 8 train self-test", [
            ("a self-test beside one train is no merge race", not any("merge race" in x["text"] for x in t.findings)),
            ("a null started_at is stuck, not live", t.stuck(None, 61.0)),
            ("a fresh started_at is not stuck", not t.stuck(iso(NOW), 61.0))])
        total, failed = total + a_, failed + f_

        # ---- OWED buckets (carries 2-6): one bucket per open PR, one OWED line per owed one ----
        h = lambda n: f"{n:040x}"
        def oboard2(specs, red=None, fired=None, refs=(), cts=None, files=None, queue_v=None,
                    train=None, body=None, bodies=None, disp=(), newer=None, newer_fail=(),
                    extra=(), roster=None, extra_read=(), ancestor=True, via_prs=False,
                    show=None, dref=None, disposed=(), carries=None):
            """specs [(n, ms, [verdict lines], verdict_age_min)] -> (tick, owed lines).
            disp: PR numbers on bus.sh's dispatch record at their head; newer {n: minutes ago}: a
            handoff/<n> tip committed that long ago; newer_fail: PRs whose handoff ls-remote fails;
            extra: PR objects beside the specs, whose comments the pass did not read."""
            od = tmp / f"ob{len(list(tmp.iterdir()))}"
            od.mkdir()
            bus = od / "bus"
            bus.mkdir()
            (bus / "dispatched").write_text("".join(f"{n} {h(n)} thread {'0' * 32}\n" for n in disp))
            qf = od / "q.json"
            qf.write_text(json.dumps([{"pr": n, "verdict": v} for n, v in (queue_v or {}).items()]))
            tl = None
            if train is not None:
                tl = str(od / "train.log")
                Path(tl).write_text(train)
            fl = None
            if fired is not None:
                fl = str(od / "fired.log")
                Path(fl).write_text(fired)
            board = [dict(pr_obj(n, h(n), ms=ms), body=(bodies or {}).get(n, "")) for n, ms, _, _ in specs]
            board += list(extra)
            home = od / "relay"
            home.mkdir()
            t = tick(prs=board, queue=str(qf), train_log=tl, fired_log=fl, bus_state=str(bus), roster=roster,
                     relay_log=str(home / "cloud-relay.log"))
            lgm = _module("ledger_tick", "tools/audit/seat/ledger.py")
            for dref_, dsha in disposed:
                lgm.dispose(home, dref_, dsha, "body-patched")
            t._git.h[:0] = [(("ls-remote", "origin", ref.rsplit("/", 1)[0] + "/*"), 0, f"{sha}\trefs/heads/{ref}\n")
                            for ref, sha in refs] + [(("ls-remote",), 0, "")]
            t._git.h[:0] = [(("log", "-1", "--format=%ct", sha), 0, f"{int((NOW - timedelta(minutes=m)).timestamp())}\n")
                            for sha, m in (cts or {}).items()] + [(("fetch", "-q"), 0, ""), (("merge-base", "--is-ancestor"), 0, "")]
            t._git.h[:0] = ([(("ls-remote", f"refs/heads/handoff/{n}"), 1, "fatal") for n in newer_fail]
                            + [(("ls-remote", f"refs/heads/handoff/{n}"), 0, f"{n:x}".rjust(40, "d") + f"\trefs/heads/handoff/{n}\n")
                               for n in (newer or {})]
                            + [(("log", "-1", "--format=%ct", f"{n:x}".rjust(40, "d")), 0,
                                f"{int((NOW - timedelta(minutes=m)).timestamp())}\n") for n, m in (newer or {}).items()])
            t._git.h[:0] = [(("show", f"{sha}:BLOCKED.md"), 0, txt) for sha, txt in (show or {}).items()]
            if dref:  # (topic, sha, minutes ago): the dispatch/fixer-<topic> tip
                dt_, dsha, dm = dref
                t._git.h[:0] = [(("ls-remote", "origin", f"refs/heads/dispatch/fixer-{dt_}"), 0,
                                 f"{dsha}\trefs/heads/dispatch/fixer-{dt_}\n"),
                                (("log", "-1", "--format=%ct", dsha), 0,
                                 f"{int((NOW - timedelta(minutes=dm)).timestamp())}\n")]
            else:
                t._git.h[:0] = [(("ls-remote", "origin", "refs/heads/dispatch/fixer-"), 0, "")]
            if not ancestor:
                t._git.h.insert(0, (("merge-base", "--is-ancestor"), 1, ""))
            if carries is not None:  # the train's carry predicate, stubbed: (verdict sha, head) -> bool
                t._carries = carries
            t._readback = {str(n): ls for n, _, ls, _ in specs}
            t._readback.update({str(n): [] for n in extra_read})
            t._verdict_at = {n: iso(NOW - timedelta(minutes=a)) for n, _, ls, a in specs if ls}
            t._red = red or {}
            t._files = files or {}
            if via_prs:  # the whole PRS pass: the level must run in a real tick, not only when called
                t.prs(["tests", "closures"])
            else:
                t.owed_levels("PRS", board)
            return t, [x["text"] for x in t.sections.get("PRS", []) if x["flag"] and x["text"].startswith("OWED ")]
        from datetime import timedelta
        blk = lambda n: f"Fix review: blocked {h(n)}"
        # P265: #2906 (blocked at head, ~9 h, no repair), #2917 (DIRTY), #2919 (red, no seat): one OWED line each
        t_o, o1 = oboard2([(80, "BLOCKED", [blk(80)], 540), (81, "DIRTY", [], 0), (82, "BLOCKED", [], 0)],
                          red={82: ["gate"]})
        _, o_null = oboard2([(80, "BLOCKED", [blk(80)], 60)])
        _, o_a = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]},
                         fired=f"{iso(NOW - timedelta(minutes=40))} FIRED payload-fix-82-r5.json\n")
        _, o_b = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]},
                         refs=[("handoff-wip/82", "e" * 40)], cts={"e" * 40: 5})
        t_c, o_c = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]},
                           fired=f"{iso(NOW - timedelta(hours=9))} FIRED payload-fix-82-r5.json\n")
        # P279: PARK lines after the last STARTED; P265 train bucket; card 8 re-cut
        pk = "STARTED train.sh pid 1 over #83\nPARK #83 preflight: policy\nTRAIN DONE\n"
        _, o_pk = oboard2([(83, "CLEAN", [f"Fix review: merge {h(83)}"], 5)], queue_v={83: h(83)}, train=pk)
        _, o_pk0 = oboard2([(83, "CLEAN", [f"Fix review: merge {h(83)}"], 5)], queue_v={83: h(83)},
                           train="PARK #83 preflight: policy\nSTARTED train.sh pid 1 over #83\nTRAIN DONE\n")
        _, o_r3 = oboard2([(84, "CLEAN", [blk(84)] * 3, 5)])
        _, o_r2 = oboard2([(84, "CLEAN", [blk(84)] * 2, 5)])
        _, o_rc = oboard2([(84, "CLEAN", [blk(84)] * 3, 5)], bodies={84: "## Re-cut\nx"})
        _, o_rm = oboard2([(84, "CLEAN", [f"Fix review: merge {h(84)}"] * 3, 5)])
        # carry 5: BODY-AHEAD (handoff-body newer than the head, code handoff in the head)
        ba = dict(refs=[("handoff/85", "c" * 40), ("handoff-body/85", "b" * 40)], cts={h(85): 100, "b" * 40: 30})
        _, o_ba = oboard2([(85, "BLOCKED", [], 0)], **ba)
        _, o_ba0 = oboard2([(85, "BLOCKED", [], 0)], refs=ba["refs"], cts={h(85): 20, "b" * 40: 30})
        _, o_baf = oboard2([(85, "BLOCKED", [], 0)], fired=f"{iso(NOW - timedelta(minutes=10))} FIRED #85 r2\n", **ba)
        # carry 13: a disposition at the body ref's sha clears BODY-AHEAD; an older sha still owes
        _, o_bd = oboard2([(85, "BLOCKED", [], 0)], disposed=[("refs/heads/handoff-body/85", "b" * 40)], **ba)
        _, o_bd0 = oboard2([(85, "BLOCKED", [], 0)], disposed=[("refs/heads/handoff-body/85", "a" * 40)], **ba)
        # carry 14: a handoff-wip tip holding BLOCKED.md owes; a newer dispatch, a disposition or no file clears it
        bl_tip, bl_txt = "e" * 40, "# Blocked\nQuestion: which seam owns the cap?\n"
        bl = dict(refs=[("handoff-wip/blk", bl_tip)], cts={bl_tip: 60}, show={bl_tip: bl_txt})
        _, o_bl = oboard2([], dref=("blk", "f" * 40, 600), **bl)
        _, o_bl_new = oboard2([], dref=("blk", "f" * 40, 10), **bl)
        _, o_bl_disp = oboard2([], dref=("blk", "f" * 40, 600), disposed=[(f"refs/heads/handoff-wip/blk", bl_tip)], **bl)
        _, o_bl_nofile = oboard2([], refs=bl["refs"], cts=bl["cts"])
        _, o_bl_red = oboard2([(86, "BLOCKED", [], 0)], red={86: ["gate"]}, dref=("86", "f" * 40, 600),
                              refs=[("handoff-wip/86", bl_tip)], cts={bl_tip: 5}, show={bl_tip: bl_txt})
        # carry 7: a family member's handoff-wip is a seat on the PR; a bare -<N> sibling's is not
        _, o_fam = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]}, refs=[("handoff-wip/82-p1", "e" * 40)], cts={"e" * 40: 5})
        _, o_fam2 = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]}, refs=[("handoff-wip/82-2", "e" * 40)], cts={"e" * 40: 5})
        # R10-TICK-LEVELS null controls: a DIRTY and red PR a bucket already owns prints no OWED line
        rec = getattr(_module("record_row_tick", "tools/audit/seat/record_row.py"), "RECORD_BRANCH", "record")
        bk_of = lambda t: t.sections["PRS"][-1]["text"]
        gate_red = lambda n: {n: ["gate"]}
        t_tr, o_tr = oboard2([(87, "DIRTY", [], 0)], red=gate_red(87), queue_v={87: h(87)},
                             train="STARTED train.sh pid 1 over #87\n")
        t_vd, o_vd = oboard2([(88, "DIRTY", [f"Fix review: merge {h(88)}"], 5)], red=gate_red(88))
        # P657: a head that only main-remerges a merge-verdicted head is verdicted when the train's carry predicate holds
        cv_asked = []
        cv_line = lambda n: f"Fix review: merge {h(n + 1000)}"
        t_cv, o_cv = oboard2([(95, "CLEAN", [cv_line(95)], 5)], red=gate_red(95),
                             carries=lambda v, hd: cv_asked.append((v, hd)) or True)
        t_cv0, o_cv0 = oboard2([(95, "CLEAN", [cv_line(95)], 5)], red=gate_red(95), carries=lambda v, hd: False)
        cvb_asked = []
        t_cvb, o_cvb = oboard2([(95, "CLEAN", [f"Fix review: blocked {h(1095)} x: y"], 5)], red=gate_red(95),
                               carries=lambda v, hd: cvb_asked.append((v, hd)) or True)
        t_vp, o_vp = oboard2([(89, "DIRTY", [], 0)], red=gate_red(89), disp=(89,))
        t_vp0, o_vp0 = oboard2([(89, "DIRTY", [], 0)], red=gate_red(89))
        t_wf, o_wf = oboard2([(90, "CLEAN", [], 0), (91, "DIRTY", [], 0)], red=gate_red(91),
                             files={90: ["a.py"], 91: ["a.py"]})
        _, o_wf0 = oboard2([(90, "CLEAN", [], 0), (91, "DIRTY", [], 0)], red=gate_red(91),
                           files={90: ["a.py"], 91: ["b.py"]})
        t_nw, o_nw = oboard2([(92, "BLOCKED", [blk(92)], 540)], newer={92: 30})
        t_nf, o_nf = oboard2([(93, "BLOCKED", [blk(93)], 540)], newer_fail=(93,))
        _, o_nw0 = oboard2([(92, "BLOCKED", [blk(92)], 540)], newer={92: 600})
        _, o_na = oboard2([(85, "BLOCKED", [], 0)], refs=ba["refs"], cts={h(85): 100, "b" * 40: 30}, ancestor=False)
        t_rc, o_rc2 = oboard2([(94, "CLEAN", [], 0)], extra=[pr_obj(95, h(95), ms="DIRTY", branch=rec),
                                                              pr_obj(96, h(96), ms="DIRTY", draft=True),
                                                              pr_obj(97, h(97), ms="DIRTY")],
                              extra_read=(95, 96), red={95: ["gate"], 96: ["gate"], 97: ["gate"]})
        t_pr, o_pr = oboard2([(98, "DIRTY", [], 0)], via_prs=True)
        orf = tmp / "owed-roster.json"  # GB is after GA; GZ stands alone: the critical path is GA, GB
        orf.write_text(json.dumps({"groups": [
            {"group": "GA", "resume": {"stage": "not-started"}},
            {"group": "GB", "resume": {"stage": "not-started"}, "after": ["GA"]},
            {"group": "GZ", "resume": {"stage": "not-started"}}]}))
        gpr = lambda n, g, ms="DIRTY": pr_obj(n, h(n), ms=ms, branch=f"fix/{g}")
        t_ae, o_ae = oboard2([], extra=[gpr(90, "ga", "CLEAN"), gpr(91, "gb")], extra_read=(90, 91),
                             red=gate_red(91), roster=str(orf))
        _, o_ae0 = oboard2([], extra=[gpr(91, "gb")], extra_read=(91,), red=gate_red(91), roster=str(orf))
        _, o_co = oboard2([], extra=[gpr(99, "gz"), gpr(100, "gb")], extra_read=(99, 100), roster=str(orf))
        orf2 = tmp / "owed-roster-out.json"  # GB critical; GO outside, GH a hotfix, GZ plain
        orf2.write_text(json.dumps({"groups": [
            {"group": "GA", "resume": {"stage": "not-started"}},
            {"group": "GB", "resume": {"stage": "not-started"}, "after": ["GA"]},
            {"group": "GZ", "resume": {"stage": "not-started"}},
            {"group": "GO", "source": "outside", "resume": {"stage": "not-started"}},
            {"group": "GH", "hotfix": True, "resume": {"stage": "not-started"}}]}))
        _, o_ro = oboard2([], extra=[gpr(99, "gz"), gpr(100, "gb"), gpr(102, "go"), gpr(103, "gh")],
                          extra_read=(99, 100, 102, 103), roster=str(orf2))
        _, o_rn = oboard2([], extra=[gpr(99, "gz"), gpr(100, "gb")], extra_read=(99, 100), roster=str(orf))
        # A fork-head outside PR: its branch is no group's, the roster's resume.pr maps it (#3304 round 2)
        def fork_roster(pr):
            f = tmp / f"owed-roster-fork-{pr}.json"
            f.write_text(json.dumps({"groups": [
                {"group": "GA", "resume": {"stage": "not-started"}},
                {"group": "GB", "resume": {"stage": "not-started"}, "after": ["GA"]},
                {"group": "GO", "source": "outside", "resume": {"stage": "not-started", "pr": pr}}]}))
            return str(f)
        fork = lambda: pr_obj(98, h(98), ms="DIRTY", branch="patch-1")
        _, o_fk = oboard2([], extra=[gpr(100, "gb"), fork()], extra_read=(100, 98), roster=fork_roster(98))
        _, o_fk0 = oboard2([], extra=[gpr(100, "gb"), fork()], extra_read=(100, 98), roster=fork_roster(None))
        pd = tmp / "payloads"
        pd.mkdir()
        pf = pd / "payload-fix-86-r1.json"
        pf.write_text("{}")
        os.utime(pf, ((NOW - timedelta(minutes=60)).timestamp(),) * 2)
        def fire_owed(fired):
            fl = tmp / "fired-fo.log"
            fl.write_text(fired)
            tf = tick(prs=[], fired_log=str(fl), payload_dir=str(pd))
            tf.payloads("PRS")
            return [x["text"] for x in tf.sections.get("PRS", []) if x["text"].startswith("OWED fire-owed") and x["flag"]]
        fo, fo0 = fire_owed(""), fire_owed("FIRED payload-fix-86-r1.json\n")
        pd2 = tmp / "payloads-young"
        pd2.mkdir()
        pf2 = pd2 / "payload-fix-86-r2.json"
        pf2.write_text("{}")
        os.utime(pf2, ((NOW - timedelta(minutes=owatch.FIRE_GRACE_MIN - 5)).timestamp(),) * 2)
        tfy = tick(prs=[], fired_log=os.devnull, payload_dir=str(pd2))
        tfy.payloads("PRS")
        fo_young = [x["text"] for x in tfy.sections.get("PRS", []) if x["text"].startswith("OWED fire-owed")]
        bk = t_o.sections["PRS"][-1]["text"]
        a, f = check("OWED buckets", [
            ("#2906 / #2917 / #2919 shapes each print one OWED line naming the reason",
             len(o1) == 3 and "fixer-round #80" in o1[0] + o1[1] + o1[2] and any("dirty #81" in x for x in o1)
             and any("red-unowned #82" in x and "red gate" in x for x in o1)),
             ("null: blocked at head for 1 h (inside the round) prints nothing", o_null == []),
            ("every open PR has exactly one bucket (count line sums to the PRs read)",
             bk.startswith("buckets: ") and sum(int(x.rsplit(" ", 1)[1]) for x in bk[9:].split(", ")) == 3),
            ("carry 6 arm (a): a payload-file FIRED line inside the window is a seat on it", o_a == []),
            ("carry 6 arm (b): handoff-wip moved inside the window is a seat on it", o_b == []),
            ("carry 6 null (c): neither, or a fire outside the window, is RED-UNOWNED",
             len(o_c) == 1 and "red-unowned" in o_c[0]),
            ("P279: a PARK after the last STARTED is owed naming the step; a PARK before it is in train",
             len(o_pk) == 1 and "train-parked preflight: policy" in o_pk[0] and o_pk0 == []),
            ("card 8: the third blocked verdict owes a re-cut; two, a recorded re-cut, and merges owe none",
             len(o_r3) == 1 and "recut #84" in o_r3[0] and "3 blocked" in o_r3[0]
             and o_r2 == [] and o_rc == [] and o_rm == []),
            ("carry 5 BODY-AHEAD: a body ref newer than the head owes; an older one, or a fire, does not",
             len(o_ba) == 1 and "body-ahead #85" in o_ba[0] and o_ba0 == [] and o_baf == []),
            ("carry 7: a wip ref of a family member (-p1) is a seat; a bare -<N> sibling's is not",
             not any("red-unowned" in x for x in o_fam) and any("red-unowned" in x for x in o_fam2)),
            ("carry 13: a disposition at the body sha clears BODY-AHEAD; one at an older sha still owes",
             o_bd == [] and len(o_bd0) == 1 and o_bd0[0].startswith("OWED body-ahead #85")),
            ("carry 14: a BLOCKED.md tip owes, naming topic, sha and Question line",
             len(o_bl) == 1 and o_bl[0] == f"OWED blocked-stop blk {bl_tip[:12]} Question: which seam owns the cap?"),
            ("carry 14: a newer dispatch, a disposition at the sha, or a tip without the file owes nothing",
             o_bl_new == [] and o_bl_disp == [] and o_bl_nofile == []),
            ("carry 14: a red PR whose only move is a BLOCKED.md tip is still RED-UNOWNED",
             any(x.startswith("OWED red-unowned #86") for x in o_bl_red)),
            ("carry 5 FIRE-OWED: a rendered payload with no FIRED line owes; one a FIRED line names does not",
             len(fo) == 1 and "payload-fix-86-r1.json" in fo[0] and fo0 == [] and fo_young == []),
            ("null: a DIRTY, red PR in train (a queue verdict, no merge verdict) prints no OWED, names the bucket",
             o_tr == [] and "train 1" in bk_of(t_tr)),
            ("P657: a red PR whose head carries an older merge verdict is verdicted, no RED-UNOWNED line",
             o_cv == [] and "verdicted 1" in bk_of(t_cv) and cv_asked == [(h(1095), h(95))]),
            ("P657 null control: the same PR with the carry predicate refusing is still RED-UNOWNED",
             len(o_cv0) == 1 and o_cv0[0].startswith("OWED red-unowned #95")),
            ("P657 merge guard: a carried *blocked* verdict at an older head is not verdicted, still RED-UNOWNED",
             "verdicted" not in bk_of(t_cvb) and len(o_cvb) == 1 and o_cvb[0].startswith("OWED red-unowned #95")
             and cvb_asked == []),
            ("null: a DIRTY, red PR with a merge verdict at its head is verdicted, owed nothing",
             o_vd == [] and "verdicted 1" in bk_of(t_vd)),
            ("null: a DIRTY, red PR on the dispatch record is verdict-pending; off it, it is owed",
             o_vp == [] and "verdict-pending 1" in bk_of(t_vp) and len(o_vp0) == 1 and "dirty #89" in o_vp0[0]),
            ("null: a DIRTY, red PR sharing a file with a lower open PR is waiting-on it; a disjoint one is owed",
             o_wf == [] and "waiting-on 1" in bk_of(t_wf) and len(o_wf0) == 1 and "dirty #91" in o_wf0[0]),
            ("blocked arm: a handoff tip newer than the verdict is a fixer-round, an older one is owed",
             o_nw == [] and "fixer-round 1" in bk_of(t_nw) and len(o_nw0) == 1 and "fixer-round #92" in o_nw0[0]),
            ("O3: an unreadable handoff ref is UNREADABLE and no OWED line, never a stalled fixer-round",
             o_nf == [] and "unreadable 1" in bk_of(t_nf)
             and any(x["text"].startswith("UNREADABLE: owed buckets") and "#93" in x["text"] for x in t_nf.sections["PRS"])),
            ("BODY-AHEAD: a code handoff that is not in the head is no repair done", o_na == []),
            ("O4: the count line names what it leaves out (record branch, draft, comments unread) beside the buckets",
             o_rc2 == [] and bk_of(t_rc) == "buckets: review-owed 1; not bucketed: comments unread 1, draft 1, record branch 1"),
            ("a tick's PRS pass runs the level: a DIRTY PR prints its OWED line from prs(), not only from owed_levels()",
             len(o_pr) == 1 and "dirty #98" in o_pr[0]),
            ("null: a DIRTY, red PR whose group is after an open group is waiting-on it; with no open PR there it is owed",
             o_ae == [] and "waiting-on 1" in bk_of(t_ae) and len(o_ae0) == 1 and "dirty #91" in o_ae0[0]),
            ("the critical-path group's OWED line prints before a lower-numbered PR's outside it",
             len(o_co) == 2 and "#100" in o_co[0] and "#99" in o_co[1]),
            ("a hotfix's OWED line prints first, then the outside and critical-path groups' as one "
             "rank by number, then the rest",
             [x.split()[2] for x in o_ro] == ["#103", "#100", "#102", "#99"]),
            ("null control: a roster with no outside group and no hotfix orders as the critical path first",
             [x.split()[2] for x in o_rn] == ["#100", "#99"] and [x.split()[2] for x in o_co] == ["#100", "#99"]),
            ("a fork-head outside PR, mapped by resume.pr, shares the critical path's rank and orders by number "
             "(#98 first); unrecorded, it is the other rank, after it",
             [x.split()[2] for x in o_fk] == ["#98", "#100"] and [x.split()[2] for x in o_fk0] == ["#100", "#98"])])
        total, failed = total + a, failed + f
        # Carry 2 (P267): a paused.json record older than PAUSED_OWED_MIN with no train running is owed.
        with tempfile.TemporaryDirectory() as ptd:
            qpath = os.path.join(ptd, "queue.json")
            now_ts = datetime.datetime(2026, 11, 11, 12, 0, tzinfo=datetime.timezone.utc)

            def paused_owed(age_min, write=True):
                if write:
                    with open(os.path.join(ptd, "paused.json"), "w") as fh:
                        json.dump([{"pr": 7, "head": "a" * 40, "run_ids": [1],
                                    "paused_at": now_ts.timestamp() - age_min * 60}], fh)
                tt = Tick("o/r", ".", queue=[qpath], now=now_ts)
                tt.paused_unresumed("TRAIN")
                return [x["text"] for x in tt.sections.get("TRAIN", []) if x["text"].startswith("OWED paused-ci")]
            o_old, o_young = paused_owed(PAUSED_OWED_MIN + 5), paused_owed(PAUSED_OWED_MIN - 5)
            os.remove(os.path.join(ptd, "paused.json"))
            o_none = paused_owed(0, write=False)
        a, f = check("OWED paused CI", [
            ("paused CI: a record older than the bound is owed, naming 'paused CI never resumed'",
             len(o_old) == 1 and "#7" in o_old[0] and "paused CI never resumed" in o_old[0]),
            ("null: a younger record, and no paused.json, owe nothing", o_young == [] and o_none == [])])
        total, failed = total + a, failed + f
        # PRS (c): DIRTY names the conflicted files from git merge-tree first;
        # the claimnotes repair only for claim files alone (#2569's shape).
        claim = CLAIM_FILES[0]
        for label, rc_mt, out, want in (
                ("content conflict", 1, f"{V}\ntools/audit/seat/roster_edit.py\n{claim}\n",
                 "content conflict in tools/audit/seat/roster_edit.py"),
                ("claim files only", 1, f"{V}\n{claim}\n", "claimnotes driver"),
                ("merge-tree unreadable", 128, "fatal: bad object", "could not answer")):
            t = tick(prs=[pr_obj(72, H1, ms="DIRTY")], runs_at={H1: [run_obj("tests")]})
            t._git.h.insert(0, (("merge-tree", "--write-tree", "origin/main", H1), rc_mt, out))
            t.one_pr("PRS", pr_obj(72, H1, ms="DIRTY"), None, ["tests"])
            dirty = [x["text"] for x in t.findings if x["text"].startswith("#72: mergeable state DIRTY")]
            a, f = check(f"K15 (c) DIRTY {label}", [
                ("one DIRTY line naming the classification", len(dirty) == 1 and want in dirty[0]),
                ("claimnotes only for claim files alone",
                 ("claimnotes" in dirty[0]) == (label == "claim files only") if dirty else False)])
            total, failed = total + a, failed + f

        # PRS (c) against real git, through the tick's own Tick.git: a clone
        # with the claimnotes driver installed (claim-files.md: every clone),
        # which resolves a notes-only claim conflict GitHub reports DIRTY and
        # prints MERGE-CLAIM to stderr.
        tg = _module("throwaway_git_tick", "tests/throwaway_git.py")
        for label, files, want in (
                ("claim files only, driver installed", {claim: "# claims-for: 1\n# c\n"}, "claimnotes driver"),
                ("content and claim, driver installed",
                 {claim: "# claims-for: 1\n# c\n", "roster_edit.py": "c\n"},
                 f"content conflict in roster_edit.py, {claim}: back")):
            with tempfile.TemporaryDirectory() as d:
                env = tg.throwaway_git_init(d, "-q", "-b", "main")

                def rg(*argv):
                    return subprocess.run(["git", *argv], cwd=d, env=env, capture_output=True, text=True).stdout

                def commit(fs: dict, msg: str) -> None:
                    for f, text in fs.items():
                        (Path(d) / f).parent.mkdir(parents=True, exist_ok=True)
                        (Path(d) / f).write_text(text)
                    rg("add", "-A")
                    rg("commit", "-qm", msg)

                rg("config", "merge.claimnotes.driver",
                   f"{sys.executable} {ROOT / 'tests/env_drift.py'} --merge-claim-file %O %A %B %L %P")
                rg("remote", "add", "origin", d)
                commit({claim: "# claims-for: 1\n", "roster_edit.py": "0\n",
                        ".gitattributes": f"{claim} merge=claimnotes\n"}, "base")
                rg("checkout", "-qb", "pr", "main")
                commit(files, "pr")
                rg("checkout", "-q", "main")
                commit({claim: "# claims-for: 1\n# m\n", "roster_edit.py": "m\n"}, "main")
                head = rg("rev-parse", "pr").strip()
                t = tick(prs=[pr_obj(73, head, ms="DIRTY")], runs_at={head: [run_obj("tests")]}, checkout=d)
                t._git = None  # the real runner, stdout and stderr as Tick.git reads them
                t.one_pr("PRS", pr_obj(73, head, ms="DIRTY"), None, ["tests"])
                dirty = [x["text"] for x in t.findings if x["text"].startswith("#73: mergeable state DIRTY")]
                a, f = check(f"K15 (c) DIRTY real git, {label}", [
                    ("one DIRTY line naming the classification", len(dirty) == 1 and want in dirty[0]),
                    ("no MERGE-CLAIM line read as a file", not any("MERGE-CLAIM" in x for x in dirty))])
                total, failed = total + a, failed + f

        # ---- D. non-standard conclusions ----
        for concl, want in (("cancelled", True), ("failure", False)):
            t = tick(prs=[pr_obj(70, H1)],
                     runs_at={H1: [run_obj("budget-raise-gate",
                                           conclusion=concl)]},
                     bodies={70: "## Red checks\n\nbudget-raise-gate: answered\n"})
            t.one_pr("PRS", pr_obj(70, H1), None, ["tests"])
            a, f = check("nonstandard conclusions", [
                (f"{concl}: rerun item {'present' if want else 'absent'}",
                 any("rerun budget-raise-gate" in x["text"]
                     for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # ---- E. mandate-cite drift ----
        for body, want in (("Agent approval under mandate 999999.", True),
                           (f"Agent approval under mandate {mid}.", False)):
            t = tick(prs=[pr_obj(50, H1)], runs_at={H1: [run_obj("tests")]},
                     reviews={50: [{"user": {"login": "tvofi"},
                                    "state": "APPROVED", "commit_id": H1,
                                    "submitted_at": iso(NOW), "body": body}]})
            t.checkout = str(version)
            t._files = {50: ["tools/audit/seat/x.py"]}
            t.git = git_factory(files="tools/audit/seat/x.py",
                                show={"origin/main:" + CODEOWNERS:
                                      "/tools/ @tvofi\n"})
            t.mandate("MAIN")
            t.owner_reviews("PRS", [{"number": 50, "headRefOid": H1,
                                     "headRefName": "fix/50",
                                     "mergeStateStatus": "CLEAN", "title": "t",
                                     "createdAt": iso(NOW),
                                     "updatedAt": iso(NOW)}])
            a, f = check("mandate-cite drift", [
                (f"cite {body[-8:]}: {'flagged' if want else 'not flagged'}",
                 any("re-post the review citing the in-force mandate"
                     in x["text"] for x in t.findings) == want),
            ])
            total, failed = total + a, failed + f

        # ---- main-red dispatch briefs: required lane, bot lane ----
        gh = Stub()
        gh.on("commits/main", out=H1)
        gh.on_ruleset_list()
        gh.on("rulesets/42", out="tests\nclosures\n")
        gh.on(f"commits/{H1}/check-runs",
              out=json.dumps(run_obj("tests", conclusion="failure", cid=424242))
              + "\n" + json.dumps(run_obj("record-autofix",
                                           conclusion="failure", cid=424243))
              + "\n" + json.dumps(run_obj("closures", conclusion="failure", cid=424245)))
        # the stub answers what `gh api --jq .output` returns: the output
        # object itself, not the response body
        gh.on("check-runs/424242", out=json.dumps(
            {"summary": "closures scope drifted",
             "text": ">>> FAILED: tests/stress.py\n"
                     "error: UNDER-SCOPED closures.json"}))
        gh.on("check-runs/424243", out=json.dumps(
            {"summary": "skip-failed-recording: no bot commit is coming",
             "text": ""}))
        # an Actions job publishes no check-run output: the output object is all null, the job's log holds the line
        gh.on("check-runs/424245", out=json.dumps({"title": None, "summary": None, "text": None}))
        gh.on("actions/jobs/424245/logs",
              out="\x1b[36;1mrun gate\x1b[0m\nstep ok\n\x1b[31;1mERROR: closure drift in tests/closures.json\x1b[0m\nafter\n")
        gh.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
        gh.on("rate_limit", out=json.dumps({"remaining": 4000, "limit": 5000}))
        t = Tick("o/r", str(version), gh=gh, git=Stub(),
                 proc=lambda p: [], now=NOW)
        t.main()
        briefs = [l["text"] for l in t.sections["MAIN"]
                  if l["text"].startswith("ci-autofix:")
                  or l["text"].startswith("main-red ")]
        tests_brief = next((b for b in briefs if "main-red tests" in b), "")
        bot_brief = next((b for b in briefs if "record-autofix" in b), "")
        log_brief = next((b for b in briefs if "main-red closures" in b), "")
        a, f = check("main-red briefs", [
            ("P541: a check-run with null output quotes the error line of the job's log, escapes stripped",
             'error line: "ERROR: closure drift in tests/closures.json"' in log_brief and "\x1b" not in log_brief),
            ("P541 null control: a check-run with its own output makes no log read",
             not any("actions/jobs/424242/logs" in " ".join(c) for c in gh.calls)
             and any("actions/jobs/424245/logs" in " ".join(c) for c in gh.calls)),
            ("required-lane brief has the four fields",
             all(k in tests_brief for k in
                 ("main-red tests", "job 424242", "error line:",
                  "suspected class: gate-file change",
                  "dispatch a fixer seat"))),
            ("bot-lane brief leads with the ci-autofix rule and quotes the "
             "summary",
             bot_brief.startswith("ci-autofix: read the bot's job summary")
             and "skip-failed-recording" in bot_brief),
        ])
        total, failed = total + a, failed + f

        # ---- main-red on the self-test drift step: held by selftest-absorb (P-R11-SELFTEST-ABSORB) ----
        def absorb_tick(compare_rc, ahead="1"):
            g = Stub()
            g.on("commits/main", out=H1)
            g.on_ruleset_list()
            g.on("rulesets/42", out="tests\n")
            g.on(f"commits/{H1}/check-runs", out="\n".join(json.dumps(run_obj(n, conclusion="failure", cid=c)) for n, c in (
                ("governance / instrument-self-tests", 136902224642), ("instrument-self-tests", 5002),
                ("governance / other-self-tests", 5003))))
            g.on("actions/jobs/136902224642/logs", out="")
            g.on("actions/jobs/136902224642", out=SELFTEST_DRIFT + "\n")
            g.on("actions/jobs/5002/logs", out="FAILED: a mutant survived\n")
            g.on("actions/jobs/5002", out="Show the beat's job rows refusing their own fixtures\n" + SELFTEST_DRIFT + "\n")
            # Another lane whose one failed step bears the drift step's name:
            # the hold is the instrument-self-tests lane's alone.
            g.on("actions/jobs/5003/logs", out="FAILED: other\n")
            g.on("actions/jobs/5003", out=SELFTEST_DRIFT + "\n")
            g.on("check-runs/", out=json.dumps({"title": None, "summary": None, "text": None}))
            g.on("compare/main...handoff/selftest-absorb", rc=compare_rc,
                 out="" if compare_rc else ahead + " 25238b470a" + "c" * 30)
            g.on("issues/201/comments", out=json.dumps([[MAN]])).on("/comments?per_page", out="[[]]")
            g.on("rate_limit", out=json.dumps({"remaining": 4000, "limit": 5000}))
            tk = Tick("o/r", str(version), gh=g, git=Stub(), proc=lambda p: [], now=NOW)
            tk.main()
            got = [x["text"] for x in tk.sections["MAIN"] if x["text"].startswith("main-red ")]
            return (next((b for b in got if b.startswith("main-red governance / instrument-self-tests")), ""),
                    next((b for b in got if b.startswith("main-red instrument-self-tests")), ""), g,
                    next((b for b in got if b.startswith("main-red governance / other-self-tests")), ""))
        held, both, g, other = absorb_tick(0)
        unheld, _, _, _ = absorb_tick(1)
        level, _, _, _ = absorb_tick(0, ahead="0")
        wf = (Path(__file__).resolve().parents[3] / ".github/workflows/governance.yml").read_text()
        a, f = check("main-red held by selftest-absorb", [
            ("run 44922703115's job 136902224642, the drift step its one failed step, reads held by selftest-absorb "
             "and the standing ref's sha, never a fixer dispatch",
             "held by selftest-absorb 25238b470acc (handoff/selftest-absorb)" in held
             and "dispatch a fixer seat" not in held and "job 136902224642" in held),
            ("null control: a second failed step beside the drift step is the fixer brief",
             "dispatch a fixer seat" in both and "held by" not in both),
            ("no standing ref ahead of main: still held, saying so",
             "held by selftest-absorb (no handoff/selftest-absorb ahead of main)" in unheld),
            ("the standing ref level with main (ahead_by 0) names no sha: held, saying none is ahead",
             "held by selftest-absorb (no handoff/selftest-absorb ahead of main)" in level
             and "25238b470acc" not in level),
            ("another lane whose one failed step bears the drift step's name is the fixer brief, never held",
             "dispatch a fixer seat" in other and "held by" not in other and "job 5003" in other),
            ("the held lane reads neither its check-run output nor its log",
             not any("check-runs/136902224642" in " ".join(c) or "136902224642/logs" in " ".join(c) for c in g.calls)),
            ("the drift step's name and job id are governance.yml's",
             f"\n  {SELFTEST_JOB}:\n" in wf and f"- name: {SELFTEST_DRIFT}\n        id: drift\n" in wf),
        ])
        total, failed = total + a, failed + f

        # ---- ETA: beat age, lane median, orchestrator ETAS ----
        stale_log = tmp / "stale-train.log"
        stale_log.write_text("#2143 serial: grader\n")
        old = NOW.timestamp() - 3 * 3600
        import os as _os
        _os.utime(stale_log, (old, old))
        t = tick(procs=lambda pattern: [(21, "python3 -u merge_train.py run q")],
                 train_log=str(stale_log))
        t.eta()
        a, f = check("ETA beat", [
            ("stale beat flagged", any("train beat stale" in x["text"]
                                       for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        fresh_log = tmp / "fresh-train.log"
        fresh_log.write_text("#2143 serial: grader\n")
        t = tick(procs=lambda pattern: [(21, "python3 -u merge_train.py run q")],
                 train_log=str(fresh_log))
        t.eta()
        a, f = check("ETA beat fresh", [
            ("fresh beat silent", not any("train beat stale" in x["text"]
                                          for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        (version / "tests").mkdir(exist_ok=True)
        (version / "tests" / "ci_budgets.json").write_text(
            json.dumps({"critical_path_minutes": 61.0}))
        slow = NOW - datetime.timedelta(hours=3)
        t = tick(prs=[pr_obj(95, H1)], checkout=str(version),
                 runs_at={H1: [run_obj("composed-proof", status="in_progress",
                                       started=slow)]})
        t.prs(["tests"])
        t.eta()
        a, f = check("ETA lane", [
            ("over-median pending flagged", any("vs median 61.0" in x["text"]
                                                for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        quick = NOW - datetime.timedelta(minutes=30)
        t = tick(prs=[pr_obj(95, H1)], checkout=str(version),
                 runs_at={H1: [run_obj("composed-proof", status="in_progress",
                                       started=quick)]})
        t.prs(["tests"])
        t.eta()
        a, f = check("ETA lane within", [
            ("within-median pending silent", not any("vs median" in x["text"]
                                                     for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        etas = tmp / "etas.txt"
        etas.write_text("pr=2149 expected-by="
                        + iso(NOW - datetime.timedelta(hours=1))
                        + " note=review owed\n")
        qd = tmp / "qeta.json"
        qd.write_text(json.dumps([{"pr": 2149}]))
        t = tick(queue=str(qd))
        t.eta()
        a, f = check("ETA orchestrator", [
            ("missed ETA flagged", any("ETA missed for #2149" in x["text"]
                                       for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        (tmp / "noetas").mkdir()
        qd2 = tmp / "noetas" / "q.json"
        qd2.write_text(json.dumps([{"pr": 2149}]))
        t = tick(queue=str(qd2))
        t.eta()
        a, f = check("ETA absent file", [
            ("absent ETAS file silent", not any("ETA missed" in x["text"]
                                                for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- policy drift ----
        pstate = tmp / "policy-drift.state"
        pstate.write_text("1" * 40 + "\n")
        t = tick(policy_now="2" * 40, policy_state=str(pstate))
        t.policy_drift("MAIN")
        a, f = check("policy drift", [
            ("moved corpus flagged", any("policy corpus moved at 2222"
                                         in x["text"] for x in t.findings)),
            ("state file updated", pstate.read_text().strip() == "2" * 40),
        ])
        total, failed = total + a, failed + f
        t = tick(policy_now="2" * 40, policy_state=str(pstate))
        t.policy_drift("MAIN")
        a, f = check("policy all-clear", [
            ("unchanged corpus not flagged", not any("policy corpus moved"
                                                     in x["text"]
                                                     for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- production order: run() as the heartbeat calls it. The stale
        # review and the mandate-cite drift must both fire even though PRS
        # runs before MAIN: run() reads the mandate first. ----
        for cite, want in (("mandate 999999.", True),
                           (f"mandate {mid}.", False)):
            t = tick(prs=[pr_obj(90, H1)], runs_at={H1: [run_obj("tests")]},
                     reviews={90: [{"user": {"login": "tvofi"},
                                    "state": "APPROVED", "commit_id": H1,
                                    "submitted_at": iso(NOW),
                                    "body": "Agent approval under " + cite}]},
                     files="tools/audit/seat/x.py",
                     codeowners_text="/tools/ @tvofi\n")
            rep = t.run()
            a, f = check("production order", [
                (f"cite {cite}: mandate-cite drift {'fires' if want else 'silent'}",
                 any("re-post the review citing the in-force mandate"
                     in x["text"] for x in rep["findings"]) == want),
                ("mandate read before PRS (live id set)",
                 getattr(t, "_mandate_live", None) == mid),
            ])
            total, failed = total + a, failed + f

        # ---- record-issue thread read: paginated read finds an unrecorded merge ----
        t = tick(handover="e" * 40, behind_handover=3,
                 merges=f"{'d' * 40} Merge pull request #78 from tvofi/y",
                 record_comments=[[]])
        t.state()
        rec_id = _module("budget_raise_gate_tick", "tools/policy/budget_raise_gate.py").RECORD_ISSUE
        a, f = check("record thread read", [
            ("record beat found via record-issue comments (no unreadable)",
             any("record beat owed" in x["text"] for x in t.findings)
             and not any("UNREADABLE" in x["text"] and f"#{rec_id}"
                         in x["text"] for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- orphans: usage output is never data ----
        t = tick(bus_refs=["usage: bus.sh watch", "usage: bus.sh publish",
                           " 7 more usage lines"], bus_rc=1)
        t.orphans("REPLAN")
        a, f = check("orphans unavailable", [
            ("one unavailable finding, no usage parsed as refs",
             any("bus.sh orphans unavailable" in x["text"]
                 for x in t.findings)
             and not any(x["text"].startswith("OWED handoff")
                         for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- closes negation: "does not fix #N" is not a declared close ----
        t = tick(handover="e" * 40, behind_handover=3,
                 merges24="Merge pull request #81 from tvofi/x",
                 bodies={81: "Does `not fix #205` here.\n\nThis leaves #205 "
                             "open; closes #201.\n"},
                 graphql={81: [{"number": 201}]})
        t.state()
        a, f = check("closes negation", [
            ("negated and code-spanned numbers not declared",
             not any("closes mismatch" in x["text"] for x in t.findings)),
        ])
        total, failed = total + a, failed + f
        t = tick(handover="e" * 40, behind_handover=3,
                 merges24="Merge pull request #81 from tvofi/x",
                 bodies={81: "Closes #205."},
                 graphql={81: []})
        t.state()
        a, f = check("closes real mismatch", [
            ("a real declared-not-closed still flagged",
             any("closes mismatch" in x["text"] and "#205" in x["text"]
                 for x in t.findings)),
        ])
        total, failed = total + a, failed + f

        # ---- WIP (the dispatch cap) and the coordinator count (tvofi, 2026-10-20) ----
        coord, row = "custom_components/heatpump_optimizer/coordinator.py", "dev/programme/delivery/1.md"
        app, dep = {"login": "app/hpo-author", "is_bot": True}, {"login": "app/dependabot", "is_bot": True}
        wipfile = tmp / "wip.json"

        def wip_roster(n: int) -> str:  # n in-progress groups beside a done one
            wipfile.write_text(json.dumps({"groups": [
                {"group": f"W{i}", "resume": {"stage": "in-progress"}}
                for i in range(n)] + [{"group": "DONE", "resume": {"stage": "done"}}]}))
            return str(wipfile)

        def cap_board(specs, roster=None):  # [(n, title, author, files | None)] -> the PRS lines
            heads = {n: f"{n:040x}" for n, *_ in specs}
            t = tick(prs=[{**pr_obj(n, heads[n]), "title": ti, "author": au} for n, ti, au, _ in specs],
                     roster=roster)
            t.checkout = str(version)
            base, fs = git_factory(), {heads[n]: f for n, _, _, f in specs}

            def git(argv):
                if argv[:1] == ["diff"]:
                    f = fs.get(argv[-1])
                    return (0, f) if f is not None else (1, "unreadable")
                return base(argv)
            t.git = git
            t.prs(["tests"])
            return t.sections["PRS"]

        def one(lines, prefix):
            hits = [l for l in lines if l["text"].startswith(prefix)]
            return hits[0] if len(hits) == 1 else {"flag": None, "text": f"{len(hits)} lines"}

        at = cap_board([(n, "t", app, f"{row} {coord}" if n < 3 else row) for n in range(6)],
                       roster=wip_roster(6))
        below = cap_board([(n, "t", app, f"{row} {coord}" if n < 2 else row) for n in range(5)]
                          + [(7, "record: rows", app, coord), (8, "bump", dep, coord)],
                          roster=wip_roster(5))
        unread = cap_board([(1, "t", app, row), (2, "t", app, None)], roster=wip_roster(5))
        # A board far over the old open cap, and a roster at 5: WIP does not move.
        board = cap_board([(n, "t", app, row) for n in range(20)], roster=wip_roster(5))
        no_roster = cap_board([(1, "t", app, row)])
        old_cap = os.environ.get("HPO_WIP_CAP")
        os.environ["HPO_WIP_CAP"] = "x"
        try:
            badcap = cap_board([(1, "t", app, row)], roster=wip_roster(5))
        finally:
            if old_cap is None:
                os.environ.pop("HPO_WIP_CAP", None)
            else:
                os.environ["HPO_WIP_CAP"] = old_cap
        a, f = check("WIP cap", [
            ("six in-progress groups: WIP: 6/6, flagged",
             one(at, "WIP: ")["flag"] is True and one(at, "WIP: ")["text"].startswith("WIP: 6/6 (open PRs 6)")),
            ("five in-progress beside a record: and a bot pull request: WIP: 5/6, not flagged",
             one(below, "WIP: ") == {"flag": False, "text": "WIP: 5/6 (open PRs 5)"}),
            ("WIP is the roster's groups, not the open board: 20 open PRs still WIP: 5/6",
             one(board, "WIP: ") == {"flag": False, "text": "WIP: 5/6 (open PRs 20)"}),
            ("a roster it cannot read is UNREADABLE, never WIP: 0/6",
             any(l["flag"] and "UNREADABLE: roster" in l["text"] for l in no_roster)
             and not any(l["text"].startswith("WIP: ") for l in no_roster)),
            ("three counted PRs touch the coordinator: 3/2, flagged",
             one(at, "coordinator.py PRs: ") == {"flag": True, "text": "coordinator.py PRs: 3/2 (#0, #1, #2)"}),
            ("two counted touch it (the record and bot ones uncounted): 2/2, not flagged",
             one(below, "coordinator.py PRs: ") == {"flag": False, "text": "coordinator.py PRs: 2/2 (#0, #1)"}),
            ("a diff it cannot read flags the coordinator count as a floor",
             one(unread, "coordinator.py PRs: ")["flag"] is True
             and "UNREADABLE at #2, so at least 0" in one(unread, "coordinator.py PRs: ")["text"]),
            ("open PRs by class: the three touching a product path are production",
             one(at, "open PRs by class: ") == {"flag": False, "text": "open PRs by class: 3 production, "
                                                "3 machinery; machinery slots 3/10 (10 of 20 reserved for production)"}),
            ("an unread diff is its own class, counted against the machinery slots",
             one(unread, "open PRs by class: ")["text"].startswith(
                 "open PRs by class: 0 production, 1 machinery, 1 unread; machinery slots 2/10")),
            ("twenty machinery PRs fill the machinery slots: flagged (null: six above are not)",
             one(board, "open PRs by class: ")["flag"] is True),
            ("an invalid HPO_WIP_CAP is UNREADABLE, never a count",
             any(l["flag"] and "UNREADABLE: WIP cap" in l["text"] for l in badcap)
             and not any(l["text"].startswith("WIP: ") for l in badcap)),
        ])
        total, failed = total + a, failed + f

        # ---- verdict levels: MERGE-READY / BLOCKED-UNFIXED (2026-10-18) ----
        apr = {"login": "hpo-approver[bot]", "id": 330097732, "type": "Bot"}
        old_h, vt = "9" * 40, iso(NOW - datetime.timedelta(hours=1))

        def vc(cid, body, at=vt, user=apr):
            return {"id": cid, "user": user, "created_at": at, "body": body}

        def vboard(specs, handoffs=None, fail=(), unsettled=()):  # [(n, ms[:rd], [comments])], {topic: commit-epoch}
            heads = {n: f"{n:040x}" for n, *_ in specs}
            extra = [((f"issues/{n}/comments?per_page=100",), 1 if n in fail else 0,
                      "HTTP 502" if n in fail else json.dumps([cs])) for n, _, cs in specs]
            board = [pr_obj(n, heads[n], ms=ms.split(":")[0], rd=(ms.split(":") + [""])[1],
                            draft=ms.endswith(":DRAFT")) for n, ms, _ in specs]
            t = tick(prs=board, gh_extra=extra)
            t._unsettled = {n: True for n in unsettled}
            for topic, ct in (handoffs or {}).items():
                t._git.on(("ls-remote", f"refs/heads/handoff/{topic}"), out=f"{'7' * 40}\trefs/heads/handoff/{topic}\n")
            t._git.on(("ls-remote",), out="")
            t._git.on(("log", "-1", "--format=%ct"), out=str(int(min((handoffs or {"_": 0}).values()))))
            t.verdict_levels("PRS", board)
            return t.sections.get("PRS", []), heads

        h = lambda n: f"{n:040x}"
        lines, heads = vboard([
            (40, "CLEAN", [vc(1, f"Fix review: merge {h(40)}\n\nRESULT ok")]),
            (41, "CLEAN", [vc(2, f"Fix review: merge {old_h}")]),
            (42, "DIRTY", [vc(3, f"Fix review: merge {h(42)}")]),
            (43, "UNSTABLE", [vc(4, f"Fix review: blocked {h(43)} harness: x", at=iso(NOW - datetime.timedelta(hours=3))),
                              vc(5, f"Fix review: merge {h(43)}")]),
            (44, "BLOCKED", [vc(6, f"Fix review: blocked {h(44)} harness: class open")]),
            (45, "CLEAN", [vc(7, f"Fix review: merge {h(45)}", user={"login": "tvofi", "id": 1, "type": "User"})]),
            (46, "BLOCKED", [vc(8, f"Fix review: blocked {old_h} harness: x")]),
        ])
        txt = [l["text"] for l in lines]
        fixed, _ = vboard([(47, "BLOCKED", [vc(9, f"Fix review: blocked {h(47)} harness: x")])],
                          handoffs={"47": int((NOW - datetime.timedelta(minutes=10)).timestamp())})
        stale_fix, _ = vboard([(48, "BLOCKED", [vc(10, f"Fix review: blocked {h(48)} harness: x")])],
                              handoffs={"48": int((NOW - datetime.timedelta(hours=2)).timestamp())})
        unread, _ = vboard([(49, "CLEAN", [])], fail=(49,))
        owed, _ = vboard([
            (60, "BLOCKED:REVIEW_REQUIRED", [vc(100 + 60, f"Fix review: merge {h(60)}")]),
            (63, "CLEAN:APPROVED", [vc(163, f"Fix review: merge {h(63)}")]),
            (64, "BLOCKED:APPROVED", [vc(164, f"Fix review: merge {h(64)}")]),
            (68, "BLOCKED:REVIEW_REQUIRED", [vc(168, f"Fix review: merge {h(68)}")]),
            (69, "BLOCKED:APPROVED", [vc(169, f"Fix review: merge {h(69)}")]),
        ], unsettled=(68, 69))
        otx = [l["text"] for l in owed]
        lvl = lambda n: [x for x in otx if x.startswith(("APPROVAL-OWED", "UNLEVELLED", "MERGE-READY")) and f"#{n} " in x]
        # Part E level: the tick passes one_pr's merge-stage word beside the merge state. An UNSTABLE merge-verdicted
        # head whose required red main's tip cannot class (unread) prints no MERGE-READY; null: green prints it.
        for label, concl, want in (("a required red, main unread", "failure", False), ("null: green", "success", True)):
            b81 = [pr_obj(81, h(81), ms="UNSTABLE")]
            t = tick(prs=b81, runs_at={h(81): [run_obj("tests", conclusion=concl), run_obj("closures")]},
                     gh_extra=[("commits/main", 1, "HTTP 502"), (("issues/81/comments?per_page=100",), 0,
                                                                 json.dumps([vc(181, f"Fix review: merge {h(81)}")]))])
            t.one_pr("PRS", b81[0], None, t.required("PRS"))
            t._unsettled = {}  # the level's word decides, not one_pr's unsettled skip
            t.verdict_levels("PRS", b81)
            a_, f_ = check(f"part E level: {label}", [("MERGE-READY " + ("printed" if want else "absent"), want == any(
                l["text"].startswith("MERGE-READY: #81 ") for l in t.sections.get("PRS", [])))])
            total, failed = total + a_, failed + f_
        # P328: REVIEW STALLED, git only. {pr: minutes since the dispatch ref's tip}
        (tmp / "bus-st").mkdir()
        st_ages = {70: 100, 71: 30, 72: 100, 73: 100, 74: 100, 75: 100}
        (tmp / "bus-st" / "dispatched").write_text("".join(
            f"{n} {old_h if n == 73 else h(n)} thread {('aeb68873' if n == 75 else '0' * 8) + '0' * 24}\n"
            for n in (70, 71, 72, 73, 74, 75)))
        st_specs = [(n, "BLOCKED", [vc(300 + n, f"Fix review: merge {h(n)}")] if n == 72 else [])
                    for n in (70, 71, 72, 73, 74, 75)]
        st_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([c])) for n, _, c in st_specs]
        st_board = [pr_obj(n, h(n), ms="BLOCKED") for n, _, _ in st_specs]
        # The automatic carry's record: #72's newest carry names its head, #70's an older one.
        (tmp / "bus-st" / "carried").write_text(
            f"72 {old_h} {'1' * 40} 2026-11-27T00:00:00Z\n72 {old_h} {h(72)} 2026-11-27T01:00:00Z\n"
            f"70 {old_h} {'2' * 40} 2026-11-27T01:00:00Z\n")
        t_st = tick(prs=st_board, gh_extra=st_extra, bus_state=str(tmp / "bus-st"))
        for n, m in st_ages.items():
            t_st._git.on(("ls-remote", f"dispatch/reviewer-rev-{n}"), rc=1 if n == 74 else 0,
                         out=f"{n:040x}\trefs/heads/dispatch/reviewer-rev-{n}\n")
            t_st._git.on(("log", "-1", "--format=%ct", f"{n:040x}"),
                         out=f"{int((NOW - datetime.timedelta(minutes=m)).timestamp())}\n")
        t_st._git.on(("fetch",), out="")
        t_st._git.on(("ls-remote", "refs/heads/probe/rev-75-aeb68873"), out=f"{'f36a81b9' * 5}\trefs/heads/probe/x\n")
        t_st._git.on(("ls-remote",), out="")
        t_st.verdict_levels("PRS", st_board)
        stx = [l for l in t_st.sections.get("PRS", []) if l["text"].startswith("REVIEW STALLED")]
        stall = lambda n: [l for l in stx if f"#{n} " in l["text"]]
        ctx = [l["text"] for l in t_st.sections.get("PRS", []) if l["text"].startswith("CARRIED")]
        a, f = check("automatic carry line", [
            ("a carry recorded at the current head prints CARRIED, the newest record per PR",
             ctx == [f"CARRIED: #72 {h(72)[:8]} from {old_h[:8]}"]),
            ("null control: a carry recorded at an older head prints none", not any("#70 " in x for x in ctx)),
        ])
        total, failed = total + a, failed + f
        a, f = check("verdict levels", [
            ("a merge verdict at the current head, CLEAN: MERGE-READY, flagged",
             any(l["flag"] and l["text"] == f"MERGE-READY: #40 {h(40)[:8]}" for l in lines)),
            ("null control: a merge verdict at a stale head prints no MERGE-READY",
             not any(x.startswith("MERGE-READY: #41") for x in txt)),
            ("a merge verdict at the head while DIRTY prints none",
             not any(x.startswith("MERGE-READY: #42") for x in txt)),
            ("the newest verdict wins, and UNSTABLE is merge-ready",
             f"MERGE-READY: #43 {h(43)[:8]}" in txt and not any(x.startswith("BLOCKED-UNFIXED: #43") for x in txt)),
            ("blocked at the head with no handoff ref: BLOCKED-UNFIXED, flagged",
             any(l["flag"] and l["text"] == f"BLOCKED-UNFIXED: #44 {h(44)[:8]}" for l in lines)),
            ("a verdict not from the approver App is ignored: the head owes its review",
             not any("#45" in x for x in txt if not x.startswith("REVIEW OWED"))
             and f"REVIEW OWED: #45 {h(45)[:12]}" in txt),
            ("null control: blocked at a stale head prints no BLOCKED-UNFIXED",
             not any("#46" in x for x in txt if not x.startswith("REVIEW OWED"))),
            ("a handoff tip committed after the blocked verdict: no BLOCKED-UNFIXED",
             not any(l["text"].startswith("BLOCKED-UNFIXED") for l in fixed)),
            ("a handoff tip committed before it still prints BLOCKED-UNFIXED",
             any(l["text"] == f"BLOCKED-UNFIXED: #48 {h(48)[:8]}" for l in stale_fix)),
            ("comments it cannot read are UNREADABLE, never silence",
             any(l["flag"] and "UNREADABLE: verdicts on #49" in l["text"] for l in unread)),
            ("P328: dispatched at the head, no verdict, tip 100 min old: REVIEW STALLED with the minutes, flagged",
             len(stall(70)) == 1 and stall(70)[0]["flag"] and stall(70)[0]["text"] == f"REVIEW STALLED: #70 {h(70)[:8]} 100m"),
            ("null control: a dispatch tip 30 min old prints no REVIEW STALLED", not stall(71)),
            ("carry 1: the probe ref at #75's dispatch nonce prints REVIEW RETURNED, unflagged, no REVIEW STALLED",
             not stall(75) and [(l["text"], l["flag"]) for l in t_st.sections.get("PRS", []) if "#75 " in l["text"]]
             == [(f"REVIEW RETURNED: #75 {h(75)[:8]} probe f36a81b9 100m", False)]),
            ("null control: a verdict at the head (dispatch 100 min old) prints no REVIEW STALLED", not stall(72)),
            ("null control: a dispatch at an older head prints no REVIEW STALLED", not stall(73)),
            ("an unreadable dispatch ref is UNREADABLE, never a stall or silence",
             not stall(74) and any("UNREADABLE: reviewer dispatch ref of #74" in l["text"]
                                   for l in t_st.sections.get("PRS", []))),
            ("BLOCKED + REVIEW_REQUIRED + merge at the head: APPROVAL-OWED, flagged, and nothing else",
             any(l["flag"] and l["text"] == f"APPROVAL-OWED: #60 {h(60)[:8]}" for l in owed) and len(lvl(60)) == 1),
            ("null control: APPROVED + CLEAN prints MERGE-READY only", lvl(63) == [f"MERGE-READY: #63 {h(63)[:8]}"]),
            ("the catch-all: BLOCKED under APPROVED prints UNLEVELLED with the state",
             lvl(64) == [f"UNLEVELLED: #64 {h(64)[:8]} BLOCKED/APPROVED"]),
            ("null control: a required check pending or red prints neither level",
             not (lvl(68) or lvl(69))),
        ])
        total, failed = total + a, failed + f
        # R10-FLOW-AUTOTRAIN-R2: the grammar is proof_watch.parse_verdict's. A grammar
        # swapped in the module the tick loads must move the level; a copy here would not.
        real_module = _module

        def swapped(name, *candidates):
            mod = real_module(name, *candidates)
            if name == "proof_watch_tick" and mod is not None:
                mod.VERDICT_MERGE = re.compile(mod.VERDICT_MERGE.pattern.replace(" merge ", " MERGE "))
            return mod
        globals()["_module"] = swapped
        try:
            upper, _ = vboard([(50, "CLEAN", [vc(11, f"Fix review: MERGE {h(50)}")])])
            lower, _ = vboard([(51, "CLEAN", [vc(12, f"Fix review: merge {h(51)}")])])
        finally:
            globals()["_module"] = real_module
        a, f = check("verdict grammar", [
            ("the verdict grammar is proof_watch.parse_verdict's, not a copy: a grammar swapped there is MERGE-READY",
             any(l["text"] == f"MERGE-READY: #50 {h(50)[:8]}" for l in upper)),
            ("null control: under the swapped grammar the old spelling is no merge verdict",
             not any(l["text"].startswith("MERGE-READY") for l in lower)),
        ])
        total, failed = total + a, failed + f

        # ---- OWED from the obligations ledger (R10-ORCH-LEDGER) ----
        seq = iter(range(1000))

        def owed_lines(text=None, level=None, events=None, live=None, readback=None, aging=None,
                       roster_groups=None, gh_extra=None):
            home = tmp / f"ledger{next(seq)}"
            home.mkdir()
            lg = home / "cloud-relay.log"
            if text is not None:
                lg.write_text(text)
            if level is not None:
                (home / "cloud-relay.log.level").write_text(level)
            if events is not None:
                (home / "events.tsv").write_text(events)
            rf = None
            if roster_groups is not None:
                rf = home / "roster.json"
                rf.write_text(json.dumps({"groups": roster_groups}))
            env0 = os.environ.pop("HPO_LEDGER_AGING", None)
            if aging is not None:
                os.environ["HPO_LEDGER_AGING"] = aging
            try:
                t = tick(relay_log=str(lg), roster=str(rf) if rf else None, gh_extra=gh_extra)
                t._live, t._readback = live, readback
                t.relay_owed("PRS")
            finally:
                os.environ.pop("HPO_LEDGER_AGING", None)
                if env0 is not None:
                    os.environ["HPO_LEDGER_AGING"] = env0
            return t.sections.get("PRS", []), home
        flagged = lambda ls: [l["text"] for l in ls if l["flag"]]
        o1 = f"OWED 2026-10-18T19:00:00Z 7 {'a' * 40} bus.sh confirm failed; run it by hand"
        # carry 7: probe-refused rows print in ledger.refused_order, ranked by _owed_rank (critical path first)
        prg = [{"group": "GA", "resume": {"stage": "not-started"}},
               {"group": "GB", "after": ["GA"], "resume": {"stage": "in-progress", "pr": 3330}},
               {"group": "GZ", "resume": {"stage": "in-progress", "pr": 3327}}]
        po = lambda *ns: [x.split()[4].split("-")[1] for x in flagged(owed_lines(level="".join(
            f"OWED 2026-11-10T00:00:00Z probe-refused refs/heads/probe/rev-{n}-0123abcd {'a' * 40} retries-spent x\n"
            for n in ns), roster_groups=prg)[0]) if " probe-refused " in x]
        a, f = check("OWED probe-refused order (carry 7)", [
            ("the critical-path PR's refusal prints first within its class, whatever the level's order",
             po(3327, 3330) == ["3330", "3327"]),
            ("null control: one refusal prints as it was", po(3327) == ["3327"])])
        total, failed = total + a, failed + f
        o2 = "OWED 2026-10-18T19:05:00Z 8 - push-verdict printed no 40-hex review commit"
        p1 = f"POSTED 2026-10-18T19:10:00Z 7 {'a' * 40}"
        o3 = f"OWED 2026-10-18T19:20:00Z 7 {'b' * 40} confirm failed"
        lvl = [f"OWED 2026-10-21T07:35:0{i}Z handoff-no-pr refs/heads/handoff/t{i} {'c' * 40}" for i in range(2)]
        old = [f"OWED 2026-10-21T0{p}:00:00Z handoff-no-pr refs/heads/handoff/t{i} {'c' * 40}"
               for p in range(3) for i in range(2)]
        levels, _ = owed_lines("\n".join(old + [o2]) + "\n", "\n".join(lvl) + "\n")
        healed, hh = owed_lines("\n".join([o1, p1]) + "\n")
        again, _ = owed_lines("\n".join([o1, p1, o3]) + "\n")
        twice, _ = owed_lines("\n".join([o1, o3]) + "\n")
        none, _ = owed_lines()
        refused, _ = owed_lines(None, f"OWED 2026-10-21T07:00:00Z frobnicate refs/heads/x {'c' * 40}\n")
        H9, H8 = "d" * 40, "e" * 40
        ev = "".join(f"open\t2026-10-23T09:00:00Z\t{k}\t{n}\t{sha}\t{tx}\n" for k, n, sha, tx in [
            ("reviewer-fire", "9", H9, "nonce=n"), ("verdict-unposted", "8", H8, f"Fix review: merge {H8}"),
            ("train-stop", "5", H9, "step 6")])
        posted8 = f"POSTED 2026-10-23T09:05:00Z 8 {'f' * 40}\n"
        ev_open, _ = owed_lines(posted8, events=ev)
        ev_read, _ = owed_lines(posted8, events=ev, live={"9": H9, "8": H8, "5": H9},
                                readback={"9": [f"Fix review: blocked {H9} harness: x"],
                                          "8": [f"Fix review: merge {H8}"]})
        ev_moved, _ = owed_lines(None, events=ev, live={"9": "1" * 40, "8": H8, "5": H9}, readback={"8": []})
        (tmp / "unread").mkdir()
        (tmp / "unread" / "events.tsv").mkdir()
        t_un = tick(relay_log=str(tmp / "unread" / "cloud-relay.log"))
        t_un.relay_owed("PRS")
        unread_ev = t_un.sections.get("PRS", [])
        ct30 = int((NOW - datetime.timedelta(hours=30)).timestamp())
        ct2 = int((NOW - datetime.timedelta(hours=2)).timestamp())
        agl = (f"OWED 2026-10-12T17:00:00Z handoff-no-pr refs/heads/handoff/r10-old {'c' * 40} ct={ct30}\n"
               f"OWED 2026-10-12T17:00:00Z handoff-no-pr refs/heads/handoff-body/r10-old {'c' * 40} ct={ct30}\n"
               f"OWED 2026-10-12T17:00:00Z handoff-no-pr refs/heads/handoff/r10-new {'c' * 40} ct={ct2}\n")
        grp = [{"group": "R10-OLD", "resume": {"stage": "in-progress"}}]
        aged, _ = owed_lines(None, agl, roster_groups=grp)
        ct10 = int((NOW - datetime.timedelta(hours=10)).timestamp())
        opened = json.dumps([{"headRefName": "fix/other", "createdAt": datetime.datetime.fromtimestamp(
            ct10, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, {"headRefName": "dependabot/x", "createdAt": "2099-01-01T00:00:00Z"}])
        agl4 = agl.replace(f"ct={ct2}", f"ct={ct2 - 3 * 3600}")  # r10-new: committed 5 h ago, after the opening
        arrivals, _ = owed_lines(None, agl4, roster_groups=grp,
                                 gh_extra=[(("pr", "list", "--state", "all"), 0, opened)])
        no_listing, _ = owed_lines(None, agl4, roster_groups=grp, gh_extra=[(("pr", "list", "--state", "all"), 1, "boom")])
        aged_off, _ = owed_lines(None, agl, aging="off", roster_groups=grp)
        aged_bad, _ = owed_lines(None, agl, aging="4", roster_groups=grp)
        a, f = check("relay OWED", [
            ("each level-file line prints once, flagged; an older writer's log copies print none",
             flagged(levels) == [f"OWED: {x}" for x in lvl] + [f"OWED: {o2}"]),
            ("a level line of no ledger kind is REFUSED, never printed as owed",
             any(x.startswith("REFUSED: a level line of no ledger kind") for x in flagged(refused))
             and not any(x.startswith("OWED:") for x in flagged(refused))),
            ("the migration keeps b38c6431a's rule: an OWED followed by its PR's POSTED prints nothing",
             not any(l["text"].startswith("OWED:") for l in healed)),
            ("and the tick, a reader, writes no store", not (hh / "events.tsv").exists()),
            ("an OWED after that POSTED prints again, alone",
             [x for x in flagged(again) if x.startswith("OWED:")] == [f"OWED: {o3}"]),
            ("two OWED for one PR with no POSTED are one obligation, keyed on kind and PR: the latest",
             flagged(twice) == [f"OWED: {o3}"]),
            ("null control: with nothing read, every ledger event prints, the POSTED claim closing none",
             len([x for x in flagged(ev_open) if x.startswith("OWED:")]) == 3),
            ("a read-back closes verdict-unposted and reviewer-fire; train-stop stays (K17 4b)",
             [x.split()[3] for x in flagged(ev_read)] == ["train-stop"]
             and any("closed this pass read-back=2" in l["text"] for l in ev_read)),
            ("a relayed POSTED with no read-back leaves the verdict owed; a moved head supersedes",
             sorted(x.split()[3] for x in flagged(ev_moved)) == ["train-stop", "verdict-unposted"]
             and any("superseded=1" in l["text"] for l in ev_moved)),
            ("an unreadable store is UNREADABLE, never a clean board",
             any("UNREADABLE: obligations ledger" in x for x in flagged(unread_ev))),
            ("no store and no log yet is no OWED and no flag",
             not any(l["flag"] for l in none) and any("obligations ledger: none yet" in l["text"] for l in none)),
            ("aging keys on arrivals after the newest fix/ or handoff/ opening: the 30 h backlog tip is silent, "
             "the 5 h arrival escalates (carry 2)",
             [x.split()[2] for x in flagged(arrivals) if x.startswith("DISPATCH")] == ["refs/heads/handoff/r10-new"]),
            ("null control: an unreadable opening listing is UNREADABLE and keys on age alone, flagging the backlog",
             any("UNREADABLE: newest pull-request opening" in x for x in flagged(no_listing))
             and any("handoff/r10-old" in x for x in flagged(no_listing) if x.startswith("DISPATCH"))),
            ("a stranded handoff past 4 h is a DISPATCH line naming its group and opener, oldest first",
             [x.split(" (")[0] for x in flagged(aged) if x.startswith("DISPATCH")]
             == [f"DISPATCH: R10-OLD refs/heads/handoff/r10-old {'c' * 12} opener"]),
            ("past 12 h it raises an owner flag", any(x.startswith("OWNER FLAG: R10-OLD ") for x in flagged(aged))),
            ("null control: a 2 h tip escalates nothing", not any("r10-new" in x for x in flagged(aged)
                                                                  if not x.startswith("OWED:"))),
            ("the switch off escalates nothing, the level still prints",
             not any(x.startswith(("DISPATCH", "OWNER")) for x in flagged(aged_off)) and len(flagged(aged_off)) == 3),
            ("a malformed switch is UNREADABLE, never a silent default",
             any("UNREADABLE: handoff aging" in x for x in flagged(aged_bad))),
        ])
        total, failed = total + a, failed + f

        gap_text = f"OWED 2026-10-21T07:35:00Z handoff-no-pr refs/heads/handoff/t0 {'c' * 40}\n"
        gap_no_level, _ = owed_lines(gap_text)
        gap_no_lines, _ = owed_lines(o1 + "\n")
        gap_with_level, _ = owed_lines(gap_text, gap_text)
        a, f = check("relay GAP", [
            ("a relay log holding a handoff-no-pr OWED line and no .level file prints GAP, flagged, with the count",
             any(l["text"].startswith("GAP: ") and "holds 1 handoff-no-pr OWED line(s)" in l["text"] and l["flag"]
                 for l in gap_no_level)),
            ("null control: no .level file and no handoff-no-pr line prints no GAP",
             not any(l["text"].startswith("GAP:") for l in gap_no_lines)),
            ("null control: the same log with its .level file published prints no GAP",
             not any(l["text"].startswith("GAP:") for l in gap_with_level)),
        ])
        total, failed = total + a, failed + f

        # ---- REVIEW OWED (fold s4) ----
        (tmp / "bus-ro").mkdir()
        (tmp / "bus-ro" / "dispatched").write_text(f"{61} {h(61)} thread {'0' * 32}\n")
        ro_board = [pr_obj(n, h(n)) for n in (60, 61, 62)] + [dict(pr_obj(63, h(63)), isDraft=True)]
        ro_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([cs])) for n, cs in
                    [(60, [vc(20, f"Fix review: merge {h(60)}")]), (61, []), (62, []), (63, [])]]
        t_ro = tick(prs=ro_board, gh_extra=ro_extra, bus_state=str(tmp / "bus-ro"))
        t_ro._git.on(("ls-remote",), out="")
        t_ro.verdict_levels("PRS", ro_board)
        ro = [x for x in flagged(t_ro.sections.get("PRS", [])) if x.startswith("REVIEW OWED")]
        # The carry filter: #64's newest verdict is a merge at an older head, which carries to its
        # head (a clean main merge) under the stub; #65's does not (a branch-own commit).
        cr_board = [pr_obj(n, h(n)) for n in (64, 65)]
        cr_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([[vc(21, f"Fix review: merge {h(70)}")]]))
                    for n in (64, 65)]
        t_cr = tick(prs=cr_board, gh_extra=cr_extra, bus_state=str(tmp / "bus-ro"))
        t_cr._git.on(("ls-remote",), out="")
        asked = []
        t_cr._carries = lambda v, hd: asked.append((v, hd)) or hd == h(64)
        t_cr.verdict_levels("PRS", cr_board)
        cr = [x for x in flagged(t_cr.sections.get("PRS", [])) if x.startswith("REVIEW OWED")]
        # Carry 2: REVIEW OWED and the verdict level both ask the predicate; one run per (verdict, head).
        t_mm = tick(prs=cr_board, gh_extra=cr_extra, bus_state=str(tmp / "bus-ro"))
        t_mm._git.on(("ls-remote",), out="")
        t_mm._git.on(("fetch",), rc=1, out="")
        runs, mm_git = [], t_mm.git
        t_mm.git = lambda argv, *a, **k: (runs.append(tuple(argv[-2:])) if argv[:4] == ["fetch", "-q", "origin", "main"]
                                          else None) or mm_git(argv, *a, **k)
        t_mm.verdict_levels("PRS", cr_board)
        # Carry 1 (P322): the record branch is never owed a review; a fix/ PR in the same state is.
        rec_board = [dict(pr_obj(66, h(66)), headRefName="record/autofix"), pr_obj(67, h(67))]
        rec_extra = [((f"issues/{n}/comments?per_page=100",), 0, json.dumps([[]])) for n in (66, 67)]
        t_rec = tick(prs=rec_board, gh_extra=rec_extra, bus_state=str(tmp / "bus-ro"))
        t_rec._git.on(("ls-remote",), out="")
        t_rec.verdict_levels("PRS", rec_board)
        rec = [x for x in flagged(t_rec.sections.get("PRS", [])) if x.startswith("REVIEW OWED")]
        (tmp / "bus-dir").mkdir()
        (tmp / "bus-dir" / "dispatched").mkdir()
        t_rb = tick(prs=ro_board, gh_extra=ro_extra, bus_state=str(tmp / "bus-dir"))
        t_rb.verdict_levels("PRS", ro_board)
        rb = flagged(t_rb.sections.get("PRS", []))
        a, f = check("REVIEW OWED", [
            ("of reviewed, dispatched and neither (a draft aside), exactly one line: the one with neither",
             ro == [f"REVIEW OWED: #62 {h(62)[:12]}"]),
            ("a head the newest merge verdict carries to owes no review; one it does not carry to does",
             cr == [f"REVIEW OWED: #65 {h(65)[:12]}"] and sorted(set(asked)) == [(h(70), h(64)), (h(70), h(65))]),
            ("the carried verdict levels: #64's head prints MERGE-READY carried from the verdict, #65's none",
             [x for x in flagged(t_cr.sections.get("PRS", [])) if x.startswith("MERGE-READY")]
             == [f"MERGE-READY: #64 {h(64)[:8]} carried from {h(70)[:8]}"]),
            ("the predicate runs once per (verdict, head) though REVIEW OWED and the level both ask; "
             "a second head is a second run (null control)", sorted(runs) == [(h(70), h(64)), (h(70), h(65))]),
            ("P322: a record/autofix PR at an unverdicted head prints no REVIEW OWED; the fix/ PR beside it does",
             rec == [f"REVIEW OWED: #67 {h(67)[:12]}"]),
            ("an unreadable dispatch record is UNREADABLE and owes nothing it cannot know",
             any("UNREADABLE: bus dispatch record" in x for x in rb)
             and not any(x.startswith("REVIEW OWED") for x in rb)),
        ])
        total, failed = total + a, failed + f

        # ---- CARRY and RECORD-OWED through the tick's own call (R10-CARRY-RESIDUE): a real
        # checkout whose origin/main the tick's git_recarry reads. #80's head is its merge verdict's
        # head plus one clean main merge; #81 is an approved record PR open 40 minutes.
        tgc = _module("throwaway_git_carry", "tests/throwaway_git.py")
        with tempfile.TemporaryDirectory() as d:
            env = tgc.throwaway_git_init(d, "-q", "-b", "main")

            def cgit(*argv):
                return subprocess.run(["git", *argv], cwd=d, env=env, capture_output=True, text=True).stdout.strip()

            def cput(name: str, msg: str) -> str:
                (Path(d) / name).write_text(msg + "\n")
                cgit("add", "-A")
                cgit("commit", "-qm", msg)
                return cgit("rev-parse", "HEAD")

            cput("base.txt", "base")
            cgit("checkout", "-qb", "fix")
            cvh = cput("fix.txt", "the reviewed fix")
            cgit("checkout", "-q", "main")
            cput("main.txt", "main moves on")
            cgit("checkout", "-q", "fix")
            cgit("merge", "-q", "--no-edit", "main")
            cmh = cgit("rev-parse", "HEAD")
            cgit("update-ref", "refs/remotes/origin/main", "main")
            ca_board = [pr_obj(80, cmh), dict(pr_obj(81, h(81), branch="record/autofix", rd="APPROVED"),
                                               createdAt=iso(NOW - datetime.timedelta(minutes=40)))]

            def ca_run(verdict: str) -> list:
                extra = [(("issues/80/comments?per_page=100",), 0, json.dumps([[vc(22, verdict)]])),
                         (("issues/81/comments?per_page=100",), 0, json.dumps([[]]))]
                t_ca = tick(prs=ca_board, gh_extra=extra, bus_state=str(tmp / "bus-ro"), checkout=d)
                t_ca._git.on(("ls-remote",), out="")
                t_ca._carries = lambda v, hd: False  # the train's predicate stays out: this row is git_recarry's
                t_ca.verdict_levels("PRS", ca_board)
                return t_ca.sections.get("PRS", [])

            ca, cb = ca_run(f"Fix review: merge {cvh}"), ca_run(f"Fix review: blocked {cvh} mutation-vacuous: x")
        a, f = check("CARRY and RECORD-OWED", [
            ("a verdicted head plus one main merge prints CARRY, unflagged, and no REVIEW OWED",
             {"flag": False, "text": f"CARRY: #80 {cmh[:12]}"} in ca
             and not any(x["text"].startswith("REVIEW OWED: #80") for x in ca)),
            ("null control: the same head after a blocked verdict is REVIEW OWED, flagged, and no CARRY",
             {"flag": True, "text": f"REVIEW OWED: #80 {cmh[:12]}"} in cb
             and not any(x["text"].startswith("CARRY") for x in cb)),
            ("an approved record PR open 40 minutes prints RECORD-OWED, flagged",
             {"flag": True, "text": f"RECORD-OWED: #81 {h(81)[:12]} 40m"} in ca),
        ])
        total, failed = total + a, failed + f

        # ---- DESIGN-BUILD (the RCA's section 5.5) ----
        A40, B40 = "a" * 40, "b" * 40
        rlm = _module("roster_lib_db", "tools/audit/seat/roster_lib.py")
        droster = {"groups": [{"group": "R10-G1", "resume": {"stage": "not-started"}},
                              {"group": "R10-G2", "resume": {"stage": "in-progress"}}]}

        def dboard(verdict_text, ls_rc=0):
            t = tick()
            t._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), ls_rc,
                                f"{A40}\trefs/heads/design/R10-G1\n{B40}\trefs/heads/design-verdict/r10-g1\n"
                                f"{A40}\trefs/heads/design/r10-g2\n{B40}\trefs/heads/design-verdict/r10-g2\n"))
            t._git.h.insert(0, ((f"{B40}:verdict.md",), 0, verdict_text))
            t._git.h.insert(0, (("log", "-1", "--format=%ct"), 0, str(int(NOW.timestamp()))))
            t.design_builds("PLAN", rlm, droster)
            return flagged(t.sections.get("PLAN", []))
        db = dboard(f"Design review: approve {A40}\n- point\n")
        (tmp / "droster.json").write_text(json.dumps(droster))
        t_pl = tick(roster=str(tmp / "droster.json"))
        t_pl._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), 0,
                               f"{A40}\trefs/heads/design/R10-G1\n{B40}\trefs/heads/design-verdict/r10-g1\n"))
        t_pl._git.h.insert(0, ((f"{B40}:verdict.md",), 0, f"Design review: approve {A40}\n"))
        t_pl._git.h.insert(0, (("log", "-1", "--format=%ct"), 0, str(int(NOW.timestamp()))))
        t_pl.plan()
        db_plan = flagged(t_pl.sections.get("PLAN", []))
        db_rev = dboard(f"Design review: revise {A40} class-open\n")
        db_un = dboard("", ls_rc=1)
        a, f = check("DESIGN-BUILD", [
            ("an approved design whose group is not dispatched owes a build; the dispatched one does not",
             [x.split()[1] for x in db] == ["R10-G1"]),
            ("null control: a revise verdict owes no build", db_rev == []),
            ("PLAN prints it every pass", any(x.startswith("DESIGN-BUILD: R10-G1 ") for x in db_plan)),
            ("an unreadable ref listing is UNREADABLE", any("UNREADABLE: approved designs" in x for x in db_un)),
        ])
        total, failed = total + a, failed + f

        # ---- DESIGN OWED (decision 0014) ----
        oroster = {"groups": [
            {"group": "R10-P", "size": "S", "resume": {"stage": "in-progress"}},
            {"group": "R10-Q", "size": "S", "resume": {"stage": "not-started"}},
            {"group": "R10-L1", "size": "L", "after": ["R10-P"], "resume": {"stage": "not-started"}},
            {"group": "R10-L2", "size": "XL", "after": ["R10-Q"], "resume": {"stage": "not-started"}},
            {"group": "R10-L3", "size": "L", "after": ["R10-P"], "resume": {"stage": "not-started"}},
            {"group": "R10-S1", "size": "S", "after": ["R10-P"], "resume": {"stage": "not-started"}},
            {"group": "R10-L4", "size": "L", "after": ["R10-P"], "resume": {"stage": "in-progress"}}]}

        def oboard(ls_rc=0, ls_out=f"{A40}\trefs/heads/design/R10-L3\n"):
            t = tick()
            t._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), ls_rc, ls_out))
            t.designs_owed("PLAN", rlm, oroster)
            return flagged(t.sections.get("PLAN", []))
        ow, ow_un = oboard(), oboard(ls_rc=1)
        a, f = check("DESIGN OWED", [
            ("an L group whose last predecessor dispatched and that has no design ref is owed one",
             len(ow) == 1 and " R10-L1 " in ow[0]),
            ("null controls: a predecessor not dispatched, a design ref, an S group and a dispatched group owe nothing",
             not any(g in x for x in ow for g in ("R10-L2", "R10-L3", "R10-S1", "R10-L4"))),
            ("an unreadable ref listing is UNREADABLE and owes nothing it cannot know",
             any("UNREADABLE: designs owed" in x for x in ow_un) and not any(x.startswith("DESIGN OWED") for x in ow_un)),
        ])
        total, failed = total + a, failed + f

        # ---- DESIGN-REVIEW OWED: a design tip no verdict names, no reviewer dispatched since ----
        C40, D40, OLD40 = "c" * 40, "d" * 40, "1" * 40
        hr = int(NOW.timestamp()) - 3 * 3600
        rroster = {"groups": [{"group": "R10-G1", "resume": {"stage": "not-started"}},
                              {"group": "R10-G9", "resume": {"stage": "done"}}]}

        def rboard(verdict_text, reviewer_at=hr - 3600, stage="not-started", gid="R10-G1", disp=None):
            hd = tmp / f"rb{len(list(tmp.glob('rb*')))}"
            hd.mkdir()
            for r, v in (disp or {}).items():  # through ledger.dispose, so a ref of no ledger arm is refused here too
                _module("ledger_tick", "tools/audit/seat/ledger.py").dispose(hd, r, v[0])
            t = tick(relay_log=str(hd / "relay.log"))
            ls = f"{A40}\trefs/heads/design/{gid}\n"
            if verdict_text is not None:
                ls += f"{B40}\trefs/heads/design-verdict/{gid.lower()}\n"
            if reviewer_at is not None:
                ls += f"{D40}\trefs/heads/dispatch/design-reviewer-{gid.lower()}\n"
            t._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), 0, ls))
            t._git.h.insert(0, ((f"{B40}:verdict.md",), 0, verdict_text or ""))
            t._git.h.insert(0, (("log", "-1", "--format=%ct", A40), 0, str(hr)))
            t._git.h.insert(0, (("log", "-1", "--format=%ct", D40), 0, str(reviewer_at or 0)))
            tr = {"groups": [dict(rroster["groups"][0], group=gid, resume={"stage": stage})]}
            t.design_builds("PLAN", rlm, tr)
            return flagged(t.sections.get("PLAN", []))
        ou = _module("owed_unactioned_tick", "tools/audit/seat/owed_unactioned.py")
        _rv = rboard
        rboard = lambda *a, **k: [x for x in _rv(*a, **k) if x.startswith("DESIGN-REVIEW OWED:")]
        r_rev, r_none = rboard(f"Design review: revise {OLD40} class-open\n"), rboard(None, reviewer_at=None)
        r_ok, r_new = rboard(f"Design review: approve {A40}\n"), rboard(f"Design review: revise {OLD40}\n", reviewer_at=hr + 60)
        r_done, r_disp = rboard(f"Design review: revise {OLD40}\n", stage="done"), \
            rboard(f"Design review: revise {OLD40}\n", disp={"refs/heads/design/r10-g1": (A40, "t", "h")})
        r_dr = rboard(f"Design review: revise {OLD40}\n", stage="design-review")
        def unread(**extra):  # raw PLAN lines of a board whose design-ref fetch or a commit-time read fails
            hd = tmp / f"rbu{len(list(tmp.glob('rbu*')))}"
            hd.mkdir()
            t = tick(relay_log=str(hd / "relay.log"))
            t._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), 0, f"{A40}\trefs/heads/design/R10-G1\n"))
            t._git.h.insert(0, (("log", "-1", "--format=%ct", A40), 0, str(hr)))
            for m, rc2 in extra.items():
                t._git.h.insert(0, (tuple(m.split("|")), rc2, "fatal: unreadable"))
            t.design_builds("PLAN", rlm, {"groups": [{"group": "R10-G1", "resume": {"stage": "not-started"}}]})
            return flagged(t.sections.get("PLAN", []))
        r_ok0 = unread()
        r_fetch = unread(**{"fetch|-q|origin|refs/heads/design/R10-G1": 1})
        r_time = unread(**{f"log|-1|--format=%ct|{A40}": 1})
        cproster = {"groups": [{"group": "R10-G1", "resume": {"stage": "not-started"}},
                               {"group": "R10-G2", "after": ["R10-G1"], "resume": {"stage": "not-started"}},
                               {"group": "R10-G3", "resume": {"stage": "not-started"}}]}
        cpt = tick(relay_log=str(tmp / "cprb.log"))
        cpt._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), 0,
                              f"{A40}\trefs/heads/design/R10-G2\n{C40}\trefs/heads/design/R10-G3\n"))
        for sha_ in (A40, C40):
            cpt._git.h.insert(0, (("log", "-1", "--format=%ct", sha_), 0, str(hr)))
        cpt.design_builds("PLAN", rlm, cproster)
        cp_lines = [x for x in flagged(cpt.sections.get("PLAN", [])) if x.startswith("DESIGN-REVIEW OWED:")]
        a, f = check("DESIGN-REVIEW OWED", [
            ("a critical-path group's line carries the CP mark, as DESIGN OWED does",
             any(x.startswith("DESIGN-REVIEW OWED: CP R10-G2 design/r10-g2 ") for x in cp_lines)),
            ("null control: a group off the critical path prints no CP mark",
             any(x.startswith("DESIGN-REVIEW OWED: R10-G3 design/r10-g3 ") for x in cp_lines) and len(cp_lines) == 2),
            ("null control: with both reads answering the tip is owed and nothing is UNREADABLE",
             any(x.startswith("DESIGN-REVIEW OWED:") for x in r_ok0) and not any("UNREADABLE" in x for x in r_ok0)),
            ("a failed fetch of the design refs is UNREADABLE and owes no line",
             any(x.startswith("UNREADABLE: design reviews owed") and "fetch the design refs" in x for x in r_fetch)
             and not any(x.startswith("DESIGN-REVIEW OWED:") for x in r_fetch)),
            ("a failed commit-time read is UNREADABLE naming the sha, and owes no line",
             any(x.startswith("UNREADABLE: design reviews owed") and f"no commit time for {A40[:12]}" in x for x in r_time)
             and not any(x.startswith("DESIGN-REVIEW OWED:") for x in r_time)),
            ("a revise verdict naming an older sha, a newer tip and an older reviewer dispatch give exactly one line",
             len(r_rev) == 1 and f" R10-G1 design/r10-g1 {A40[:12]} " in r_rev[0]
             and f"verdict revise {OLD40[:12]}" in r_rev[0] and "(3.0h)" in r_rev[0]),
            ("no verdict and no reviewer ref is owed too, and reads `verdict none`",
             len(r_none) == 1 and "verdict none -" in r_none[0]),
            ("null controls: a verdict at the tip, a reviewer dispatched after the tip and a done group print nothing",
             r_ok == [] and r_new == [] and r_done == []),
            ("null control: a disposition at the tip's sha silences it", r_disp == []),
            ("the stage `design-review` is owed too", len(r_dr) == 1),
            ("the emitted line keys in owed_unactioned on design/<g> and the tip",
             ou.key_of("-> " + r_rev[0]) == ("design/r10-g1", [A40[:12]]) and bool(ou.FAMILY.match("-> " + r_rev[0]))),
        ])
        total, failed = total + a, failed + f

        # ---- UNDISPATCHED: a group whose gate is open and that no seat touched; PLAN's UNBLOCKED defers to it ----
        # (the gates, ref ages and seat families are owed_watch's cases: undispatched, seats_of)
        ud_at = NOW - datetime.timedelta(hours=8)
        udf = tmp / "undispatched-roster.json"
        udf.write_text(json.dumps({"groups": [
            {"group": "R10-DONE", "resume": {"stage": "done", "commit": "e" * 40}},
            {"group": "R10-OI", "after": ["R10-DONE"], "carry": ["part 2 builds the intake"],
             "resume": {"stage": "carries-open", "commit": "e" * 40}},
            {"group": "R10-LATE", "carry": ["start after #3262, the second part"],
             "resume": {"stage": "not-started"}},
            {"group": "R10-N", "after": ["R10-DONE"], "resume": {"stage": "not-started"}},
            {"group": "R10-Q", "resume": {"stage": "not-started"}}]}))

        def uboard(refs="", ls_rc=0):  # PLAN over that roster; every seat ref is an hour old
            t = tick(roster=str(udf))
            t._git.h.insert(0, (("ls-remote", "refs/heads/dispatch/fixer-*"), ls_rc, refs))
            t._git.h.insert(0, (("log", "-1", "--format=%cI", "e" * 40), 0, iso(ud_at) + "\n"))
            t._git.h.insert(0, (("log", "-1", "--format=%cI", "origin/"), 0, iso(NOW - datetime.timedelta(hours=1)) + "\n"))
            t._gh.h.insert(0, (("pulls/3262", ".merged_at"), 0, iso(ud_at) + "\n"))
            t.plan()
            listings = sum(c[:1] == ["ls-remote"] and "refs/heads/dispatch/fixer-*" in c for c in t._git.calls)
            return [x for x in flagged(t.sections.get("PLAN", [])) if x.startswith(("UNDISPATCHED", "UNREADABLE"))
                    or ": UNBLOCKED" in x], listings
        u_none, u_ls = uboard()
        u_live, _ = uboard(f"{A40}\trefs/heads/dispatch/fixer-r10-oi\n{A40}\trefs/heads/handoff/r10-n\n")
        u_un, _ = uboard(ls_rc=1)
        a, f = check("UNDISPATCHED", [
            ("a carries-open group whose gate is open and that has no seat ref prints the line with its age",
             any(x.startswith("UNDISPATCHED: CP R10-OI 8.0h") for x in u_none)),
            ("null control: a group off the critical path prints no CP mark; a `start after #N` carry whose #N merged prints",
             any(x.startswith("UNDISPATCHED: R10-LATE 8.0h") for x in u_none)),
            ("a not-started group whose after group merged, with no seat, prints UNDISPATCHED and no UNBLOCKED (carry 5)",
             any(" R10-N 8.0h" in x for x in u_none) and not any("R10-N: UNBLOCKED" in x for x in u_none)),
            ("null control: a not-started group with no gate still prints UNBLOCKED", any("R10-Q: UNBLOCKED" in x for x in u_none)),
            ("a seat ref newer than the gate opening prints neither line for its group",
             not any("R10-OI" in x or "R10-N" in x for x in u_live) and any("R10-LATE" in x for x in u_live)),
            ("one seat listing for the pass, though PLAN and UNDISPATCHED both ask", u_ls == 1),
            ("an unreadable ref listing is UNREADABLE", any("UNREADABLE: undispatched groups" in x for x in u_un)
             and not any(x.startswith("UNDISPATCHED") for x in u_un)),
            ("the emitted line keys in owed_unactioned on its group",
             ou.key_of("-> " + u_none[0])[0] in ("R10-OI", "R10-LATE", "R10-N") and bool(ou.FAMILY.match("-> " + u_none[0]))),
        ])
        total, failed = total + a, failed + f

        # ---- OUTSIDE-CHAIN-IDLE: an outside group's blocking path ends in no live seat ----
        ocr = {"groups": [
            {"group": "R10-OUT", "source": "outside", "issues": [3401], "after": ["R10-MID", "R10-FIN"], "resume": {"stage": "not-started"}},
            {"group": "R10-MID", "after": ["R10-LEAF"], "resume": {"stage": "not-started"}},
            {"group": "R10-LEAF", "resume": {"stage": "in-progress"}},
            {"group": "R10-FIN", "resume": {"stage": "done"}},
            {"group": "R10-PLAIN", "after": ["R10-LEAF"], "resume": {"stage": "not-started"}}]}

        def cboard(refs, leaf_age_h=None, ls_rc=0, roster=ocr):
            t = tick()
            t._git.h.insert(0, (("ls-remote", "refs/heads/dispatch/fixer-*"), ls_rc, refs))
            if leaf_age_h is not None:
                t._git.h.insert(0, (("log", "-1", "--format=%cI", "origin/handoff/r10-leaf"), 0,
                                    iso(NOW - datetime.timedelta(hours=leaf_age_h)) + "\n"))
            t.outside_chain_idle("PLAN", rlm, roster)
            return flagged(t.sections.get("PLAN", []))
        leaf_ref = f"{A40}\trefs/heads/handoff/r10-leaf\n"
        c_old, c_live, c_none, c_un = cboard(leaf_ref, 8.4), cboard(leaf_ref, 0.5), cboard(""), cboard("", ls_rc=1)
        a, f = check("OUTSIDE-CHAIN-IDLE", [
            ("an outside group blocked through MID by a LEAF whose seat ref is 8.4 h old prints the whole path and the idle hours",
             c_old == ["OUTSIDE-CHAIN-IDLE R10-OUT (#3401): R10-OUT <- R10-MID <- R10-LEAF idle 8.4h"]),
            ("a leaf with no seat ref at all says so, not a number",
             c_none == ["OUTSIDE-CHAIN-IDLE R10-OUT (#3401): R10-OUT <- R10-MID <- R10-LEAF idle with no seat ref"]),
            ("null control: a path ending in a seat ref inside the window prints nothing", c_live == []),
            ("null control: a plain (non-outside) group's chain onto the same idle leaf prints nothing",
             not any("R10-PLAIN" in x for x in c_old + c_none)),
            ("an unreadable ref listing is UNREADABLE and owes nothing it cannot know",
             any("UNREADABLE: outside chains" in x for x in c_un) and not any(x.startswith("OUTSIDE") for x in c_un)),
        ])
        total, failed = total + a, failed + f

        # ---- class barrier (R10-RCA-TICK-BLIND section 2): a repair-discharges-line arm per owed-family kind ----
        # The census reads owed_unactioned's FAMILY, the one list of lines an operator is told to repair:
        # a kind is ARMED (an arm below runs its named repair in the fakes and the line goes, and one
        # where the repair cannot run changes the line to say so) or is DEBT, owed an arm; a kind in
        # neither, or in both, or one the family no longer holds, is a failure of the census itself.
        fam = set(re.match(r"\^-> \((.*)\)$", ou.FAMILY.pattern).group(1).split("|"))
        owed_ok = tick(bus_refs=[BUS_CLEAR], state_dir=str(tmp / "state-op"))
        owed_ok.orphans("REPLAN")
        armed = {
            "OWED": [("the opener's repair (the ref carried) removes the OWED handoff line",
                      not any(x["text"].startswith("OWED handoff:") for x in owed_ok.findings)),
                     ("the repair that cannot run (3 failures) changes the line to say STUCK", ow_op[0].endswith("STUCK after 3")),
                     ("the repair skipped by ruling changes it to `held by ruling`", "held by ruling" in ow_op[2]),
                     ("the repair's missing precondition prints OPENER ABSENT",
                      any(x["text"].startswith("OPENER ABSENT") for x in t_ab.findings))],
            "DESIGN-REVIEW OWED:": [("dispatching the reviewer after the tip removes the line", r_new == []),
                                    ("a verdict at the tip removes it", r_ok == []),
                                    ("a precondition gone (the group done) removes it", r_done == [])],
            "UNDISPATCHED:": [("a dispatch ref after the gate opened removes the line for its group",
                               not any("R10-OI" in x for x in u_live))],
            "DESIGN-BUILD:": [("a dispatched build removes the line", [x.split()[1] for x in db] == ["R10-G1"])],
        }
        armed.update(_module("ledger_census", "tools/audit/seat/ledger.py").discharge_arms())
        debt: set = set()
        a, f = check("repair-discharges-line census", [
            ("every owed-family kind is armed or debt, none both, none stale", set(armed) | debt == fam and not set(armed) & debt),
            ("every armed kind has at least one arm and each arm holds", all(arms and all(ok for _, ok in arms) for arms in armed.values())),
        ] + [(f"{k}: {label}", ok) for k, arms in sorted(armed.items()) for label, ok in arms])
        total, failed = total + a, failed + f

        # ---- DESIGN OWED carries the dispatch age and a CP mark ----
        aroster = {"groups": [
            {"group": "R10-P", "size": "S", "resume": {"stage": "in-progress", "branch": "handoff/r10-p"}},
            {"group": "R10-L1", "size": "L", "after": ["R10-P"], "resume": {"stage": "not-started"}},
            {"group": "R10-X", "size": "S", "after": ["R10-L1"], "resume": {"stage": "not-started"}},
            {"group": "R10-Z", "size": "S", "resume": {"stage": "in-progress", "branch": "handoff/r10-z"}},
            {"group": "R10-L5", "size": "L", "after": ["R10-Z"], "resume": {"stage": "not-started"}}]}

        def aboard(ls_out="", dispatched=True):
            t = tick()
            t._git.h.insert(0, (("ls-remote", "refs/heads/design/*"), 0, ls_out))
            if dispatched:
                t._git.h.insert(0, (("log", "origin/dispatch/fixer-r10-p"), 0,
                                    iso(NOW - datetime.timedelta(hours=7)) + "\n"))
            t.designs_owed("PLAN", rlm, aroster)
            return flagged(t.sections.get("PLAN", []))
        ag, ag_ref, ag_unk = aboard(), aboard(f"{A40}\trefs/heads/design/R10-L1\n{A40}\trefs/heads/design/R10-L5\n"), aboard(dispatched=False)
        l1 = [x for x in ag if "R10-L1 " in x]
        l5 = [x for x in ag if "R10-L5 " in x]
        a, f = check("DESIGN OWED age and CP", [
            ("a group with no design ref prints the age since its predecessor dispatched",
             len(l1) == 1 and "dispatched 7h ago" in l1[0]),
            ("a critical-path group carries the CP mark", len(l1) == 1 and "DESIGN OWED: CP R10-L1" in l1[0]),
            ("null control: a non-critical group prints no CP mark", len(l5) == 1 and " CP " not in l5[0]),
            ("null control: with the design ref nothing prints", ag_ref == []),
            ("an unreadable dispatch ref says the age is unknown, not a number",
             any("age unknown" in x for x in ag_unk) and not any("h ago" in x for x in ag_unk)),
        ])
        total, failed = total + a, failed + f

        # ---- the null control: an all-clear board, empty list, exit 0 ----
        rfile.write_text(json.dumps({"groups": [
            {"group": "A", "resume": {"stage": "done"}},
            {"group": "B", "resume": {"stage": "done"}},
        ]}))
        (tmp / "bus30").mkdir()
        (tmp / "bus30" / "dispatched").write_text(f"30 {H1} thread {'0' * 32}\n")
        t = tick(prs=[pr_obj(30, H1)],
                 runs_at={H1: [run_obj("tests"), run_obj("closures")]},
                 queue=None, train_log=None, workers=None, roster=str(rfile),
                 checkout=str(version), bus_state=str(tmp / "bus30"))
        t.git = git_factory()
        rep = t.run()
        text = render(rep)
        a, f = check("null control", [
            ("provenance line always prints",
             text.startswith("BOARD measured from origin/main at ")),
            ("zero findings", rep["findings"] == []),
            ("empty list line printed", "DISPATCH LIST: empty" in text),
            ("all eight sections measured",
             set(rep["sections"]) == {"TRAIN", "PRS", "ETA", "WORKERS",
                                      "PLAN", "MAIN", "STATE", "REPLAN"}),
            ("part E (e1): one read of main's tip a pass, MAIN reusing run()'s",
             sum("repos/o/r/commits/main" in c for c in t._gh.calls) == 1),
        ])
        total, failed = total + a, failed + f

    # R10-GH-READ-RESIDUE-P3 item 1 (P596, P625): the tick's comment, check-run and ruleset
    # reads are conditional and their ETag and body shared through the state dir.
    with tempfile.TemporaryDirectory() as st_dir:
        saved_state = os.environ.get("HPO_STATE_DIR")
        os.environ["HPO_STATE_DIR"] = st_dir
        try:
            h70 = f"{70:040x}"
            runs70 = [run_obj("tests"), run_obj("closures")]
            vcom = {"id": 9, "user": {"login": "x", "id": 1, "type": "User"}, "created_at": iso(NOW), "body": "hi"}

            def pass_(comments, runs=None):
                board = [pr_obj(70, h70)]
                t = tick(prs=board, runs_at={H1: runs or runs70},
                         gh_extra=[(("issues/70/comments?per_page=100",), 0, json.dumps(comments))])
                t._git.on(("ls-remote",), out="")
                t._git.on(("log", "-1", "--format=%ct"), out="0")
                t.verdict_levels("PRS", board)
                got = t.check_runs(H1)
                req = t.required("PRS")
                return t, got, req

            def inm(t, frag):
                return [any("If-None-Match" in a for a in c) for c in t._gh.calls
                        if "-i" in c and any(frag in a for a in c)]
            t1, runs1, req1 = pass_([[vcom]])
            t2, runs2, req2 = pass_([[vcom]])
            a, f = check("conditional reads (the tick's three single-page reads)", [
                ("cold: comments, check-runs and both ruleset reads are plain (null control: no stored ETag)",
                 inm(t1, "/comments?") == [False] and inm(t1, "/check-runs?") == [False]
                 and inm(t1, "/rulesets") == [False, False]),
                ("warm, another Tick object on the same state dir: all four are conditional and answered 304",
                 inm(t2, "/comments?") == [True] and inm(t2, "/check-runs?") == [True]
                 and inm(t2, "/rulesets") == [True, True]),
                ("a 304 serves the stored bodies: the same runs and the same required set",
                 runs2 == runs1 and len(runs1) == 2 and req2 == req1 == ["closures", "tests"]),
            ])
            total, failed = total + a, failed + f
            t3, runs3, _ = pass_([[vcom]], runs=[run_obj("tests", conclusion="failure")])
            a, f = check("a changed body is a 200 that replaces the stored one", [
                ("the new check-run page is read, not the stored one",
                 [r["conclusion"] for r in runs3] == ["failure"]),
            ])
            total, failed = total + a, failed + f
            full = [[dict(vcom, id=i) for i in range(gh_read.PER_PAGE)]]
            t4 = tick(prs=[pr_obj(71, f"{71:040x}")],
                      gh_extra=[(lambda argv: "--slurp" in argv and "issues/71/comments" in " ".join(argv), 0,
                                 json.dumps(full + [[dict(vcom, id=999)]])),
                                (("issues/71/comments?per_page=100",), 0, json.dumps(full))])
            t4._git.on(("ls-remote",), out="")
            t4._git.on(("log", "-1", "--format=%ct"), out="0")
            t4.verdict_levels("PRS", [pr_obj(71, f"{71:040x}")])
            a, f = check("a full first page is read through to the end", [
                ("the paginated slurp read follows the 100-comment conditional page",
                 any("--slurp" in c and "issues/71/comments?per_page=100" in " ".join(c) for c in t4._gh.calls)),
            ])
            total, failed = total + a, failed + f

            def runs_page(sha, page_total):
                """check_runs(<sha>) over a 100-run conditional page stating <page_total>, and a
                paginated read holding 101 runs -> (runs read, whether the --paginate read ran)."""
                page = {"total_count": page_total, "check_runs": [run_obj(f"r{i}") for i in range(100)]}
                t_ = tick(gh_extra=[
                    (lambda argv: "-i" in argv and f"commits/{sha}/check-runs" in " ".join(argv), 0, json.dumps(page)),
                    (("--paginate", f"commits/{sha}/check-runs"), 0,
                     "\n".join(json.dumps(run_obj(f"r{i}")) for i in range(101)))])
                got_ = t_.check_runs(sha)
                return got_, any("--paginate" in c and f"commits/{sha}/check-runs" in " ".join(c) for c in t_._gh.calls)
            more, more_pg = runs_page(f"{72:040x}", 101)
            one, one_pg = runs_page(f"{73:040x}", 100)
            a, f = check("a check-run page holding fewer runs than its total_count is read through to the end", [
                ("the paginated read follows a 100-run page whose total_count is 101, and its 101 runs are returned",
                 more_pg and more is not None and len(more) == 101),
                ("null control: a page holding its whole total_count is the one read, no --paginate call",
                 not one_pg and one is not None and len(one) == 100),
            ])
            total, failed = total + a, failed + f
            # P847: MINT-UNFIRED 5-min alarm over mint-events.jsonl / dispatched (fires once per nonce)
            with tempfile.TemporaryDirectory() as mb:
                mbp = Path(mb)
                (mbp / "dispatched").write_text("7 " + "a" * 40 + " rev nold0000 2026-12-22T00:00:00Z -\n", encoding="utf-8")
                (mbp / "mint-events.jsonl").write_text("\n".join([
                    json.dumps({"ts": "2026-12-22T00:00:00Z", "event": "MINTED", "pr": 7, "head": "a" * 40, "nonce": "nold0000"}),
                    json.dumps({"ts": "2026-12-22T00:04:00Z", "event": "MINTED", "pr": 8, "head": "b" * 40, "nonce": "nyng0000"}),
                    json.dumps({"ts": "2026-12-22T00:00:00Z", "event": "MINTED", "pr": 9, "head": "c" * 40, "nonce": "ncnf0000"}),
                    json.dumps({"ts": "2026-12-22T00:01:00Z", "event": "MINT-CONFIRMED", "pr": 9, "head": "c" * 40, "nonce": "ncnf0000"}),
                ]) + "\n", encoding="utf-8")
                tnow = datetime.datetime(2026, 12, 22, 0, 6, 0, tzinfo=datetime.timezone.utc)
                al1 = mint_unfired_alerts(mb, tnow)
                al2 = mint_unfired_alerts(mb, tnow)
                a, f = check("P847 mint_unfired_alerts flags unconfirmed nonces >= 300s once and ignores recent/confirmed", [
                    ("flags only nold0000 with in_dispatched=yes and does not re-emit",
                     len(al1) == 1 and "MINT-UNFIRED: #7" in al1[0] and "in_dispatched=yes" in al1[0] and al2 == []),
                ])
                total, failed = total + a, failed + f
        finally:
            if saved_state is None:
                os.environ.pop("HPO_STATE_DIR", None)
            else:
                os.environ["HPO_STATE_DIR"] = saved_state

    print(f"orchestrator_tick self-test: {total} checks, {failed} failed")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="the heartbeat's dispatch list")
    ap.add_argument("--repo",
                    default=os.environ.get("HPO_REPO", "tvofi/heatpump_optimizer"))
    ap.add_argument("--checkout", default=str(ROOT))
    ap.add_argument("--queue", action="append")
    ap.add_argument("--train-log")
    ap.add_argument("--workers-file")
    ap.add_argument("--roster-file")
    ap.add_argument("--roster-ref", default=None,
                    help="default: the round roster branch, else origin/main "
                         "(roster_lib.default_roster_ref)")
    ap.add_argument("--roster-path", default=None,
                    help="the roster at --roster-ref (default: the newest "
                         "dev/programme/rosters/wave-r<N>-groups.json there)")
    ap.add_argument("--mandate-id", type=int)
    ap.add_argument("--mandate-since-days", type=int, default=14)
    ap.add_argument("--policy-state",
                    help="one-line state file beside the queue (default: "
                         "<queue dir>/policy-drift.state)")
    ap.add_argument("--stall-hours", type=float, default=2.0)
    ap.add_argument("--grace-hours", type=float, default=0.5,
                    help="no new CI completion inside this window is not a stall")
    ap.add_argument("--behind-max", type=int, default=25)
    ap.add_argument("--only",
                    help="comma-separated: TRAIN,PRS,ETA,WORKERS,PLAN,MAIN,STATE,REPLAN; "
                         "CARRY (opt-in, weekly and at closure) runs only when named")
    ap.add_argument("--carry-last", type=int, default=CARRY_LAST,
                    help="CARRY: the merged pull requests the sweep reads")
    ap.add_argument("--fired-log", help="the dispatch seat's FIRED ledger (OWED levels' seat-on-it test)")
    ap.add_argument("--payload-dir", help="rendered cloud payloads (FIRE-OWED)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        with tempfile.TemporaryDirectory() as st:  # the fakes' ETag files never reach the host's state dir
            os.environ["HPO_STATE_DIR"] = st
            return self_test()
    if not a.workers_file and a.queue:
        sib = Path(a.queue[0]).parent / "workers.json"
        if sib.exists():
            a.workers_file = str(sib)
    only = [s.strip() for s in a.only.split(",")] if a.only else None
    if not a.policy_state and a.queue:
        a.policy_state = str(Path(a.queue[0]).parent / "policy-drift.state")
    t = Tick(a.repo, a.checkout, queue=a.queue, policy_state=a.policy_state, train_log=a.train_log,
             workers_file=a.workers_file, roster_file=a.roster_file,
             roster_ref=a.roster_ref, roster_path=a.roster_path,
             mandate_id=a.mandate_id,
             mandate_since_days=a.mandate_since_days,
             stall_hours=a.stall_hours, grace_hours=a.grace_hours, behind_max=a.behind_max,
             carry_last=a.carry_last, fired_log=a.fired_log, payload_dir=a.payload_dir)
    rep = t.run(only)
    print(json.dumps(rep, indent=1) if a.json else render(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
