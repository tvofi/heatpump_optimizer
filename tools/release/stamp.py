#!/usr/bin/env python3
"""Stamp a release on main. This is the only way a version number is assigned.

    python tools/release/stamp.py --bump patch|minor --title "<what shipped>" [--push] [--dry-run]
    python tools/release/stamp.py --round-close N --title "<what shipped>" [--push] [--dry-run]
    python tools/release/stamp.py --trial --bump patch|minor --title "<what is new>" [--push] [--dry-run]
    python tools/release/stamp.py --self-test

A major version is a closed audit round (decision 0016, tvofi 2026-10-29): the
programme closeout of round N stamps N.0.0 through --round-close N, which
refuses an N not above the current major, an N that is not the round of the
newest roster (`roster_lib`), and an N given beside --bump. Between closeouts a
stamp is --bump minor or --bump patch; --bump major refuses, naming
--round-close, so no major skips the rule (`next_version`).

Versions are assigned at merge time, never in a branch: four branches each
picking "the next version" once cost real cycles, and a stamp that skipped a
claim file turned main red. So every rule below is a refusal, not a warning:

  1. The working tree is a checkout of origin/main (fetched), clean except for
     RELEASE_NOTES.md -- the stamper writes the notes section by hand first.
  2. The PRODUCT verdict of HEAD's `ci.yml` push run is green: `tools/ci/gate.py`
     `status` over the run's latest jobs, every job the push class requires
     less MACHINERY_JOBS (coverage-ratchet included; ci-ratchet is report-only,
     gate.py's PUSH_REPORT_ONLY), so a release never publishes ahead of the
     unscoped product checks, and a main red only in a machinery job (the
     `gate` job then red too) stamps (R11-CARRY-TOOLCHAIN part B, design
     a37706d599 section 2 "Status"). `--gate-check [SHA]` prints the pair,
     PRODUCT and MACHINERY, per run at a sha and writes nothing. A
     HEAD with no ci.yml push run predates the umbrella and is read off its
     Tests push run instead (`tests_run_fallback`). --allow-red
     overrides, loudly, for a red main whose cause is already understood.
     Read through `gh api` when gh is installed and through the REST
     API when it is not; both paths reduce to one verdict, so the refusal
     is the same sentence with the same override either way. A source that
     cannot answer at all -- no gh and no network -- is a not-green verdict
     with its reason, never an exception: rule 2 is a refusal, and a
     refusal that crashes instead cannot be overridden.
  3. The next version is greater than VERSION and than every existing tag, and
     its tag exists neither locally nor on origin: the bump starts from the
     highest of VERSION and the fetched tags (`bump_base`), so a tag cut by
     hand above VERSION is stepped past. A round close's version is
     `next_version`'s, refused as above before the tags are read, and
     recomputed from that base once they are.
  4. RELEASE_NOTES.md opens with a '## v<next>' section whose body mentions
     every PR merged since the last stamped tag (`last_stamped_tag`: the
     newest whose tree's VERSION is its name) -- a stamp covers everything
     unstamped, whoever merged it. The merges are read off main's own
     --first-parent line, in both subject shapes main has produced
     ('Merge pull request #N from ...' and a trailing '(#N)'), and from a
     body line 'Merge pull request #N' when the subject is the pull request
     title (a deploy-key merge). A window the rule could not attribute
     refuses instead of enumerating empty: an
     enumerator that silently finds nothing cannot reject notes that omit
     everything.
  5. (rule "rows") Every merged pull request in the window this tag is about to
     close has a disposition -- `record`'s own predicate, re-applied before the
     tag moves the anchor past it. The window is the one rule 4 reads
     (`<last stamped tag>..HEAD`, first-parent) and the instrument is
     `tests/delivery_status.py --require-rows`, which answers it from git alone
     so a stamp needs no token. This is the countermeasure to #1301 (D11-02):
     the deploy-key tag push is one of `main-protect-checks`'s two bypasses (with
     `hpo-ledger`, App 5094721; decision 0011), so a stamp was the
     one event that could close a window over rowless merges and make them
     unreachable -- the next window starts after the merge, and no later run
     ever sees it again. Three consecutive stamps did exactly that (v6.6.7 over
     4/4, v6.6.6 over 9/16, v6.6.5 over 7/9) while the instrument, asked only
     for what was OVERDUE, read zero. --allow-rowless overrides, loudly, for a
     window whose rows are owed and knowingly deferred, and it prints the
     instrument's own pending list, so the merges a stamp orphans are named in
     its log rather than only in a later window that cannot see them.

     A RECORD-CLASS merge is exempt, and is named in the gate's output rather
     than counted: one whose three-dot diff (its first parent .. the merge
     commit) touched only the record's own files -- `docs/delivery/*.md`,
     `.claude/workflows/carry-*.json`, `docs/plan-*.md`, their `dev/programme/`
     homes (`delivery/*.md`, `carries/carry-*.json`, `plan-*.md`), and nothing
     else. The
     record pull request that writes the window's rows otherwise stood unrowed
     in the very window it closed, and every stamp paid for it with
     --allow-rowless (v6.7.9, then v6.7.10 for #1749), deferring the row to the
     next record pull request forever. A record-class merge IS the record being
     written; demanding its row demands a record to record the record. Any
     other path in the diff -- one code file beside the delivery row -- breaks
     the class, and the merge owes its row exactly as before. `--allow-rowless`
     is unchanged for everything that is not exempt.

     (rule "flush", between rules 3 and 4) The record beat batches on a
     push, so a window can owe rows it is holding back. Before rule 4 reads
     the window, a stamp whose window owes a non-record-class row dispatches
     nightly.yml with lanes=beat (a dispatch flushes at any count) and waits for the record
     merge, then moves the checkout to that main, names the record pull
     request in the notes and waits for its gate (`flush_before_tag`). A flush
     that cannot dispatch or sees no merge in time leaves rule 5 to refuse;
     --dry-run dispatches nothing; --no-flush skips it.

  6. manifest.json's version equals VERSION before the stamp (a botched
     earlier stamp is fixed by hand, not papered over here).
  7. (rule "claims") The stamp commit passes `tests/env_drift.py --claims-only
     HEAD^1` -- the claims check main's own push run applies to it -- before
     anything is pushed, with or without --push. v6.6.0's commit failed that
     check and only main's push run found out. A refusal deletes the local
     tag, resets to the pre-stamp HEAD keeping RELEASE_NOTES.md, prints the
     check's output and exits 2. --dry-run makes no commit, so it never runs.

  8. (rule "register") The D6 register (dev/audit/rounds/round4/D6/) is
     re-recorded through its own generator, claims.py, from the tree being
     stamped. One row of it -- C42, "manifest version equals VERSION" -- is a
     snapshot of VERSION, and tests/harness_headers.py re-runs that generator
     on every push and fails when the committed register is not what it
     produces, so a stamp that moves VERSION and leaves the register behind is
     RED at the stamped head. A generator that fails refuses before the commit,
     with every file this stamp wrote put back. --dry-run writes nothing in the
     checkout but still runs the generator, in a temporary copy carrying the
     stamped files: v6.7.15's dry run passed and the real stamp refused at
     claims.py, a 3.12+ f-string under 3.11, because only the real run reached
     the generator.

--push-key PATH pushes the commit and the tag over a deploy key to the SSH URL
instead of to origin (#954): `main-protect-checks` (23698884) admits that key
(decision 0009 steps 5 and 6) and the `hpo-ledger` App 5094721 (decision 0011),
so a stamp push lands over the key and nothing else. The
key and its pinned host file are checked before rule 1, and a key push that is
refused is never retried as origin.

--trial cuts v<next>-beta.N, a version only a home that switched on pre-releases
is offered (release.yml publishes it with --prerelease). Its commit is a child of
origin/main that main never gets: only the tag is pushed, so VERSION on main, both
claim files, the register and every `git describe` from main read as before, and no
later stamp sees it (TAG_RE). Rules 1, 2, 3, 4 and 6 hold, with these differences:
--allow-red and --round-close are refused; N counts up within one X.Y.Z, and
TRIALS_PER_ROUND is the most one major gets (rule "trial"); rule 4's window starts at
the previous trial when one is above the last stamp, and may not be empty; the tool
adds the way back to the notes. Rules 5, "flush", "claims" and "register" guard what a
trial does not touch. Origin is read again before the push, and a regular version at
or above the trial's own refuses. `trial_run` writes nothing in the checkout.

What it writes: VERSION, the manifest version, CARD_VERSION in the bundled
card (console banner only -- card_drift.mjs is unchanged), both claim files
(the `claims-for:` stamp moves to the new version, the reason block is
rewritten, and every bare claim line is deleted -- a stamp empties the list,
the next branch restates its own footprint), and the D6 register re-recorded
from that tree by its own generator (rule "register"), then one commit and one
tag, which rule 7 checks before any push. Nothing is pushed without --push.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import inspect
import io
import json
import os
import pathlib
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION_FILE = ROOT / "VERSION"
MANIFEST = ROOT / "custom_components" / "heatpump_optimizer" / "manifest.json"
CARD_JS = (
    ROOT / "custom_components" / "heatpump_optimizer" / "www" / "heatpump-optimizer-card.js"
)
NOTES = ROOT / "RELEASE_NOTES.md"
CARD_VERSION_RE = re.compile(r'const CARD_VERSION = "\d+\.\d+\.\d+";')
CLAIM_FILES = (
    ROOT / "tests" / "golden" / "claimed_drift.txt",
    ROOT / "tests" / "golden" / "card_claimed_drift.txt",
)
# The D6 register: the committed output of claims.py, which tests/
# harness_headers.py re-runs (it declares `live-header`) and requires
# byte-identical to the committed files. One of its rows -- C42, "manifest
# version equals VERSION" -- is a snapshot of VERSION, so a stamp that moves
# VERSION and leaves the register behind is RED at the stamped head. The stamp
# re-records it through the generator itself, rather than editing the version
# row by hand, so a register that acquires another version-bearing row cannot
# silently drift behind the stamp that wrote it.
REGISTER_DIR = ROOT / "dev" / "audit" / "rounds" / "round4" / "D6"
REGISTER_GENERATOR = REGISTER_DIR / "claims.py"
REGISTER_FILES = (REGISTER_DIR / "claims.json", REGISTER_DIR / "claims.md")
# claims.py runs from ROOT (its ROOT = Path(".")), inserts tests/ and
# custom_components/ onto sys.path itself, and needs only the Home Assistant
# stub a stamp's checkout cannot be assumed to import.
REGISTER_PYTHONPATH = "tests/hastub"
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
# A trial version's tag. TAG_RE does not match it, so no real stamp counts one.
TRIAL_TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)-beta\.([1-9]\d*)$")
# The owner's bound on one round's trial versions. Between closeouts every version
# carries the last closed round's major (decision 0016), so a round is one major. Well
# under the 30 releases HACS reads: past those it would not see the last regular one.
TRIALS_PER_ROUND = 10
# release.yml's steps the self-test drives by name, and the publish step's
# read-back bound: GitHub lists a just-uploaded asset a moment after the upload
# returns, so one read raced it.
RELEASE_TREE_STEP = "Refuse a tag whose tree does not carry its version"
RELEASE_TAG_STEP = "Resolve the tag"
RELEASE_MAIN_STEP = "Refuse a commit that is not on main"
RELEASE_CREATE_STEP = "Create the GitHub release"
RELEASE_PUBLISH_STEP = "Publish the release once its asset is on it"
RELEASE_READBACK_ATTEMPTS = 5
# The self-test's bound on one run of a release.yml step. Against the stub
# gh, whose sleep returns at once, the shipped publish step exits 1 after 5
# reads in under 0.05 s, so a step still running at this bound has no bound.
RELEASE_STEP_TIMEOUT_S = 10
# Rule 4's population: the pull requests merged into main since the last tag.
# It is read off main's OWN first-parent line (window_log_args below). A
# subject there has taken two shapes, so both are matched, and a deploy-key
# merge may put the pull request title in the subject with `Merge pull
# request #N` only in the body -- the same grammar, read after the subject
# named nothing. The squash form is END-ANCHORED on purpose: `fix(#960): ...`
# is a branch commit naming an ISSUE, and an unanchored search over branch
# commits read seven of those as merged pull requests, one of them still open.
PR_RE = re.compile(r"\(#(\d+)\)\s*$")
MERGE_SUBJECT_RE = re.compile(r"^Merge pull request #(\d+)\b")
# The stamper's own commit. It carries no pull request by construction, and it
# lands inside a later window whenever a tag push failed (the rc=3 fallback
# leaves the commit behind), so it is excluded before the blindness alarm
# below counts what it could not attribute.
STAMP_SUBJECT_RE = re.compile(r"^v\d+\.\d+\.\d+: stamp\b")
# %h/%p/%s/%b, unit-separated, record-separated. The parent count is how a
# merge is recognised as one -- git says so, where a subject regex only
# guesses. %b is multi-line, so a line-oriented format would split the body
# into unreadable records; %x1e is the same record separator
# tests/delivery_status.py LOG_FORMAT uses.
WINDOW_FORMAT = "%h%x1f%p%x1f%s%x1f%b%x1e"
# Rule 2's gate. gh answers it when gh is installed; when it is not, the same
# question goes straight to the REST API, which needs the repository spelled
# out: a stamp is taken from a checkout of this repository by definition, and
# reading the slug back off `git remote` would make the gate depend on how the
# checkout was cloned rather than on which repository it is.
GITHUB_API = "https://api.github.com"
REPO = "tvofi/heatpump_optimizer"
TESTS_WORKFLOW = "Tests"
TESTS_WORKFLOW_FILE = "tests.yml"
CI_WORKFLOW = "CI"
CI_WORKFLOW_FILE = "ci.yml"
GATE_RUN_LIMIT = 5
GATE_TIMEOUT_S = 30.0
# The deploy-key push. The URL is derived from REPO, never read off or written
# to `origin`: worktrees share one repository config, so `git remote set-url`
# or a `-c` override there would re-point every sibling checkout's push. The
# key reaches ssh through the subprocess environment only.
KEY_PUSH_URL = f"git@github.com:{REPO}.git"
DEFAULT_KNOWN_HOSTS = "~/.zcode/github_known_hosts"
# A key push that cannot reach port 22 fails instead of hanging after the stamp
# commit and tag exist locally.
SSH_CONNECT_TIMEOUT_S = 30


class Refuse(SystemExit):
    def __init__(self, rule: int | str, why: str) -> None:
        super().__init__(f"stamp refused (rule {rule}): {why}")


def sh(*args: str, check: bool = True, env: dict | None = None) -> str:
    return subprocess.run(args, cwd=ROOT, text=True, capture_output=True, check=check,
                          env=env).stdout


# --- the push, to origin or over the deploy key -------------------------------

def push_key_problem(key: str, known_hosts: str) -> str | None:
    """Why the deploy key cannot be used, or None.

    The key must be a file of mode exactly 600: ssh refuses a looser one at
    push time, which is after the stamp commit and tag exist locally. The
    pinned host file must exist and be writable by its owner only, because a
    host file anyone can rewrite pins nothing. Neither path may be empty or
    carry whitespace, a quote or `%`: ssh re-parses `-o UserKnownHostsFile=` on
    its own and expands `%` tokens in both paths, so such a path fails at push
    time even though the shell quoting holds.
    """
    if not key or not known_hosts:
        return "the deploy key and the known_hosts path must both be non-empty"
    key_path, hosts_path = Path(key).expanduser(), Path(known_hosts).expanduser()
    for label, path in (("deploy key", key_path), ("known_hosts file", hosts_path)):
        if any(ch.isspace() or ch in "'\"%" for ch in str(path)):
            return (f"{label} path {str(path)!r} carries whitespace, a quote or %, "
                    "which ssh re-splits or expands")
    if not key_path.is_file():
        return f"deploy key {key_path} does not exist or is not a file"
    if not hosts_path.is_file():
        return f"known_hosts file {hosts_path} does not exist or is not a file"
    key_mode = stat.S_IMODE(key_path.stat().st_mode)
    if key_mode != 0o600:
        return f"deploy key {key_path} is mode {key_mode:o}, not 600"
    hosts_mode = stat.S_IMODE(hosts_path.stat().st_mode)
    if hosts_mode & 0o022:
        return f"known_hosts file {hosts_path} is mode {hosts_mode:o}; group or others can rewrite it"
    return None


def key_ssh_command(key: str, known_hosts: str) -> str:
    """The GIT_SSH_COMMAND the deploy-key push runs under, as measured on #201."""
    return (f"ssh -i {shlex.quote(str(Path(key).expanduser()))} -o IdentitiesOnly=yes "
            f"-o UserKnownHostsFile={shlex.quote(str(Path(known_hosts).expanduser()))} "
            f"-o StrictHostKeyChecking=yes -o ConnectTimeout={SSH_CONNECT_TIMEOUT_S}")


def title_refusal(title: str) -> str | None:
    """Why the stamp commit's subject, which carries the title, would publish this host (#2310)."""
    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
    import ref_privacy
    return ref_privacy.refusal("main", (("the title", title),))


def content_held(commit: str = "HEAD") -> "list[str]":
    """What the stamp commit's files would publish of a host or a credential (content_guard.py)."""
    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
    import content_guard
    return content_guard.refusal(str(ROOT), commit)


def push_via(refspec: str, key: str | None = None, known_hosts: str | None = None,
             runner=None, environ=None) -> str:
    """Push one refspec: to origin with no key, exactly as before; over the key
    to KEY_PUSH_URL otherwise. There is no fallback between the two -- after
    the bypass narrows, an origin retry is a refused push mid-release."""
    runner = runner or sh
    if key is None:
        return runner("git", "push", "origin", refspec)
    env = dict(os.environ if environ is None else environ)
    env["GIT_SSH_COMMAND"] = key_ssh_command(key, known_hosts or DEFAULT_KNOWN_HOSTS)
    return runner("git", "push", KEY_PUSH_URL, refspec, env=env)


def refresh_origin(runner=None) -> str | None:
    """Fetch origin after a key push. A push to origin updates origin/main as it
    goes; a push to a URL does not, so without this the checkout still reads
    main as the pre-stamp commit. Returns a warning rather than raising: the
    stamp is already public when this runs."""
    try:
        (runner or sh)("git", "fetch", "origin", "--quiet")
    except subprocess.CalledProcessError as exc:
        why = (exc.stderr or "").strip().splitlines()
        return "could not refresh origin after the key push: " + (why[-1] if why else "git fetch failed")
    return None


# --- pure pieces (covered by --self-test) -----------------------------------

def bump(version: str, part: str) -> str:
    """patch or minor. There is no major arm: a major is a closed audit round
    (decision 0016), assigned by `next_version` from --round-close alone."""
    major, minor, patch = (int(x) for x in version.strip().split("."))
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    raise ValueError(part)


def next_version(current: str, part: str | None, round_close: int | None,
                 roster_round: int | None) -> tuple[str | None, str | None]:
    """The version this stamp assigns, or why it refuses: `(next, None)` or
    `(None, why)`. Decision 0016 (tvofi, 2026-10-29): each full audit round
    is a major version equal to the round number at its closeout, so
    `--round-close N` stamps N.0.0 and refuses an N that is not above the
    current major, an N the roster's round contradicts (`roster_round` None,
    an unreadable roster, refuses too), and an N given beside --bump. A
    plain `--bump major` refuses, so no major skips the rule."""
    if round_close is not None:
        if part is not None:
            return None, "--round-close sets the whole version; it takes no --bump"
        major = version_tuple(current)[0]
        if round_close <= major:
            return None, (f"round {round_close} is not above the current major {major} "
                          f"(VERSION {current.strip()}); a round closes once, upward")
        if round_close != roster_round:
            seen = "no readable roster" if roster_round is None else f"the roster's round {roster_round}"
            return None, (f"--round-close {round_close} disagrees with {seen}; "
                          "the major is the round being closed")
        return f"{round_close}.0.0", None
    if part == "major":
        return None, ("a major version is a closed audit round (decision 0016): "
                      "use --round-close <round>, not --bump major")
    if part is None:
        return None, "one of --bump patch|minor or --round-close <round> is required"
    return bump(current, part), None


def bump_base(current: str, tags: list[str]) -> str:
    """The version a bump starts from: VERSION, or the highest release tag
    when one stands above it. A tag cut by hand at a tree whose VERSION was
    never moved (v7.1.2 at VERSION 7.1.1) leaves VERSION behind the tags, and
    a bump from VERSION alone proposes that existing tag, which rule 3 then
    refuses; from here the next stamp steps past it. `tags` is every tag name
    read, release-shaped or not: TAG_RE drops the rest, so a v6.2.15-rc1
    moves nothing."""
    tops = [version_tuple(t) for t in tags if TAG_RE.match(t)]
    return ".".join(map(str, max([version_tuple(current), *tops])))


def last_stamped_tag(tags: list[str], version_at) -> str | None:
    """The newest release tag a stamp made: the newest whose own tree's
    VERSION equals its name. Rules 4 and 5 and the flush read their window
    from it. A hand tag over a tree it did not stamp (v7.1.2 at VERSION
    7.1.1) carries no notes section and no disposition pass of its own, so a
    window anchored there would drop the merges the hand tag passed over.
    `version_at(tag)` returns that tree's VERSION text, or None where it has
    none (`tag_version` reads it through git); it is called newest first and
    only until a tag matches."""
    for tag in sorted((t for t in tags if TAG_RE.match(t)), key=version_tuple, reverse=True):
        if (version_at(tag) or "").strip() == tag[1:]:
            return tag
    return None


def tag_version(tag: str) -> str | None:
    """The VERSION file of `tag`'s tree, or None where it has none (git show
    fails and prints nothing to stdout)."""
    return sh("git", "show", f"{tag}:VERSION", check=False) or None


def trial_tuple(tag: str) -> tuple[int, ...] | None:
    """(major, minor, patch, N) of a trial tag, None for any other name."""
    found = TRIAL_TAG_RE.match(tag)
    return tuple(int(x) for x in found.groups()) if found else None


def next_trial(nxt: str, tags: list[str]) -> tuple[str | None, str | None]:
    """The trial version of the coming version `nxt`, or why it refuses:
    `(version, None)` or `(None, why)`. A trial below an earlier one that has not
    shipped refuses: a home on the earlier one would never be offered it."""
    target = version_tuple(nxt)
    trials = {t for t in map(trial_tuple, tags) if t and t[0] == target[0]}
    if len(trials) >= TRIALS_PER_ROUND:
        return None, (f"{len(trials)} trial versions carry major {target[0]} already; "
                      f"one round gets {TRIALS_PER_ROUND}")
    top = max(trials, default=(0, 0, 0, 0))
    if target < top[:3]:
        return None, (f"{nxt} is below the trial v{'.'.join(map(str, top[:3]))}-beta.{top[3]}, "
                      "so a home on that one would not be offered it")
    return f"{nxt}-beta.{top[3] + 1 if target == top[:3] else 1}", None


def trial_window_start(last_tag: str, tags: list[str]) -> str:
    """Where a trial's notes start: the newest trial above the last stamp, or that
    stamp. HACS shows the notes of every version between the installed one and the
    offered one, so each trial names only what is new in it. A trial's parent is on
    main, so `<trial>..HEAD` is main's own line since it."""
    floor = version_tuple(last_tag)
    trials = [t for t in tags if trial_tuple(t) and trial_tuple(t)[:3] > floor]
    return max(trials, key=trial_tuple, default=last_tag)


def trial_notes(text: str, version: str, stable: str) -> str:
    """`text` with the way back from trial `version` to `stable` at the end of the
    trial's own section, which opens the file (`notes_section`)."""
    back = f"""### Going back

This is a trial version. {stable} is the last regular version. To go back to it:

1. Turn off the *Pre-release* switch of this integration. Home Assistant does not go back by itself.
2. Run the action `update.install` on the integration's update entity with `version: {stable}`.
3. Restart Home Assistant.

Make a backup before you install a trial version. An older version may not be able to read what a newer one has learned and saved; that part then starts again, unless you restore the backup."""
    head, mark, rest = text.partition(f"## v{version}\n")
    body, more, older = rest.partition("\n## v")
    return f"{head}{mark}{body.rstrip()}\n\n{back}\n{more}{older}"


def release_step_script(name: str, workflow: Path | None = None) -> str:
    """The bash text of release.yml's step `name`: its `run: |` block,
    dedented. The self-test and the PR's tree proof run this, so what they
    drive is the workflow's own text."""
    lines = (workflow or ROOT / ".github" / "workflows" / "release.yml").read_text().splitlines()
    at = lines.index(f"      - name: {name}")
    run_at = next(i for i in range(at + 1, len(lines)) if lines[i].strip() == "run: |")
    body = []
    for line in lines[run_at + 1:]:
        if line.strip() and not line.startswith(" " * 10):
            break
        body.append(line[10:])
    return "\n".join(body).rstrip("\n") + "\n"


def roster_round_at(root: Path) -> int | None:
    """The round of the newest roster in the checkout at `root`, through
    roster_lib's own `roster_path` and `roster_round`; None when there is none."""
    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
    import roster_lib
    try:
        return roster_lib.roster_round(roster_lib.roster_path(str(root)))
    except roster_lib.RosterNotFound:
        return None


def version_tuple(v: str) -> tuple[int, int, int]:
    a, b, c = (int(x) for x in v.strip().lstrip("v").split("."))
    return a, b, c


def notes_section(text: str, version: str) -> str | None:
    """Body of the '## v<version>' section, which must be the first section."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("## "):
            if line != f"## v{version}":
                return None
            body: list[str] = []
            for rest in lines[i + 1:]:
                if rest.startswith("## v"):
                    break
                body.append(rest)
            return "\n".join(body).strip()
    return None


def pr_from_subject(subject: str, body: str = "") -> str | None:
    """The pull request a first-parent commit on main carries, or None.

    Two subject shapes, because main has produced both: GitHub's merge commit
    (`Merge pull request #N from ...`) and the squash subject (`... (#N)`).
    Which one is in force is a per-merge choice nothing in this repository
    pins, so rule 4 reads both rather than the one that was current when it
    was written.

    A deploy-key merge may carry the pull request title as the subject, with
    the number only on a body line `Merge pull request #N` -- the same
    grammar as the merge subject, read only after the subject named nothing.
    `Fixes #N` is an issue close, not that line. Kept in step with
    `tests/delivery_status.py` `subject_number`.
    """
    merge = MERGE_SUBJECT_RE.match(subject)
    if merge:
        return merge.group(1)
    squash = PR_RE.search(subject)
    if squash:
        return squash.group(1)
    for line in body.splitlines():
        merge = MERGE_SUBJECT_RE.match(line.strip())
        if merge:
            return merge.group(1)
    return None


def merged_prs(subjects: list[str]) -> set[str]:
    return {pr for pr in (pr_from_subject(s) for s in subjects) if pr}


def _row_message(row: tuple) -> tuple[str, str]:
    """(subject, body) from a parse_window row; body empty on the 3-field form."""
    return row[2], row[3] if len(row) > 3 else ""


def prs_from_window(window: list[tuple]) -> set[str]:
    """Rule 4's population from a parsed window, including a body Merge line."""
    return {pr for pr in (pr_from_subject(*_row_message(row)) for row in window) if pr}


def window_log_args(last_tag: str, head: str = "HEAD") -> list[str]:
    """Rule 4's window: main's own commits, never the merged branches'.

    Without --first-parent the log walks into every merged branch, so the
    subjects read are the branch author's rather than main's merges -- which
    both loses the merges (a merge subject is not in the branch) and invents
    pull requests out of issue references in branch commit messages.
    """
    return ["git", "log", f"{last_tag}..{head}", "--first-parent",
            f"--format={WINDOW_FORMAT}"]


def parse_window(raw: str) -> list[tuple[str, int, str, str]]:
    """(abbreviated sha, parent count, subject, body) per first-parent commit.

    A non-empty record that does not carry WINDOW_FORMAT's sha/parents/subject
    fields is REFUSED, not skipped. Skipping it returns the same empty list a
    clean empty window returns, and that is the failure path this whole change
    exists to close (#1041 comment 5693093076): the derivation that produces
    the population a check quantifies over must not answer "nothing merged"
    when it means "I could not read this". The first version of this function
    had the bare `continue`, written by a seat that had just read that
    analysis, which is how durable the shape is.

    Records are `%x1e`-separated because `%b` is multi-line: a line-oriented
    split would treat each body line as its own unreadable commit.
    """
    rows = []
    for record in raw.split("\x1e"):
        record = record.lstrip("\n")
        if not record.strip():
            continue
        parts = record.split("\x1f")
        if len(parts) < 3:
            raise Refuse(4, f"git log --first-parent returned a line rule 4 cannot read: "
                            f"{record!r}. A window that cannot be read is not an empty one.")
        sha, parents, subject = parts[0], parts[1], parts[2]
        body = "\x1f".join(parts[3:]) if len(parts) > 3 else ""
        rows.append((sha, len(parents.split()), subject, body))
    return rows


def blind_merges(window: list[tuple[str, int, str]]) -> list[tuple[str, str]]:
    """(sha, subject) for window merges no pull request could be read from.

    A commit with two or more parents on main's first-parent line is a merge
    by git's own account, so one whose subject yields no number is a merge
    this rule cannot quantify over. It is named and refused rather than
    dropped from the population, which is how the enumerator went blind in
    the first place.
    """
    return [(sha, subject) for row in window
            for sha, parents, subject, body in [
                (row[0], row[1], row[2], row[3] if len(row) > 3 else "")]
            if parents >= 2 and pr_from_subject(subject, body) is None]


def unattributed_direct_pushes(window: list[tuple[str, int, str]]) -> list[tuple[str, str]]:
    """(sha, subject) for a single-parent commit on main's first-parent line
    that names no pull request and is not the stamp's own commit.

    D11-s1-02. `blind_merges` below only looks at commits with two or more
    parents -- a merge by git's own account -- so a commit pushed straight to
    main with one parent, over the DeployKey bypass rather than through a
    pull request, never reaches it. `enumeration_went_blind` only fires when
    the WHOLE window is unattributable, so the same direct push mixed in
    beside ordinary merges leaves `prs` non-empty and stays silent there too.
    Between the two, this shape was reported by no enumerator (weakened:
    capability, no incident -- measured by injecting one push, not found in
    this window).

    Deliberately NOT folded into `rule4_problem`'s refusal: rule 4's own
    fixture below relies on a single-parent, unattributed commit from before
    decision 0010's merge-commit history being tolerated without a sha
    citation ("an issue number is never demanded of the notes"), and wiring
    this in would re-demand exactly that citation. It stands as its own
    enumerator so the shape has a check at all; a seat deciding to gate a
    release on it is a separate, owner-facing change.
    """
    return [(sha, subject) for row in window
            for sha, parents, subject, body in [
                (row[0], row[1], row[2], row[3] if len(row) > 3 else "")]
            if parents == 1 and not STAMP_SUBJECT_RE.match(subject)
            and pr_from_subject(subject, body) is None]


def enumeration_went_blind(window: list[tuple[str, int, str]],
                           prs: set[str], blind: list[tuple[str, str]]) -> bool:
    """True when the window holds commits and the rule attributed nothing.

    Zero pull requests means either `nothing merged` or `the subject shapes
    above no longer describe main`, and a rule that cannot tell those apart
    passes notes that omit everything. Stamp commits are excluded because
    they carry no pull request by construction; `blind` is excluded because
    those are already refused by name, with their own message.

    The one shape that fires this honestly-but-unhelpfully is a window whose
    every commit was pushed to main directly with no pull request at all.
    That is a release worth a human look, so it refuses rather than guessing.
    """
    unstamped = [row for row in window if not STAMP_SUBJECT_RE.match(row[2])]
    return bool(unstamped) and not prs and not blind


def rule4_problem(window: list[tuple[str, int, str]], body: str,
                  last_tag: str, nxt: str) -> str | None:
    """Rule 4's whole verdict on one window and one notes body.

    Returns the refusal's reason, or None. It is a function rather than a run
    of statements inside main() because rule 4 had no way to be exercised
    without taking a release: the enumerator underneath it read the wrong
    commits for twenty-five merges and nothing could run it to find out.
    """
    prs = prs_from_window(window)
    blind = blind_merges(window)
    if enumeration_went_blind(window, prs, blind):
        return (f"read no merged pull request from any of the {len(window)} commit(s) on main "
                f"since {last_tag}; rule 4 cannot reject notes that omit a merge it never saw, "
                f"so it refuses rather than pass. Newest subject: {window[0][2]!r}")
    unnamed = [(sha, subject) for sha, subject in blind if sha not in body]
    if unnamed:
        return (f"merged into main since {last_tag} with no pull request in the subject, and not "
                f"named by sha in the v{nxt} notes: "
                + "; ".join(f"{sha} {subject!r}" for sha, subject in unnamed))
    missing = sorted((pr for pr in prs if not re.search(rf"#{pr}(?!\d)", body)), key=int)
    if missing:
        return f"merged since {last_tag} but not mentioned in the v{nxt} notes: #{', #'.join(missing)}"
    return None


def rewrite_card_version(text: str, new_version: str) -> tuple[str, str | None]:
    """Replace CARD_VERSION in the bundled card. Returns (new_text, old_version)."""
    match = re.search(r'const CARD_VERSION = "(\d+\.\d+\.\d+)";', text)
    if not match:
        raise ValueError("no CARD_VERSION constant in card")
    old = match.group(1)
    new_text, n = CARD_VERSION_RE.subn(
        f'const CARD_VERSION = "{new_version}";', text, count=1
    )
    if n != 1:
        raise ValueError("could not rewrite CARD_VERSION")
    return new_text, old


def rewrite_manifest_version(text: str, new_version: str) -> str:
    """The manifest's text with its version moved; a text without one refuses."""
    text, n = re.subn(r'"version":\s*"[^"]+"', f'"version": "{new_version}"', text, count=1)
    if n != 1:
        raise Refuse(6, "could not rewrite the manifest version")
    return text


#: The two-line note a branch writes in place of a may-drift entry it
#: suspends for its own claim (R8-P3; R9-F2.3 and R10-SAV-BASELINE wrote it
#: so). The second line's tail after ") " is the suspended entry's first line,
#: verbatim, minus its `# may-drift: ` marker; the entry's continuation lines
#: stay where they were, after the note.
SUSPEND_HEAD_RE = re.compile(
    r"^# \((?P<who>[^()]+) suspends (?P<name>\w+)'s may-drift entry for its "
    r"claim below; restore it,$")
SUSPEND_TAIL_RE = re.compile(
    r"^#  verbatim, when the stamp empties the list\) "
    r"(?P<entry>(?P<name>\w+) -- .*)$")
MAY_DRIFT_LINE_RE = re.compile(r"^# may-drift:\s*(\w+)")


def restore_suspended(text: str) -> tuple[str, list[str], list[str]]:
    """Put every suspended may-drift entry back, verbatim, as a stamp owes.

    Returns (new_text, restored, stale). A stamp deletes every claim, and the
    claim a suspension was made for goes with it, so the entry it suspended
    must come back in the same commit: `env_drift.py --claims-only HEAD^1`
    (rule "claims") refuses a post-stamp tree that leaves an allowed name
    neither may-drift nor claimed (MAY-DRIFT UNCOVERED), and no earlier
    commit can restore it -- at the old VERSION the claim is still live and a
    name cannot be both, and a branch that moves no fixture may not delete
    the claim (RECORD PR CLAIMS). v7.0.1 was refused exactly so, twelve names.

    The restore is the suspension run backwards, in place: each two-line note
    becomes `# may-drift: <the note's tail>`, and the entry's continuation
    lines, which the suspension left where they were, are not touched. A
    note whose name already has a live entry is stale -- the live line is the
    verbatim one -- and is dropped. A head without its tail, or two notes for
    one name, is not a stamp's to guess at: ValueError, which refuses the
    stamp before anything is written.
    """
    lines = text.splitlines()
    live = {m.group(1) for line in lines if (m := MAY_DRIFT_LINE_RE.match(line))}
    out: list[str] = []
    restored: list[str] = []
    stale: list[str] = []
    i = 0
    while i < len(lines):
        head = SUSPEND_HEAD_RE.match(lines[i])
        if not head:
            out.append(lines[i])
            i += 1
            continue
        name = head.group("name")
        tail = SUSPEND_TAIL_RE.match(lines[i + 1]) if i + 1 < len(lines) else None
        if not tail or tail.group("name") != name:
            raise ValueError(
                f"the suspension note for {name} (line {i + 1}) is not followed by "
                f"its '#  verbatim, when the stamp empties the list) {name} -- ...' "
                "line, so the entry it suspended cannot be restored verbatim")
        if name in restored or name in stale:
            raise ValueError(f"two suspension notes for {name}; restore one by hand")
        i += 2
        if name in live:
            stale.append(name)
            continue
        restored.append(name)
        out.append(f"# may-drift: {tail.group('entry')}")
    return "\n".join(out) + "\n", restored, stale


def rewrite_claims(text: str, new_version: str, title: str) -> tuple[str, str | None, int]:
    """Move the stamp, rewrite the reason block, delete every bare claim.

    Returns (new_text, old_stamp, deleted_claims). The reason block is the run
    of comment lines that follows `# claims-for:` up to the first non-comment
    or `# may-drift:` line; `# may-drift:` lines are never touched. Every
    suspended entry is restored first (`restore_suspended`), because the
    claims it was suspended for are the ones deleted here -- and restored in
    place, so a note that sat where the first entry was ends the reason block
    as that entry did, instead of reading as reason text the stamp deletes.
    """
    text, _, _ = restore_suspended(text)
    lines = text.splitlines()
    out: list[str] = []
    old_stamp = None
    deleted = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^# claims-for:\s*(\S+)", line)
        if m:
            old_stamp = m.group(1)
            out.append(f"# claims-for: {new_version}")
            out.append("#")
            out.append(f"# v{new_version}: {title}. The stamp empties the list; the")
            out.append("# next branch restates its own footprint, claims included.")
            out.append("#")
            i += 1
            while i < len(lines) and lines[i].startswith("#") and not lines[i].startswith("# may-drift:"):
                i += 1
            continue
        if line.strip() and not line.startswith("#"):
            deleted += 1
            i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out) + "\n", old_stamp, deleted


def runs_path(head: str, repo: str = REPO) -> str:
    """The query rule 2 asks: this commit's push runs, newest first."""
    return f"repos/{repo}/actions/runs?head_sha={head}&event=push"


def runs_url(head: str, repo: str = REPO, api: str = GITHUB_API) -> str:
    return f"{api}/{runs_path(head, repo)}"


def jobs_path(run_id, repo: str = REPO) -> str:
    """One run's jobs, each at its latest attempt."""
    return f"repos/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100"


def rest_headers(token: str | None) -> dict[str, str]:
    """The repository is public, so the unauthenticated query works too; a
    GH_TOKEN only buys the higher rate limit."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "heatpump-optimizer-stamp",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def is_tests_run(run: dict) -> bool:
    """gh selects the gate by workflow name; so do we, and by the workflow
    file as well, so a renamed `name:` does not silently select nothing."""
    return ((run.get("name") or "").strip() == TESTS_WORKFLOW
            or (run.get("path") or "").rsplit("/", 1)[-1] == TESTS_WORKFLOW_FILE)


def runs_from_payload(payload: dict, limit: int = GATE_RUN_LIMIT) -> list[dict]:
    """Reduce a /actions/runs payload to the newest five Tests runs as
    {status, conclusion, databaseId}, the shape gate_verdict reads. The API
    answers newest first."""
    runs = [{"status": r.get("status"), "conclusion": r.get("conclusion"), "databaseId": r.get("id")}
            for r in (payload.get("workflow_runs") or []) if is_tests_run(r)]
    return runs[:limit]


def is_ci_run(run: dict) -> bool:
    """The umbrella's run, by name and by file, as is_tests_run."""
    return ((run.get("name") or "").strip() == CI_WORKFLOW
            or (run.get("path") or "").rsplit("/", 1)[-1] == CI_WORKFLOW_FILE)


def ci_gate():
    """`tools/ci/gate.py`, loaded by path (tools/ci is no package): its `status` is the one rule
    splitting a run's jobs into PRODUCT and MACHINERY, so rule 2 keeps no copy of either set."""
    spec = importlib.util.spec_from_file_location("ci_gate", ROOT / "tools" / "ci" / "gate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def product_runs(payload: dict, jobs_of, ci, limit: int = GATE_RUN_LIMIT) -> "list[dict] | None":
    """Each of HEAD's newest five ci.yml push runs reduced to its PRODUCT verdict, `ci.status`
    over the run's latest jobs under the push class (MACHINERY beside it, read by --gate-check),
    or None when HEAD has no ci.yml push run (a pre-umbrella HEAD, the fallback's). Green is
    final and red is final, whatever the run still runs; unread is pending while the run runs and
    concluded "product unread", not green, once it completed."""
    ci_runs = [r for r in (payload.get("workflow_runs") or []) if is_ci_run(r)][:limit]
    if not ci_runs:
        return None
    out = []
    for r in ci_runs:
        prod, mach = ci.status({j.get("name"): (j.get("status"), j.get("conclusion"))
                                for j in jobs_of(r.get("id"))}, "push")
        done = prod != ci.UNREAD or r.get("status") == "completed"
        out.append({"status": "completed" if done else r.get("status"),
                    "conclusion": ("success" if prod == ci.GREEN else f"product {prod}") if done else None,
                    "product": prod, "machinery": mach, "databaseId": r.get("id")})
    return out


def tests_run_fallback(payload: dict) -> list[dict]:
    """THE THREE-ROUND FALLBACK (plan/ci-layout EXECUTION.md 3): a HEAD
    with no ci.yml push run predates the umbrella, so its rule 2 evidence is
    its Tests push run, read as before P2b. It lives in this function alone,
    so it can be split out of P2b or deleted whole."""
    return runs_from_payload(payload)


def gate_verdict(runs: list[dict], what: str = "Tests run") -> tuple[bool, str]:
    """(green, why) for rule 2, from either path's runs: green on a
    completed `success` alone (a skipped gate, or RATE-LIMITED's failed job,
    is not green)."""
    done = [r for r in runs if r["status"] == "completed"]
    green = any(r["conclusion"] == "success" for r in done)
    pending = [r for r in runs if r["status"] != "completed"]
    why = (f"no completed {what} for HEAD yet" if not done else
           f"{what} for HEAD concluded {[r['conclusion'] for r in done]}")
    if pending:
        why += f"; {len(pending)} run(s) still in progress"
    return green, why


def gate_source(which=shutil.which) -> str:
    """Which path rule 2 takes. gh when it is on PATH, REST when it is not --
    decided here rather than by a subprocess raising FileNotFoundError from
    under the check, which is how a missing binary used to outrank
    --allow-red."""
    return "gh" if which("gh") else "rest"


@contextlib.contextmanager
def _rebound(values: dict):
    """The module globals in `values`, rebound for the block and restored after."""
    saved = {name: globals()[name] for name in values}
    globals().update(values)
    try:
        yield
    finally:
        globals().update(saved)


@contextlib.contextmanager
def _refusals_recorded():
    """The lines of this file that construct a `Refuse` while the block runs."""
    here, lines, init = Path(__file__).resolve(), set(), Refuse.__init__

    def recording(self, *args, **kwargs):
        frame = sys._getframe(1)
        if Path(frame.f_code.co_filename).resolve() == here:
            lines.add(frame.f_lineno)
        init(self, *args, **kwargs)

    Refuse.__init__ = recording
    try:
        yield lines
    finally:
        Refuse.__init__ = init


def _unreached_refusals(source: str, lines: set) -> list[str]:
    """Every `raise Refuse(...)` outside the self-test that no line in `lines` falls in."""
    import ast

    return [f"{fn.name}:{n.lineno}" for fn in ast.parse(source).body
            if isinstance(fn, ast.FunctionDef) and fn.name not in ("_self_test", "_stamp_run_rows")
            for n in ast.walk(fn)
            if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call)
            and getattr(n.exc.func, "id", "") == "Refuse"
            and not any(n.lineno <= line <= n.end_lineno for line in lines)]


def _stamp_run_rows(check) -> None:
    """Every refusal of main, stamp_run, adopt_main, flush_before_tag and
    publish_stamp, reached over a throwaway checkout with a local bare origin:
    one row per refusal (its rule and words), and the unmutated fixture as the
    null row. git may use the file protocol only, and every collaborator that
    would reach GitHub is a double."""
    from functools import partial
    from types import SimpleNamespace
    from throwaway_git import throwaway_git_environ, throwaway_git_init

    real = ROOT

    def state() -> tuple:
        return tuple(subprocess.run(["git", *a], cwd=real, text=True, capture_output=True).stdout
                     for a in (("rev-parse", "HEAD"), ("status", "--porcelain"), ("tag", "--list")))

    before = state()
    with throwaway_git_environ(), tempfile.TemporaryDirectory(prefix="stamp-rows-") as tmp:
        os.environ["GIT_ALLOW_PROTOCOL"] = "file"
        repo, origin = Path(tmp) / "repo", Path(tmp) / "origin.git"
        throwaway_git_init(origin, "-q", "--bare", "-b", "main")
        throwaway_git_init(repo, "-q", "-b", "main")

        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=repo, text=True, capture_output=True, check=True).stdout

        moved = {name: repo / globals()[name].relative_to(real) for name in
                 ("VERSION_FILE", "MANIFEST", "CARD_JS", "NOTES", "REGISTER_DIR", "REGISTER_GENERATOR")}
        claims, register = (tuple(repo / p.relative_to(real) for p in group)
                            for group in (CLAIM_FILES, REGISTER_FILES))
        version, manifest, card, notes = (moved[n] for n in ("VERSION_FILE", "MANIFEST", "CARD_JS", "NOTES"))

        def put(path: Path, text: str) -> None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

        put(version, "1.2.3\n")
        put(manifest, '{"version": "1.2.3"}\n')
        put(card, 'const CARD_VERSION = "1.2.3";\n')
        put(notes, "# Notes\n")
        for path in claims:
            put(path, "# claims-for: 1.2.3\n")
        put(moved["REGISTER_GENERATOR"], "")
        for path in register:
            put(path, "{}\n")
        git("add", "-A")
        git("commit", "-q", "-m", "v1.2.3: stamp base")
        git("tag", "v1.2.3")
        git("checkout", "-q", "-b", "work")
        put(repo / "code.txt", "x\n")
        git("add", "-A")
        git("commit", "-q", "-m", "work")
        git("checkout", "-q", "main")
        git("merge", "-q", "--no-ff", "-m", "Merge pull request #7 from x/work", "work")
        git("remote", "add", "origin", str(origin))
        git("push", "-q", "origin", "main", "--tags")
        base = git("rev-parse", "HEAD").strip()
        good_notes = "## v1.2.4\n\n- work (#7).\n"

        def commit(path: Path, text: str):
            def change():
                put(path, text)
                git("commit", "-q", "-am", "fixture mutation")
                git("push", "-q", "origin", "HEAD:main")
            return change

        def fail_push(*a, **k):
            raise subprocess.CalledProcessError(1, "git push", stderr="rejected")

        flush = partial(flush_before_tag, owed_rows=lambda t: [], notes=notes,
                        wait_gate=lambda h: (True, "ok"))
        publish = partial(publish_stamp, claims_selfcheck=lambda: (True, "ok"), content_held=lambda: [],
                          push_via=lambda *a: None, refresh_origin=lambda: None,
                          undo_local_stamp=partial(undo_local_stamp, notes=notes))
        fixture = dict(
            moved, ROOT=repo, CLAIM_FILES=claims, REGISTER_FILES=register,
            tests_gate=lambda h: (True, "ok"),
            disposition_gate=lambda last_tag, head=None: (True, "cleared"),
            title_refusal=lambda title: "that title" if title == "bad" else None,
            flush_before_tag=flush, publish_stamp=publish, push_via=lambda *a: None,
            dry_run_register=partial(dry_run_register, root=repo))

        def uncleared(output: str) -> dict:
            return {"disposition_gate": lambda last_tag, head=None: (False, output)}

        def flushed(record_flush, **more) -> dict:
            return {"flush_before_tag": partial(flush, owed_rows=lambda t: [("9", "abc1234")],
                                                record_flush=record_flush, **more)}

        def stray_file(owed, head):
            put(repo / "stray.txt", "")
            return ["9"], "merged"

        cli = ["--bump", "patch", "--title", "t", "--dry-run"]
        said = []  # the last row's output

        # (name, rule, words, then: args, doubles, change, argv for main)
        def row(name, rule, words, args=None, doubles=None, change=None, argv=None):
            git("checkout", "-q", "-f", "main")
            git("reset", "-q", "--hard", base)
            git("clean", "-q", "-fdx")
            git("push", "-q", "-f", "origin", f"{base}:main")
            for tag in git("tag", "--list").split():
                if tag != "v1.2.3":
                    git("tag", "-d", tag)
            for line in git("ls-remote", "--tags", "origin").splitlines():
                if not line.endswith("/v1.2.3"):
                    git("push", "-q", "origin", ":" + line.split("\t")[1])
            put(notes, good_notes)
            a = dict(bump="patch", round_close=None, title="t", push=False, push_key=None,
                     trial=False, known_hosts=None, dry_run=True, allow_red=False, allow_rowless=False, no_flush=False)
            a.update(args or {})
            got, out = None, io.StringIO()
            said[:] = [out]
            with _rebound({**fixture, **(doubles or {})}):
                try:
                    if change:
                        change()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                        got = main(argv) if argv else (trial_run if a["trial"] else stamp_run)(SimpleNamespace(**a))
                except (Exception, SystemExit) as exc:
                    got = exc
            if rule is None:
                passed = got == 0
            else:
                passed = (isinstance(got, Refuse) and str(got).startswith(f"stamp refused (rule {rule}): ")
                          and words in str(got))
            check(f"stamp rows: {name}", passed)
            if not passed:
                print(f"       got {got!r}")

        real_run = dict(dry_run=False)
        row("null: the unmutated fixture dry-runs to exit 0", None, "")
        row("main: a title refusal", "title", "that title would publish",
            argv=["--bump", "patch", "--title", "bad", "--dry-run"])
        row("main: an unusable deploy key", "push-key", "origin is not a fallback",
            argv=cli + ["--push", "--push-key", str(repo / "nokey")])
        # The same words come again after the fetch; only this one comes before any git call.
        row("a --bump major, before anything is fetched", 3, "--round-close", args=dict(bump="major"),
            doubles={"sh": lambda *a, **k: 1 / 0})
        row("HEAD off origin/main", 1, "is not origin/main",
            change=lambda: git("commit", "-q", "--allow-empty", "-m", "local"))
        row("a dirty tree", 1, "working tree has changes beyond",
            change=lambda: put(repo / "stray.txt", ""))
        row("a red gate", 2, "gate is red", doubles={"tests_gate": lambda h: (False, "gate is red")})
        row("a round the fetched tags have passed", 3, "nothing was written",
            args=dict(bump=None, round_close=2), doubles={"roster_round_at": lambda root: 2},
            change=lambda: git("tag", "v2.0.0"))
        # The two backstops behind bump_base: reached with bump_base blind to the tags.
        row("the next tag exists", 3, "tag v1.2.4 already exists",
            doubles={"bump_base": lambda current, tags: current}, change=lambda: git("tag", "v1.2.4"))
        row("next below the highest tag", 3, "is not above the highest tag 9.0.0",
            doubles={"bump_base": lambda current, tags: current}, change=lambda: git("tag", "v9.0.0"))
        row("no notes section", 4, "must open with a non-empty",
            change=lambda: put(notes, "# Notes\n"))
        row("notes omitting a merged PR", 4, "not mentioned in the v1.2.4 notes: #7",
            change=lambda: put(notes, "## v1.2.4\n\n- nothing.\n"))
        row("rows: a PR rule 4 does not name", "rows", "lists #99 without a",
            doubles=uncleared("  pending  #99 " + base[:7] + " 1 commit(s)"))
        row("rows: a sha rule 4 does not name", "rows", "lists #7 at merge 0000000",
            doubles=uncleared("  pending  #7 0000000 1 commit(s)"))
        row("rows: an uncleared window", "rows", "with no disposition",
            doubles=uncleared("UNCHECKED"))
        row("manifest behind VERSION", 6, "!= VERSION 1.2.3",
            change=commit(manifest, '{"version": "0.0.1"}\n'))
        row("no CARD_VERSION", 6, "could not read CARD_VERSION",
            change=commit(card, "x\n"))
        row("a claim file the stamp cannot restore", "claims", "suspension note",
            change=commit(claims[0], "# claims-for: 1.2.3\n# (x suspends y's may-drift entry for its "
                             "claim below; restore it,\n"))
        row("a manifest the rewrite cannot match", 6, "could not rewrite the manifest version",
            args=real_run, change=commit(manifest, '{"vers\\u0069on": "1.2.3"}\n'))
        row("flush: a dirty tree after the record merge", 1, "after the record flush",
            args=real_run, doubles=flushed(stray_file))
        row("flush: a red flushed head", 2, "the flushed head's gate: red",
            args=real_run, doubles=flushed(lambda o, h: (["9"], "merged"),
                                           wait_gate=lambda h: (False, "red")))
        row("publish: the claims self-check fails", "claims", "env_drift.py --claims-only",
            args=real_run, doubles={"publish_stamp": partial(publish, claims_selfcheck=lambda: (False, "no"))})
        row("publish: held content", "content", "a host or a credential",
            args=dict(real_run, push=True),
            doubles={"publish_stamp": partial(publish, content_held=lambda: ["h"])})
        row("publish: a rejected push", 1, "push to main was rejected",
            args=dict(real_run, push=True), doubles={"publish_stamp": partial(publish, push_via=fail_push)})

        # THE TRIAL VERSIONS (R13-BETA-CHANNEL). Each row is trial_run over the same
        # fixture, whose next minor is 1.3.0; the pushes land in the local origin.
        def shown(spec: str) -> str:
            return git("show", spec)

        def trial_notes_for(n: int, text: str = "- work (#7).") -> None:
            put(notes, f"## v1.3.0-beta.{n}\n\n{text}\n\n# Notes\n")

        def trial(name, rule, words, doubles=None, change=lambda: None, **args):
            def first():
                trial_notes_for(1)
                change()
            row(f"trial: {name}", rule, words, change=first, doubles=doubles,
                args=dict(dict(trial=True, bump="minor"), **args))

        def push_here(spec, *a):
            git("push", "-q", "origin", spec)

        def tagged(*names: str) -> None:
            for name in names:
                git("tag", name)

        pushing = dict(dry_run=False, push=True)
        trial("null: the fixture dry-runs to exit 0", None, "")
        check("stamp rows: trial: a dry run makes no tag", git("tag", "--list").split() == ["v1.2.3"])
        trial("a pushed trial", None, "", doubles={"push_via": push_here, "content_held": lambda c: []}, **pushing)
        at = "v1.3.0-beta.1"
        changed = git("diff", "--no-renames", "--name-only", base, at).split()
        check("stamp rows: trial: the tag is a child of main carrying VERSION, manifest, card and notes alone",
              git("rev-parse", f"{at}^").strip() == base
              and sorted(changed) == sorted(str(p.relative_to(repo)) for p in (version, manifest, card, notes))
              and shown(f"{at}:VERSION") == "1.3.0-beta.1\n"
              and json.loads(shown(f"{at}:{manifest.relative_to(repo)}"))["version"] == "1.3.0-beta.1"
              and 'CARD_VERSION = "1.3.0-beta.1"' in shown(f"{at}:{card.relative_to(repo)}"))
        check("stamp rows: trial: origin gets the tag and its main does not move",
              git("ls-remote", "origin", "refs/heads/main", f"refs/tags/{at}").split()
              == [base, "refs/heads/main", git("rev-parse", at).strip(), f"refs/tags/{at}"])
        check("stamp rows: trial: the claim files in the trial and in the checkout are as they were",
              all(shown(f"{at}:{p.relative_to(repo)}") == p.read_text() == "# claims-for: 1.2.3\n" for p in claims))
        check("stamp rows: trial: HEAD, the index and every file but the hand-written notes are untouched",
              git("rev-parse", "HEAD").strip() == base and git("status", "--porcelain") == " M RELEASE_NOTES.md\n")
        body = notes_section(shown(f"{at}:RELEASE_NOTES.md"), at[1:]) or ""
        check("stamp rows: trial: the published notes say what is new and how to go back to the last regular version",
              body.startswith("- work (#7).") and "### Going back" in body and "`version: v1.2.3`" in body)
        check("stamp rows: trial: `git describe` from main still reads the last regular version",
              git("describe", "--tags", "--abbrev=0", "--match", "v*").strip() == "v1.2.3")

        def real_stamp_tree(change=None) -> tuple:
            row("trial: a real stamp beside it", None, "", args=real_run, change=change)
            return git("rev-parse", "HEAD^{tree}").strip(), git("describe", "--tags").strip()

        # The trials stand for a v1.3.0 and a v1.2.4, the version the real stamp takes.
        alone = real_stamp_tree()
        check("stamp rows: trial: a real stamp takes the same version and writes the same tree with and without trials",
              alone == real_stamp_tree(lambda: tagged("v1.3.0-beta.1", "v1.2.4-beta.1")) and alone[1] == "v1.2.4")

        ten = [f"v1.3.0-beta.{n}" for n in range(1, 11)]

        def after(count: int):
            """`count` trials cut before the merge of #7, whose notes are beta.<count + 1>'s."""
            def change():
                for name in ten[:count]:
                    git("tag", name, "v1.2.3")
                trial_notes_for(count + 1)
            return change

        trial("the tenth of a round", None, "", change=after(9))
        trial("the eleventh of a round", "trial", "one round gets 10", change=after(10))
        trial("a red gate, whatever --allow-red says", 2, "a green main only", allow_red=True,
              doubles={"tests_gate": lambda h: (False, "gate is red")})
        trial("HEAD off origin/main", 1, "is not origin/main",
              change=lambda: git("commit", "-q", "--allow-empty", "-m", "local"))
        trial("a major bump", 3, "--round-close", bump="major")
        trial("notes for another version", 4, "'## v1.3.0-beta.1' section", change=lambda: trial_notes_for(2))
        trial("notes omitting a merged PR", 4, "not mentioned in the v1.3.0-beta.1 notes: #7",
              change=lambda: trial_notes_for(1, "- nothing."))
        trial("nothing merged since the last trial", "trial", "nothing was merged since v1.3.0-beta.1",
              change=lambda: (tagged("v1.3.0-beta.1"), trial_notes_for(2)))
        trial("no regular version", "trial", "no regular version to go back to",
              doubles={"last_stamped_tag": lambda tags, at: None})
        trial("manifest behind VERSION", 6, "is not VERSION 1.2.3",
              change=lambda: (commit(manifest, '{"version": "0.0.1"}\n')(), trial_notes_for(1)))
        def origin_ahead():
            ahead = git("commit-tree", f"{base}^{{tree}}", "-p", base, "-m", "elsewhere").strip()
            git("push", "-q", "origin", f"{ahead}:main")
            git("update-ref", "refs/remotes/origin/main", base)
        trial("a main that moved since the last fetch", 1, "is not origin/main", change=origin_ahead)
        trial("a host path in the notes, read by the guard itself", "content", "host-path",
              doubles={"push_via": lambda *a: 1 / 0},
              change=lambda: trial_notes_for(1, "- work (#7), in " + "/".join(("", "Users", "exampleuser", "y"))),
              **pushing)
        trial("held content", "content", "a host or a credential",
              doubles={"content_held": lambda c: ["h"], "push_via": lambda *a: 1 / 0}, **pushing)
        trial("a rejected push", "trial", "none was made here: rejected",
              doubles={"content_held": lambda c: [], "push_via": fail_push}, **pushing)
        check("stamp rows: trial: a rejected push leaves no tag", git("tag", "--list").split() == ["v1.2.3"])
        trial("without --push nothing is pushed", None, "", dry_run=False,
              doubles={"content_held": lambda c: 1 / 0, "push_via": lambda *a: 1 / 0})
        check("stamp rows: trial: without --push the run says how to remove its local tag",
              "git tag -d v1.3.0-beta.1" in said[0].getvalue())
        keyed = []
        trial("a keyed push", None, "", push_key="k", known_hosts="h",
              doubles={"content_held": lambda c: [], "push_via": lambda *a: keyed.append(a)}, **pushing)
        check("stamp rows: trial: the push carries the key arguments and does not force",
              keyed == [(f"{git('rev-parse', 'v1.3.0-beta.1').strip()}:refs/tags/v1.3.0-beta.1", "k", "h")])
        trial("a heading with a trailing blank", 4, "'## v1.3.0-beta.1' section",
              change=lambda: put(notes, "## v1.3.0-beta.1 \n\n- work (#7).\n\n# Notes\n"))

        def lands(tag: str | None = None, main_at: str | None = None):
            """content_held's double: origin moves while the trial is between its checks and its push."""
            def held(commit_id):
                if tag:
                    git("push", "-q", "origin", f"{base}:refs/tags/{tag}")
                if main_at:
                    put(version, main_at + "\n")
                    git("commit", "-q", "-am", "stamp elsewhere")
                    git("push", "-q", "origin", "HEAD:main")
                    git("reset", "-q", "--hard", base)
                    git("update-ref", "refs/remotes/origin/main", base)
                    put(notes, "## v1.3.0-beta.1\n\n- work (#7).\n\n# Notes\n")
                return []
            return held

        for name, late in (("tag", lands(tag="v1.3.0")), ("VERSION on main", lands(main_at="1.4.0"))):
            trial(f"a regular {name} at or above its own lands before the push", "trial", "landed while",
                  doubles={"content_held": late, "push_via": lambda *a: 1 / 0}, **pushing)
        trial("a lower regular version landing does not stop it", None, "",
              doubles={"content_held": lands(tag="v1.2.4"), "push_via": lambda *a: None}, **pushing)
        routed = []
        row("trial: main hands --trial to trial_run, with no hold on main", None, "",
            argv=["--trial", "--bump", "minor", "--title", "t", "--push"],
            doubles={"trial_run": lambda a: routed.append(a.trial) or 0, "stamp_hold": lambda *a: 1 / 0})
        check("stamp rows: trial: that row reached trial_run", routed == [True])
        for extra in (["--allow-red", "--bump", "minor"], ["--round-close", "13"]):
            code = None
            with contextlib.redirect_stderr(io.StringIO()), _rebound({"trial_run": lambda a: 1 / 0}):
                try:
                    main(["--trial", "--title", "t", *extra])
                except SystemExit as exc:
                    code = exc.code
            check(f"stamp rows: trial: --trial beside {extra[0]} is a usage error", code == 2)
    check("stamp rows: the real checkout's HEAD, status and tags are unchanged", state() == before)


def self_test() -> int:
    with _refusals_recorded() as lines:
        return _self_test(lines)


def _self_test(lines: set) -> int:
    ok = True
    # The throwaway repositories below take the suite's shared helper: auto-
    # maintenance off, so no detached repack outlives the temporary directory
    # (R9-RCA-stamp-race). Imported here, so the release path never needs tests/.
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init

    def check(name: str, cond: bool) -> None:
        nonlocal ok
        ok &= cond
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    check("bump patch", bump("6.2.12", "patch") == "6.2.13")
    check("bump minor", bump("6.2.12", "minor") == "6.3.0")
    # Decision 0016: a major is a closed audit round, never a bump. A plain
    # `--bump major` refuses with a pointer to --round-close, which takes the
    # round and refuses a number the roster or VERSION contradicts.
    check("round close: 7.1.0 closing round 10 stamps 10.0.0",
          next_version("7.1.0", None, 10, 10) == ("10.0.0", None))
    check("round close: a round not above the current major refuses",
          next_version("7.1.0", None, 7, 7)[0] is None
          and next_version("10.0.0", None, 10, 10)[0] is None
          and next_version("9.3.1", None, 10, 10)[0] == "10.0.0")
    check("round close: a round the roster disagrees with refuses",
          next_version("7.1.0", None, 9, 10)[0] is None
          and "roster" in (next_version("7.1.0", None, 9, 10)[1] or ""))
    check("round close: a roster that cannot be read refuses, never defaults",
          next_version("7.1.0", None, 10, None)[0] is None)
    check("round close: combined with --bump refuses",
          next_version("7.1.0", "minor", 10, 10)[0] is None
          and next_version("7.1.0", "patch", 10, 10)[0] is None)
    try:
        _major = next_version("7.0.5", "major", None, None)
    except ValueError as _e:
        _major = ("raised", str(_e))
    check("bump major refuses, naming --round-close",
          _major[0] is None and "--round-close" in (_major[1] or ""))
    _bumped_major = False
    try:
        bump("7.0.5", "major")
        _bumped_major = True
    except ValueError:
        pass
    check("bump() itself has no major arm, so no caller can skip next_version", not _bumped_major)
    check("bump minor on 7.0.5 gives 7.1.0, patch 7.0.6, through next_version",
          next_version("7.0.5", "minor", None, None) == ("7.1.0", None)
          and next_version("7.0.5", "patch", None, None) == ("7.0.6", None))
    check("neither flag refuses", next_version("7.0.5", None, None, None)[0] is None)
    with tempfile.TemporaryDirectory() as _rd:
        _rdir = Path(_rd) / "dev" / "programme" / "rosters"
        _rdir.mkdir(parents=True)
        for _n in ("wave-r9-groups.json", "wave-r10-groups.json", "critical-path.json"):
            (_rdir / _n).write_text("{}")
        _r10 = roster_round_at(Path(_rd))
        (_rdir / "wave-r10-groups.json").unlink()
        _r9 = roster_round_at(Path(_rd))
        for _n in ("wave-r9-groups.json",):
            (_rdir / _n).unlink()
        _none = roster_round_at(Path(_rd))
    check("roster round: the newest roster's round, read through roster_lib, None when absent",
          (_r10, _r9, _none) == (10, 9, None))
    check("tag order", version_tuple("v6.2.12") > version_tuple("v6.2.9"))
    notes = "# Notes\n\n## v6.2.13\n\n### T\n\nB (#170) and (#171).\n\n## v6.2.12\n\nold\n"
    check("notes: first section found", notes_section(notes, "6.2.13") == "### T\n\nB (#170) and (#171).")
    check("notes: wrong version is None", notes_section(notes, "6.2.14") is None)
    check("merged prs", merged_prs(["A (#170)", "B (#171)", "stamp"]) == {"170", "171"})

    # Rule 4's enumeration. Both halves of the defect it replaces are pinned:
    # the merges it did not see, and the issue numbers it invented. A window
    # in the shape main produces today -- GitHub merge commits -- plus one
    # squash subject, one branch-style subject naming an issue, and the
    # stamper's own commit.
    check("subjects: a merge commit names its pull request",
          pr_from_subject("Merge pull request #1052 from tvofi/fix/d11-pins") == "1052")
    check("subjects: a squash subject names its pull request",
          pr_from_subject("fix: read the entity unit (#969)") == "969")
    check("subjects: an issue reference is not a merged pull request",
          pr_from_subject("fix(#960): cap the fallback") is None)
    check("subjects: a trailing issue list is not read as one number",
          pr_from_subject("W1-G15: judge may-drift keys (#254, W1-G15)") is None)
    check("subjects: the stamper's own commit carries none",
          pr_from_subject("v6.5.0: stamp the wave-4 close") is None)
    check("subjects: #16 is not read out of (#165)",
          pr_from_subject("something (#165)") == "165")
    mixed = ["Merge pull request #1052 from tvofi/fix/d11-pins",
             "fix: read the entity unit (#969)",
             "fix(#960): cap the fallback",
             "v6.4.4: stamp the round"]
    check("merged prs: both shapes, and nothing invented",
          merged_prs(mixed) == {"1052", "969"})
    try:
        _body_pr = pr_from_subject(
            "record: delivery rows for #1969 (autofix)",
            "Merge pull request #1970, head abc.\n")
        _fixes_pr = pr_from_subject(
            "fix(R9-DIAG-1F): freeze the learners", "Fixes #1935\n")
    except TypeError:
        _body_pr = _fixes_pr = None
    check("subjects: a title-subject merge is numbered from a body Merge pull request line",
          _body_pr == "1970")
    check("subjects: Fixes #N in the body is not a merged pull request",
          _fixes_pr is None)
    check("window: the format carries the body so a title-subject merge is readable",
          "%b" in WINDOW_FORMAT and "%x1e" in WINDOW_FORMAT)
    _titlew = [("50e1f11", 2, "record: delivery rows for #1969 (autofix)",
                "Merge pull request #1970, head abc.\n")]
    try:
        _r4_omit = rule4_problem(_titlew, "Shipped things.", "v6.7.16", "6.7.17")
        _r4_named = rule4_problem(_titlew, "Shipped #1970.", "v6.7.16", "6.7.17")
    except ValueError:
        _r4_omit, _r4_named = "unpack-rejects-body", "unpack-rejects-body"
    check("rule 4: a title-subject merge is demanded by number, not only by sha",
          "#1970" in (_r4_omit or ""))
    check("rule 4: notes naming that number pass",
          _r4_named is None)

    # The window is main's own first-parent line. Reading every commit of
    # every merged branch is what produced both halves of the defect, so the
    # flag is pinned here rather than left to the call site's spelling.
    check("window: the log is first-parent",
          "--first-parent" in window_log_args("v6.5.0"))
    check("window: the log spans last tag to head",
          "v6.5.0..HEAD" in window_log_args("v6.5.0"))
    check("window: the format carries sha, parents, subject and body",
          f"--format={WINDOW_FORMAT}" in window_log_args("v6.5.0")
          and WINDOW_FORMAT.count("%x1f") == 3
          and "%b" in WINDOW_FORMAT and "%x1e" in WINDOW_FORMAT)
    parsed = parse_window("abc1234\x1fdef5678 9012345\x1fMerge pull request #7 from x/y\x1f\x1e"
                          "bbb2222\x1faaa1111\x1ffix: a thing (#8)\x1f\x1e")
    check("window: a merge is recognised by its parent count",
          parsed == [("abc1234", 2, "Merge pull request #7 from x/y", ""),
                     ("bbb2222", 1, "fix: a thing (#8)", "")])
    check("window: a body carrying the separator keeps it",
          parse_window("abc1234\x1faaa1111\x1ffix: a\x1fb\x1fc\x1e")
          == [("abc1234", 1, "fix: a", "b\x1fc")])
    check("window: an empty log is an empty window", parse_window("") == [])
    try:
        parse_window("abc1234\x1fdef5678 9012345\x1fMerge pull request #7 from x/y\x1f\x1e"
                     "a-line-with-no-separators\x1e")
        check("window: an unreadable line refuses, it is not dropped", False)
    except Refuse as _pw:
        # Dropping it would return the list a clean run returns, minus a
        # commit -- the silent-zero shape this change exists to close.
        check("window: an unreadable line refuses, it is not dropped",
              "cannot read" in str(_pw) and "rule 4" in str(_pw))
    try:
        parse_window("every-line-unreadable\x1eand-this-one-too\x1e")
        check("window: an all-unreadable log refuses rather than reading empty", False)
    except Refuse:
        check("window: an all-unreadable log refuses rather than reading empty", True)

    # The blindness alarm. Its own null control is the healthy window: a rule
    # whose alarm never fires is the failure it exists to catch.
    healthy = [("aaa1111", 2, "Merge pull request #1052 from tvofi/a"),
               ("bbb2222", 2, "Merge pull request #1051 from tvofi/b")]
    blind_window = [("aaa1111", 2, "Landed the D11 pins"),
                    ("bbb2222", 2, "Landed the ledger fix")]
    check("blind: a healthy window raises no alarm",
          not enumeration_went_blind(healthy, merged_prs([s for _, _, s in healthy]),
                                     blind_merges(healthy)))
    check("blind: a healthy window names no unattributable merge",
          blind_merges(healthy) == [])
    check("blind: a merge with no number in its subject is named, not dropped",
          blind_merges(blind_window) == [("aaa1111", "Landed the D11 pins"),
                                         ("bbb2222", "Landed the ledger fix")])
    check("blind: a named merge is refused by name, not by the empty-set alarm",
          not enumeration_went_blind(blind_window, set(), blind_merges(blind_window)))
    squashed_away = [("aaa1111", 1, "landed the D11 pins"),
                     ("bbb2222", 1, "landed the ledger fix")]
    check("blind: a window that attributed nothing at all refuses",
          enumeration_went_blind(squashed_away,
                                 merged_prs([s for _, _, s in squashed_away]),
                                 blind_merges(squashed_away)))
    check("blind: an empty window is not blind, it is empty",
          not enumeration_went_blind([], set(), []))
    stamp_only = [("aaa1111", 1, "v6.5.0: stamp the wave-4 close")]
    check("blind: a window holding only the stamper's own commit is not blind",
          not enumeration_went_blind(stamp_only, set(), []))

    # Rule 4's verdict itself, on one window, both ways round. These are the
    # arms the defect had backwards: notes that omit a real merge passed, and
    # honest notes were refused until they mentioned issue numbers that never
    # merged.
    _w = [("aaa1111", 2, "Merge pull request #1052 from tvofi/fix/d11-pins"),
          ("bbb2222", 2, "Merge pull request #1051 from tvofi/record"),
          ("ccc3333", 1, "fix(#960): a branch commit that never merged alone")]
    check("rule 4: complete notes pass",
          rule4_problem(_w, "Shipped #1052 and #1051.", "v6.5.0", "6.5.1") is None)
    check("rule 4: notes omitting a merge are refused, naming it",
          "#1051" in (rule4_problem(_w, "Shipped #1052.", "v6.5.0", "6.5.1") or ""))
    check("rule 4: an issue number is never demanded of the notes",
          "#960" not in (rule4_problem(_w, "Shipped #1052 and #1051.", "v6.5.0", "6.5.1") or ""))
    _blindw = [("aaa1111", 2, "Landed the D11 pins")]
    check("rule 4: an unattributable merge refuses, naming its sha",
          "aaa1111" in (rule4_problem(_blindw, "Shipped things.", "v6.5.0", "6.5.1") or ""))
    check("rule 4: naming that sha in the notes clears it",
          rule4_problem(_blindw, "Shipped aaa1111, a merge with no pull request.",
                        "v6.5.0", "6.5.1") is None)
    check("rule 4: a window it could attribute nothing in refuses",
          "no merged pull request" in
          (rule4_problem([("aaa1111", 1, "landed the pins")], "anything", "v6.5.0", "6.5.1") or ""))
    check("rule 4: an empty window passes, as it did before",
          rule4_problem([], "anything", "v6.5.0", "6.5.1") is None)

    # D11-s1-02. A standalone enumerator, deliberately NOT wired into
    # `rule4_problem`'s refusal: `_w` above already relies on a single-parent
    # commit that names no PR (`ccc3333`, a pre-decision-0010 squash-era
    # relic) passing without being cited by sha, and folding this into rule 4
    # would re-demand exactly the citation "an issue number is never
    # demanded" refuses. It exists so the shape has a check at all -- a
    # capability gap, per the judge's weakened(medium) verdict, not an
    # incident this repository's history carries.
    direct_push_window = [("aaa1111", 2, "Merge pull request #1052 from tvofi/a"),
                          ("ddd4444", 1, "hotfix: bypassed review over the deploy key")]
    check("direct push: a single-parent commit beside a real merge is named",
          unattributed_direct_pushes(direct_push_window) == [
              ("ddd4444", "hotfix: bypassed review over the deploy key")])
    check("direct push: the merge beside it is not",
          ("aaa1111", "Merge pull request #1052 from tvofi/a")
          not in unattributed_direct_pushes(direct_push_window))
    check("direct push: the stamp's own commit is never named",
          unattributed_direct_pushes(stamp_only) == [])
    check("direct push: a squash commit citing its own PR is not named",
          unattributed_direct_pushes([("bbb2222", 1, "fix: a thing (#8)")]) == [])
    check("direct push: an empty window names nothing",
          unattributed_direct_pushes([]) == [])

    # Where the window comes from. Every pure piece above is correct while the
    # caller still hand-rolls its own `git log` without the flag -- which is
    # exactly the tree this replaced -- so rule 4's region is read.
    # rindex for the same reason the tag-push contract below uses it: the
    # literal occurs in this check's own source, earlier in the file.
    _r4_src = pathlib.Path(__file__).read_text()
    _r4 = _r4_src[_r4_src.rindex("# Rule 4: the notes section"):]
    _r4 = _r4[:_r4.index("# Rule 5:")]
    check("rule 4: the window comes from window_log_args", "window_log_args(" in _r4)
    check("rule 4: the call site builds no log of its own", '"git", "log"' not in _r4)
    check("rule 4: the verdict comes from rule4_problem", "rule4_problem(" in _r4)
    claims = (
        "# header\n#\n# claims-for: 6.2.12\n#\n# The old reason.\n#\n\n"
        "# may-drift: wood_coil -- machine-sensitive\n"
        "capacity_tariff_15min  # moved\n"
    )
    new, old, deleted = rewrite_claims(claims, "6.2.13", "the test")
    check("claims: old stamp read", old == "6.2.12")
    check("claims: one bare claim deleted", deleted == 1)
    check("claims: new stamp present", "# claims-for: 6.2.13" in new)
    check("claims: may-drift kept", "# may-drift: wood_coil" in new)
    check("claims: old reason gone", "old reason" not in new)
    check("claims: no bare lines", all(not l.strip() or l.startswith("#") for l in new.splitlines()))
    tight = "# claims-for: 6.2.12\n# reason\n# may-drift: wood_coil -- x\nfoo  # claim\n"
    new2, _, deleted2 = rewrite_claims(tight, "6.2.13", "t")
    check("claims: may-drift survives without a blank line", "# may-drift: wood_coil" in new2 and deleted2 == 1)
    # Suspended entries come back verbatim with the claims they were
    # suspended for (v7.0.1's refusal), in place: one note where the first
    # entry sat, right after the reason block, which it must still end; one
    # below the claims; one stale beside its live entry, dropped.
    _note = ("# (X suspends {0}'s may-drift entry for its claim below; restore it,\n"
             "#  verbatim, when the stamp empties the list) {0} -- {1}\n")
    suspended = (
        "# claims-for: 6.2.12\n#\n# X's reason, which the stamp drops.\n#\n"
        + _note.format("flat_prices", "ruling one") + "# its second line.\n#\n"
        + "flat_prices  # X's claim\nshoulder  # X's claim\n"
        + _note.format("shoulder", "ruling two") + "# its own second line.\n"
        + _note.format("wood_coil", "x") + "# may-drift: wood_coil -- x\n"
    )
    new3, _, deleted3 = rewrite_claims(suspended, "6.2.13", "t")
    _, restored3, stale3 = restore_suspended(suspended)
    check("claims: suspended entries restored, the stale note dropped",
          restored3 == ["flat_prices", "shoulder"] and stale3 == ["wood_coil"]
          and deleted3 == 2 and "suspends" not in new3)
    check("claims: a note after the reason block ends it and keeps its continuation",
          "# may-drift: flat_prices -- ruling one\n# its second line.\n" in new3
          and "which the stamp drops" not in new3)
    check("claims: an entry below the claims is restored in place",
          "# may-drift: shoulder -- ruling two\n# its own second line.\n" in new3
          and new3.count("# may-drift: wood_coil -- x") == 1)
    for _bad, _why in (
        ("# claims-for: 6.2.12\n# (X suspends shoulder's may-drift entry for its claim below; restore it,\n", "no tail"),
        ("# claims-for: 6.2.12\n" + _note.format("shoulder", "a") + _note.format("shoulder", "b"), "two notes"),
    ):
        try:
            restore_suspended(_bad)
            check(f"claims: a malformed suspension refuses ({_why})", False)
        except ValueError:
            check(f"claims: a malformed suspension refuses ({_why})", True)
    card = 'const CARD_VERSION = "5.4.20";\n'
    card_new, card_old = rewrite_card_version(card, "6.3.13")
    check("card: old version read", card_old == "5.4.20")
    check("card: new version written", 'const CARD_VERSION = "6.3.13";' in card_new)
    try:
        rewrite_card_version("no version here", "6.3.13")
        check("card: missing constant refuses", False)
    except ValueError:
        check("card: missing constant refuses", True)
    check("notes: #16 is not covered by #165", not re.search(r"#16(?!\d)", "fixed in #165"))
    check("tags: pre-release tags are ignored", not TAG_RE.match("v6.2.15-rc1") and bool(TAG_RE.match("v6.2.15")))

    # THE BUMP BASE AND THE LAST STAMP (R10-HOTFIX-STAMP-BASE). v7.1.2 was
    # tagged by hand at a tree whose VERSION reads 7.1.1: a bump from VERSION
    # alone proposed v7.1.2 again, which rule 3 refuses, and a window anchored
    # on the newest v* tag started at a commit no stamp made.
    check("bump base: a hand tag above VERSION is the base, so the next patch is 7.1.3",
          bump_base("7.1.1", ["v7.1.1", "v7.1.2"]) == "7.1.2"
          and next_version(bump_base("7.1.1", ["v7.1.1", "v7.1.2"]), "patch", None, None)
          == ("7.1.3", None))
    check("bump base: no tag above VERSION leaves VERSION the base",
          bump_base("7.1.1", ["v7.1.1"]) == "7.1.1" and bump_base("7.1.1", []) == "7.1.1")
    check("bump base: a non-release tag is ignored",
          bump_base("6.2.14", ["v6.2.14", "v6.2.15-rc1"]) == "6.2.14")
    _trees = {"v7.1.0": "7.1.0\n", "v7.1.1": "7.1.1\n", "v7.1.2": "7.1.1\n",
              "v7.1.3-rc1": "7.1.3-rc1\n"}
    check("last stamp: a tag whose tree VERSION is not its name is skipped",
          last_stamped_tag(["v7.1.0", "v7.1.1", "v7.1.2"], _trees.get) == "v7.1.1")
    check("last stamp: a newest tag its tree stamps is the last stamp",
          last_stamped_tag(["v7.1.0", "v7.1.1"], _trees.get) == "v7.1.1")
    check("last stamp: non-release and VERSION-less tags are skipped, none is None",
          last_stamped_tag(["v7.1.3-rc1", "v9.9.9"], _trees.get) is None)

    # THE RELEASE WORKFLOW'S TREE CHECK AND ITS READ-BACK, driven from the YAML
    # text itself: the step's own `run:` block is cut out of release.yml and
    # run under bash, never a copy of its logic.
    def _run_step(step: str, cwd, env: dict) -> int | None:
        """Exit of release.yml step `step` under `bash -e -c` (GitHub's step
        shell), or None when it is still running at RELEASE_STEP_TIMEOUT_S:
        a step that does not end is a FAIL, never a hung self-test. It runs in
        its own process group, killed whole at the bound, so no stub it started
        outlives it in the temporary directory."""
        proc = subprocess.Popen(["bash", "-e", "-c", release_step_script(step)], cwd=cwd, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
        try:
            return proc.wait(timeout=RELEASE_STEP_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            return None

    def _tree_check(tag: str, version: str, manifest: str, heading: str) -> int:
        with tempfile.TemporaryDirectory() as tree:
            t = pathlib.Path(tree)
            (t / "VERSION").write_text(version + "\n")
            (t / "custom_components" / "heatpump_optimizer").mkdir(parents=True)
            (t / "custom_components" / "heatpump_optimizer" / "manifest.json").write_text(
                json.dumps({"domain": "heatpump_optimizer", "version": manifest}))
            (t / "RELEASE_NOTES.md").write_text(f"# Notes\n\n{heading}\n\nShipped.\n")
            return _run_step(RELEASE_TREE_STEP, t, {**os.environ, "TAG": tag})
    check("release tree: a stamped tree releases (v7.1.1 at 7.1.1)",
          _tree_check("v7.1.1", "7.1.1", "7.1.1", "## v7.1.1") == 0)
    check("release tree: a tag over another VERSION refuses (v7.1.2 at 7.1.1)",
          _tree_check("v7.1.2", "7.1.1", "7.1.2", "## v7.1.2") == 1)
    check("release tree: a manifest that disagrees refuses",
          _tree_check("v7.1.2", "7.1.2", "7.1.1", "## v7.1.2") == 1)
    check("release tree: notes without the tag's own section refuse",
          _tree_check("v7.1.2", "7.1.2", "7.1.2", "## v7.1.20") == 1)

    def _publish_step(found_on: int, with_bundle: bool = True,
                      failing: int = 0) -> tuple[int, int, bool]:
        """(exit, asset reads, published) of the publish step against a stub
        gh whose release carries the asset (and its Sigstore bundle when
        with_bundle is true) from read `found_on` on (0: never). Its first
        `failing` reads exit 1, as a server error does."""
        with tempfile.TemporaryDirectory() as d:
            b = pathlib.Path(d)
            bundle_echo = ' echo "$ASSET.sigstore.json";' if with_bundle else ""
            (b / "gh").write_text(
                "#!/bin/bash\n"
                f'if [ "$2" = view ]; then n=$(( $(cat {d}/reads 2>/dev/null || echo 0) + 1 ));'
                f' echo $n > {d}/reads;'
                f' [ $n -le {failing} ] && exit 1;'
                f' [ {found_on} -gt 0 ] && [ $n -ge {found_on} ] && {{ echo "$ASSET";{bundle_echo} }}; exit 0; fi\n'
                f'if [ "$2" = edit ]; then touch {d}/published; fi\n')
            (b / "sleep").write_text("#!/bin/bash\nexit 0\n")
            for stub in ("gh", "sleep"):
                (b / stub).chmod(0o755)
            rc = _run_step(RELEASE_PUBLISH_STEP, d, {**os.environ, "PATH": f"{d}:{os.environ['PATH']}",
                                                    "TAG": "v7.1.3", "ASSET": "heatpump_optimizer.zip"})
            # A step killed at the bound can leave the stub mid-write: an empty count.
            _n = (b / "reads").read_text().strip() if (b / "reads").exists() else "0"
            reads = int(_n) if _n.isdigit() else -1
            return rc, reads, (b / "published").exists()
    check("release publish: an asset and bundle read back on the third read are published",
          _publish_step(3) == (0, 3, True))
    check("release publish: an asset and bundle on the first read are published at once",
          _publish_step(1) == (0, 1, True))
    check("release publish: a failed first read is read again, then published",
          _publish_step(1, failing=1) == (0, 2, True))
    _no_bundle = _publish_step(1, with_bundle=False)
    check(f"release publish: an asset without its bundle fails after {RELEASE_READBACK_ATTEMPTS} "
          "reads, unpublished",
          _no_bundle == (1, RELEASE_READBACK_ATTEMPTS, False))
    _never = _publish_step(0)
    check(f"release publish: an asset never read back fails after {RELEASE_READBACK_ATTEMPTS} "
          "reads, unpublished",
          _never == (1, RELEASE_READBACK_ATTEMPTS, False))

    # THE TRIAL VERSIONS: the number, the window and the workflow's own steps.
    _v = [f"v12.1.0-beta.{n}" for n in range(1, 11)]
    check("trial: the first is beta.1, whatever older rounds and other names hold",
          next_trial("12.1.0", ["v12.0.0", "v11.1.0-beta.4", "v12.1.0-rc1", "v12.1.0-beta.0"]) == ("12.1.0-beta.1", None))
    check("trial: N counts by number, so after beta.9 comes beta.10",
          next_trial("12.1.0", _v[:9]) == ("12.1.0-beta.10", None))
    check("trial: the bound is a round's, over all its versions, and one tag read twice counts once",
          next_trial("12.2.0", _v)[0] is None and next_trial("13.1.0", _v) == ("13.1.0-beta.1", None)
          and next_trial("12.1.0", _v[:9] * 2)[0] == "12.1.0-beta.10")
    check("trial: one below an earlier unshipped trial refuses, one above it starts at beta.1",
          next_trial("12.0.1", _v[:1])[0] is None and next_trial("12.2.0", _v[:1]) == ("12.2.0-beta.1", None))
    check("trial: the window starts at the newest trial above the last stamp, else at the stamp",
          trial_window_start("v12.0.0", ["v12.0.0", *_v]) == "v12.1.0-beta.10"
          and trial_window_start("v12.1.0", ["v12.1.0", *_v]) == "v12.1.0"
          and trial_window_start("v12.0.0", ["v12.0.0"]) == "v12.0.0")
    check("trial: the way back closes the trial's own section and leaves the older ones alone",
          (_tn := trial_notes("## v1.1.0-beta.1\n\nNew.\n\n## v1.0.0\n\nold\n", "1.1.0-beta.1", "v1.0.0"))
          .startswith("## v1.1.0-beta.1\n\nNew.\n\n### Going back\n")
          and _tn.endswith("restore the backup.\n\n## v1.0.0\n\nold\n"))

    def _tag_step(tag: str) -> bool:
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "env"
            rc = _run_step(RELEASE_TAG_STEP, d, {**os.environ, "DISPATCH_TAG": tag, "GITHUB_REF_NAME": "",
                                                 "EVENT_NAME": "workflow_dispatch", "GITHUB_ENV": str(out)})
            return rc == 0 and out.read_text() == f"TAG={tag}\n"
    check("release tag: a version and a trial version are released",
          all(map(_tag_step, ("v12.1.0", "v12.1.0-beta.1", "v12.1.0-beta.10"))))
    check("release tag: any other name is refused",
          not any(map(_tag_step, ("v12.1.0-beta", "v12.1.0-beta.0", "v12.1.0-beta.01", "v12.1.0-rc.1", "12.1.0",
                                  "v12.1.0-beta.1; id", "v12.1.0-beta.1\nX=1", "v12.1.0-Beta.1", ""))))

    def _create_args(tag: str) -> list[str]:
        """What the create step asks of `gh`, one argument a line."""
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "gh").write_text(f'#!/bin/bash\nprintf "%s\\n" "$@" > {d}/args\n')
            (pathlib.Path(d) / "gh").chmod(0o755)
            _run_step(RELEASE_CREATE_STEP, d, {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "TAG": tag,
                                               "RUNNER_TEMP": d, "ASSET": "a.zip", "GITHUB_SHA": "c" * 40})
            return (pathlib.Path(d) / "args").read_text().replace(d, "TMP").splitlines()
    _plain, _trial = _create_args("v12.1.0"), _create_args("v12.1.0-beta.1")
    check("release create: a trial version is a pre-release draft",
          "--prerelease" in _trial and "--draft" in _trial)
    check("release create: a regular version's command is the same less that one flag",
          "--prerelease" not in _plain
          and [a.replace("-beta.1", "") for a in _trial if a != "--prerelease"] == _plain)

    def _main_step() -> dict:
        """Exit of the on-main step for a commit on main, one off it, and trial
        commits: as `commit_with` makes them, and changed in each way it refuses."""
        with tempfile.TemporaryDirectory() as d:
            repo, origin = pathlib.Path(d) / "repo", pathlib.Path(d) / "origin.git"
            throwaway_git_init(origin, "-q", "--bare", "-b", "main")
            env = throwaway_git_init(repo, "-q", "-b", "main")
            def g(*a: str) -> str:
                return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=repo, env=env,
                                      text=True, capture_output=True, check=True).stdout.strip()
            names = [str(p.relative_to(ROOT)) for p in (VERSION_FILE, MANIFEST, CARD_JS, NOTES)]
            def write(files: dict) -> None:
                for name, text in files.items():
                    (repo / name).parent.mkdir(parents=True, exist_ok=True)
                    (repo / name).write_text(text)
                g("add", "-A")
                g("commit", "-q", "-m", "c")
            write({n: "keep\nversion 1\n" for n in names} | {"code.py": "x\n"})
            g("remote", "add", "origin", str(origin))
            g("push", "-q", "origin", "main")
            out, base = {}, g("rev-parse", "HEAD")
            def step(name: str, tag: str) -> None:
                out[name] = _run_step(RELEASE_MAIN_STEP, repo,
                                      {**env, "TAG": tag, "GITHUB_SHA": g("rev-parse", "HEAD")})
                g("reset", "-q", "--hard", base)
            trial = {n: "keep\nversion 2\n" for n in names}
            step("regular on main", "v1.1.0")
            step("trial tag on main itself", "v1.1.0-beta.1")
            write(trial)
            step("trial", "v1.1.0-beta.1")
            write(trial)
            step("regular off main", "v1.1.0")
            write(trial | {"code.py": "y\n"})
            step("trial with other code", "v1.1.0-beta.1")
            write(trial | {names[2]: "changed\nversion 2\n"})
            step("trial with a second card line", "v1.1.0-beta.1")
            write({names[3]: "more\n"})
            write({n: trial[n] for n in names[:3]})
            step("trial on an unmerged commit", "v1.1.0-beta.1")
            return out
    _on = _main_step()
    check("release main: a commit on main and a trial commit beside it release",
          _on.pop("regular on main") == 0 and _on.pop("trial") == 0)
    check(f"release main: every other commit refuses {_on}", len(_on) == 5 and all(_on.values()))

    # Rule 2's evidence, on both paths. gh is not installed everywhere a
    # release is taken from, and rule 2 used to call it before --allow-red
    # was read -- a missing binary raised FileNotFoundError instead of
    # refusing. These cover the pure pieces of the fallback: the URL, the
    # reduction of a runs payload to a verdict, and which path is taken.
    check("rule 2: the rest query", runs_url("abc123") ==
          "https://api.github.com/repos/tvofi/heatpump_optimizer/actions/runs?head_sha=abc123&event=push")
    check("rule 2: a token becomes a bearer header", rest_headers("t123")["Authorization"] == "Bearer t123")
    check("rule 2: no token, no header (the repository is public)", "Authorization" not in rest_headers(None))
    payload = {"total_count": 3, "workflow_runs": [
        {"id": 11, "name": "Tests", "path": ".github/workflows/tests.yml",
         "status": "completed", "conclusion": "success"},
        {"id": 12, "name": "Card", "path": ".github/workflows/card.yml",
         "status": "completed", "conclusion": "failure"},
        {"id": 13, "name": "Tests", "path": ".github/workflows/tests.yml",
         "status": "in_progress", "conclusion": None},
    ]}
    reduced = runs_from_payload(payload)
    check("rule 2: the payload reduces to gh's shape", reduced == [
        {"status": "completed", "conclusion": "success", "databaseId": 11},
        {"status": "in_progress", "conclusion": None, "databaseId": 13}])
    check("rule 2: another workflow's run is not the gate", all(r["databaseId"] != 12 for r in reduced))
    check("rule 2: a completed success is green", gate_verdict(reduced)[0])
    red = runs_from_payload({"workflow_runs": [
        {"id": 21, "name": "Tests", "status": "completed", "conclusion": "failure"}]})
    red_green, red_why = gate_verdict(red)
    check("rule 2: a red run refuses, naming the conclusion", not red_green and "failure" in red_why)
    queued = runs_from_payload({"workflow_runs": [
        {"id": 31, "name": "Tests", "status": "queued", "conclusion": None}]})
    check("rule 2: a run still going is counted, not awaited", gate_verdict(queued) ==
          (False, "no completed Tests run for HEAD yet; 1 run(s) still in progress"))
    check("rule 2: no run at all", gate_verdict([]) == (False, "no completed Tests run for HEAD yet"))
    check("rule 2: the reduced shape is the one verdict",
          gate_verdict([{"status": "completed", "conclusion": "failure", "databaseId": 21}]) == gate_verdict(red))
    check("rule 2: the five newest Tests runs", len(runs_from_payload(
        {"workflow_runs": [{"id": i, "name": "Tests", "status": "completed", "conclusion": "success"}
                           for i in range(9)]})) == 5)
    check("rule 2: gh is used when it is installed", gate_source(lambda name: "/usr/bin/gh") == "gh")
    check("rule 2: rest is used when gh is absent", gate_source(lambda name: None) == "rest")

    def _no_gh(head: str) -> list[dict]:
        raise FileNotFoundError(2, "No such file or directory: 'gh'")

    unreadable = tests_gate("deadbee", which=lambda name: None, fetchers={"rest": _no_gh})
    check("rule 2: a source that cannot answer refuses, it does not raise",
          not unreadable[0] and "could not read the gate" in unreadable[1])

    # Part B of R11-CARRY-TOOLCHAIN (design a37706d599 section 2 "Status"): HEAD's ci.yml push
    # run is judged by its PRODUCT verdict, gate.py's `status` over the run's latest jobs, never by
    # the run's conclusion nor by the `gate` job, which MACHINERY also reddens; a HEAD with no
    # ci.yml push run is the fallback's, read off Tests as before.
    def world(runs: list[dict], jobs: dict) -> dict:
        def get(path: str) -> dict:
            if path == runs_path("cafe"):
                return {"workflow_runs": runs}
            rid = int(path.split("/actions/runs/")[1].split("/")[0])
            return {"jobs": jobs[rid]}  # a run the world does not hold is a read failure, never an empty listing
        return {"gh": get, "rest": get}

    ci_run = {"id": 41, "name": "CI", "path": ".github/workflows/ci.yml", "status": "completed",
              "conclusion": "failure"}
    tests_ok = {"id": 40, "name": "Tests", "path": ".github/workflows/tests.yml", "status": "completed",
                "conclusion": "success"}
    ci = ci_gate()

    def job(concl, name="gate", status="completed"):
        return {"name": name, "status": status, "conclusion": concl}

    def listing(**over):  # every job a push run owes, green, then `over` (name -> conclusion, a job, or None: absent)
        js = {n: job("success", n) for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS, "gate")}
        js.update({n: None if v is None else v if isinstance(v, dict) else job(v, n) for n, v in over.items()})
        return [j for j in js.values() if j is not None]
    mach_red = listing(**{"tests / closures": "failure", "gate": "failure"})
    g_mach = tests_gate("cafe", fetchers=world([ci_run], {41: mach_red}))
    check("part B: a push run red only in machinery (tests / closures, so gate red) stamps: PRODUCT green",
          g_mach[0])
    g_ok = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / nightly-ha": "failure"})}))
    check("part B null: a green product with a red job no class requires is green, whatever the run concluded",
          g_ok[0])
    g_red = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / coverage-ratchet": "failure"})}))
    check("part B: a red product job (a red coverage-ratchet) refuses, naming PRODUCT red",
          not g_red[0] and "product red" in g_red[1])
    check("part B: a product that is not green is never green: failed, skipped, absent, cancelled",
          not any(tests_gate("cafe", fetchers=world([ci_run], {41: js}))[0]
                  for js in (listing(**{"tests / typing": "failure"}), listing(**{"tests / typing": "skipped"}),
                             listing(**{"tests / typing": None}), listing(**{"tests / typing": "cancelled"}))))
    check("part B: a product job still running in a running run is pending, not green, not settled",
          tests_gate("cafe", fetchers=world([dict(ci_run, status="in_progress")],
                                            {41: listing(**{"tests / typing": job(None, "tests / typing", "in_progress")})}))
          == (False, "no completed ci.yml push run's PRODUCT for HEAD yet; 1 run(s) still in progress"))
    check("part B: a completed run whose product is unread is concluded, not green",
          tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / typing": None})}))
          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
    check("part B: once HEAD has a ci.yml push run, a green Tests run there does not stand in for a red product",
          tests_gate("cafe", fetchers=world([ci_run, tests_ok], {41: listing(**{"tests / typing": "failure"})}))
          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product red']"))
    check("part B null: an empty listing (no product job read) is not green",
          tests_gate("cafe", fetchers=world([ci_run], {41: []}))
          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
    fb = tests_gate("cafe", fetchers=world([tests_ok], {}))
    check("fallback: a pre-umbrella HEAD (no ci.yml push run) is read off its Tests push run",
          fb[0] and "Tests run" in fb[1])
    check("fallback null: a pre-umbrella HEAD whose Tests run is red refuses",
          not tests_gate("cafe", fetchers=world([dict(tests_ok, conclusion="failure")], {}))[0])
    # the check flag: the pair per run at a sha, read-only, exit 0 on every read
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = gate_check("cafe", fetchers=world([ci_run], {41: mach_red}))
    check("part B check flag: prints PRODUCT and MACHINERY per run and exits 0",
          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = gate_check("cafe", which=lambda name: None, fetchers={"rest": _no_gh})
    check("part B check flag: an unreadable source prints its reason and still exits 0, writing nothing",
          rc == 0 and out.getvalue().startswith("stamp: gate-check cafe unread (could not read the gate"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = gate_check_ref("main", run=lambda *a: "cafe\n" if a == ("git", "rev-parse", "main") else "",
                            fetchers=world([ci_run], {41: mach_red}))
    check("part B check flag: the ref is resolved by git rev-parse, then read",
          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = gate_check("cafe", fetchers=world([tests_ok], {}))
    seen: list = []
    rc_main = main(["--gate-check", "abc123"], check=lambda ref: seen.append(ref) or 0)
    rc_bare = main(["--gate-check"], check=lambda ref: seen.append(ref) or 0)
    check("part B check flag: main takes --gate-check before the --bump/--title requirement, the ref as given, HEAD bare",
          rc_main == 0 and rc_bare == 0 and seen == ["abc123", "HEAD"])
    check("part B check flag null: a pre-umbrella HEAD has no pair",
          rc == 0 and out.getvalue() == "stamp: gate-check cafe no ci.yml push run (pre-umbrella: rule 2 reads Tests)\n")

    # R10-FLY-GH-READ-RETRY carry 6: rule 2's two sources read under gh_read's
    # rule. Each source is driven through its own production function with a
    # stub transport; the stubs count calls and the sleeps are recorded.
    import urllib.error

    def rest(queue):
        calls, sleeps = [], []

        def opener(request, timeout=None):
            calls.append(request.full_url)
            item = queue.pop(0) if queue else b'{"ok": 1}'
            if isinstance(item, BaseException):
                raise item
            return io.BytesIO(item)  # urlopen's answer is a context manager too
        try:
            got = get_rest("repos/o/r/x", opener=opener, sleep=sleeps.append)
        except Exception as exc:  # noqa: BLE001 -- the refusal is the observation
            got = exc
        return got, len(calls), sleeps

    def http(code, msg):
        e = urllib.error.HTTPError(f"{GITHUB_API}/repos/o/r/x", code, msg, {}, None)
        e.read = lambda: msg.encode()
        return e
    got, n, sleeps = rest([urllib.error.URLError("timed out")])
    check("carry 6: get_rest, one transport failure then an answer: answered after exactly 2 reads",
          got == {"ok": 1} and n == 2 and sleeps == [5])
    got, n, sleeps = rest([http(502, "Bad Gateway"), http(500, "Server Error")])
    check("carry 6: get_rest, a 502 then a 500 then an answer: answered after 3 reads, 5/15 s",
          got == {"ok": 1} and n == 3 and sleeps == [5, 15])
    got, n, sleeps = rest([http(404, "Not Found")])
    check("carry 6: get_rest, a 404 refuses after exactly 1 read, unchanged and unslept",
          isinstance(got, urllib.error.HTTPError) and got.code == 404 and n == 1 and sleeps == [])
    got, n, sleeps = rest([b"<html>Unicorn</html>"])
    check("carry 6: get_rest, a body that does not parse refuses after exactly 1 read",
          isinstance(got, ValueError) and n == 1 and sleeps == [])
    queue = [urllib.error.URLError("timed out"), ConnectionResetError(104, "reset"),
             http(503, "Service Unavailable"), http(502, "Bad Gateway"), urllib.error.URLError("one too many")]
    got, n, sleeps = rest(queue)
    check("carry 6: get_rest, five transient failures, one past the budget: refused after exactly 4 reads",
          isinstance(got, RuntimeError) and n == 4 and sleeps == [5, 15, 45])
    check("carry 6: and the refusal names the last failure read and the attempt count",
          "Bad Gateway" in str(got) and "(after 4 attempts)" in str(got))
    def bad_gateway(request, timeout=None):
        raise http(502, "Bad Gateway")
    unreadable = tests_gate("cafe", which=lambda name: None, fetchers={
        "rest": lambda path: get_rest(path, opener=bad_gateway, sleep=lambda s: None)})
    check("carry 6: tests_gate over a spent get_rest names the last failure and the count in its verdict",
          not unreadable[0] and "Bad Gateway" in unreadable[1] and "(after 4 attempts)" in unreadable[1])

    def gh(queue):
        calls, sleeps = [], []

        def run(argv, **kw):
            calls.append(argv)
            if not (kw.get("text") is True and kw.get("capture_output") is True and kw.get("cwd") == ROOT):
                raise AssertionError(f"get_gh must read text, captured, at the root: {kw}")
            rc, err = queue.pop(0) if queue else (0, "")
            return subprocess.CompletedProcess(argv, rc, '{"ok": 1}' if rc == 0 else "", err)
        try:
            got = get_gh("repos/o/r/x", run=run, sleep=sleeps.append)
        except Exception as exc:  # noqa: BLE001 -- the refusal is the observation
            got = exc
        return got, calls, sleeps
    EOF = 'Get "https://api.github.com/repos/o/r/x": EOF\n'
    got, calls, sleeps = gh([(1, EOF)])
    check("carry 6: get_gh, one transport failure then an answer: answered after exactly 2 reads",
          got == {"ok": 1} and len(calls) == 2 and sleeps == [5] and calls[0] == ["gh", "api", "repos/o/r/x"])
    got, calls, sleeps = gh([(1, "gh: Not Found (HTTP 404)\n")])
    check("carry 6: get_gh, a 404 refuses after exactly 1 read, keeping gh's line",
          isinstance(got, subprocess.CalledProcessError) and len(calls) == 1 and sleeps == []
          and got.stderr == "gh: Not Found (HTTP 404)")
    got, calls, sleeps = gh([(1, "gh: HTTP 502\n")] * 5)
    check("carry 6: get_gh, five 502s, one past the budget: refused after exactly 4 reads",
          isinstance(got, subprocess.CalledProcessError) and len(calls) == 4 and sleeps == [5, 15, 45])
    check("carry 6: and tests_gate's last-line detail names the last error and the count",
          got.stderr.splitlines()[-1] == "gh: HTTP 502 (after 4 attempts)")
    fresh = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                            "import stamp; print(stamp.read_rule().READ_TRIES)", str(ROOT / "tools" / "release")],
                           capture_output=True, text=True)
    check("carry 6: a fresh interpreter finds gh_read through read_rule alone",
          fresh.returncode == 0 and fresh.stdout.strip() == "4")

    # The tag-push fallback is a control-flow contract, so it is pinned by
    # reading this file: a failed tag push must not raise past the caller,
    # must not roll the commit back, and must leave an exit code the caller
    # can tell apart from success.
    # rindex, not index: the literal searched for also occurs in this very
    # check, so a forward search matches the check's own source and pins
    # nothing -- the exact failure tests/README.md describes as a test
    # asserting against its own copy. The last occurrence is the real one.
    src = pathlib.Path(__file__).read_text()
    tail = src[src.rindex('push_via(f"v{nxt}"'):]
    guarded = tail[:tail.index("RESULT stamped=")]
    check("tag push: the failure is caught, not raised",
          "except subprocess.CalledProcessError" in guarded)
    check("tag push: a failed tag push does not roll the commit back",
          "reset" not in guarded)
    check("tag push: the caller can tell it apart from success", "return 3" in tail)
    check("tag push: the recovery names the Release workflow",
          "Dispatch the Release" in tail and "creates the tag" in tail)
    # The deploy-key push (#954, decision 0009 step 5). Once main-protect's
    # admin bypass is narrowed to pull requests, a stamp's direct push to main
    # lands only over the deploy key (beside hpo-ledger's row push; 0011), so
    # these pin the three things that failure
    # would be silent about: the key reaches ssh through the subprocess
    # environment and nowhere else, the push targets the SSH URL rather than
    # origin, and a refused key push is never retried as origin.
    calls: list[tuple[tuple, dict]] = []

    def _record(*a, **kw):
        calls.append((a, kw))
        return ""

    push_via("HEAD:main", runner=_record)
    check("push: --push alone is today's command, unchanged",
          calls == [(("git", "push", "origin", "HEAD:main"), {})])
    calls.clear()
    push_via("HEAD:main", "/k/stamp.key", "/k/hosts", runner=_record, environ={"PATH": "/bin"})
    (_argv, _kw), = calls
    check("push: over the key, the target is the SSH URL",
          _argv == ("git", "push", "git@github.com:tvofi/heatpump_optimizer.git", "HEAD:main"))
    check("push: over the key, origin is never named", "origin" not in _argv)
    check("push: over the key, no config is written or overridden",
          not any(a in ("-c", "config", "remote") for a in _argv))
    _env = _kw.get("env") or {}
    check("push: the ssh command reaches the subprocess environment",
          _env.get("GIT_SSH_COMMAND") == key_ssh_command("/k/stamp.key", "/k/hosts"))
    check("push: the caller's environment is kept beside it", _env.get("PATH") == "/bin")
    _ssh = key_ssh_command("/k/stamp.key", "/k/hosts")
    check("push: the ssh command pins the key, the host file and strict checking",
          all(part in _ssh for part in ("-i /k/stamp.key", "IdentitiesOnly=yes",
                                         "UserKnownHostsFile=/k/hosts",
                                         "StrictHostKeyChecking=yes")))
    # ssh keeps the FIRST value of an option, in any of its spellings (`-oKey=v`,
    # `-o 'Key v'`), so no parse of the options pins them: the whole string is.
    check("push: the ssh command is exactly the measured one, options in order",
          _ssh == "ssh -i /k/stamp.key -o IdentitiesOnly=yes -o UserKnownHostsFile=/k/hosts "
                  "-o StrictHostKeyChecking=yes -o ConnectTimeout=30")
    check("push: a path with a space is quoted, not split",
          "-i '/k/my key'" in key_ssh_command("/k/my key", "/k/hosts"))
    calls.clear()

    def _refused(*a, **kw):
        calls.append((a, kw))
        raise subprocess.CalledProcessError(1, a, "", "remote: Cannot update this protected ref")

    try:
        push_via("HEAD:main", "/k/stamp.key", "/k/hosts", runner=_refused, environ={})
        check("push: a refused key push raises", False)
    except subprocess.CalledProcessError:
        check("push: a refused key push raises", True)
    check("push: a refused key push is never retried as origin",
          len(calls) == 1 and all("origin" not in a for a, _ in calls))
    calls.clear()
    check("push: after a key push, origin is fetched so origin/main shows the stamp",
          refresh_origin(runner=_record) is None
          and calls == [(("git", "fetch", "origin", "--quiet"), {})])
    check("push: a failed refresh is reported, not raised",
          "could not refresh" in (refresh_origin(runner=_refused) or ""))

    with tempfile.TemporaryDirectory() as _d:
        _key, _hosts = Path(_d) / "stamp.key", Path(_d) / "hosts"
        _key.write_text("k")
        _hosts.write_text("h")
        _key.chmod(0o600)
        _hosts.chmod(0o644)
        check("key: a 600 key and a pinned host file pass",
              push_key_problem(str(_key), str(_hosts)) is None)
        check("key: a missing key refuses, naming it",
              "does not exist" in (push_key_problem(str(Path(_d) / "nope"), str(_hosts)) or ""))
        check("key: a missing known_hosts refuses, naming it",
              "known_hosts" in (push_key_problem(str(_key), str(Path(_d) / "nope")) or ""))
        _key.chmod(0o644)
        check("key: a key readable by others refuses, naming the mode",
              "644" in (push_key_problem(str(_key), str(_hosts)) or ""))
        _key.chmod(0o400)
        check("key: a key that is not exactly 600 refuses",
              "400" in (push_key_problem(str(_key), str(_hosts)) or ""))
        _key.chmod(0o600)
        _hosts.chmod(0o666)
        check("key: a host file others can rewrite refuses",
              "666" in (push_key_problem(str(_key), str(_hosts)) or ""))
        _hosts.chmod(0o644)
        check("key: an empty key path refuses",
              "non-empty" in (push_key_problem("", str(_hosts)) or ""))
        for _bad in ("sp ace", "quo'te", 'dq"te', "tab\tbed", "pct%h"):
            _odd = Path(_d) / _bad
            _odd.write_text("h")
            _odd.chmod(0o600)
            check(f"key: a known_hosts path with {_bad!r} refuses before push time",
                  "whitespace, a quote or %" in (push_key_problem(str(_key), str(_odd)) or ""))
            check(f"key: a key path with {_bad!r} refuses before push time",
                  "whitespace, a quote or %" in (push_key_problem(str(_odd), str(_hosts)) or ""))

    # Where main() pushes from. Every pure piece above is correct while the
    # call site still builds its own `git push origin` -- so the region is read.
    _push_src = pathlib.Path(__file__).read_text()
    _pr = _push_src[_push_src.rindex("    if args.push:"):]
    _pr = _pr[:_pr.index("RESULT stamped=v{nxt} tag_pushed={")]
    check("push: main pushes the branch and the tag only through push_via",
          _pr.count("push_via(") == 2 and '"git", "push"' not in _pr)
    check("push: both pushes carry the key arguments",
          _pr.count("args.push_key, args.known_hosts") == 2)
    # rindex: main() is the last function, and these literals also occur in
    # this check's own source above it.
    _pre = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
    _pre = _pre[:_pre.index("    # Rule 1: a fetched, clean checkout")]
    check("push: the key is checked before rule 1, and a problem refuses",
          "problem = push_key_problem(args.push_key, args.known_hosts)" in _pre
          and "if problem:" in _pre and 'raise Refuse("push-key"' in _pre)
    check("title: a title naming a host path is refused (#2310)",
          (title_refusal("x " + "/".join(("", "Users", "exampleuser", "y"))) or "").startswith("host-path"))
    check("title: an ordinary title passes (the null control)", title_refusal("ordinary title") is None)
    check("title: main refuses through title_refusal before rule 1",
          "    why = title_refusal(args.title)\n    if why:\n        raise Refuse(\"title\"" in _pre)
    check("push: an empty --push-key is checked, not skipped as falsy",
          "    if args.push_key is not None:\n        problem = push_key_problem" in _pre)
    check("push: main refreshes origin after a key push",
          "        if args.push_key is not None:\n            warning = refresh_origin()" in _pr)
    # Before the tag push: that push may fail and `return 3`, and origin/main
    # must show the stamp commit either way.
    check("push: the refresh runs before the tag push",
          -1 < _pr.find("warning = refresh_origin()") < _pr.find('push_via(f"v{nxt}"'))

    # The claims self-check (after v6.6.0). main's push run refused that
    # stamp's commit with `env_drift.py --claims-only HEAD^1`; the stamp now
    # runs the same check on its own commit before anything is pushed.
    check("claims self-check: the command is main's push-run check against HEAD^1",
          claims_selfcheck_argv("py") == ["py", "tests/env_drift.py", "--claims-only", "HEAD^1"])

    class _Proc:
        def __init__(self, rc: int, out: str) -> None:
            self.returncode, self.stdout, self.stderr = rc, out, ""

    check("claims self-check: exit 0 passes",
          claims_selfcheck(lambda argv: _Proc(0, "claims hygiene: HEAD^1 ok\n"))
          == (True, "claims hygiene: HEAD^1 ok"))
    check("claims self-check: exit 1 refuses, carrying the refusal",
          claims_selfcheck(lambda argv: _Proc(1, "RECORD PR CLAIMS: no\n")) == (False, "RECORD PR CLAIMS: no"))
    check("claims self-check: a crash is not a pass",
          not claims_selfcheck(lambda argv: _Proc(2, ""))[0])

    def _unstartable(argv):
        raise FileNotFoundError(2, "No such file")

    check("claims self-check: a check that cannot start refuses",
          not claims_selfcheck(_unstartable)[0])

    # The disposition gate, rule "rows" (#1301/D11-02). The stamp is the one
    # writer whose push MOVES the window `record` reads -- `<last v* tag>`
    # ..origin/main, over the deploy-key bypass -- so it re-applies record's
    # own predicate before it writes anything. The instrument is the ledger
    # this repository already builds, read under `--require-rows` (PENDING
    # refuses), which answers from git and needs no token.
    check("rows gate: the command is the token-free disposition instrument, over this window",
          disposition_gate_argv("v6.6.1", "py")
          == ["py", "tests/delivery_status.py", "--require-rows", "--since", "v6.6.1"])
    check("rows gate: with no tag yet it asks over the whole of origin/main",
          disposition_gate_argv(None, "py")
          == ["py", "tests/delivery_status.py", "--require-rows"])
    check("rows gate: the stamp's head is passed to the instrument, one window with rule 4",
          disposition_gate_argv("v6.6.1", "py", head="abc123")
          == ["py", "tests/delivery_status.py", "--require-rows", "--since", "v6.6.1",
              "--head", "abc123"])
    _seen_argv: list = []
    _gate_ret = disposition_gate("v6.6.1", lambda argv: (_seen_argv.append(argv), _Proc(0, "ok"))[1],
                                 head="abc123")
    check("rows gate: disposition_gate forwards its head to the command",
          _seen_argv and _seen_argv[0][-2:] == ["--head", "abc123"] and _gate_ret == (True, "ok"))
    check("rows gate: main's rule 5 passes the stamp head",
          "disposition_gate(last_tag, head=head)" in __import__("inspect").getsource(stamp_run))
    check("record beat: the dispatch payload carries lanes=beat on main",
          RECORD_BEAT_PAYLOAD == {"ref": "main", "inputs": {"lanes": "beat"}})
    _beat_sent: list = []

    class _BeatResp:
        status = 204
        def __enter__(self): return self
        def __exit__(self, *a): return False
    _real_urlopen = urllib.request.urlopen
    urllib.request.urlopen = lambda req, timeout=None: (_beat_sent.append(req.data), _BeatResp())[1]
    try:
        _beat_ret = dispatch_record_beat(token=lambda: "t")
    finally:
        urllib.request.urlopen = _real_urlopen
    check("record beat: dispatch_record_beat posts lanes=beat",
          _beat_sent and json.loads(_beat_sent[0]) == {"ref": "main", "inputs": {"lanes": "beat"}}
          and _beat_ret == (True, "HTTP 204"))
    _rows_rowless = ("DELIVERY STATUS OK -- 0 rowed, 1 pending, 0 overdue "
                     "(overdue at 12 commits)\n  pending  #1301 0abc123 the merge")
    check("rows gate: a rowless window refuses, carrying the instrument's own list",
          disposition_gate("v6.6.1", lambda argv: _Proc(1, _rows_rowless))
          == (False, _rows_rowless))
    check("rows gate: a fully rowed window clears",
          disposition_gate("v6.6.1",
                           lambda argv: _Proc(0, "DELIVERY STATUS OK -- 3 rowed, 0 pending, 0 overdue"))
          == (True, "DELIVERY STATUS OK -- 3 rowed, 0 pending, 0 overdue"))
    check("rows gate: a crash is not a pass",
          not disposition_gate("v6.6.1", lambda argv: _Proc(2, ""))[0])
    check("rows gate: a check that cannot start refuses",
          not disposition_gate("v6.6.1", _unstartable)[0])

    # The refusal itself, DRIVEN. The pieces above are each correct while the
    # verdict is never refused -- `if not args.allow_rowless:` neutered to
    # `if not True:` left `--allow-rowless` and `raise Refuse("rows"` present
    # in `main`'s text and this self-test green, with no stamp ever refused
    # (#1303's review). A driven predicate sees the behaviour a text scan
    # cannot, so the decision is a function and it is called here.
    _rows_refuse = rows_gate_decision(cleared=False, allow_rowless=False,
                                      last_tag="v6.6.1", output=_rows_rowless)
    check("rows gate: an uncleared window with no override refuses",
          _rows_refuse[0] is True and "v6.6.1..origin/main" in _rows_refuse[1]
          and _rows_rowless in _rows_refuse[1])
    check("rows gate: --allow-rowless warns, carries the instrument's list, and proceeds",
          rows_gate_decision(cleared=False, allow_rowless=True, last_tag="v6.6.1",
                             output=_rows_rowless)
          == (False, "WARNING: stamping over a window with undispositioned merges "
                     f"(--allow-rowless): {_rows_rowless}"))
    check("rows gate: a cleared window proceeds with the instrument's summary line",
          rows_gate_decision(cleared=True, allow_rowless=False, last_tag="v6.6.1",
                             output="DELIVERY STATUS OK -- 3 rowed\n  a detail line")
          == (False, "disposition gate: DELIVERY STATUS OK -- 3 rowed"))

    # Where main() runs it. The driven decision above is correct while the call
    # site never hands it the verdict -- which is exactly the tree before this
    # change -- so rule 5's region is read: the gate must run, its verdict must
    # reach the decision, and a refusal must be raised rather than swallowed.
    _r5 = _r4_src[_r4_src.rindex("# Rule 5: the window"):]
    _r5 = _r5[:_r5.index("# Rule 6:")]
    check("rows gate: main() runs the disposition gate, before the manifest rule",
          "disposition_gate(last_tag, head=head)" in _r5)
    check("rows gate: main() hands the verdict to the driven decision, and refuses it",
          "rows_gate_decision(" in _r5 and 'raise Refuse("rows"' in _r5)

    # THE RECORD-CLASS PREDICATE (the recursion fix). A record pull request
    # merges to add the window's delivery rows and then ITSELF stands unrowed
    # in the window it just closed, so every stamp bought its way past this
    # gate with --allow-rowless (v6.7.9, v6.7.10 for #1749) and deferred the
    # row to the next record pull request forever. The classifier is driven
    # purely first, both ways: the three record path classes pass, ONE code
    # file beside a delivery row breaks the class, an empty diff fails closed,
    # and each class is exact rather than a prefix.
    check("record-class: the three record path classes together classify",
          record_class_paths(["docs/delivery/1749.md", ".claude/workflows/carry-1646.json",
                              "docs/plan-2026-09-open-issues.md"]))
    check("record-class: each class alone classifies",
          record_class_paths(["docs/delivery/1746.md"])
          and record_class_paths([".claude/workflows/carry-1646.json"])
          and record_class_paths(["docs/plan-2026-09-open-issues.md"]))
    check("record-class: one code file beside a delivery row breaks the class",
          not record_class_paths(["docs/delivery/1746.md",
                                  "custom_components/heatpump_optimizer/some_other_module.py"]))
    check("record-class: an empty diff fails closed and keeps owing its row",
          not record_class_paths([]))
    check("record-class: the classes are exact, not prefixes",
          not record_class_paths(["docs/delivery/1746.md.bak"])
          and not record_class_paths(["docs/plan.md"])
          and not record_class_paths([".claude/workflows/carry.json"])
          and not record_class_paths(["docs/plan-2026-09-open-issues.md/extra.md"]))

    # The instrument's rowless lines, parsed. A line read as none that the
    # instrument meant as a merge is the silent zero this gate exists to
    # refuse, so a malformed rowless line refuses by name.
    _rl_out = ("DELIVERY STATUS OK — 0 rowed, 1 pending, 0 overdue\n"
               "  pending  #1749 38dffe3 0 commit(s) since — the record wave\n")
    check("rows: the instrument's pending line parses to pr and sha",
          parse_rowless(_rl_out) == [("1749", "38dffe3")])
    check("rows: an overdue line parses the same way",
          parse_rowless("  overdue  #1301 0abc123 12 commit(s) since — an old one\n")
          == [("1301", "0abc123")])
    check("rows: the verdict line, the skip marker and prose parse to nothing",
          parse_rowless("DELIVERY STATUS UNCHECKED — 0 rowed, 0 pending, 0 overdue\n"
                        "  skip     merge-collection      1 merge commit(s) ...\n"
                        "  the window since the last release tag holds no merge\n") == [])
    try:
        parse_rowless("  pending  a line the instrument no longer writes\n")
        check("rows: a malformed rowless line refuses, it is not read as none", False)
    except Refuse as _prl:
        check("rows: a malformed rowless line refuses, it is not read as none",
              "cannot read" in str(_prl))

    # The driven decision, extended. All four arms around the new exemption:
    # the record-class-only window proceeds and names what it skipped; the
    # mixed window still refuses; an unreadable rowless list (nothing parsed)
    # refuses as before, so a parse that went blind cannot carve; and the
    # override still warns when the exemption does not apply.
    _rc_rowless = [("1749", "38dffe3")]
    _rc_only = rows_gate_decision(cleared=False, allow_rowless=False, last_tag="v6.7.10",
                                  output=_rl_out, rowless=_rc_rowless,
                                  self_disposing=_rc_rowless)
    check("rows gate: a window whose only rowless merge is record-class proceeds, naming it",
          _rc_only[0] is False and "self-disposing" in _rc_only[1]
          and "#1749 (38dffe3)" in _rc_only[1])
    check("rows gate: a rowless merge that is not record-class still refuses",
          rows_gate_decision(cleared=False, allow_rowless=False, last_tag="v6.7.10",
                             output=_rl_out, rowless=[("1749", "38dffe3"), ("1735", "686239d")],
                             self_disposing=[("1749", "38dffe3")])[0] is True)
    check("rows gate: a rowless list that parsed to nothing refuses as before",
          rows_gate_decision(cleared=False, allow_rowless=False, last_tag="v6.7.10",
                             output=_rl_out, rowless=[], self_disposing=[])[0] is True
          and "v6.7.10..origin/main" in rows_gate_decision(
              cleared=False, allow_rowless=False, last_tag="v6.7.10",
              output=_rl_out, rowless=[], self_disposing=[])[1])
    _rc_warn = rows_gate_decision(cleared=False, allow_rowless=True, last_tag="v6.7.10",
                                  output=_rl_out, rowless=[("1749", "38dffe3")],
                                  self_disposing=[])
    check("rows gate: --allow-rowless still warns when nothing is exempt",
          _rc_warn[0] is False and "WARNING" in _rc_warn[1] and "#1749" in _rc_warn[1])
    check("rows gate: a cleared window proceeds quietly, as before",
          rows_gate_decision(cleared=True, allow_rowless=False, last_tag="v6.7.10",
                             output="DELIVERY STATUS OK — 3 rowed\n  a detail line",
                             rowless=[], self_disposing=[])
          == (False, "disposition gate: DELIVERY STATUS OK — 3 rowed"))

    # The git-backed half, against a real throwaway repository: a record-only
    # merge classifies, a code merge does not, and a sha git cannot resolve
    # fails closed. Both arms are the null controls of each other.
    with tempfile.TemporaryDirectory() as _rd2:
        _rp = Path(_rd2)
        _genv2 = throwaway_git_init(_rp, "-q")

        def _rg(*a, **kw):
            return subprocess.run(a, cwd=_rp, text=True, capture_output=True,
                                  check=True, env=_genv2).stdout

        def _commit(msg: str) -> str:
            _rg("git", "add", "-A")
            return _rg("git", "commit", "-q", "-m", msg).strip() or _rg("git", "rev-parse", "HEAD").strip()

        check("throwaway repo: git itself reads auto-maintenance as off, so no detached "
              "repack outlives the directory",
              subprocess.run(["git", "config", "--type=bool", "--get", "maintenance.auto"], cwd=_rp,
                             env=_genv2, text=True, capture_output=True).stdout.strip() == "false")
        (_rp / "README.md").write_text("base\n")
        _commit("base")
        _base_branch = _rg("git", "rev-parse", "--abbrev-ref", "HEAD").strip()
        _rg("git", "checkout", "-q", "-b", "record")
        (_rp / "docs" / "delivery").mkdir(parents=True)
        (_rp / "docs" / "delivery" / "1750.md").write_text("- [#1750](x/pull/1750) merged\n")
        _commit("the record row")
        (_rp / ".claude" / "workflows").mkdir(parents=True)
        (_rp / ".claude" / "workflows" / "carry-1646.json").write_text("{}\n")
        _commit("the carry ledger")
        _rg("git", "checkout", "-q", _base_branch)
        _rg("git", "merge", "--no-ff", "--no-edit", "-q",
            "-m", "Merge pull request #1750 from tvofi/record", "record")
        _rec_merge = _rg("git", "rev-parse", "HEAD").strip()
        check("record-class: a record-only merge classifies, from real git objects",
              merge_is_record_class(_rec_merge, runner=_rg))
        _rg("git", "checkout", "-q", "-b", "code")
        (_rp / "coordinator.py").write_text("x = 1\n")
        _commit("one code file")
        _rg("git", "checkout", "-q", _base_branch)
        _rg("git", "merge", "--no-ff", "--no-edit", "-q",
            "-m", "Merge pull request #1751 from tvofi/code", "code")
        _code_merge = _rg("git", "rev-parse", "HEAD").strip()
        check("record-class: a code merge beside its delivery row does not classify",
              not merge_is_record_class(_code_merge, runner=_rg))
        check("record-class: a sha git cannot resolve fails closed, not crashes",
              not merge_is_record_class("deadbee0", runner=_rg))

    # Where main() classifies. Every pure piece above is correct while the call
    # site never parses, cross-checks or hands the partition over -- which is
    # exactly the tree before this change -- so rule 5's region is read again.
    _r5b = _r4_src[_r4_src.rindex("# Rule 5: the window"):]
    _r5b = _r5b[:_r5b.index("# Rule 6:")]
    check("rows gate: main() parses the rowless list and classifies each merge",
          "parse_rowless(" in _r5b and "merge_is_record_class(" in _r5b)
    check("rows gate: main() cross-checks the parse against rule 4's window",
          "window_prs" in _r5b and "the two enumerations disagree" in _r5b)
    check("rows gate: main() hands the partition to the driven decision",
          "rowless=rowless" in _r5b and "self_disposing=self_disposing" in _r5b)

    # Rule "register". The stamp re-records the D6 register through its own
    # generator -- the header's command, from ROOT, with the stub on
    # PYTHONPATH -- and a generator that fails refuses rather than ship the
    # stale register the rule exists to prevent.
    check("register: the generator is claims.py, run from ROOT",
          register_argv("py") == ["py", "dev/audit/rounds/round4/D6/claims.py"])
    check("register: the stub is put on PYTHONPATH, the caller's kept after it",
          register_env({"PATH": "/bin"})["PYTHONPATH"] == "tests/hastub"
          and register_env({"PYTHONPATH": "/x"})["PYTHONPATH"]
          == "tests/hastub" + os.pathsep + "/x")
    check("register: a generator that exits 0 passes",
          regenerate_register(
              lambda a: _Proc(0, "RESULT claims_extracted=125 claims\n")) is None)
    try:
        regenerate_register(lambda a: _Proc(1, "FALSE        C105  docs\n  the last line"))
        check("register: a generator that fails refuses, naming its last line", False)
    except Refuse as _reg:
        check("register: a generator that fails refuses, naming its last line",
              "register" in str(_reg) and "the last line" in str(_reg) and "exit 1" in str(_reg))

    def _unstartable_register(argv):
        raise FileNotFoundError(2, "No such file")

    try:
        regenerate_register(_unstartable_register)
        check("register: a generator that cannot start refuses", False)
    except Refuse as _reg2:
        check("register: a generator that cannot start refuses", "could not run" in str(_reg2))

    # publish_stamp with doubles for every collaborator, so both arms run the
    # real control flow and nothing is pushed. `events` is the order things
    # happened in: the self-check must come before any push.
    class _Args:
        push, push_key, known_hosts = True, "/k/stamp.key", "/k/hosts"

    def _publish(selfcheck_result, args=_Args, held=()):
        events: list = []

        def _push(refspec, key=None, hosts=None):
            events.append(("push", refspec, key, hosts))
            return ""

        def _check():
            events.append(("selfcheck",))
            return selfcheck_result

        def _undo(nxt, pre_head):
            events.append(("undo", nxt, pre_head))

        def _refresh():
            events.append(("refresh",))
            return None

        try:
            # Its RESULT line is a real stamp's, so it is kept out of this output.
            with contextlib.redirect_stdout(io.StringIO()):
                rc = publish_stamp(args, "6.6.2", "pre1234", push_via=_push, refresh_origin=_refresh,
                                   claims_selfcheck=_check, undo_local_stamp=_undo, content_held=lambda: list(held),
                                   sh=lambda *a, **kw: events.append(("sh",) + a) or "")
        except Refuse as exc:
            return events, str(exc)
        return events, rc

    _ev, _res = _publish((False, "RECORD PR CLAIMS: refused"))
    check("claims self-check: a refused stamp commit pushes nothing",
          not any(e[0] == "push" for e in _ev))
    check("claims self-check: a refused stamp commit is undone to the pre-stamp head",
          ("undo", "6.6.2", "pre1234") in _ev)
    check("claims self-check: a refused stamp exits non-zero, printing the refusal",
          isinstance(_res, str) and "rule claims" in _res and "RECORD PR CLAIMS: refused" in _res)
    _ev, _res = _publish((True, "claims hygiene: HEAD^1 ok"))
    check("claims self-check: a good stamp still pushes the branch, then the tag, over the key",
          _res == 0 and [e for e in _ev if e[0] == "push"] ==
          [("push", "HEAD:main", "/k/stamp.key", "/k/hosts"), ("push", "v6.6.2", "/k/stamp.key", "/k/hosts")])
    check("claims self-check: a good stamp is not undone", not any(e[0] == "undo" for e in _ev))
    check("claims self-check: it runs before the first push",
          ("selfcheck",) in _ev and _ev.index(("selfcheck",)) < next(
              i for i, e in enumerate(_ev) if e[0] == "push"))

    _ev, _res = _publish((True, "claims hygiene: HEAD^1 ok"), held=["CONTENT host-path x 1"])
    check("content: a stamp commit holding a host's path is undone, named, and pushes nothing",
          isinstance(_res, str) and "CONTENT host-path x 1" in _res and ("undo", "6.6.2", "pre1234") in _ev
          and not any(e[0] == "push" for e in _ev))

    class _NoPush:
        push, push_key, known_hosts = False, None, "/k/hosts"

    _ev, _res = _publish((False, "refused"), _NoPush)
    check("claims self-check: a local stamp without --push is checked and undone too",
          ("undo", "6.6.2", "pre1234") in _ev and isinstance(_res, str))

    # The undo, on a real throwaway repository: no tag, no stamp commit, and
    # the hand-written notes kept, uncommitted, over the pre-stamp tree.
    with tempfile.TemporaryDirectory() as _gd:
        _genv = throwaway_git_init(_gd, "-q")

        def _git(*a, **kw):
            return subprocess.run(a, cwd=_gd, text=True, capture_output=True, check=True, env=_genv).stdout

        _notes, _ver = Path(_gd) / "RELEASE_NOTES.md", Path(_gd) / "VERSION"
        _notes.write_text("# Notes\n")
        _ver.write_text("6.6.1\n")
        _git("git", "add", "-A")
        _git("git", "commit", "-q", "-m", "base")
        _pre = _git("git", "rev-parse", "HEAD").strip()
        _notes.write_bytes(b"# Notes\r\n\r\n## v6.6.2\r\n\r\nShipped #1.\r\n")
        _ver.write_text("6.6.2\n")
        _git("git", "add", "-A")
        _git("git", "commit", "-q", "-m", "v6.6.2: stamp t")
        _git("git", "tag", "v6.6.2")
        undo_local_stamp("6.6.2", _pre, runner=_git, notes=_notes)
        check("undo: the local tag is gone", _git("git", "tag", "--list").strip() == "")
        check("undo: HEAD is the pre-stamp commit", _git("git", "rev-parse", "HEAD").strip() == _pre)
        check("undo: the stamp's other writes are reverted", _ver.read_text() == "6.6.1\n")
        check("undo: the notes are kept, uncommitted",
              _notes.read_bytes() == b"# Notes\r\n\r\n## v6.6.2\r\n\r\nShipped #1.\r\n"
              and _git("git", "status", "--porcelain").strip() == "M RELEASE_NOTES.md")

    # Where main() calls it, and the null control: --dry-run returns before
    # the commit, so it writes nothing and never reaches the self-check.
    _main_src = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
    check("claims self-check: main publishes only through publish_stamp, after the tag",
          -1 < _main_src.find('sh("git", "tag", f"v{nxt}")')
          < _main_src.find("return publish_stamp(args, nxt, head)")
          and "push_via(" not in _main_src)
    _dry_help = _push_src[_push_src.rindex('    ap.add_argument("--dry-run"'):].split("\n", 2)
    _dry_help = _dry_help[0] + _dry_help[1]
    check("claims self-check: --dry-run's help says it skips the claims check",
          "every check" not in _dry_help and "no claims check" in _dry_help)
    check("claims self-check: --dry-run returns before the commit and the self-check",
          -1 < _main_src.find("if args.dry_run:") < _main_src.find('sh("git", "commit"')
          < _main_src.find("return publish_stamp("))

    # Rule "register", at its call site. Every pure piece above is correct while
    # main() stops calling the generator -- which is the stale register exactly
    # as it was -- so the region between the version writes and the commit is
    # read: it must re-record the register, stage it, and put the stamp's own
    # writes back (never the notes) when the generator fails.
    _wrote = _main_src[_main_src.index("    VERSION_FILE.write_text(nxt"):]
    _wrote = _wrote[:_wrote.index('sh("git", "commit"')]
    check("register: main re-records the register before it commits, and stages it",
          "regenerate_register()" in _wrote and "REGISTER_FILES" in _wrote)
    _recover = (_wrote[_wrote.index('sh("git", "checkout"'):_wrote.index('sh("git", "add"')]
                if 'sh("git", "checkout"' in _wrote else "")
    check("register: its failure path restores the stamp's writes and keeps the notes",
          "REGISTER_FILES" in _recover and "NOTES" not in _recover)
    # Rule "register" under --dry-run (v6.7.15: the dry run passed, the real
    # stamp refused at claims.py). The generator runs in a COPY holding the
    # stamped files, never in the checkout, and a generator that fails refuses.
    _seen: dict = {}

    def _gen(argv, cwd):
        _seen["cwd"] = cwd
        _seen["version"] = (cwd / "VERSION").read_text().strip()
        _seen["manifest"] = json.loads(
            (cwd / MANIFEST.relative_to(ROOT)).read_text()).get("version")
        _seen["claims"] = [(cwd / c.relative_to(ROOT)).read_text()[:7] for c in CLAIM_FILES]
        _seen["register"] = all((cwd / r.relative_to(ROOT)).exists() for r in REGISTER_FILES)
        return _Proc(0, "RESULT claims_extracted=1\n")

    # A small fixture tree stands in for the checkout (`root`, `files`):
    # copying the real one is thousands of reads, and tests/entities.py runs
    # this self-test in-process, so its closure would take every one of them.
    _fx_tmp = tempfile.TemporaryDirectory()
    _fx = Path(_fx_tmp.name)
    _fx_files = [str(p.relative_to(ROOT)) for p in
                 (VERSION_FILE, MANIFEST, CARD_JS, *CLAIM_FILES, *REGISTER_FILES, REGISTER_GENERATOR)]
    for _rel in _fx_files:
        (_fx / _rel).parent.mkdir(parents=True, exist_ok=True)
        (_fx / _rel).write_text('{"version": "1.0.0"}\n' if _rel.endswith("manifest.json") else "1.0.0\n")
    _card = 'const CARD_VERSION = "1.0.0";\n'
    _before = (_fx / "VERSION").read_bytes()
    _dry = lambda *a, **k: dry_run_register("9.9.9", _card, *a, root=_fx, files=_fx_files, **k)  # noqa: E731
    _dry([(c, "NEW-CLM") for c in CLAIM_FILES], _gen)
    check("register dry run: the generator runs in a copy, not the checkout",
          _seen.get("cwd") not in (None, ROOT, _fx) and (_fx / "VERSION").read_bytes() == _before)
    check("register dry run: the copy carries the stamped version and claim files",
          _seen.get("version") == "9.9.9" and _seen.get("manifest") == "9.9.9"
          and _seen.get("claims") == ["NEW-CLM"] * len(CLAIM_FILES)
          and _seen.get("register") is True)
    check("register dry run: the copy is removed after the run", not _seen["cwd"].exists())
    # The default runner, which the seam above replaces: it must run the
    # generator in the copy too, or the dry run re-records the real register.
    _real_run, _cwds = subprocess.run, []
    subprocess.run = lambda argv, **kw: (
        (_cwds.append(kw.get("cwd")), _Proc(0, ""))[1]
        if str(REGISTER_GENERATOR.name) in " ".join(map(str, argv)) else _real_run(argv, **kw))
    try:
        _dry([])
    finally:
        subprocess.run = _real_run
    check("register dry run: the default runner's working directory is the copy, not the checkout",
          len(_cwds) == 1 and _cwds[0] is not None and Path(_cwds[0]) not in (ROOT, _fx))
    try:
        _dry([], lambda a, c: _Proc(1, "SyntaxError: f-string"))
        _refused = False
    except Refuse as _e:
        _refused = "SyntaxError" in str(_e)
    check("register dry run: a generator that fails refuses, as the real stamp does", _refused)
    _fx_tmp.cleanup()
    check("register dry run: main calls it before returning from --dry-run",
          -1 < _main_src.find("if args.dry_run:") < _main_src.find("dry_run_register(nxt")
          < _main_src.find('sh("git", "commit"'))
    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
    from ref_privacy import attribution as _attribution
    _banned = "Co-Authored-" + "By: Claude Fable 5.1 <noreply@anthropic.com>\nClaude-Session: x\n"
    check("stamp message: ref_privacy's own reader finds no attribution in it",
          _attribution(stamp_message("7.0.1", "t")) == [] and "stamp_message(nxt, args.title)" in _main_src
          and _attribution("x\n\n" + _banned) != [])
    # Rule "flush" (R10-FLOW-RECORD-PITCH carry [6]), driven with doubles: a
    # window owing a row dispatches, then waits -- polling main, dispatching
    # once more only when the open record pull request is ready -- and returns
    # the record merge it saw land; nothing owed dispatches nothing (the null
    # control); a refused dispatch and a merge that never lands change nothing.
    _fl: list = []
    _tick = iter(range(0, 10 ** 6, FLUSH_POLL_S))

    def _flush(owed, lands_after, ready=True, sent=True, holds=(), fn=None):
        _fl.clear()
        polls = iter([[]] * lands_after + [["2810"]])
        _holds = iter(holds)
        return (fn or record_flush)(owed, "pre1234",
                            held=lambda: next(_holds, None), say=_fl.append,
                            dispatch=lambda: (_fl.append("dispatch"), (sent, "x"))[1],
                            landed=lambda pre: (_fl.append(f"poll {pre}"), next(polls, []))[1],
                            ready=lambda: ready, sleep=lambda s: _fl.append("sleep"),
                            clock=lambda: next(_tick))

    _owed = [("2801", "abc1234")]
    _merged, _msg = _flush(_owed, 2)
    check("flush: a window owing a row dispatches nightly.yml first, then waits on main "
          "and returns the record merge that landed",
          _merged == ["2810"] and _fl[:3] == ["dispatch", "poll pre1234", "sleep"]
          and _fl.count("dispatch") == 1 and "#2810" in _msg)
    _merged, _msg = _flush([], 0)
    check("flush: nothing owed dispatches nothing and waits for nothing (null control)",
          _merged == [] and _fl == [] and "nothing dispatched" in _msg)
    _merged, _msg = _flush(_owed, 10 ** 5, sent=False)
    check("flush: a refused dispatch waits for nothing and merges nothing",
          _merged == [] and _fl == ["dispatch"] and "could not dispatch" in _msg)
    _merged, _msg = _flush(_owed, 10 ** 5)
    check("flush: a record merge that never lands times out after at most "
          "FLUSH_MAX_DISPATCHES dispatches, each FLUSH_REDISPATCH_S apart",
          _merged == [] and "within" in _msg and _fl.count("dispatch") == FLUSH_MAX_DISPATCHES
          and _fl.count("poll pre1234") > FLUSH_MAX_DISPATCHES * FLUSH_REDISPATCH_S // FLUSH_POLL_S)
    _flush(_owed, 10 ** 5, ready=False)
    check("flush: and never re-dispatches while the record pull request is not ready",
          _fl.count("dispatch") == 1)
    # The train hold (nightly.yml's HOLD_MAX_AGE_S): every beat dispatched under a
    # live one exits skip-train-hold, so a flush spends no dispatch under it.
    _H1 = {"sha": "a" * 40, "age": 120, "pid": "4242", "bound": 3600}
    _live = [_H1] * 10 ** 5
    _merged, _msg = _flush(_owed, 10 ** 5, holds=_live)
    check("flush: a planted live hold is named, announced once, and spends no dispatch",
          _merged == [] and _fl.count("dispatch") == 0 and "aaaaaaaa" in _msg and "pid 4242" in _msg
          and "3600s" in _msg and sum("appeared" in l for l in _fl) == 1)
    _merged, _msg = _flush(_owed, 6, holds=[None, None, _H1, _H1, None])
    check("flush: a dispatch sent before the hold appeared is taken back and sent again "
          "once it clears, and the flush still merges",
          _merged == ["2810"] and _fl.count("dispatch") == 2 and "after 1 dispatch(es)" in _msg
          and any("cleared" in l for l in _fl))
    _flush(_owed, 10 ** 5, holds=[])
    _merged, _msg = _flush(_owed, 10 ** 5)
    check("flush: an absent hold changes nothing (null control): FLUSH_MAX_DISPATCHES, no hold named",
          _fl.count("dispatch") == FLUSH_MAX_DISPATCHES and "train hold" not in _msg
          and not any("train hold" in l for l in _fl))
    _src = inspect.getsource(record_flush)
    _mut = {}
    exec(_src.replace("if not hold and (count == 0 or owe):", "if count == 0 or owe:")
         .replace("if not hold and count <", "if count <"), globals(), _mut)
    _flush(_owed, 10 ** 5, holds=_live, fn=_mut["record_flush"])
    check("flush: a mutant dispatching under a live hold exhausts FLUSH_MAX_DISPATCHES, and is caught",
          _src.count("if not hold and") == 2 and _fl.count("dispatch") == FLUSH_MAX_DISPATCHES)
    _hold_log = {"ls": "abc\trefs/heads/train-hold\n", "ct": 1000, "msg": "train hold pid=77"}

    def _git(*a):
        if a[1] == "ls-remote":
            return _hold_log["ls"]
        return "" if a[1] == "fetch" else f"{'b' * 40}\n{_hold_log['ct']}\n{_hold_log['msg']}\n"
    _g = lambda now, bound=3600: train_hold(_git, wall=lambda: now, bound=bound)
    _bound = hold_bound_s()
    check("hold: a young one is live with sha, age and pid; a stale one, a future-dated one and an "
          "absent ref read as no hold",
          _g(1100) == {"sha": "b" * 40, "age": 100, "pid": "77", "bound": 3600}
          and _g(1000 + 3600) is None and _g(1000 + 3599) is not None and _g(900) is None
          and train_hold(lambda *a: "" if a[1] == "ls-remote" else _git(*a), bound=3600) is None)
    check("hold: the bound is nightly.yml's own HOLD_MAX_AGE_S by source read, not a literal here",
          isinstance(_bound, int) and f"HOLD_MAX_AGE_S={_bound}" in
          (ROOT / ".github" / "workflows" / NIGHTLY_WORKFLOW_FILE).read_text()
          and "3600" not in inspect.getsource(train_hold) + inspect.getsource(hold_bound_s))
    check("flush: the owed set is rule 5's rowless merges less the record-class ones; a "
          "cleared window owes nothing",
          owed_rows("v1.0.0", gate=lambda t: (False, "  pending  #2801 abc1234 3 commit(s)\n"
                                                     "  overdue  #2802 def5678 13 commit(s)\n"),
                    classify=lambda sha: sha == "def5678") == [("2801", "abc1234")]
          and owed_rows("v1.0.0", gate=lambda t: (True, "  pending  #2801 abc1234 x\n")) == [])
    _nt = "## v1.2.4\n\n**Lead.**\n\n- Fixes (#1).\n\n# Title\n\n## v1.2.3\n\n- old\n"
    _nt2 = notes_with_flush(_nt, "1.2.4", ["2810"])
    check("flush: the notes gain one line naming the flushed record pull request, inside "
          "the new section, so rule 4 finds it",
          "#2810" in notes_section(_nt2, "1.2.4") and "#2810" not in _nt2.split("## v1.2.3")[1]
          and _nt2.replace("\n\n- Delivery record: the rows the stamp flushed before tagging "
                           "(#2810).", "") == _nt)

    class _FA:
        no_flush = dry_run = allow_red = False

    def _fbt(args, owed, merged):
        calls: list = []
        with tempfile.TemporaryDirectory() as _nd:
            _np = Path(_nd) / "RELEASE_NOTES.md"
            _np.write_text(_nt)
            with contextlib.redirect_stdout(io.StringIO()):
                out = flush_before_tag(
                    args, "v1.2.3", "1.2.4", "pre1234", owed_rows=lambda t: owed,
                    record_flush=lambda o, h: (calls.append(("flush", h)), (merged, "m"))[1],
                    adopt_main=lambda: (calls.append("adopt"), "new5678")[1],
                    wait_gate=lambda h: (calls.append(("gate", h)), (True, "ok"))[1], notes=_np)
            return out, calls, _np.read_text()

    _out, _calls, _notes = _fbt(_FA(), _owed, ["2810"])
    check("flush: the stamp's default path flushes an owed window, moves to the merged "
          "main, names the record pull request in the notes and waits for its gate",
          _out == ("new5678", "") and _calls == [("flush", "pre1234"), "adopt", ("gate", "new5678")]
          and "#2810" in notes_section(_notes, "1.2.4"))
    _out, _calls, _notes = _fbt(_FA(), [], ["2810"])
    check("flush: a window owing nothing never reaches the flush (null control)",
          _out == ("pre1234", "") and _calls == [] and _notes == _nt)
    _dry = _FA()
    _dry.dry_run = True
    _out, _calls, _ = _fbt(_dry, _owed, ["2810"])
    check("flush: a dry run dispatches nothing and tells rule 5 what the stamp would flush",
          _out[0] == "pre1234" and "#2801" in _out[1] and _calls == [])
    _nf = _FA()
    _nf.no_flush = True
    _out, _calls, _ = _fbt(_nf, _owed, ["2810"])
    _out2, _calls2, _notes2 = _fbt(_FA(), _owed, [])
    check("flush: --no-flush, and a flush that saw no record merge, leave the head and "
          "the notes for rule 5 to refuse",
          _out == ("pre1234", "") and _calls == [] and _out2 == ("pre1234", "")
          and _calls2 == [("flush", "pre1234")] and _notes2 == _nt)
    check("flush: main runs it after rule 3 and before rule 4, and a dry run's deferral "
          "reaches rule 5 only as that deferral",
          -1 < _main_src.find("last_tag = last_stamped_tag(tags, tag_version)")
          < _main_src.find("flush_before_tag(args, last_tag, nxt, head)")
          < _main_src.find("body = notes_section(NOTES.read_text(), nxt)")
          and "allow_rowless=args.allow_rowless or bool(deferred)" in _main_src)
    _gates = iter([(False, "no completed ci.yml push run's gate for HEAD yet"),
                   (False, "ci.yml push run's gate for HEAD concluded ['failure']; 1 run(s) still in progress"),
                   (True, "ci.yml push run's gate for HEAD concluded ['success']")])
    _gt = iter(range(0, 10 ** 6, FLUSH_POLL_S))
    check("flush: the flushed head's gate is waited for while it runs, and read once settled",
          wait_gate("new5678", gate=lambda h: next(_gates), sleep=lambda s: None,
                    clock=lambda: next(_gt))[0] is True
          and wait_gate("new5678", gate=lambda h: (False, "ci.yml push run's gate for HEAD "
                                                          "concluded ['failure']"),
                        sleep=lambda s: 1 / 0, clock=lambda: 0)[0] is False)
    _fetch_at = _main_src.find('sh("git", "fetch", "origin", "--quiet", "--tags")')
    _base_at = _main_src.find("base = bump_base(current, tags + remote)")
    _next_at = _main_src.find("nxt, why = next_version(base, ")
    check("bump base: main() reads it after the tag fetch and bumps from it",
          -1 < _fetch_at < _base_at < _next_at)
    _r3 = _main_src[_main_src.index("# Rule 3: the next version is new"):]
    _r3 = _r3[:_r3.index("# Rule \"flush\"")]
    check("last stamp: main() anchors rules flush, 4 and 5 on the last stamped tag",
          "last_tag = last_stamped_tag(tags, tag_version)" in _r3
          and "last_tag = \"v\" +" not in _r3)
    check("round close: main takes the version from next_version, the round from the roster",
          "next_version(current, args.bump, args.round_close," in _main_src
          and "roster_round_at(ROOT)" in _main_src)
    # Carry 1 (P447): the stamp holds main while a pushing stamp runs.
    _hc, _hp = [], []
    def _hrun(*a, **k):
        _hc.append(a)
        return ("c" * 40 + "\n") if a[1] == "commit-tree" else ("t" * 40 + "\n")
    def _hpush(spec, key=None, kh=None):
        _hp.append(spec)
    with stamp_hold(True, None, None, push=_hpush, runner=_hrun):
        _during = list(_hp)
    check("stamp hold: a pushing stamp force-pushes a fresh commit to the hold ref, and deletes it on exit",
          _during == [f"+{'c' * 40}:{STAMP_HOLD_REF}"] and _hp[-1] == f":{STAMP_HOLD_REF}" and len(_hp) == 2)
    _hp.clear()
    try:
        with stamp_hold(True, None, None, push=_hpush, runner=_hrun):
            raise Refuse(1, "x")
    except Refuse:
        pass
    check("stamp hold: a refusal inside still releases the ref", _hp[-1] == f":{STAMP_HOLD_REF}")
    _hp.clear()
    with stamp_hold(False, None, None, push=_hpush, runner=_hrun):
        pass
    check("stamp hold: null control, unarmed (no --push, a dry run) pushes nothing", _hp == [])
    check("stamp hold: main arms it for --push and not --dry-run only",
          "stamp_hold(args.push and not args.dry_run," in inspect.getsource(main))
    _stamp_run_rows(check)
    source = Path(__file__).read_text()
    unreached = _unreached_refusals(source, lines)
    check(f"every refusal is reached by a check (unreached: {', '.join(unreached) or 'none'})", not unreached)
    check("and with nothing recorded the same scan names stamp_run's (null control)",
          any(site.startswith("stamp_run:") for site in _unreached_refusals(source, set())))
    print(f"RESULT stamp_self_test={'pass' if ok else 'fail'}")
    return 0 if ok else 1


# --- rule 2's two sources ----------------------------------------------------

# Both are GitHub READS under gh_read.py's rule (R10-FLY-GH-READ-RETRY carry
# 6): 4 reads settling 5/15/45 s, retrying only a transport failure, a 5xx, a
# 429 or a secondary-limit 403; any other failure, and a body that does not
# parse, refuses after its one read. Rule 2 reads the gate once, so one
# transient read would otherwise refuse the stamp.

def read_rule():
    """gh_read, the seat's one read rule, from its own directory."""
    sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat"))
    import gh_read
    return gh_read


def _read_note(line: str) -> None:
    print(f"stamp: {line}", file=sys.stderr)


def get_gh(path: str, run=subprocess.run, sleep=time.sleep) -> dict:
    gh_read = read_rule()
    argv = ["gh", "api", path]

    codes = []

    def attempt():  # a failure is gh's stderr, which gh_wait classifies
        done = run(argv, cwd=ROOT, text=True, capture_output=True)
        codes.append(done.returncode)
        return (done.stdout, None) if done.returncode == 0 else (None, (done.stderr or "").rstrip())
    out, failure, _, why = gh_read.retry(attempt, gh_read.gh_wait, sleep, _read_note)
    if failure is not None:  # the last complaint, with what stopped the loop on its line
        raise subprocess.CalledProcessError(codes[-1], argv, None, " ".join((failure, why)).strip())
    return json.loads(out)


def get_rest(path: str, opener=None, sleep=time.sleep) -> dict:
    gh_read = read_rule()
    opener = opener or urllib.request.urlopen
    request = urllib.request.Request(f"{GITHUB_API}/{path}", headers=rest_headers(os.environ.get("GH_TOKEN")))

    def attempt():
        try:
            with opener(request, timeout=GATE_TIMEOUT_S) as response:
                return response.read(), None
        except Exception as exc:  # noqa: BLE001 -- urllib_wait classifies it; a refusal re-raises
            return None, exc
    raw, failure, _, why = gh_read.retry(attempt, gh_read.urllib_wait, sleep, _read_note)
    if failure is not None:
        if why:
            raise RuntimeError(f"{gh_read.one_line(failure)} {why}") from failure
        raise failure
    return json.loads(raw.decode("utf-8"))


def read_gate(head: str, which=shutil.which, fetchers: dict | None = None):
    """(payload, product runs or None, None), or (None, None, why) when the source cannot answer:
    rule 2's one read, from gh or from REST. Never raises."""
    source = gate_source(which)
    get = (fetchers or {"gh": get_gh, "rest": get_rest})[source]
    try:
        payload = get(runs_path(head))
        return payload, product_runs(payload, lambda rid: get(jobs_path(rid)).get("jobs") or [], ci_gate()), None
    except Exception as exc:  # every failure to read is a verdict, never a crash
        stderr = getattr(exc, "stderr", None)  # gh's own complaint, when it is gh
        detail = stderr.strip().splitlines()[-1] if stderr else f"{type(exc).__name__}: {exc}"
        return None, None, f"could not read the gate for HEAD via {source}: {detail}"


def tests_gate(head: str, which=shutil.which, fetchers: dict | None = None) -> tuple[bool, str]:
    """Rule 2's evidence: HEAD's ci.yml push PRODUCT (product_runs), else the pre-umbrella
    fallback. Never raises: a source that cannot answer is a not-green verdict carrying its
    reason, so --allow-red governs 'the product is red' and 'nothing here can read it' alike."""
    payload, runs, why = read_gate(head, which, fetchers)
    if why:
        return False, why
    if runs is None:
        return gate_verdict(tests_run_fallback(payload))
    return gate_verdict(runs, "ci.yml push run's PRODUCT")


def gate_check(head: str, which=shutil.which, fetchers: dict | None = None) -> int:
    """--gate-check: the pair, PRODUCT and MACHINERY, of each of HEAD's ci.yml push runs, one
    line each. Read-only: it writes nothing and exits 0 on every read, an unreadable one included."""
    _, runs, why = read_gate(head, which, fetchers)
    if why:
        print(f"stamp: gate-check {head} unread ({why})")
    elif runs is None:
        print(f"stamp: gate-check {head} no ci.yml push run (pre-umbrella: rule 2 reads Tests)")
    for r in runs or []:
        print(f"stamp: gate-check {head} run={r['databaseId']} PRODUCT {r['product']} MACHINERY {r['machinery']}")
    return 0


# --- the D6 register, re-recorded before the commit (rule "register") --------

def register_argv(python: str = sys.executable) -> list[str]:
    """claims.py's own command, spelled from ROOT.

    The path is relative on purpose: claims.py sets ``ROOT = pathlib.Path(".")``
    and refuses the ``__file__`` route (a harness run at an evidence tag may
    measure the tag, not your tree), so it is correct only
    when its working directory is the checkout being stamped.
    """
    return [python, str(REGISTER_GENERATOR.relative_to(ROOT))]


def register_env(environ: dict | None = None) -> dict:
    """The environment claims.py runs under: tests/hastub on PYTHONPATH.

    Its own header runs it that way, and its ``sys.path`` inserts supply the
    other two entries. Any PYTHONPATH the caller already has is kept after it,
    so the stamp neither depends on nor discards the caller's environment.
    """
    env = dict(os.environ if environ is None else environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = REGISTER_PYTHONPATH + (os.pathsep + existing if existing else "")
    return env


def regenerate_register(runner=None, python: str | None = None,
                        cwd: Path | None = None) -> None:
    """Re-record the D6 register from the tree this stamp is about to commit.

    It runs after VERSION, the manifest and the card are written and before the
    commit, so the register it produces records the version being stamped. Any
    exit other than 0 refuses: a register the stamp could not regenerate is the
    stale register this step exists to prevent, and committing it would put
    main back where the rule exists to take it from. A generator that cannot be
    started refuses the same way -- a stamp nothing re-recorded is the failure,
    not a warning.
    """
    argv = register_argv(python or sys.executable)
    run = runner or (lambda a: subprocess.run(a, cwd=cwd or ROOT, text=True,
                                             capture_output=True, env=register_env()))
    try:
        proc = run(argv)
    except OSError as exc:
        raise Refuse("register", f"could not run the D6 register generator: {exc}") from exc
    if proc.returncode != 0:
        tail = ((proc.stdout or "") + (proc.stderr or "")).strip().splitlines()
        raise Refuse("register",
                     f"{REGISTER_GENERATOR.relative_to(ROOT)} failed with exit "
                     f"{proc.returncode}: " + (tail[-1] if tail else "no output"))


def dry_run_register(nxt: str, card_text: str, claim_edits: list, runner=None,
                     python: str | None = None, root: Path = ROOT,
                     files: list[str] | None = None) -> None:
    """Run the register generator on a temporary copy of the stamped tree.

    A dry run writes nothing in the checkout, so the generator -- the step that
    refused v6.7.15 -- never ran under it. The copy is the working tree with
    the stamp's own writes (VERSION, manifest, card, both claim files) made
    in it, run through the same `regenerate_register` under the same
    interpreter, so a Python-version or tree-dependent crash of claims.py shows
    in the plan and not first at the real stamp. Raises Refuse("register").
    `runner(argv, cwd)`, `root` (the tree copied) and `files` (its paths, else
    `git ls-files` of ROOT) are the test seams: the self-test hands it a small
    fixture tree, because copying the real one is thousands of reads that
    tests/entities.py, which runs the self-test in-process, would record into
    its closure.
    """
    if files is None:
        files = list(filter(None, sh("git", "ls-files", "-z", "--cached", "--others",
                                     "--exclude-standard").split("\0")))
    with tempfile.TemporaryDirectory(prefix="stamp-dry-run-") as tmp:
        copy = Path(tmp)
        for rel in files:
            src = root / rel
            if src.is_file():
                (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, copy / rel, follow_symlinks=False)
        (copy / VERSION_FILE.relative_to(ROOT)).write_text(nxt + "\n")
        manifest = copy / MANIFEST.relative_to(ROOT)
        manifest.write_text(re.sub(r'"version":\s*"[^"]+"', f'"version": "{nxt}"',
                                   manifest.read_text(), count=1))
        (copy / CARD_JS.relative_to(ROOT)).write_text(card_text)
        for path, new in claim_edits:
            (copy / path.relative_to(ROOT)).write_text(new)
        regenerate_register((lambda a, _c=copy: runner(a, _c)) if runner else None,
                            python, cwd=copy)


# --- after the commit: the claims self-check, then the push ------------------

# The check main's own push run applies to a stamp: tests/run.sh always runs
# `env_drift.py --claims-only "$GOLDEN_REF"`, and tests.yml sets GOLDEN_REF to
# HEAD^1 on a push to main. Run against the freshly made stamp commit, HEAD^1
# is the origin/main this stamp was taken on, so the verdict is the one that
# push run would print -- before the push instead of after it. v6.6.0 was
# refused by exactly this check, and only main's push run found out.
CLAIMS_SELFCHECK_REF = "HEAD^1"


def claims_selfcheck_argv(python: str = sys.executable) -> list[str]:
    return [python, "tests/env_drift.py", "--claims-only", CLAIMS_SELFCHECK_REF]


def claims_selfcheck(runner=None) -> tuple[bool, str]:
    """(passed, what it printed) for the stamp commit at HEAD.

    Any exit other than 0 is a refusal: env_drift returns 1 for a claims
    refusal, and a crash is not a pass. A check that cannot be started at
    all is a refusal too -- a stamp nothing verified is the failure this
    exists to stop."""
    run = runner or (lambda argv: subprocess.run(argv, cwd=ROOT, text=True, capture_output=True))
    try:
        proc = run(claims_selfcheck_argv())
    except OSError as exc:
        return False, f"could not run the claims check: {exc}"
    output = ((proc.stdout or "") + (proc.stderr or "")).strip()
    return proc.returncode == 0, output or f"exit {proc.returncode}, no output"


# Rule "rows": the disposition gate (#1301/D11-02). The same predicate the
# `record` job applies to `main`, re-run here -- before the stamp commit is
# made -- because this tool is the one writer whose push can MOVE the window
# `record` reads. `<last v* tag>..origin/main` is `record`'s window, and the
# deploy-key tag push bypasses `main-protect-checks` (with `hpo-ledger`, App
# 5094721; decision 0011), so a stamp taken over a
# rowless merge is the one event that can make that merge unreachable: the
# next window starts after the merge, and no later run ever sees it. That is
# not hypothetical -- v6.6.7 closed over 4/4 rowless merges, v6.6.6 over 9/16,
# v6.6.5 over 7/9, and the instrument, asked only what was OVERDUE, read zero
# each time, because at stamp time every merge in the window is minutes old
# and therefore PENDING.
#
# The instrument is `tests/delivery_status.py --require-rows`: the ledger this
# repository already builds, read under `record`'s bar instead of the
# delivery-status lane's. It answers from git (the merge log and the row
# files) and needs no token, so a stamp -- which runs with a deploy key and
# no API credential -- can run it. `--allow-rowless` is the deliberate
# override, in the same shape as `--allow-red`: for a window whose rows are
# owed and knowingly deferred, it prints what it is deferring and stamps.
DISPOSITION_GATE_SCRIPT = "tests/delivery_status.py"


def disposition_gate_argv(last_tag: str | None, python: str = sys.executable,
                          head: str | None = None) -> list[str]:
    argv = [python, DISPOSITION_GATE_SCRIPT, "--require-rows"]
    if last_tag:
        argv += ["--since", last_tag]
    if head:
        argv += ["--head", head]
    return argv


def disposition_gate(last_tag: str | None, runner=None, head: str | None = None) -> tuple[bool, str]:
    """(cleared, what it printed) for the window the tag is about to close.

    `record`'s predicate, asked from git alone: every merged pull request in
    `<last tag>..<head>` carries a disposition (`head` defaults to origin/main;
    the stamp passes the head rule 4 enumerates, so one window is read even
    when a merge lands on origin after the flush). With no tag yet the whole
    of origin/main is asked, which is the same window `record` would have read.
    Any exit other than 0 is a refusal -- the predicate returns 1 for a window
    with an unrowed merge, and a crash is not a pass. A gate that cannot be
    started at all is a refusal too: a stamp nothing checked is the failure
    this exists to stop."""
    run = runner or (lambda argv: subprocess.run(argv, cwd=ROOT, text=True, capture_output=True))
    try:
        proc = run(disposition_gate_argv(last_tag, head=head))
    except OSError as exc:
        return False, f"could not run the disposition check: {exc}"
    output = ((proc.stdout or "") + (proc.stderr or "")).strip()
    return proc.returncode == 0, output or f"exit {proc.returncode}, no output"


def rows_gate_decision(*, cleared: bool, allow_rowless: bool, last_tag: str | None,
                       output: str, rowless: list[tuple[str, str]] | None = None,
                       self_disposing: list[tuple[str, str]] | None = None) -> tuple[bool, str]:
    """(refuse, message): what rule "rows" does with `disposition_gate`'s verdict.

    An uncleared window with no `--allow-rowless` is a refusal; uncleared with
    the override warns, carrying the instrument's own list, and proceeds; a
    cleared window proceeds quietly. It is a function, and `main` dispatches on
    it, so `self_test` can drive the refusal instead of grepping `main` for it:
    a text scan sees the words of a neutered condition, a call sees the
    behaviour. The first pass's two `_r5` checks stayed green while
    `if not args.allow_rowless:` was `if not True:` -- the refusal unreachable,
    `--allow-rowless` and `raise Refuse("rows"` still present in the text, and
    no stamp ever refused (#1303's review).

    `rowless` is what the instrument's output names without a row
    (`parse_rowless`), and `self_disposing` the record-class subset of those.
    A window whose EVERY rowless merge is record-class proceeds, loudly: those
    merges are the record being written, and the exemption is printed so a
    reader sees what was skipped, exactly as `--allow-rowless` prints what it
    defers. An empty `rowless` on an uncleared window refuses as before --
    that is the UNCHECKED shape, and a carve-out that parsed nothing must not
    carve."""
    rowless = rowless or []
    self_disposing = self_disposing or []
    if cleared:
        return False, (f"disposition gate: "
                       f"{output.splitlines()[0] if output.splitlines() else output}")
    if rowless and not [r for r in rowless if r not in self_disposing]:
        named = ", ".join(f"#{pr} ({sha})" for pr, sha in rowless)
        return False, ("disposition gate: every merge in the window without a row is "
                       "record-class -- its own diff touched only the record's own files "
                       "(docs/delivery/*.md, .claude/workflows/carry-*.json, "
                       "docs/plan-*.md), so it is the record being written and is "
                       f"self-disposing: {named}. The instrument said:\n" + output)
    if not allow_rowless:
        return True, ("the window this tag would close holds a merged pull request "
                      "with no disposition. Tagging moves "
                      f"{last_tag or 'the first commit'}..origin/main past it, no later "
                      "window can see it again, and `record` would never report it. Row it "
                      "(the merge commit's body names the pull request), or pass "
                      "--allow-rowless to defer the rows knowingly. Nothing was written; "
                      "the instrument said:\n" + output)
    return False, ("WARNING: stamping over a window with undispositioned merges "
                   f"(--allow-rowless): {output}")


# --- the record-class predicate (the recursion fix) --------------------------
#
# The instrument above refuses every unrowed merge, including the record pull
# request that WRITES the window's rows -- which then stood unrowed in the very
# window it closed, and every stamp paid for the recursion with
# --allow-rowless (v6.7.9, then v6.7.10 for #1749), each time deferring the row
# to the NEXT record pull request, which re-created the debt forever. A merge
# whose own three-dot diff (first parent .. merge commit -- for a pull-request
# merge, exactly `git diff <merge>^1 <merge>`) touched only the record's own
# files IS the record being written, so it is exempt and named, not counted.
#
# THE THREE PATH CLASSES ARE THE WHOLE PREDICATE and each is exact, not a
# prefix: a stray file under docs/delivery that is not a row, a `docs/plan.md`
# with no wave dash, a `carry.json` without the dash -- any of them breaks the
# class, and ANY other path in the diff (one code file beside the delivery row)
# breaks it, which is the null control that keeps this from becoming a blanket
# carve-out. THE PREDICATE FAILS CLOSED: an empty diff, and a diff git will not
# answer for, classify as NOT record-class and keep owing their row.
#
# THE COPY. `tools/policy/policy_lint.mjs` (`RECORD_CLASS_RES`, beside its
# `checkRecord`) carries the same six regexes (three record classes, each in its
# old and its dev/programme home), and its acceptance reads this
# file and refuses when the copies drift. They are duplicated on purpose: node
# and python with no import graph between them, and a shared source file would
# need a new tracked file classified into a measured closure for ten lines.
RECORD_CLASS_RES = (
    re.compile(r"^docs/delivery/[^/]+\.md$"),
    re.compile(r"^dev/programme/delivery/[^/]+\.md$"),
    re.compile(r"^\.claude/workflows/carry-[^/]+\.json$"),
    re.compile(r"^dev/programme/carries/carry-[^/]+\.json$"),
    re.compile(r"^docs/plan-[^/]+\.md$"),
    re.compile(r"^dev/programme/plan-[^/]+\.md$"),
)


def record_class_paths(paths: list[str]) -> bool:
    """True when every changed path is one of the three record classes, and
    there is at least one. Pure over its input, so --self-test drives it with
    no git object."""
    paths = [p for p in (paths or []) if p]
    if not paths:
        return False
    return all(any(rx.match(p) for rx in RECORD_CLASS_RES) for p in paths)


def merge_is_record_class(sha: str, runner=None) -> bool:
    """The git-backed half: a merge's own diff, read from the object database
    with no network. A merge the diff cannot be read for is NOT record-class,
    which leaves it under the ordinary row bar -- the fail-closed direction."""
    run = runner or sh
    try:
        out = run("git", "diff", "--no-renames", "--name-only", f"{sha}^1", sha)
    except subprocess.CalledProcessError:
        return False
    return record_class_paths(out.splitlines())


# The instrument's non-rowed lines: `  {state:<8} #{number} {sha7} {n} commit(s)
# since — {title}`, state pending or overdue -- the two `--require-rows`
# refuses on. `rowed` lines are never printed. The sha is the merge commit's,
# abbreviated, and is what `merge_is_record_class` classifies.
ROWLESS_LINE_RE = re.compile(r"^  (?:pending|overdue)\s+#(\d+)\s+([0-9a-f]+)\s")


def parse_rowless(output: str) -> list[tuple[str, str]]:
    """(pr, sha) per merge the instrument lists without a row, or a refusal.

    A line the instrument prints as a rowless merge that this gate cannot read
    is REFUSED, not read as none: reading it as none would stamp over a merge
    the instrument named -- the exact silent-zero shape `parse_window` refuses
    on, one window over. Lines that are not rowless lines (the verdict line,
    the skip marker, the trailing prose) parse to nothing, which is correct:
    an UNCHECKED window prints no rowless lines and is refused by the decision
    below as before."""
    rows: list[tuple[str, str]] = []
    for line in output.splitlines():
        if not line.startswith("  pending") and not line.startswith("  overdue"):
            continue
        found = ROWLESS_LINE_RE.match(line)
        if not found:
            raise Refuse("rows", f"the disposition instrument printed a rowless-merge "
                                 f"line this gate cannot read: {line!r}. Reading it as "
                                 f"none would stamp over a merge the instrument named.")
        rows.append((found.group(1), found.group(2)))
    return rows


# --- the record flush (rule "flush", R10-FLOW-RECORD-PITCH carry [6]) -------
#
# The record beat batches on a push (record_row.py's batch_due): up to
# BATCH_FLOOR_ROWS - 1 rowless merges wait for a batch, and rule 5 refuses
# every one of them. So before rule 4 reads the window, a stamp whose window
# owes a non-record-class row dispatches nightly.yml -- a dispatch flushes at
# any count and never waits the pitch -- and waits for the record merge: the
# first dispatch opens the record pull request, and once the beat's own guard
# passes it at a green head, one more dispatch merges it (the train's
# --bot-prs sweep, or any later beat, may land it first). Then the checkout
# moves to that main, the notes name the record pull request rule 4 now sees,
# and the stamp waits for the new head's gate, which rule 2 asked of the old
# one. A flush that cannot dispatch, or sees no record merge in time, changes
# nothing: rule 5 refuses as before, carrying the flush's reason. A dry run
# dispatches nothing and says what the stamp would flush. --no-flush skips
# it, and rule 5 decides alone.
NIGHTLY_WORKFLOW_FILE = "nightly.yml"
#: The dispatch body of the flush: lanes=beat runs record-autofix alone. Without
#: it (a hand `gh workflow run nightly.yml --ref main`) every nightly lane runs;
#: the hand form of the flush is `gh workflow run nightly.yml -f lanes=beat`.
RECORD_BEAT_PAYLOAD = {"ref": "main", "inputs": {"lanes": "beat"}}
RECORD_ROW = ROOT / "tools" / "audit" / "seat" / "record_row.py"
#: The fixer contract's 60 s API floor between reads of a waited-on state.
FLUSH_POLL_S = 60
#: Above record-autofix's own `timeout-minutes: 10`, so a dispatch that is
#: still merging is never sent again.
FLUSH_REDISPATCH_S = 900
#: Open, merge, and one retry. Each dispatch is a lanes=beat run (record-autofix
#: alone), titled `Nightly record beat`, which nightly_status never grades.
FLUSH_MAX_DISPATCHES = 3
#: A record head's base-to-merge wait, p90 6129 s over round 10
#: (dev/audit/harnesses/record_batch_measure.py's `wait_s`), with margin.
FLUSH_TIMEOUT_S = 7200
#: The flushed head's ci.yml push gate: `tests/ci_budgets.json`'s
#: `critical_path_minutes` budgets its critical path under an hour, so 90 min
#: holds it with margin.
FLUSH_GATE_TIMEOUT_S = 5400


def owed_rows(last_tag: str | None, gate=None, classify=None) -> list[tuple[str, str]]:
    """(pr, sha7) of each merge rule 5 would refuse on: the instrument's
    rowless merges less the record-class ones it exempts. A cleared window owes
    nothing; a line the gate cannot read refuses, as rule 5 would."""
    cleared, output = (gate or disposition_gate)(last_tag)
    if cleared:
        return []
    classify = classify or merge_is_record_class
    return [(pr, sha7) for pr, sha7 in parse_rowless(output) if not classify(sha7)]


def _api_token() -> str:
    token = os.environ.get("GH_TOKEN", "")
    if not token and shutil.which("gh"):
        token = subprocess.run(["gh", "auth", "token"], text=True,
                               capture_output=True).stdout.strip()
    return token


def dispatch_record_beat(token=_api_token) -> tuple[bool, str]:
    """(sent, detail): one workflow_dispatch of nightly.yml on main."""
    tok = token()
    if not tok:
        return False, "no GH_TOKEN and no gh login to dispatch with"
    request = urllib.request.Request(
        f"{GITHUB_API}/repos/{REPO}/actions/workflows/{NIGHTLY_WORKFLOW_FILE}/dispatches",
        data=json.dumps(RECORD_BEAT_PAYLOAD).encode(), method="POST",
        headers={**rest_headers(tok), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=GATE_TIMEOUT_S) as response:
            return True, f"HTTP {response.status}"
    except Exception as exc:  # a refused dispatch is the flush's reason, never a crash
        return False, f"{type(exc).__name__}: {exc}"


def record_merges_since(pre_main: str, runner=None) -> list[str]:
    """The pull requests of the record-class merges origin/main gained after
    `pre_main`, read off its first-parent line after a fetch."""
    run = runner or sh
    try:
        run("git", "fetch", "origin", "--quiet")
        raw = run("git", "log", "--first-parent", f"--format={WINDOW_FORMAT}",
                  f"{pre_main}..origin/main")
    except subprocess.CalledProcessError:
        return []
    return [pr for sha, _, subject, body in parse_window(raw)
            if merge_is_record_class(sha, runner) and (pr := pr_from_subject(subject, body))]


def record_pr_green(token=_api_token) -> bool:
    """Whether the open record pull request passes the beat's own guard at a
    green head (`record_row.py --automerge-check --require-green`), so that a
    dispatch now merges it."""
    env = {**os.environ, "GH_TOKEN": token()}
    rr = [sys.executable, "-I", str(RECORD_ROW), "--repo", REPO]
    found = subprocess.run([*rr, "--find-open", "--owner", REPO.split("/")[0]],
                           text=True, capture_output=True, env=env)
    n = (found.stdout.strip().splitlines() or ["0"])[-1].strip()
    if found.returncode or not n.isdigit() or n == "0":
        return False
    return subprocess.run([*rr, "--automerge-check", "--require-green", "--pr", n],
                          text=True, capture_output=True, env=env).returncode == 0


#: The ref merge_train.py publishes while a real run is live (`HOLD_REF` there).
TRAIN_HOLD_REF = "refs/heads/train-hold"


def hold_bound_s(workflow: Path | None = None) -> int | None:
    """nightly.yml's `HOLD_MAX_AGE_S`, read off its source so the bound is never
    a second literal; None when the workflow no longer states one."""
    try:
        text = (workflow or ROOT / ".github" / "workflows" / NIGHTLY_WORKFLOW_FILE).read_text()
    except OSError:
        return None
    found = re.search(r"^\s*HOLD_MAX_AGE_S=(\d+)\s*$", text, re.M)
    return int(found.group(1)) if found else None


def train_hold(runner=None, wall=time.time, bound: int | None = None) -> dict | None:
    """The live train hold {sha, age, pid, bound}, or None. Zero REST: `git
    ls-remote` for presence, the fetched commit's committer date for age, its
    message for the pid. Stale is nightly.yml's rule: at or past the bound, or a
    date ahead of this clock (unknowable, never young, #775). A read that fails,
    or a workflow stating no bound, reads as no hold: the flush never refuses on one."""
    run = runner or sh
    bound = hold_bound_s() if bound is None else bound
    try:
        if not run("git", "ls-remote", "origin", TRAIN_HOLD_REF).split() or bound is None:
            return None
        run("git", "fetch", "--quiet", "origin", TRAIN_HOLD_REF)
        sha, stamp, message = run("git", "log", "-1", "--format=%H%n%ct%n%B", "FETCH_HEAD").split("\n", 2)
        age = int(wall()) - int(stamp)
    except (subprocess.CalledProcessError, OSError, ValueError):
        return None
    if not 0 <= age < bound:
        return None
    pid = message.partition("pid=")[2].split()[:1]
    return {"sha": sha, "age": age, "pid": pid[0] if pid and pid[0].isdigit() else "unknown",
            "bound": bound}


def hold_line(hold: dict) -> str:
    return (f"train hold {hold['sha'][:8]} age {hold['age']}s pid {hold['pid']} "
            f"(live below {hold['bound']}s)")


def record_flush(owed: list[tuple[str, str]], pre_main: str, dispatch=dispatch_record_beat,
                 landed=record_merges_since, ready=record_pr_green, sleep=None, clock=None,
                 timeout_s: int = FLUSH_TIMEOUT_S, held=train_hold, say=print) -> tuple[list[str], str]:
    """(record pull requests merged, what happened). Nothing owed dispatches
    nothing; otherwise one dispatch, then a wait for a record merge on main,
    with one more dispatch whenever the open record pull request is ready and
    the last one is FLUSH_REDISPATCH_S old, up to FLUSH_MAX_DISPATCHES.

    A live train hold makes every beat exit `skip-train-hold`, so nothing is
    dispatched while one is live, and a dispatch sent before one appeared (its
    beat saw the hold) is taken back off the count: the dispatch is sent again
    once the hold clears. `held` is the hold collaborator; each appearance,
    change and clearing prints one line, and a still-live hold is named in the
    timeout message. A hold never refuses the flush."""
    if not owed:
        return [], "record flush: nothing owed; nothing dispatched"
    sleep = sleep or time.sleep
    clock = clock or time.monotonic
    named = ", ".join(f"#{pr}" for pr, _ in owed)
    count, last, hold, owe = 0, clock(), held(), False
    deadline = last + timeout_s
    if hold:
        say(f"record flush: {hold_line(hold)} appeared; no dispatch while it is live")
    while True:
        if not hold and (count == 0 or owe):
            owe = False
            sent, why = dispatch()
            if not sent:
                return [], (f"record flush: could not dispatch {NIGHTLY_WORKFLOW_FILE} for "
                            f"{named}: {why}")
            count, last = count + 1, clock()
        merged = landed(pre_main)
        if merged:
            return merged, (f"record flush: record merge(s) #{', #'.join(merged)} landed for "
                            f"{named} after {count} dispatch(es)")
        now = clock()
        if now >= deadline:
            tail = f"; {hold_line(hold)} was still live" if hold else ""
            return [], (f"record flush: no record merge landed within {timeout_s}s of "
                        f"{count} dispatch(es) for {named}{tail}")
        if not hold and count < FLUSH_MAX_DISPATCHES and now - last >= FLUSH_REDISPATCH_S and ready():
            sent, why = dispatch()
            if sent:
                count, last = count + 1, now
        sleep(FLUSH_POLL_S)
        before, hold = hold, held()
        if hold and (not before or hold["sha"] != before["sha"]):
            say(f"record flush: {hold_line(hold)} " + ("changed" if before else "appeared"))
        elif before and not hold:
            say(f"record flush: train hold {before['sha'][:8]} cleared")
        if hold and not before and count > 0:
            count, owe = count - 1, True  # the beat sent before it appeared saw it and skipped


def notes_with_flush(text: str, version: str, prs: list[str]) -> str:
    """`text` with one line naming the flushed record pull requests appended
    to the '## v<version>' section, so rule 4 finds what the flush merged."""
    lines = text.split("\n")
    start = next((i for i, line in enumerate(lines) if line.strip() == f"## v{version}"), None)
    if start is None or not prs:
        return text
    end = next((j for j in range(start + 1, len(lines))
                if lines[j].startswith("## v") or lines[j].startswith("# ")), len(lines))
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    line = ("- Delivery record: the rows the stamp flushed before tagging ("
            + ", ".join(f"#{pr}" for pr in prs) + ").")
    return "\n".join(lines[:end] + ["", line] + lines[end:])


def adopt_main(runner=None) -> str:
    """Move the detached checkout to the origin/main the flush merged into,
    carrying the hand-written notes, and re-assert rule 1 there."""
    run = runner or sh
    run("git", "checkout", "-q", "--detach", "origin/main")
    head = run("git", "rev-parse", "HEAD").strip()
    dirty = [l for l in run("git", "status", "--porcelain").splitlines() if l.strip()]
    if any(not l.endswith("RELEASE_NOTES.md") for l in dirty):
        raise Refuse(1, f"after the record flush the working tree has changes beyond "
                        f"RELEASE_NOTES.md: {dirty}")
    return head


def wait_gate(head: str, gate=tests_gate, sleep=None, clock=None,
              timeout_s: int = FLUSH_GATE_TIMEOUT_S) -> tuple[bool, str]:
    """Rule 2's verdict for `head`, waited for: green, or the last answer once
    no run is in progress or the bound has passed."""
    sleep = sleep or time.sleep
    clock = clock or time.monotonic
    deadline = clock() + timeout_s
    while True:
        green, why = gate(head)
        settled = " concluded " in why and "still in progress" not in why
        if green or settled or clock() >= deadline:
            return green, why
        sleep(FLUSH_POLL_S)


def flush_before_tag(args, last_tag: str | None, nxt: str, head: str, owed_rows=owed_rows,
                     record_flush=record_flush, adopt_main=adopt_main, wait_gate=wait_gate,
                     notes: Path = NOTES) -> tuple[str, str]:
    """(head, why rule 5 may defer): rule "flush" between rule 3 and rule 4.
    The head moves only when a record merge landed; `why` is non-empty only on
    a dry run that would flush, whose rule 5 then reads the owed merges as
    deferred rather than refuse a stamp the real run would flush."""
    owed = [] if args.no_flush else owed_rows(last_tag)
    if not owed:
        return head, ""
    named = ", ".join(f"#{pr}" for pr, _ in owed)
    if args.dry_run:
        return head, (f"dry run: {named} owe(s) a row; the stamp dispatches "
                      f"{NIGHTLY_WORKFLOW_FILE} and waits for the record merge before rule 4")
    merged, message = record_flush(owed, head)
    print(message)
    if not merged:
        return head, ""
    head = adopt_main()
    notes.write_text(notes_with_flush(notes.read_text(), nxt, merged))
    green, why = wait_gate(head)
    if not green:
        if not args.allow_red:
            raise Refuse(2, f"the flushed head's gate: {why} (wait, or --allow-red with the "
                            "cause understood)")
        print(f"WARNING: stamping a flushed main whose gate is not green: {why}")
    return head, ""


def undo_local_stamp(nxt: str, pre_head: str, runner=None, notes: Path = NOTES) -> None:
    """Discard the local stamp commit and tag, keeping the hand-written notes.

    The tree returns to `pre_head` -- the origin/main the stamp was taken on --
    with RELEASE_NOTES.md as the stamper left it before running, uncommitted,
    so a corrected run starts from what rule 1 accepts."""
    runner = runner or sh
    kept = notes.read_bytes()  # bytes, so line endings come back exactly as written
    runner("git", "tag", "-d", f"v{nxt}")
    runner("git", "reset", "-q", "--hard", pre_head)
    notes.write_bytes(kept)


def clean_main_head() -> str:
    """Rule 1, after the fetch: HEAD, which is origin/main, in a tree clean but for the notes."""
    head = sh("git", "rev-parse", "HEAD").strip()
    main = sh("git", "rev-parse", "origin/main").strip()
    if head != main:
        raise Refuse(1, f"HEAD {head[:7]} is not origin/main {main[:7]}; stamps go on main only")
    dirty = [l for l in sh("git", "status", "--porcelain").splitlines() if l.strip()]
    if any(not l.endswith("RELEASE_NOTES.md") for l in dirty):
        raise Refuse(1, f"working tree has changes beyond RELEASE_NOTES.md: {dirty}")
    return head


def tag_names() -> tuple[list[str], list[str]]:
    """(local, origin's) tag names, every shape."""
    remote = sh("git", "ls-remote", "--tags", "--refs", "origin").splitlines()
    return sh("git", "tag", "--list").split(), [l.split("refs/tags/")[1] for l in remote if "refs/tags/" in l]


def commit_with(files: dict[Path, str], parent: str, message: str) -> str:
    """A commit on `parent` whose tree is the parent's with `files` rewritten, made
    beside the checkout: neither HEAD, the index nor a file moves."""
    with tempfile.TemporaryDirectory(prefix="stamp-trial-") as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        sh("git", "read-tree", parent, env=env)
        for path, text in files.items():
            (Path(tmp) / "blob").write_text(text)
            blob = sh("git", "hash-object", "-w", "--no-filters", str(Path(tmp) / "blob")).strip()
            sh("git", "update-index", "--cacheinfo", f"100644,{blob},{path.relative_to(ROOT)}", env=env)
        tree = sh("git", "write-tree", env=env).strip()
    return sh("git", "commit-tree", tree, "-p", parent, "-m", message).strip()


def trial_run(args) -> int:
    """--trial: the tag v<next>-beta.N on a commit of its own, a child of origin/main."""
    current = VERSION_FILE.read_text().strip()
    sh("git", "fetch", "origin", "--quiet", "--tags")
    head = clean_main_head()
    green, why = tests_gate(head)
    if not green:
        raise Refuse(2, f"{why}; a trial version is cut from a green main only")

    local, remote = tag_names()
    nxt, why = next_version(bump_base(current, local + remote), args.bump, None, None)
    if nxt is None:
        raise Refuse(3, why + "; nothing was written")
    trial, why = next_trial(nxt, local + remote)
    if trial is None:
        raise Refuse("trial", why + "; nothing was written")

    notes = NOTES.read_text()
    body = notes_section(notes, trial)
    if not body:
        raise Refuse(4, f"RELEASE_NOTES.md must open with a non-empty '## v{trial}' section")
    stable = last_stamped_tag(local, tag_version)
    if stable is None:
        raise Refuse("trial", "no regular version to go back to")
    start = trial_window_start(stable, local)
    window = parse_window(sh(*window_log_args(start)))
    if not window:
        raise Refuse("trial", f"nothing was merged since {start}")
    why = rule4_problem(window, body, start, trial)
    if why:
        raise Refuse(4, why)

    if json.loads(MANIFEST.read_text()).get("version") != current:
        raise Refuse(6, f"the manifest version is not VERSION {current}; fix by hand first")
    files = {VERSION_FILE: trial + "\n",
             MANIFEST: rewrite_manifest_version(MANIFEST.read_text(), trial),
             CARD_JS: rewrite_card_version(CARD_JS.read_text(), trial)[0],
             NOTES: trial_notes(notes, trial, stable)}
    print(f"trial plan: tag v{trial} on a child of main {head[:7]}; notes since {start}, way back to {stable}; "
          "main, its VERSION and the claim files stay as they are" + (" (pushed)" if args.push else " (not pushed)"))
    if args.dry_run:
        print("dry run: nothing written")
        return 0

    commit = commit_with(files, head, f"v{trial}: trial {args.title}")
    if args.push:
        held = content_held(commit)
        if held:
            raise Refuse("content", "the trial commit would publish a host or a credential; "
                                    "nothing was pushed or tagged: " + "; ".join(held))
        # Origin again, as late as it gets: a regular stamp may have landed since.
        sh("git", "fetch", "origin", "--quiet", "--tags")
        landed = bump_base(sh("git", "show", "origin/main:VERSION").strip(), sum(tag_names(), []))
        if version_tuple(landed) >= version_tuple(nxt):
            raise Refuse("trial", f"v{landed} landed while this trial of {nxt} was being cut; "
                                  "nothing was pushed or tagged")
        try:
            push_via(f"{commit}:refs/tags/v{trial}", args.push_key, args.known_hosts)
        except subprocess.CalledProcessError as exc:
            said = (exc.stderr or "").strip().splitlines() or ["git push failed"]
            raise Refuse("trial", f"the tag v{trial} was not pushed, and none was made here: {said[-1]}") from exc
    sh("git", "tag", f"v{trial}", commit)
    if not args.push:
        print(f"the local tag v{trial} counts as taken; to cut that number with --push, first: git tag -d v{trial}")
    print(f"RESULT trial=v{trial} tag_pushed={'true' if args.push else 'false'}")
    return 0


def publish_stamp(args, nxt: str, head: str, push_via=push_via, refresh_origin=refresh_origin,
                  claims_selfcheck=claims_selfcheck, undo_local_stamp=undo_local_stamp,
                  sh=sh, content_held=content_held) -> int:
    """Everything after the stamp commit and tag exist locally.

    The collaborators are parameters so --self-test can drive this path with
    doubles and never push; their defaults are the real functions, under the
    same names, so main's call is the production path unchanged."""
    # The claims self-check runs first, on every stamp that made a commit and
    # before anything leaves this checkout. A refused commit is discarded here,
    # while it is still local, rather than found by main's push run.
    passed, output = claims_selfcheck()
    if not passed:
        undo_local_stamp(nxt, head)
        raise Refuse("claims", "the stamp commit fails `env_drift.py --claims-only "
                               f"{CLAIMS_SELFCHECK_REF}`, the check main's push run applies; "
                               f"nothing was pushed, the commit and tag v{nxt} were discarded "
                               "and RELEASE_NOTES.md is kept. The check said:\n" + output)
    print(f"claims self-check: {output.splitlines()[-1]}")
    if args.push:
        held = content_held()
        if held:
            undo_local_stamp(nxt, head)
            raise Refuse("content", "the stamp commit would publish a host or a credential; nothing was pushed, "
                                    f"the commit and tag v{nxt} were discarded: " + "; ".join(held))
        # main moves between fetch and push when another session is merging.
        # A rejected push must leave nothing behind: no local tag that would
        # make the retry refuse under rule 3, no stamp commit off main.
        try:
            push_via("HEAD:main", args.push_key, args.known_hosts)
        except subprocess.CalledProcessError as exc:
            sh("git", "tag", "-d", f"v{nxt}")
            sh("git", "reset", "--hard", "origin/main")
            raise Refuse(1, "push to main was rejected (main moved, or the pushing identity was "
                            "refused); the stamp commit and tag were "
                            "discarded -- fetch, rewrite the notes for the new HEAD, run again: "
                            + exc.stderr.strip().splitlines()[-1]) from exc
        if args.push_key is not None:
            warning = refresh_origin()
            if warning:
                print(f"WARNING: {warning}", file=sys.stderr)
        # The tag push is the one step that can fail AFTER the commit is
        # already public, and in some environments it always does: push
        # credentials scoped to branches get 403 on refs/tags while
        # refs/heads succeeds. Raising here left the stamp half-done and
        # quiet -- the version commit on main, the tag local only, and so
        # no GitHub Release at all, because release.yml triggers on the tag
        # push. v6.3.10 and v6.3.11 both went missing exactly that way
        # before anyone thought to look at the releases page.
        #
        # So this failure is reported rather than raised, and the caller is
        # pointed at the recovery release.yml already documents for the
        # branch-scoped case: dispatch it with the tag name and it creates
        # the tag at the commit it runs on. Nothing is rolled back -- the
        # commit belongs on main either way, and rule 3 refuses a second
        # stamp of a version that is already there.
        try:
            push_via(f"v{nxt}", args.push_key, args.known_hosts)
        except subprocess.CalledProcessError as exc:
            why = (exc.stderr or "").strip().splitlines()
            print(f"RESULT stamped=v{nxt} tag_pushed=false")
            print(f"WARNING: v{nxt} is committed on main but its tag was NOT pushed: "
                  + (why[-1] if why else "git push failed"), file=sys.stderr)
            print(f"         There is no GitHub Release yet. Dispatch the Release "
                  f"workflow with tag=v{nxt} at this commit -- it creates the tag "
                  f"itself -- or push refs/tags/v{nxt} from a checkout whose "
                  f"credentials allow it.", file=sys.stderr)
            return 3
    print(f"RESULT stamped=v{nxt} tag_pushed={'true' if args.push else 'false'}")
    return 0


# --- the stamp ---------------------------------------------------------------

def stamp_message(nxt: str, title: str) -> str:
    """The stamp commit's message: the subject alone. No attribution trailer of any
    kind -- app_push's ref_privacy refuses a push whose commit carries one
    (R10-FLY-NO-FOOTERS), which is why this is a function --self-test can drive."""
    return f"v{nxt}: stamp {title}"


#: The ref a running stamp publishes (`STAMP_HOLD_REF` in merge_train.py): the
#: train waits on it before a merge attempt, so main does not move under the gate.
STAMP_HOLD_REF = "refs/heads/stamp-hold"


@contextlib.contextmanager
def stamp_hold(armed: bool, key: str | None = None, known_hosts: str | None = None, push=None, runner=None):
    """Hold main while a pushing stamp runs: a commit made NOW (its committer date
    is the hold's age, which the train reads) is force-pushed to STAMP_HOLD_REF
    and deleted on exit, a refusal included. A refused take or release is a
    warning, never a stop: the hold guards the train's merges, and the train
    takes over a hold past its own age bound. `armed` False (no --push, a dry
    run) touches nothing."""
    if not armed:
        yield
        return
    push, runner = push or push_via, runner or sh
    try:
        tree = runner("git", "rev-parse", "HEAD^{tree}").strip()
        commit = runner("git", "commit-tree", tree, "-p", "HEAD", "-m", f"stamp hold pid={os.getpid()}").strip()
        push(f"+{commit}:{STAMP_HOLD_REF}", key, known_hosts)
        print(f"STAMP HOLD {STAMP_HOLD_REF} {commit[:8]}: the train waits")
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"WARNING: stamp hold not taken ({exc}); the train is not held", file=sys.stderr)
    try:
        yield
    finally:
        try:
            push(f":{STAMP_HOLD_REF}", key, known_hosts)
        except (subprocess.CalledProcessError, OSError) as exc:
            print(f"WARNING: {STAMP_HOLD_REF} not released ({exc}); the train takes it over when it is "
                  "old enough, or delete it by hand", file=sys.stderr)


def gate_check_ref(ref: str, run=None, **read) -> int:
    """--gate-check's entry: the ref resolved by git (`run`, default `sh`), then `gate_check`."""
    return gate_check((run or sh)("git", "rev-parse", ref).strip(), **read)


def main(argv: "list[str] | None" = None, check=gate_check_ref) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bump", choices=("patch", "minor", "major"),
                    help="patch or minor; major refuses, pointing at --round-close (decision 0016)")
    ap.add_argument("--round-close", type=int, metavar="N",
                    help="close audit round N: stamp N.0.0; N must be above the current major "
                         "and equal the roster's round, and takes no --bump")
    ap.add_argument("--trial", action="store_true",
                    help="cut a trial version v<next>-beta.N from a green main; main itself does not move")
    ap.add_argument("--title", help="what shipped, for the commit subject and the claim files")
    ap.add_argument("--push", action="store_true", help="push the commit and the tag to origin")
    ap.add_argument("--push-key", metavar="PATH",
                    help="with --push: push over this deploy key to the SSH URL, never to origin")
    ap.add_argument("--known-hosts", metavar="PATH", default=DEFAULT_KNOWN_HOSTS,
                    help="the pinned GitHub host key file for --push-key (default: %(default)s)")
    ap.add_argument("--dry-run", action="store_true",
                    help="run rules 1-6, the register generator on a temporary copy, print the plan; write nothing, so no commit and no claims check")
    ap.add_argument("--allow-red", action="store_true", help="stamp even though HEAD's gate is not green")
    ap.add_argument("--allow-rowless", action="store_true",
                    help="stamp even though the window the tag closes holds a merge with no "
                         "disposition row; the instrument's own list is printed as the warning")
    ap.add_argument("--no-flush", action="store_true",
                    help="do not dispatch the record beat for a window that owes rows; rule 5 "
                         "decides alone")
    ap.add_argument("--gate-check", nargs="?", const="HEAD", metavar="SHA",
                    help="print PRODUCT and MACHINERY of each ci.yml push run at SHA (default HEAD); "
                         "writes nothing, takes no other flag")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.gate_check is not None:
        return check(args.gate_check)
    if not (args.bump or args.round_close is not None) or not args.title:
        ap.error("--bump or --round-close, and --title, are required (or --self-test)")
    if args.trial and (args.round_close is not None or args.allow_red):
        ap.error("--trial takes --bump patch|minor and a green main: no --round-close, no --allow-red")
    why = title_refusal(args.title)
    if why:
        raise Refuse("title", why + " would publish this host; nothing was written")
    if args.push_key is not None and not args.push:
        ap.error("--push-key only means something with --push")
    if args.push_key is not None:
        problem = push_key_problem(args.push_key, args.known_hosts)
        if problem:
            raise Refuse("push-key", problem + "; nothing was written, and origin is not a fallback")

    if args.trial:
        return trial_run(args)
    with stamp_hold(args.push and not args.dry_run, args.push_key, args.known_hosts):
        return stamp_run(args)


def stamp_run(args) -> int:
    """Rules 1-6 and the commit, tag and push: everything `main` runs under the stamp hold."""
    # Rule 3's version, decided before anything is fetched: a --bump major, or a
    # round the roster or VERSION contradicts, refuses at once (decision 0016).
    # Rule 1 then proves this checkout -- its VERSION and roster -- is origin/main.
    current = VERSION_FILE.read_text().strip()
    roster_round = roster_round_at(ROOT) if args.round_close is not None else None
    nxt, why = next_version(current, args.bump, args.round_close, roster_round)
    if nxt is None:
        raise Refuse(3, why + "; nothing was written")

    # Rule 1: a fetched, clean checkout of origin/main.
    sh("git", "fetch", "origin", "--quiet", "--tags")
    head = clean_main_head()

    # Rule 2: HEAD's unscoped PRODUCT is green, read through gh or through REST.
    # One verdict, one refusal, one override, whichever source answered.
    green, why = tests_gate(head)
    if not green:
        if not args.allow_red:
            raise Refuse(2, why + " (wait, or --allow-red with the cause understood)")
        print(f"WARNING: stamping a main whose gate is not green: {why}")

    # Rule 3: the next version is new, and above every tag. The bump starts
    # from the highest of VERSION and the tags just fetched (`bump_base`), so
    # a hand tag above VERSION is stepped past rather than proposed again;
    # the exists and above-every-tag refusals stay as the backstop.
    tags, remote = ([t for t in names if TAG_RE.match(t)] for names in tag_names())
    base = bump_base(current, tags + remote)
    nxt, why = next_version(base, args.bump, args.round_close, roster_round)
    if nxt is None:
        raise Refuse(3, why + "; nothing was written")
    if f"v{nxt}" in tags or f"v{nxt}" in remote:
        raise Refuse(3, f"tag v{nxt} already exists")
    top = max((version_tuple(t) for t in tags + remote), default=(0, 0, 0))
    if version_tuple(nxt) <= top:
        raise Refuse(3, f"next version {nxt} is not above the highest tag {'.'.join(map(str, top))}")
    # Rules "flush", 4 and 5 read the window from the last STAMP, not the
    # newest tag: a hand tag passed over merges no notes section covered.
    last_tag = last_stamped_tag(tags, tag_version)

    # Rule "flush": a window owing a row the batching record beat holds back
    # is flushed before rule 4 reads it (`flush_before_tag`).
    head, deferred = flush_before_tag(args, last_tag, nxt, head)

    # Rule 4: the notes section exists and covers every merged PR.
    body = notes_section(NOTES.read_text(), nxt)
    if not body:
        raise Refuse(4, f"RELEASE_NOTES.md must open with a non-empty '## v{nxt}' section")
    window = parse_window(sh(*window_log_args(last_tag))) if last_tag else []
    why = rule4_problem(window, body, last_tag or "the first commit", nxt)
    if why:
        raise Refuse(4, why)

    # Rule 5: the window this tag closes holds no merged pull request without
    # a disposition. Rules 1-4 ask whether the NOTES are ready; this asks
    # about the WINDOW. `<last v* tag>..origin/main` is the window `record`
    # reads, and the tag push below bypasses `main-protect-checks` (with
    # `hpo-ledger`, App 5094721; decision 0011), so this run
    # is the one writer that can carry a rowless merge out of every future
    # window at once (#1301/D11-02: three consecutive stamps did, while the
    # instrument, asked only what was OVERDUE, read zero). `record`'s own
    # predicate is re-applied here, before anything is written, so the refusal
    # costs a stamp rather than a permanent hole in the ledger. It reads git
    # and the row files and needs no token, so it runs under --dry-run too --
    # a dry run says whether the stamp would be refused, which is most of what
    # a dry run is for.
    cleared, why = disposition_gate(last_tag, head=head)
    # The record-class partition. The instrument's rowless merges are parsed
    # from its own output, cross-checked against rule 4's window (both read the
    # same first-parent line, so a number or sha one names and the other does
    # not is a drift between enumerations, and the stamp refuses rather than
    # classify from either), then each is classified against its own three-dot
    # diff. `rowless` stays empty on a cleared window, on an empty rule-4
    # window (no tag yet: there is nothing to cross-check against, so no
    # carve), and when nothing parsed -- all three leave the ordinary refusal
    # and --allow-rowless exactly as they were.
    rowless = parse_rowless(why) if (not cleared and window) else []
    if rowless:
        window_prs = prs_from_window(window)
        for pr, sha7 in rowless:
            if pr not in window_prs:
                raise Refuse("rows", f"the disposition instrument lists #{pr} without a "
                                     f"row, but rule 4's window does not name that pull "
                                     f"request; the two enumerations disagree, so the "
                                     f"stamp refuses rather than classify from either")
            if not any(row[0].startswith(sha7) for row in window):
                raise Refuse("rows", f"the disposition instrument lists #{pr} at merge "
                                     f"{sha7}, which no commit in rule 4's window names; "
                                     f"the two enumerations disagree, so the stamp "
                                     f"refuses rather than classify from either")
    self_disposing = [(pr, sha7) for pr, sha7 in rowless
                      if merge_is_record_class(sha7)]
    if deferred:
        print(deferred)
    refuse, message = rows_gate_decision(cleared=cleared,
                                         allow_rowless=args.allow_rowless or bool(deferred),
                                         last_tag=last_tag, output=why,
                                         rowless=rowless,
                                         self_disposing=self_disposing)
    if refuse:
        raise Refuse("rows", message)
    print(message)

    # Rule 6: the manifest agrees with VERSION before we move both.
    manifest = json.loads(MANIFEST.read_text())
    if manifest.get("version") != current:
        raise Refuse(6, f"manifest version {manifest.get('version')} != VERSION {current}; fix by hand first")

    card_before = CARD_JS.read_text()
    card_match = re.search(r'const CARD_VERSION = "(\d+\.\d+\.\d+)";', card_before)
    if not card_match:
        raise Refuse(6, "could not read CARD_VERSION from the bundled card")
    card_current = card_match.group(1)

    plan = [
        f"VERSION {current} -> {nxt}",
        f"manifest version -> {nxt}",
        f"CARD_VERSION {card_current} -> {nxt}",
    ]
    claim_edits = []
    for path in CLAIM_FILES:
        try:
            _, restored, stale = restore_suspended(path.read_text())
            new, old, deleted = rewrite_claims(path.read_text(), nxt, args.title)
        except ValueError as exc:
            raise Refuse("claims", f"{path.relative_to(ROOT)}: {exc}")
        if old != current:
            print(f"WARNING: {path.name} was stamped {old}, not {current}; restamping anyway")
        claim_edits.append((path, new))
        plan.append(f"{path.relative_to(ROOT)}: claims-for {old} -> {nxt}, {deleted} claim(s) deleted")
        if restored or stale:
            plan.append(f"{path.relative_to(ROOT)}: {len(restored)} suspended may-drift "
                        f"entr{'y' if len(restored) == 1 else 'ies'} restored verbatim "
                        f"({', '.join(restored) or 'none'}); {len(stale)} stale suspension "
                        f"note(s) dropped ({', '.join(stale) or 'none'})")
    plan.append(f"{REGISTER_DIR.relative_to(ROOT)}: re-recorded from the stamped tree "
                f"by {REGISTER_GENERATOR.name}")
    plan.append(f"commit 'v{nxt}: stamp {args.title}' and tag v{nxt}" + (" (pushed)" if args.push else " (not pushed)"))
    print("stamp plan:")
    for p in plan:
        print(f"  - {p}")
    if args.dry_run:
        card_new, _ = rewrite_card_version(card_before, nxt)
        dry_run_register(nxt, card_new, claim_edits)
        print("dry run: the register generator ran on a temporary copy; nothing written")
        return 0

    VERSION_FILE.write_text(nxt + "\n")
    MANIFEST.write_text(rewrite_manifest_version(MANIFEST.read_text(), nxt))
    card_text, _ = rewrite_card_version(card_before, nxt)
    CARD_JS.write_text(card_text)
    for path, new in claim_edits:
        path.write_text(new)
    try:
        regenerate_register()
    except Refuse:
        # Nothing is committed yet, so a failed regeneration is one checkout
        # away from the pre-stamp tree: put back every file this stamp wrote
        # (the generator may have left a partial write of its own) and keep the
        # hand-written notes, so a corrected run starts from what rule 1
        # accepts.
        sh("git", "checkout", "--", str(VERSION_FILE), str(MANIFEST), str(CARD_JS),
           *map(str, CLAIM_FILES), *map(str, REGISTER_FILES))
        raise
    sh("git", "add", str(VERSION_FILE), str(MANIFEST), str(CARD_JS), str(NOTES),
       *map(str, CLAIM_FILES), *map(str, REGISTER_FILES))
    sh("git", "commit", "-q", "-m", stamp_message(nxt, args.title))
    sh("git", "tag", f"v{nxt}")
    return publish_stamp(args, nxt, head)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refuse as e:
        print(e, file=sys.stderr)
        sys.exit(2)
