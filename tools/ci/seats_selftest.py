"""seats.py's self-test: cases over made-up commits and comments, a throwaway repository, and no network.

Each entry of MUTANTS takes one rule out of seats.py and must turn at least one check wrong. `bare_names`
is the class test: no tracked tool gives a commit a seat's fixed name without the session's hash."""
from __future__ import annotations

import contextlib
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import seats as live

sys.path.append(str(live.ROOT / "tests"))
from throwaway_git import throwaway_git_env, throwaway_git_init  # noqa: E402

ROOT = live.ROOT
MAIL = "70032254+tvofi@users.noreply.github.com"
A, B, C = "a" * 12, "b" * 12, "c" * 12
CI = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
GH = ("GitHub", "noreply@github.com")


def h(i): return f"{i:040x}"
def who(seat, base="hpo-fixer"): return (f"{base} {seat}" if seat else base, MAIL)
def co(i, author, committer=None): return (h(i), who(author), who(author if committer is None else committer))
def bot(i, mail=CI[1]): return (h(i), (CI[0], mail), (CI[0], mail))


def say(i, *lines, **over):
    """One comment of the approver whose first line is the merge verdict at h(i)."""
    return {"user": {"login": "hpo-approver[bot]", "id": 330097732},
            "body": "\n".join([f"Fix review: merge {h(i)}", "", "bus-nonce: 0", *lines, "", "the body"]), **over}


def seat(s, helper=""): return f"Seat: {s}{helper}"
def frm(i): return f"Carried from `{h(i)}`"


HELPER = " helper"
CASES = [  # label, commits, comments oldest first, answer
    ("one session wrote and reviewed", [co(1, B), co(2, A)], [say(2, seat(A))], "same"),
    ("writer and reviewer differ", [co(1, A)], [say(1, seat(B))], "pass"),
    ("a fixer hands over in the middle", [co(1, A), co(2, C)], [say(2, seat(B))], "pass"),
    ("a second writer reviews", [co(1, A), co(2, C)], [say(2, seat(C))], "same"),
    ("the dispatcher picks a commit, another seat reviews", [co(1, A, C)], [say(1, seat(B))], "pass"),
    ("the writer reviews his own commit, picked by the dispatcher", [co(1, A, C)], [say(1, seat(A))], "same"),
    ("the dispatcher picks and reviews", [co(1, A, C)], [say(1, seat(C))], "same"),
    ("a commit without a name", [co(1, A), co(2, "")], [say(2, seat(B))], "missing"),
    ("only the author without a name", [co(1, "", A)], [say(1, seat(B))], "missing"),
    ("only the committer without a name", [co(1, A, "")], [say(1, seat(B))], "missing"),
    ("a verdict without a seat line", [co(1, A)], [say(1)], "missing"),
    ("an unnamed commit does not hide a same session", [co(1, ""), co(2, A)], [say(2, seat(A))], "same"),
    ("carried over a merge of main", [co(1, A), co(2, C)], [say(1, seat(B)), say(2, frm(1))], "pass"),
    ("carried from the writer's own verdict", [co(1, A), co(2, C)], [say(1, seat(A)), say(2, frm(1))], "same"),
    ("carried twice", [co(1, A), co(2, C)], [say(1, seat(A)), say(2, frm(1)), say(3, frm(2))], "same"),
    ("carried from a verdict that is not there", [co(1, A)], [say(2, frm(1))], "missing"),
    ("carried from itself", [co(1, A)], [say(1, frm(1))], "missing"),
    ("carried in a circle", [co(1, A)], [say(1, frm(2)), say(2, frm(1))], "missing"),
    ("a seat line beside the carry: its own line counts", [co(1, A)], [say(1, seat(A)), say(2, seat(B), frm(1))], "pass"),
    ("two reviewers at one head, one of them wrote", [co(1, A)], [say(1, seat(A)), say(1, seat(B))], "same"),
    ("an earlier head's reviewer writes the repair, a second reviews", [co(1, A), co(2, B)],
     [say(1, seat(B)), say(2, seat(C))], "pass"),
    ("a bot's repair on top", [co(1, A), bot(2)], [say(2, seat(B))], "pass"),
    ("only a bot wrote, no verdict", [bot(1)], [], "pass"),
    ("a bot's name with another address", [bot(1, MAIL)], [say(1, seat(B))], "missing"),
    ("main joined by GitHub's own button", [co(1, A), (h(2), who(""), GH, 2)], [say(2, seat(B))], "pass"),
    ("an edit in GitHub's page by an unnamed person", [co(1, A), (h(2), who(""), GH, 1)], [say(2, seat(B))], "missing"),
    ("no verdict yet", [co(1, A)], [], "none"),
    ("a helper of the writer's session says so", [co(1, A)], [say(1, seat(A, HELPER))], "helper"),
    ("a helper line beside the same session's plain line", [co(1, A)], [say(1, seat(A, HELPER), seat(A))], "same"),
    ("a helper of another session", [co(1, A)], [say(1, seat(B, HELPER))], "pass"),
    ("a helper line does not hide an unnamed commit", [co(1, A), co(2, "")], [say(2, seat(A, HELPER))], "missing"),
    ("carried from a helper's verdict", [co(1, A), co(2, C)], [say(1, seat(A, HELPER)), say(2, frm(1))], "helper"),
    ("a writer's helper beside an independent reviewer", [co(1, A)], [say(1, seat(A, HELPER)), say(1, seat(B))], "helper"),
    ("the other base name, its writer reviews", [(h(1), who(A, "tvofi"), who(C))], [say(1, seat(A))], "same"),
    ("both base names, one session", [(h(1), who(A, "tvofi"), who(A))], [say(1, seat(B))], "pass"),
    ("a second seat line in one verdict", [co(1, A)], [say(1, seat(B), seat(A))], "same"),
    # a verdict that names no session is not hidden by one that does
    ("two verdicts at one commit, the first without a line", [co(1, A)], [say(1), say(1, seat(B))], "missing"),
    ("two verdicts at one commit, the second without a line", [co(1, A)], [say(1, seat(B)), say(1)], "missing"),
    ("two verdicts in one comment, only the second with a line", [co(1, A)],
     [say(1, f"Fix review: merge {h(1)}", seat(B))], "missing"),
    ("two verdicts in one comment, the second wrote", [co(1, A)],
     [say(1, seat(B), f"Fix review: merge {h(1)}", seat(A))], "same"),
    ("another head's verdict quoted in a comment is no verdict", [co(1, A)],
     [say(1, seat(B), f"Fix review: merge {h(7)}", seat(A))], "pass"),
    # what is no verdict or no seat line
    ("another account's comment", [co(1, A)], [say(1, seat(B), user={"login": "tvofi", "id": 330097732})], "none"),
    ("the approver's login with another id", [co(1, A)], [say(1, seat(B), user={"login": "hpo-approver[bot]", "id": 1})], "none"),
    ("a comment of a deleted account", [co(1, A)], [say(1, seat(B), user=None)], "none"),
    ("a comment without a body", [co(1, A)], [say(1, body=None)], "none"),
    ("text above the first line", [co(1, A)], [say(1, body=f"note\nFix review: merge {h(1)}\n{seat(B)}\n")], "none"),
    ("a blocked verdict", [co(1, A)], [say(1, body=f"Fix review: blocked {h(1)} body: x\n{seat(B)}\n")], "none"),
    ("a seat line that is none: a full stop", [co(1, A)], [say(1, seat(B) + ".")], "missing"),
    ("a seat line that is none: 11 digits", [co(1, A)], [say(1, seat(B[:11]))], "missing"),
    ("a seat line that is none: indented", [co(1, A)], [say(1, "  " + seat(B))], "missing"),
    ("a seat line with CRLF line ends", [co(1, A)], [say(1, body=f"Fix review: merge {h(1)}\r\n{seat(A, HELPER)}\r\n")], "helper"),
    ("a name ending in 13 digits", [(h(1), (f"x a{A}", MAIL), who(A))], [say(1, seat(B))], "missing"),
]


def seat_cases(m):
    """(label, got, want) of the hash and the name."""
    want = hashlib.sha256(b"0123").hexdigest()[:12]
    agy = hashlib.sha256(b"9759c17b").hexdigest()[:12]
    remote, local, other = "CLAUDE_CODE_REMOTE_SESSION_ID", "CLAUDE_CODE_SESSION_ID", "HPO_SEAT_ID"
    for env, w in (({remote: "cse_0123", local: "x"}, want), ({local: "session_0123"}, want), ({local: "0123"}, want),
                   ({other: "9759c17b-1111", local: "0123"}, want), ({other: "9759c17b-1111"}, agy),
                   ({other: "9759C17B-2222"}, agy), ({}, ""), ({remote: "", local: "", other: ""}, "")):
        yield f"the hash of {env}", m.session_hash(env), w
    for text in ("fixer-tariff-1", "session_1234", "9759c17"):
        try:
            got = m.session_hash({other: text})
        except ValueError as e:
            got = str(e)[:31]
        yield f"HPO_SEAT_ID={text} is refused", got, "HPO_SEAT_ID does not start with"
    for base in ("tvofi", "hpo-fixer"):
        once = m.seat_name(base, {local: "0123"})
        yield f"{base} gains the hash", once, f"{base} {want}"
        yield f"{base}: an earlier session's hash is replaced", m.seat_name(f"{base} {A}", {local: "0123"}), once
        yield f"{base} stays plain without an id", m.seat_name(base, {}), base


def github(pr, pages, comments, fail=None):
    """A fake ghapi.get over one pull request; `fail` maps a path's part to the exceptions, statuses or documents it answers first."""
    fail = {k: list(v) for k, v in (fail or {}).items()}

    def get(path, params=None, headers=None):
        for part, answers in fail.items():
            if part in path and answers:
                x = answers.pop(0)
                if isinstance(x, Exception):
                    raise x
                return (200, {}, x) if isinstance(x, (dict, list)) else (x, {}, {"message": "x"})
        if "/comments" in path:
            return 200, {}, comments
        if "/compare/" in path:
            n = params["page"]
            assert n <= len(pages) or "total" in pr, f"page {n} asked after the last"
            assert path.endswith(f"compare/{pr['from']}...{h(9)}"), path
            return 200, {}, {"total_commits": pr.get("total", sum(map(len, pages))), "commits": pages[n - 1] if n <= len(pages) else []}
        if "/commits/" in path:
            return 200, {}, {"parents": [{"sha": "firstparent"}, {"sha": h(9)}]}
        return 200, {}, {"merged": pr["from"] == "firstparent", "merge_commit_sha": h(8), "base": {"sha": "basesha"}, "head": {"sha": h(9)}}
    return get


def row(c):
    sha, a, k, *p = c
    return {"sha": sha, "parents": [{}] * (p[0] if p else 1),
            "commit": {"author": {"name": a[0], "email": a[1]}, "committer": {"name": k[0], "email": k[1]}}}


def dated(comments):
    return [{"id": i, "created_at": f"{i:03}", **c} for i, c in enumerate(comments)]


def ask_cases(m):
    good = dated([say(9, seat(B))])
    down = [m.Unread("x")] * 2
    garbled = ValueError("Expecting value: line 1 column 1")
    limited = m.ghapi.RateLimited("p", 0)
    two = [[row(co(1, A))], [row(co(2, B))]]
    joined = [[row(co(1, A)), row((h(2), who(""), GH, 2))]]
    opened, merged = {"from": "basesha"}, {"from": "firstparent"}
    for label, pr, pages, comments, fail, want in (
            ("open", opened, two[:1], good, None, "pass"), ("merged", merged, two[:1], good, None, "pass"),
            ("the second page's writer reviewed", opened, two, good, None, "same"),
            ("GitHub's own merge is read by its parents", opened, joined, good, None, "pass"),
            ("fewer commits than GitHub counts", dict(opened, total=3), two, good, None, "unread"),
            ("one failed read is tried again", opened, two[:1], good, {"pulls": [502]}, "pass"),
            ("two failed reads", opened, two[:1], good, {"pulls": [502, 502]}, "unread"),
            ("the comments fail twice", opened, two[:1], good, {"comments": [404, 404]}, "unread"),
            ("the connection fails twice", opened, two[:1], good, {"pulls": [ConnectionError("x"), ConnectionError("x")]}, "unread"),
            ("a rate limit is not tried again", opened, two[:1], good, {"pulls": [limited]}, "unread"),
            ("an answer that is no JSON is asked for again", opened, two[:1], good, {"pulls": [garbled]}, "pass"),
            ("two answers that are no JSON", opened, two[:1], good, {"pulls": [garbled] * 2}, "unread"),
            ("two answers without the field", opened, two[:1], good, {"pulls": [{}, {}]}, "unread"),
            ("two lists for a record", opened, two[:1], good, {"pulls": [[], []]}, "unread"),
            ("two comments that are no records", opened, two[:1], good, {"comments": [["x"], ["x"]]}, "unread"),
            ("a commit read fails twice", merged, two[:1], good, {"/commits/": down}, "unread")):
        get = github(pr, pages, comments, fail)
        yield f"ask, {label}", m.attempt(lambda: m.ask(7, get))[0], want  # noqa: B023


def report_repo(d):
    """A repository whose origin/main merged eight pull requests, and one merge that names none."""
    env = dict(throwaway_git_env(), GIT_AUTHOR_EMAIL=MAIL, GIT_COMMITTER_EMAIL=MAIL)

    def git(*a, an="x", cn=None):
        return subprocess.run(["git", "-C", d, "-c", "gc.auto=0", "-c", "maintenance.auto=false", *a], capture_output=True,
                              text=True, check=True, env=dict(env, GIT_AUTHOR_NAME=an, GIT_COMMITTER_NAME=cn or an)).stdout.strip()
    throwaway_git_init(Path(d), "-q", "-b", "main")
    git("commit", "-q", "--allow-empty", "-m", "base")
    heads = {}

    def pull(n, *people, marker=True, subject=None):
        git("checkout", "-q", "-b", f"f{n}", "main")
        for i, (an, cn) in enumerate(people):
            f = Path(d, live.MARKER)
            if marker and not f.exists():
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("x")
                git("add", live.MARKER)
            git("commit", "-q", "--allow-empty", "-m", f"c{i}", an=an, cn=cn)
        heads[n] = git("rev-parse", "HEAD")
        git("checkout", "-q", "main")
        git("merge", "-q", "--no-ff", "-m", subject or f"Merge pull request #{n} from tvofi/f{n}", f"f{n}")
    a, b = f"hpo-fixer {A}", f"hpo-fixer {B}"
    pull(1, ("tvofi", "tvofi"), marker=False)                     # all older
    pull(2, ("tvofi", a), marker=False)                           # an older tree whose committer has a hash, and reviews
    pull(3, ("tvofi", "tvofi"), (a, a), marker=False)             # an older commit beside a named one
    pull(4, ("tvofi", "tvofi"), subject="Merge pull request #4 from someone/f4")
    pull(5, ("tvofi", "tvofi"))                                   # new, without a hash
    pull(6, (a, a))
    pull(7, (a, a), (b, b))
    pull(8, (a, a))
    pull(9, (a, a), subject="Merge branch 'x'")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    return heads


REPORT = {"1": "older", "2": "same", "3": "pass", "4": "fork", "5": "missing", "6": "unread", "7": "same", "8": "none"}


def report_cases(m, d, heads):
    def get(path, params=None, headers=None):
        n = int(path.split("/issues/")[1].split("/")[0])
        if n == 6:
            return 500, {}, {"message": "down"}
        line = {2: seat(A), 7: seat(B), 8: None}.get(n, seat(C))
        body = f"Fix review: merge {heads[n]}\n{line}\n"
        return 200, {}, dated([say(1, body=body)]) if line else []
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        totals = m.report("2000-01-01", Path(d), get)
    lines = out.getvalue().splitlines()
    got = {ln.split()[1]: ln.split()[2].rstrip(":") for ln in lines if ln.startswith("SEATS")}
    for n, want in REPORT.items():
        yield f"report, pull request {n}", got.get(n), want
    yield "report, a merge that names no pull request is unread, and every merge is counted", \
        (totals.get("unread"), sum(totals.values())), (2, 9)
    yield "report, an older commit beside a named one is said", \
        [ln for ln in lines if "; 1 older commit(s) not counted" in ln][:1], [ln for ln in lines if ln.startswith("SEATS 3 ")]
    yield "report, no older commit is not said", [ln for ln in lines if "; 0 older" in ln], []
    yield "report, a merge that names no pull request is named by ten digits of its hash", \
        [len(ln.split()[1]) for ln in lines if "names no pull request" in ln], [10]
    try:
        got = m.git(Path(d), "log", "no-such-ref")
    except m.Unread as e:
        got = str(e)[:8]
    yield "a git read that fails is unread", got, "git log:"
    yield "report, its last line", lines[-1], \
        "REPORT 2000-01-01 merges=9 fork=1 missing=1 none=1 older=1 pass=1 same=2 unread=2"


def wrong(m, repo):
    """(checks run, the labels that are not as wanted) for a copy of seats.py; repo: report_repo's directory and heads."""
    rows = [(label, m.judge([m.Commit(*c[:3], *(c[3:] or (1,))) for c in commits], m.read_verdicts(dated(said)))[0], want)
            for label, commits, said, want in CASES]
    newest = dated([say(1, seat(B)), say(2, seat(A))])
    rows.append(("the newest verdict is the one standing, whatever the order read",
                 m.judge([m.Commit(*co(1, A), 1)], m.read_verdicts(newest[::-1]))[0], "same"))
    rows += [*seat_cases(m), *ask_cases(m), *report_cases(m, *repo)]
    return len(rows), [f"{label}: got {got!r}, want {want!r}" for label, got, want in rows if got != want]


MUTANTS = [  # the rule, its text in seats.py (once), what stands there instead
    ("the author is read", "(c.author[0], c.committer[0])", "(c.committer[0],)"),
    ("the committer is read", "(c.author[0], c.committer[0])", "(c.author[0],)"),
    ("a bot is its name and address", "who not in BOTS and", "who[0] not in dict(BOTS) and"),
    ("GitHub's merge has no writer", "c.committer == GITHUB and c.parents > 1", "False"),
    ("only a merge is GitHub's own", " and c.parents > 1", ""),
    ("no verdict is `none`", "if not verdicts:", "if False:"),
    ("the comparison", "plain & writers.keys()", "set()"),
    ("a nameless commit", "    if dark:\n", "    if False:\n"),
    ("a nameless verdict", "any(not v.seat for v in rest)", "all(not v.seat for v in rest)"),
    ("a helper is told apart", "helpers & writers.keys()", "set()"),
    ("the plain line wins", "if v.seat and v.helper} - plain", "if v.seat and v.helper}\n    plain -= helpers"),
    ("the carried verdict", "(standing(verdicts, source, (*seen, sha)) if source else [])", "[]"),
    ("every seat line", "SEAT.findall(part) or", "SEAT.findall(part)[:1] or"),
    ("every verdict of a comment", "in parts[1:]:", "in parts[1:2]:"),
    ("the approver's id", '(user.get("login"), user.get("id")) != APPROVER', 'user.get("login") != APPROVER[0]'),
    ("the order of comments", 'sorted(comments, key=lambda c: (c["created_at"], c["id"]))', "comments"),
    ("the prefix is no part of the id", '.removeprefix("session_")', ""),
    ("the hash is replaced, not added", "NAMED.sub('', base)", "base"),
    ("HPO_SEAT_ID is an id", 'if len(sid) != 8 or not set(sid) <= set(string.hexdigits):', "if False:"),
    ("the session's id wins", 'if not sid and env.get("HPO_SEAT_ID"):', 'if env.get("HPO_SEAT_ID"):'),
    ("a commit with one hash is not older", "not sessions(c) and nameless(c)", "nameless(c)"),
    ("the tree decides what is older", " and not has_marker(c.sha)", ""),
    ("a fork stands apart", 'm[2] != REPO.split("/")[0]', "False"),
    ("a short list is no answer", 'if len(rows) < doc["total_commits"]:', "if False:"),
    ("every page is read", "range(1, ghapi.MAX_PAGES + 1)", "range(1, 2)"),
    ("a failed read is tried again", "if last:", "if True:"),
    ("a misshapen answer is a failed read", ", *MISSHAPEN) as e", ") as e"),
]


def caught(src, old, new, repo):
    """Whether a check turns wrong, or the program breaks, with the rule taken out."""
    try:
        return bool(wrong(mutant(src, old, new), repo)[1])
    except (IndexError, KeyError, TypeError, ValueError):
        return True


def mutant(src, old, new):
    m = types.ModuleType("seats_mutant")
    m.__file__ = live.__file__
    sys.modules[m.__name__] = m                     # NamedTuple resolves its module here
    exec(compile(src.replace(old, new), "seats_mutant", "exec"), m.__dict__)
    return m


# A seat's fixed name given to a commit: as git's option, as --author, as a variable of the environment in
# the spellings of shell, Python and workflow files. A name that passes through another variable is not seen.
BARE = re.compile(r"""(?:user\.name(?:=|["']?,?\s+)|--author(?:=|["']?,?\s+)|"""
                  r"""GIT_(?:AUTHOR|COMMITTER)_NAME["']?\]?(?:\s*[=:,]\s*|\s+))"""
                  r"""["'{\\$]*(?:tvofi|hpo-fixer|SEAT_NAME)\b(?! ["']?(?:[${]|[0-9a-f]{12}))""")
DISPATCH = "a queue or verdict ref, or the text `git config`, over which the hook's variables stand"
ALLOWED = [  # file, text only that line holds, why it may stay
    ("tools/audit/seat/cloud-setup.sh", '"GIT_AUTHOR_NAME=$SEAT_NAME"', "the box's setup, shared by later sessions; the hook names over it"),
    ("tools/audit/seat/cloud_dispatch.py", 'pin = (f"Before any commit, pin', DISPATCH),
    ("tools/audit/seat/cloud_dispatch.py", "GIT_DIR=$G git -c user.name={SEAT_NAME}", DISPATCH),
    ("tools/audit/seat/cloud_dispatch.py", '_SEAT = ("-c", ', DISPATCH),
    ("tools/audit/seat/cloud_dispatch.py", 'f"user.name={SEAT_NAME}", "-c", f"user.email={email}"', DISPATCH),
    ("tools/audit/seat/cloud_dispatch.py", 'ident = f"`git config user.name', DISPATCH),
    ("tools/audit/seat/agy_cloud_dispatch.py", "SEAT_GIT_ARGS = (", "the queue ref"),
    ("tools/audit/seat/ref_privacy.py", "commit ...`", "the text of a refusal"),
    ("tools/audit/seat/ref_privacy.py", "or `git commit --author", "the text of a refusal"),
    ("tools/audit/seat/update_pr.sh", "-qm base", "its self-test's repository"),
    ("tools/audit/seat/update_pr.sh", "-qm ff", "its self-test's repository"),
    ("tools/audit/seat/update_pr.sh", "-q handoff/t )", "its self-test's repository"),
]
SPELLINGS = [  # a line, whether it gives a commit the bare name
    ("git -c user.name=tvofi commit", 1), ('git -c user.name="hpo-fixer" commit', 1), ("git config user.name hpo-fixer", 1),
    ('["-c", f"user.name={SEAT_NAME}"]', 1), ("GIT_AUTHOR_NAME=tvofi git commit", 1), ('export GIT_COMMITTER_NAME="tvofi"', 1),
    ("GIT_AUTHOR_NAME: tvofi", 1), ('"GIT_AUTHOR_NAME": "tvofi"', 1), ('env["GIT_AUTHOR_NAME"] = "tvofi"', 1),
    ("git commit --author='tvofi <x>'", 1), ('git commit --author "tvofi <x>"', 1), ('["commit", "--author", "tvofi <x>"]', 1),
    ("printf -v GIT_AUTHOR_NAME tvofi", 1), ("GIT_AUTHOR_NAME=$SEAT_NAME", 1), ('os.environ.setdefault("GIT_AUTHOR_NAME", "tvofi")', 1),
    ('git -c user.name="$who" commit', 0), ('GIT_AUTHOR_NAME="tvofi $hash"', 0), (f"GIT_AUTHOR_NAME='hpo-fixer {A}'", 0),
    ("GIT_AUTHOR_NAME=x", 0), ("git config user.name tvofi-bot2", 1), ("git config user.email tvofi@x", 0),
    ("git config user.name github-actions[bot]", 0),
]


def bare_names(files):
    """(the lines that give a commit a seat's bare name without a reason, the reasons no line needs). files: {path: text}."""
    bad, used = [], set()
    for path, text in files.items():
        for n, line in enumerate(text.splitlines(), 1):
            if BARE.search(line):
                why = [a for a in ALLOWED if a[0] == path and a[1] in line]
                used.update(why)
                bad += [] if why else [f"{path}:{n}"]
    return bad, [a[:2] for a in ALLOWED if a not in used]


AGY = "env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID HPO_SEAT_ID=<id8> bash tools/audit/seat/hpo_exec.sh"
AGY_TEXTS = ("tools/policy/platform_antigravity.md", "tools/audit/seat/agy_dispatch_brief.py")


def other_wrapper(text):
    """Whether a text for an Antigravity seat names a copy of hpo_exec.sh that gives no hash, or leaves another session's id in place."""
    return AGY not in text or bool(re.search(r"PLUGIN_ROOT\}?/scripts/hpo_exec", text))


def tools():
    """The tracked programs a seat or a workflow runs; this file holds the spellings themselves."""
    names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "tools", ".claude/hooks", ".github"],
                           capture_output=True, text=True, check=True).stdout.split("\n")
    return {f: (ROOT / f).read_text(errors="replace") for f in names
            if f and not f.endswith((".md", ".json")) and f != "tools/ci/seats_selftest.py" and (ROOT / f).is_file()}


def command_cases(m):
    """(label, got, want) of `ask` and `report` from the command line, with no network."""
    def call(*argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = m.main(list(argv))
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue().splitlines()
    tokens = {k: os.environ.pop(k) for k in ("GITHUB_TOKEN", "GH_TOKEN") if k in os.environ}
    path, was = os.environ["PATH"], (m.ask, m.report)
    asked = []
    try:
        with tempfile.TemporaryDirectory() as bindir:
            gh = Path(bindir, "gh")
            gh.write_text("#!/bin/sh\n[ \"$*\" = \"auth token\" ] && echo from-gh\n")
            gh.chmod(0o755)
            os.environ["PATH"] = f"{bindir}{os.pathsep}{path}"
            m.ask = lambda pr: asked.append(os.environ.get("GH_TOKEN")) or ("pass", f"read {pr}")
            m.report = lambda since: asked.append((since, os.environ.get("GH_TOKEN")))
            yield "`ask` prints a line per pull request", call("ask", "7", "8"), (0, ["SEATS 7 pass: read 7", "SEATS 8 pass: read 8"])
            yield "`ask` reads with the token `gh` holds", list(asked), ["from-gh"] * 2
            del os.environ["GH_TOKEN"]
            asked.clear()
            yield "`report` counts from the time given, with that token", (call("report", "--since", "2026-01-01T09:00Z"), list(asked)), \
                ((0, []), [("2026-01-01T09:00:00+00:00", "from-gh")])
            os.environ["GH_TOKEN"] = "set"
            asked.clear()
            call("ask", "7")
            yield "a token that is set stays", list(asked), ["set"]
            yield "`report` without a time is a usage error", call("report")[0], 2
            asked.clear()
            yield "`report` takes a date for its midnight", (call("report", "--since", "2026-01-01")[0], asked[0][0]), (0, "2026-01-01T00:00:00")
            for text in (h(1), "0b329d6c1f", "nonsense", "yesterday", ""):
                yield f"`report --since {text}` is no time: a usage error, nothing read", (call("report", "--since", text)[0], len(asked)), (2, 1)
    finally:
        m.ask, m.report = was
        os.environ.pop("GH_TOKEN", None)
        os.environ.update(tokens, PATH=path)


def cli_cases():
    """(label, got, want) of the program as a seat runs it."""
    def run(*args, **env):
        keep = {k: v for k, v in os.environ.items() if "SESSION_ID" not in k and k != "HPO_SEAT_ID"}
        r = subprocess.run([sys.executable, "-I", live.__file__, *args], capture_output=True, text=True, env={**keep, **env})
        return r.returncode, (r.stdout + r.stderr).strip()
    want = hashlib.sha256(b"0123").hexdigest()[:12]
    yield "`me` prints the hash", run("me", CLAUDE_CODE_SESSION_ID="cse_0123"), (0, want)
    yield "`me` without an id fails and says what to do", run("me"), (1, "seats: " + live.NO_SESSION)
    yield "`name` prints the name", run("name", "tvofi", CLAUDE_CODE_SESSION_ID="cse_0123"), (0, f"tvofi {want}")
    yield "`name` without an id prints the base", run("name", "tvofi"), (0, "tvofi")
    yield "`name` refuses an HPO_SEAT_ID that is no id", run("name", "tvofi", HPO_SEAT_ID="fixer-1")[0], 1
    yield "no command is a usage error", run()[0], 2


def main():
    with tempfile.TemporaryDirectory() as d:
        return grade((d, report_repo(d)))


def grade(repo):
    checks, bad = wrong(live, repo)
    src = Path(live.__file__).read_text()
    rows = []
    for rule, old, new in MUTANTS:
        rows.append((f"the rule `{rule}` stands once in seats.py", src.count(old), 1))
        rows.append((f"without `{rule}` a check turns wrong", caught(src, old, new, repo), True))
    import proof_watch                              # on the path since the verdicts above were read
    rows.append(("the approver is app_approve.sh's", proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh"),
                 ({live.APPROVER[0]}, live.APPROVER[1])))
    rows += [(f"the spelling {line!r}", bool(BARE.search(line)), bool(hit)) for line, hit in SPELLINGS]
    found, unused = bare_names(tools())
    rows.append(("no tool gives a commit a seat's name without the hash", found, []))
    rows.append(("every allowed line is there", unused, []))
    for path in AGY_TEXTS:
        text = (ROOT / path).read_text()
        rows.append((f"{path} names one wrapper, with no other session's id", other_wrapper(text), False))
        for label, bad_text in (("the second copy named again", text + "`$HPO_PLUGIN_ROOT/scripts/hpo_exec.sh`"),
                                ("the remote id left in place", text.replace(" -u CLAUDE_CODE_REMOTE_SESSION_ID", ""))):
            rows.append((f"{path}: {label} is seen", other_wrapper(bad_text), True))
    rows += [*cli_cases(), *command_cases(live)]
    bad += [f"{label}: got {got!r}, want {want!r}" for label, got, want in rows if got != want]
    print(*(f"FAIL {b}" for b in bad), sep="\n", end="\n" if bad else "")
    print(f"seats self-test: {checks + len(rows)} checks, {len(bad)} failed")
    return bool(bad)
