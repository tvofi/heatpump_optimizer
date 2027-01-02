"""Shared GitHub-API plumbing for the D11 harnesses (round 4).

Not a harness. Every harness in this directory imports it for one thing: a
cached, failure-counting `gh api` wrapper. Both properties matter here.

* CACHED, because a D11 number is a statement about the repository at a pinned
  baseline and the repository keeps moving. The cache directory is printed by
  every harness; delete it to re-measure against a later head.
* FAILURE-COUNTING, because GitHub's SECONDARY rate limit returns HTTP 403
  while `gh api rate_limit` still reports `remaining: 5000`. A sweep that
  swallows the 403 prints a confident, wrong, smaller number. Every harness
  here prints `RESULT api_failures=<n>` beside its figures; a figure with a
  non-zero failure count is not evidence.

Run from the repository root. Requires `gh` authenticated with read access to
tvofi/heatpump_optimizer. Its own self-test needs neither (`gh` is a stub):
  python3 -I tools/audit/round4/D11/d11lib.py --self-test
"""

import contextlib
import datetime
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

REPO = os.environ.get("D11_REPO", "tvofi/heatpump_optimizer")
CACHE = pathlib.Path(
    os.environ.get("D11_CACHE", os.path.expanduser("~/.cache/hpo-d11-round4"))
)
BASELINE_SHA = "7dd68dd327fe3dbfb09f3bd0fe38910c58877697"
# The baseline commit's committer date, in UTC. Every window closes here so a
# harness re-run next week reproduces the number rather than tracking main.
BASELINE_UTC = "2026-09-12T10:44:09Z"
RULESET_ID = 22628467

FAILURES = []


def _key(path):
    for a, b in (("/", "_"), ("?", "~"), ("&", "~"), ("=", "-")):
        path = path.replace(a, b)
    return path


def api(path, paginate=False, cache=True):
    """GET a REST path. Returns decoded JSON, or None and records a failure."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (_key(path) + (".page.json" if paginate else ".json"))
    if cache and f.exists() and f.stat().st_size:
        return json.loads(f.read_text())
    cmd = ["gh", "api", path]
    if paginate:
        cmd += ["--paginate", "--slurp"]
    p = None
    for attempt in range(3):
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode == 0:
            f.write_text(p.stdout)
            return json.loads(p.stdout)
        if "rate limit" in (p.stderr or "").lower():
            time.sleep(20 * (attempt + 1))
            continue
        break
    FAILURES.append((path, ((p.stderr if p else "") or "").strip()[:200]))
    return None


def graphql(query, out_name, cache=True):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (out_name + ".json")
    if cache and f.exists() and f.stat().st_size:
        return json.loads(f.read_text())
    p = subprocess.run(
        ["gh", "api", "graphql", "-f", "query=" + query],
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        FAILURES.append((out_name, (p.stderr or "").strip()[:200]))
        return None
    f.write_text(p.stdout)
    return json.loads(p.stdout)


def git(*args, root="."):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout


def bare(name):
    """A check run's job id: `governance / policy-docs` -> `policy-docs`; `gate` has no unit."""
    return name.split(" / ", 1)[-1]


def result(name, value, unit=""):
    print(f"RESULT {name}={value} {unit}".rstrip())


def footer():
    """Every harness ends with this. `api_failures` is the control on the counts."""
    result("api_failures", len(FAILURES))
    for path, err in FAILURES:
        print(f"  API FAILURE {path}: {err}", file=sys.stderr)
    result("cache_dir", str(CACHE))
    result("baseline_sha", BASELINE_SHA)


def utc(ts):
    """'2026-09-09T11:37:08.935+02:00' -> '2026-09-09T09:37:08Z'."""
    if not ts:
        return ""
    d = datetime.datetime.fromisoformat(ts)
    return (
        d.astimezone(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def ruleset_versions():
    """[(utc_iso, ruleset_state)] oldest first, from the ruleset history endpoint.

    A merge is judged against the required set in force WHEN IT MERGED, not
    against today's: the set went 18 -> 17 -> 16 inside this audit's window.
    """
    hist = api(f"repos/{REPO}/rulesets/{RULESET_ID}/history") or []
    out = []
    for v in hist:
        vid = v.get("version_id")
        full = api(f"repos/{REPO}/rulesets/{RULESET_ID}/history/{vid}")
        if not full:
            continue
        state = full.get("state", full)
        out.append((utc(full.get("updated_at") or v.get("updated_at")), state))
    out.sort(key=lambda x: x[0])
    return out


def required_contexts(state):
    for r in state.get("rules", []):
        if r["type"] == "required_status_checks":
            return {c["context"] for c in r["parameters"]["required_status_checks"]}
    return set()


def merged_prs(since=None, cache=True):
    """Every merged pull request, with author, merge commit, head oid and reviews;
    with `since` (a UTC stamp), at least every one merged at or after it.

    Ordered by last update, newest first: a merge is never newer than its own
    pull request's update, so the first page updated before `since` is the last
    one asked for. No page cap. A failed page raises: a shorter answer would
    read as fewer merges. REST `pulls?state=all` is the set oracle; GraphQL
    carries the reviews in one page each. Both are cached, by window start.
    """
    nodes = []
    cur = None
    for page in itertools.count():
        after = "null" if cur is None else f'"{cur}"'
        q = """
query {
  repository(owner:"%s", name:"%s") {
    pullRequests(states:MERGED, first:100, orderBy:{field:UPDATED_AT, direction:DESC}, after:%s) {
      pageInfo{hasNextPage endCursor}
      nodes {
        number createdAt updatedAt mergedAt headRefOid baseRefName additions deletions changedFiles
        author{login}
        mergeCommit{oid committedDate}
        reviews(first:20){totalCount nodes{state author{login} submittedAt commit{oid}}}
      }
    }
  }
}""" % (REPO.split("/")[0], REPO.split("/")[1], after)
        d = graphql(q, f"merged_prs_{since or 'all'}_{page}", cache=cache)
        if not d:
            raise RuntimeError(f"merged_prs: page {page} was not read: {FAILURES[-1][1]}")
        blk = d["data"]["repository"]["pullRequests"]
        nodes.extend(blk["nodes"])
        if not blk["pageInfo"]["hasNextPage"] or (since and nodes[-1]["updatedAt"] < since):
            return {n["number"]: n for n in nodes}
        cur = blk["pageInfo"]["endCursor"]


def check_runs(sha, every_attempt=False):
    """The commit's CHECK-RUNS LISTING, not the checks summary.

    The summary keeps one run per context name and so hides a run that went red
    and was then re-run green. Every D11 claim about a red check reads this.
    The listing itself keeps the latest attempt of a re-run suite; with
    `every_attempt` it holds the earlier ones too, and GitHub lists a job that
    an attempt did not re-run again under that attempt, same times, new id.
    """
    every = "&filter=all" if every_attempt else ""
    d = api(f"repos/{REPO}/commits/{sha}/check-runs?per_page=100{every}", paginate=True)
    if d is None:
        return None
    return [c for page in d for c in page.get("check_runs", [])]


def landing_commits(tip, root=".", since=None):
    """{commit_sha: first_parent_landing_sha} for commits in `[since..]tip`.

    Each first-parent commit maps to itself; any commit reachable only through
    non-first parents (carried inside a batch merge) maps to the earliest
    first-parent commit that landed it. Single pass over `git log --format=%H %P`.
    """
    spec = f"{since}..{tip}" if since else tip
    fp = git("log", "--first-parent", "--format=%H", spec, root=root).splitlines()
    parents = {}
    for line in git("log", "--format=%H %P", spec, root=root).splitlines():
        parts = line.split()
        if parts:
            parents[parts[0]] = parts[1:]
    landed = {}
    for h in reversed(fp):
        if h in landed:
            continue
        landed[h] = h
        stack = list(parents.get(h, ())[1:])
        while stack:
            c = stack.pop()
            if c in parents and c not in landed:
                landed[c] = h
                stack.extend(parents[c])
    return landed


# What a self-test's `gh` is: the first answer whose pattern is in the arguments;
# a null answer, or none, is a failed call. A list is the pages of a listing, and a
# call that does not ask for them all gets the first, as from GitHub. Every call is logged.
STUB_GH = """import json, pathlib, re, sys
d = pathlib.Path(__file__).parent
args = " ".join(sys.argv[1:])
with open(d / "log", "a") as fh:
    fh.write(args.replace("\\n", " ") + "\\n")
for pattern, answer in json.loads((d / "answers.json").read_text()):
    if re.search(pattern, args):
        if answer is None:
            break
        if isinstance(answer, list) and "--slurp" not in sys.argv:
            answer = answer[0]
        print(json.dumps(answer))
        sys.exit(0)
sys.exit("HTTP 502: stub")
"""


@contextlib.contextmanager
def stubbed(answers):
    """Self-tests only: `gh` answers from [[pattern, JSON or None]], over an empty
    cache. Yields the function that lists the calls made so far."""
    global CACHE
    saved, path = (CACHE, list(FAILURES)), os.environ["PATH"]
    with tempfile.TemporaryDirectory() as d:
        gh = pathlib.Path(d, "gh")
        gh.write_text(f"#!{sys.executable} -I\n{STUB_GH}")
        gh.chmod(0o755)
        pathlib.Path(d, "answers.json").write_text(json.dumps(answers))
        os.environ["PATH"] = d + os.pathsep + path
        CACHE = pathlib.Path(d, "cache")
        FAILURES.clear()
        log = pathlib.Path(d, "log")
        try:
            yield lambda: log.read_text().splitlines() if log.exists() else []
        finally:
            os.environ["PATH"] = path
            CACHE, FAILURES[:] = saved


class Checks:
    """A self-test's tally. A check is a function, so one that raises is a FAIL."""

    def __init__(self, name):
        self.name, self.n, self.failed = name, 0, 0

    def __call__(self, what, fn):
        try:
            got = fn()
        except (Exception, SystemExit) as exc:  # noqa: BLE001 -- printed as the failure
            got = f"{type(exc).__name__}: {exc}"
        self.n += 1
        self.failed += got is not True
        print(f"ok: {what}" if got is True else f"FAIL: {what} -- got {got}")

    def done(self):
        print(f"{self.name} self-test: {self.n} checks, {self.failed} failed")
        return 1 if self.failed else 0


def raises(fn):
    """True when `fn` refuses to answer; its answer otherwise."""
    try:
        return f"answered {fn()!r}"
    except (Exception, SystemExit):  # noqa: BLE001 -- the refusal is what is asked
        return True


def self_test():
    check = Checks("d11lib")
    check("bare strips the unit and leaves a name without one",
          lambda: [bare("governance / record"), bare("gate")] == ["record", "gate"])
    check("git: a failing command raises", lambda: raises(lambda: git("rev-parse", "no-such-ref")))
    check("git: a working one answers (control)", lambda: git("rev-parse", "HEAD").strip() != "")

    def page(i, last, updated):
        nodes = [{"number": 100 * i + k, "updatedAt": u} for k, u in enumerate(updated)]
        return [f'after:{"null" if not i else chr(34) + f"c{i}" + chr(34)}\\)',
                {"data": {"repository": {"pullRequests": {
                    "pageInfo": {"hasNextPage": not last, "endCursor": f"c{i + 1}"}, "nodes": nodes}}}}]

    with stubbed([page(i, i == 13, ["2026-01-01T00:00:00Z"]) for i in range(14)]) as calls:
        check("merged_prs() reads every page: 14 of 14", lambda: len(merged_prs()) == 14)
        check("in the order the stop rule needs", lambda: "field:UPDATED_AT, direction:DESC" in calls()[0])
    pages = [page(0, False, ["2026-01-09T00:00:00Z", "2026-01-08T00:00:00Z"]),
             page(1, False, ["2026-01-07T00:00:00Z", "2026-01-02T00:00:00Z"]),
             page(2, True, ["2026-01-01T00:00:00Z"])]
    with stubbed(pages) as calls:
        check("merged_prs(since) stops at the first page updated before it",
              lambda: (sorted(merged_prs("2026-01-05T00:00:00Z")), len(calls())) == ([0, 1, 100, 101], 2))
        check("the same window is answered from the cache",
              lambda: (len(merged_prs("2026-01-05T00:00:00Z")), len(calls())) == (4, 2))
        check("another window start is another cache entry",
              lambda: (len(merged_prs("2026-01-01T12:00:00Z")), len(calls())) == (5, 5))
        check("a page whose oldest update IS the start does not stop it",
              lambda: len(merged_prs("2026-01-02T00:00:00Z")) == 5)
    with stubbed([pages[0], [pages[1][0], None]]):
        check("a failed page raises, never a shorter answer", lambda: raises(merged_prs))
    suite = lambda n: [{"check_runs": [{"id": i} for i in range(n)]}]
    with stubbed([["check-runs.*filter=all", suite(3)], ["check-runs", suite(1)]]):
        check("check_runs reads the default listing", lambda: len(check_runs("a")) == 1)
        check("check_runs(sha, True) reads every attempt", lambda: len(check_runs("a", True)) == 3)
    with stubbed([["check-runs", suite(1) + suite(2)]]):
        check("check_runs reads every page", lambda: len(check_runs("a")) == 3)
        check("one page where the pages are not asked for (control)",
              lambda: len(api("check-runs")["check_runs"]) == 1)
    with stubbed([]):
        check("a failed listing is None and counted", lambda: (check_runs("a"), len(FAILURES)) == (None, 1))
    with tempfile.TemporaryDirectory() as td:
        root = next(p for p in pathlib.Path(__file__).resolve().parents if (p / "tests/throwaway_git.py").is_file())
        sys.path.append(str(root / "tests"))
        from throwaway_git import throwaway_git_env, throwaway_git_init
        throwaway_git_init(td, "-q", "-b", "main")
        env = throwaway_git_env()
        tree = git("hash-object", "-t", "tree", "-w", "/dev/null", root=td).strip()

        def mkc(parents, msg):
            cmd = ["git", "-C", td, "commit-tree", tree]
            for par in parents:
                cmd += ["-p", par]
            cmd += ["-m", msg]
            return subprocess.run(cmd, env=env, capture_output=True, text=True, check=True).stdout.strip()
        c0 = mkc([], "base")
        side = mkc([c0], "carried pr")
        m1 = mkc([c0, side], "batch merge")
        c2 = mkc([m1], "next")
        check("landing_commits maps first-parent to self and carried second-parent to its landing merge",
              lambda: landing_commits(c2, root=td, since=c0) == {m1: m1, side: m1, c2: c2})
    return check.done()


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        sys.exit("d11lib is a library; it runs only as --self-test")
    sys.exit(self_test())
