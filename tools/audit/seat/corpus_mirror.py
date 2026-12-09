#!/usr/bin/env python3
"""The corpus mirror of an owner-only audit dimension: the repository's present published state, read into the private root.

    python3 -I corpus_mirror.py run --private-root DIR --token-fd N [--own-identity] [--only S2,S3,S4,S5]
                                    [--repo OWNER/NAME] [--checkout DIR]
    python3 -I corpus_mirror.py cost --private-root DIR
    python3 -I corpus_mirror.py --self-test [--no-mutants]

tools/audit/seat/owner_only.py starts it before the session, with the read
credential on a descriptor. It is the ONLY process of an owner-only run that
calls GitHub, so "one stream per bucket" is a property of the design: the
seats read `<private root>/corpus/` and call nothing. Everything it stores is
UNTRUSTED DATA: nothing from the corpus is executed or imported, here or by a
seat.

THE SOURCES (the axis of the dimension's scopes; S1, the tree at the baseline,
is the driver's export and costs nothing). THE SCOPE is the present state only
(owner order, 2026-12-09): what GitHub publishes now, read once per pass, and
no history -- no window, no other ref, no closed item, no edit, no event.
  S2 main's tip         one depth-1 fetch of main into a bare mirror
      (`corpus/git`, ref refs/d18/heads/main), then a prune (`git gc
      --prune=now`), so an earlier pass's tip keeps no object. No other
      branch, tag or pull ref, no commit before the tip, no force-push
      activity.
  S3 GitHub text        the open issue list (open issues and open pull
      requests: title and body as they read now); then one GraphQL query per
      GRAPHQL_BATCH open items for their comments, reviews and review
      comments as they read now. Every pass reads them again: the present
      state is what the last pass read. No closed item, no issue event, no
      timeline, no edit history, no commit comment.
  S4 published          the present releases and each asset under the size
      cap (a zip asset extracted, as ARCHIVES says; one no longer listed by a
      releases list read whole is dropped, its kept answer and its files); the Pages site crawled
      over plain HTTPS from tools/audit/seat/plan_public.py's root; the open
      code-scanning, secret-scanning and Dependabot alert lists; labels and
      milestones as they are now; the wiki's tip, depth 1, when the
      repository row reports one, pruned as S2 is.
  S5 CI                 none: workflow runs, logs, check runs and artifacts
      are history and are not read.
Each source writes one `current state:` not_reached line naming what the
scope leaves out and its enumerator. The cursor records the scope: a cursor
written under the earlier windowed scope (or before it) resumes nothing; the
run clears the corpus that scope stored, starts a new pass and says so in one
line.
MANIFEST.json holds each source's denominator -- enumerator, universe,
examined, not_reached with a reason per unit -- and the scan's state. A unit
GitHub no longer serves (404, 410) is `gone`, read once. A per-item read that
answers an error is a not_reached line of its pass, and the next pass reads
the unit again; only an answer (`answered`) is kept, and a kept answer that
is not `ok` is a not_reached line of every later pass. 

THE READ BUDGET (tvofi 2026-11-15; the rule and its argument are
tools/audit/seat/gh_read.py's, the constants BATCH, MIN_GAP_S, FLOOR_SHARED and
FLOOR_OWN). One serial stream, at least MIN_GAP_S between calls. Before every
BATCH calls it reads `rate_limit` (free) and goes on only while core and
graphql each keep the floor: FLOOR_SHARED on the shared token, FLOOR_OWN with
`--own-identity` (a read-only identity with its own bucket). Below it, or on a
rate-limit answer (a secondary limit, a spent bucket), it writes its cursor and
exits 0 printing `paused`; the next run resumes from the cursor, losing and
repeating no page. Every page is cached with its ETag and re-read with
If-None-Match: a 304 costs nothing against the primary limit, so a later round
pays for what changed. It never calls a search endpoint and never writes: every
call it issues passes gh_read.is_read or gh_read.is_query, or it stops.
GraphQL is paced by cost on top (owner request, 2026-11-22): every query asks
`rateLimit{cost remaining limit resetAt}`, and the next query waits until
c*3600/limit seconds have passed after one of cost c, so the scan spends at most
the hourly limit an hour; when the last cost would take what remains under the
floor it sleeps until resetAt, a reset RESET_WAIT_CAP_S or more away pauses. A
query of GRAPHQL_BATCH items costs at most QUERY_COST_CAP by formula_cost. A
secondary limit naming a Retry-After up to SECONDARY_WAIT_CAP_S is waited out
and the query asked once more; a longer one, a second one, or a spent bucket
pauses. `cost` prints the costs the API answered.
`cost` prints the calls per bucket this scan made (its own count; `gh_calls.py
--top --since <scan start>` prints the shim's, from the log).

ARCHIVES. A zip release asset is extracted only under the corpus. An
archive with a member whose path leaves its directory, a link, or a size or
ratio past the cap is refused whole and recorded in refused.json by the rule
it broke; nothing of it is extracted. WHOSE FAILURE: an archive is read from
memory, so whatever reading it raises is the archive's and is a refusal, an
answer; whatever a call on this host's file system raises is this host's and
is no answer (`each`): the unit is read again by the next pass.

NOT EXERCISED HERE: the self-test drives every path over a stub of `gh`, `git`
and HTTPS. A first real scan confirms each endpoint's shape; one that does not
serve what this file expects becomes a `not_reached` line with the reason,
never a dropped row.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gh_read  # noqa: E402 -- the read rule, the budget and its constants have one owner

REPO = "tvofi/heatpump_optimizer"
SCOPE = "current state"   # the cursor's scope (owner order, 2026-12-09); a cursor of any other is no pass of this one
#: Items per GraphQL query. By GitHub's documented formula (`formula_cost`) one item asks 104 requests -- each
#: review thread's comment list is one request per thread -- so 30 items cost 31 points: at most QUERY_COST_CAP,
#: a query the secondary limit's compute budget is not fed in one call.
GRAPHQL_BATCH = 30
QUERY_COST_CAP = 100
#: A secondary limit naming a Retry-After up to this is waited out and the query asked once more; past it, a pause.
SECONDARY_WAIT_CAP_S = 300
#: A GraphQL reset this far away or more is a pause at the cursor, never a sleep.
RESET_WAIT_CAP_S = 3600
MAX_MEMBER = 64 * 2**20    # one extracted member
MAX_ARCHIVE = 512 * 2**20  # one archive, extracted
MAX_RATIO = 200            # extracted over compressed, per member
MAX_NAME = 255             # bytes of one component of a member's path: past it no common file system stores the name
MAX_DOWNLOAD = 256 * 2**20  # an asset or artifact above this is not_reached: size
MAX_SITE_PAGES = 2000
NOT_REACHED_CAP = 200
SAVE_EVERY = 20

ITEM_QUERY = """query($o:String!,$n:String!){rateLimit{cost remaining limit resetAt} repository(owner:$o,name:$n){%s}}"""
ITEM_FIELDS = """i%d: issueOrPullRequest(number:%d){__typename
 ... on Issue{state comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}}
 ... on PullRequest{state comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}
  reviews(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}
  reviewThreads(first:100){pageInfo{hasNextPage} nodes{comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} path body}}}}}}"""


#: What the remote answers for good. Any other state is no answer -- an HTTP error, a transport failure, a
#: failure of this host (HOST_FAILED), or one computed from a row with no call (`size`, `not a sha`, `no check
#: suite`) -- and is a not_reached line of its pass; the next pass reads the unit again.
ANSWERED = ("ok", "gone")
HOST_FAILED = "error: this host failed"


def answered(state: str) -> bool:
    return state in ANSWERED or state.startswith("refused: ")


def formula_cost(doc: str) -> int:
    """GitHub's documented rate-limit cost of a query document: each connection (a field taking `first` or `last`)
    asks one request per node of its parent, the parent's node count being the product of the first/last values of
    the connections above it; the requests over 100, rounded, at least 1. Both arms of an inline fragment are
    counted, so on a union field this is an upper bound; the API's own figure is each answer's `rateLimit.cost`."""
    requests, scale, pending = 0, [1], None
    for tok in re.finditer(r"\((?P<args>[^)]*)\)|(?P<open>\{)|\}", doc):
        if tok.group("args") is not None:
            n = re.search(r"\b(?:first|last)\s*:\s*(\d+)", tok.group("args"))
            pending = int(n.group(1)) if n else None
            requests += scale[-1] if n else 0
        elif tok.group("open"):
            scale.append(scale[-1] * (pending or 1))
            pending = None
        else:
            scale.pop()
    return max(1, round(requests / 100))


def epoch(stamp) -> "float | None":
    """An ISO 8601 UTC stamp (`2026-11-22T20:00:00Z`) -> seconds since the epoch; None when it is not one."""
    import datetime
    try:
        t = datetime.datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t.timestamp() if t.tzinfo else None


class Paused(Exception):
    """The scan stops at its cursor: the budget floor, or a rate-limit answer."""


def names_directory(name: str) -> bool:
    """Whether a member's name marks a directory: read from the name alone, never `ZipInfo.is_dir`.

    CPython 3.11.5's `is_dir` is `filename[-1] == '/'` and raises IndexError on an empty name (3.12 guards it),
    so the interpreter's zipfile would decide whether an archive's shape raises. An empty name is no directory
    here, and so meets the rule "a member's path is the archive's directory".
    """
    return name.endswith("/")


def archive_refusal(zf: zipfile.ZipFile, dest: Path) -> str:
    """The rule an archive breaks, or "": judged whole, before any member is written."""
    base, total, files, parents = os.path.realpath(dest), 0, set(), set()
    for info in zf.infolist():
        name = info.filename
        if stat.S_ISLNK(info.external_attr >> 16):
            return "a member is a link"
        target = os.path.realpath(os.path.join(base, name))
        if name.startswith(("/", "\\")) or re.match(r"[A-Za-z]:", name) or not (target == base or target.startswith(base + os.sep)):
            return "a member's path leaves the archive's directory"
        if target == base and not names_directory(name):
            return "a member's path is the archive's directory"
        if any(len(part.encode("utf-8", "replace")) > MAX_NAME for part in name.split("/")):
            return "a member's name is past the length cap"
        (parents if names_directory(name) else files).add(target)
        parent = os.path.dirname(target)
        while len(parent) > len(base):  # every directory between the member and the archive's own
            parents.add(parent)
            parent = os.path.dirname(parent)
        if info.file_size > MAX_MEMBER:
            return "a member is past the size cap"
        if info.file_size > MAX_RATIO * max(info.compress_size, 1):
            return "a member is past the ratio cap"
        total += info.file_size
        if total > MAX_ARCHIVE:
            return "the archive is past the size cap"
    if files & parents:
        return "a member's path is both a file and a directory"
    return ""


def read_archive(read):
    """One read of an archive's bytes -> (its value, "") or (None, the class of what it raised).

    The boundary of the archive's own failures. `read` touches only bytes held in memory, so an Exception out
    of it is a function of those bytes, whatever its class (zipfile raises RuntimeError for an encrypted member,
    NotImplementedError for a method it lacks, zlib.error for a corrupt stream, and names no complete set).
    MemoryError alone is this host's, and is raised.
    """
    try:
        return read(), ""
    except MemoryError:
        raise
    except Exception as e:  # noqa: BLE001 -- the boundary is the rule: see the docstring
        return None, type(e).__name__


def safe_extract(data: bytes, dest: Path) -> str:
    """Extract a zip under `dest` -> "" when whole, else the rule the archive broke (and nothing is left under `dest`).

    Whose failure, by what a call reads: opening the archive and decoding a member go through `read_archive`
    and return a rule. Every call on the file system is this host's: its failure is raised as OSError, never
    returned, so no caller can record it as the archive's rule (`Mirror.each` reads it as no answer).
    """
    def member(info):
        with zf.open(info) as src:
            return src.read(MAX_MEMBER + 1)[:MAX_MEMBER]

    zf, bad = read_archive(lambda: zipfile.ZipFile(io.BytesIO(data)))
    if bad:
        return "not a zip archive"
    whole = False
    with zf:
        why = archive_refusal(zf, dest)
        if why:
            return why
        try:
            os.makedirs(dest, mode=0o700, exist_ok=True)  # an archive of no file is whole too, and has its directory
            for info in zf.infolist():
                if names_directory(info.filename):
                    continue
                body, bad = read_archive(lambda: member(info))
                if bad:
                    return f"a member cannot be read ({bad})"
                try:
                    target = Path(os.path.join(dest, info.filename))
                    os.makedirs(target.parent, mode=0o700, exist_ok=True)
                    target.write_bytes(body)
                    os.chmod(target, 0o600)
                except OSError:
                    raise
                except Exception as e:  # noqa: BLE001 -- the names passed archive_refusal: what is left is this host's
                    raise OSError(f"a member could not be written ({type(e).__name__})") from e
            whole = True
        finally:
            if not whole:
                shutil.rmtree(dest, ignore_errors=True)
    return ""


def host_failure(e: BaseException) -> str:
    """The state of a unit this host failed on, naming the errno or the class and nothing of the path."""
    import errno
    return f"{HOST_FAILED} ({errno.errorcode.get(getattr(e, 'errno', None)) or type(e).__name__})"


def links(base: str, html: str) -> list[str]:
    """Same-site links of a page, absolute, fragment and query cut, in order."""
    from urllib.parse import urljoin, urlsplit
    out, root = [], urlsplit(base)
    for m in re.finditer(r"""(?:href|src)\s*=\s*["']([^"'#?]+)""", html, re.I):
        u = urlsplit(urljoin(base, m.group(1)))
        if u.scheme == "https" and u.netloc == root.netloc:
            out.append(f"https://{u.netloc}{u.path}")
    return list(dict.fromkeys(out))


class Mirror:
    def __init__(self, root, *, run, run_bytes, git, http, new_bare, sleep=time.sleep, now=time.time, floor=gh_read.FLOOR_SHARED,
                 repo=REPO, site="", say=print):
        self.root, self.dir = Path(root), Path(root) / "corpus"
        self.run, self.run_bytes, self.git, self.http, self.new_bare = run, run_bytes, git, http, new_bare
        self.sleep, self.now, self.floor, self.repo, self.site, self.say = sleep, now, floor, repo, site, say
        self.cur = self._load("cursor.json", {"lists": {}, "items": {}, "calls": {}, "pass": 0, "state": "new"})
        self.man = self._load("MANIFEST.json", {"sources": {}})
        self.since_budget = gh_read.BATCH  # the first call is preceded by a budget read
        self.gql: dict = {}  # the last GraphQL answer's rateLimit, and when the next query may start
        self.dirty = 0

    # ---- state -------------------------------------------------------------------
    def _load(self, name, default):
        try:
            return json.loads((self.dir / name).read_text())
        except (OSError, ValueError):
            return default

    def _write(self, rel: str, data) -> Path:
        p = self.dir / rel
        os.makedirs(p.parent, mode=0o700, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_bytes(data if isinstance(data, bytes) else data.encode())
        os.chmod(tmp, 0o600)
        os.replace(tmp, p)
        return p

    def save(self):
        self._write("cursor.json", json.dumps(self.cur, indent=1, sort_keys=True) + "\n")
        self._write("MANIFEST.json", json.dumps(self.man, indent=1, sort_keys=True) + "\n")
        self.dirty = 0

    def source(self, s: str) -> dict:
        return self.man["sources"].setdefault(s, {"units": {}, "not_reached": []})

    def unit(self, s: str, name: str, enumerator: str) -> dict:
        return self.source(s)["units"].setdefault(name, {"enumerator": enumerator, "universe": 0, "examined": 0})

    def missed(self, s: str, what: str):
        nr = self.source(s)["not_reached"]
        if what not in nr:
            nr.append(what) if len(nr) < NOT_REACHED_CAP else None
            self.source(s)["not_reached_over_cap"] = self.source(s).get("not_reached_over_cap", 0) + (len(nr) >= NOT_REACHED_CAP)

    def scope_line(self, s: str, text: str):
        """The one `current state:` not_reached line of a source: what the scope leaves out, and its enumerator."""
        self.missed(s, "current state: " + text)

    # ---- the one stream ----------------------------------------------------------
    def _gate(self, argv, bucket: str):
        """Before every call: it is a read, it is no search, the budget holds, the gap has passed."""
        path = argv[3] if argv[2:3] == ["-i"] else (argv[2] if len(argv) > 2 else "")
        query = argv[:2] + argv[3:] if argv[2:3] == ["-i"] else argv  # -i adds the headers to the output, nothing to the call
        if not (gh_read.is_read(argv) or gh_read.is_query(query)) or path.lstrip("/").split("?")[0].split("/")[0] == "search":
            raise AssertionError("corpus_mirror issues only reads, and no search: " + " ".join(argv[:3]))
        if self.since_budget >= gh_read.BATCH:
            low = gh_read.below_floor(gh_read.budget(self.run), self.floor)
            if low:
                raise Paused(f"budget: {', '.join(low)} below {self.floor:.0%} of its limit")
            self.since_budget = 0
        gap = gh_read.MIN_GAP_S if sum(self.cur["calls"].values()) else 0.0
        if bucket == "graphql":
            gap = max(gap, self.graphql_wait())
        if gap > 0:
            self.sleep(gap)
        self.since_budget += 1
        self.cur["calls"][bucket] = self.cur["calls"].get(bucket, 0) + 1

    def graphql_wait(self) -> float:
        """The wait before the next GraphQL query, from the last answer's rateLimit: a token bucket spending at most
        limit/3600 points a second (a query of cost c holds the next one c*3600/limit s), and, when the last cost
        would take what remains under the floor, the time to resetAt. A reset RESET_WAIT_CAP_S or more away pauses."""
        g, now = self.gql, self.now()
        if not g:
            return 0.0
        if g["remaining"] - g["cost"] < self.floor * g["limit"]:
            wait = g["reset"] - now
            if wait >= RESET_WAIT_CAP_S:
                raise Paused(f"budget: graphql would go below {self.floor:.0%} of its limit, and its reset is {wait:.0f} s away")
            return max(wait, g["next"] - now, 0.0)
        return max(g["next"] - now, 0.0)

    def observe(self, rate):
        """Keep a GraphQL answer's `rateLimit{cost remaining limit resetAt}` for `graphql_wait`, and the costs seen."""
        try:
            cost, remaining, limit, reset = int(rate["cost"]), int(rate["remaining"]), int(rate["limit"]), epoch(rate["resetAt"])
        except (TypeError, KeyError, ValueError):
            return
        if limit <= 0 or reset is None:
            return
        self.gql = {"cost": cost, "remaining": remaining, "limit": limit, "reset": reset, "next": self.now() + cost * 3600 / limit}
        seen = self.cur.setdefault("graphql_cost", {})
        seen["last"], seen["max"] = cost, max(seen["max"], cost) if "max" in seen else cost

    def secondary_wait(self, out: str) -> "float | None":
        """The Retry-After (s) of a secondary-limit answer when it is at most SECONDARY_WAIT_CAP_S; else None."""
        after = gh_read.parse_included(out)[1].get("retry-after", "")
        return float(after) if gh_read.SECONDARY in out.lower() and after.isdigit() and int(after) <= SECONDARY_WAIT_CAP_S else None

    def get(self, path: str, etag: str = ""):
        """A conditional REST read -> (state, body, etag): fresh, unchanged, gone or error:<what>."""
        self._gate(["gh", "api", "-i", path], "core")
        state, body, tag, raw = gh_read.read_conditional(self.run, path, etag, self.sleep, now=self.now)
        if state != "failed":
            return state, body, tag
        wait = gh_read.rate_wait(raw, self.now)
        if wait is not None:
            raise Paused(f"rate limit: the answer names a {wait:.0f} s wait")
        status = gh_read.parse_included(raw)[0]
        return ("gone" if status in (404, 410) else f"error: HTTP {status or 'unread'}"), "", etag

    def query(self, doc: str, **fields):
        """A GraphQL query, read with its headers -> (data or None, why). A secondary limit naming a short
        Retry-After is waited out and the query asked once more."""
        argv = ["gh", "api", "-i", "graphql", "-f", "query=" + doc]
        for k, v in fields.items():
            argv += ["-f", f"{k}={v}"]
        self._gate(argv, "graphql")

        def attempt():
            code, out = self.run(argv)
            status, _, body = gh_read.parse_included(out)
            return (body, None) if code == 0 and status is not None and 200 <= status < 300 else (None, out)
        value, failure, _, _ = gh_read.retry(attempt, lambda f: gh_read.included_wait(f, self.now), self.sleep)
        wait = None if failure is None else self.secondary_wait(failure)
        if wait is not None:
            self.sleep(wait)
            value, failure, _, _ = gh_read.retry(attempt, lambda f: gh_read.included_wait(f, self.now), self.sleep)
        if failure is not None:
            if gh_read.RATE_LIMIT in failure.lower():
                raise Paused("rate limit: a GraphQL answer names one")
            return None, gh_read.one_line(failure)[-80:]
        try:
            data = json.loads(value).get("data")
        except (ValueError, AttributeError):
            return None, "not JSON"
        if isinstance(data, dict):
            self.observe(data.pop("rateLimit", None))
        return data, ""

    def download(self, path: str, accept: str = ""):
        """A binary read -> (bytes or None, why)."""
        argv = ["gh", "api", path] + (["-H", f"Accept: {accept}"] if accept else [])
        self._gate(argv, "core")
        code, data, err = self.run_bytes(argv)
        if code == 0:
            return data, ""
        if gh_read.RATE_LIMIT in err.lower():
            raise Paused("rate limit: a download's answer names one")
        gone = re.search(r"HTTP (404|410)", err)
        return None, "gone" if gone else "error: " + gh_read.one_line(err)[-60:]

    # ---- paged lists and per-item reads ---------------------------------------------
    def pages(self, s: str, name: str, path: str, key: str = ""):
        """Walk a paged list from the cursor, one stored page per call; -> its items, from the stored pages."""
        st = self.cur["lists"].setdefault(name, {"next": 1, "etags": {}, "done": False, "pages": 0})
        sep = "&" if "?" in path else "?"
        while not st["done"]:
            n = st["next"]
            state, body, etag = self.get(f"repos/{self.repo}/{path}{sep}per_page={gh_read.PER_PAGE}&page={n}", st["etags"].get(str(n), ""))
            if state == "fresh":
                self._write(f"pages/{name}/{n}.json", body)
                st["etags"][str(n)] = etag
            elif state != "unchanged":
                self.missed(s, f"{name} page {n}: {state}")
                st["done"] = st["failed"] = True
                break
            rows = self._page(name, n, key)
            st["next"], st["pages"] = n + 1, max(st["pages"], n)
            if len(rows) < gh_read.PER_PAGE:
                st["done"] = True
            self.save()  # the cursor write: a resume starts at the page after the last one stored
        items = [x for n in range(1, st["pages"] + 1) for x in self._page(name, n, key)]
        u = self.unit(s, name, f"gh api 'repos/{self.repo}/{path}{sep}per_page=100&page=N' (every page)")
        u["universe"] = u["examined"] = len(items)
        return items

    def listed(self, name: str) -> bool:
        """Whether this pass walked the list `name` to its end with every page answered. Only then is a kept unit it does
        not name gone; past a page that failed, every unit is unknown, never absent, and dropping one is wrong."""
        st = self.cur["lists"].get(name, {})
        return bool(st.get("done")) and not st.get("failed")

    def _page(self, name: str, n: int, key: str):
        try:
            page = json.loads((self.dir / f"pages/{name}/{n}.json").read_text())
        except (OSError, ValueError):
            return []
        page = page.get(key, []) if key and isinstance(page, dict) else page
        return page if isinstance(page, list) else []

    def each(self, s: str, name: str, ids, fetch, enumerator: str):
        """Run `fetch(id) -> state` once per id and pass; a unit that answered (`answered`) is never read again.

        The boundary of this host's own failures: an OSError (a full or failing file system, a program that is
        not there) or MemoryError out of a fetch says nothing of the unit, so it is no answer."""
        done = self.cur["items"].setdefault(name, {})
        u = self.unit(s, name, enumerator)
        ids = [str(i) for i in ids]
        u["universe"] = len(set(ids) | set(done))
        try:
            for i in ids:
                if i in done:
                    if done[i] != "ok":  # an answer kept from an earlier pass is still not reached in this one
                        self.missed(s, f"{name} {i}: {done[i]}")
                    continue
                try:
                    state = fetch(i)
                except (OSError, MemoryError) as e:
                    state = host_failure(e)
                done[i] = state
                if state != "ok":
                    self.missed(s, f"{name} {i}: {state}")
                self.dirty += 1
                if self.dirty >= SAVE_EVERY:
                    self.save()
        finally:
            u["examined"] = sum(1 for v in done.values() if v == "ok")

    # ---- the sources -----------------------------------------------------------------
    def s2(self, origin: str, auth_env: dict):
        mirror = str(self.dir / "git")
        if not os.path.isdir(mirror):
            self.new_bare(mirror)
        u = self.unit("S2", "main", "main's tip: git ls-remote origin refs/heads/main")
        u["universe"] = 1
        self.scope_line("S2", "every ref but main, every commit before main's tip and the force-push activity list are not read "
                        "(enumerator: git ls-remote origin | wc -l, and git rev-list --count origin/main less 1)")
        rc, _ = self.git(["git", "-C", mirror, "fetch", "-q", "--no-tags", "--depth=1", origin, "+refs/heads/main:refs/d18/heads/main"], auth_env)
        if rc != 0:
            self.missed("S2", "the depth-1 fetch of main failed")
            return 1
        u["examined"] = 1
        self.prune("S2", mirror)
        return 0

    def prune(self, s: str, repo: str):
        """After a depth-1 fetch into a kept bare repository: an earlier pass's tip, no longer reachable from a ref,
        is dropped with its objects, so the store holds the present tip and nothing before it."""
        if self.git(["git", "-C", repo, "gc", "-q", "--prune=now"], {})[0] != 0:
            self.missed(s, f"the prune of {Path(repo).name} failed: an earlier pass's tip may keep its objects")

    def s3(self):
        self.scope_line("S3", "closed issues and closed pull requests, issue events, timelines, edit histories and commit comments are "
                        f"not read (enumerator: gh api 'repos/{self.repo}/issues?state=closed&per_page=100&page=N', every page)")
        issues = self.pages("S3", "issues", "issues?state=open&sort=created&direction=asc")
        numbers = sorted(i["number"] for i in issues if isinstance(i, dict) and isinstance(i.get("number"), int)
                         and i.get("state", "open") == "open")  # the list asks open only; a row it serves otherwise is no open item
        owner, repo = self.repo.split("/", 1)
        batches = {f"{b[0]}-{b[-1]}": b for b in (numbers[k:k + GRAPHQL_BATCH] for k in range(0, len(numbers), GRAPHQL_BATCH))}
        kept = self.cur["items"].setdefault("item batches", {})
        if self.listed("issues"):
            for key in [key for key in kept if key not in batches]:
                del kept[key]  # a batch of another partition (an earlier GRAPHQL_BATCH, a last batch since grown) is no unit of this one
            for stale in (self.dir / "graphql" / "items").glob("*.json"):
                if stale.stem not in batches:
                    stale.unlink()  # nor is its file: its items are read again under this partition's keys, and held once
        else:
            self.missed("S3", "item batches: the open issue list was not read whole, so no stored batch is dropped this pass")

        def batch(key):
            data, why = self.query(ITEM_QUERY % "\n".join(ITEM_FIELDS % (n, n) for n in batches[key]), o=owner, n=repo)
            if data is None:
                return "error: " + why
            self._write(f"graphql/items/{key}.json", json.dumps(data))
            if '"hasNextPage": true' in json.dumps(data):
                self.missed("S3", f"items {key}: a comment, review or review-comment list runs past its first page")
            return "ok"
        self.each("S3", "item batches", list(batches), batch, f"the open issue list's numbers, {GRAPHQL_BATCH} per GraphQL query")

    def s4(self, origin: str, auth_env: dict):
        self.scope_line("S4", "closed alerts, and every wiki commit before its tip, are not read (enumerator: gh api "
                        f"'repos/{self.repo}/dependabot/alerts?state=fixed,dismissed,auto_dismissed&per_page=100&page=N', and the "
                        "code-scanning and secret-scanning lists alike, every page)")
        state, body, _ = self.get(f"repos/{self.repo}")
        row = json.loads(body) if state == "fresh" else {}
        releases = self.pages("S4", "releases", "releases")
        assets = {str(a["id"]): a for r in releases if isinstance(r, dict) for a in r.get("assets", []) if isinstance(a, dict) and "id" in a}
        kept = self.cur["items"].setdefault("release assets", {})
        if self.listed("releases"):
            for i in [i for i in kept if i not in assets]:
                del kept[i]  # an asset no longer listed (its release deleted) is no part of the present state
            for stale in (self.dir / "assets").glob("*"):
                if stale.name not in assets:
                    shutil.rmtree(stale) if stale.is_dir() else stale.unlink()  # nor are its files
        else:
            self.missed("S4", "release assets: the releases list was not read whole, so no kept asset is dropped this pass")

        def asset(i):
            if int(assets[i].get("size") or 0) > MAX_DOWNLOAD:
                return "size"
            data, why = self.download(f"repos/{self.repo}/releases/assets/{i}", "application/octet-stream")
            if data is None:
                return why
            if str(assets[i].get("name", "")).lower().endswith(".zip"):
                return self.extract(f"assets/{i}", data)  # read by a seat as files; extracted only here, under the rules
            self._write(f"assets/{i}", data)
            return "ok"
        self.each("S4", "release assets", list(assets), asset, "each release row's asset list")
        for name, path in (("code-scanning alerts", "code-scanning/alerts?state=open"), ("secret-scanning alerts", "secret-scanning/alerts?state=open"),
                           ("dependabot alerts", "dependabot/alerts?state=open"), ("labels", "labels"), ("milestones", "milestones?state=all")):
            self.pages("S4", name, path)
        if row.get("has_wiki"):
            wiki = str(self.dir / "wiki.git")
            base = re.sub(r"(\.git)?/*$", "", origin)
            if not os.path.isdir(wiki):
                self.new_bare(wiki)
            if self.git(["git", "-C", wiki, "fetch", "-q", "--depth=1", base + ".wiki.git", "+HEAD:refs/d18/wiki"], auth_env)[0] != 0:
                self.missed("S4", "the wiki: the repository row reports one and it has no git repository")
            else:
                self.prune("S4", wiki)
        if row.get("has_discussions"):
            self.missed("S4", "discussions: enabled, and this scan reads none (no list is read yet)")
        if self.site:
            self.crawl()

    def crawl(self):
        """The published site, over plain HTTPS with no credential: no API call, so no bucket."""
        seen = self.cur["items"].setdefault("site", {})
        queue = [self.site] + [u for u, v in seen.items() if v == "queued"]
        u = self.unit("S4", "site pages", f"a crawl of same-site links from {self.site}")
        while queue and len(seen) < MAX_SITE_PAGES:
            url = queue.pop(0)
            if seen.get(url) in ("ok", "gone"):
                continue
            status, ctype, data = self.http(url)
            if status != 200:
                seen[url] = "gone"
                self.missed("S4", f"site {hashlib.sha256(url.encode()).hexdigest()[:12]}: HTTP {status}")
                continue
            self._write(f"site/{hashlib.sha256(url.encode()).hexdigest()}", data)
            seen[url] = "ok"
            if "html" in ctype:
                for nxt in links(url, data.decode("utf-8", "replace")):
                    if nxt.startswith(self.site) and nxt not in seen:
                        seen[nxt] = "queued"
                        queue.append(nxt)
        if queue:
            self.missed("S4", f"site: more than {MAX_SITE_PAGES} pages; the rest is not crawled")
        self._write("site/index.json", json.dumps({k: hashlib.sha256(k.encode()).hexdigest() for k, v in seen.items() if v == "ok"}, indent=1))
        u["universe"], u["examined"] = len(seen), sum(1 for v in seen.values() if v == "ok")

    def s5(self):
        self.scope_line("S5", "workflow runs, their logs, check runs and annotations, and artifacts are history and are not read "
                        f"(enumerator: gh api 'repos/{self.repo}/actions/runs?per_page=1' --jq .total_count, and "
                        f"'repos/{self.repo}/actions/artifacts?per_page=1' --jq .total_count)")

    def extract(self, where: str, data: bytes) -> str:
        """An archive's state: `ok`, or refused by the rule it broke, recorded in refused.json."""
        why = safe_extract(data, self.dir / where)
        if not why:
            return "ok"
        rows = self._load("refused.json", [])
        rows.append({"archive": where, "rule": why})
        self._write("refused.json", json.dumps(rows, indent=1) + "\n")
        return "refused: " + why

    # ---- one scan --------------------------------------------------------------------
    def scan(self, only, origin: str, auth_env: dict) -> int:
        """-> 0 complete or paused, 1 a source that could not be read whole in a way a later run cannot repair."""
        if self.cur.get("scope") != SCOPE and self.cur["state"] != "new":
            old = self.cur.get("window", {}).get("spec", "every row")
            self.say(f"corpus_mirror: the cursor was saved under the earlier scope (window {old}); this run reads the current state "
                     "only: nothing is resumed, the corpus that scope stored is cleared, and a new pass starts")
            shutil.rmtree(self.dir)  # its history (a full mirror, closed items, runs) is no part of the present state
            self.cur = {"lists": {}, "items": {}, "calls": {}, "pass": self.cur.get("pass", 0), "state": "complete"}
            self.man = {"sources": {}}
        self.cur["scope"] = SCOPE
        if self.cur["state"] in ("new", "complete"):  # a new pass: every list is walked again, against its cached ETags
            for st in self.cur["lists"].values():
                st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0  # a list now shorter (an item closed) counts only this walk's pages
            self.cur["items"].pop("item batches", None)  # the present state of every open item is read again
            for done in self.cur["items"].values():  # with the not_reached lines cleared below, what gave no answer is asked again
                for i in [i for i, state in done.items() if not answered(state)]:
                    del done[i]
            self.cur["pass"] += 1
            self.cur["calls"] = {}
            for s in self.man["sources"].values():
                s["not_reached"] = []
        self.cur["state"] = "running"
        self.man["scope"] = SCOPE
        self.man.pop("window", None)
        rc = 0
        try:
            if "S2" in only:
                rc |= self.s2(origin, auth_env)
            if "S3" in only:
                self.s3()
            if "S4" in only:
                self.s4(origin, auth_env)
            if "S5" in only:
                self.s5()
        except Paused as e:
            self.cur["state"] = "paused"
            self.man["state"], self.man["pass"] = "paused", self.cur["pass"]
            self.save()
            self.say(f"corpus_mirror: paused ({e}); the next run resumes from the cursor")
            return 0
        self.cur["state"] = "complete"
        self.man["state"], self.man["pass"] = ("incomplete" if rc else "complete"), self.cur["pass"]
        self.save()
        self.say(f"corpus_mirror: {self.man['state']}; calls this pass {json.dumps(self.cur['calls'], sort_keys=True)}")
        return rc


def throwaway_git():
    """tests/throwaway_git.py, the one builder of a repository a tracked script makes: the copy beside this file where
    one is (a self-test mutant runs from a temporary directory), else the tree's."""
    here = Path(__file__).resolve()
    if not (here.parent / "throwaway_git.py").is_file():
        sys.path.insert(0, str(here.parents[3] / "tests"))
    import throwaway_git as tg
    return tg


def _host(token: str):
    """The real runners: gh with the credential in its child's environment only, git with it in a config variable."""
    import base64
    import urllib.request
    env = {**os.environ, "GH_TOKEN": token, "GH_PROMPT_DISABLED": "1"}
    env.pop("HPO_OWNER_ONLY", None)  # the mirror reads conditionally and over GraphQL; its own gate holds it to reads
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    auth = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
            "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {basic}", "GIT_TERMINAL_PROMPT": "0"} if token else {"GIT_TERMINAL_PROMPT": "0"}

    def run(argv):
        p = subprocess.run(argv, capture_output=True, text=True, env=env)
        return p.returncode, p.stdout + p.stderr

    def run_bytes(argv):
        p = subprocess.run(argv, capture_output=True, env=env)
        return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")

    def git(argv, extra):
        p = subprocess.run(argv, capture_output=True, text=True, env={**{k: v for k, v in os.environ.items() if k != "GH_TOKEN"}, **extra})
        return p.returncode, p.stdout

    def http(url):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "corpus-mirror"}), timeout=30) as r:
                return r.status, r.headers.get("Content-Type", ""), r.read(MAX_MEMBER)
        except Exception as e:  # noqa: BLE001 -- any failure is one unreached page
            return getattr(e, "code", 0) or 0, "", b""
    def new_bare(path):
        """A bare repository built the one way a tracked script builds one (tests/throwaway_git.py): no global
        config, no auto-maintenance. Not a throwaway: it is the mirror, and it stays."""
        os.makedirs(path, mode=0o700, exist_ok=True)
        throwaway_git().throwaway_git_init(path, "-q", "--bare")
    return run, run_bytes, git, http, new_bare, auth


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test(Path(__file__), mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=["run", "cost"])
    ap.add_argument("--private-root", required=True)
    ap.add_argument("--token-fd", type=int)
    ap.add_argument("--own-identity", action="store_true")
    ap.add_argument("--only", default="S2,S3,S4,S5")
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--site", default="https://tvofi.github.io/heatpump_optimizer/")
    a = ap.parse_args(argv)
    root = Path(a.private_root)
    if not root.is_absolute() or stat.S_IMODE(os.stat(root).st_mode) != 0o700:
        print("corpus_mirror: REFUSED the private root is an absolute path of mode 700")
        return 2
    if a.cmd == "cost":
        cur = json.loads((root / "corpus" / "cursor.json").read_text())
        print(f"corpus_mirror: pass {cur['pass']} ({cur['state']}), calls per bucket {json.dumps(cur['calls'], sort_keys=True)}, "
              f"GraphQL cost per query as answered {json.dumps(cur.get('graphql_cost', {}), sort_keys=True)}")
        return 0
    if a.token_fd is None:
        print("corpus_mirror: REFUSED --token-fd names the descriptor the read credential is on (never a variable or an argument)")
        return 2
    with os.fdopen(a.token_fd) as f:
        token = f.read().strip()
    only = [s for s in a.only.split(",") if s]
    if not only or any(s not in ("S2", "S3", "S4", "S5") for s in only):
        print("corpus_mirror: REFUSED --only takes S2, S3, S4 and S5")
        return 2
    os.umask(0o077)
    run, run_bytes, git, http, new_bare, auth = _host(token)
    m = Mirror(root, run=run, run_bytes=run_bytes, git=git, http=http, new_bare=new_bare, repo=a.repo, site=a.site,
               floor=gh_read.FLOOR_OWN if a.own_identity else gh_read.FLOOR_SHARED)
    return m.scan(only, f"https://github.com/{a.repo}", auth)


SELF_TEST_MARK = "# ---" + "--- self-test: mutants edit only the code above this line"
# ------ self-test: mutants edit only the code above this line


class Stub:
    """GitHub, git and the site, as far as the mirror asks; it records every call and can answer a limit once."""

    def __init__(self, n_issues=250, runs=3, ls=None, hostile=None):
        self.calls, self.sleeps, self.clock = [], [], 1000.0
        self.issues = [{"number": i + 1, "title": f"t{i + 1}"} for i in range(n_issues)]
        self.runs = [{"id": 900 + i, "created_at": f"2026-11-0{i + 1}T00:00:00Z", "check_suite_id": 70 + i} for i in range(runs)]
        self.remaining = {"core": 5000, "graphql": 5000}
        self.limit_at = {}       # call index -> the output a limit answer carries
        self.ls = ls if ls is not None else "a\trefs/heads/main\nb\trefs/tags/v1\nc\trefs/pull/7/head\nd\tHEAD\n"
        self.hostile = hostile or {}
        self.fresh: list[str] = []   # every path answered 200, in order
        self.limit_download = 0  # the nth download answers a rate limit, once
        self.down: set[str] = set()  # a read whose path holds one of these answers 502, every time
        self.downloads: list[str] = []
        self.events: list[tuple] = []  # ("call", argv) and ("sleep", s), in order
        # GraphQL's own bucket, as each answer's rateLimit reports it: one query spends gql_cost, the reset refills it
        self.gql_cost, self.gql_limit, self.gql_remaining, self.gql_min = 1, 5000, 5000, 5000
        self.gql_reset = int(self.clock) + 1800
        self.artifacts = [{"id": 5, "size_in_bytes": 10}, {"id": 6, "expired": True}]
        self.releases = [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901, 902)]}]  # zip assets
        self.gone: set[str] = set()  # a download whose path holds one of these answers 404, every time
        self.git_fail = False
        self.gc_fail = False  # every gc --prune=now answers 128
        self.has_wiki = False  # the repository row's has_wiki
        self.gql_fail: list = []  # the next GraphQL calls answer these outputs (exit 1), or these (exit code, output), in order
        self.gql_clocks: list[float] = []  # the clock at each GraphQL call

    def sleep(self, s):
        self.sleeps.append(s)
        self.events.append(("sleep", s))
        self.clock += s

    def graphql(self, argv):
        """A GraphQL answer, its headers included when argv asks -i; a rateLimit only when the query asks one, as GitHub."""
        included, asked = argv[2] == "-i", any(a.startswith("query=") and "rateLimit{" in a for a in argv)
        self.gql_clocks.append(self.clock)
        if self.gql_fail:
            f_ = self.gql_fail.pop(0)
            return f_ if isinstance(f_, tuple) else (1, f_)
        while self.clock >= self.gql_reset:
            self.gql_remaining, self.gql_reset = self.gql_limit, self.gql_reset + 3600
        self.gql_remaining -= self.gql_cost
        self.gql_min = min(self.gql_min, self.gql_remaining)
        import datetime
        reset = datetime.datetime.fromtimestamp(self.gql_reset, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rate = {"rateLimit": {"cost": self.gql_cost, "remaining": self.gql_remaining, "limit": self.gql_limit, "resetAt": reset}} if asked else {}
        body = json.dumps({"data": {**rate, "repository": {"i1": {"__typename": "Issue"}}}})
        return 0, (self.inc(200, [], body) if included else body)

    def gql_gaps(self):
        """The sleep just before each GraphQL call (None: no sleep)."""
        out, last = [], None
        for kind, x in self.events:
            if kind == "sleep":
                last = x
            elif x[:2] == ["gh", "api"] and "graphql" in x[2:4]:
                out.append(last)
                last = None
            elif x != ["gh", "api", "rate_limit"]:
                last = None
        return out

    @staticmethod
    def inc(status, headers=(), body="", tail=""):
        return f"HTTP/2.0 {status}\r\n" + "".join(f"{k}: {v}\r\n" for k, v in headers) + "\r\n" + body + tail

    def rows(self, path):
        base = path.split("?")[0]
        if base.endswith("/issues"):
            return self.issues
        if base.endswith("/actions/runs"):
            return {"workflow_runs": self.runs}
        if base.endswith("/actions/artifacts"):
            return {"artifacts": self.artifacts}
        if base.endswith("/releases"):
            return self.releases
        return []

    def run(self, argv):
        self.calls.append(list(argv))
        self.events.append(("call", list(argv)))
        if argv == ["gh", "api", "rate_limit"]:
            return 0, json.dumps({"resources": {k: {"limit": 5000, "remaining": v, "reset": 9999} for k, v in self.remaining.items()}})
        k = sum(1 for c in self.calls if c != ["gh", "api", "rate_limit"])
        if k in self.limit_at:
            return 1, self.limit_at.pop(k)
        if "graphql" in argv[2:4]:
            return self.graphql(argv)
        path = argv[3]
        if any(d in path for d in self.down):
            return 1, self.inc(502, [], "", "gh: Bad Gateway (HTTP 502)\n")
        etag = argv[argv.index("-H") + 1].split(": ", 1)[1] if "-H" in argv else ""
        from urllib.parse import parse_qs, urlsplit
        page = parse_qs(urlsplit(path).query).get("page")
        if "/check-suites/" in path:
            body = {"check_runs": [{"id": 1, "output": {"annotations_count": 0}}]}
        elif path.count("/") == 2 and "?" not in path:
            body = {"has_wiki": self.has_wiki}
        else:
            rows = self.rows(path)
            n = int(page[0]) if page else 1
            cut = lambda xs: xs[(n - 1) * 100:n * 100]  # noqa: E731
            body = {k: cut(v) for k, v in rows.items()} if isinstance(rows, dict) else cut(rows)
        tag = 'W/"' + hashlib.sha256((path + json.dumps(body)).encode()).hexdigest()[:8] + '"'  # an ETag of the content, as GitHub's
        if etag == tag:
            return 1, self.inc(304, [("Etag", tag)], "", "gh: HTTP 304\n")
        self.fresh.append(path)
        return 0, self.inc(200, [("Etag", tag)], json.dumps(body))

    def run_bytes(self, argv):
        self.calls.append(list(argv))
        path = argv[2]
        if self.limit_download and len(self.downloads) + 1 == self.limit_download:
            self.limit_download = 0
            return 1, b"", "gh: API rate limit exceeded (HTTP 403)"
        self.downloads.append(path)
        if any(g_ in path for g_ in self.gone):
            return 1, b"", "gh: Not Found (HTTP 404)"
        if any(d in path for d in self.down):
            return 1, b"", "gh: Bad Gateway (HTTP 502)"
        if path in self.hostile:
            return 0, self.hostile[path], ""
        if re.search(r"/assets/9\d\d$", path):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr("job/1_step.txt", "log line\n")
            return 0, buf.getvalue(), ""
        return 0, b"asset", ""

    def git(self, argv, env):
        self.calls.append(list(argv))
        if "fetch" in argv and self.git_fail:
            return 128, ""
        if "gc" in argv and self.gc_fail:
            return 128, ""
        return 0, ""

    def new_bare(self, path):
        self.calls.append(["new-bare", path])

    def http(self, url):
        self.calls.append(["https", url])
        if url.endswith("/site/"):
            return 200, "text/html", b'<a href="a.html">a</a><a href="https://elsewhere.example/x">x</a><a href="/other/y">y</a>'
        if url.endswith("/site/a.html"):
            return 200, "text/html", b'<a href="./">home</a><a href="gone.html">g</a>'
        return 404, "", b""


def zip_of(members, link=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in members:
            z.writestr(name, data)
        if link:
            info = zipfile.ZipInfo(link)
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(info, "/etc/passwd")
    return buf.getvalue()


def unreadable_zips() -> dict[str, bytes]:
    """Archives that pass every rule on their names and sizes and whose one member cannot be decoded, by shape."""
    import struct
    plain = zip_of([("m.txt", "hello " * 40)])
    local, central = plain.find(b"PK\x03\x04"), plain.find(b"PK\x01\x02")
    name_len, extra_len = struct.unpack_from("<HH", plain, local + 26)
    start, size = local + 30 + name_len + extra_len, struct.unpack_from("<I", plain, local + 18)[0]

    def patched(fmt, local_off, central_off, value):
        b = bytearray(plain)
        struct.pack_into(fmt, b, local + local_off, value)
        struct.pack_into(fmt, b, central + central_off, value)
        return bytes(b)
    corrupt, short = bytearray(plain), bytearray(plain)
    corrupt[start:start + size] = b"\xff" * size
    short[start + 2:start + size] = b"\x00" * (size - 2)
    two = bytearray(zip_of([("first.txt", "x"), ("m.txt", "hello " * 40)]))
    second = two.find(b"PK\x03\x04", 4)
    name_len, extra_len = struct.unpack_from("<HH", two, second + 26)
    at, n = second + 30 + name_len + extra_len, struct.unpack_from("<I", two, second + 18)[0]
    two[at:at + n] = b"\xff" * n
    return {"its encrypted flag is set": patched("<H", 6, 8, 1), "its compression method is not implemented": patched("<H", 8, 10, 99),
            "its deflate stream is corrupt": bytes(corrupt), "its stream does not hold what its header says": bytes(short),
            "a later member's stream is corrupt, after one that was written": bytes(two)}


def byte_changes(data: bytes):
    """Every archive one byte away from `data`: each offset set to 0x00 and 0xff and with its low and high bit flipped."""
    for k in range(len(data)):
        for v in {0, 0xff, data[k] ^ 1, data[k] ^ 0x80} - {data[k]}:
            yield data[:k] + bytes([v]) + data[k + 1:]


class LocalFailure:
    """While held, the first `count` writes of a file whose path holds `part` fail as this host's file system would."""

    def __init__(self, part: str, error: BaseException, count: int = 1):
        self.part, self.error, self.left, self.real = part, error, count, Path.write_bytes

    def __enter__(self):
        outer = self

        def write_bytes(path, data):
            if outer.left and outer.part in str(path):
                outer.left -= 1
                raise outer.error
            return outer.real(path, data)
        Path.write_bytes = write_bytes
        return self

    def __exit__(self, *exc):
        Path.write_bytes = self.real


def node_fields(doc: str) -> list[tuple[str, set]]:
    """Each `nodes{...}` selection of a query document, in order: the connection it lists and the fields it asks at its
    own level (a nested selection is cut, its field name kept)."""
    out = []
    for mt in re.finditer(r"(\w+)\(first:\d+\)\{pageInfo\{hasNextPage\} nodes\{", doc):
        k, depth, top = mt.end(), 1, []
        while depth:
            ch = doc[k]
            depth += (ch == "{") - (ch == "}")
            top.append(ch if depth == 1 and ch != "}" else "")
            k += 1
        out.append((mt.group(1), set(re.sub(r"\(first:\d+\)", "", "".join(top)).split())))
    return out


def git_source(where: Path, env: dict) -> str:
    """A real repository with one commit on main; -> its file:// URL (depth needs a transport, not a path)."""
    where.mkdir(parents=True, exist_ok=True)
    throwaway_git().throwaway_git_init(where, "-q", "-b", "main")
    tip(where, env)
    return where.as_uri()


def tip(where: Path, env: dict) -> str:
    """One more commit on the source's main; -> its id."""
    subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c"],
                   env=env, check=True)
    return subprocess.run(["git", "-C", str(where), "rev-parse", "HEAD"], env=env, capture_output=True, text=True).stdout.strip()


def _raises(f, args) -> bool:
    try:
        f(*args)
    except ValueError:
        return True
    return False


def cases(m) -> dict[str, bool]:
    import contextlib
    import errno
    import tempfile
    r: dict[str, bool] = {}
    site = "https://example.invalid/site/"
    sec = Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")
    spent = Stub.inc(403, [("X-Ratelimit-Remaining", "0"), ("X-Ratelimit-Reset", "4600")], '{"message": "API rate limit exceeded"}', "gh: (HTTP 403)\n")

    def mirror(root, stub, only=("S3",), floor=None, said=None):
        mm = m.Mirror(root, run=stub.run, run_bytes=stub.run_bytes, git=stub.git, http=stub.http, new_bare=stub.new_bare, sleep=stub.sleep,
                      now=lambda: stub.clock, repo="o/r", site=site, say=(said if said is not None else []).append,
                      **({} if floor is None else {"floor": floor}))
        try:
            return mm, mm.scan(list(only), "https://example.invalid/o/r", {})
        except AssertionError as e_:  # the gate refused a call: a FAIL of every case that scans, never a traceback
            return mm, f"REFUSED {e_}"

    def issue_pages(stub):
        return [p for p in stub.fresh if "/issues?" in p]

    with tempfile.TemporaryDirectory() as td:
        # The null control first: no limit answer, one pass, every page once.
        a = Stub()
        ma, rc = mirror(Path(td) / "a", a)
        whole = sorted(x["number"] for x in ma.pages("S3", "issues", "issues?state=open&sort=created&direction=asc"))
        r["scan null: with no limit answer one pass reads every page once and completes"] = \
            rc == 0 and ma.cur["state"] == "complete" and whole == list(range(1, 251)) and len(issue_pages(a)) == 3 \
            and len(set(issue_pages(a))) == 3
        r["budget: rate_limit is read before the first call, and the gap is kept between calls"] = \
            a.calls[0] == ["gh", "api", "rate_limit"] and a.events[1][0] == "call" and len(a.sleeps) >= len(a.fresh) - 1 and set(a.sleeps) == {m.gh_read.MIN_GAP_S}
        r["reads only: every gh call is a read or a query, and none names a search endpoint"] = \
            all(m.gh_read.is_read(c) or m.gh_read.is_query(c[:2] + c[3:] if c[2:3] == ["-i"] else c) for c in a.calls if c[:1] == ["gh"]) \
            and not any("search" in " ".join(c) for c in a.calls)
        for label, answer in (("a secondary limit naming a long Retry-After", sec), ("a spent core bucket", spent)):
            b, said = Stub(), []
            b.limit_at = {2: answer}  # the second page's read
            mb, rc1 = mirror(Path(td) / label[:9], b, said=said)
            first = list(issue_pages(b))
            state1, slept = mb.cur["state"], [s for s in b.sleeps if s > 60]
            mb2, rc2 = mirror(Path(td) / label[:9], b)
            got = sorted(x["number"] for x in mb2.pages("S3", "issues", "issues?state=open&sort=created&direction=asc"))
            r[f"pause: {label} pauses the scan at its cursor, exit 0, without sleeping the wait out"] = \
                rc1 == 0 and state1 == "paused" and len(first) == 1 and slept == [] and any("paused" in s for s in said)
            r[f"resume: after {label} the union of pages read is the whole list, and no page is read twice"] = \
                rc2 == 0 and mb2.cur["state"] == "complete" and got == whole and sorted(issue_pages(b)) == sorted(issue_pages(a)) \
                and len(issue_pages(b)) == len(set(issue_pages(b)))
        k = Stub()
        boom = k.run

        def dying(argv):
            if "page=2" in " ".join(argv):
                raise KeyboardInterrupt  # the process is killed mid-list: no handler runs
            return boom(argv)
        try:
            m.Mirror(Path(td) / "crash", run=dying, run_bytes=k.run_bytes, git=k.git, http=k.http, new_bare=k.new_bare, sleep=k.sleeps.append,
                     repo="o/r", say=lambda s_: None).scan(["S3"], "x", {})
        except KeyboardInterrupt:
            pass
        mk, rc = mirror(Path(td) / "crash", k)
        r["crash: a scan killed mid-list resumes at the page after the last one stored, re-reading none"] = \
            rc == 0 and sorted(issue_pages(k)) == sorted(issue_pages(a)) and len(issue_pages(k)) == 3
        c = Stub()
        c.remaining = {"core": 2999, "graphql": 5000}
        mc, rc = mirror(Path(td) / "floor", c)
        r["floor: a core bucket under 60 % pauses before any read, and the same bucket passes the own-identity floor"] = \
            rc == 0 and mc.cur["state"] == "paused" and c.fresh == [] \
            and mirror(Path(td) / "floor-own", Stub(), floor=m.gh_read.FLOOR_OWN)[0].cur["state"] == "complete" \
            and (lambda s: (setattr(s, "remaining", {"core": 2999, "graphql": 5000}), mirror(Path(td) / "floor-own2", s, floor=m.gh_read.FLOOR_OWN)[0].cur["state"])[1])(Stub()) == "complete"
        d = Stub()
        md, _ = mirror(Path(td) / "a", d)   # a second pass over the first scan's cache
        r["incremental: a second pass re-reads every list with If-None-Match and stores nothing new on a 304"] = \
            md.cur["pass"] == 2 and issue_pages(d) == [] and sum(1 for c_ in d.calls if "-H" in c_) >= 3 \
            and sorted(x["number"] for x in md.pages("S3", "issues", "issues?state=open&sort=created&direction=asc")) == whole
        g = Stub(hostile={"repos/o/r/releases/assets/900": zip_of([("ok.txt", "x"), ("../../escape.txt", "x")]),
                          "repos/o/r/releases/assets/901": zip_of([("ok.txt", "x")], link="l"),
                          "repos/o/r/releases/assets/902": zip_of([("bomb.txt", "0" * (m.MAX_RATIO * 2000))])})
        mg, rc = mirror(Path(td) / "s5", g, only=("S4",))
        corpus = Path(td) / "s5" / "corpus"
        refused = json.loads((corpus / "refused.json").read_text()) if (corpus / "refused.json").exists() else []
        r["archives: a traversing member, a link and a ratio bomb are each refused whole, by rule, and nothing of them is extracted"] = \
            {x["archive"]: x["rule"] for x in refused} == {"assets/900": "a member's path leaves the archive's directory",
                                                            "assets/901": "a member is a link", "assets/902": "a member is past the ratio cap"} \
            and not (corpus / "assets").exists() and not (Path(td) / "escape.txt").exists() and not (Path(td) / "s5" / "escape.txt").exists() \
            and len([x for x in mg.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")]) == 3
        gd = Stub()
        gd.gone = {"/assets/901"}
        mirror(Path(td) / "gone", gd, only=("S4",))
        mgd, _ = mirror(Path(td) / "gone", gd, only=("S4",))
        r["assets: an asset found gone is an answer, and a later pass does not download it again"] = \
            mgd.cur["items"]["release assets"].get("901") == "gone" and sum(1 for d_ in gd.downloads if d_.endswith("/assets/901")) == 1
        mirror(Path(td) / "s5", g, only=("S4",))
        r["archives: a refused archive is an answer, and a later pass does not download it again"] = \
            sorted(d_ for d_ in g.downloads if "/assets/90" in d_) == sorted(f"repos/o/r/releases/assets/{n}" for n in (900, 901, 902))
        shapes = {"a member named for the directory itself": [(".", "x")], "the same through a parent": [("ok.txt", "x"), ("a/..", "x")],
                  "a file that is also a directory": [("a", "x"), ("a/b", "y")], "a directory that is also a file": [("a/b", "y"), ("a", "x")],
                  "a directory entry and a file of one name": [("a/", ""), ("a", "x")]}
        got = {}
        for n_, (label, members) in enumerate(shapes.items()):
            try:
                got[label] = m.safe_extract(zip_of(members), Path(td) / "shape" / str(n_)), (Path(td) / "shape" / str(n_)).exists()
            except Exception as e_:  # the defect: the archive's shape reaches the caller as a traceback
                got[label] = type(e_).__name__, None
        r["archives: a member that is the directory itself, or a path that is both a file and a directory, is refused whole by rule and never raises"] = \
            got == {**{label: ("a member's path is both a file and a directory", False) for label in shapes},
                    "a member named for the directory itself": ("a member's path is the archive's directory", False),
                    "the same through a parent": ("a member's path is the archive's directory", False)}
        buf_ = io.BytesIO()
        with zipfile.ZipFile(buf_, "w") as z_:
            z_.writestr(zipfile.ZipInfo(""), "x")  # built before the patch below: writestr reads the name too
        real_is_dir = m.zipfile.ZipInfo.is_dir
        m.zipfile.ZipInfo.is_dir = lambda self: self.filename[-1] == "/"  # CPython 3.11.5's body: IndexError on ""
        try:
            empty = m.safe_extract(buf_.getvalue(), Path(td) / "shape" / "empty"), (Path(td) / "shape" / "empty").exists()
        except Exception as e_:  # the defect: the interpreter's zipfile decides, and raises
            empty = "RAISED " + type(e_).__name__, None
        finally:
            m.zipfile.ZipInfo.is_dir = real_is_dir
        r["archives: a member with an empty name is refused whole as the directory itself, read from the name under any interpreter's ZipInfo.is_dir"
          + ("" if empty[1] is False else f"; got {empty}")] = empty == ("a member's path is the archive's directory", False)
        try:
            long_name = m.safe_extract(zip_of([("ok.txt", "x"), ("n" * 300, "x")]), Path(td) / "shape" / "long"), (Path(td) / "shape" / "long").exists()
        except Exception as e_:
            long_name = type(e_).__name__, None
        r["archives: a member whose name is past the length cap is refused whole by rule, and one at the cap extracts"] = \
            long_name == ("a member's name is past the length cap", False) \
            and m.safe_extract(zip_of([("d/" + "n" * m.MAX_NAME, "x")]), Path(td) / "shape" / "cap") == ""
        with LocalFailure("/second.txt", OSError(errno.EIO, "Input/output error")):
            try:
                partial = m.safe_extract(zip_of([("first.txt", "x"), ("second.txt", "y")]), Path(td) / "shape" / "partial")
            except OSError as e_:
                partial = e_
        r["archives: a write this host fails is raised, never returned as the archive's rule, and what was written before it is removed"] = \
            isinstance(partial, OSError) and partial.errno == errno.EIO and not (Path(td) / "shape" / "partial").exists()
        try:  # a directory entry written as a file raises here: a FAIL line, never a traceback that names no case
            nested = m.safe_extract(zip_of([("./", ""), ("a", "x"), ("b/", ""), ("b/c", "y"), ("b/d/e", "z")]), Path(td) / "shape" / "ok") == "" \
                and sorted(str(f.relative_to(Path(td) / "shape" / "ok")) for f in (Path(td) / "shape" / "ok").rglob("*") if f.is_file()) == ["a", "b/c", "b/d/e"] \
                and m.safe_extract(zip_of([("only/", "")]), Path(td) / "shape" / "nofile") == "" and (Path(td) / "shape" / "nofile").is_dir()
        except Exception:  # noqa: BLE001 -- any raise is this case's failure
            nested = False
        r["archives null: nested files, a directory entry and a repeated ancestor extract whole"] = nested
        s_ = Stub(hostile={"repos/o/r/releases/assets/901": zip_of([("a", "x"), ("a/b", "y")])})
        try:
            ms, rc = mirror(Path(td) / "s5shape", s_, only=("S4",))
        except OSError:  # the defect: the scan dies with its cursor unsaved
            ms, rc = m.Mirror(Path(td) / "none", run=s_.run, run_bytes=s_.run_bytes, git=s_.git, http=s_.http, new_bare=s_.new_bare, repo="o/r"), None
        r["archives: an archive of such a shape is recorded as refused, the scan completes, and the other runs are read"] = \
            rc == 0 and ms.cur["state"] == "complete" and ms.cur["items"].get("release assets") == {"900": "ok", "901": "refused: a member's path is both a file and a directory", "902": "ok"} \
            and ms._load("refused.json", []) == [{"archive": "assets/901", "rule": "a member's path is both a file and a directory"}]
        logs_of = lambda stub, n_: sum(1 for d_ in stub.downloads if d_.endswith(f"assets/{n_}"))  # noqa: E731
        unreadable = unreadable_zips()
        got = {}
        for n_, (label, data) in enumerate(unreadable.items()):
            try:
                got[label] = m.safe_extract(data, Path(td) / "unread" / str(n_)), (Path(td) / "unread" / str(n_)).exists()
            except Exception as e_:  # the defect: what the reader raises reaches the caller
                got[label] = "RAISED " + type(e_).__name__, None
        r["archives: a member that cannot be read (encrypted, an unimplemented method, a corrupt or short stream) is refused whole and never raises"
          + ("" if all(v[1] is False for v in got.values()) else f"; got {got}")] = \
            all(why.startswith("a member cannot be read (") and there is False for why, there in got.values()) and len(got) == 5
        try:
            no_zip = m.safe_extract(b"no archive at all", Path(td) / "unread" / "none"), m.safe_extract(b"", Path(td) / "unread" / "none")
        except Exception as e_:
            no_zip = type(e_).__name__
        r["archives: bytes that open as no archive are refused by that rule"] = no_zip == ("not a zip archive", "not a zip archive")
        for label, data in unreadable.items():
            u_ = Stub(hostile={"repos/o/r/releases/assets/901": data})
            try:
                mu, rc = mirror(Path(td) / ("s5u" + str(len(label))), u_, only=("S4",))
                state, items, rows = mu.cur["state"], mu.cur["items"].get("release assets", {}), mu._load("refused.json", [])
            except Exception as e_:  # the defect: the scan dies with its cursor unsaved
                rc, state, items, rows = None, "RAISED " + type(e_).__name__, {}, []
            r[f"archives: through a scan, a logs archive where {label} is recorded as refused, the scan completes and the other runs are read"] = \
                rc == 0 and state == "complete" and {k_: v_ for k_, v_ in items.items() if k_ != "901"} == {"900": "ok", "902": "ok"} \
                and items.get("901", "").startswith("refused: a member cannot be read (") and [x["archive"] for x in rows] == ["assets/901"]
        raised, n_changed = [], 0
        for seed in (zip_of([("m.txt", "hello " * 8)]), zip_of([("a", "x"), ("b/c", "y")]), (lambda b_: (zipfile.ZipFile(b_, "w").writestr("s", "stored"), b_.getvalue())[1])(io.BytesIO())):
            for n_changed, data in enumerate(byte_changes(seed), n_changed + 1):
                try:
                    if not isinstance(m.safe_extract(data, Path(td) / "fuzz"), str):
                        raised.append("no rule")
                except Exception as e_:
                    raised.append(type(e_).__name__)
                shutil.rmtree(Path(td) / "fuzz", ignore_errors=True)
        r[f"archives: each of {n_changed} archives one byte away from a well-formed one extracts or is refused by a rule, and none raises"
          + (f"; raised {sorted(set(raised))}" if raised else "")] = not raised and n_changed > 1000
        for label, error in (("its file system is full (ENOSPC)", OSError(errno.ENOSPC, "No space left on device")),
                             ("a write fails with no OSError", ValueError("synthetic"))):
            w = Stub()
            with LocalFailure("/assets/901/", error):
                try:
                    mw, rc1 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S4",))
                    st1, nr1 = mw.cur["items"]["release assets"].get("901", ""), [x for x in mw.man["sources"]["S4"]["not_reached"] if x.startswith("release assets 901")]
                except Exception as e_:
                    rc1, st1, nr1 = None, "RAISED " + type(e_).__name__, []
            first = logs_of(w, 901)
            mw2, rc2 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S4",))
            r[f"local failure: a healthy archive this host could not write because {label} is no answer: not_reached in its pass, nothing refused, nothing left, downloaded again by the next pass and examined"] = \
                rc1 == 0 and st1.startswith("error: this host") and len(nr1) == 1 and (first, logs_of(w, 901)) == (1, 2) and rc2 == 0 \
                and mw2.cur["items"]["release assets"] == {"900": "ok", "901": "ok", "902": "ok"} and mw2._load("refused.json", []) == [] \
                and mw2.man["sources"]["S4"]["units"]["release assets"]["examined"] == 3 \
                and not [x for x in mw2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")]
        y = Stub()
        real_read = m.zipfile.ZipExtFile.read
        m.zipfile.ZipExtFile.read = lambda *a_, **k_: (_ for _ in ()).throw(MemoryError())
        try:
            my, rc1 = mirror(Path(td) / "s5mem", y, only=("S4",))
            states = set(my.cur["items"]["release assets"].values())
        except BaseException as e_:  # noqa: BLE001 -- MemoryError is no Exception's child
            rc1, states = None, {"RAISED " + type(e_).__name__}
        finally:
            m.zipfile.ZipExtFile.read = real_read
        r["local failure: memory running out while a member is read is this host's failure, never the archive's rule"] = \
            rc1 == 0 and len(states) == 1 and all(st.startswith("error: this host") for st in states) and my._load("refused.json", []) == []
        o_ = Stub()
        o_.releases = [{"assets": [{"id": 3, "size": 4}]}]
        with LocalFailure("/assets/3", OSError(errno.EIO, "Input/output error")):
            try:
                mo, rc1 = mirror(Path(td) / "s4w", o_, only=("S4",))
                st1 = mo.cur["items"]["release assets"].get("3", "")
            except Exception as e_:
                rc1, st1 = None, "RAISED " + type(e_).__name__
        mo2, rc2 = mirror(Path(td) / "s4w", o_, only=("S4",))
        r["local failure: every per-item read holds the rule: an asset this host could not store is no answer and is read again"] = \
            rc1 == 0 and st1.startswith("error: this host") and rc2 == 0 and mo2.cur["items"]["release assets"] == {"3": "ok"} \
            and sum(1 for d_ in o_.downloads if d_.endswith("/assets/3")) == 2
        bad = Stub(hostile={"repos/o/r/releases/assets/901": unreadable["its deflate stream is corrupt"]})
        try:
            mirror(Path(td) / "s5bad", bad, only=("S4",))
            mb2, rc2 = mirror(Path(td) / "s5bad", bad, only=("S4",))
        except Exception:
            mb2, rc2 = mirror(Path(td) / "s5none", Stub(), only=("S4",))[0], None
        r["local failure null: an archive that is itself bad stays refused: the next pass downloads it no second time and still lists it not_reached"] = \
            rc2 == 0 and logs_of(bad, 901) == 1 and mb2.cur["items"]["release assets"]["901"].startswith("refused: ") \
            and len([x for x in mb2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets 901: refused: ")]) == 1 \
            and (mb2.man["sources"]["S4"]["units"]["release assets"]["universe"], mb2.man["sources"]["S4"]["units"]["release assets"]["examined"]) == (3, 2)
        t = Stub()
        t.down = {"/assets/901"}
        mt, rc1 = mirror(Path(td) / "s5t", t, only=("S4",))
        unit1, nr1 = dict(mt.man["sources"]["S4"]["units"]["release assets"]), list(mt.man["sources"]["S4"]["not_reached"])
        asked1 = sum(1 for c_ in t.calls if "/assets/901" in " ".join(c_))
        t.down, n_before = set(), len(t.calls)
        mt2, rc2 = mirror(Path(td) / "s5t", t, only=("S4",))
        later = [" ".join(c_) for c_ in t.calls[n_before:]]
        r["transient: a read that answers an error is not_reached in its pass and is read again by the next, where it is examined"] = \
            rc1 == 0 and (unit1["universe"], unit1["examined"]) == (3, 2) and [x for x in nr1 if x.startswith("release assets 901: error")] != [] and asked1 >= 1 \
            and mt2.man["sources"]["S4"]["units"]["release assets"]["examined"] == 3 \
            and not [x for x in mt2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")] \
            and mt2.cur["items"]["release assets"] == {"900": "ok", "901": "ok", "902": "ok"}
        r["transient null: the pass that re-reads it reads no answered unit again"] = \
            sum(1 for c_ in later if "/assets/901" in c_) == 1 and not any("/assets/900" in c_ or "/assets/902" in c_ for c_ in later)
        h = Stub()
        mh, rc = mirror(Path(td) / "s4ok", h, only=("S4",))
        n_assets = sum(1 for d_ in h.downloads if "/assets/90" in d_)
        mirror(Path(td) / "s4ok", h, only=("S4",))
        step = Path(td) / "s4ok" / "corpus" / "assets" / "900" / "job" / "1_step.txt"
        r["assets: each zip asset is extracted once, whole and owner-only, and a later pass downloads none of them again"] = \
            n_assets == 3 and sum(1 for d_ in h.downloads if "/assets/90" in d_) == 3 \
            and mh.man["sources"]["S4"]["units"]["release assets"] == {"enumerator": mh.man["sources"]["S4"]["units"]["release assets"]["enumerator"], "universe": 3, "examined": 3} \
            and step.is_file() and step.read_text() == "log line\n" and stat.S_IMODE(os.stat(step).st_mode) == 0o600
        q, said = Stub(), []
        q.limit_download = 2
        mq, rc1 = mirror(Path(td) / "s5p", q, only=("S4",), said=said)
        state1 = mq.cur["state"]
        mq2, rc2 = mirror(Path(td) / "s5p", q, only=("S4",))
        logs_read = [d_ for d_ in q.downloads if "/assets/90" in d_]
        r["pause in a per-item read: a download's rate-limit answer pauses, and the resume downloads every asset once"] = \
            rc1 == 0 and state1 == "paused" and rc2 == 0 and mq2.cur["state"] == "complete" \
            and sorted(logs_read) == sorted(f"repos/o/r/releases/assets/{n}" for n in (900, 901, 902))
        i = Stub()
        mi, rc = mirror(Path(td) / "s4", i, only=("S4",))
        idx = json.loads((Path(td) / "s4" / "corpus" / "site" / "index.json").read_text())
        r["site: the crawl stays on the site's own prefix, records a dead link, and stores each page once"] = \
            sorted(idx) == [site, site + "a.html"] and [c_[1] for c_ in i.calls if c_[0] == "https"] == [site, site + "a.html", site + "gone.html"] \
            and any(x.startswith("site ") and x.endswith("HTTP 404") for x in mi.man["sources"]["S4"]["not_reached"])
        r["manifest: every source states its denominators and the one scope line, and the files are owner-only"] = \
            all(set(u) == {"enumerator", "universe", "examined"} for s in (ma, mg, mi) for src in s.man["sources"].values() for u in src["units"].values()) \
            and all(len([x for x in s.man["sources"][k_]["not_reached"] if x.startswith("current state: ")]) == 1 for s, k_ in ((ma, "S3"), (mg, "S4"))) \
            and stat.S_IMODE(os.stat(Path(td) / "a" / "corpus" / "MANIFEST.json").st_mode) == 0o600 \
            and stat.S_IMODE(os.stat(Path(td) / "a" / "corpus" / "pages" / "issues" / "1.json").st_mode) == 0o600
        import math
        n_batches = math.ceil(250 / m.GRAPHQL_BATCH)
        paced = {}
        for cost in (92, 46):
            p_ = Stub()
            p_.gql_cost = cost
            mp, rc = mirror(Path(td) / f"pace{cost}", p_)
            paced[cost] = (rc, mp.cur["state"], p_.gql_gaps(), mp)
        want = {c_: c_ * 3600 / 5000 for c_ in paced}
        r["graphql pace: after a query of cost c each GraphQL call waits c*3600/limit, proportional to the cost"] = \
            all(rc == 0 and st == "complete" and len(gaps) == n_batches and gaps[0] == m.gh_read.MIN_GAP_S
                and all(g_ is not None and abs(g_ - want[c_]) < 1e-6 for g_ in gaps[1:]) for c_, (rc, st, gaps, _) in paced.items())
        stored = [json.loads(f_.read_text()) for f_ in (Path(td) / "pace92" / "corpus" / "graphql" / "items").glob("*.json")]
        r["graphql pace: the rateLimit read for pacing is not stored with the items"] = \
            len(stored) == n_batches and all("rateLimit" not in x and "repository" in x for x in stored)
        r["graphql pace null: a query of cost 1 waits only the gap"] = \
            set(a.gql_gaps()[1:]) == {m.gh_read.MIN_GAP_S}
        fl, said = Stub(), []
        fl.gql_cost, fl.gql_remaining = 92, 3300
        reset0 = fl.gql_reset
        mfl, rc = mirror(Path(td) / "gfloor", fl, said=said)
        r["graphql floor: a query the last cost would take under the floor sleeps until resetAt (under an hour), and the scan completes"] = \
            rc == 0 and mfl.cur["state"] == "complete" and fl.gql_min >= 0.6 * 5000 and reset0 in fl.gql_clocks \
            and len([g_ for g_ in fl.gql_gaps() if g_ and g_ > 600]) == 1 and max(fl.sleeps) < 3600 \
            and set(mfl.cur["items"]["item batches"].values()) == {"ok"} and not any("paused" in x for x in said)
        ph, said = Stub(), []
        ph.gql_cost, ph.gql_remaining, ph.gql_reset = 92, 3300, int(ph.clock) + 4000
        mph, rc = mirror(Path(td) / "ghour", ph, said=said)
        state1, done1 = mph.cur["state"], dict(mph.cur["items"].get("item batches", {}))
        items_dir = Path(td) / "ghour" / "corpus" / "graphql" / "items"
        held1 = {f_.stem: f_.read_text() for f_ in items_dir.glob("*.json")}
        ph.clock = float(ph.gql_reset)  # the reset has come: the next run finds the bucket refilled
        mph2, rc2 = mirror(Path(td) / "ghour", ph)
        r["graphql floor: a reset an hour or more away pauses at the cursor instead of sleeping, and the run after it completes"] = \
            rc == 0 and state1 == "paused" and any("paused" in x for x in said) and max(ph.sleeps) < 3600 \
            and len(done1) == 3 and ph.gql_min >= 0.6 * 5000 - 92 \
            and rc2 == 0 and mph2.cur["state"] == "complete" and set(mph2.cur["items"]["item batches"].values()) == {"ok"}
        held2 = {f_.stem: f_.read_text() for f_ in items_dir.glob("*.json")}
        r["partition keep: a pass resumed under the same partition keeps the file of every batch answered before the pause, so each batch holds its file"] = \
            len(held1) == len(done1) == 3 and set(held1) == set(done1) and all(held2.get(k_) == v_ for k_, v_ in held1.items()) \
            and sorted(held2) == sorted(mph2.cur["items"]["item batches"])
        sec60 = Stub.inc(403, [("Retry-After", "60")], '{"message": "You have exceeded a secondary rate limit."}',
                         "gh: You have exceeded a secondary rate limit. (HTTP 403)\n")
        sec600 = sec60.replace("Retry-After: 60", "Retry-After: 600")
        primary = Stub.inc(200, [("X-Ratelimit-Remaining", "0"), ("Retry-After", "60")], '{"errors": [{"type": "RATE_LIMITED", "message": "API rate limit exceeded for user ID 1."}]}',
                           "gh: API rate limit exceeded for user ID 1.\n")
        sec = {}
        for label, fails in (("once", [sec60]), ("twice", [sec60, sec60]), ("long", [sec600]), ("primary", [primary])):
            s_, said = Stub(), []
            s_.gql_fail = list(fails)
            ms_, rc = mirror(Path(td) / ("gsec" + label), s_, said=said)
            sec[label] = (rc, ms_.cur["state"], len(s_.gql_clocks), s_.sleeps, ms_.cur["items"].get("item batches", {}), any("paused" in x for x in said))
        rc, st, n_q, sl, items, paused = sec["once"]
        r["graphql secondary: a secondary limit naming a 60 s Retry-After is waited out and the query retried once, and the scan completes"] = \
            rc == 0 and st == "complete" and n_q == n_batches + 1 and sl.count(60.0) == 1 and len(items) == n_batches \
            and set(items.values()) == {"ok"} and not paused
        rc, st, n_q, sl, items, paused = sec["twice"]
        r["graphql secondary: a second secondary answer after the one retry pauses at the cursor"] = \
            rc == 0 and st == "paused" and paused and n_q == 2 and sl.count(60.0) == 1 and items == {}
        r["graphql secondary: a Retry-After past the cap, or a spent primary bucket, pauses at once without sleeping"] = \
            all(sec[k_][:3] == (0, "paused", 1) and sec[k_][5] and not [x for x in sec[k_][3] if x > 45] and sec[k_][4] == {} for k_ in ("long", "primary"))
        fc = getattr(m, "formula_cost", None)
        example = "query{viewer{login repositories(first:100){edges{node{id issues(first:50){edges{node{id labels(first:60){edges{node{id name}}}}}}}}}}}"
        item_doc = lambda n_: m.ITEM_QUERY % "\n".join(m.ITEM_FIELDS % (k_, k_) for k_ in range(1, n_ + 1))  # noqa: E731
        r["cost: GitHub's documented example costs 51 by the formula, and one item query of GRAPHQL_BATCH items stays under QUERY_COST_CAP"] = \
            fc is not None and fc(example) == 51 and fc(item_doc(m.GRAPHQL_BATCH)) <= getattr(m, "QUERY_COST_CAP", 0) \
            and (fc(item_doc(m.GRAPHQL_BATCH)), m.QUERY_COST_CAP) == (31, 100)
        r["cost: the formula counts each connection once per parent node, rounds the hundreds and is at least 1"] = \
            fc is not None and (fc("query{a(first:148){b(first:1){x}}}"), fc("query{a(first:150){b(first:1){x}}}"),
                                fc("query{a(first:100){b(first:100){c(first:100){x}}}}"), fc("query{viewer{login}}")) == (1, 2, 101, 1)
        z = Stub()
        real_batch = m.GRAPHQL_BATCH
        m.GRAPHQL_BATCH = 7
        try:
            mirror(Path(td) / "part", z)
        finally:
            m.GRAPHQL_BATCH = real_batch
        cpz = Path(td) / "part" / "corpus" / "cursor.json"
        cz = json.loads(cpz.read_text())
        cz["state"] = "paused"  # a new pass reads every open item again: a partition is a resumed pass's property
        cpz.write_text(json.dumps(cz))
        mz, rc = mirror(Path(td) / "part", z)
        uz = mz.man["sources"]["S3"]["units"]["item batches"]
        r["partition: a batch key of another GRAPHQL_BATCH kept in the cursor is no unit of this pass: universe and examined count the current batches"] = \
            rc == 0 and (uz["universe"], uz["examined"]) == (n_batches, n_batches) and len(mz.cur["items"]["item batches"]) == n_batches
        part_files = sorted(f_.stem for f_ in (Path(td) / "part" / "corpus" / "graphql" / "items").glob("*.json"))
        r["partition files: an item file of another GRAPHQL_BATCH is removed, so the directory holds each item once, under the current keys"] = \
            part_files == sorted(mz.cur["items"]["item batches"]) and len(part_files) == n_batches
        bad_ok = Stub.inc(502, [], json.dumps({"data": {"repository": {"i999": {"__typename": "Issue"}}}}), "")
        st_ = Stub()
        st_.gql_fail = [(0, bad_ok)]
        mst, rc = mirror(Path(td) / "gstatus", st_)
        held = [f_.read_text() for f_ in (Path(td) / "gstatus" / "corpus" / "graphql" / "items").glob("*.json")]
        r["graphql status: an answer exiting 0 with a non-2xx status is no answer: its body is never stored, the query is asked again"] = \
            rc == 0 and mst.cur["state"] == "complete" and len(st_.gql_clocks) == n_batches + 1 and len(held) == n_batches \
            and not any("i999" in x for x in held) and set(mst.cur["items"]["item batches"].values()) == {"ok"}
        w_ = Stub()
        mw_ = m.Mirror(Path(td) / "unit", run=w_.run, run_bytes=w_.run_bytes, git=w_.git, http=w_.http, new_bare=w_.new_bare, sleep=w_.sleep,
                       now=lambda: 1000.0, repo="o/r")
        good = {"cost": 92, "remaining": 5000, "limit": 5000, "resetAt": "1970-01-01T01:00:00Z"}

        def observed(rate):
            mw_.gql = {}
            try:
                mw_.observe(rate)
                return mw_.gql
            except Exception as e_:  # noqa: BLE001 -- the defect: an answer's shape raises
                return "RAISED " + type(e_).__name__
        r["graphql observe: a rateLimit missing, malformed, with no positive limit or a reset that is no UTC stamp keeps no pacing state and never raises"] = \
            all(observed(b_) == {} for b_ in (None, {}, {**good, "cost": "x"}, {**good, "limit": 0}, {**good, "limit": -5},
                                              {**good, "resetAt": "not a time"}, {**good, "resetAt": "1970-01-01T01:00:00"})) \
            and observed(good) == {"cost": 92, "remaining": 5000, "limit": 5000, "reset": 3600.0, "next": 1000.0 + 92 * 3600 / 5000} \
            and observed({**good, "limit": 1})["limit"] == 1
        mw_.cur.pop("graphql_cost", None)
        for c_ in (92, 30):
            mw_.observe({**good, "cost": c_})
        first_max = dict(mw_.cur["graphql_cost"])
        mw_.cur.pop("graphql_cost", None)
        for c_ in (46, 92, 30):
            mw_.observe({**good, "cost": c_})
        mw_.save()
        os.chmod(Path(td) / "unit", 0o700)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            cost_rc = m.main(["cost", "--private-root", str(Path(td) / "unit")])
        r["graphql cost: the cursor keeps the last cost answered and the largest, and 'cost' prints both"] = \
            mw_.cur["graphql_cost"] == {"last": 30, "max": 92} == first_max and cost_rc == 0 \
            and 'GraphQL cost per query as answered {"last": 30, "max": 92}' in printed.getvalue()

        def waited(remaining, reset, nxt):
            mw_.gql = {"cost": 92, "remaining": remaining, "limit": 5000, "reset": reset, "next": nxt}
            try:
                return mw_.graphql_wait()
            except m.Paused:
                return "paused"
        mw_.gql = {}
        r["graphql wait: none before any answer; the pace at exactly the floor; the reset up to 3599 s and a pause at 3600; nothing once both are past"] = \
            mw_.graphql_wait() == 0.0 and waited(3092, 9999.0, 1066.0) == 66.0 and waited(3091, 4599.0, 0.0) == 3599.0 \
            and waited(3091, 4600.0, 0.0) == "paused" and waited(5000, 0.0, 900.0) == 0.0 and waited(3091, 990.0, 900.0) == 0.0
        sw_ = lambda after, msg="You have exceeded a secondary rate limit.": mw_.secondary_wait(  # noqa: E731
            Stub.inc(403, [("Retry-After", after)], json.dumps({"message": msg}), "gh: (HTTP 403)\n"))
        r["graphql secondary: a Retry-After of 300 s is waited, 301 s is not, and a primary or unreadable one never"] = \
            (sw_("300"), sw_("301"), sw_("60", "API rate limit exceeded"), sw_("soon")) == (300.0, None, None, None)
        j = Stub()
        mj = m.Mirror(Path(td) / "gate", run=j.run, run_bytes=j.run_bytes, git=j.git, http=j.http, new_bare=j.new_bare, sleep=j.sleeps.append, repo="o/r")
        blocked = []
        for argv in (["gh", "api", "-i", "search/issues?q=x"], ["gh", "api", "repos/o/r/issues", "-f", "title=x"],
                     ["gh", "api", "graphql", "-f", "query=mutation{x}"], ["gh", "api", "-i", "graphql", "-f", "query=mutation{x}"],
                     ["gh", "issue", "create"]):
            try:
                mj._gate(argv, "core")
                blocked.append(False)
            except AssertionError:
                blocked.append(True)
        r["gate: a search path, a field write, a mutation or any other gh command stops the mirror before the call"] = \
            blocked == [True] * 5 and j.calls == []
        try:
            mj._gate(["gh", "api", "-i", "graphql", "-f", "query=query{x}"], "graphql")
            admitted = True
        except AssertionError:
            admitted = False
        r["gate null: a query read with its headers (-i) is admitted"] = admitted
        # The scope (owner order, 2026-12-09): the present state only. The stub serves every row whatever a path asks, so a
        # closed issue reaching a batch is the client's drop failing, and what was asked is read from the calls.
        every = ("S2", "S3", "S4", "S5")
        cs = Stub(n_issues=0)
        cs.issues = [{"number": 1, "state": "closed"}, {"number": 2, "state": "open"}, {"number": 3, "state": "open"}]
        mcs, rc = mirror(Path(td) / "cur", cs, only=every)
        rest = [c_[3] if c_[2:3] == ["-i"] else c_[2] for c_ in cs.calls if c_[:2] == ["gh", "api"] and len(c_) > 2]
        docs = [a_ for c_ in cs.calls for a_ in c_ if str(a_).startswith("query=")]
        nr_c = {k_: mcs.man["sources"].get(k_, {}).get("not_reached", []) for k_ in every}
        r["current state S3: the issue list asks open items only, and a closed issue it serves is read for nothing"] = \
            rc == 0 and mcs.cur["state"] == "complete" and sorted(mcs.cur["items"].get("item batches", {})) == ["2-3"] \
            and any("/issues?state=open&" in p_ for p_ in cs.fresh) and not any("state=all" in p_ or "state=closed" in p_ for p_ in cs.fresh if "/issues" in p_)
        r["current state S5: a past run, its logs, check runs and artifacts are read for nothing: no call names actions/ or a check"] = \
            cs.runs != [] and not any("/actions/" in p_ or "check-" in p_ for p_ in rest + cs.downloads) and "S5" in mcs.man["sources"]
        r["current state history: no events, comment or force-push list is asked, and no query asks edits, a timeline or a status"] = \
            not any(x_ in p_ for p_ in rest for x_ in ("/events", "comments", "/activity")) and docs != [] \
            and not any(x_ in d_ for d_ in docs for x_ in ("userContentEdits", "timelineItems", "statusCheckRollup")) and all("body" in d_ for d_ in docs)
        per_item = [node_fields(d_[len("query="):].split("issueOrPullRequest(")[k_]) for d_ in docs
                    for k_ in range(1, d_.count("issueOrPullRequest(") + 1)]
        r["current state S3 nodes: each comment, review and review-thread comment node asks body, and a thread asks its comments"] = \
            len(per_item) == 2 and all([(c_, "body" in f_) for c_, f_ in n_ if "databaseId" in f_]
                                       == [("comments", True), ("comments", True), ("reviews", True), ("comments", True)]
                                       and [("comments" in f_) for c_, f_ in n_ if c_ == "reviewThreads"] == [True] for n_ in per_item)
        r["current state S4: the alert lists ask open alerts only"] = \
            all(any(f"/{k_}/alerts?state=open&" in p_ for p_ in cs.fresh) for k_ in ("code-scanning", "secret-scanning", "dependabot"))
        r["current state not_reached: each source carries exactly one current state line naming an enumerator, and the manifest names the scope"] = \
            all(len([x for x in nr_c[k_] if x.startswith("current state: ") and "enumerator: " in x]) == 1 for k_ in every) and mcs.man.get("scope") == m.SCOPE
        gits = [c_ for c_ in cs.calls if c_[:1] == ["git"] and "fetch" in c_]
        r["current state S2: one depth-1 fetch of main and no other ref, no ls-remote, no fetch by SHA"] = \
            [c_[-1] for c_ in gits] == ["+refs/heads/main:refs/d18/heads/main"] and all("--depth=1" in c_ for c_ in gits) \
            and mcs.man["sources"]["S2"]["units"]["main"] == {"enumerator": mcs.man["sources"]["S2"]["units"]["main"]["enumerator"], "universe": 1, "examined": 1}
        r["current state prune: each depth-1 fetch is followed by a gc --prune=now of the same repository, and no wiki is asked when the row reports none"] = \
            [c_[2:] for c_ in cs.calls if c_[:1] == ["git"]] == [gits[0][2:], [gits[0][2], "gc", "-q", "--prune=now"]] \
            and not any("wiki" in str(c_) for c_ in cs.calls if c_[:1] in (["git"], ["new-bare"]))
        wk = Stub(n_issues=0)
        wk.has_wiki = True
        mwk, _ = mirror(Path(td) / "wiki", wk, only=("S4",))
        wg = [c_ for c_ in wk.calls if c_[:1] == ["git"]]
        r["current state S4 wiki: a repository row with has_wiki is one depth-1 fetch of the wiki's HEAD and no other ref, then its prune"] = \
            len(wg) == 2 and wg[0][3:] == ["fetch", "-q", "--depth=1", "https://example.invalid/o/r.wiki.git", "+HEAD:refs/d18/wiki"] \
            and wg[0][2].endswith("wiki.git") and wg[1][2:] == [wg[0][2], "gc", "-q", "--prune=now"]
        pf = Stub(n_issues=0)
        pf.has_wiki = pf.gc_fail = True
        mpf, _ = mirror(Path(td) / "prunefail", pf, only=("S2", "S4"))

        def prune_lines(mm, s_):
            return [x for x in mm.man["sources"][s_]["not_reached"] if "the prune of" in x]
        r["current state prune failed: a gc that fails is exactly one not_reached line naming its repository, and a gc that succeeds is none"] = \
            [x.split(":")[0] for x in prune_lines(mpf, "S2")] == ["the prune of git failed"] \
            and [x.split(":")[0] for x in prune_lines(mpf, "S4")] == ["the prune of wiki.git failed"] \
            and prune_lines(mcs, "S2") == prune_lines(mwk, "S4") == [] and wk.has_wiki
        ra = Stub(n_issues=0)
        mirror(Path(td) / "rel", ra, only=("S4",))
        before = sorted(p_.name for p_ in (Path(td) / "rel" / "corpus" / "assets").iterdir())
        ra.releases = [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901)]}]  # 902's release deleted since
        mra, rc = mirror(Path(td) / "rel", ra, only=("S4",))
        r["current state S4 assets: an asset no longer listed is dropped from the kept answers and its files removed, the denominator the listed ones"] = \
            before == ["900", "901", "902"] and rc == 0 and sorted(mra.cur["items"]["release assets"]) == ["900", "901"] \
            and sorted(p_.name for p_ in (Path(td) / "rel" / "corpus" / "assets").iterdir()) == ["900", "901"] \
            and mra.man["sources"]["S4"]["units"]["release assets"]["universe"] == 2
        rf = Stub(n_issues=0)
        mirror(Path(td) / "relfail", rf, only=("S4",))
        rf.down = {"/releases?"}  # the list answers 502; the asset reads are not asked
        mrf, rc2 = mirror(Path(td) / "relfail", rf, only=("S4",))
        nr2 = [x for x in mrf.man["sources"]["S4"]["not_reached"] if x.startswith("release")]
        on_disk2 = sorted(p_.name for p_ in (Path(td) / "relfail" / "corpus" / "assets").iterdir())
        rf.down, rf.releases = set(), [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901)]}]
        mrf3, rc3 = mirror(Path(td) / "relfail", rf, only=("S4",))
        r["current state S4 a failed releases list: every kept asset and its files stay, one line says so, and the next whole list drops again"] = \
            rc2 == 0 and on_disk2 == ["900", "901", "902"] and sorted(mrf.cur["items"]["release assets"]) == ["900", "901", "902"] \
            and nr2 == ["releases page 1: error: HTTP 502", "release assets: the releases list was not read whole, so no kept asset is dropped this pass"] \
            and rc3 == 0 and sorted(mrf3.cur["items"]["release assets"]) == ["900", "901"] \
            and sorted(p_.name for p_ in (Path(td) / "relfail" / "corpus" / "assets").iterdir()) == ["900", "901"] \
            and not [x for x in mrf3.man["sources"]["S4"]["not_reached"] if x.startswith("release")]
        rp = Stub(n_issues=0)
        mirror(Path(td) / "relpause", rp, only=("S4",))
        k0 = sum(1 for c_ in rp.calls if c_ != ["gh", "api", "rate_limit"])
        rp.down = {"/releases?"}
        rp.limit_at = {k0 + 6: Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")}
        mpp, _ = mirror(Path(td) / "relpause", rp, only=("S4",))  # the repository row, four reads of the failing page, then the next list pauses
        n1, paused = len(rp.calls), mpp.cur["state"]
        mrp, rc = mirror(Path(td) / "relpause", rp, only=("S4",))  # the resume
        r["current state S4 a failed releases list stays failed on a resume: its page is not asked again in the pass, and no kept asset is dropped"] = \
            paused == "paused" and "/releases?" in rp.calls[n1 - 2][3] and rc == 0 and mrp.cur["state"] == "complete" and mrp.cur["pass"] == 2 \
            and not [c_ for c_ in rp.calls[n1:] if len(c_) > 3 and "/releases?" in c_[3]] \
            and sorted(mrp.cur["items"]["release assets"]) == ["900", "901", "902"] \
            and sorted(p_.name for p_ in (Path(td) / "relpause" / "corpus" / "assets").iterdir()) == ["900", "901", "902"]
        isf = Stub(n_issues=50)
        mirror(Path(td) / "issfail", isf)
        isf.down = {"/issues?"}
        mif, _ = mirror(Path(td) / "issfail", isf)
        r["current state S3 a failed issue list: no stored item batch is dropped, and one line says so"] = \
            sorted(p_.stem for p_ in (Path(td) / "issfail" / "corpus" / "graphql" / "items").glob("*.json")) == ["1-30", "31-50"] \
            and [x for x in mif.man["sources"]["S3"]["not_reached"] if x.startswith("item batches") or x.startswith("issues")] \
            == ["issues page 1: error: HTTP 502", "item batches: the open issue list was not read whole, so no stored batch is dropped this pass"]
        tg = throwaway_git()
        genv = {**tg.throwaway_git_env(), "GIT_TERMINAL_PROMPT": "0"}

        def real_git(argv, extra):
            p_ = subprocess.run(argv, capture_output=True, text=True, env={**genv, **extra})
            return p_.returncode, p_.stdout

        def real_bare(path):
            os.makedirs(path, exist_ok=True)
            tg.throwaway_git_init(path, "-q", "--bare")
        url = git_source(Path(td) / "src", genv)
        first = subprocess.run(["git", "-C", str(Path(td) / "src"), "rev-parse", "HEAD"], env=genv, capture_output=True, text=True).stdout.strip()
        for k_ in range(2):
            rg = Stub(n_issues=0)
            mg = m.Mirror(Path(td) / "realgit", run=rg.run, run_bytes=rg.run_bytes, git=real_git, http=rg.http, new_bare=real_bare,
                          sleep=rg.sleep, now=lambda: rg.clock, repo="o/r", say=[].append)
            rc_g = mg.s2(url, {})
            if k_ == 0:
                tip(Path(td) / "src", genv)
        gm = str(Path(td) / "realgit" / "corpus" / "git")
        held = subprocess.run(["git", "-C", gm, "cat-file", "-e", first], env=genv, capture_output=True).returncode
        count = subprocess.run(["git", "-C", gm, "rev-list", "--count", "refs/d18/heads/main"], env=genv, capture_output=True, text=True).stdout.strip()
        r["current state S2 real git: a second pass over a source one commit on holds its tip and not the first pass's tip"] = \
            rc_g == 0 and held != 0 and count == "1"
        nf = Stub()
        nf.git_fail = True
        mnf, rc = mirror(Path(td) / "curfail", nf, only=("S2",))
        r["current state S2: a fetch of main that fails is a not_reached line and a non-zero exit"] = \
            rc == 1 and mnf.man["state"] == "incomplete" and "the depth-1 fetch of main failed" in mnf.man["sources"]["S2"]["not_reached"] \
            and mnf.man["sources"]["S2"]["units"]["main"]["examined"] == 0
        n0 = len(cs.calls)
        mirror(Path(td) / "cur", cs, only=("S3",))  # nothing changed: the same open items, the same batch key
        q1 = [a_ for c_ in cs.calls[n0:] for a_ in c_ if str(a_).startswith("query=")]
        cs.issues[1]["state"] = "closed"  # issue 2 closes after the pass
        n0 = len(cs.calls)
        mcs2, rc = mirror(Path(td) / "cur", cs, only=("S3",))
        q2 = [a_ for c_ in cs.calls[n0:] for a_ in c_ if str(a_).startswith("query=")]
        r["current state re-read: a new pass asks every open item's present state again, and an item closed since is read no more"] = \
            len(q1) == 1 and "(number:2)" in q1[0] and "(number:3)" in q1[0] \
            and rc == 0 and mcs2.cur["pass"] == 3 and sorted(mcs2.cur["items"]["item batches"]) == ["3-3"] and len(q2) == 1 \
            and "issueOrPullRequest(number:3)" in q2[0] and "(number:2)" not in q2[0] \
            and sorted(f_.stem for f_ in (Path(td) / "cur" / "corpus" / "graphql" / "items").glob("*.json")) == ["3-3"]
        old_cursor = {"lists": {"issues": {"next": 2, "etags": {}, "done": False, "pages": 1}}, "calls": {}, "pass": 4, "state": "paused",
                      "items": {"item batches": {"1-3": "ok"}, "run logs": {"900": "ok"}}}
        old_unit = {"enumerator": "a windowed list", "universe": 7, "examined": 7}
        old_manifest = {"window": {"spec": "days:30"}, "sources": {
            "S5": {"units": {"run logs": old_unit, "artifacts": old_unit}, "not_reached": ["run logs 900: error"]},
            "S2": {"units": {"refs": old_unit, "force-pushed commits": old_unit}, "not_reached": []}}}
        era = ("run logs", "artifacts", "refs", "force-pushed commits")
        for label, extra in (("a cursor paused under the 30-day window", {"window": {"spec": "days:30", "since": "2026-11-04T00:00:00Z"}}),
                             ("a cursor paused before the window", {})):
            ow, said_o = Stub(n_issues=3), []
            cp_ = Path(td) / ("old" + str(len(extra))) / "corpus"
            os.makedirs(cp_, mode=0o700)
            (cp_ / "cursor.json").write_text(json.dumps({**old_cursor, **extra}))
            (cp_ / "MANIFEST.json").write_text(json.dumps(old_manifest))
            os.makedirs(cp_ / "logs" / "900", mode=0o700)
            (cp_ / "logs" / "900" / "x.txt").write_text("a past run's log")
            mo_, rc = mirror(cp_.parent, ow, said=said_o)
            r[f"scope cursor: {label} resumes nothing: its corpus is cleared, a new pass starts at page 1, reads every open item again, and one line says so"] = \
                rc == 0 and not (cp_ / "logs").exists() and mo_.cur["pass"] == 5 and mo_.cur["scope"] == m.SCOPE and "window" not in mo_.cur and "run logs" not in mo_.cur["items"] \
                and sorted(mo_.cur["items"]["item batches"]) == ["1-3"] and sum(1 for c_ in ow.calls if "graphql" in c_[2:4]) == 1 \
                and sum(1 for x in said_o if "a new pass starts" in x) == 1 and any("&page=1" in p_ for p_ in ow.fresh if "/issues?" in p_)
            on_disk = json.loads((cp_ / "MANIFEST.json").read_text())
            r[f"scope manifest: {label} with a MANIFEST.json of window-era units leaves a manifest holding none of them"] = \
                rc == 0 and all(not any(u_ in s_.get("units", {}) for u_ in era) and "run logs 900: error" not in s_.get("not_reached", [])
                                for man_ in (mo_.man, on_disk) for s_ in man_["sources"].values()) and "window" not in on_disk
        np_, said_n = Stub(), []
        np_.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")}
        mirror(Path(td) / "curpause", np_, said=said_n)
        mn2, rc = mirror(Path(td) / "curpause", np_, said=said_n)
        r["scope cursor null: a pass paused under the current scope resumes at its cursor, and no line says a new pass starts"] = \
            rc == 0 and mn2.cur["pass"] == 1 and mn2.cur["state"] == "complete" and not any("a new pass starts" in x for x in said_n)
        sh = Stub(n_issues=250)
        mirror(Path(td) / "curshrink", sh)
        sh.issues = sh.issues[:50]
        msh, rc = mirror(Path(td) / "curshrink", sh)
        r["current state: a list now shorter (items closed) counts only the pages this pass's walk stored, never a longer earlier pass's"] = \
            rc == 0 and msh.man["sources"]["S3"]["units"]["issues"]["universe"] == 50 and sorted(msh.cur["items"]["item batches"]) == ["1-30", "31-50"]
    r["links: relative and absolute same-site links are kept, another host and a fragment are cut"] = \
        m.links(site, '<a href="b.html#x">b</a><img src="/site/i.png"><a href="http://example.invalid/site/c">c</a><a href="https://o.example/">o</a>') \
        == [site + "b.html", site + "i.png"]
    return r


#: (needle, replacement, the case that must fail). One per predicate.
MUTANTS = {
    "cursor write at a pause": ('            self.save()\n            self.say(f"corpus_mirror: paused', '            self.say(f"corpus_mirror: paused', "downloads every asset once"),
    "cursor write per page": ("            self.save()  # the cursor write: a resume starts at the page after the last one stored\n", "", "killed mid-list resumes"),
    "pause on a limit": ('        if wait is not None:\n            raise Paused(f"rate limit: the answer names a {wait:.0f} s wait")\n', "", "pauses the scan at its cursor"),
    "floor": ("            if low:\n                raise Paused(", "            if False:\n                raise Paused(", "under 60 % pauses"),
    "budget first": ("        self.since_budget = gh_read.BATCH  # the first call is preceded by a budget read", "        self.since_budget = 0", "rate_limit is read before the first call"),
    "gap": ('        gap = gh_read.MIN_GAP_S if sum(self.cur["calls"].values()) else 0.0', "        gap = 0.0", "gap is kept between calls"),
    "graphql paced": ('        if bucket == "graphql":\n            gap = max(gap, self.graphql_wait())\n', "", "proportional to the cost"),
    "pace by cost": ('"next": self.now() + cost * 3600 / limit}', '"next": self.now()}', "proportional to the cost"),
    "token bucket waited": ('        return max(g["next"] - now, 0.0)\n\n    def observe', "        return 0.0\n\n    def observe", "proportional to the cost"),
    "rateLimit asked": ("{rateLimit{cost remaining limit resetAt} repository", "{repository", "proportional to the cost"),
    "rateLimit read": ('            self.observe(data.pop("rateLimit", None))', '            data.pop("rateLimit", None)', "proportional to the cost"),
    "rateLimit not stored": ('            self.observe(data.pop("rateLimit", None))', '            self.observe(data.get("rateLimit"))', "not stored with the items"),
    "floor before a query": ('        if g["remaining"] - g["cost"] < self.floor * g["limit"]:', "        if False:", "sleeps until resetAt"),
    "expected cost": ('        if g["remaining"] - g["cost"] <', '        if g["remaining"] <', "sleeps until resetAt"),
    "sleep to reset": ("            if wait >= RESET_WAIT_CAP_S:", "            if True:", "sleeps until resetAt"),
    "reset past an hour": ("            if wait >= RESET_WAIT_CAP_S:", "            if False:", "an hour or more away pauses"),
    "secondary retried": ("        if wait is not None:\n            self.sleep(wait)\n", "        if False:\n            self.sleep(wait)\n", "waited out and the query retried once"),
    "secondary once": ("        if failure is not None:\n            if gh_read.RATE_LIMIT in failure.lower():\n                raise Paused(\"rate limit: a GraphQL",
                       "        while failure is not None and self.secondary_wait(failure) is not None:\n            self.sleep(self.secondary_wait(failure))\n            value, failure, _, _ = gh_read.retry(attempt, lambda f: gh_read.included_wait(f, self.now), self.sleep)\n        if failure is not None:\n            if gh_read.RATE_LIMIT in failure.lower():\n                raise Paused(\"rate limit: a GraphQL",
                       "after the one retry pauses"),
    "secondary cap": ("int(after) <= SECONDARY_WAIT_CAP_S", "True", "past the cap, or a spent primary"),
    "secondary only": ("if gh_read.SECONDARY in out.lower() and after.isdigit()", "if after.isdigit()", "past the cap, or a spent primary"),
    "query read with -i": ('        query = argv[:2] + argv[3:] if argv[2:3] == ["-i"] else argv', "        query = argv", "a query read with its headers"),
    "partition": ("            del kept[key]  #", "            pass  #", "no unit of this pass"),
    "partition files": ("                stale.unlink()  #", "                pass  #", "an item file of another GRAPHQL_BATCH is removed"),
    "partition keeps current": ("            if stale.stem not in batches:\n", "            if True:\n", "keeps the file of every batch answered before the pause"),
    "first cost is a max": ('max(seen["max"], cost) if "max" in seen else cost', 'max(seen["max"], cost) if "max" in seen else 0', "keeps the last cost answered and the largest"),
    "formula rounds": ("    return max(1, round(requests / 100))", "    return max(1, int(requests / 100))", "rounds the hundreds"),
    "largest cost kept": ('seen["last"], seen["max"] = cost, max(seen["max"], cost) if "max" in seen else cost', 'seen["last"], seen["max"] = cost, cost',
                          "keeps the last cost answered and the largest"),
    "2xx only": ("code == 0 and status is not None and 200 <= status < 300", "code == 0 and status is not None", "a non-2xx status is no answer"),
    "cost cap": ("GRAPHQL_BATCH = 30\n", "GRAPHQL_BATCH = 50\n", "stays under QUERY_COST_CAP"),
    "formula per parent": ('            requests += scale[-1] if n else 0', '            requests += 1 if n else 0', "documented example costs 51"),
    "formula nesting": ("            scale.append(scale[-1] * (pending or 1))", "            scale.append(scale[-1])", "documented example costs 51"),
    "reads only": ('        if not (gh_read.is_read(argv) or gh_read.is_query(query)) or', "        if", "a field write, a mutation"),
    "no search": (' or path.lstrip("/").split("?")[0].split("/")[0] == "search":', ":", "a search path"),
    "etag sent": ('st["etags"].get(str(n), ""))', '"")', "If-None-Match"),
    "traversal": ("not (target == base or target.startswith(base + os.sep)):", "False:", "a traversing member"),
    "link": ("        if stat.S_ISLNK(info.external_attr >> 16):\n", "        if False:\n", "a link and a ratio bomb"),
    "ratio": ("        if info.file_size > MAX_RATIO * max(info.compress_size, 1):\n", "        if False:\n", "a ratio bomb"),
    "directory itself": ("        if target == base and not names_directory(name):\n", "        if False:\n", "a member that is the directory itself"),
    "dir-ness from the name": ('    return name.endswith("/")\n', "    return zipfile.ZipInfo(name).is_dir()\n", "a member with an empty name"),
    "dir entry is a parent": ("        (parents if names_directory(name) else files)", "        (parents if False else files)", "a member that is the directory itself"),
    "dir entry not written": ("                if names_directory(info.filename):\n                    continue\n", "                if False:\n                    continue\n", "archives null: nested files"),
    "file and directory": ("    if files & parents:\n", "    if False:\n", "a member that is the directory itself"),
    "ancestors": ("        while len(parent) > len(base):  #", "        while False:  #", "a member that is the directory itself"),
    "archive boundary": ("    except Exception as e:  # noqa: BLE001 -- the boundary is the rule", "    except (OSError, ValueError, zipfile.BadZipFile) as e:  #", "a member that cannot be read"),
    "archive boundary, zipfile's own": ("    except Exception as e:  # noqa: BLE001 -- the boundary is the rule", "    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, NotImplementedError) as e:  #", "its deflate stream is corrupt is recorded as refused"),
    "memory is the host's": ("    except MemoryError:\n        raise\n    except Exception as e:  # noqa: BLE001 -- the boundary is the rule", "    except Exception as e:  # noqa: BLE001 -- the boundary is the rule", "memory running out"),
    "unreadable member": ('                if bad:\n                    return f"a member cannot be read ({bad})"\n', "", "a member that cannot be read"),
    "unreadable archive": ('    if bad:\n        return "not a zip archive"\n', '    if bad:\n        raise zipfile.BadZipFile(bad)\n', "open as no archive"),
    "host write raised": ('                    raise OSError(f"a member could not be written ({type(e).__name__})") from e\n', "                    raise\n", "a write fails with no OSError"),
    "host write not a rule": ("                except OSError:\n                    raise\n", '                except OSError as e:\n                    return f"a member cannot be written ({type(e).__name__})"\n', "its file system is full"),
    "partial removed": ("            if not whole:\n                shutil.rmtree(dest, ignore_errors=True)\n", "            pass\n", "what was written before it is removed"),
    "partial of a refused removed": ("            if not whole:\n", "            if False:\n", "a member that cannot be read"),
    "read once": ('                        self.missed(s, f"{name} {i}: {done[i]}")\n                    continue\n', '                        self.missed(s, f"{name} {i}: {done[i]}")\n', "a later pass downloads none of them again"),
    "host failure caught": ("                except (OSError, MemoryError) as e:\n", "                except MemoryError as e:\n", "its file system is full"),
    "memory failure caught": ("                except (OSError, MemoryError) as e:\n", "                except OSError as e:\n", "memory running out"),
    "host failure is no answer": ('HOST_FAILED = "error: this host failed"', 'HOST_FAILED = "refused: this host failed"', "its file system is full"),
    "kept answer listed": ('                    if done[i] != "ok":  # an answer kept from an earlier pass is still not reached in this one\n                        self.missed(s, f"{name} {i}: {done[i]}")\n', "", "still lists it not_reached"),
    "an archive of no file": ("            os.makedirs(dest, mode=0o700, exist_ok=True)  # an archive of no file", "            pass  # an archive of no file", "archives null: nested files"),
    "name cap": ("        if any(len(part.encode(", "        if False and any(len(part.encode(", "past the length cap"),
    "name at the cap": ("> MAX_NAME for part in", ">= MAX_NAME for part in", "one at the cap extracts"),
    "refusal recorded": ('        rows.append({"archive": where, "rule": why})\n', "", "is recorded as refused"),
    "no answer is asked again": ("if not answered(state)]:", "if False]:", "is read again by the next"),
    "an answer is kept": ("if not answered(state)]:", "if True]:", "reads no answered unit again"),
    "refused is an answer": (' or state.startswith("refused: ")', "", "a refused archive is an answer"),
    "gone is an answer": ('ANSWERED = ("ok", "gone")', 'ANSWERED = ("ok",)', "an asset found gone is an answer"),
    "an error is no answer": ("    return state in ANSWERED or", "    return True or", "is read again by the next"),
    "judged whole": ("        why = archive_refusal(zf, dest)\n        if why:\n            return why\n", "", "nothing of them is extracted"),
    "site prefix": ("                    if nxt.startswith(self.site) and nxt not in seen:\n", "                    if nxt not in seen:\n", "stays on the site's own prefix"),
    "owner-only files": ("        os.chmod(tmp, 0o600)\n", "        os.chmod(tmp, 0o644)\n", "the files are owner-only"),
    "new pass": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', "pass", "re-reads every list"),
    "pages of a shorter list": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', 'st["next"], st["done"], st["failed"] = 1, False, False', "counts only the pages this pass"),
    "S2 depth one": ('"fetch", "-q", "--no-tags", "--depth=1", origin', '"fetch", "-q", "--no-tags", origin', "one depth-1 fetch of main"),
    "S2 main only": ('"+refs/heads/main:refs/d18/heads/main"]', '"+refs/heads/*:refs/d18/heads/*"]', "one depth-1 fetch of main"),
    "S2 fetch failure": ('            self.missed("S2", "the depth-1 fetch of main failed")\n            return 1\n', "            pass\n", "a fetch of main that fails"),
    "S3 open asked": ('"issues?state=open&sort=created', '"issues?state=all&sort=created', "asks open items only"),
    "S3 closed dropped": ('\n                         and i.get("state", "open") == "open")', ")", "asks open items only"),
    "S3 re-read each pass": ('            self.cur["items"].pop("item batches", None)  #', "            pass  #", "present state again"),
    "S4 open alerts": ('"dependabot/alerts?state=open"', '"dependabot/alerts"', "ask open alerts only"),
    "zip extracted": ('        if str(assets[i].get("name", "")).lower().endswith(".zip"):', "        if False:", "extracted once"),
    "scope line": ('        self.missed(s, "current state: " + text)\n', "        pass\n", "exactly one current state line"),
    "scope cursor": ('        if self.cur.get("scope") != SCOPE and self.cur["state"] != "new":', "        if False:", "resumes nothing"),
    "scope corpus cleared": ("            shutil.rmtree(self.dir)  #", "            pass  #", "resumes nothing"),
    "scope manifest reset": ('            self.man = {"sources": {}}\n', "", "leaves a manifest holding none of them"),
    "wiki depth one": ('"fetch", "-q", "--depth=1", base + ".wiki.git", "+HEAD:refs/d18/wiki"]', '"fetch", "-q", "--prune", base + ".wiki.git", "+refs/*:refs/*"]',
                       "one depth-1 fetch of the wiki's HEAD"),
    "review-thread body": ("nodes{databaseId author{login} path body}", "nodes{databaseId author{login} path}", "review-thread comment node asks body"),
    "prune after S2": ('        self.prune("S2", mirror)\n', "", "not the first pass's tip"),
    "prune run": ('        if self.git(["git", "-C", repo, "gc", "-q", "--prune=now"], {})[0] != 0:', "        if False:", "followed by a gc --prune=now"),
    "prune failure reported": ('            self.missed(s, f"the prune of {Path(repo).name} failed', '            (s, f"the prune of {Path(repo).name} failed',
                               "a gc that fails is exactly one not_reached line"),
    "prune exit code read": ('"--prune=now"], {})[0] != 0:', '"--prune=now"], {})[1] != 0:', "a gc that succeeds is none"),
    "wiki pruned": ('            else:\n                self.prune("S4", wiki)\n', "", "then its prune"),
    "assets kept dropped": ("                del kept[i]  # an asset no longer listed", "                pass  # an asset no longer listed", "dropped from the kept answers"),
    "asset files dropped": ("                    shutil.rmtree(stale) if stale.is_dir() else stale.unlink()  #", "                    pass  #", "dropped from the kept answers"),
    "releases drop gated": ('        if self.listed("releases"):', "        if True:", "a failed releases list"),
    "issues drop gated": ('        if self.listed("issues"):', "        if True:", "a failed issue list"),
    "releases kept said": ('            self.missed("S4", "release assets: the releases', '            ("S4", "release assets: the releases', "a failed releases list"),
    "issues kept said": ('            self.missed("S3", "item batches: the open', '            ("S3", "item batches: the open', "a failed issue list"),
    "list failure recorded": ('                st["done"] = st["failed"] = True\n', '                st["done"] = True\n', "a failed releases list"),
    "list failure ends the walk": ('                st["done"] = st["failed"] = True\n', '                st["failed"] = True\n', "stays failed on a resume"),
    "list failure read": ('        return bool(st.get("done")) and not st.get("failed")', '        return bool(st.get("done"))', "a failed releases list"),
    "list failure reset": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', 'st["next"], st["done"], st["pages"] = 1, False, 0',
                           "the next whole list drops again"),
    "scope cursor reset": ('            self.cur = {"lists": {}, "items": {}, "calls": {}, "pass": self.cur.get("pass", 0), "state": "complete"}',
                           '            self.cur["state"] = "complete"', "resumes nothing"),
}


def self_test(path: Path, mutants: bool = True) -> int:
    import importlib.util
    import shutil
    import tempfile
    bad = []

    def load(p: Path):
        spec = importlib.util.spec_from_file_location("corpus_mirror_under_test", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    for name, ok in cases(load(path)).items():
        print(("ok   " if ok else "FAIL ") + name)
        if not ok:
            bad.append(name)
    if mutants:
        code, sep, tail = path.read_text().partition(SELF_TEST_MARK)
        for name, (old, new, case) in MUTANTS.items():
            if code.count(old) != 1:
                print(f"FAIL mutant {name}: needle found {code.count(old)} times in the code")
                bad.append("mutant " + name)
                continue
            with tempfile.TemporaryDirectory() as td:
                shutil.copy(path.with_name("gh_read.py"), Path(td) / "gh_read.py")
                shutil.copy(path.resolve().parents[3] / "tests" / "throwaway_git.py", Path(td) / "throwaway_git.py")
                mp = Path(td) / path.name
                mp.write_text(code.replace(old, new) + sep + tail)
                p = subprocess.run([sys.executable, "-I", str(mp), "--self-test", "--no-mutants"],
                                   capture_output=True, text=True, timeout=300)
            killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
            print(("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')")
            if not killed:
                bad.append("mutant " + name)
    print("corpus_mirror self-test: " + ("FAIL " + "; ".join(bad) if bad else f"ok ({'with' if mutants else 'without'} mutants)"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
