#!/usr/bin/env python3
"""Watch one validating check-run at one pinned head and merge on green.

    python3 tools/audit/seat/proof_watch.py --pr N --head SHA --check NAME \
        [--repo OWNER/REPO] [--poll SECONDS] [--budget HOURS] \
        [--dry-run] [--mode app|owner]
    python3 tools/audit/seat/proof_watch.py --self-test

WHY THIS EXISTS. Owner decision P8 (2026-10-12, the throughput pre-study): a
4.5 h validating proof was misread as failed while it was still running.
The class cost the programme roughly 7 h of green-to-merge decision latency —
the same window #2071 sat in for 8 h 27 m. Between a long run's green and its
merge there is a decision only a watcher can take; the orchestrator polling
by hand is the latency this removes. It watches ONE named check-run at ONE
pinned head of ONE pull request and, when that check completes `success`,
merges the pull request through the repo's own merge path, `merge_pr.sh` —
never its own `gh pr merge`.

THE GUARDS, all hard; every refusal is a report and no merge:
  pinned head   the pull request's live head must read exactly `--head`, on
                every poll and again under the lock before the hand-off. A
                moved head aborts; this instrument never follows a head;
  one check     only the named check's `success` merges. A completed run with
                any other conclusion aborts; a check that has not started yet
                keeps waiting;
  green         the ruleset's other required contexts are read through
                `merge_train.required()` — the train's own list, never a copy
                — and a required context whose latest run at the head
                completed not-green aborts. A required context still running
                keeps waiting;
  budget        past `--budget` hours without the named check green, abort.
                The 4.5 h proof is exactly what a default budget of 6 h is
                for: an instrument that waited forever would re-create the
                misread it exists to prevent;
  mergeable     `mergeable` must read MERGEABLE from the API before anything;
  verdict       `app_approve.sh --dry-run` — the approver's own gate, invoked
                never re-implemented — must pass at the pinned head before
                the merge: the newest allowlisted `Fix review: merge <sha>`
                verdict from `hpo-approver[bot]`, citing an evidence
                directory that exists here and names the head. The evidence
                directory is then read back off the verdict body for
                `merge_pr.sh`'s argv; if the gate passed and the read-back
                still finds nothing qualifying, that divergence aborts rather
                than merging with a guessed directory. A code-owned pull
                request is refused by the gate itself — its approval is the
                owner's GitHub review, not this instrument's lane;
  one instance  an flock on `<state>/proof-watch-<pr>-<head12>.lock`, held
                for the watch's whole life. A relaunched session's second
                watcher refuses rather than double-merging;
  dry-run       `--dry-run` runs every guard and prints what it would hand
                to `merge_pr.sh`, and touches nothing: no lock, no log, no
                state directory, no merge.

Every merge is logged to stdout and `<state>/proof-watch.log` with the pull
request, the head, the check name, the verdict comment id and the merge sha;
every abort is logged too. What it does NOT do: it dispatches no CI, approves
no held runs (the caller did that), and touches no queue.

The self-test stubs the command runner (`--self-test`), so `gh`, the
approver's gate and `merge_pr.sh` are fakes: no network, no keys, no merge.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SEAT = Path(__file__).resolve().parent
DEFAULT_REPO = "tvofi/heatpump_optimizer"
DEFAULT_STATE = Path(os.path.expanduser(
    os.environ.get("HPO_STATE_DIR") or "~/.local/state/hpo")) / "proof-watch"
HEX = set("0123456789abcdef")


class Abort(Exception):
    """A guard refused: report it, merge nothing, exit 1."""


def verdict_allowlist(approve_script: Path) -> "tuple[set[str], int] | None":
    """The approver App's identity, read off app_approve.sh, the gate that owns
    it: (VERDICT_AUTHORS, VERDICT_AUTHOR_ID), or None when unreadable. The one
    reader; orchestrator_tick.py imports it."""
    try:
        src = Path(approve_script).read_text()
    except OSError:
        return None
    authors = re.search(r'^VERDICT_AUTHORS="(.*)"$', src, re.M)
    vid = re.search(r"^VERDICT_AUTHOR_ID=(\d+)", src, re.M)
    if not (authors and vid):
        return None
    return set(authors.group(1).split()), int(vid.group(1))


def is_approver_app(user: "dict | None", allow: "tuple[set[str], int]") -> bool:
    """app_approve.sh's identity filter: login in the allowlist, type `Bot` and the allowlisted id."""
    user = user or {}
    return user.get("login") in allow[0] and user.get("type") == "Bot" and user.get("id") == allow[1]


def newest_app_verdict(comments: list, allow: "tuple[set[str], int]") -> "dict | None":
    """The approver App's NEWEST comment whose first line starts `Fix review:`
    (any case), or None. This is app_approve.sh's own filter: login in the allowlist,
    user type `Bot` AND the allowlisted user id -- so an outsider's later line
    neither approves nor displaces one. Newest by (created_at, id)."""
    vs = [c for c in comments
          if is_approver_app(c.get("user"), allow)
          and (c.get("body") or "").split("\n", 1)[0].strip().lower().startswith("fix review:")]
    return max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0)) if vs else None


#: The verdict grammar fix-review.md sends reviewers to: bus.sh's verdict_sha,
#: whose two patterns are app_comment.sh's, character for character. The one
#: Python reader: merge_train.py's queue and orchestrator_tick.py's verdict
#: levels call `parse_verdict`, never a copy (agreement_py.py refuses one).
VERDICT_MERGE = re.compile(r"^Fix review: merge ([0-9a-f]{40})$")
VERDICT_BLOCKED = re.compile(r"^Fix review: blocked ([0-9a-f]{40})(?: ([a-z][a-z0-9-]*): .+)?$")


def parse_verdict_class(first: str) -> "tuple[str, str, str] | None":
    """("merge" or "blocked", the verdict's 40-hex head, class word or "") for
    a verdict's first line inside the grammar; None for any other line."""
    m = VERDICT_MERGE.match(first)
    if m:
        return "merge", m.group(1), ""
    m = VERDICT_BLOCKED.match(first)
    if m:
        return "blocked", m.group(1), m.group(2) or ""
    return None


def parse_verdict(first: str) -> "tuple[str, str] | None":
    """("merge" or "blocked", the verdict's 40-hex head) for a verdict's first
    line inside the grammar; None for any other line."""
    got = parse_verdict_class(first)
    return (got[0], got[1]) if got else None


#: The nonce line bus.sh `dispatch` prints and a verdict carries, read as bus.sh's
#: `verdict_nonce` reads it: the first WHOLE `bus-nonce: <32 hex>` line. Whole-line,
#: so a finding quoting another round's nonce in prose is not this text's (PR 2465's
#: merge verdict quotes round 2's). The one Python reader: cloud_dispatch.py and
#: merge_train.py's stale-verdict guard call it, never a copy.
NONCE_LINE = re.compile(r"^bus-nonce: ([0-9a-f]{32})$", re.M)


def verdict_nonce(text: str) -> "str | None":
    """The 32-hex nonce of the first whole `bus-nonce:` line in <text>, or None."""
    m = NONCE_LINE.search(text)
    return m.group(1) if m else None


def _json_docs(raw: str) -> list:
    """What `gh api` prints: concatenated JSON documents, an array per page
    (plain --paginate) or one object per line (--jq '.check_runs[]')."""
    dec, i, out = json.JSONDecoder(), 0, []
    while True:
        while i < len(raw) and raw[i].isspace():
            i += 1
        if i >= len(raw):
            return out
        v, i = dec.raw_decode(raw, i)
        out.extend(v) if isinstance(v, list) else out.append(v)


def _train():
    """The sibling merge_train module: the train's list and state classifier."""
    if str(SEAT) not in sys.path:
        sys.path.insert(0, str(SEAT))  # -I and cron launches
    import merge_train
    return merge_train


#: Seconds between polls: under a waiting seat's 5-minute prompt-cache TTL, so
#: the wake that follows a poll does not rewrite its whole context
#: (R10-FLY-CACHE-PROMPTS), and never under GitHub's 60 s floor (main refuses it).
POLL_S = 240.0
POLL_FLOOR_S = 60.0


class Watcher:
    """One watch: one pull request, one pinned head, one named check-run."""

    def __init__(self, repo: str, pr: int, sha: str, check: str,
                 poll: float = POLL_S, budget_h: float = 6.0,
                 dry: bool = False, mode: str = "app", state: Path = DEFAULT_STATE,
                 merge_script: Path | None = None, approve_script: Path | None = None,
                 run=None, sleep=time.sleep, clock=time.monotonic, say=print,
                 mandate: str = "", wall=time.time) -> None:
        self.repo, self.pr, self.sha, self.check = repo, pr, sha, check
        self.mandate = mandate  # owner mode: merge_pr.sh's --mandate, the comment id it reads live
        self.poll, self.budget_h, self.dry, self.mode = poll, budget_h, dry, mode
        self.state = state
        # The repo's own merge path and the approver's own gate, by path —
        # reused, never re-implemented (tests/README: one governance tool does
        # not re-implement another). Both default to the siblings this file
        # ships beside.
        self.merge_script = merge_script or (SEAT / "merge_pr.sh")
        self.approve_script = approve_script or (SEAT.parents[1] / "pr" / "app_approve.sh")
        self.run = run or self._run
        self.sleep, self.clock, self.say = sleep, clock, say
        self.wall = wall  # epoch seconds: classify_at's sweep settle reads check-run stamps

    @staticmethod
    def _run(argv: list[str], cwd: Path | None = None) -> tuple[int, str]:
        r = subprocess.run(argv, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    # -- reporting ---------------------------------------------------------

    def record(self, msg: str) -> None:
        """stdout always; the state log too — except `--dry-run`, which touches
        nothing, so a dry run leaves no log line and no directory behind."""
        self.say(msg)
        if self.dry:
            return
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.state / "proof-watch.log", "a") as fh:
            fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg + "\n")

    # -- reads -------------------------------------------------------------

    def live_head(self) -> str:
        code, out = self.run(["gh", "pr", "view", str(self.pr), "--repo", self.repo,
                              "--json", "headRefOid", "--jq", ".headRefOid"])
        if code:
            raise Abort(f"could not read #{self.pr}'s head: {out.strip()[-200:]}")
        return out.strip()

    def mergeable(self) -> str:
        code, out = self.run(["gh", "pr", "view", str(self.pr), "--repo", self.repo,
                              "--json", "mergeable", "--jq", ".mergeable"])
        if code:
            raise Abort(f"could not read #{self.pr}'s mergeable state: {out.strip()[-200:]}")
        return out.strip()

    def check_runs(self) -> list[dict]:
        code, raw = self.run(["gh", "api", "--paginate", "--jq", ".check_runs[]",
                              f"repos/{self.repo}/commits/{self.sha}/check-runs?per_page=100"])
        if code:
            raise Abort(f"could not read the check-runs at {self.sha[:12]}: {raw.strip()[-200:]}")
        return _json_docs(raw)

    def latest_by_name(self) -> dict[str, dict]:
        # The train's own reading, never a copy: `gate` per check suite, the
        # worst suite standing, success only (A5).
        return _train().latest_runs(self.check_runs())

    def train(self):
        """merge_train's Train over this watch's runner: its readers, never copies."""
        return _train().Train(self.repo, state=self.state, mandate=None,
                              role="proof-watch", ignore=(), min_runs=0,
                              run=self._train_run, sleep=self.sleep, log=self.say, wall=self.wall)

    def _train_run(self, argv: list[str], cwd: Path | None = None, stdin: str | None = None) -> tuple[int, str]:
        """This watch's runner under the Train's signature (`Train.out` passes stdin);
        the watch feeds no command input, so a stdin is refused, never dropped."""
        return (1, "proof_watch: no command input") if stdin is not None else self.run(argv, cwd)

    def required_names(self) -> list[str]:
        """The ruleset's required contexts, through merge_train's own reader."""
        merge_train = _train()
        t = self.train()
        try:
            return t.required()
        except merge_train.Stop as e:
            raise Abort(f"required contexts unreadable, no merge is judged "
                        f"against a guessed list: {e.step}: {e.why}") from e

    def required_state(self, live: str):
        """The merge stage's answer at the pinned head (R11-INSTR-head-readiness part E):
        `Train.readiness` over this watch's runs, the ruleset's list and <live>, the head
        this poll read. So head_ready's table decides red and pending (a deferral red
        beside a busy code run is pending there, merge_train.classify_at). The merge
        state is this watch's own `mergeable` read, after the green."""
        merge_train = _train()
        try:
            return self.train().readiness(self.sha, self.pr, "merge", runs=self.check_runs(),
                                          req=self.required_names(), row={"headRefOid": live})[0]
        except merge_train.Stop as e:
            raise Abort(f"the merge stage is unreadable at {self.sha[:12]}: {e.step}: {e.why}; "
                        f"nothing merged") from e

    # -- the verdict -------------------------------------------------------

    def verdict_gate(self) -> None:
        """The approver's own gate, in its own dry-run: every refusal it makes,
        this instrument inherits — verdict at the exact head, evidence rules,
        the allowlist. Its refusal is this instrument's refusal."""
        code, out = self.run(["bash", str(self.approve_script),
                              "--dry-run", self.repo, str(self.pr), self.sha])
        if code:
            why = (out.strip().splitlines() or ["(no output)"])[-1][:300]
            raise Abort(f"no valid merge verdict at the pinned head "
                        f"(app_approve --dry-run refused): {why}")

    def _allowlist(self) -> tuple[set[str], int]:
        got = verdict_allowlist(self.approve_script)
        if got is None:
            raise Abort(f"could not read the verdict allowlist off {self.approve_script}")
        return got

    def verdict_comment(self) -> tuple[int, str]:
        """(comment id, evidence directory) off the verdict the gate just
        accepted — the argv merge_pr.sh needs and the id the merge log owes."""
        allow = self._allowlist()
        code, raw = self.run(["gh", "api", "--paginate",
                              f"repos/{self.repo}/issues/{self.pr}/comments?per_page=100"])
        if code:
            raise Abort(f"could not read the comments on #{self.pr}: {raw.strip()[-200:]}")
        c = newest_app_verdict(_json_docs(raw), allow)
        if c is None:
            raise Abort(f"no 'Fix review:' verdict from the approver App on #{self.pr}, "
                        f"though the gate passed; refusing the divergence")
        return c["id"], self.evidence_dir(c.get("body") or "")

    def evidence_dir(self, body: str) -> str:
        """Read back the evidence directory the verdict cites — the same
        token grammar app_approve's gate applies, because merge_pr.sh's argv
        needs a directory and guessing one is a merge on a fabricated verdict.
        The GATE ran in app_approve; a divergence between the two aborts."""
        why = "the verdict names no absolute path at all"
        boundary = r"(?:(?<=[\s([{\x22\x27\x60])|^)"
        for m in re.finditer(boundary + r"(/[^\s\x60\x22]+)", body, re.MULTILINE):
            tok = re.sub(r"^[([{'\x22\x60]+", "", m.group(1)).rstrip("])}.,;:'\x22\x60").rstrip("/")
            if tok.count("/") < 1:
                why = f"{tok} has fewer than two path components"
                continue
            resolved = os.path.realpath(tok)
            if not os.path.isdir(resolved):
                why = f"{tok} is not a directory that exists"
                continue
            if not any(os.scandir(resolved)):
                why = f"{tok} ({resolved}) is empty"
                continue
            for root, _dirs, files in os.walk(resolved):
                for f in files:
                    try:
                        with open(os.path.join(root, f), encoding="utf-8", errors="ignore") as fh:
                            if self.sha in fh.read():
                                return resolved
                    except OSError:
                        continue
            why = f"no file under {tok} names the head {self.sha}"
        raise Abort(f"the verdict cites no qualifying evidence directory: {why}")

    # -- the merge ---------------------------------------------------------

    @contextlib.contextmanager
    def lock(self):
        """One instance per pinned head: a relaunched watcher refuses rather
        than double-merging. Held for the watch's whole life."""
        self.state.mkdir(parents=True, exist_ok=True)
        path = self.state / f"proof-watch-{self.pr}-{self.sha[:12]}.lock"
        with open(path, "a+") as fh:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise Abort(f"another proof-watch holds {path} "
                            f"(one instance per pinned head); nothing merged")
            yield

    def do_merge(self, cid: int, evidence: str) -> str:
        argv = ["bash", str(self.merge_script), str(self.pr), self.sha, evidence, self.mode]
        if self.mode == "owner":
            argv += ["--mandate", self.mandate]  # merge_pr.sh refuses an empty or stale one
        code, out = self.run(argv)
        if code:
            raise Abort(f"{self.merge_script} failed (rc={code}): {out.strip()[-400:]}")
        m = re.search(r"^merged ([0-9a-f]{40})$", out, re.M)
        merge_sha = m.group(1) if m else "(unparsed)"
        self.record(f"PROOF-WATCH MERGE pr=#{self.pr} head={self.sha} check={self.check} "
                    f"verdict_comment={cid} evidence={evidence} merge_sha={merge_sha}")
        return merge_sha

    # -- the watch ---------------------------------------------------------

    def wait_green(self) -> tuple[int, str]:
        self.record(f"PROOF-WATCH watching #{self.pr} at {self.sha[:12]} for check "
                    f"'{self.check}' (poll {self.poll}s, budget {self.budget_h}h)")
        start, deadline = self.clock(), self.budget_h * 3600.0
        # The budget is also a poll-count ceiling: a clock that never advances
        # (or a budget check that stops firing) cannot turn the wait into an
        # unbounded loop — the count runs out and reads as the budget abort.
        for _ in range(int(deadline / max(self.poll, 0.001)) + 2):
            live = self.live_head()
            if live != self.sha:
                raise Abort(f"HEAD MOVED: #{self.pr}'s live head is {live}, pinned "
                            f"{self.sha}; this watch never follows a head; nothing merged")
            named = self.latest_by_name().get(self.check)
            if named is not None and named.get("status") == "completed":
                conc = named.get("conclusion")
                if conc != "success":
                    raise Abort(f"named check '{self.check}' did not succeed at "
                                f"{self.sha[:12]}: conclusion {conc}; nothing merged")
                ans = self.required_state(live)
                if ans.answer == "not-ready":
                    reds = ", ".join(f"{n}={c}" for n, c in sorted(ans.reds.items())) or "none"
                    raise Abort(f"REQUIRED RED at {self.sha[:12]}: {reds} (cause: {ans.cause}); "
                                f"nothing merged")
                if ans.answer == "ready":
                    break
            if self.clock() - start > deadline:
                raise Abort(f"BUDGET EXCEEDED after {self.budget_h}h: '{self.check}' "
                            f"not green at {self.sha[:12]}; nothing merged")
            self.sleep(self.poll)
        else:
            raise Abort(f"BUDGET EXCEEDED after {self.budget_h}h: '{self.check}' "
                        f"not green at {self.sha[:12]} (poll count ran out); nothing merged")
        mb = self.mergeable()
        if mb != "MERGEABLE":
            raise Abort(f"#{self.pr} reads {mb}, not mergeable; nothing merged")
        self.verdict_gate()
        return self.verdict_comment()

    def watch(self) -> None:
        if self.dry:
            cid, evidence = self.wait_green()
            self.say(f"PROOF-WATCH DRY-RUN: every guard passed at {self.sha[:12]}; would run "
                     f"{self.merge_script} with pr=#{self.pr} head={self.sha} check={self.check} "
                     f"verdict_comment={cid} evidence={evidence} mode={self.mode}; "
                     f"touched nothing")
            return
        with self.lock():
            cid, evidence = self.wait_green()
            self.do_merge(cid, evidence)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Watch one check-run at one pinned head; merge on green.")
    ap.add_argument("--self-test", action="store_true", help="offline stubbed arms")
    ap.add_argument("--pr", type=int, help="the pull request number")
    ap.add_argument("--head", help="the pinned 40-hex head SHA; never followed")
    ap.add_argument("--check", help="the name of the check-run to wait for")
    ap.add_argument("--repo", default=DEFAULT_REPO, help="owner/repo (default %(default)s)")
    ap.add_argument("--poll", type=float, default=POLL_S, help="seconds between polls (default %(default)s)")
    ap.add_argument("--budget", type=float, default=6.0, help="hours before aborting (default %(default)s)")
    ap.add_argument("--mode", choices=("app", "owner"), default="app",
                    help="the merge identity merge_pr.sh is handed (default %(default)s)")
    ap.add_argument("--mandate", default="",
                    help="owner mode: the record-issue mandate comment id merge_pr.sh reads live")
    ap.add_argument("--dry-run", action="store_true", help="run every guard, touch nothing")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    for flag, v in (("--pr", a.pr), ("--head", a.head), ("--check", a.check)):
        if v is None:
            print(f"proof_watch: REFUSE: {flag} is required (or --self-test)", file=sys.stderr)
            return 2
    if a.poll < POLL_FLOOR_S:
        print(f"proof_watch: REFUSE: --poll under GitHub's {POLL_FLOOR_S:.0f} s floor, got {a.poll}",
              file=sys.stderr)
        return 2
    if not (len(a.head) == 40 and set(a.head) <= HEX):
        print(f"proof_watch: REFUSE: --head must be the full 40-hex SHA, got '{a.head}'", file=sys.stderr)
        return 2
    if a.mode == "owner" and not a.mandate.isdigit():
        print("proof_watch: REFUSE: --mode owner needs --mandate <comment-id>", file=sys.stderr)
        return 2
    w = Watcher(repo=a.repo, pr=a.pr, sha=a.head, check=a.check, poll=a.poll,
                budget_h=a.budget, dry=a.dry_run, mode=a.mode, mandate=a.mandate)
    try:
        w.watch()
    except Abort as e:
        w.record(f"PROOF-WATCH ABORT: {e}")
        return 1
    return 0


# ----------------------------------------------------------------- self-test
# Every arm runs the real Watcher over a stubbed command runner: `gh`, the
# approver's gate and merge_pr.sh are fakes, so nothing here reaches the
# network, a key file, or a merge. The healthy arm and its refusals come in
# pairs, and the dry-run arm asserts the tree it was given is untouched.

def self_test() -> int:
    import io
    import shutil
    import tempfile

    SHA = "a" * 40
    OTHER = "b" * 40
    MERGED = "c" * 40
    CHECK = "Validate proof"
    REPO = "o/r"
    PR = 7
    APPR = {"login": "hpo-approver[bot]", "type": "Bot", "id": 330097732}

    W = Path(tempfile.mkdtemp(prefix="proof-watch-selftest."))
    os.environ["HPO_STATE_DIR"] = str(W / "state")  # the fake ruleset's ETag files stay in the self-test's dir
    fails, n = 0, 0

    def st(got, want, why):
        nonlocal fails, n
        n += 1
        if got == want:
            print(f"ok   {why}")
        else:
            print(f"FAIL {why} (got {got!r}, want {want!r})")
            fails += 1

    # The cadence (R10-FLY-CACHE-PROMPTS): under the seat's 5-minute prompt-cache
    # TTL, never under GitHub's 60 s poll floor. The --poll 60 case is the null
    # control: it passes the poll guard and is refused at --head instead.
    st(60.0 <= POLL_S <= 240.0, True, "the default poll is inside [60 s, 240 s]")
    for poll, flag in (("59", "--poll"), ("60", "--head")):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = main(["--pr", "7", "--head", "short", "--check", "x", "--poll", poll])
        st((rc, flag in err.getvalue().split("REFUSE: ", 1)[-1][:8]), (2, True),
           f"--poll {poll} is refused at {flag}")

    class Fixture:
        def __init__(self):
            self.root = W / f"case{len(cases)}"
            self.root.mkdir()
            self.approve = self.root / "app_approve_stub.sh"
            self.merge = self.root / "merge_pr_stub.sh"
            self.approve.write_text("# the runner is stubbed; this file is only read\n"
                                    "VERDICT_AUTHORS=\"hpo-approver[bot]\"\n"
                                    "VERDICT_AUTHOR_ID=330097732\n")
            self.merge.write_text("# marker\n")
            self.approve_rc = 0
            self.merge_rc = 0
            self.merge_out = f"merged {MERGED}\n"
            self.merge_calls: list[list[str]] = []
            self.pr_head = SHA
            self.checks = [
                {"name": CHECK, "status": "completed", "conclusion": "success",
                 "started_at": "2026-10-12T00:00:00Z"},
                {"name": "gate", "status": "completed", "conclusion": "success",
                 "started_at": "2026-10-12T00:01:00Z", "check_suite": {"id": 1}},
            ]
            self.required = "gate"
            self.ci_runs: list[dict] = []  # the head's ci.yml runs (merge_train's deferral read)
            self.mergeable = "MERGEABLE"
            self.main_sha, self.main_checks = "", []  # main's tip and its runs (the merge stage's class read)
            self.now = [0.0]
            self.epoch = 0.0  # the wall clock's origin; now[0] advances it
            self.evidence = self.root / "evidence"
            self.evidence.mkdir()
            (self.evidence / "verdict.md").write_text(f"fix review at head {SHA}\n")

        def set_verdict(self, body: str | None = None, cid: int = 4242):
            if body is None:
                body = f"Fix review: merge {SHA}\nevidence: {self.evidence}"
            self.verdict = {"id": cid, "created_at": "2026-10-12T01:00:00Z",
                            "user": dict(APPR), "body": body}

        def run(self, argv, cwd=None):
            if argv[0] == "bash" and argv[1] == str(self.approve):
                out = "app_approve: DRY-RUN: every refusal passed\n" if self.approve_rc == 0 \
                    else "app_approve: REFUSE: no 'Fix review:' verdict\n"
                return self.approve_rc, out
            if argv[0] == "bash" and argv[1] == str(self.merge):
                self.merge_calls.append(argv)
                return self.merge_rc, self.merge_out
            if "headRefOid" in argv:
                return 0, self.pr_head + "\n"
            if any(a.startswith(f"repos/{REPO}/rulesets") for a in argv):
                import gh_read  # merge_train's own reader parses this wire form (ETag-conditional)
                return gh_read.fake_ruleset(argv, "23698884", self.required)
            if any("actions/workflows/ci.yml/runs" in a for a in argv):
                return 0, "".join(json.dumps(r) + "\n" for r in self.ci_runs)
            if f"repos/{REPO}/commits/main" in argv:
                return (0, self.main_sha + "\n") if self.main_sha else (9, "stub: main's tip unread\n")
            if self.main_sha and any(f"commits/{self.main_sha}/check-runs" in a for a in argv):
                return 0, "".join(json.dumps(c) + "\n" for c in self.main_checks)
            if any(a.startswith("repos/") and "/check-runs" in a for a in argv):
                return 0, "".join(json.dumps(c) + "\n" for c in self.checks)
            if "mergeable" in argv:
                return 0, self.mergeable + "\n"
            if any(a == f"repos/{REPO}/issues/{PR}/comments?per_page=100" for a in argv):
                return 0, json.dumps([self.verdict]) + "\n"
            return 9, f"stub: unhandled command: {' '.join(argv)}\n"

        def sleep(self, secs):
            self.now[0] += max(secs, 1.0)

        def clock(self):
            return self.now[0]

        def watcher(self, dry=False, budget_h=1.0, out=None, mode="app", mandate=""):
            return Watcher(repo=REPO, pr=PR, sha=SHA, check=CHECK, poll=1.0,
                           budget_h=budget_h, dry=dry, mode=mode, mandate=mandate,
                           state=self.root / "state",
                           merge_script=self.merge, approve_script=self.approve,
                           run=self.run, sleep=self.sleep, clock=self.clock,
                           say=(out.append if out is not None else print),
                           wall=lambda: self.epoch + self.now[0])

    cases = []

    # (a1) green + verdict + mergeable, --dry-run: reports, touches nothing.
    f = Fixture(); cases.append(f); f.set_verdict()
    out: list[str] = []
    try:
        f.watcher(dry=True, out=out).watch()
    except Abort as e:
        st(f"unexpected abort: {e}", "no abort",
           "(a1) the healthy dry-run arm passes every guard")
    st([ln for ln in out if "DRY-RUN" in ln and "would run" in ln], out[-1:],
       "(a1) dry-run reports what it would hand merge_pr.sh")
    st(f.merge_calls, [], "(a1) dry-run performs no merge")
    st((f.root / "state").exists(), False, "(f) dry-run creates no state directory, log or lock")

    # (a2) the same guards, live: merge_pr.sh is handed pr, pinned head,
    # evidence dir and mode, and the merge is logged with the verdict id.
    f = Fixture(); cases.append(f); f.set_verdict()
    out = []
    w = f.watcher(out=out)
    try:
        w.watch()
    except Abort as e:
        st(f"unexpected abort: {e}", "no abort",
           "(a2) the healthy live arm merges without aborting")
    st(f.merge_calls,
       [["bash", str(f.merge), str(PR), SHA, str(os.path.realpath(f.evidence)), "app"]],
       "(a2) the merge goes through merge_pr.sh with pr, pinned head, evidence and mode")
    # (a3) owner mode hands merge_pr.sh the mandate id it reads live; launched
    # without one, the watch refuses before it polls. The app arm above is the
    # null: no --mandate reaches merge_pr.sh there.
    f3 = Fixture(); cases.append(f3); f3.set_verdict()
    try:
        f3.watcher(out=[], mode="owner", mandate="6175172275").watch()
    except Abort as e:
        st(f"unexpected abort: {e}", "no abort", "(a3) the owner arm merges without aborting")
    st([c[-3:] for c in f3.merge_calls], [["owner", "--mandate", "6175172275"]],
       "(a3) owner mode passes --mandate <id> to merge_pr.sh")
    st(main(["--pr", str(PR), "--head", SHA, "--check", CHECK, "--mode", "owner"]), 2,
       "(a3) --mode owner without --mandate refuses at launch")
    # (a4) newest_app_verdict is app_approve.sh's filter: the allowlisted login,
    # type Bot AND id; newest by (created_at, id). verdict_comment refuses when
    # the gate passed and it finds none (a divergence), and merges nothing.
    allow = ({"hpo-approver[bot]"}, 330097732)
    vc = lambda cid, at, user, first: {"id": cid, "created_at": at, "user": dict(user), "body": f"{first}\nx"}
    imp = dict(APPR, id=1)
    st(newest_app_verdict([vc(1, "2026-10-12T01:00:00Z", imp, f"Fix review: merge {SHA}"),
                           vc(2, "2026-10-12T01:00:00Z", dict(APPR, type="User"), f"Fix review: merge {SHA}"),
                           vc(3, "2026-10-12T01:00:00Z", dict(APPR, login="outsider"), f"Fix review: merge {SHA}")], allow),
       None, "(a4) a comment with another login, id or type is no App verdict")
    st(newest_app_verdict([vc(5, "2026-10-12T01:00:00Z", APPR, f"Fix review: merge {SHA}"),
                           vc(3, "2026-10-12T02:00:00Z", APPR, f"fix review: blocked {SHA} x: y"),
                           vc(9, "2026-10-12T03:00:00Z", APPR, "an App note"),
                           vc(8, "2026-10-12T04:00:00Z", imp, f"Fix review: merge {SHA}")], allow)["id"],
       3, "(a4) the App's newest `Fix review:` comment wins, any case; notes and impostors are ignored")
    f4 = Fixture(); cases.append(f4); f4.set_verdict()
    f4.verdict["user"] = imp
    try:
        f4.watcher(out=[]).watch()
        st("no abort", "abort", "(a4) the gate passed but no App verdict: refuses the divergence")
    except Abort as e:
        st("though the gate passed" in str(e), True, "(a4) the gate passed but no App verdict: refuses the divergence")
    st(f4.merge_calls, [], "(a4) ... and merges nothing")
    merge_lines = [ln for ln in out if ln.startswith("PROOF-WATCH MERGE")]
    st(len(merge_lines), 1, "(a2) exactly one merge line")
    st(all(k in merge_lines[0] for k in (f"pr=#{PR}", f"head={SHA}", f"check={CHECK}",
                                         "verdict_comment=4242", str(f.evidence),
                                         f"merge_sha={MERGED}")), True,
       "(a2) the merge line names pr, head, check, verdict comment id, evidence and merge sha")
    st((f.root / "state" / "proof-watch.log").exists(), True,
       "(a2) the state log exists after a live merge")
    if (f.root / "state" / "proof-watch.log").exists():
        log = (f.root / "state" / "proof-watch.log").read_text()
        st("PROOF-WATCH MERGE" in log and str(f.evidence) in log, True,
           "(a2) the merge line is in the state log too")

    # (b) the named check fails: abort, no merge. The catch mirrors main(),
    # which turns an Abort into the logged PROOF-WATCH ABORT line.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.checks[0]["conclusion"] = "failure"
    out = []
    w = f.watcher(out=out)
    try:
        w.watch()
        st("no-abort", "abort", "(b) a failing named check aborts")
    except Abort as e:
        st("did not succeed" in str(e), True, "(b) a failing named check aborts, naming the check")
        st(f.merge_calls, [], "(b) no merge after a failed check")
        w.record(f"PROOF-WATCH ABORT: {e}")
        st("PROOF-WATCH ABORT" in (f.root / "state" / "proof-watch.log").read_text(), True,
           "(b) the abort is logged too")

    # (c) budget exceeded while the check is still running.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.checks[0] = {"name": CHECK, "status": "in_progress", "conclusion": None,
                   "started_at": "2026-10-12T00:00:00Z"}
    out = []
    try:
        f.watcher(budget_h=0.001, out=out).watch()  # 3.6 s; each poll advances 1 s
        st("no-abort", "abort", "(c) an exceeded budget aborts")
    except Abort as e:
        st("BUDGET EXCEEDED" in str(e), True, "(c) an exceeded budget aborts with a report")
        st("(poll count ran out)" not in str(e), True,
           "(c) the clock's budget abort fired, not the poll-count fallback")
        st(f.merge_calls, [], "(c) no merge on budget")
        st(any("watching" in ln for ln in out), True, "(c) the watch was announced first")

    # (d) the head moved: never followed.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.pr_head = OTHER
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(d) a moved head aborts")
    except Abort as e:
        st("HEAD MOVED" in str(e) and OTHER in str(e), True, "(d) a moved head aborts, naming both heads")
        st(f.merge_calls, [], "(d) no merge at a moved head")

    # (e) the gate refuses: no valid verdict at the pinned head.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.approve_rc = 1
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(e) a refused verdict gate aborts")
    except Abort as e:
        st("no valid merge verdict" in str(e), True, "(e) a refused verdict gate aborts with its reason")
        st(f.merge_calls, [], "(e) no merge without a verdict")
    st(f.run(["bash", str(f.approve), "--dry-run", REPO, str(PR), SHA])[0], 1,
       "(e) the gate was asked, not assumed")

    # (e2) the gate passes but the verdict cites no qualifying evidence: the
    # read-back divergence aborts instead of merging on a guessed directory.
    f = Fixture(); cases.append(f); f.set_verdict(f"Fix review: merge {SHA}\nno path here")
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(e2) a gate-passing verdict with no evidence path aborts")
    except Abort as e:
        st("no qualifying evidence" in str(e), True, "(e2) the divergence is named")
        st(f.merge_calls, [], "(e2) no merge on an unreadable verdict")

    # (g) a required context red at the head: abort before the merge path.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.checks.append({"name": "gate", "status": "completed", "conclusion": "failure",
                     "started_at": "2026-10-12T00:02:00Z", "check_suite": {"id": 2}})
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(g) a red required context aborts")
    except Abort as e:
        st("REQUIRED RED" in str(e) and "gate" in str(e), True, "(g) the red context is named")
        st(f.merge_calls, [], "(g) no merge on red")

    # (g5) R11-INSTR-head-readiness part E: the watch's required reading is the merge stage's
    # answer (head_ready's table through Train.readiness), not a classify of its own. A required
    # red also red at main's tip aborts under today's table and merges under a copy of the table
    # that admits an inherited red at merge. Null: the same red only at the head (introduced)
    # aborts under both, naming its cause.
    import head_ready as hr
    _dec = hr.decide
    admit = tuple((c, {**cells, "merge": (hr.READY, None)}) if c in ("inherited-named", "inherited")
                  else (c, cells) for c, cells in hr.TABLE)
    try:
        for what, at_main, table, cause in (("inherited, today's table", "failure", None, "red-inherited"),
                                            ("inherited, the merge cell admitted", "failure", admit, None),
                                            ("null: introduced, today's table", "success", None, "red-introduced"),
                                            ("null: introduced, the merge cell admitted", "success", admit,
                                             "red-introduced")):
            hr.decide = _dec if table is None else (lambda fa, sg, table=table: _dec(fa, sg, table))
            f = Fixture(); cases.append(f); f.set_verdict()
            f.checks.append({"name": "gate", "status": "completed", "conclusion": "failure",
                             "started_at": "2026-10-12T00:02:00Z", "check_suite": {"id": 2}})
            f.main_sha = "d" * 40
            f.main_checks = [{"name": "gate", "status": "completed", "conclusion": at_main,
                              "started_at": "2026-10-11T00:00:00Z", "check_suite": {"id": 3}}]
            try:
                f.watcher(out=[]).watch()
                got = "merged"
            except Abort as e:
                got = str(e)
            st(("REQUIRED RED" in got and f"gate={cause[4:]}" in got and f"cause: {cause}" in got) if cause
               else got == "merged", True, f"(g5) part E {what}: " + (f"aborts, cause {cause}" if cause else "merges"))
    finally:
        hr.decide = _dec

    f = Fixture(); cases.append(f)
    st(f.watcher()._train_run(["gh", "api", "x"], stdin="body")[0], 1,
       "(g5) the Train's runner refuses command input the watch never feeds, never dropping it")

    # (g2) A5: an OLDER red gate suite beside a newer green one is red too --
    # GitHub refuses the merge while any suite's gate is red (#2009) -- and a
    # RATE-LIMITED gate (a failed job) is never a pass.
    for what, older in (("an older red gate suite", "failure"), ("a RATE-LIMITED gate suite", "failure")):
        f = Fixture(); cases.append(f); f.set_verdict()
        f.checks.insert(1, {"name": "gate", "status": "completed", "conclusion": older,
                            "started_at": "2026-10-12T00:00:30Z", "check_suite": {"id": 9},
                            "output": {"title": "RATE-LIMITED reset_epoch=1" if "RATE" in what else ""}})
        out = []
        try:
            f.watcher(out=out).watch()
            st("no-abort", "abort", f"(g2) {what} beside a newer green one aborts")
        except Abort as e:
            st("REQUIRED RED" in str(e) and "gate" in str(e), True, f"(g2) {what}: the red gate is named")
            st(f.merge_calls, [], f"(g2) {what}: no merge")

    # (g3) a red gate that is an edit run's DEFERRAL, while the code run it
    # defers to is still running (gate.py `busy`), is pending, not red. The
    # watch waits a poll, and merges once the code run's gate and the swept
    # edit gate land green (R10-HOTFIX-TRAIN-DEFER-WAIT round 2, #3248's scene).
    f3 = Fixture(); cases.append(f3); f3.set_verdict()
    deferral = {"name": "gate", "status": "completed", "conclusion": "failure",
                "started_at": "2026-10-12T00:02:00Z", "check_suite": {"id": 2},
                "output": {"title": "run(s) [43] at this head are still being judged; their gate decides"}}
    f3.checks = [f3.checks[0], deferral,
                 {"name": "tests / closures", "status": "in_progress", "conclusion": None,
                  "started_at": "2026-10-12T00:01:30Z", "check_suite": {"id": 3}}]
    f3.ci_runs = [{"id": 42, "status": "completed", "check_suite_id": 2, "display_title": "CI edit pr=1 base=main sha=a"},
                  {"id": 43, "status": "in_progress", "check_suite_id": 3, "display_title": "CI code pr=1 base=main sha=a"}]
    sleeps3: list[float] = []

    def landed(s):
        sleeps3.append(s)
        f3.checks = [f3.checks[0], deferral,
                     dict(deferral, conclusion="success", started_at="2026-10-12T00:09:00Z", output={"title": ""}),
                     {"name": "gate", "status": "completed", "conclusion": "success",
                      "started_at": "2026-10-12T00:08:00Z", "check_suite": {"id": 3}}]
        f3.ci_runs = [dict(r, status="completed") for r in f3.ci_runs]
    f3.sleep = landed
    out = []
    try:
        f3.watcher(out=out).watch()
    except Abort as e:
        st(f"aborted: {e}", "no abort", "(g3) a deferral red while the code run runs is waited on, not REQUIRED RED")
    st(len(sleeps3) == 1 and len(f3.merge_calls) == 1, True,
       "(g3) the deferral waits one poll, then merges once the code run's gate lands")

    # (g4) the gate-sweep settle gap (a38bd141, 20:02:31Z-20:05:39Z): the code
    # run done and its gate green, the edit run's deferral red still the worst
    # gate until gate-sweep re-runs it. Inside the bound the watch waits and
    # merges on the swept green; past it, with no re-run, REQUIRED RED.
    def gap_fixture(after_s):
        f4 = Fixture(); cases.append(f4); f4.set_verdict()
        code_done = datetime.datetime.fromisoformat("2026-11-07T20:02:31+00:00").timestamp()
        f4.epoch = code_done + after_s
        red4 = {"name": "gate", "id": 128507622651, "status": "completed", "conclusion": "failure",
                "started_at": "2026-11-07T19:53:08Z", "completed_at": "2026-11-07T19:53:38Z",
                "check_suite": {"id": 114887946321}}
        f4.checks = [f4.checks[0], red4,
                     {"name": "gate", "id": 128512781341, "status": "completed", "conclusion": "success",
                      "started_at": "2026-11-07T20:01:55Z", "completed_at": "2026-11-07T20:02:31Z",
                      "check_suite": {"id": 114882433887}}]
        f4.ci_runs = [{"id": 42404526059, "status": "completed", "check_suite_id": 114882433887,
                       "display_title": "CI code pr=1 base=main sha=a"},
                      {"id": 42406706258, "status": "completed", "check_suite_id": 114887946321,
                       "display_title": "CI edit pr=1 base=main sha=a"}]
        return f4, red4
    f4, red4 = gap_fixture(30)
    sleeps4: list[float] = []

    def swept(s):
        sleeps4.append(s)
        f4.now[0] += s
        f4.checks = f4.checks + [dict(red4, id=128513383466, conclusion="success",
                                      started_at="2026-11-07T20:05:39Z", completed_at="2026-11-07T20:06:15Z")]
    f4.sleep = swept
    out = []
    try:
        f4.watcher(out=out).watch()
    except Abort as e:
        st(f"aborted: {e}", "no abort", "(g4) the settle gap 30 s after the code gate's green is waited on, not REQUIRED RED")
    st(len(sleeps4) == 1 and len(f4.merge_calls) == 1, True,
       "(g4) the settle gap waits one poll, then merges on gate-sweep's swept green")
    f4, _ = gap_fixture(_train().SWEEP_SETTLE_SECONDS + 1)
    out = []
    try:
        f4.watcher(out=out).watch()
        st("no-abort", "abort", "(g4) null: past the bound with no re-run, the red stands")
    except Abort as e:
        st("REQUIRED RED" in str(e) and "gate" in str(e), True, "(g4) null: past the bound, REQUIRED RED")
        st(f4.merge_calls, [], "(g4) null: no merge past the bound")

    # (h) unmergeable: abort.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.mergeable = "CONFLICTING"
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(h) an unmergeable pull request aborts")
    except Abort as e:
        st("not mergeable" in str(e), True, "(h) the mergeable state is named")
        st(f.merge_calls, [], "(h) no merge unmergeable")

    # (i) one instance per pinned head: a second watcher refuses.
    f = Fixture(); cases.append(f); f.set_verdict()
    lockdir = f.root / "state"
    lockdir.mkdir()
    with open(lockdir / f"proof-watch-{PR}-{SHA[:12]}.lock", "a") as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        out = []
        try:
            f.watcher(out=out).watch()
            st("no-abort", "abort", "(i) a second watcher on the same head aborts")
        except Abort as e:
            st("another proof-watch holds" in str(e), True, "(i) the held lock is named")
            st(f.merge_calls, [], "(i) no double merge")

    # (j) the merge path itself fails: abort, nothing logged as merged.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.merge_rc = 1
    f.merge_out = "not clean\n"
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(j) a failed merge hand-off aborts")
    except Abort as e:
        st("failed (rc=1)" in str(e), True, "(j) the merge path's refusal is reported")
        st(not any("PROOF-WATCH MERGE" in ln for ln in out), True,
           "(j) no MERGE line is logged for a merge that did not land")

    # (k) the named check's conclusion is anything but success — skipped,
    # neutral, stale — the same refusal as a failure, never a merge.
    f = Fixture(); cases.append(f); f.set_verdict()
    f.checks[0]["conclusion"] = "skipped"
    out = []
    try:
        f.watcher(out=out).watch()
        st("no-abort", "abort", "(k) a skipped named check aborts")
    except Abort as e:
        st("did not succeed" in str(e), True, "(k) skipped reads as not-succeeded")
        st(f.merge_calls, [], "(k) no merge on a skipped check")

    # (l) a required context still running keeps the watch waiting: no abort
    # and no merge on the first poll, then it merges once the context lands.
    # The stub keeps gate in_progress until the first poll has elapsed, so
    # both reads of a poll (the named check's and required_state's) agree.
    f2 = Fixture(); cases.append(f2); f2.set_verdict()
    orig_run = f2.run
    sleeps: list[float] = []
    f2.sleep = lambda s: sleeps.append(s)

    def run_pending_first(argv, cwd=None):
        s = " ".join(argv)
        if "check-runs" in s and not sleeps:
            return 0, json.dumps({"name": CHECK, "status": "completed",
                                  "conclusion": "success", "started_at": "x"}) + "\n" + \
                json.dumps({"name": "gate", "status": "in_progress",
                            "conclusion": None, "started_at": "y"}) + "\n"
        return orig_run(argv, cwd)

    f2.run = run_pending_first
    out = []
    w2 = f2.watcher(out=out)
    try:
        w2.watch()
    except Abort as e:
        st(f"unexpected abort: {e}", "no abort",
           "(l) the watch merges once the pending context lands")
    st(bool(sleeps) and bool(f2.merge_calls), True,
       "(l) a pending required context waits a poll, then merges when it lands")
    st(all(s == 1.0 for s in sleeps), True, "(l) the wait polls at the configured cadence")

    shutil.rmtree(W, ignore_errors=True)
    H = "a" * 40
    st(parse_verdict(f"Fix review: blocked {H}"), ("blocked", H),
       "parse_verdict: classless blocked verdict reads as blocked")
    st(parse_verdict(f"Fix review: blocked {H} code-defect: bad branch"), ("blocked", H),
       "parse_verdict: classed blocked verdict with digits or hyphen reads as blocked")
    st(parse_verdict(f"Fix review: blocked {H} stray words"), None,
       "parse_verdict: trailing garbage without colon stays unparsed")
    st(parse_verdict_class(f"Fix review: blocked {H} code-defect: bad branch"), ("blocked", H, "code-defect"),
       "parse_verdict_class: returns class word for classed block")
    st(parse_verdict_class(f"Fix review: blocked {H}"), ("blocked", H, ""),
       "parse_verdict_class: returns empty class for classless block")
    st(parse_verdict_class(f"Fix review: merge {H}"), ("merge", H, ""),
       "parse_verdict_class: returns empty class for merge")
    print(f"proof_watch self-test: {n} checks, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
