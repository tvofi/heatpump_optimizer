#!/usr/bin/env python3
"""queue_pre_flight.py -- validate a merge queue's admission preconditions before the train launches.

    python3 tools/audit/seat/queue_pre_flight.py <queue.json> [--repo O/R] [--checkout DIR] [--json]
    python3 tools/audit/seat/queue_pre_flight.py --self-test

The merge train stops at the first admission-time refusal (a missing delivery
row, a verdict that does not carry, a worktree it cannot create), and the
entries behind the refused one idle behind it. This instrument runs the train's
own admission reads BEFORE the train launches -- no CI waits, no pushes -- and
prints one line per queue entry:

    #<pr> PASS
    #<pr> PARK (<step>: <why>)   admission-time: the entry would stop the train;
                                 the wording is the train's own Stop wording
    #<pr> FAIL (<step>: <why>)   a hard defect in the queue file itself (the
                                 verdict is not 40-hex, the pull request is not
                                 open, the. Head cannot be read)

and a summary line `PRE-FLIGHT: <n> entries: <p> PASS, <k> PARK, <f> FAIL`.
Exit 0 only when every entry passed; `--json` prints the same rows as one
object for a calling seat.

THE CHECKS ARE THE TRAIN'S OWN, NOT NEW ONES -- each either delegates to
merge_train.py's method or repeats one admission read of `one`/`admit`, in the
train's order:

  queue      is_sha on the verdict (the train's `queue` stop);
  head       the pull request is open and its head reads (the train reads the.
             Head at step 1; a closed pull request is a defect the queue file
             carries, so FAIL, not PARK);
  bot tip    `Train.bot_tip` -- a GITHUB_TOKEN tip's pull_request runs are held
             action_required, so until one is approved the. Head can settle
             green and unmergeable; the train cures it by an App push (its
             recarry) (R9-RC-AUTOFIX-GOVERNANCE). The train's
             own `--pre-flight` passes it (`bot_cured`): the batch routes it
             serial, where its recarry once main moved is that push;
  carry      `app_approve.sh --carry <verdict> <head>`, the train's own step 3 /
             batch-admit read: skipped when the. Head is still the verdict;
  row        the three-dot diff carries `dev/programme/delivery/<pr>.md` (the
             batch-admit row stop);
  row stale  the row's own status line says the pull request is open
             (R9-ROW-STALE: a row left saying merged under an open pull
             request is stale, and the orchestrator re-cuts it);
  worktree   the branch is not checked out in another worktree of <checkout>,
             which would refuse the train's `git worktree add -B` (recarry);
             the holder's path is reported so the queue entry can. Be re-pointed;
             passed under the train's `--free-holders` when `Train.freeable`
             clears the holder (clean, at origin/<branch> or an ancestor of it),
             which it detaches;
  policy     `Train.policy_gate`, the train's step-5 / batch-admission early
             refusal, verbatim;
  budget     `Train.raise_hold`, the train's approve-step reading, verbatim: a
             budget RAISE (budget_raise_gate's `raises_between` from the merge
             base, never a `*_budgets.json` path) lands only under the owner's
             approval at the. Head as the gate's `decide` judges it -- the
             body's raise justification included, its mandate judged at this
             read --. So a head that only gains budget rows (#2401) passes with
             no owner review, and what PARKs here is what approve stops.
  findings   every finding item the body and its `Fix review:` verdicts record
             names a valid destination (`Carry:`, finding-propagation.md), read
             by tools/audit/carry_audit.py against origin/main's roster; an
             O-brief is checked in $HPO_BRIEFS_DIR when set. This is where a
             verdict's non-blocking notes are read before they merge unowned.

`--checkout` names the checkout the train will run from (default: this tree's
root), because the worktree namespace it competes with is that checkout's.
Reads only: the instrument fetches, calls `gh` read APIs and runs the carry
comparison; it never pushes, approves, comments or merges.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

import merge_train as mt  # noqa: E402  (same directory; the train's own words)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import carry_audit as ca  # noqa: E402  (tools/audit/: the one parser of `Carry:`)

# The one status line a delivery row carries while its pull request is open
# (record_row.py writes `— **open**,` / `— **merged `<sha7>`**,`).
ROW_STATUS = re.compile(r"— \*\*([^*]+)\*\*")


class PreFlight:
    """One queue read through the train's own admission methods."""

    def __init__(self, repo: str, train: "mt.Train | None" = None,
                 checkout: Path = ROOT, bot_cured: bool = False,
                 free_holders: bool = False, dests: "ca.Dests | None" = None) -> None:
        self.repo = repo
        self.dests = dests  # carry_audit's destinations as given (a fixture's); else read per pull request
        self.checkout = checkout
        # The train's own pre-flight (`merge_train.py --pre-flight`) passes
        # what it now cures itself: a bot tip (batch routes it serial, whose
        # recarry is the App push) and, under its --free-holders, a holder
        # `Train.freeable` clears. Standalone, both PARK as before.
        self.bot_cured, self.free_holders = bot_cured, free_holders
        self._tmp = tempfile.TemporaryDirectory()
        self.t = train or mt.Train(repo, Path(self._tmp.name), None, "", (), 1)

    def entry(self, item: dict) -> "tuple[str, str, str]":
        """(PASS | PARK | FAIL, step, why) for one queue entry, first refusal
        in the train's admission order; PASS carries empty step and why."""
        pr, v = item.get("pr"), item.get("verdict", "")
        try:
            pr = int(pr)
        except (TypeError, ValueError):
            return "FAIL", "queue", f"pr '{pr}' is not a number"
        if not mt.is_sha(v):
            return "FAIL", "queue", f"verdict '{v}' is not a 40-hex sha"
        code, o = self.t.run(["gh", "pr", "view", str(pr), "--repo", self.repo,
                              "--json", "state,headRefOid,headRefName"])
        pv: dict = {}
        if not code:
            try:
                pv = json.loads(o)
            except ValueError:
                code = 1
        if code or not isinstance(pv, dict):
            return "FAIL", "head", f"could not read the pull request: {o.strip()[-160:]}"
        if pv.get("state") != "OPEN":
            return "FAIL", "head", f"#{pr} is {pv.get('state')}, not open"
        h = pv.get("headRefOid") or ""
        if not mt.is_sha(h):
            return "FAIL", "head", f"could not read the head: {str(h)[:120]}"
        try:
            bot = self.t.bot_tip(h)  # the batch admits through the same read; a
        except mt.Stop as s:         # batch never recarries, so only an App push cures it
            return "PARK", s.step, s.why
        if bot and not self.bot_cured:
            s = self.t.bot_refusal(pr, h, bot)
            return "PARK", s.step, s.why
        if h != v:
            o = self.t.run(["bash", mt.tool("app_approve"), "--carry", v, h])[1]
            if "CARRY: yes" not in o:
                return "PARK", "carry", (o.strip().splitlines() or ["(no output)"])[-1][:200]
        try:  # the train's own checked fetch: a head absent here is not a missing merge base
            self.t.fetch_head(pr, h)
        except mt.Stop as s:
            return "PARK", s.step, s.why
        code, base = self.t.run(["git", "merge-base", "origin/main", h])
        if code or not mt.is_sha(base.strip()):
            return "PARK", "files", "git merge-base failed: " + base.strip()[-160:]
        # --no-renames: the train's own read (a rename lists both paths).
        code, out = self.t.run(["git", "diff", "--no-renames", "--name-only", base.strip(), h])
        if code:
            return "PARK", "files", "git diff failed: " + out.strip()[-160:]
        files = out.split()
        row = f"{mt.ROW_DIR}/{pr}.md"
        if row not in files:
            return "PARK", "row", f"#{pr} has no {row} in the three-dot diff"
        if stale := self.row_stale(pr, h, row):
            return "PARK", "row", stale
        branch = item.get("branch") or pv.get("headRefName") or ""
        if holder := self.worktree_holder(branch):
            return "PARK", "recarry", holder
        try:
            # The batch's early refusal as admission reaches it: policy_gate after
            # policy_approve, the approval the train's --mandate posts judged unposted.
            self.t.policy_admits(pr, h, item, files)
        except mt.Stop as s:
            return "PARK", s.step, s.why
        try:
            _raises, held, why = self.t.raise_hold(pr, h, files)  # approve's own reading, verbatim
        except mt.Stop as s:
            return "PARK", s.step, s.why
        if not held:
            return "PARK", "approve", why
        if why := self.findings_gate(pr, h):
            return "PARK", "findings", why
        return "PASS", "", ""

    def findings_gate(self, pr: int, head: str = "") -> str:
        """'' when every finding item of the body and its `Fix review:`
        verdicts is routed to a valid destination (carry_audit.audit), else
        the refusal naming the count and the first item. Fail-closed: a body,
        comment or roster read that fails refuses."""
        code, body = self.t.run(["gh", "api", f"repos/{self.repo}/pulls/{pr}", "--jq", '.body // ""'])
        if code:
            return f"the body could not be read: {body.strip()[-160:]}"
        code, comments, why = self.t.pages(f"repos/{self.repo}/issues/{pr}/comments")
        if code:
            return f"the comments could not be read: {why.strip()[-160:]}"
        if not ca.finding_rows(body, comments)[0]:
            return ""  # nothing to route: the roster is not read
        try:
            # Read per pull request, never one set for the train: a head's own new carry file routes
            # its `#N` (P43, #2675); an injected set (the self-test's) is used as given.
            dests = self.dests or ca.load_dests(self.checkout, "origin/main", issue_state=self.issue_state,
                                                extra_ref=head or None)
        except (ca.roster_lib.RosterNotFound, ValueError) as e:
            return f"the roster could not be read: {str(e)[:160]}"
        bad = [r for r in ca.audit(body, comments, dests)["rows"] if r["status"] != "routed"]
        if not bad:
            return ""
        r = bad[0]
        what = "; ".join(r["bad"]) if r["status"] == "bad" else re.sub(r"\s+", " ", r["text"])[:100]
        return (f"{len(bad)} finding item(s) with no valid `Carry:` (carry_audit.py pr {pr}); first: "
                f"{r['where']} item {r['id']} ({r['status']}): {what}")

    def issue_state(self, n: int) -> "str | None":
        code, o = self.t.run(["gh", "api", f"repos/{self.repo}/issues/{n}", "--jq", ".state"])
        return o.strip() or None if not code else None

    def row_stale(self, pr: int, h: str, row: str) -> str:
        """R9-ROW-STALE: '' when the row's status line agrees with the open
        pull request, else the reason it is stale."""
        code, o = self.t.run(["git", "show", f"{h}:{row}"])
        if code:
            return f"the delivery row could not be read at the head: {o.strip()[-120:]}"
        m = ROW_STATUS.search(o)
        if not m:
            return "the delivery row carries no — **status** field"
        if m.group(1).strip() != "open":
            return (f"the delivery row reads **{m.group(1).strip()}**, the pull request is "
                    "open (R9-ROW-STALE: re-cut the row before the train admits it)")
        return ""

    def worktree_holder(self, branch: str) -> str:
        """'' when no worktree of <checkout> holds <branch>, else the refusal
        naming the holder's path."""
        if not branch:
            return ""
        code, o = self.t.run(["git", "-C", str(self.checkout),
                              "worktree", "list", "--porcelain"])
        if code:
            return (f"the worktree list at {self.checkout} could not be read: "
                    f"{o.strip()[-120:]}")
        holder, held = "", None
        for line in o.splitlines():
            if line.startswith("worktree "):
                holder = line[len("worktree "):]
            elif line.startswith("branch refs/heads/") and line[len("branch refs/heads/"):] == branch:
                held = holder
        if held is not None and not (self.free_holders and self.t.freeable(held, branch) is None):
            return (f"{branch} is already checked out at {held}; the train's "
                    "`git worktree add -B` would refuse it -- re-point the "
                    "queue entry's worktree")
        return ""


def run_queue(pf: PreFlight, queue: "list[dict]") -> "tuple[list[dict], bool]":
    """Print one line per entry and the summary; (rows, all-passed)."""
    rows: "list[dict]" = []
    for item in queue:
        status, step, why = pf.entry(item)
        pr = item.get("pr")
        print(f"#{pr} {status}" + (f" ({step}: {why})" if step else ""))
        rows.append({"pr": pr, "status": status, "step": step, "reason": why})
    n = len(rows)
    p = sum(r["status"] == "PASS" for r in rows)
    k = sum(r["status"] == "PARK" for r in rows)
    f = sum(r["status"] == "FAIL" for r in rows)
    print(f"PRE-FLIGHT: {n} entries: {p} PASS, {k} PARK, {f} FAIL")
    return rows, n > 0 and p == n


def main(argv: "list[str]") -> int:
    if argv[:1] == ["--self-test"]:
        return _self_test()
    p = argparse.ArgumentParser(prog="queue_pre_flight.py")
    p.add_argument("queue")
    p.add_argument("--repo", default="tvofi/heatpump_optimizer")
    p.add_argument("--checkout", default=str(ROOT),
                   help="the checkout the train will run from; its worktree "
                        "list is the one the train's worktree add competes with")
    p.add_argument("--json", action="store_true", dest="as_json")
    a = p.parse_args(argv)
    queue = json.loads(Path(a.queue).read_text())
    pf = PreFlight(a.repo, checkout=Path(a.checkout))
    rows, clean = run_queue(pf, queue)
    if a.as_json:
        print(json.dumps({"repo": a.repo, "entries": rows,
                          "all_pass": clean}))
    return 0 if clean else 1


def _self_test() -> int:
    passed = failed = 0
    H0, H1 = "a" * 40, "b" * 40
    ROW = f"{mt.ROW_DIR}/7.md"

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + bool(cond), failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    def fake(world: dict):
        def run(argv, cwd=None, stdin=None):
            a = " ".join(argv)
            world.setdefault("calls", []).append(a)
            got = mt.budget_fixture(world.get("budgets"), argv, "e" * 40)
            if got is not None:
                return got
            if argv[:3] == ["gh", "pr", "view"] and "body" in argv:  # the raise justification's read
                world.setdefault("body_reads", []).append(argv)
                return (1, "gh: HTTP 502") if world.get("body_fail") else (0, world.get("pr_body", ""))
            if argv[:3] == ["gh", "pr", "view"]:
                world["pr_reads"] = world.get("pr_reads", 0) + 1
                if world.get("pr_read_breaks"):
                    return 1, "gh: HTTP 500"
                if world.get("pr_read_transient", 0) >= world["pr_reads"]:
                    return 1, 'Post "https://api.github.com/graphql": net/http: TLS handshake timeout'
                if world.get("pr_read_404"):
                    return 1, "HTTP 404: Not Found (https://api.github.com/graphql)"
                return 0, json.dumps({"state": world.get("pr_state", "OPEN"),
                                      "headRefOid": world.get("pr_head", H0),
                                      "headRefName": world.get("pr_branch", "fix/x")})
            if argv[:2] == ["gh", "api"] and "/commits/" in a:
                sha = a.split("/commits/")[1].split(" ")[0]
                tip = world.get("bot_tips", {}).get(sha)
                if tip is not None:
                    return 0, f"github-actions[bot]\t{tip}"
                if world.get("bot_read_breaks"):
                    return 1, "gh: HTTP 502"
                return 0, f"tvofi\tfix: x ({sha[:7]})"
            if "--carry" in a:
                return 0, world.get("carry", "CARRY: yes only automatic merges")
            if argv[:2] == ["git", "fetch"]:
                if world.get("origin_lacks") or (world.get("sha_unadvertised") and "refs/pull/" not in a):
                    return 128, "fatal: couldn't find remote ref"
                world["fetched"] = True
                return 0, ""
            if "--is-ancestor" in argv:  # Train.freeable's P184 read: is the holder's HEAD inside origin/<br>
                return (0 if world.get("behind") else 1), ""
            if "merge-base" in argv:
                if world.get("absent") and not world.get("fetched"):  # the head is not in this clone yet
                    return 128, f"fatal: Not a valid commit name {argv[-1]}"
                if world.get("no_base"):
                    return 1, "fatal: no merge base"
                return 0, "e" * 40
            if "--no-renames" in argv and "--name-only" in argv:
                if world.get("diff_fail"):
                    return 1, "fatal: bad object"
                return 0, "\n".join(world.get("files", ["custom_components/x.py", ROW]))
            if argv[:2] == ["git", "show"]:
                return 0, world.get("row_text", f"- [#7](https://example.test/7) — **open**, t")
            if "status" in argv and "--porcelain" in argv:  # Train.freeable's reads
                return 0, world.get("holder_status", "")
            if argv[:2] == ["git", "hash-object"] or (argv[:2] == ["git", "rev-parse"] and argv[2].startswith("origin/main:")):
                return 0, "b" * 40  # `Train.outside_is_mains`: this checkout's copy is main's blob
            if argv[:3] == ["git", "-C", "/somewhere/wt"] and "rev-parse" in argv:
                return 0, "1" * 40
            if argv[:2] == ["git", "rev-parse"]:
                return 0, world.get("origin_tip", "1" * 40)
            if "worktree" in argv and "--porcelain" in argv:
                if world.get("wt_fail"):
                    return 1, "fatal: not a git repository"
                return 0, world.get("worktrees", "")
            if "--corpus-filter" in argv:
                return 0, "\n".join(f for f in (stdin or "").split()
                                    if f in ("CLAUDE.md", "AGENTS.md",
                                             "dev/governance/roles/fixer.md"))
            if argv[:2] == ["gh", "api"] and "/reviews" in a:
                if world.get("reviews_fail"):
                    return 1, "gh: HTTP 403"
                return 0, mt._jl(world.get("reviews", []))
            if argv[:2] == ["gh", "api"] and "/issues/comments/" in a:
                return (0, json.dumps(world["mandate"])) if world.get("mandate") \
                    else (1, "gh: Not Found (HTTP 404)")
            if argv[:2] == ["gh", "api"] and any(f"/issues/{n}/comments" in a for n in mt._mandate_gate().RECORD_ISSUES):
                # every record issue is read; the fixture's thread is #201's
                return 0, mt._jl(world.get("thread", []) if "/issues/201/" in a else [])
            if argv[:2] == ["gh", "api"] and "/issues/7/comments" in a:
                if world.get("comments_fail"):
                    return 1, "gh: HTTP 502"
                return 0, mt._jl(world.get("comments", []))
            if argv[:2] == ["gh", "api"] and a.endswith("/pulls/7 --jq .body // \"\""):
                return 0, world.get("body", "")
            if argv == ["gh", "api", "repos/o/r/pulls/7"]:
                # `Train.fork_head`'s read, which `policy_approval_due` makes before any approval is
                # due (decision 0017): a branch of ours unless the case names another head repository.
                if world.get("pull_fail"):
                    return 1, "gh: HTTP 502"
                return 0, json.dumps({"number": 7, "head": {"ref": "fix/x", "repo": {
                    "full_name": world.get("head_repo", "o/r")}}, "base": {"ref": "main", "repo": {"full_name": "o/r"}}})
            if argv[:3] == ["gh", "api", "user"]:  # the acting account `policy_approval_due` reads: the owner's
                return 0, mt._mandate_gate().OWNER_LOGIN
            return 0, ""
        return run

    _g, owner_review, mandate, revoke = mt.policy_fixture_builders()
    NOW = datetime.datetime.now(datetime.timezone.utc)

    def go(world: "dict | None" = None, verdict: str = H0, **opts) -> "tuple[str, str, str]":
        w = {} if world is None else world  # the caller's own dict: a read the fake records is visible to it
        train_mandate = opts.pop("train_mandate", None)  # the train's --mandate, as train.sh passes it
        with tempfile.TemporaryDirectory() as d:
            opts.setdefault("dests", ca.Dests({"groups": [
                {"group": "R10-LIVE", "issues": [], "fixes": [], "resume": {"stage": "planned"}},
                {"group": "R10-OVER", "issues": [], "fixes": [], "resume": {"stage": "done"}}]}, set()))
            # sleep: a broken read's `gh: HTTP 502` is transient, so the train's
            # read retry settles 5/15/45 s before it answers the failure here.
            pf = PreFlight("o/r", train=mt.Train("o/r", Path(d), train_mandate, "", (), 1,
                                                 run=fake(w), sleep=lambda s: None),
                           checkout=Path(d), **opts)
            return pf.entry({"pr": 7, "verdict": verdict, "branch": "fix/x"})

    check("null control: an open, verdicted, rowed, non-policy entry passes",
          go() == ("PASS", "", ""))
    _w = {"absent": True}
    check("D pre-flight: a head absent from this clone and present at origin is fetched first and passes "
          "(it read `PARK files`, a missing merge base, unfetched)", go(_w) == ("PASS", "", "") and _w.get("fetched"))
    _w = {"absent": True, "sha_unadvertised": True}
    _plain = {}
    check("D pre-flight: a head origin serves only under refs/pull/<pr>/head (a fork's) is fetched there and "
          "passes; null: a head the sha fetch lands reads no pull ref at all",
          go(_w) == ("PASS", "", "") and any("refs/pull/7/head" in c for c in _w["calls"])
          and go(_plain) == ("PASS", "", "") and not any("refs/pull/" in c for c in _plain["calls"]))
    _w = {"absent": True, "origin_lacks": True}
    check("D pre-flight null: a head absent at origin too still parks, on the head it could not fetch",
          go(_w)[:2] == ("PARK", "head") and "could not fetch #7's head" in go(_w)[2])
    check("a verdict that is not 40-hex is a FAIL, the train's queue wording",
          go(verdict="xyz") == ("FAIL", "queue", "verdict 'xyz' is not a 40-hex sha"))
    check("a pull request that is not open is a FAIL",
          go({"pr_state": "MERGED"})[:2] == ("FAIL", "head")
          and "MERGED" in go({"pr_state": "MERGED"})[2])
    check("an unreadable pull request is a FAIL",
          go({"pr_read_breaks": True})[:2] == ("FAIL", "head"))
    _w = {"pr_read_transient": 1}
    check("its reads are the train's, under the read retry: a transport error on the pull request's "
          "read, then the answer, passes after exactly 2 reads (R10-FLY-GH-READ-RETRY)",
          go(_w) == ("PASS", "", "") and _w["pr_reads"] == 2)
    _w = {"pr_read_404": True}
    check("and a 404 on it is a FAIL after exactly 1 read (no retry masks a refusal)",
          go(_w)[:2] == ("FAIL", "head") and _w["pr_reads"] == 1)
    check("a verdict that does not carry to the head PARKs with the carry line",
          go({"pr_head": H1, "carry": "CARRY: no c1 -> c2: a commit of the branch's own"})[:2] == ("PARK", "carry")
          and "branch's own" in go({"pr_head": H1, "carry": "CARRY: no c1 -> c2: a commit of the branch's own"})[2])
    check("a carried head behind the verdict passes (the carry pass arm)",
          go({"pr_head": H1, "carry": "CARRY: yes only automatic merges"}) == ("PASS", "", ""))
    check("a head whose tip is a GITHUB_TOKEN push PARKs for recarry",
          go({"bot_tips": {H0: "ci: pin killed mutants"}})[:2] == ("PARK", "ci")
          and "GITHUB_TOKEN" in go({"bot_tips": {H0: "ci: pin killed mutants"}})[2])
    check("a head whose author cannot be read PARKs, named as unreadable",
          go({"bot_read_breaks": True})[:2] == ("PARK", "ci") and "could not be read" in go({"bot_read_breaks": True})[2])
    check(f"a pull request with no {ROW} row PARKs, the train's row wording",
          go({"files": ["custom_components/x.py"]})[:2] == ("PARK", "row")
          and ROW in go({"files": ["custom_components/x.py"]})[2])
    check("a row left saying merged under an open pull request PARKs (R9-ROW-STALE)",
          go({"row_text": "- [#7](https://example.test/7) — **merged `abc1234`**, t"})[:2] == ("PARK", "row")
          and "R9-ROW-STALE" in go({"row_text": "- [#7](https://example.test/7) — **merged `abc1234`**, t"})[2])
    check("a row with no status line PARKs",
          go({"row_text": "- [#7](https://example.test/7) t"})[:2] == ("PARK", "row"))
    check("a branch held by another worktree PARKs with the holder's path",
          go({"worktrees": f"worktree /somewhere/wt\nHEAD {H1}\nbranch refs/heads/fix/x\n\n"})[:2] == ("PARK", "recarry")
          and "/somewhere/wt" in go({"worktrees": f"worktree /somewhere/wt\nHEAD {H1}\nbranch refs/heads/fix/x\n\n"})[2])
    BOTW = {"bot_tips": {H0: "ci: pin killed mutants"}}
    check("the train's own pre-flight (bot_cured) passes a bot tip: the train cures it by its recarry",
          go(BOTW, bot_cured=True) == ("PASS", "", ""))
    HELD = {"worktrees": f"worktree /somewhere/wt\nHEAD {'1' * 40}\nbranch refs/heads/fix/x\n\n"}
    check("under the train's --free-holders a clean holder at origin/<branch> passes (the train detaches it)",
          go(HELD, free_holders=True) == ("PASS", "", ""))
    check("... a dirty holder still PARKs under --free-holders",
          go({**HELD, "holder_status": "?? note.md\n"}, free_holders=True)[:2] == ("PARK", "recarry"))
    check("... and one whose HEAD is not origin/<branch> still PARKs (unpushed work)",
          go({**HELD, "origin_tip": "2" * 40}, free_holders=True)[:2] == ("PARK", "recarry"))
    # P184 (s41 refused 45d08312, an ancestor of origin's 8a133f39): a clean
    # holder BEHIND origin/<branch> loses nothing, so it passes; the arm above
    # (HEAD 1.., origin 2.., not an ancestor) is its parking twin.
    check("... and one whose HEAD is an ancestor of origin/<branch> passes (P184: nothing origin lacks)",
          go({**HELD, "origin_tip": "2" * 40, "behind": True}, free_holders=True) == ("PASS", "", ""))
    check("a worktree list that cannot be read PARKS, named as unreadable",
          go({"wt_fail": True})[:2] == ("PARK", "recarry"))
    POL = {"files": ["custom_components/x.py", ROW, "dev/governance/roles/fixer.md"]}
    check("a policy head whose owner approval at this head cites a mandate in force passes",
          go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW)}) == ("PASS", "", ""))
    check("a policy head with no mandate citation PARKs with the train's policy wording",
          go({**POL, "reviews": [owner_review(H0, NOW, cite=False)], "mandate": mandate(NOW)})[:2] == ("PARK", "policy")
          and "cites no mandate" in go({**POL, "reviews": [owner_review(H0, NOW, cite=False)], "mandate": mandate(NOW)})[2])
    check("a policy head with no owner review at its head PARKs, named as the review",
          go({**POL, "reviews": [], "mandate": mandate(NOW)})[:2] == ("PARK", "policy")
          and "no decisive review" in go({**POL, "reviews": [], "mandate": mandate(NOW)})[2])
    check("a policy head whose mandate was revoked PARKS, named as revoked",
          go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW),
              "thread": [revoke()]})[:2] == ("PARK", "policy"))
    # R10-HOTFIX-TRAIN-POLICY-MANDATE (#3366): the train's own pre-flight ran
    # policy_gate before any policy_approve, so a policy head the train posts the
    # citing. Approval for under its --mandate PARKED on "no decisive review", and
    # the re-add's re-run (`preflight_entry`) refused it again at the same verdict.
    # The pre-flight judges the head with the approval the train would post.
    MANDATED = {**POL, "reviews": [], "mandate": mandate(NOW)}
    check("a policy head with no review yet passes under the train's --mandate in force for policy "
          "merging (the approval policy_approve posts, judged by policy_gate)",
          go(dict(MANDATED), train_mandate=str(mt.MID)) == ("PASS", "", ""))
    _w = dict(MANDATED)
    go(_w, train_mandate=str(mt.MID))
    check("... and the pre-flight posts nothing: it stays a read",
          not any("pr review" in c for c in _w.get("calls", [])))
    check("null control: the same head with no --mandate still PARKs on the review",
          go(dict(MANDATED))[:2] == ("PARK", "policy")
          and "no decisive review" in go(dict(MANDATED))[2])
    check("null control: under a --mandate tvofi revoked it still PARKs, named as revoked",
          go({**MANDATED, "thread": [revoke()]}, train_mandate=str(mt.MID))[:2] == ("PARK", "policy")
          and "revoked" in go({**MANDATED, "thread": [revoke()]}, train_mandate=str(mt.MID))[2])
    check("null control: under a --mandate whose scope does not cover policy merging it still PARKs",
          go({**MANDATED, "mandate": mandate(NOW, scope="code-owned")}, train_mandate=str(mt.MID))[:2]
          == ("PARK", "policy"))
    check("null control: under an expired --mandate it still PARKs",
          go({**MANDATED, "mandate": mandate(NOW, from_min=-120, until_min=-1)},
             train_mandate=str(mt.MID))[:2] == ("PARK", "policy"))
    check("an owner CHANGES_REQUESTED at the head still PARKs under the --mandate (a mandated "
          "approval does not override it: policy_gate's own judgement, with the posted one added)",
          go({**MANDATED, "reviews": [dict(owner_review(H0, NOW, cite=False, state="CHANGES_REQUESTED"))]},
             train_mandate=str(mt.MID))[:2] == ("PARK", "policy"))

    def due(world: dict) -> "int | None":
        """The mandate id policy_approve would post under in <world>, under --mandate MID."""
        with tempfile.TemporaryDirectory() as d:
            t = mt.Train("o/r", Path(d), str(mt.MID), "", (), 1, run=fake(world), sleep=lambda s: None)
            return t.policy_approval_due(7, H0, MANDATED["files"])[0]
    check("policy_approval_due names the mandate in force for policy merging; revoked, expired or "
          "scope code-owned it names none (the one decision the post and the pre-flight share)",
          due(dict(MANDATED)) == mt.MID and due({**MANDATED, "thread": [revoke()]}) is None
          and due({**MANDATED, "mandate": mandate(NOW, from_min=-120, until_min=-1)}) is None
          and due({**MANDATED, "mandate": mandate(NOW, scope="code-owned")}) is None)
    # Decision 0017: the --mandate posts no approval on a cross-repository head, and a head the
    # pulls API does not answer for is never taken for ours. The pulls read is `Train.fork_head`'s,
    # through the real tools/pr/outside.py; every row above answers it as a branch of ours.
    FORK = {**MANDATED, "head_repo": "contributor/r"}
    check("a cross-repository policy head under the --mandate PARKs on the review, named as a head "
          "the train posts no approval on (null control: the same world as a branch of ours passes, above)",
          go(dict(FORK), train_mandate=str(mt.MID))[:2] == ("PARK", "policy")
          and "the head is cross-repository" in go(dict(FORK), train_mandate=str(mt.MID))[2])
    check("... and policy_approval_due names no mandate for it",
          due(dict(FORK)) is None)
    check("a policy head whose pull request the pulls API does not answer for PARKs at `outside` under "
          "the --mandate: an unread head is never taken for ours",
          go({**MANDATED, "pull_fail": True}, train_mandate=str(mt.MID))[:2] == ("PARK", "outside")
          and "never taken for ours" in go({**MANDATED, "pull_fail": True}, train_mandate=str(mt.MID))[2])
    _w = dict(POL)
    go(_w)
    check("null control: with no --mandate the pulls object is not read at all",
          not any(c == "gh api repos/o/r/pulls/7" for c in _w.get("calls", [])))
    # The train judges a mandated raise's body against the gate's measured score (a scorer
    # run on a worktree); the world here answers with the one line JUSTIFIED_BODY names.
    mt.Train._measured_score = lambda self, g, h: "Architecture score: dS +0.4000 IMPROVES"
    BUD = {"files": ["tests/structure_budgets.json", ROW], "budgets": mt.RAISE_FIXTURE,
           "pr_body": mt.JUSTIFIED_BODY}
    check("a budget raise whose owner approval cites an in-force mandate, its body justified, passes",
          go({**BUD, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW)}) == ("PASS", "", ""))
    check("a budget raise without the owner's review at its head PARKS, named as the raise with the gate's why",
          go({**BUD, "reviews": [], "mandate": mandate(NOW)})[:2] == ("PARK", "approve")
          and "a raise is the owner's" in go({**BUD, "reviews": [], "mandate": mandate(NOW)})[2]
          and "no decisive review by" in go({**BUD, "reviews": [], "mandate": mandate(NOW)})[2])
    check("a budget raise whose mandate was revoked PARKS",
          go({**BUD, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW),
              "thread": [revoke()]})[:2] == ("PARK", "approve"))
    check("a budget raise whose reviews cannot be read PARKS, fail-closed",
          go({**BUD, "reviews_fail": True, "mandate": mandate(NOW)})[:2] == ("PARK", "approve"))
    # R10-TRAIN-RAISE-HOLD: pre-flight is the train's own raise_hold, so it
    # admits exactly what approve lands -- before it, pre-flight read approval().
    # Without the justification and PASSED what approve stopped, and both
    # keyed on the path, so #2401 (new rows only) PARKED with no raise in it.
    DEF = {**BUD, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW),
           "pr_body": "## Summary\n\n## Raise justification\n\nWe need it.\n"}
    got = go(DEF)
    check("a planted raise whose mandated approval sits at the head but whose body is deficient "
          "PARKS, naming both missing lines (approve's own Stop)",
          got[:2] == ("PARK", "approve") and "`Payments tried:`" in got[2]
          and "`Architecture score: dS`" in got[2])
    NEWW = {"files": ["tests/ci_budgets.json", ROW], "budgets": mt.NEW_ROWS_FIXTURE, "reviews": []}
    check("#2401's shape: a budget file that only gains rows passes with no owner review",
          go(NEWW) == ("PASS", "", ""))
    w = {**NEWW, "body_fail": True}
    check("... and reads no body: the justification is read on the raise branch only",
          go(w) == ("PASS", "", "") and not w.get("body_reads"))
    check("a planted raise whose body cannot be read PARKS, fail-closed",
          go({**BUD, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW),
              "body_fail": True})[:2] == ("PARK", "approve"))
    FR = "## Head\n\nx\n\n## Friction\n\n- fixer.md: unclear: a disposition pins nothing."
    check("a body whose Friction finding names no destination PARKs on findings",
          go({"body": FR})[:2] == ("PARK", "findings") and "unrouted" in go({"body": FR})[2])
    check("... the same body with `Carry:` to a live group passes (null control)",
          go({"body": FR + " Carry: R10-LIVE"}) == ("PASS", "", ""))
    check("... and with `Carry:` to a done group PARKs, naming it",
          go({"body": FR + " Carry: R10-OVER"})[:2] == ("PARK", "findings")
          and "R10-OVER is done" in go({"body": FR + " Carry: R10-OVER"})[2])
    NOTE = [{"id": 9, "body": "Fix review: merge " + H0 + "\n\nNon-blocking observation: x re-books."}]
    check("a verdict's non-blocking note with no destination PARKs on findings",
          go({"comments": NOTE})[:2] == ("PARK", "findings") and "review 9" in go({"comments": NOTE})[2])
    check("comments that cannot be read PARK, fail-closed",
          go({"comments_fail": True})[:2] == ("PARK", "findings"))
    # P43: with no injected set, each pull request's destinations are read with its head as the
    # extra ref (its own new carry file), never one set cached for the train.
    seen, real = [], ca.load_dests
    ca.load_dests = lambda *a, **k: seen.append(k.get("extra_ref")) or ca.Dests(
        {"groups": [{"group": "R10-LIVE", "issues": [], "fixes": [], "resume": {"stage": "planned"}}]}, set())
    try:
        go({"body": FR + " Carry: R10-LIVE"}, dests=None)
        go({"body": FR + " Carry: R10-LIVE", "pr_head": H1}, dests=None)
    finally:
        ca.load_dests = real
    check("P43: the destinations are read per pull request, with its head as the extra ref", seen == [H0, H1])
    check("a merge base that cannot be read PARKS, named as the failure",
          go({"no_base": True})[:2] == ("PARK", "files"))
    check("a diff that cannot be read PARKS, named as the failure",
          go({"diff_fail": True})[:2] == ("PARK", "files"))

    # The queue loop and its output contract, over a stubbed PreFlight.
    class Stub(PreFlight):
        def __init__(self, results: "list[tuple[str, str, str]]") -> None:
            self.results = results

        def entry(self, item):
            return self.results.pop(0)

    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rows, clean = run_queue(Stub([("PASS", "", ""), ("PARK", "row", "x"), ("FAIL", "head", "y")]),
                                [{"pr": 7}, {"pr": 8}, {"pr": 9}])
    text = buf.getvalue()
    check("the queue prints one line per entry and the summary, and is not clean",
          rows[1]["status"] == "PARK" and rows[2]["status"] == "FAIL"
          and "#8 PARK (row: x)" in text and "#9 FAIL (head: y)" in text
          and "PRE-FLIGHT: 3 entries: 1 PASS, 1 PARK, 1 FAIL" in text
          and clean is False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rows, clean = run_queue(Stub([("PASS", "", "")]), [{"pr": 7}])
    check("an all-PASS queue is clean (the summary's null control)",
          clean is True and "PRE-FLIGHT: 1 entries: 1 PASS, 0 PARK, 0 FAIL" in buf.getvalue())

    # The file this instrument delegates to is the tree's own train.
    check("the train this instrument mirrors is in the tree",
          (ROOT / "tools/audit/seat/merge_train.py").is_file())
    check(f"the delivery-row directory the train requires, {mt.ROW_DIR}/, is in the tree",
          (ROOT / mt.ROW_DIR).is_dir())
    check("the mandate reader the budget arm reads is in the tree",
          any((ROOT / c).is_file() for c in mt.GATE_PATHS))

    print(f"queue_pre_flight self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
