#!/usr/bin/env python3
"""Which session wrote a commit, and which one reviewed it (R13-GATE-writer-reviewer, step 1b).

    seats.py me                     this seat's hash, for the verdict's `Seat:` line; an error without a session id
    seats.py name <base>            `<base> <hash>`, the git name of this seat; <base> alone without a session id
    seats.py ask <pr>...            one `SEATS <pr> <answer>: <why>` line per pull request
    seats.py report --since <time>  (2027-01-31T09:00Z) every pull request merged to origin/main since then, and the totals
    seats.py --self-test

The hash is the first 12 hex digits of sha256 over the session's id without `cse_` or `session_`:
dispatch/q12-claim's claim.sh writes the same one. It hashes a random id and names no person.
`.claude/hooks/session-start.sh` puts it behind the seat's git name, `hpo-fixer 0123456789ab`.
The seat tools that commit under a fixed name, and the hook, ask `name` through tools/audit/seat/seat_name.sh, which
gives the plain base when this program gives nothing. The base name is never compared.

Answers, the first that fits:
    none      no merge verdict
    same      a session that wrote a commit also reviewed
    missing   a commit, or a verdict the head rests on, names no session
    helper    the only reviewers that also wrote call themselves a helper of that session
    pass      writers and reviewers are different sessions, or only bots wrote
`unread` is a failed read, never a pass. `report` has two more: `fork`, a contributor's pull request,
and `older`, one whose every commit was made in a checkout without this file.

It counts; nothing calls it to refuse. The merge seat reads `report` once a day. The orchestrator ends the count
in one line on #3394 quoting it: 48 hours and 20 merges with 0 `missing`, `none` and `unread`, every `same`
explained by number. Otherwise the cause is repaired and the time starts again. `helper` does not hold up the end.
It catches a mistake, not a seat that lies about its session.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import http.client
import os
import re
import string
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))                      # -I drops the script's directory

import ghapi  # noqa: E402

ROOT = HERE.parent.parent
REPO = "tvofi/heatpump_optimizer"
MARKER = "tools/ci/seats.py"                        # a tree without it was checked out without the hook's name lines
APPROVER = ("hpo-approver[bot]", 330097732)         # tools/pr/app_approve.sh owns it; the self-test compares
GITHUB = ("GitHub", "noreply@github.com")           # the committer of what GitHub's own buttons make
BOTS = {
    GITHUB,
    ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com"),
    ("hpo-author[bot]", "331381602+hpo-author[bot]@users.noreply.github.com"),
    ("hpo-author[bot]", "hpo-author[bot]@users.noreply.github.com"),
    ("dependabot[bot]", "49699333+dependabot[bot]@users.noreply.github.com"),
}
NAMED = re.compile(r" ([0-9a-f]{12})$")
CARRIED = re.compile(r"^Carried from `?([0-9a-f]{40})\b", re.M)
SEAT = re.compile(r"^Seat: ([0-9a-f]{12})( helper)?[ \t]*$", re.M)
MERGED = re.compile(r"Merge pull request #(\d+) from ([^/\s]+)/")
NO_SESSION = "no session id: do not invent one; leave the `Seat:` line out and say so in the result"


class Commit(NamedTuple):
    sha: str
    author: "tuple[str, str]"                       # (name, address)
    committer: "tuple[str, str]"
    parents: int


class Verdict(NamedTuple):
    sha: str
    seat: "str | None"
    helper: bool
    carried: "str | None"                           # the head of the verdict it was carried from


class Unread(Exception):
    """A read that failed: the answer is `unread`."""


MISSHAPEN = (ValueError, LookupError, TypeError, AttributeError)  # what an answer that is no JSON, or has another shape, raises


def session_hash(env) -> str:
    """This seat's hash, or "" without a session id. HPO_SEAT_ID, a harness's own conversation id, is
    asked last; only its first 8 characters count, so a text that is no id is refused."""
    sid = env.get("CLAUDE_CODE_REMOTE_SESSION_ID") or env.get("CLAUDE_CODE_SESSION_ID") or ""
    sid = sid.removeprefix("cse_").removeprefix("session_")
    if not sid and env.get("HPO_SEAT_ID"):
        sid = env["HPO_SEAT_ID"][:8].lower()
        if len(sid) != 8 or not set(sid) <= set(string.hexdigits):
            raise ValueError("HPO_SEAT_ID does not start with 8 hex digits: give the conversation's id")
    return hashlib.sha256(sid.encode()).hexdigest()[:12] if sid else ""


def seat_name(base: str, env) -> str:
    return f"{NAMED.sub('', base)} {session_hash(env)}".rstrip()


def sessions(c: Commit) -> "list[str]":
    """The hashes in a commit's author and committer."""
    return [m[1] for m in map(NAMED.search, (c.author[0], c.committer[0])) if m]


def nameless(c: Commit) -> bool:
    """Whether someone who is neither a named session nor a bot signed it. A merge GitHub made itself has no writer."""
    if c.committer == GITHUB and c.parents > 1:
        return False
    return any(who not in BOTS and not NAMED.search(who[0]) for who in (c.author, c.committer))


def merge_head(part: str) -> "str | None":
    """The commit a merge verdict's first line names, by the one reader of that line; None for any other line."""
    seat_tools = str(ROOT / "tools/audit/seat")     # asked only here: `name` runs in copies without that file
    if seat_tools not in sys.path:
        sys.path.append(seat_tools)
    import proof_watch
    kind, sha = proof_watch.parse_verdict(part.split("\n", 1)[0].rstrip(" \t")) or ("", None)
    return sha if kind == "merge" else None


def read_verdicts(comments: "list[dict]") -> "list[Verdict]":
    """The approver's merge verdicts, oldest first, one entry per `Seat:` line and one for a verdict without any.
    As merge_train.py's posted_verdict does, a comment is a verdict by its first line; a second verdict
    at the same commit inside it counts as well."""
    out = []
    for c in sorted(comments, key=lambda c: (c["created_at"], c["id"])):
        user = c.get("user") or {}
        parts = re.split(r"^(?=Fix review: )", (c.get("body") or "").replace("\r\n", "\n"), flags=re.M)
        first = merge_head(parts[1]) if len(parts) > 1 and not parts[0] else None
        if (user.get("login"), user.get("id")) != APPROVER or not first:
            continue
        for part in parts[1:]:
            if merge_head(part) == first:
                carried = CARRIED.search(part)
                out += [Verdict(first, seat, bool(helper), carried and carried[1])
                        for seat, helper in SEAT.findall(part) or [(None, "")]]
    return out


def standing(verdicts: "list[Verdict]", sha: str, seen: "tuple[str, ...]" = ()) -> "list[Verdict]":
    """The verdicts at `sha`, each without a seat replaced by those it was carried from."""
    out = []
    for v in verdicts:
        if v.sha == sha:
            source = v.carried if not v.seat and v.carried != sha and v.carried not in seen else None
            out += (standing(verdicts, source, (*seen, sha)) if source else []) or [v]
    return out


def judge(commits: "list[Commit]", verdicts: "list[Verdict]") -> "tuple[str, str]":
    """(answer, why) for a pull request's own commits and its merge verdicts, oldest first."""
    writers = {s: c.sha for c in reversed(commits) for s in sessions(c)}
    dark = [c.sha for c in commits if nameless(c)]
    if not writers and not dark:
        return "pass", "only bots wrote"
    if not verdicts:
        return "none", "no merge verdict"
    rest = standing(verdicts, verdicts[-1].sha)
    plain = {v.seat for v in rest if v.seat and not v.helper}
    helpers = {v.seat for v in rest if v.seat and v.helper} - plain
    for s in sorted(plain & writers.keys()):
        return "same", f"session {s} wrote {writers[s][:10]} and reviewed"
    if dark:
        return "missing", f"{len(dark)} commit(s) name no session, first {dark[0][:10]}"
    if any(not v.seat for v in rest):
        return "missing", "a verdict names no session"
    for s in sorted(helpers & writers.keys()):
        return "helper", f"a helper of session {s}, which wrote {writers[s][:10]}, reviewed"
    return "pass", f"{len(writers)} writer(s), {len(plain | helpers)} reviewer(s), all different"


def older(c: Commit, has_marker) -> bool:
    """A commit neither of whose names carries a hash, from a tree without MARKER."""
    return not sessions(c) and nameless(c) and not has_marker(c.sha)


def comments(pr: int, get) -> "list[dict]":
    return ghapi.paginate(f"repos/{REPO}/issues/{pr}/comments", get=get)


def ask(pr: int, get=ghapi.get) -> "tuple[str, str]":
    """The answer for one pull request, open or merged, read from GitHub."""
    def one(path, params=None):
        status, _, doc = get(f"repos/{REPO}/{path}", params)
        if status != 200:
            raise Unread(f"{path}: HTTP {status}")
        return doc
    p = one(f"pulls/{pr}")
    base = one(f"commits/{p['merge_commit_sha']}")["parents"][0]["sha"] if p["merged"] else p["base"]["sha"]
    rows = []
    for page in range(1, ghapi.MAX_PAGES + 1):
        doc = one(f"compare/{base}...{p['head']['sha']}", {"per_page": 100, "page": page})
        rows += doc["commits"]
        if not doc["commits"] or len(rows) >= doc["total_commits"]:
            break
    if len(rows) < doc["total_commits"]:
        raise Unread(f"{len(rows)} of {doc['total_commits']} commits listed")
    commits = [Commit(r["sha"], *((r["commit"][w]["name"], r["commit"][w]["email"]) for w in ("author", "committer")),
                      len(r["parents"])) for r in rows]
    return judge(commits, read_verdicts(comments(pr, get)))


def attempt(read) -> "tuple[str, str]":
    """read(), tried once more after a failure; a second failure, or a rate limit, is the answer `unread`."""
    for last in (False, True):
        try:
            return read()
        except ghapi.RateLimited as e:
            return "unread", str(e)
        except (Unread, ghapi.ApiError, http.client.HTTPException, OSError, *MISSHAPEN) as e:
            if last:
                return "unread", f"{type(e).__name__}: {e}"
    raise AssertionError("unreachable")


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if r.returncode:
        raise Unread(f"git {args[0]}: {r.stderr.strip()[:200]}")
    return r.stdout


def report(since: str, repo: Path = ROOT, get=ghapi.get) -> "dict[str, int]":
    """Print the answer for every pull request merged to origin/main since `since`, then the totals."""
    def has_marker(sha):
        return bool(git(repo, "ls-tree", sha, "--", MARKER))

    def answer(merge, pr):
        rows = [r.split("\t") for r in git(repo, "log", "--format=%H%x09%an%x09%ae%x09%cn%x09%ce%x09%P",
                                           f"{merge}^1..{merge}^2").splitlines()]
        commits = [Commit(h, (an, ae), (cn, ce), len(ps.split())) for h, an, ae, cn, ce, ps in reversed(rows)]
        new = [c for c in commits if not older(c, has_marker)]
        if not new:
            return "older", f"{len(commits)} commit(s)"
        got, why = judge(new, read_verdicts(comments(pr, get)))
        return got, why + (f"; {len(commits) - len(new)} older commit(s) not counted" if len(new) < len(commits) else "")

    totals: "dict[str, int]" = {}
    merges = git(repo, "log", "--first-parent", "--merges", f"--since={since}", "--format=%H%x09%s", "origin/main")
    for line in merges.splitlines():
        merge, subject = line.split("\t", 1)
        m = MERGED.match(subject)
        if not m:
            got, why, pr = "unread", "a merge that names no pull request", merge[:10]
        elif m[2] != REPO.split("/")[0]:
            got, why, pr = "fork", m[2], m[1]
        else:
            pr = m[1]
            got, why = attempt(lambda: answer(merge, int(pr)))  # noqa: B023 -- called before the next turn
        totals[got] = totals.get(got, 0) + 1
        print(f"SEATS {pr} {got}: {why}", flush=True)
    print("REPORT", since, f"merges={sum(totals.values())}", *(f"{k}={v}" for k, v in sorted(totals.items())))
    return totals


def moment(text: str) -> str:
    """A date or a time as git reads it unmistaken: `git log --since` takes a commit, or any word, for some time of its own."""
    try:
        return datetime.datetime.fromisoformat(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is no time; give one as 2027-01-31T09:00Z") from None


def gh_token() -> None:
    """ghapi reads the token from the environment; on a seat's machine `gh` holds it."""
    if not (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")):
        try:
            os.environ["GH_TOKEN"] = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
        except OSError:
            pass


def main(argv: "list[str]") -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("me")
    sub.add_parser("name").add_argument("base")
    sub.add_parser("ask").add_argument("pr", type=int, nargs="+")
    sub.add_parser("report").add_argument("--since", type=moment, required=True)
    a = ap.parse_args(argv)
    if a.self_test:
        import seats_selftest
        return seats_selftest.main()
    try:
        if a.cmd == "me":
            if not session_hash(os.environ):
                raise ValueError(NO_SESSION)
            print(session_hash(os.environ))
        elif a.cmd == "name":
            print(seat_name(a.base, os.environ))
        elif a.cmd == "ask":
            gh_token()
            for pr in a.pr:
                print(f"SEATS {pr}", "{}: {}".format(*attempt(lambda: ask(pr))), flush=True)  # noqa: B023
        elif a.cmd == "report":
            gh_token()
            report(a.since)
        else:
            ap.error("one of me, name, ask, report or --self-test")
    except (ValueError, Unread) as e:
        print(f"seats: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
