#!/usr/bin/env python3
"""Shared roster parsing and wave logic for the record tools.

    import roster_lib  # from tools/audit/seat/; the record tools import it
    python3 tools/audit/seat/roster_lib.py --self-test

This module is the one place the roster schema is read, and the one owner of
which roster a tool reads (`roster_path`). The wave recurrence and the
critical path follow `dev/audit/rounds/round9/fixplan/gen.py` (its depth map and
`longest_chain()`). The open-group rule is this module's own: a group is OPEN
while `resume.stage not in CLOSED_STAGES`. An after-edge stops constraining once
its group's stage is in RELEASING_STAGES (`gates`). `roster_path`,
`show_roster` and `critical_path_groups` shell out (to git); nothing touches
the network, and the roster reaches a tool as a parsed dict.

Roster shape (dev/audit/rounds/round9/fixplan/gen.py writes it):
  {"groups": [{"group", "lane", "issues", "fixes", "wave", "after", "brief",
               "fixerModel", "reviewerModel", "owner_gate", "source",
               "resume": {...}, ...}], "repo", "session", ...}
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import topic_grammar  # noqa: E402  the one composition of a ref name from a group id

# ------------------------------------------------------------- the stage set
#
# ONE registry, so the roster's stage vocabulary cannot drift between the
# writer that accepts a word and the readers that act on it. The class this
# closes (dev/audit/rca/R10-N-vocabulary-drift.md): `in-review` was written by
# `roster_edit` while `roster_sync` had no rule for it, and `XS` was appended
# while the duration model had no such size, so `replan.build_plan` raised
# KeyError with no gate to see it. A word is legal only if it is in this tuple;
# `roster_edit` refuses anything else and `roster_sync` imports the views.
#
# `kind` says what may MOVE the word:
#   derivable   the reconciler may set or rewrite it from a repository read;
#   live-claim  a seat's claim that the work is live; the reconciler may CLOSE
#               it (a merge makes it `done`) but never rewrite it while the
#               pull request is open;
#   done        closed: a settled record, read and not rewritten;
#   disposition a human disposition; no read overwrites it. `carries-open` is
#               also written by the tools: `closing_stage` for `done` while a
#               carry is pending, `roster_edit.hold_done` and
#               `roster_sync.hold_open` for a group that would orphan an open
#               issue; `roster_edit.close_discharged` clears it once no carry is
#               pending.
STAGE_KIND = (
    ("not-started", "derivable"),
    ("planned", "derivable"),
    ("queued", "derivable"),
    # The two design steps (decision 0014): a designer or design reviewer is
    # working the group. Derivable, not a live claim: no pull request exists
    # at either, so no read rewrites them, and the planner's LIVE view stays
    # its own four words.
    ("design", "derivable"),
    ("design-review", "derivable"),
    ("in-progress", "derivable"),
    ("in-flight", "derivable"),
    ("fixing", "derivable"),
    ("handoff", "derivable"),
    ("review", "live-claim"),
    ("in-review", "live-claim"),
    ("done", "done"),
    ("rca-done", "done"),
    ("deferred", "disposition"),
    ("refused", "disposition"),
    ("refuted", "disposition"),
    ("absorbed", "disposition"),
    ("carries-open", "disposition"),
)
#: Every classified word, in the registry's order: the writer's vocabulary.
STAGES = tuple(w for w, _ in STAGE_KIND)
#: The words a repository read may touch -- every kind but a disposition. This
#: is the reconciler's guard: a stage outside it is left alone and printed.
DERIVABLE = tuple(w for w, k in STAGE_KIND if k != "disposition")
#: The live claims: a measurement may close one, never rewrite it.
LIVE_CLAIM = tuple(w for w, k in STAGE_KIND if k == "live-claim")
#: The done stages: the work merged. A group is closed by any of CLOSED_STAGES
#: below, not these alone; a stage outside CLOSED_STAGES keeps the group open.
DONE_STAGES = tuple(w for w, k in STAGE_KIND if k == "done")
#: The stages that end a group's work: the done ones, `absorbed`, whose work
#: lives in its fold destination, and the two dispositions that decide the work
#: will not be done, `refused` and `deferred`. `is_open` and the carry
#: destination check read this set. The after-edge closure (`gates`) reads
#: RELEASING_STAGES instead: there `deferred` still gates and `refuted` does not.
#: Each stays a disposition (roster_sync never rewrites it), so DONE_STAGES keeps
#: meaning "merged". `refuted` stays open: it names a finding, not a group's work.
FINISHED_STAGES = DONE_STAGES + ("absorbed",)
CLOSED_STAGES = FINISHED_STAGES + ("refused", "deferred")
#: A group's `kind` vocabulary, beside the stage registry by the same
#: vocabulary-drift rule: every value the r10 and r11 rosters carry at
#: handoff/audit-r11-roster 36859d8ea8 (21 words; 3 r10 groups carry none).
#: The 21 include each one code
#: reads (`owner-step` here, `bug` and `hotfix` in scorecard.py, `doc` in
#: tools/plan/replan.py). `set-field kind` writes no other word.
KINDS = ("arch", "bug", "chore", "defect", "doc", "docs", "feature", "fix",
         "hotfix", "improvement", "instrument", "owner", "owner-step", "policy",
         "product", "production", "rca", "record", "refactor", "study",
         "tooling")
#: Human dispositions: no read overwrites one. The tools also write and clear
#: `carries-open` (see the `disposition` kind above).
DISPOSITION = tuple(w for w, k in STAGE_KIND if k == "disposition")
#: The stages in which a group's work is under way, for the planner's live
#: fraction: each live claim, plus the working states `in-progress` (which the
#: reconciler records) and `fixing`. These four are exactly the tuple
#: `tools/plan/replan.py` carries as `LIVE_STAGES`, so that module converging on
#: this view changes no figure; `handoff` and `in-flight` stay out because the
#: planner never priced
#: them live, and widening the fraction is its owner's measurement.
LIVE = ("in-progress", "fixing") + LIVE_CLAIM

# --------------------------------------------------------------- the size model
#
# The size vocabulary is the duration model's own keys; there is no second list
# to drift. A size with no measured hours makes `tools/plan/replan.py` raise a
# PlanError naming it. `tools/plan/` is INERT in tests/closure.py, except
# replan.py and durations.json: state_docs.py's self-test reads both.
DURATIONS = "tools/plan/durations.json"


class SchemaError(Exception):
    """A tree whose size model is missing or unreadable. A refusal, never a
    guessed vocabulary: `fixer.md`'s invalid input refuses, it does not guess."""


def read_durations(root=".") -> dict:
    """The measured size model at `root`: the tree whose roster is being
    written, so the vocabulary checked is the one the planner will read."""
    try:
        return json.loads((Path(root) / DURATIONS).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SchemaError(f"{DURATIONS} under {Path(root).resolve()} is "
                          f"unreadable: {e}")


def sizes(durations: dict) -> tuple:
    """The size vocabulary: the keys of the model's `sizes_hours` table."""
    try:
        return tuple(durations["sizes_hours"])
    except (KeyError, TypeError) as e:
        raise SchemaError(f"{DURATIONS} carries no sizes_hours table: {e}")

#: A group's owner-stated price (R10-HOTFIX-PLAN-OWNER-PRICE): minutes the
#: owner ruled for the group, and the text of the ruling. The planner reads
#: them (`replan.group_hours`), the editor writes them (`roster_edit set-price`),
#: and both ask `owner_price_why` -- one definition of a writable price.
OWNER_PRICE_MINUTES = "owner_price_minutes"
OWNER_PRICE_CITE = "owner_price_cite"


def owner_price_why(minutes, cite) -> str | None:
    """Why (`minutes`, `cite`) is not an owner-stated price, or None. A price
    is a positive number of minutes (a bool is no number) beside a non-blank
    citation text: a price nobody can trace to the owner is a fabricated
    measurement."""
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) \
            or not minutes > 0 or minutes == float("inf"):
        return f"an owner price is a positive number of minutes, not {minutes!r}"
    if not isinstance(cite, str) or not cite.strip():
        return "an owner price needs a citation text naming the owner's words"
    return None


def owner_price(group: dict) -> tuple[float, str] | None:
    """(minutes, citation) of a group's owner-stated price, None when it has
    none. One field without the other, or an invalid pair, is a SchemaError:
    a half-written price is never read as no price."""
    m, c = group.get(OWNER_PRICE_MINUTES), group.get(OWNER_PRICE_CITE)
    if m is None and c is None:
        return None
    why = owner_price_why(m, c)
    if why:
        raise SchemaError(f"{group.get('group')}: {why}")
    return float(m), c.strip()


# WHICH ROSTER -- the one owner (R10-TICK b, d). Every seat tool that reads or
# edits a roster asks `roster_path()`; none carries a path of its own. A round's
# roster is `dev/programme/rosters/wave-r<N>-groups.json`, the programme-record
# directory tests/layout.json reserves for rosters -- NOT `.claude/workflows/`,
# where the basename `wave-*-groups.json` is scanned as a LIVE web-fix-wave
# roster by `brief_lint.mjs` and `check-wave-script.mjs`, whose vocabulary the
# orchestrator's rosters do not use. The default is the NEWEST round present,
# compared as an integer (`wave-r10` sorts before `wave-r9` as text); a
# `--roster-path` override wins; no roster at all refuses loudly. A constant
# path is what kept every tool on the closed round-9 roster after round 10's
# landed beside it: `git show <r10 ref>:<r9 path>` still succeeds there, since
# the round-10 tree carries the round-9 file too.
ROSTERS_DIR = "dev/programme/rosters"
_ROSTER_NAME = re.compile(r"\Awave-r(\d+)-groups\.json\Z")
#: Where a roster lands once its pull request merges, and the fallback reader.
MAIN_REF = "origin/main"
# THE DEFAULT READER REF (O17, tvofi 2026-10-18) is `default_roster_ref`, no
# longer a constant: the round's roster branch, where the orchestrator's edits
# live between landings on main. A constant `origin/main` left the tick and
# the state docs reading four stale stages and missing one group while the
# branch was 21 commits ahead.


class RosterNotFound(Exception):
    """No roster where one was asked for: a refusal, never a silent fallback
    to some other round's roster."""


def roster_round(path: str) -> int:
    """The round number a roster path names (`.../wave-r10-groups.json` -> 10)."""
    m = _ROSTER_NAME.match(path.rsplit("/", 1)[-1])
    if not m:
        raise RosterNotFound(f"{path!r} is not a wave-r<N>-groups.json roster")
    return int(m.group(1))


#: The shape of a group id where prose names one (a `Carry:` destination, an
#: "absorbed into <G>" note), unanchored for its readers to anchor. It is a first segment
#: of letters then a digit, then dash segments of letters and digits, each maybe
#: dotted (`R9-F1.10`). Every dashed group id of every roster under
#: dev/programme/rosters/ and dev/archive/rosters/ has it (R11-CARRY-PREDICT
#: carry 7), `R11-SEAM-store-cells` and `R8-I1a` included, which the upper-case
#: form routed nowhere; a prose word like `CI-only` has no digit and stays prose.
GROUP_NAME = r"[A-Z]+[0-9][A-Z0-9]*(?:-[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)+"


_GROUP_ROUND = re.compile(r"\AR(\d+)-")


def group_round(name: str) -> int | None:
    """The round a group id names (`R11-PRE-X` -> 11); None for an id with no
    round prefix. The one rule by which a group belongs to a round's plan."""
    m = _GROUP_ROUND.match(name)
    return int(m.group(1)) if m else None


def next_round_groups(roster: dict, round_n: int) -> dict:
    """{id: entry} of the groups that belong to a round after `round_n`: its
    pre-finder groups, its intake group, the groups deferred to it. A plan of
    round `round_n` neither draws nor counts them (owner, 2026-11-13)."""
    return {n: g for n, g in groups_of(roster).items()
            if (r := group_round(n)) is not None and r > round_n}


def round_roster(roster: dict, round_n: int) -> dict:
    """`roster` without the groups of a round after `round_n`."""
    later = next_round_groups(roster, round_n)
    return {**roster, "groups": [g for g in roster.get("groups", [])
                                 if g["group"] not in later]}


def newest_roster(names) -> str | None:
    """Of the paths or basenames given, the roster with the highest round, as
    a `ROSTERS_DIR` path; None when none of them is a roster."""
    found = [(int(m.group(1)), m.group(0)) for n in names
             if (m := _ROSTER_NAME.match(str(n).rsplit("/", 1)[-1]))]
    return f"{ROSTERS_DIR}/{max(found)[1]}" if found else None


def _git(repo: str, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          text=True, input=stdin)


def blob_at(repo: str, ref: str, path: str) -> tuple[bool | None, str]:
    """Whether `path` is a file in `ref`'s tree: `(True, "")`, `(False, "")`
    when nothing is at that path, `(None, why)` when git cannot say.

    Read with `git ls-tree`, which reads the trees on the way to `path` and
    never the blob, so absent (an empty listing) and unreadable (git's own
    failure) are different answers. `cat-file -e` fails alike for an absent
    path and an unreadable blob, and `rev-parse --verify --quiet` exits 1
    alike for an absent path and an unreadable tree on the way to it (#2883).
    A present blob git cannot read is True here; its reader reports that.
    """
    r = _git(repo, "ls-tree", "-z", "--full-tree", ref, "--", path)
    if r.returncode:
        return None, (f"cannot read {path} at {ref}: "
                      f"{(r.stderr or r.stdout).strip()[:140]}")
    for entry in filter(None, r.stdout.split("\0")):
        meta, _, name = entry.partition("\t")
        if name == path:
            kind = meta.split()[1]
            return (True, "") if kind == "blob" else (
                None, f"{path} at {ref} is a {kind}, not a file")
    return False, ""


def roster_path(repo: str = ".", ref: str | None = None,
                override: str | None = None) -> str:
    """THE answer to "which roster", relative to the repository root.

    `override` (a tool's `--roster-path`) wins, once it is shown to exist.
    Otherwise the newest `ROSTERS_DIR/wave-r<N>-groups.json` -- in the tree of
    `ref` when one is given (read with `git ls-tree`, so a ref need not be
    checked out), else on disk under `repo`, the checkout. A missing override
    and an absent roster both raise RosterNotFound.
    """
    if override:
        there, why = (blob_at(repo, ref, override) if ref
                      else ((Path(repo) / override).is_file(), ""))
        if not there:
            raise RosterNotFound(why or f"--roster-path {override} is not a "
                                 f"file at {ref or Path(repo).resolve()}")
        return override
    if ref:
        r = _git(repo, "ls-tree", "--name-only", ref, ROSTERS_DIR + "/")
        if r.returncode:
            raise RosterNotFound(f"cannot list {ROSTERS_DIR}/ at {ref} in "
                                 f"{repo}: {(r.stderr or r.stdout).strip()[:200]}")
        names, where = r.stdout.split(), f"{ref} in {repo}"
    else:
        d = Path(repo) / ROSTERS_DIR
        names = sorted(p.name for p in d.iterdir()) if d.is_dir() else []
        where = str(Path(repo).resolve())
    path = newest_roster(names)
    if path is None:
        raise RosterNotFound(f"no {ROSTERS_DIR}/wave-r<N>-groups.json at "
                             f"{where}; pass --roster-path or --roster-ref")
    return path


# ------------------------------------------------------------- derived "done"
# A group reads done only if every carry is answered and at least one is marked
# `[implemented: <sha>]`. An implemented carry counts when its commit is on main
# and touches one of the group's `files`; a dismissed one by its reason; a moved
# one by what the last group it was moved to says of it (`_unsettled`). Anything
# else reads open. Rosters before round DERIVED_DONE_ROUND predate the marks and are read
# as written.
DERIVED_DONE_ROUND = 13
#: The key a read roster carries on each merged group that does not read done:
#: why. `derive_done` sets it, `discharged` reads it, no file holds it.
UNPROVEN = "unproven"


def no_history(repo: str, ref: str = MAIN_REF) -> str:
    """Why the clone at `repo` cannot say which commits are on `ref`, or ""."""
    if _git(repo, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}").returncode:
        return f"there is no {ref} here"
    if _git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        return "this clone is shallow (git fetch --unshallow origin)"
    return ""


def _touched(repo: str, shas, ref: str = MAIN_REF) -> dict:
    """sha -> the files its commit changed, or why it proves nothing (a text).
    Git is asked once for all of them. A merge on `ref`'s first-parent line
    brought its whole side in, so it is read against its first parent; any other
    merge (main merged into a branch) counts only what differs from every
    parent."""
    shas = sorted(shas)
    if not shas:
        return {}
    why = no_history(repo, ref)
    if why:
        return dict.fromkeys(shas, why)
    ask = "".join(f"{s}^{{commit}}\n" for s in shas)
    full = dict(zip(shas, _git(repo, "cat-file", "--batch-check=%(objectname)",
                               stdin=ask).stdout.splitlines()))
    parents = {c: up for c, *up in map(str.split, _git(
        repo, "rev-list", "--parents", ref).stdout.splitlines())}
    line, at = set(), next(iter(parents), None)  # rev-list prints the tip first
    while at in parents:
        line.add(at)
        at = next(iter(parents[at]), None)
    ask = {c: " ".join([c, *parents[c][:1]]) if c in line else c
           for c in full.values() if c in parents}
    r = _git(repo, "diff-tree", "--stdin", "--root", "-c", "--name-only", "-r",
             stdin="".join(f"{a}\n" for a in ask.values()))
    files: dict = {c: [] for c in ask}
    for ln in r.stdout.splitlines():
        if ln in files:
            at = ln
        else:
            files[at].append(ln)
    return {s: f"{s} is not on {ref}" if c not in ask
            else f"cannot read what {s} changed" if r.returncode else files[c]
            for s, c in full.items()}


def _proof_why(group: dict, sha: str, got) -> "str | None":
    """Why an `implemented: sha` mark does not prove `group`, or None when it
    does; `got` is `_touched`'s answer for the sha."""
    if isinstance(got, str):
        return got
    if not any(n == f or n.startswith(f.rstrip("/") + "/")
               for n in got for f in group.get("files") or []):
        return f"{sha} touches none of the group's files"
    return None


def mark_unproven(repo: str, group: dict, sha: str) -> bool:
    """Whether an `implemented: sha` mark is known not to prove `group`; False
    where that cannot be said."""
    if no_history(repo):
        return False
    got = _touched(repo, [sha])[sha] if SHA_RE.match(sha) else "not a commit sha"
    return _proof_why(group, sha, got) is not None


def _implemented(groups) -> set:
    """Every commit sha the carries of `groups` are marked implemented by."""
    marks = (carry_mark(c) or ("", "") for g in groups for c in g.get("carry") or [])
    return {sha for kind, sha in marks if kind == "implemented" and SHA_RE.match(sha)}


def _unsettled(text: str, gid: str, groups: dict, seen: set) -> "str | None":
    """Why a carry of `text` moved to `gid` is not settled, or None when it is.
    A copy at `gid` is a carry whose text equals `text` or ends in ": " and it;
    words after it, or a citation, make no copy. An implemented copy settles.
    Otherwise every copy is dismissed with a reason, whatever `gid`'s stage, or
    pending where `gid` can still receive a carry, or moved on to a group where
    the same holds. A move in a circle settles nothing."""
    if gid in seen:
        return f"its moves come back to {gid}"
    if gid not in groups:
        return f"{gid} is not a group of this roster"
    whys = []
    for d in groups[gid].get("carry") or []:
        held = carry_text(str(d))
        if held != text and not held.endswith(": " + text):
            continue
        kind, arg = carry_mark(d) or ("", "")
        if kind == "implemented":
            return None
        if kind == "moved":
            whys.append(_unsettled(text, arg, groups, seen | {gid}))
        elif kind and arg.strip() or not kind and carry_receivable(groups[gid]):
            whys.append(None)
        else:
            whys.append(f"it is pending at {gid}, which cannot receive a carry")
    if not whys:
        return f"{gid} holds no carry with its text"
    return next((w for w in whys if w), None)


def done_why(group: dict, repo: str, ref: str = MAIN_REF, groups: "dict | None" = None,
             touched: "dict | None" = None) -> "str | None":
    """Why `group` does not read done, or None when it does: the one rule.
    `groups` (id -> entry) is where a moved carry's destination is looked up;
    `touched` is `_touched` of the marks, when the caller has asked for many."""
    if touched is None:
        touched = _touched(repo, _implemented([group]), ref)
    proven = False
    for i, c in enumerate(group.get("carry") or []):
        kind, arg = carry_mark(c) or ("unmarked", "")
        if kind == "implemented":
            why = _proof_why(group, arg, touched.get(arg, f"{arg!r} is not a commit sha"))
            if why:
                return f"carry {i}: {why}"
            proven = True
        elif kind == "moved":
            why = _unsettled(carry_text(c), arg, groups or {}, {group.get("group")})
            if why:
                return f"carry {i} is moved to {arg}, and {why}"
        elif not arg.strip():
            return f"carry {i} is {kind}"
    return None if proven else "no carry names a commit"


def _derived_round(roster: dict, path: str) -> int:
    """The round of the roster read from `path`: the one its name states, else (a
    copy under another name) the one most of its group ids name; 0 for neither."""
    m = _ROSTER_NAME.match(str(path).rsplit("/", 1)[-1])
    if m:
        return int(m.group(1))
    named = [n for g in roster["groups"]
             if isinstance(g, dict) and (n := group_round(str(g.get("group"))))]
    return max(set(named), key=named.count, default=0)


def derive_done(roster: dict, repo: str, path: str) -> list:
    """Set each unproven `done` of `roster` (read from `path`) to `carries-open`,
    in place; (group, why) of each one set. Every merged group that does not read
    done, `carries-open` ones included, carries the reason under UNPROVEN."""
    if not isinstance(roster, dict) or not isinstance(roster.get("groups"), list) \
            or _derived_round(roster, path) < DERIVED_DONE_ROUND:
        return []
    if _git(repo, "rev-parse", "-q", "--verify", MAIN_REF).returncode:
        repo = str(Path(__file__).resolve().parent)  # a copy outside the clone: this tool's
    groups = {g.get("group"): g for g in roster["groups"] if isinstance(g, dict)}
    merged = [g for g in roster["groups"] if isinstance(g, dict)
              and (g.get("resume") or {}).get("stage") in DONE_STAGES + ("carries-open",)]
    shas = _implemented(merged)
    if shas and (why := no_history(repo)):
        print(f"roster: done could not be checked, every merged group reads open: {why}",
              file=sys.stderr)
    touched, out = _touched(repo, shas), []
    for g in merged:
        g.pop(UNPROVEN, None)
        if why := done_why(g, repo, groups=groups, touched=touched):
            g[UNPROVEN] = why
            if g["resume"]["stage"] in DONE_STAGES:
                g["resume"]["stage"] = "carries-open"
                out.append((g.get("group"), why))
    return out


def parse_roster(text: str, repo: str, path: str) -> dict:
    """The roster `text` read from `path` of the clone at `repo`, its done stages
    derived: what every reader of a roster's text calls."""
    roster = json.loads(text)
    derive_done(roster, repo, path)
    return roster


def load_roster_file(path: str) -> dict:
    return parse_roster(Path(path).read_text(encoding="utf-8"),
                        str(Path(path).resolve().parent), path)


def show_roster(repo: str, ref: str, path: str | None = None) -> dict:
    """The roster at <ref> of <repo>: `git show <ref>:<roster_path()>`.

    `path` is the `--roster-path` override; without it the newest roster in
    the ref's tree is read. A path the ref does not carry refuses loudly.
    """
    path = roster_path(repo, ref, path)
    r = _git(repo, "show", f"{ref}:{path}")
    if r.returncode:
        raise RosterNotFound(f"no roster at {ref}:{path} in {repo}: "
                             f"{(r.stderr or r.stdout).strip()[:200]}")
    return parse_roster(r.stdout, repo, path)


# A brief opens with an attribution header ("tvofi, 2026-10-04 (...): ") before
# its first sentence. The one-line description strips it when present.
_ATTRIBUTION = re.compile(r"\A\s*[A-Za-z][\w .-]{0,40},\s*\d{4}-\d{2}-\d{2}"
                          r"(?:\s*\([^)]*\))?\s*[:.]\s*")


def round_branch(path: str) -> str:
    """The branch a round's roster edits ride to main on:
    `handoff/audit-r<N>-roster`, round-10's roster pull request's own."""
    return f"handoff/audit-r{roster_round(path)}-roster"


def git_in(repo: str):
    """A `git(argv) -> (returncode, output)` runner in `repo`, the shape
    `default_roster_ref` takes so a caller with its own (stubbed) git can
    pass that instead."""
    def run(argv):
        r = _git(repo, *argv)
        return r.returncode, r.stdout + r.stderr
    return run


def round_ref(git) -> str | None:
    """`origin/handoff/audit-r<N>-roster`, N the newest round at `MAIN_REF`;
    None when no roster is readable there. Names the ref; never checks it."""
    code, o = git(["ls-tree", "--name-only", MAIN_REF, ROSTERS_DIR + "/"])
    path = None if code else newest_roster(o.split())
    return None if path is None else "origin/" + round_branch(path)


def default_roster_ref(git) -> tuple[str, str]:
    """`(ref, note)`: the ref a reader reads the roster at when none is given.

    `origin/handoff/audit-r<N>-roster`, N the newest round at `MAIN_REF`,
    when this clone has that remote-tracking ref; else `MAIN_REF`. The note
    is empty when the answer is current and otherwise says why it may not be.
    Either the branch is absent here (so main, which lags the round's edits, is
    read), or main carries roster changes the branch has not merged (a fix
    pull request that edited the roster directly). Printing it is the caller's
    job: ci_priority.py, ci_pause.py, outside_intake.py and
    cancel_superseded.py take the ref alone, so they can read a stale roster
    silently.
    """
    ref = round_ref(git)
    if ref is None:
        return MAIN_REF, f"no roster readable at {MAIN_REF}; reading {MAIN_REF}"
    if git(["rev-parse", "--verify", "--quiet", ref + "^{commit}"])[0]:
        return MAIN_REF, (f"{ref} is absent in this clone (fetch it); reading "
                          f"{MAIN_REF}, which lags the round's roster edits")
    if git(["diff", "--quiet", f"{ref}...{MAIN_REF}", "--", ROSTERS_DIR + "/"])[0]:
        return ref, (f"WARNING: {MAIN_REF} carries roster changes {ref} has "
                     "not merged; merge main into it")
    return ref, ""


def reader_ref(repo: str, ref: str | None) -> str:
    """A reader's `--roster-ref`: the one given, else `default_roster_ref`'s
    answer in `repo`, its note printed to stderr."""
    if ref:
        return ref
    ref, note = default_roster_ref(git_in(repo))
    if note:
        print(f"roster_lib: {note}", file=sys.stderr)
    return ref


# NO ROUND IS NAMED IN A DEFAULT (owner ruling 2026-11-22). A tool's default
# that names a round reads that round forever: replan's literal round-10
# roster ref kept the round-11 plan page on a stale roster. Which roster is
# `roster_path`'s, which ref `default_roster_ref`'s. `round_literal_defaults`
# refuses, in tools/**/*.py, a round literal (`audit-r<N>`, `wave-r<N>`,
# `round<N>`) in a DEFAULT SHAPE. Those shapes are: an argparse `default=`/`help=`, a parameter
# default, a parameter reassigned (`if not ref: ref = ...`), an `or` / `.get`
# / conditional fallback, a module-level UPPER constant, or a docstring line
# saying "default". Fixtures and dated records stay legal: a function whose
# name says self-test, a file under a `round<N>/` directory (that round's own
# instruments), and ROUND_RECORDS, keyed on (file, constant), each a fixed
# record of the round it names. The key does not reach another constant.
_ROUND_LITERAL = re.compile(r"(?<![A-Za-z0-9])(?:audit-r|wave-r|round)\d+(?![0-9])")
_FIXTURE_FN = re.compile(r"self_?test", re.I)
_ROUND_DIR = re.compile(r"\Around\d+\Z")
ROUND_RECORDS = frozenset({
    ("tools/audit/seat/roster_lib.py", "CARRY_CUTOVER"),   # round 10's carry cut-over commit
    ("tools/release/stamp.py", "REGISTER_DIR"),            # the D6 register round 4 built
    ("tools/merge/ledger_merge.py", "D6_REGISTER"),        # the same register, its merge arm
    ("tools/policy/agreement_py.py", "SEARCH"),            # round 4's and 6's D11 libraries
    ("tools/pr/gh_comment.py", "REAL_NEGATIVES"),          # bodies really posted, verbatim
    ("tools/audit/classes/n_step_grid.py", "STEP_GRID"),   # the class's round-11 D14 harness
    ("tools/audit/classes/n_swallowed_failure.py", "D1"),  # the class's round-11 D1 sweep
    ("tools/ci/shards.py", "READERS"),                    # a reader's path in round 4's directory
})


def round_literal_hits(rel: str, src: str) -> list:
    """`rel:line: <shape>: <literal>` for each round literal in a default shape
    of the Python source `src` (path `rel`); [] for a fixture or a record."""
    import ast
    if any(_ROUND_DIR.match(part) for part in rel.split("/")[:-1]):
        return []
    out = []

    def lits(node):
        return [m.group(0) for n in ast.walk(node)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
                for m in _ROUND_LITERAL.finditer(n.value)]

    def hit(node, shape):
        out.extend(f"{rel}:{node.lineno}: {shape}: {lit}" for lit in lits(node))

    def visit(n, params, top):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if _FIXTURE_FN.search(n.name):
                return
            a = n.args
            for d in a.defaults + [x for x in a.kw_defaults if x is not None]:
                hit(d, "parameter default")
            params = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
            top = False
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(n, clean=False)
            for i, line in enumerate((doc or "").splitlines()):
                if "default" in line.lower():
                    out.extend(f"{rel}:{n.body[0].lineno + i}: docstring default: {m.group(0)}"
                               for m in _ROUND_LITERAL.finditer(line))
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name == "add_argument":
                for k in n.keywords:
                    if k.arg in ("default", "help"):
                        hit(k.value, f"argparse {k.arg}")
            if name == "get" and len(n.args) >= 2:
                hit(n.args[1], ".get fallback")
        if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or):
            hit(n.values[-1], "or fallback")
        if isinstance(n, ast.IfExp):
            hit(n.body, "conditional fallback")
            hit(n.orelse, "conditional fallback")
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            names = {t.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
                     if isinstance(t, ast.Name)}
            if names & params:
                hit(n.value, "parameter fallback")
            if top and n.value is not None and any(
                    x.isupper() and (rel, x) not in ROUND_RECORDS for x in names):
                hit(n.value, "module constant")
        for c in ast.iter_child_nodes(n):
            visit(c, params, top and not isinstance(n, ast.ClassDef))

    visit(ast.parse(src), set(), True)
    return out


def round_literal_defaults(ref: str = "HEAD", repo=None) -> list:
    """Every `round_literal_hits` line in `tools/**/*.py` at `ref` of `repo`
    (this checkout), read from git's object store as `tmp_paths.py --check`
    reads it: no working-tree file is opened, so no INERT read is recorded
    against a test that runs this self-test. Raises RuntimeError when git
    cannot list or read `ref`."""
    repo = str(repo or _ROOT)
    ls = _git(repo, "ls-tree", "-r", "--name-only", ref, "--", "tools")
    if ls.returncode:
        raise RuntimeError(f"cannot list tools/ at {ref}: {ls.stderr.strip()[:200]}")
    names = sorted(n for n in ls.stdout.splitlines() if n.endswith(".py"))
    cat = subprocess.run(["git", "-C", repo, "cat-file", "--batch"],
                         input="".join(f"{ref}:{n}\n" for n in names).encode(),
                         capture_output=True)
    if cat.returncode:
        raise RuntimeError(f"cannot read tools/ at {ref}: {cat.stderr.decode()[:200]}")
    out, buf, at = [], cat.stdout, 0
    for name in names:
        head_end = buf.index(b"\n", at)
        size = int(buf[at:head_end].split()[2])
        out += round_literal_hits(name, buf[head_end + 1:head_end + 1 + size].decode("utf-8"))
        at = head_end + 1 + size + 1
    return out


def roster_shape(roster) -> str:
    """Why `roster` is not a roster ("" when it is one).

    JSON that parses is not yet a source this module can read. Every reader
    below indexes `groups` and each entry's `group`. So a list, a `groups`
    that is not one, or an entry without a string `group` is an unreadable
    source. It is UNAVAILABLE to a caller that must tell it from a measurement
    (#2883), and not an empty roster. A missing `groups` key is still an
    empty roster: `groups_of` has always read that as no groups, and a
    roster of none is a measurement.
    """
    if not isinstance(roster, dict):
        return f"not a JSON object ({type(roster).__name__})"
    groups = roster.get("groups", [])
    if not isinstance(groups, list):
        return f"`groups` is a {type(groups).__name__}, not a list"
    for i, g in enumerate(groups):
        if not isinstance(g, dict):
            return f"groups[{i}] is a {type(g).__name__}, not an object"
        if not isinstance(g.get("group"), str):
            return f"groups[{i}] carries no string `group`"
    return ""


def groups_of(roster: dict) -> dict:
    """group id -> entry, preserving roster order."""
    return {g["group"]: g for g in roster.get("groups", [])}


def is_open(group: dict) -> bool:
    return (group.get("resume") or {}).get("stage") not in CLOSED_STAGES


def open_groups(roster: dict) -> dict:
    return {k: g for k, g in groups_of(roster).items() if is_open(g)}


def finder_gate(group: dict) -> bool | None:
    """A group's `gates_finders`: whether the round's finders wait for it
    (roster_edit set-field writes it); None when it is absent or no boolean."""
    v = group.get("gates_finders")
    return v if isinstance(v, bool) else None


def architect_groups(roster: dict) -> tuple[list, list]:
    """(the open groups the finders do not wait for, those of them unmarked).
    What is still open when the finders finish is P3's input (tvofi,
    2026-11-15), so an unmarked group is listed, never read as gating: a group
    read as gating would drop out of the architect's plan unseen."""
    listed = [k for k, g in open_groups(roster).items() if finder_gate(g) is not True]
    return listed, [k for k in listed if finder_gate(groups_of(roster)[k]) is None]


def unfinished_groups(roster: dict) -> dict:
    """Every group whose work did not finish: `open_groups` plus the `refused`
    and `deferred` ones it drops. The closeout run reads this set, because a
    ruled or postponed group naming a still-open `resume.host` keeps the round
    open (`closeout_exempt`)."""
    return {k: g for k, g in groups_of(roster).items()
            if (g.get("resume") or {}).get("stage") not in FINISHED_STAGES}


#: The group that cuts the round's closing stamp; a group after it is post-closure.
CLOSE_STAMP_MARK = "STAMP-ROUND-MAJOR"
POST_CLOSE_STEP_RE = re.compile(r"after the .*\b(stamp|closeout)\b", re.I)
#: A disposition that ends a group's claim on the round: a ruling closed it.
#: `deferred` and `carries-open` still owe work and are not in it.
RULED_STAGES = ("refused", "refuted")
#: The stages in which a group's `after`-edge no longer gates a dependent: the
#: finished ones, and the ruled ones, whose work never lands (owner ruling,
#: mandate 6715477401). `deferred` is not here: postponed is not done, so a
#: dependent stays held behind it.
RELEASING_STAGES = FINISHED_STAGES + RULED_STAGES


def gates(group: dict) -> bool:
    """True when `group` holds back a group that is `after` it."""
    return (group.get("resume") or {}).get("stage") not in RELEASING_STAGES


def held_behind_deferred(G: dict) -> dict:
    """{open group: the deferred group it waits on}: a group whose `after`
    names a `deferred` group, or a group held in turn, stays unscheduled until
    the deferral is lifted. The edge to a refused or refuted group is released
    (`gates`)."""
    held: dict = {}
    grew = True
    while grew:
        grew = False
        for n, g in G.items():
            if n in held or not is_open(g):
                continue
            for a in g.get("after") or []:
                if a not in G:
                    continue
                if (G[a].get("resume") or {}).get("stage") == "deferred":
                    held[n] = a
                elif a in held and gates(G[a]):
                    held[n] = held[a]
                else:
                    continue
                grew = True
                break
    return held


def post_closure_groups(G: dict, open_: set) -> set:
    """Open groups that run after the round's closing stamp: an owner-step
    whose next step is "after the ... stamp", a group whose `after` names the
    closing-stamp group, and every group after one of those. The one owner of
    the rule: the planner and the closeout instrument both read it."""
    post = {n for n in open_
            if (G[n].get("kind") == "owner-step"
                and POST_CLOSE_STEP_RE.search(str((G[n].get("resume") or {}).get("next_step") or "")))
            or any(CLOSE_STAMP_MARK in a for a in G[n].get("after") or [])}
    grew = True
    while grew:
        grew = False
        for n in open_ - post:
            if any(a in post for a in G[n].get("after") or []):
                post.add(n)
                grew = True
    return post


def closeout_exempt(roster: dict) -> tuple:
    """(groups, issues) the round's closeout run does not wait for: the open
    post-closure groups and the issues wired to them, and every group whose
    stage is a ruled disposition (`RULED_STAGES`) unless its `resume.host`
    names a group still open. The roster keeps a ruled group open by design."""
    G, open_ = groups_of(roster), set(unfinished_groups(roster))
    post = post_closure_groups(G, open_)
    ruled = {n for n in open_
             if (G[n].get("resume") or {}).get("stage") in RULED_STAGES
             and (G[n]["resume"].get("host") not in open_)}
    return post | ruled, {i for n in post for i in G[n].get("issues") or []}


def run_refusing(tool: str, main, argv=None) -> int:
    """`main(argv)`, a missing roster printed as the one `<tool>: REFUSED ...`
    line and exit 2, never a traceback: the shared refusal of every reader
    (carry_audit's own contract)."""
    try:
        return main(argv)
    except RosterNotFound as e:
        print(f"{tool}: REFUSED {e}")
        return 2


def missing_ref_probe(script: str) -> tuple[int, int, bool]:
    """(rc, REFUSED lines, traceback seen) of `script` run against a roster ref
    that does not exist: the self-test row every roster reader owes."""
    r = subprocess.run([sys.executable, "-I", script, "--roster-ref",
                        "origin/no-such-ref-xyz"], capture_output=True, text=True)
    out = r.stdout + r.stderr
    return r.returncode, out.count("REFUSED"), "Traceback" in out


#: Owner-gate classes. A gate is `owner` when it says "owner decision" and has
#: neither a mandate word nor a covered prefix (0013); every other non-blank gate
#: is `covered`. The gate's meaning is the roster schema's, so the tick calls
#: this and holds no pattern of its own.
_GATE_COVERED = re.compile(r"\bmandate[ds]?\b|\A\s*(?:code-owned|policy|budget):", re.I)
#: A gate stating a decision still to be taken (today only "owner decision after the probe").
_GATE_OWNER = re.compile(r"\bowner decision\b", re.I)


def gate_kind(text) -> str | None:
    """None for no gate. `owner` for one saying "owner decision" with no mandate
    word or covered prefix; `covered` for every other non-blank text."""
    if not isinstance(text, str) or not text.strip():
        return None
    if _GATE_OWNER.search(text) and not _GATE_COVERED.search(text):
        return "owner"
    return "covered"


# ------------------------------------------------------------ the carry ledger
#
# #2733's first invariant: a carry not yet implemented routes to a group that
# is not done. ONE predicate (`pending_carries`) says which carries a group
# still owes; `roster_edit.py set-stage`, `roster_sync.py`'s merge transition
# and `carry_audit.py roster` all read it. So the writer that closes a group,
# the reconciler that closes it on a merge and the audit that reports a
# stranded carry cannot disagree.
#
# A carry is discharged by a mark `roster_edit.py mark-carry` appends to its
# text, `[implemented: <sha>]`, `[moved: <GROUP>]` or `[dismissed: <reason>]`.
# `implemented` records that the sha is on main; it is not a verification.
CARRY_MARKS = ("implemented", "moved", "dismissed")
_CARRY_MARK = re.compile(r" \[(implemented|moved|dismissed): ([^\]\n]+)\]\Z")
#: The stages in which a group can no longer receive or discharge a carry.
CARRY_CLOSED = CLOSED_STAGES
#: The stages a carry may not be routed TO (R10-CARRY-SINK-BARRIER, tvofi
#: 2026-11-10): every CARRY_CLOSED stage, plus `carries-open`, whose pull
#: request merged so no seat is left to build a carry parked there, and
#: `refuted`, which names a finding, not work. Not CARRY_CLOSED itself: a
#: carries-open group still holds and discharges the carries it owes.
CARRY_DEST_CLOSED = CARRY_CLOSED + ("carries-open", "refuted")


def carry_receivable(group: dict) -> bool:
    """THE carry-destination test: a group a carry may be routed or moved to.
    Its stage is outside CARRY_DEST_CLOSED, and it is no receiver-only sink:
    a group with no pull request, issue or fix and a recorded `files` list
    that is empty owns no seam to build the carry in. A brief does not count:
    every group has one (append-group requires it), a sink's included. A group
    with no `files` key has an unrecorded seam, not an empty one.
    carry_audit.py's destination check and roster_edit.py's append-carry,
    mark-carry moved and absorb --into all read it."""
    res = group.get("resume") or {}
    sink = (group.get("files") == [] and not res.get("pr")
            and not group.get("issues") and not group.get("fixes"))
    return res.get("stage") not in CARRY_DEST_CLOSED and not sink
#: THE CUT-OVER, per roster path: a carry that sat on a closed group at this
#: roster-branch commit is LEGACY and is never reported. So the invariant
#: starts at the cut-over with no blanket migration and nothing marked
#: implemented by default (#2733's design, carry 10(a)). A roster with no entry
#: has no legacy carries. Changing the cut-over is a change to this line.
CARRY_CUTOVER = {
    f"{ROSTERS_DIR}/wave-r10-groups.json":
        "a4c9fa3d629017fb1a0e5394bbae79cdbdfa4f9b",
}


def carry_mark(text: str) -> tuple[str, str] | None:
    """(kind, value) of the mark ending `text`, or None when it carries none."""
    m = _CARRY_MARK.search(text) if isinstance(text, str) else None
    return (m.group(1), m.group(2)) if m else None


def carry_text(text: str) -> str:
    """`text` without the marks that end it (a replaced mark stays before the new)."""
    while _CARRY_MARK.search(text):
        text = _CARRY_MARK.sub("", text)
    return text


def legacy_carries(cutover_roster: dict | None) -> dict:
    """group -> the carry texts it held while closed at the cut-over."""
    return {g["group"]: frozenset(c for c in g.get("carry") or []
                                  if isinstance(c, str))
            for g in (cutover_roster or {}).get("groups", [])
            if (g.get("resume") or {}).get("stage") in CARRY_CLOSED}


def read_legacy(repo: str, path: str) -> dict:
    """The legacy carries of the roster at `path`, read at its cut-over commit
    in `repo`; {} for a roster with no cut-over. A cut-over the clone cannot
    read raises RosterNotFound: unknowable is a refusal, never 'no legacy',
    which would report every old carry as stranded."""
    sha = CARRY_CUTOVER.get(path)
    return legacy_carries(show_roster(repo, sha, path)) if sha else {}


def pending_carries(group: dict, legacy: dict) -> list:
    """Indices of the carries `group` still owes: unmarked and not legacy."""
    held = legacy.get(group.get("group"), frozenset())
    return [i for i, c in enumerate(group.get("carry") or [])
            if carry_mark(c) is None and c not in held]


def closing_stage(group: dict, stage: str, legacy: dict) -> tuple[str, list]:
    """The stage to write when `stage` is asked for, and the pending carries
    that decided it: `done` over a pending carry is written `carries-open`,
    which keeps the group in replan and dispatch. Never a refusal (#2733)."""
    if stage != "done":
        return stage, []
    pending = pending_carries(group, legacy)
    return ("carries-open" if pending else "done"), pending


#: A commit sha as the roster records one (7 to 40 hex); roster_edit.py writes by it.
SHA_RE = re.compile(r"\A[0-9a-f]{7,40}\Z")


def discharged(group: dict, legacy: dict) -> bool:
    """A `carries-open` group whose merge is recorded and that owes no carry:
    every carry is marked (implemented, moved or dismissed) or legacy.

    Its own deliverable merged -- `closing_stage` writes `carries-open` only
    where `done` was asked, and `resume.commit` is that merge -- and the carries
    it held are on main or live in their destinations. So no fixer work is
    left: the planner counts it closed (tvofi 2026-11-07, proposal 1). The
    roster stage is NOT rewritten by this predicate: a group the merge held
    because it owns an open issue nothing else owns (`roster_sync.hold_open`)
    still owes that record step, and `set-stage done` stays its writer. A
    group not yet merged (`not-started`, `in-progress`, ...) is never
    discharged, whatever its carries say: its own brief is undone. Nor is one
    `done_why` found unproven when the roster was read (UNPROVEN)."""
    resume = group.get("resume") or {}
    return (resume.get("stage") == "carries-open"
            and isinstance(resume.get("commit"), str)
            and bool(SHA_RE.match(resume["commit"]))
            and UNPROVEN not in group
            and not pending_carries(group, legacy))


def stranded(roster: dict, legacy: dict) -> list:
    """(group, stage, index, text) of every pending carry on a closed group."""
    out = []
    for g in roster.get("groups", []):
        stage = (g.get("resume") or {}).get("stage")
        if stage in CARRY_CLOSED:
            out += [(g["group"], stage, i, g["carry"][i])
                    for i in pending_carries(g, legacy)]
    return out


def depth_of(roster: dict) -> dict:
    """Wave (dependency depth) per group, for every group, closed ones included.

    gen.py's recurrence: depth = 1 + max(depth of the after-edges that still
    gate), 1 for none. An edge to a group that no longer gates drops out
    (`gates`). A cycle is refused (gen.py refuses it at generation time; a
    hand-edited roster must not hang here).
    """
    G = groups_of(roster)
    memo: dict = {}

    def d(k, stack):
        if k in memo:
            return memo[k]
        if k in stack:
            raise ValueError(f"roster cycle through {k}: {stack + (k,)}")
        g = G.get(k)
        if g is None:
            raise ValueError(f"after-edge names no group: {k}")
        oa = [a for a in g.get("after") or [] if gates(G[a])]
        memo[k] = 1 + max((d(a, stack + (k,)) for a in oa), default=0)
        return memo[k]

    return {k: d(k, ()) for k in G}


def critical_path(roster: dict) -> list:
    """The longest after-edge chain through the OPEN groups, gen.py's
    longest_chain() restricted to them. Returns group ids, source first."""
    G = open_groups(roster)
    best: dict = {}
    order = sorted(G, key=lambda k: depth_of(roster)[k])
    for n in order:
        deps = [a for a in G[n].get("after") or [] if a in G and gates(G[a])]
        prev = max(deps, key=lambda a: best[a][0], default=None)
        best[n] = (1 + (best[prev][0] if prev else 0),
                   (best[prev][1] if prev else []) + [n])
    if not best:
        return []
    return max(best.values(), key=lambda x: x[0])[1]


def waves_of(roster: dict) -> dict:
    """wave number -> [group ids], roster order within a wave."""
    depth = depth_of(roster)
    out: dict = {}
    for k in groups_of(roster):
        out.setdefault(depth[k], []).append(k)
    return out


def one_line_brief(group: dict, limit: int = 160) -> str:
    """The brief's first sentence, attribution header stripped, pipe-safe.

    The attribution ("tvofi, 2026-10-04 (...): ") is scaffolding a seat reads
    in context; the one-line row keeps the work description only. A sentence
    longer than `limit` is cut with an ellipsis.
    """
    text = (group.get("brief") or "").strip()
    # A brief written as a markdown document opens with a heading marker. The
    # row is plain text, so the marker goes, and the heading line is the
    # description: its next lines are the body, which joined on would run the
    # title into the first loose line.
    if re.match(r"\s*#{1,6}[ \t]", text):
        text = re.sub(r"\A\s*#{1,6}[ \t]*", "", text).split("\n", 1)[0]
    # An opening list marker ("1. ", "2) ", "- ") is not a sentence end: left
    # in, the cut below ends the description at the marker.
    text = re.sub(r"\A\s*(?:\d+[.)]|[-*])[ \t]+", "", text)
    text = re.sub(r"\s*\n\s*", " ", text)
    text = _ATTRIBUTION.sub("", text)
    cut = re.split(r"(?<=\.)\s", text, maxsplit=1)[0]
    cut = cut.replace("|", "/")
    if len(cut) > limit:
        cut = cut[: limit - 3].rstrip() + "..."
    return cut


# ------------------------------------------------- the branch-to-group lookup
#
# A merged pull request's head branch answers for the roster group its work
# rode, so the record beat can suffix its `dev/programme/delivery/<N>.md` row with the
# group id. This is the ONE derivation of that mapping; the record-autofix
# generator (record_row.py) imports it rather than re-deriving it (#1948's
# product carrying its own consumer).

def branch_of(group: dict) -> str:
    """The branch a group's work rides: `resume.branch`, else
    `handoff/<topic>`, the topic `topic_grammar.ref_topic` composes from the id."""
    return ((group.get("resume") or {}).get("branch")
            or "handoff/" + topic_grammar.ref_topic(group.get("group")))


#: The sizes whose fixer waits for an approved design (decision 0014).
DESIGN_SIZES = ("L", "XL")


def needs_design(group: dict) -> bool:
    """Whether the group is eligible for the designer and design reviewer: size
    L or XL. A group with an approved design, pre-study or prototype already on
    record is exempt at the dispatch (`cloud_dispatch --design-exempt`), where the
    orchestrator states the reason; the roster carries no such marker."""
    return group.get("size") in DESIGN_SIZES


def consumers_of(roster: dict, group_id: str) -> list[str]:
    """The live groups a `Carry:` from `group_id` may name (finding-propagation.md):
    the groups after it and the groups sharing a file in `files`, in one roster order.
    It never names the group itself or a group whose stage is in `CARRY_CLOSED`."""
    groups = groups_of(roster)
    me = groups.get(group_id) or {}
    mine = set(me.get("files") or [])
    return [n for n, g in groups.items()
            if n != group_id and (g.get("resume") or {}).get("stage") not in CARRY_CLOSED
            and (group_id in (g.get("after") or []) or mine & set(g.get("files") or []))]


def brief_lines(roster: dict, group_id: str) -> list[str]:
    """The two generated lines a fixer's brief and `prepr.sh` print (Carry 4, tvofi 2026-11-01
    card 2): the live consumer groups, the only valid `Carry:` targets, and the finding's
    class-enumeration command (the group's optional `enumeration` field). A group with
    neither yields no lines, so its brief stays byte-identical."""
    out = []
    live = consumers_of(roster, group_id)
    if live:
        out.append(f"Valid `Carry:` targets (live consumers of {group_id}: groups after it or sharing its files): "
                   + ", ".join(live))
    enum = ((groups_of(roster).get(group_id) or {}).get("enumeration") or "").strip()
    if enum:
        out.append(f"Class-enumeration command (step 8 of the fixer's contract; run it and disposition every seam it returns): {enum}")
    return out


def group_model(group: dict | None, role: str) -> tuple[str | None, str]:
    """The model the roster rules for `role` (`fixer`, `reviewer`) of `group`, and the field
    it was read from, or (None, ""). The order: the `model` table's `<role>` key, else a string
    `model` as the fixer's (R10-REPLAY-OPEN-LOG holds `"model": "sonnet"`), else the legacy
    `<role>Model` field. cloud_dispatch.py, review_strength.py and plan_table.py read through it;
    tools/plan/group_costs.py reads `model` itself."""
    group = group or {}
    model = group.get("model")
    for field, val in ((f"model.{role}", model.get(role) if isinstance(model, dict) else None),
                       ("model", model if role == "fixer" and isinstance(model, str) else None),
                       (f"{role}Model", group.get(f"{role}Model"))):
        if isinstance(val, str) and val:
            return val, field
    return None, ""


def norm_group(s: str) -> str:
    """A roster group id or branch tail normalized for comparison:
    lowercased with ``_`` written as ``-``. `group_for_branch` and the
    critical-path reader both match on this rule, so a hand-edited case or an
    underscore in either file cannot silently stop a group matching."""
    return s.replace("_", "-").lower()


def group_for_branch(roster: dict, branch: str) -> str | None:
    """The roster group id `branch` answers for, or None.

    Two passes. First an exact `resume.branch` match (the roster's own
    record of where the group's work rides). Then the branch's LAST path
    segment, normalized (lowercased, `_` -> `-`), against each group id
    normalized the same way: `fix/r9-fr-4` answers for `R9-FR-4` without the
    roster having to name every branch spelling a seat used. Equality, never
    a prefix -- `fix/r9-fr-1` must not answer for `R9-FR-10`. None for a
    branch no group claims: the caller rows it in the neutral phrasing. A
    phase branch `<group>-pN` (handoff/r10-x-p2) answers for its group when
    no group is itself named `<group>-pN`.
    """
    if not branch:
        return None
    for g in roster.get("groups", []):
        if branch_of(g) == branch:
            return g.get("group")
    tail = norm_group(branch.rstrip("/").rsplit("/", 1)[-1])
    for g in roster.get("groups", []):
        gid = norm_group(str(g.get("group") or ""))
        if gid and gid == tail:
            return g.get("group")
    phase = re.sub(r"-p\d+\Z", "", tail)
    if phase != tail:  # handoff/<group>-pN: a phase branch of the group
        for g in roster.get("groups", []):
            if norm_group(str(g.get("group") or "")) == phase:
                return g.get("group")
    return None


#: A group's `source`: where its work came from. Two values are read. OUTSIDE is
#: an accepted submission by a user outside the project (`outside_intake.py`
#: lists them). `user` is what roster_edit.py's `user-production-bug` hotfix rule
#: requires. `set-source` writes a word of SOURCES; absent means the programme's
#: own audit or owner work.
OUTSIDE = "outside"
#: `source` values (intake, P268): "outside" is a contribution from outside the
#: project; "user" an item the owner or an end user submitted (a report or a
#: request, not a hotfix by itself); "audit" and "programme" are our own.
SOURCES = (OUTSIDE, "user", "audit", "programme")
#: the five rules under which `hotfix` may be true (owner rulings, P268).
HOTFIX_RULES = ("user-production-bug", "owner-called", "fixing-phase-critical",
                "main-red-required", "merge-deadlock")


def is_outside(group: dict) -> bool:
    """Whether the group serves an accepted outside issue or contribution: its
    `source` field is OUTSIDE. An absent or any other value is internal, so a
    roster with no `source` field orders as it always did. Read from the
    roster alone, never a list of names or a GitHub read. Owner rulings tvofi
    2026-11-07 (triage P420) and 2026-11-08: outside work ranks with the
    critical path, ahead of other audit or owner work, behind a hotfix."""
    return isinstance(group, dict) and group.get("source") == OUTSIDE


def is_hotfix(group: dict) -> bool:
    """Whether the group is a hotfix: `hotfix` is True or a `HOTFIX` in its
    name, never by `kind` alone (a `bug` is a finding, not a hotfix). A hotfix
    outranks an outside group (owner ruling tvofi 2026-11-07, triage P420:
    "unless i call the owner one a hotfix"). `set-field hotfix` admits True
    only under one of HOTFIX_RULES, with its evidence."""
    return isinstance(group, dict) and (
        group.get("hotfix") is True or "HOTFIX" in str(group.get("group") or "").upper())


def touches_production(group: dict) -> bool:
    """Class production, or any of the group's files under custom_components/."""
    if not isinstance(group, dict):
        return False
    return ("production" in str(group.get("class") or "").replace(",", " ").split()
            or any(str(f).startswith("custom_components/") for f in group.get("files") or []))


#: The convergence record (decision 0018 sections 2 and 4; process cards P7 and
#: L1). It holds what found an escape, which dimension owns it, what caused it, its
#: symptom family, the countermeasure's kind, the group it descends from and
#: the fix a re-report follows. `roster_edit.py set-field` writes each through
#: `convergence_why`; `loop_ledger.py` reads them back.
CONVERGENCE_FIELDS = ("found_by", "owned_by", "caused_by", "family", "cm_kind", "parent", "follows")
#: `found_by` besides a finder dimension `D<n>` (card P7's list).
FOUND_BY = ("reviewer", "ci-main", "owner", "outside")
#: `caused_by.cause` besides a pull request `#<n>` or a roster group (card L1).
CAUSES = ("external", "original")
#: `cm_kind`, the countermeasure's kind (card L1's closed vocabulary).
CM_KINDS = ("delete", "self-heal", "narrow", "widen", "new-refusal", "policy-text")
_ROOT = Path(__file__).resolve().parents[3]
_DIM = re.compile(r"\AD(?:\d{1,2}|X0)\Z")
_PR = re.compile(r"\A#[1-9]\d*\Z")
_RCA_ID = re.compile(r"\A[A-Za-z0-9][\w-]*(?:\.[\w-]+)*\Z")  # a file stem, never a path


def _dimension(word, root) -> bool:
    """A finder dimension: `D<n>` with its brief under dev/governance/dimensions/."""
    return isinstance(word, str) and bool(_DIM.match(word)) and (root / "dev/governance/dimensions" / f"{word}.md").is_file()


def _bug_families(root) -> set:
    try:
        return set(json.loads((root / "dev/audit/config/bugclasses.json").read_text()))
    except (OSError, ValueError, TypeError):
        return set()


def rca_lists(rca, group: dict, root=None) -> bool:
    """Whether dev/audit/rca/<rca>.md is a root-cause record of `group`: the file
    exists, and one of two things holds. Its id is one of the group's own `rca`
    records (the group is its countermeasure; round 9's rosters hold a bool there,
    which lists no id). Or the group is one of `rca_subjects` of its text (the group
    is the defect it analyses; a name in the record's body, a status table or a
    countermeasure line, is not).
    `root` defaults to the repository at call time."""
    if not isinstance(rca, str) or not _RCA_ID.match(rca):
        return False
    try:
        text = ((root or _ROOT) / "dev/audit/rca" / f"{rca}.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    me, own = group.get("group"), group.get("rca")
    return (isinstance(own, list) and rca in own) or me in rca_subjects(text)


def rca_subjects(text: str) -> set:
    r"""The names a root-cause record declares as its subject: the whole tokens
    (`[\w.-]+` runs, leading and trailing dots and dashes stripped) of its opening
    block. That is its first paragraph, and the one after it when the first is a
    one-line `# ` title, less any table row. A record states there what it analyses ("This is the
    root-cause seat for <group>", "beside <group>", a title's "(<group>)"); a group it mentions
    later is a sibling, a countermeasure or a dispatch-status row, which the record does not analyse
    (verdict/3657)."""
    paras = [p for p in re.split(r"\n[ \t]*\n", text.strip()) if p.strip()]
    title = bool(paras) and paras[0].startswith("# ") and "\n" not in paras[0]
    block = [ln for p in paras[:2 if title else 1] for ln in p.splitlines() if not ln.lstrip().startswith("|")]
    return {t.strip(".-") for t in re.findall(r"[\w.-]+", "\n".join(block))}


def is_cause(cause, names, me=None) -> bool:
    """Whether `cause` is a `caused_by.cause` word: a pull request `#<n>`, a roster
    group of `names` other than `me`, or one of CAUSES. `convergence_why` holds a
    written cause to it and `loop_ledger.py --runs` a cause it derives for a red run,
    so the two share one vocabulary."""
    return cause in CAUSES or (isinstance(cause, str) and bool(_PR.match(cause))) or (cause in names and cause != me)


#: The per-bug cause record, `group["bugs"][<key>]`, key a finding id or `#<issue>`
#: (owner order: record the cause of every bug). `proposed` is loop_ledger.py
#: `--propose-cause`'s blame reading; `caused_by` is the confirmation of the fix
#: reviewer or the root-cause seat, never the fixer's.
BUG_KEY = re.compile(r"\A(?:D(?:\d{1,2}|X0)-[\w.-]+|#[1-9]\d*)\Z")
BUG_ROW_FIELDS = ("found_by", "owned_by", "proposed", "caused_by")
#: a verdict's ref: the branches the fix reviewers push (never handoff/ or fix/, which the fixer pushes)
_CONFIRM = re.compile(r"\A(?!.*\.\.)(?:reviewer:(?:refs/heads/)?(?:verdict|probe|review)/[\w./-]+@[0-9a-f]{7,40}"
                      r"|rca:[A-Za-z0-9][\w.-]*)\Z")


def bug_why(key: str, row, names, me=None, root=None) -> "str | None":
    """Why `row` is no admissible bug record under `key`, else None. A confirmed
    cause other than `proposed.cause`, a minority candidate included, needs a `note`
    saying why; `rca:` must name a file under dev/audit/rca/. `proposed` is taken as
    written, not read again from the fix."""
    root = root or _ROOT
    if not BUG_KEY.match(key or ""):
        return f"bug key {key!r} is neither a finding id D<n>-... nor an issue #<n>"
    if not isinstance(row, dict) or set(row) - set(BUG_ROW_FIELDS):
        return f"{key}: a bug row holds only {', '.join(BUG_ROW_FIELDS)}"
    for f in ("found_by", "owned_by"):
        if f in row and (why := convergence_why(f, row[f], {}, (), root)):
            return f"{key}: {why}"
    prop = row.get("proposed")
    if prop is not None and not (isinstance(prop, dict) and is_cause(prop.get("cause"), names, me)
                                 and isinstance(prop.get("candidates"), list)
                                 and prop["cause"] in prop["candidates"]):
        return f"{key}: proposed must be {{cause, candidates}} with the cause among the candidates"
    cb = row.get("caused_by")
    if cb is None:
        return None
    if not isinstance(cb, dict) or not is_cause(cb.get("cause"), names, me):
        return f"{key}: caused_by.cause is a pull request #<n>, a roster group, external or original"
    who = cb.get("confirmed_by")
    if not (isinstance(who, str) and _CONFIRM.match(who)):
        return f"{key}: caused_by.confirmed_by is reviewer:<verdict/, probe/ or review/ ref>@<sha> or rca:<id>, never the fixer"
    if who.startswith("rca:") and not (root / "dev/audit/rca" / f"{who[4:]}.md").is_file():
        return f"{key}: confirmed_by {who} names no file under dev/audit/rca/"
    if cb["cause"] != (prop or {}).get("cause") and not str(cb.get("note") or "").strip():
        return f"{key}: cause {cb['cause']} is not the one blame proposed; a correction needs a note"
    return None


def bug_recorded(key: str, row, names, me=None, root=None) -> bool:
    """Whether the row is whole: found_by, owned_by and a confirmed, admissible caused_by."""
    return (isinstance(row, dict) and all(f in row for f in ("found_by", "owned_by", "caused_by"))
            and bug_why(key, row, names, me, root) is None)


def convergence_why(field: str, value, group: dict, names, root=None) -> "str | None":
    """Why `value` is no admissible `field` of `group`, else None. `names` is every
    group name the reader can see (the cause, parent and follows targets).
    `caused_by` is {cause, rca}: `rca_lists(rca, group)`, so the cause is the
    root-cause seat's record and never the fixer's (decision 0018 section 2,
    `injected`). A defect group with no `rca` of its own takes one once a
    record under dev/audit/rca/ declares it as its subject (`rca_subjects`). `root` defaults to the repository."""
    root = root or _ROOT
    me = group.get("group")
    if field == "found_by":
        return None if value in FOUND_BY or _dimension(value, root) else (
            f"found_by {value!r} is neither a finder dimension D<n> nor one of {', '.join(FOUND_BY)}")
    if field == "owned_by":
        return None if value == "none" or _dimension(value, root) else (
            f"owned_by {value!r} is neither a dimension D<n> nor none")
    if field == "family":
        return None if value in _bug_families(root) else (
            f"family {value!r} is no class of dev/audit/config/bugclasses.json")
    if field == "cm_kind":
        return None if value in CM_KINDS else f"cm_kind {value!r} is none of {', '.join(CM_KINDS)}"
    if field in ("parent", "follows"):
        return None if value in names and value != me else f"{field} {value!r} is no other roster group"
    if field != "caused_by":
        return f"{field!r} is no convergence field"
    if not isinstance(value, dict) or set(value) != {"cause", "rca"}:
        return "caused_by must be a JSON object {cause, rca}"
    cause, rca = value["cause"], value["rca"]
    if not is_cause(cause, names, me):
        return f"caused_by cause {cause!r} is no pull request #<n>, other roster group, or one of {', '.join(CAUSES)}"
    if not rca_lists(rca, group, root):
        return (f"caused_by rca {rca!r} is no rca record under dev/audit/rca/ that is the group's own"
                f" or declares {me} its subject")
    return None


def recorded(group: dict, fields, names, root=None) -> bool:
    """Whether every field of `fields` is present on the group and admissible."""
    return all(f in group and convergence_why(f, group[f], group, names, root) is None for f in fields)


def savings_h(group: dict) -> "float | None":
    """The group's recorded saving in hours (`savings`), or None when it is absent or not a number."""
    v = group.get("savings") if isinstance(group, dict) else None
    return None if isinstance(v, bool) or not isinstance(v, (int, float)) else float(v)


def _replan_production(group: dict) -> bool:
    """Whether replan.py puts the group in one of its PRODUCTION lanes; False when replan is unreadable."""
    import importlib.util
    try:
        path = _ROOT / "tools" / "plan" / "replan.py"
        spec = importlib.util.spec_from_file_location("replan_lanes_for_roster_lib", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.roster_lane(group) in mod.PRODUCTION
    except Exception:  # noqa: BLE001 - an unreadable replan is "not production", never a crash
        return False


def group_class(group: dict) -> str:
    """The group's `class`, or with no class "production" when replan's lane for it is a
    production lane, else "instrument". A class of several tokens ("owner,P2") is returned as written."""
    if not isinstance(group, dict):
        return "instrument"
    c = group.get("class")
    if isinstance(c, str) and c:
        return c
    return "production" if _replan_production(group) else "instrument"


#: dispatch_rank's answers, best first.
RANK_HOTFIX, RANK_TOP, RANK_OTHER = 0, 1, 2


def dispatch_rank(roster: dict, gid: str | None, critical) -> int:
    """RANK_HOTFIX, then RANK_TOP (an outside group or one on the critical
    path, unordered between them), then RANK_OTHER (any other group, or
    none). This is the one order every queue reader applies: replan.py's tiers
    without its main tier or production split. Owner rulings tvofi 2026-11-07,
    triage P420, and 2026-11-08: "landing the outside requests, and landing the
    critical path ... in no particular order". `critical` is a set of
    `norm_group` ids; an id the roster does not hold ranks RANK_TOP when it is
    in `critical`, else RANK_OTHER."""
    if not gid:
        return RANK_OTHER
    g = next((x for x in roster.get("groups", []) if x.get("group") == gid), None)
    if g is not None and is_hotfix(g):
        return RANK_HOTFIX
    if g is not None and is_outside(g):
        return RANK_TOP
    return RANK_TOP if norm_group(str(gid)) in critical else RANK_OTHER


def group_for_pr(roster: dict, pr) -> str | None:
    """The roster group id whose `resume.pr` is `pr`, or None. A fork head
    carries no branch of ours, so `group_for_branch` cannot map it; the
    roster's own record of the pull request does. `pr` may be an int or a
    digit string; a bool, a non-number or an unrecorded pull request is None."""
    try:
        if isinstance(pr, bool):
            return None
        want = int(pr)
    except (TypeError, ValueError):
        return None
    for g in roster.get("groups", []):
        v = (g.get("resume") or {}).get("pr")
        if isinstance(v, bool) or v is None:
            continue
        try:
            if int(v) == want:
                return g.get("group")
        except (TypeError, ValueError):
            continue
    return None


# ------------------------------------------------------- the critical-path set
#
# Which groups a wave must drain first is the orchestrator's policy, re-cut at
# each wave edge and published beside the roster so a caller reads it without
# the out-of-tree plan. The schema is two keys and nothing else:
#
#     {"at": "<iso8601>", "critical": ["R10-GROUP", ...]}
#
# `at` records when the set was published and is not read; `critical` is the
# list of roster group ids. A ref that publishes no file means no group is
# critical: a measurement, `set()`. A file that is there and cannot be read
# (git's own failure, invalid JSON, a non-object, a `critical` that is not a
# list of strings) is UNAVAILABLE with its reason, never a zero and never "all
# are" (#2883). `critical_path_groups` keeps the lossy None for callers whose
# contract is to fail toward "nothing critical"; `critical_path_read` is the
# reason-bearing form a board that must print the difference reads.
CRITICAL_PATH_NAME = f"{ROSTERS_DIR}/critical-path.json"


def critical_path_read(repo: str, ref: str) -> tuple[set[str] | None, str]:
    """`(set, "")` when `ref` answered; `(None, why)` when it could not be read.

    Read at `ref` (`git show`), so a caller needs no checkout of the roster
    branch. An unresolvable REF and a file that will not parse are both
    unreadable; only a ref that resolves and carries no
    `CRITICAL_PATH_NAME` at all is the measurement "none published".
    """
    if _git(repo, "rev-parse", "--verify", "--quiet",
            f"{ref}^{{commit}}").returncode:
        return None, f"cannot read {ref}: not a resolvable commit"
    there, why = blob_at(repo, ref, CRITICAL_PATH_NAME)
    if there is None:
        return None, why
    if not there:
        return set(), ""
    r = _git(repo, "show", f"{ref}:{CRITICAL_PATH_NAME}")
    if r.returncode:
        return None, (f"cannot read {CRITICAL_PATH_NAME} at {ref}: "
                      f"{(r.stderr or r.stdout).strip()[:140]}")
    try:
        data = json.loads(r.stdout)
    except ValueError as e:
        return None, f"{CRITICAL_PATH_NAME} at {ref} is not JSON: {e}"
    if not isinstance(data, dict):
        return None, (f"{CRITICAL_PATH_NAME} at {ref} is not a JSON object "
                      f"({type(data).__name__})")
    ids = data.get("critical")
    if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
        return None, (f"{CRITICAL_PATH_NAME} at {ref} carries no `critical` "
                      "list of ids")
    return {norm_group(i) for i in ids}, ""


def critical_path_groups(repo: str, ref: str) -> set[str] | None:
    """The normalized group ids `CRITICAL_PATH_NAME` lists at `ref`, or None.

    The lossy convenience form of `critical_path_read`: None covers every
    outcome a caller must treat as "nothing is critical". Those are: the file
    absent at this ref, git unreadable, invalid JSON, a non-object, or a
    `critical` that is not a list of strings. `gate_priority.py`'s pre-pr helper is that
    caller: it must never crash a run. A reader that has to *print* the
    difference reads `critical_path_read`.
    """
    groups, _ = critical_path_read(repo, ref)
    return groups or None


# ------------------------------------------------------------- the writer lease
#
# ROSTER-PUSH-LEASE (triage s6-batch233 P706): the beat's roster drain and an
# out-of-queue writer (carry_fold.py) both push the round's roster branch through
# `roster_edit.py --push`, each re-applying across a lint window. With no
# shared lock each lost the other's races (a fold lost 3 of 3 tries against a
# 21-op drain). One flock in the beat's state directory makes one writer of
# record. The drain takes it once per pass without waiting and runs nothing
# that pass while it is held; carry_fold waits out a whole pass for it. The
# flock is released when the holder's process ends, so a killed holder leaves no stale lease.
WRITER_LEASE = "roster-writer.lease"


def writer_lease(state_dir, wait_s: float, sleep=None, clock=None):
    """An fd holding the exclusive flock on `<state_dir>/roster-writer.lease`,
    or None when another holder kept it for `wait_s` seconds; `os.close(fd)`
    releases it."""
    import fcntl
    import os
    import time
    sleep, clock = sleep or time.sleep, clock or time.monotonic
    Path(state_dir).mkdir(parents=True, exist_ok=True)
    fd = os.open(Path(state_dir) / WRITER_LEASE, os.O_RDWR | os.O_CREAT, 0o600)
    end = clock() + wait_s
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except BlockingIOError:
            if clock() >= end:
                os.close(fd)
                return None
            sleep(1)


#: A group's tree gate: a repository path that must exist on origin/main
#: before any seat of the group is dispatched (asked for 2026-11-15). A sibling
#: of `owner_gate`, which is free text about a human decision no program can
#: verify; this one a dispatch checks. `gates` (the after-edge) never reads it,
#: so a gated group holds back no dependent.
TREE_GATE = "tree_gate"
TREE_GATE_RE = re.compile(r"\A(?!/)(?!.*(?:^|/)\.\.(?:/|$))[\w.@+-][\w./@+-]*\Z")


def tree_gate_why(value) -> "str | None":
    """Why `value` is no tree gate (a relative repository path), else None."""
    if not isinstance(value, str) or not TREE_GATE_RE.match(value):
        return f"{TREE_GATE} is a relative repository path with no `..`, not {value!r}"
    return None


def tree_gate_unmet(group: dict, exists) -> "str | None":
    """The `tree_gate` path of `group` that `exists(path)` reports absent, else
    None (no gate, or a gate met). `exists` reads origin/main; the caller owns
    the read (cloud_dispatch.py, `git cat-file -e`)."""
    path = (group or {}).get(TREE_GATE)
    if not path:
        return None
    return None if exists(path) else path


# ------------------------------------------------------------------ self-test
def _derived_self_test(check) -> None:
    """Derived done on a real repository: a side branch that merged main into
    itself, brought in by one batch merge, and a commit that never reaches main
    (the hash a re-cut leaves behind). Then each reader of a roster on one file."""
    import contextlib
    import io
    import os
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        def g(*a):
            return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                  capture_output=True, text=True, check=True, env=env).stdout.strip()

        def commit(name):
            (Path(td) / name).parent.mkdir(parents=True, exist_ok=True)
            (Path(td) / name).write_text(name)
            g("add", name)
            g("commit", "-qm", name)
            return g("rev-parse", "HEAD")

        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        g("init", "-q", "-b", "main")
        root = commit("base")
        g("checkout", "-qb", "side")
        side = commit("a.py")
        under = commit("pkg/b.py")
        g("checkout", "-q", "main")
        other = commit("other.py")
        g("checkout", "-q", "side")
        g("merge", "-q", "--no-ff", "-m", "main into side", "main")
        inner = g("rev-parse", "HEAD")
        g("checkout", "-q", "main")
        g("merge", "-q", "--no-ff", "-m", "batch", "side")
        batch = g("rev-parse", "HEAD")
        g("checkout", "-qb", "recut", other)
        lost = commit("a.py")
        g("checkout", "-q", "main")
        g("update-ref", "refs/remotes/origin/main", "main")

        def impl(sha):
            return f"c [implemented: {sha}]"

        dest = {"R13-B": {"group": "R13-B", "carry": ["From R13-G: x [implemented: abc]"]}}

        def why(*carry, files=("a.py",)):
            return done_why({"group": "G", "files": list(files), "carry": list(carry)}, td, groups=dest)

        check("derived done: every carry on main touching the files, a batch merge included",
              why(impl(side), impl(batch[:12])) is None, why(impl(side), impl(batch[:12])))
        check("derived done: the root commit counts by what it added", why(impl(root), files=("base",)) is None)
        check("derived done: no carry reads open", why() is not None)
        check("derived done: an unmarked carry reads open beside an implemented one",
              "unmarked" in (why(impl(side), "x") or ""))
        check("derived done: a commit not on main reads open, so does an unknown sha",
              "not on" in (why(impl(lost)) or "") and "not on" in (why(impl("0" * 40)) or ""))
        check("derived done: a commit touching none of the files reads open",
              "touches none" in (why(impl(other)) or ""), why(impl(other)))
        check("derived done: a directory in files covers what is under it, no name it only begins",
              why(impl(under), files=("pkg",)) is None and why(impl(under), files=("pkg/",)) is None
              and why(impl(side), files=("a",)) is not None)
        check("derived done: a merge of main into a branch does not count what main held",
              "touches none" in (why(impl(inner), files=("other.py",)) or ""), why(impl(inner), files=("other.py",)))
        check("derived done: a dismissed carry counts beside an implemented one, never alone",
              why(impl(side), "x [dismissed: not a defect]") is None
              and why("x [dismissed: not a defect]") is not None)
        check("derived done: a moved carry counts where its destination holds the text, never alone",
              why(impl(side), "x [moved: R13-B]") is None and why("x [moved: R13-B]") is not None)
        check("derived done: a moved carry whose destination lacks the text or is no group reads open",
              why(impl(side), "y [moved: R13-B]") is not None and why(impl(side), "x [moved: R13-Z]") is not None)
        def moved_to(*chain):
            """`done_why` of a group whose carry 1 moved to R13-B, over (stage, carry) from R13-B on."""
            dests = {f"R13-{n}": {"group": f"R13-{n}", "carry": c if isinstance(c, list) else [c], "resume": {"stage": st}}
                     for n, (st, c) in zip("BC", chain)}
            return done_why({"group": "G", "files": ["a.py"], "carry": [impl(side), "x [moved: R13-B]"]},
                            td, groups=dests)

        done_x = f"x [implemented: {side}]"
        for name, chain, refused in (
                ("a live group where it is pending", [("in-progress", "x")], None),
                ("a finished group that implemented it", [("done", done_x)], None),
                ("a finished group that dismissed it", [("done", "x [dismissed: not a defect]")], None),
                ("a finished group where it is pending", [("done", "x")], "pending at R13-B"),
                ("a carries-open group where it is pending", [("carries-open", "x")], "pending at R13-B"),
                ("a refused group where it is pending", [("refused", "x")], "pending at R13-B"),
                ("a group that dismissed it without a reason", [("in-progress", "x [dismissed:  ]")],
                 "pending at R13-B"),
                ("a group that does not hold it", [("in-progress", "other")], "R13-B holds no carry"),
                ("a finished group and on to a live one", [("done", "x [moved: R13-C]"), ("in-progress", "x")], None),
                ("a live group and on to one finished with it pending",
                 [("in-progress", "x [moved: R13-C]"), ("done", "x")], "pending at R13-C"),
                ("a live group and on to one that implemented it",
                 [("in-progress", "x [moved: R13-C]"), ("done", done_x)], None),
                ("a live group and on to a group gone from the roster", [("in-progress", "x [moved: R13-C]")],
                 "R13-C is not a group"),
                ("a group that holds it wrapped", [("done", f"Routed from G (merged in #1): {done_x}")], None),
                ("a group holding only a longer id it begins", [("done", f"x2 [implemented: {side}]")],
                 "R13-B holds no carry"),
                ("a group holding only a carry that cites it", [("done", f"the harness of x is noisy [implemented: {side}]")],
                 "R13-B holds no carry"),
                ("a group holding only a carry ending in it with no colon", [("done", f"see x [implemented: {side}]")],
                 "R13-B holds no carry"),
                ("a finished group with a pending copy beside a dismissed one",
                 [("done", ["From G: x [dismissed: duplicate]", "x"])], "pending at R13-B"),
                ("a finished group with a pending copy beside an implemented one", [("done", ["x", done_x])], None)):
            got = moved_to(*chain)
            check(f"derived done: a carry moved to {name}",
                  got is None if refused is None else
                  (got or "").startswith("carry 1 is moved to R13-B") and refused in got, got)
        check("derived done: a carry moved to a group gone from the roster reads open, naming carry and group",
              "carry 1 is moved to R12-B, and R12-B is not a group" in (why(impl(side), "x [moved: R12-B]") or ""))
        check("derived done: a mark after a mark replaces it",
              why(f"{impl(lost)} [implemented: {side}]") is None
              and carry_text(f"{impl(lost)} [implemented: {side}]") == "c")
        g("branch", "at-a", side)  # a name git resolves to a proof

        def unproven(sha, repo=td):
            return mark_unproven(repo, {"files": ["a.py"]}, sha)

        check("mark_unproven: true for a sha main lacks or one touching none of the files, "
              "false for a proof and where nobody can say",
              unproven(lost) and unproven(other) and unproven("at-a") and not unproven(side)
              and not unproven(lost, str(Path(td).parent)))
        for name, a_to, b_to, open_ in (("a ring of two holds nothing", "B", "A", ["R13-A", "R13-B", "R13-C"]),
                                        ("a chain A to B to C reads done", "B", "C", ["R13-C"])):
            ring = {"groups": [{"group": "R13-A", "files": ["a.py"], "carry": [f"x [moved: R13-{a_to}]", impl(side)]},
                               {"group": "R13-B", "files": ["a.py"], "carry": [f"x [moved: R13-{b_to}]", impl(side)]},
                               {"group": "R13-C", "files": ["a.py"], "carry": ["x", impl(side)]}]}
            entries = groups_of(ring)
            got = [n for n in ("R13-A", "R13-B", "R13-C") if done_why(entries[n], td, groups=entries)]
            check(f"derived done: {name}", got == open_, got)

        path = f"{ROSTERS_DIR}/wave-r{DERIVED_DONE_ROUND}-groups.json"

        def grp(name, carry, stage="done", **kw):
            return {"group": f"R13-{name}", "brief": "b", "files": ["a.py"], "carry": carry, "issues": [], "after": [],
                    "resume": {"stage": stage, "commit": side, "pr": 1, "branch": "handoff/x"}, **kw}

        groups = [grp("PROVEN", [impl(side)], issues=[1]), grp("NOCARRY", [], issues=[2]),
                  grp("DISMISSED", ["x [dismissed: no]"]), grp("MOVED", ["x [moved: R13-LIVE]"]),
                  grp("LOST", [impl(lost)], "rca-done"), grp("UNMARKED", ["x"]),
                  grp("HELD", [impl(lost)], "carries-open"), grp("LIVE", ["x"], "in-progress")]
        open_ = sorted(x["group"] for x in groups[1:])
        text = json.dumps({"groups": groups})
        read = json.loads(text)
        reopened = [n for n, _ in derive_done(read, td, path)]
        check("derive_done: every unproven done or rca-done is rewritten and named, a held group is not",
              reopened == [x["group"] for x in groups[1:-2]]
              and all(x["resume"]["stage"] == "carries-open" and x[UNPROVEN] for x in read["groups"][1:-1]), reopened)
        check("derive_done: a proven group and an in-progress one are left as they are",
              [read["groups"][0], read["groups"][-1]] == [groups[0], groups[-1]])
        check("derive_done: a round before the marks is read as written, under its name and as a copy",
              parse_roster(text, td, f"wave-r{DERIVED_DONE_ROUND - 1}-groups.json") == json.loads(text)
              and parse_roster(text.replace("R13-", "R12-"), td, "copy.json")
              == json.loads(text.replace("R13-", "R12-")))

        real, calls = _git, []

        def counted(*a, **kw):
            calls.append(a[1])
            return real(*a, **kw)

        many = {"groups": [grp(f"N{i}", [impl(s)] * 3) for i, s in enumerate((side, batch, other, lost) * 9)]}
        globals()["_git"] = counted
        try:
            derive_done(many, td, path)
        finally:
            globals()["_git"] = real
        check("derive_done: git is asked once for all marks, not once per carry", len(calls) < 12, calls)

        (Path(td) / path).parent.mkdir(parents=True)
        (Path(td) / path).write_text(text)
        g("add", path)
        g("commit", "-qm", "roster")
        g("update-ref", "refs/remotes/origin/main", "main")
        copy = Path(td) / "copy.json"
        copy.write_text(text)
        for name, got in _reader_answers(td, path, copy).items():
            check(f"one rule for done: {name} reads the unproven groups open", sorted(got) == open_, got)

        with tempfile.TemporaryDirectory() as shallow:
            g("clone", "-q", "--depth", "1", f"file://{td}", shallow)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                got = open_groups(show_roster(shallow, "origin/main"))
            check("a reader in a shallow clone reads open and says once that done could not be checked",
                  len(got) == len(groups) and err.getvalue().count("could not be checked") == 1
                  and len(err.getvalue().splitlines()) == 1, (sorted(got), err.getvalue()))

        held = no_history(td)
        g("update-ref", "-d", "refs/remotes/origin/main")
        check("a clone without origin/main is one that cannot say whether done holds",
              not held and "there is no origin/main" in (no_history(td) or ""), (held, no_history(td)))


def _reader_answers(repo: str, path: str, copy: Path) -> dict:
    """reader -> the groups it takes for open, each driven through its own entry."""
    import argparse
    import contextlib
    import io
    import types
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(here.parents[1] / "plan"), str(here)]
    import beat_jobs
    import closeout
    import group_costs
    import loop_ledger
    import orchestrator_tick
    import prune_refs
    import replan
    import round_metrics
    import sweep_gantt

    def opened(groups):
        return [g["group"] for g in groups if is_open(g)]

    def run(argv, *_a, **_k):
        r = subprocess.run(argv, capture_output=True, text=True)
        return (0, "", "") if "fetch" in argv else (r.returncode, r.stdout, r.stderr)

    out, names = {}, {g["group"] for g in json.loads(copy.read_text())["groups"]}
    out["show_roster"] = opened(show_roster(repo, "main")["groups"])
    out["load_roster_file on a copy"] = opened(load_roster_file(str(copy))["groups"])
    for how, kw in (("at a ref", {"ref": "main"}), ("on a file", {"file": str(copy)})):
        out[f"replan {how}"] = replan.dependency_graph(groups_of(replan.load_roster(repo, **kw)[0]))[1]
    held, seen = closeout.run, []
    closeout.run = lambda c, apply: seen.extend(closeout.roster_blockers(c.roster, c.self_group)) or 0
    try:
        closeout.main(["--roster-file", str(Path(repo) / path), "--orch-root", repo])
    finally:
        closeout.run = held
    out["closeout"] = seen
    tick = orchestrator_tick.Tick("o/r", repo, [], roster_ref="main")
    out["the tick at a ref"] = opened(tick._roster("PLAN")[1]["groups"])
    ctx = types.SimpleNamespace(repo=Path(repo), env=None, run=run)
    closed = beat_jobs._closed_topics(ctx, [(DERIVED_DONE_ROUND, "main", "x")])[0]
    out["beat_jobs"] = {n for n in names if n.lower() not in closed}
    out["round_metrics"] = opened(g for _, g in round_metrics.round_groups(Path(repo), "main"))
    out["loop_ledger"] = opened(loop_ledger.load_ref(repo, "main", weeks=False)[0][0][2]["groups"])
    out["group_costs --roster"] = opened(group_costs.load_roster(
        argparse.Namespace(roster=str(copy), round=None))[0]["groups"])
    out["prune_refs"] = prune_refs.open_group_ids(str(copy))
    d = Path(repo) / "gantt"
    d.mkdir()
    when = "2026-12-01T00:00:00Z"
    (d / "plan").write_text(json.dumps({"summary": {"closure": when, "critical_path": []},
                                        "groups": {n: {"start": when} for n in names}}))
    (d / "prs").write_text("[]")
    (d / "none").write_text("")
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        sweep_gantt.run(argparse.Namespace(
            now=when, plan=d / "plan", baseline=d / "base", acks=d / "none", roster=str(copy),
            open_prs=d / "prs", handoff_rows=None, handoffs=d / "none", fired=d / "none"))
    out["sweep_gantt"] = re.findall(r"GANTT-SLIP IDLE:(\S+)", said.getvalue())
    js = ("import(process.argv[2]).then((m) => console.log(JSON.stringify([...m.rosterIssues(process.argv[1]).keys()])))")
    r = subprocess.run(["node", "-e", js, str((Path(repo) / path).parent),
                        str(here.parents[1] / "policy" / "brief_lint.mjs")], capture_output=True, text=True)
    # it indexes issues: #1 is the proven group's, #2 an unproven one's
    out["brief_lint"] = names - {"R13-PROVEN"} if r.stdout.strip() in ("[2]", '["2"]') else [r.stdout, r.stderr]
    return out


def _self_test() -> int:
    """Which roster, offline in a throwaway repository: the newest of two
    wins (as an integer, not as text), at a ref and on disk; an override
    wins; no roster refuses loudly. The ref arm is the R10-TICK defect: a
    round-10 tree carries the round-9 roster too, and a fixed path read it."""
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_environ, throwaway_git_init
    fails: list[str] = []
    n = [0]

    def check(name, ok, got=""):
        n[0] += 1
        if not ok:
            fails.append(f"{name} (got: {got})")

    # the one reader of a group's model field: the table, a string `model` (the fixer's), the legacy field
    both = {"model": {"fixer": "opus"}, "fixerModel": "sonnet", "reviewerModel": "haiku"}
    got = [group_model(g, r) for g, r in ((both, "fixer"), (both, "reviewer"), ({"model": "sonnet"}, "fixer"),
                                         ({"model": "sonnet"}, "reviewer"), ({"model": None, "fixerModel": "opus"}, "fixer"),
                                         ({"model": {}}, "fixer"), (None, "fixer"))]
    check("group_model: model.<role> first, a string model is the fixer's only, then <role>Model; none is (None, '')",
          got == [("opus", "model.fixer"), ("haiku", "reviewerModel"), ("sonnet", "model"), (None, ""),
                  ("opus", "fixerModel"), (None, ""), (None, "")], got)

    # the tree gate: a stubbed reader of origin/main
    present = {"docs/x.md"}
    gated = {"group": "G", TREE_GATE: "docs/y.md", "resume": {"stage": "not-started"}}
    check("tree_gate_unmet: an absent path is returned",
          tree_gate_unmet(gated, present.__contains__) == "docs/y.md")
    check("tree_gate_unmet null: a present path, and no field, are None",
          tree_gate_unmet({**gated, TREE_GATE: "docs/x.md"}, present.__contains__) is None
          and tree_gate_unmet({"group": "G"}, lambda p: False) is None)
    check("gates is unchanged by a tree_gate: the after-edge reads the stage alone",
          gates(gated) == gates({k: v for k, v in gated.items() if k != TREE_GATE}))
    check("tree_gate_why: relative paths pass; absolute, `..` and empty are refused",
          tree_gate_why("tools/x.py") is None
          and all(tree_gate_why(v) for v in ("/abs", "a/../b", "..", "", " a", None)))
    check("KINDS holds every kind code reads", {"owner-step", "bug", "hotfix", "doc"} <= set(KINDS))
    # GROUP_NAME: one roster id per feature of the shape (a lower-case segment, a mixed
    # one, a dotted one, an upper-case one); prose with no digit and an undashed id are none
    ids = ("R11-SEAM-store-cells", "R8-I1a", "R9-F1.10", "R11-CARRY-PREDICT")
    check("GROUP_NAME matches a group id of every feature its readers route",
          all(re.fullmatch(GROUP_NAME, i) for i in ids),
          [i for i in ids if not re.fullmatch(GROUP_NAME, i)])
    nots = ("CI-only", "R11", "r11-a", "R11-", "-R11-A", "R11-A B")
    check("GROUP_NAME matches no prose word, undashed id or broken id (null control)",
          not any(re.fullmatch(GROUP_NAME, s) for s in nots),
          [s for s in nots if re.fullmatch(GROUP_NAME, s)])
    bo = [branch_of(g) for g in ({"group": "R11-INSTR-ref-names"}, {"group": "r11-a"},
                                  {"group": "R11-A", "resume": {"branch": "fix/R11-A"}})]
    check("branch_of: the grammar's one lower-case topic, a lower-case id unchanged, a recorded branch as recorded",
          bo == ["handoff/r11-instr-ref-names", "handoff/r11-a", "fix/R11-A"], bo)
    briefs = sorted(p.stem for p in (_ROOT / "dev/governance/dimensions").glob("*.md"))
    check("every brief of the tree is a finder dimension, DX0 included; a near-miss is none",
          len(briefs) > 1 and all(_dimension(d, _ROOT) for d in briefs) and not any(_dimension(d, _ROOT) for d in ("DX01", "DXO", "dX0")),
          [d for d in briefs if not _dimension(d, _ROOT)])

    def refuses(call) -> str:
        """The refusal's text; "" when the call returned, and the crash
        named when it raised anything else -- a refusal is RosterNotFound."""
        try:
            call()
        except RosterNotFound as e:
            return str(e)
        except Exception as e:  # noqa: BLE001 -- a crash is not a refusal
            return f"CRASH, not a refusal: {type(e).__name__}"
        return ""

    def schema_refuses(call) -> bool:
        """True when `call` raises SchemaError naming the size model."""
        try:
            call()
        except SchemaError as e:
            return DURATIONS in str(e)
        return False

    check("round of a path", roster_round(f"{ROSTERS_DIR}/wave-r10-groups.json") == 10)
    check("newest is numeric, not textual",
          newest_roster(["wave-r9-groups.json", "wave-r10-groups.json"])
          == f"{ROSTERS_DIR}/wave-r10-groups.json")
    # THE REGISTRY (R10-ORCH-ROSTER-SCHEMA). The views are drawn from
    # the one tuple, so a word cannot be classified for the writer's check and
    # unknown to the reader's.
    check("the views partition the registry (derivable + disposition)",
          set(DERIVABLE) | set(DISPOSITION) == set(STAGES)
          and not set(DERIVABLE) & set(DISPOSITION), STAGE_KIND)
    wave = (_ROOT / ".claude/workflows/web-fix-wave.js").read_text(encoding="utf-8")
    lit = re.search(r"const KNOWN_STAGES = \[([^\]]*)\]", wave)
    known = re.findall(r"'([a-z-]+)'", lit.group(1)) if lit else []
    absent = [w for w in STAGES if w not in known]
    print(f"  scope  {len(STAGES)} registered stage(s), {len(absent)} absent from web-fix-wave.js KNOWN_STAGES")
    check("every STAGE_KIND word is one .claude/workflows/web-fix-wave.js KNOWN_STAGES knows (the wave routes or holds it)",
          bool(lit) and bool(known) and not absent, f"absent={absent}")
    check("live claims are derivable (a merge can close them) and live",
          set(LIVE_CLAIM) <= set(DERIVABLE) and set(LIVE_CLAIM) <= set(LIVE),
          (LIVE_CLAIM, LIVE))
    check("a done stage is neither live nor a disposition",
          not set(DONE_STAGES) & set(LIVE) and not set(DONE_STAGES) & set(DISPOSITION),
          (DONE_STAGES, LIVE, DISPOSITION))
    check("the design steps' stages are derivable and not live (decision 0014)",
          {"design", "design-review"} <= set(DERIVABLE) and not {"design", "design-review"} & set(LIVE),
          (DERIVABLE, LIVE))
    check("the live view is the planner's own four words (no figure moves)",
          LIVE == ("in-progress", "fixing", "review", "in-review"), LIVE)
    check("the size vocabulary is the model's own keys",
          sizes({"sizes_hours": {"S": 1.0, "XL": 2.0}}) == ("S", "XL"))
    check("a model with no sizes_hours refuses, never an empty vocabulary",
          schema_refuses(lambda: sizes({"sizes_hours": None}))
          and schema_refuses(lambda: sizes({})))
    check("an absent size model refuses, never an empty vocabulary",
          schema_refuses(lambda: read_durations("/nonexistent-hpo-root")),
          "read_durations returned on a missing file")

    # THE CARRY LEDGER (#2733). One predicate decides whether a group still
    # holds a carry; set-stage, the reconciler and carry_audit's STRANDED arm
    # all read it.
    cg = {"group": "G", "resume": {"stage": "done"},
          "carry": ["old one", "new one",
                    "done one [implemented: 0123abcd]",
                    "gone one [moved: R10-X]", "nope [dismissed: a duplicate]"]}
    legacy = legacy_carries({"groups": [
        cg | {"carry": ["old one"]},
        {"group": "OPEN", "resume": {"stage": "in-progress"}, "carry": ["new one"]}]})
    check("legacy: a carry on a closed group at the cut-over is legacy; an "
          "open group's carry at the cut-over is not",
          legacy == {"G": frozenset({"old one"})}, legacy)
    check("pending: unmarked and not legacy is pending; each of the three "
          "marks discharges a carry", pending_carries(cg, legacy) == [1],
          pending_carries(cg, legacy))
    check("pending: with no cut-over every unmarked carry is pending",
          pending_carries(cg, {}) == [0, 1], pending_carries(cg, {}))
    check("a mark is read only at the end of the carry, in its own grammar",
          carry_mark("x [implemented: 0123abcd]") == ("implemented", "0123abcd")
          and carry_mark("x [implemented: 0123abcd] and more") is None
          and carry_mark("x [shipped: 0123abcd]") is None)
    check("closing: done with a pending carry is written carries-open",
          closing_stage(cg, "done", legacy) == ("carries-open", [1]),
          closing_stage(cg, "done", legacy))
    check("closing (null): done with every carry marked or legacy stays done",
          closing_stage(cg | {"carry": cg["carry"][:1] + cg["carry"][2:]},
                        "done", legacy) == ("done", []))
    check("closing (null): a stage other than done is never rewritten",
          closing_stage(cg, "in-progress", legacy) == ("in-progress", []))
    # discharged (proposal 1): merged, carries-open, nothing pending.
    co = {"group": "CO", "carry": ["a [moved: R10-X]", "b [implemented: 0123abcd]",
                                   "c [dismissed: a duplicate]"],
          "resume": {"stage": "carries-open", "commit": "0123abcd"}}
    check("discharged: carries-open, a merge commit, every carry marked",
          discharged(co, {}))
    check("discharged (null): one unmarked carry keeps it owed",
          not discharged(co | {"carry": co["carry"] + ["d"]}, {}))
    check("discharged: a legacy carry is not owed",
          discharged(co | {"carry": co["carry"] + ["old"]}, {"CO": frozenset({"old"})}))
    check("discharged (null): an unmerged group's own work is undone, whatever "
          "its carries say",
          not any(discharged(co | {"resume": {"stage": s, "commit": "0123abcd"}}, {})
                  for s in ("not-started", "in-progress", "review", "queued")))
    check("discharged (null): carries-open with no recorded merge is not",
          not discharged(co | {"resume": {"stage": "carries-open"}}, {})
          and not discharged(co | {"resume": {"stage": "carries-open",
                                              "commit": "not a sha"}}, {}))
    got = [(s[0], s[2]) for s in stranded({"groups": [
        cg, cg | {"group": "AB", "resume": {"stage": "absorbed"}},
        cg | {"group": "CO", "resume": {"stage": "carries-open"}}]}, legacy)]
    check("absorbed is closed: not open, and an after-edge on it clears",
          not is_open({"resume": {"stage": "absorbed"}})
          and is_open({"resume": {"stage": "queued"}})
          and "absorbed" not in DONE_STAGES and CARRY_CLOSED == CLOSED_STAGES,
          (CLOSED_STAGES, CARRY_CLOSED))
    check("refused and deferred are closed: not open, a carry has no destination "
          "there; refuted stays open (null)",
          not is_open({"resume": {"stage": "refused"}})
          and not is_open({"resume": {"stage": "deferred"}})
          and is_open({"resume": {"stage": "refuted"}})
          and "refused" in CARRY_CLOSED and "deferred" not in DONE_STAGES,
          CLOSED_STAGES)
    # THE SINK BARRIER (R10-CARRY-SINK-BARRIER): the carry-destination test.
    def cr(st, **kw):
        return carry_receivable(dict({"group": "G", "files": ["x.py"], "resume": {"stage": st}}, **kw))
    check("carry_receivable: carries-open, refuted and every CARRY_CLOSED stage take no carry",
          not any(cr(st) for st in ("carries-open", "refuted") + CARRY_CLOSED))
    check("carry_receivable: a receiver-only sink (no PR, issue or fix; files []) takes none",
          not cr("not-started", files=[], brief="Receives carries."))
    check("carry_receivable (null): live stages take a carry, and so does a group with an "
          "empty files list but a PR, an issue or a fix, or no files key",
          all(cr(st) for st in ("not-started", "in-progress", "queued", "review"))
          and cr("not-started", files=[], issues=[1]) and cr("not-started", files=[], fixes=[2])
          and carry_receivable({"group": "G", "files": [], "resume": {"stage": "in-progress", "pr": 3}})
          and carry_receivable({"group": "G", "resume": {"stage": "in-progress"}}))
    def rg(n, st, **kw):
        return {"group": n, "resume": {"stage": st, **kw.pop("res", {})}, **kw}
    chain = {"groups": [rg("P", "deferred"), rg("Q", "queued", after=["P"]),
                        rg("S", "queued", after=["Q"]), rg("U", "queued")]}
    check("an after-edge to a deferred group holds its dependent, and that one's own",
          held_behind_deferred(groups_of(chain)) == {"Q": "P", "S": "P"}
          and gates(groups_of(chain)["P"]) and depth_of(chain)["Q"] == 2,
          held_behind_deferred(groups_of(chain)))
    mid = {"groups": [rg("P", "deferred"), rg("Q", "refuted", after=["P"]),
                      rg("S", "queued", after=["Q"])]}
    check("a held group that is itself released (refuted) does not hold its dependent "
          "(null: the queued Q, in `chain`, does)",
          held_behind_deferred(groups_of(mid)) == {"Q": "P"}
          and not gates(groups_of(mid)["Q"]),
          held_behind_deferred(groups_of(mid)))
    for st in ("refused", "refuted", "done", "absorbed"):
        rel = {"groups": [rg("P", st), rg("Q", "queued", after=["P"])]}
        check(f"an after-edge to a {st} group is released (null: deferred holds, above)",
              not gates(rel["groups"][0]) and held_behind_deferred(groups_of(rel)) == {}
              and depth_of(rel)["Q"] == 1, depth_of(rel))
    check("a refused or deferred group stays unfinished: closeout still waits for it, "
          "and closeout_exempt exempts it only when its host is not open",
          set(unfinished_groups({"groups": [rg("R", "refused"), rg("D", "deferred"),
                                            rg("X", "done"), rg("A", "absorbed")]})) == {"R", "D"}
          and closeout_exempt({"groups": [rg("R", "refused", res={"host": "H"}),
                                          rg("H", "in-progress")]})[0] == set()
          and closeout_exempt({"groups": [rg("R", "refused"), rg("H", "in-progress")]})[0] == {"R"},
          closeout_exempt({"groups": [rg("R", "refused", res={"host": "H"}),
                                      rg("H", "in-progress")]}))
    cp = {"groups": [rg("A", "refuted"), rg("B", "queued", after=["A"]),
                     rg("F", "queued", after=["B"]), rg("G", "queued", after=["F"])]}
    check("critical_path: an edge to a refuted group is released, so the chain starts at B "
          "(null: a queued A leads it)",
          critical_path(cp) == ["B", "F", "G"]
          and critical_path({"groups": [rg("A", "queued")] + cp["groups"][1:]}) == ["A", "B", "F", "G"],
          critical_path(cp))
    ab = {"groups": [{"group": "A", "resume": {"stage": "absorbed"}},
                     {"group": "B", "after": ["A"], "resume": {"stage": "queued"}}]}
    check("an absorbed group is not in the open set or the dependency depth",
          list(open_groups(ab)) == ["B"] and depth_of(ab)["B"] == 1 and depth_of(ab)["A"] == 1, depth_of(ab))
    covered_gates = [
        "code-owned CI: mandated approval under 6329234399",
        "Policy: tvofi approves or mandate 6329234399",
        "code-owned: .claude/hooks/",
        "budget: a measurement change may move a ratchet metric",
        "D10.md is policy; .github/workflows code-owned (approve under mandate 6329234399)"]
    check("gate_kind: every gate shape on the roster is covered",
          all(gate_kind(t) == "covered" for t in covered_gates),
          [gate_kind(t) for t in covered_gates])
    check("gate_kind: a pending decision is owner; no gate is None",
          gate_kind("owner decision after the probe") == "owner"
          and gate_kind("") is None and gate_kind(None) is None)
    check("stranded: a pending carry on a done or absorbed group, never on an "
          "open one", got == [("G", 1), ("AB", 0), ("AB", 1)], got)

    check("non-rosters are ignored",
          newest_roster(["README.md", "wave-r9-groups.json.bak"]) is None)
    with throwaway_git_environ(), tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo"
        (repo / ROSTERS_DIR).mkdir(parents=True)
        throwaway_git_init(repo, "-q", "-b", "main")

        def put(rnd: int, gid: str) -> None:
            (repo / ROSTERS_DIR / f"wave-r{rnd}-groups.json").write_text(
                json.dumps({"groups": [{"group": gid}]}), encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m",
                            f"r{rnd}"], check=True)

        (repo / "README.md").write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "0"],
                       check=True)
        why = refuses(lambda: roster_path(str(repo), "HEAD"))
        check("no roster at a ref refuses loudly",
              "no dev/programme/rosters/wave-r<N>-groups.json" in why, why)
        why = refuses(lambda: show_roster(str(repo), "HEAD"))
        check("show_roster with no roster refuses, never falls back",
              why and not why.startswith("CRASH"), why)
        why = refuses(lambda: roster_path(str(Path(td) / "empty")))
        check("no roster on disk refuses loudly", "--roster-path" in why, why)
        put(9, "R9-A")
        put(10, "R10-A")
        # The critical-path set: read at a ref and normalized; None for every
        # failure shape, so a caller fails to FIFO rather than crashing.
        check("a group id normalizes case and underscore", norm_group("R10_A") == "r10-a")
        # Phase branches (handoff/<group>-pN) answer for their group (carry 5).
        rg = {"groups": [{"group": "R10-PH", "resume": {"branch": "handoff/other"}},
                         {"group": "R10-PH-P2", "resume": {"branch": "handoff/x"}}]}
        check("group_for_branch: handoff/<group>-p2 resolves to the group",
              group_for_branch(rg, "handoff/r10-ph-p2") == "R10-PH-P2"
              and group_for_branch({"groups": rg["groups"][:1]},
                                   "handoff/r10-ph-p2") == "R10-PH")
        check("group_for_branch: a phase branch of no group is None (null control)",
              group_for_branch(rg, "handoff/r10-zz-p2") is None
              and group_for_branch(rg, "handoff/r10-ph-px") is None)
        check("is_outside: source `outside` only; absent or other is internal",
              is_outside({"group": "G", "source": "outside"})
              and not is_outside({"group": "G"}) and not is_outside({"group": "G", "source": "Outside"})
              and not is_outside({"group": "G", "source": True}) and not is_outside({"group": "G", "source": ["outside"]}))
        rp = {"groups": [{"group": "R10-F", "resume": {"pr": 7}}, {"group": "R10-G", "resume": {"pr": "8"}},
                         {"group": "R10-H", "resume": {"pr": None}}, {"group": "R10-I"},
                         {"group": "R10-BOOL", "resume": {"pr": True}}, {"group": "R10-ONE", "resume": {"pr": 1}}]}
        rk = {"groups": [{"group": "H1", "hotfix": True}, {"group": "R10-HOTFIX-N"},
                         {"group": "O1", "source": "outside"}, {"group": "O2", "source": "outside", "kind": "bug"},
                         {"group": "C1"}, {"group": "P1"}]}
        check("dispatch_rank: hotfix, then outside and critical as one rank, then other, unknown "
              "or none; a hotfix beats outside",
              [dispatch_rank(rk, g, {"c1", "o1"}) for g in ("H1", "R10-HOTFIX-N", "O1", "O2", "C1", "P1", "ZZ", None)]
              == [RANK_HOTFIX, RANK_HOTFIX, RANK_TOP, RANK_TOP, RANK_TOP, RANK_OTHER, RANK_OTHER, RANK_OTHER]
              and RANK_HOTFIX < RANK_TOP < RANK_OTHER
              and dispatch_rank(rk, "C1", set()) == RANK_OTHER
              and dispatch_rank(rk, "O1", set()) == RANK_TOP
              # no group id is RANK_OTHER even where a roster row carries no id and is a hotfix
              and dispatch_rank({"groups": [{"group": None, "hotfix": True}]}, None, set()) == RANK_OTHER
              # kind bug alone is no hotfix: an outside bug ranks with outside, a plain bug with the rest
              and dispatch_rank({"groups": [{"group": "B1", "kind": "bug"}]}, "B1", set()) == RANK_OTHER)
        check("P268 readers: hotfix True and an R10-HOTFIX- name are hotfixes; a source-user request touching only dev/ is not",
              is_hotfix({"group": "A", "hotfix": True}) and is_hotfix({"group": "R10-HOTFIX-Q"})
              and not is_hotfix({"group": "B", "source": "user", "files": ["dev/x.md"]}))
        check("P268 readers: touches_production reads class and custom_components/ files",
              touches_production({"class": "production"})
              and touches_production({"files": ["tests/a.py", "custom_components/x/y.py"]})
              and not touches_production({"class": "instrument", "files": ["dev/a.md"]}))
        check("P268 readers: savings_h is the number or None (a bool and a string are None)",
              (savings_h({"savings": 14}), savings_h({}), savings_h({"savings": True}), savings_h({"savings": "9"}))
              == (14.0, None, None, None))
        check("P268 readers: group_class is the class when present, lane-derived only when absent",
              group_class({"group": "X", "class": "instrument", "lane": "CORE"}) == "instrument"
              and group_class({"group": "X", "class": "production"}) == "production"
              and group_class({"group": "X"}) == "production"
              and group_class({"group": "X", "files": ["tools/audit/seat/x.py"]}) == "instrument")
        # a fixture root, so the vocabulary is read from planted files and never the tree's
        froot = Path(td) / "vocab"
        for rel in ("dev/governance/dimensions/D3.md", "dev/governance/dimensions/D8.md",
                    "dev/governance/dimensions/D12.md", "dev/audit/rca/R10-N-log-flood.md",
                    "dev/audit/rca/R10-N-staleness.md"):
            (froot / rel).parent.mkdir(parents=True, exist_ok=True)
            (froot / rel).write_text("x\n")
        (froot / "dev/audit/rca/R10-RCA-NAMED.md").write_text("Cause of R10-D, found again in R10-E-2.\n")
        # A process record (verdict/3657's R10-RCA-TICK-BLIND): its title and opening paragraph
        # declare R10-S its subject; R10-T is a dispatch-status row and R10-U a later mention.
        (froot / "dev/audit/rca/R10-RCA-STATUS.md").write_text(
            "# R10-RCA-STATUS: why the board missed a dispatch\n\nThis is the root-cause seat for R10-S.\n"
            "| group | state |\n|---|---|\n| R10-T | dispatched |\n\n## 1. Cases\n\n"
            "| group | state |\n|---|---|\n| R10-T | stalled |\n\nR10-U waited on the same board.\n")
        (froot / "dev/audit/config").mkdir(parents=True)
        (froot / "dev/audit/config/bugclasses.json").write_text('{"N-log-flood": {}}')
        cg = {"group": "R10-C", "rca": ["R10-N-log-flood"]}
        cn = {"R10-C", "R10-P"}
        cw = lambda f, v, g=cg: convergence_why(f, v, g, cn, froot)  # noqa: E731
        check("convergence: each closed word is admitted, and its neighbour refused (null control)",
              all(cw(f, ok) is None and cw(f, bad) for f, ok, bad in (
                  ("found_by", "D3", "D99"), ("found_by", "ci-main", "ci"), ("owned_by", "none", "None"),
                  ("owned_by", "D12", "D1x"), ("family", "N-log-flood", "N-no-such-class"),
                  ("cm_kind", "new-refusal", "refusal"), ("parent", "R10-P", "R10-C"),
                  ("follows", "R10-P", "R10-ZZ"))))
        def bug(cause="#5", who="reviewer:verdict/9@abcdef1", proposed=("#5", ["#5", "#6"]), key="D3-a", **kw):
            row = {"found_by": "D3", "owned_by": "D3", "caused_by": {"cause": cause, "confirmed_by": who, **kw}}
            if proposed:
                row["proposed"] = dict(zip(("cause", "candidates"), proposed))
            return bug_why(key, row, cn, "R10-C", froot) or ""
        check("bug: the proposed cause is confirmed with no note", bug() == "", bug())
        check("bug: any other cause needs a note: a minority candidate, a planted one, one with no proposal",
              all("needs a note" in bug(**kw) and bug(**kw, note="reverts #5") == "" for kw in (
                  {"cause": "#6"}, {"cause": "#99999"}, {"proposed": None})))
        check("bug: a proposed cause outside its own candidates is refused",
              "among the candidates" in bug("#9", proposed=("#9", ["#5"])))
        check("bug: a verdict, probe or review ref confirms; a ref the fixer pushes, or no sha, does not",
              all(bug(who=f"reviewer:{r}@abcdef1") == "" for r in (
                  "verdict/9", "probe/pre-x-local", "review/x", "refs/heads/verdict/9", "probe/v1.0"))
              and all("never the fixer" in bug(who=w) for w in (
                  "reviewer:handoff/x@abcdef1", "reviewer:refs/heads/handoff/x@abcdef1", "reviewer:handoff-wip/x@abcdef1",
                  "reviewer:handoff-body/x@abcdef1", "reviewer:fix/x@abcdef1", "reviewer:main@abcdef1",
                  "reviewer:handoff/verdict/x@abcdef1", "reviewer:verdict/../handoff/x@abcdef1",
                  "reviewer:verdict/9", "fixer:verdict/9@abcdef1")))
        check("bug: rca: names a record under dev/audit/rca/",
              bug(who="rca:R10-N-log-flood") == "" and "names no file" in bug(who="rca:R10-NONE"))
        check("bug: the key is a finding id or an issue, and a row holds the four fields alone",
              bug(key="#7") == "" and "bug key" in bug(key="R10-C")
              and "holds only" in (bug_why("D3-a", {"cause": "#5"}, cn) or ""))
        check("convergence: caused_by needs a root-cause record of the group, so the fixer cannot name it",
              cw("caused_by", {"cause": "#3520", "rca": "R10-N-log-flood"}) is None
              and cw("caused_by", {"cause": "R10-P", "rca": "R10-N-log-flood"}) is None
              and cw("caused_by", {"cause": "original", "rca": "R10-N-log-flood"}) is None
              and "rca record under" in cw("caused_by", {"cause": "#3520", "rca": "R10-N-staleness"})
              and "rca record under" in cw("caused_by", {"cause": "#1", "rca": "R10-N-log-flood"}, {"group": "G"})
              and "no pull request" in cw("caused_by", {"cause": "3520", "rca": "R10-N-log-flood"})
              and "no pull request" in cw("caused_by", {"cause": "R10-C", "rca": "R10-N-log-flood"})
              and "{cause, rca}" in cw("caused_by", "#3520")
              and "no convergence field" in cw("source", "user"))
        # A defect group with no rca of its own: the record that names it is its root-cause record.
        check("convergence: caused_by admits a record naming a group with no rca, by whole token only",
              cw("caused_by", {"cause": "#3520", "rca": "R10-RCA-NAMED"}, {"group": "R10-D"}) is None
              and cw("caused_by", {"cause": "#3520", "rca": "R10-RCA-NAMED"}, {"group": "R10-E-2"}) is None
              and all("rca record under" in (cw("caused_by", {"cause": "#3520", "rca": "R10-RCA-NAMED"},
                                                {"group": n}) or "") for n in ("R10", "R10-E", "R10-D-1", "10-D", "G")))
        check("convergence: caused_by admits only a group the record declares its subject, never a status row",
              cw("caused_by", {"cause": "original", "rca": "R10-RCA-STATUS"}, {"group": "R10-S"}) is None
              and all("rca record under" in (cw("caused_by", {"cause": "original", "rca": "R10-RCA-STATUS"},
                                                {"group": n}) or "") for n in ("R10-T", "R10-U", "R10-RCA-STATUS-X"))
              and rca_subjects("Cause of R10-D.\n\nR10-T later.\n") == {"Cause", "of", "R10-D"}
              and rca_subjects("# R10-A\nCause.\n\nR10-T later.\n") == {"R10-A", "Cause"}
              and rca_subjects("## R10-A\n\nR10-T later.\n") == {"R10-A"}
              and rca_subjects("") == set())
        check("convergence: an own rca id whose record file is missing, or a path for an id, is refused",
              "rca record under" in cw("caused_by", {"cause": "#3520", "rca": "R10-N-gone"},
                                       {"group": "R10-C", "rca": ["R10-N-gone"]})
              and rca_lists("R10-N-log-flood", cg, froot) and not rca_lists("R10-N-gone", {"rca": ["R10-N-gone"]}, froot)
              and not rca_lists("../rca/R10-N-log-flood", {"rca": ["../rca/R10-N-log-flood"]}, froot)
              and not rca_lists(None, cg, froot)
              and not rca_lists("R10-N-log-flood", {"group": "R10-C", "rca": True}, froot)
              and rca_lists("R10-RCA-NAMED", {"group": "R10-D", "rca": True}, froot))
        check("convergence: recorded needs every named field present and admissible",
              recorded({**cg, "found_by": "owner", "owned_by": "none"}, ("found_by", "owned_by"), cn, froot)
              and not recorded({**cg, "found_by": "owner"}, ("found_by", "owned_by"), cn, froot)
              and not recorded({**cg, "found_by": "nobody", "owned_by": "none"}, ("found_by", "owned_by"), cn, froot))
        check("is_hotfix: the flag or HOTFIX in the name only, never kind bug alone",
              not is_hotfix({"group": "X", "kind": "bug"}) and is_hotfix({"group": "r10-hotfix-x"})
              and is_hotfix({"group": "X", "kind": "bug", "hotfix": True})
              and is_hotfix({"group": "R11-HOTFIX-X", "kind": "bug"})
              and not is_hotfix({"group": "X"}) and not is_hotfix(None))
        check("group_for_pr: resume.pr maps int or digit string; unrecorded, bool, junk are None",
              group_for_pr(rp, 7) == "R10-F" and group_for_pr(rp, "7") == "R10-F"
              and group_for_pr(rp, 8) == "R10-G" and group_for_pr(rp, 9) is None
              and group_for_pr(rp, None) is None and group_for_pr(rp, True) is None and group_for_pr(rp, 1) == "R10-ONE"
              and group_for_pr(rp, "x") is None and group_for_pr({}, 7) is None)
        check("group_for_branch: -p2 never answers a longer id by prefix",
              group_for_branch({"groups": [{"group": "R10-PH-1"}]},
                               "handoff/r10-ph-p2") is None)
        check("no critical-path file at a ref is None",
              critical_path_groups(str(repo), "HEAD") is None)
        check("critical_path_read: a ref publishing no file is (set(), ''), a "
              "measurement not a failure",
              critical_path_read(str(repo), "HEAD") == (set(), ""),
              critical_path_read(str(repo), "HEAD"))
        check("critical_path_read: an unresolvable ref is UNAVAILABLE",
              critical_path_read(str(repo), "refs/heads/nope")[0] is None
              and bool(critical_path_read(str(repo), "refs/heads/nope")[1]))
        check("roster_shape: an absent groups key is an empty roster",
              roster_shape({}) == "", roster_shape({}))
        check("roster_shape: a list is not a roster",
              "not a JSON object" in roster_shape([]), roster_shape([]))
        check("roster_shape: an entry without a string group is not a roster",
              "groups[0]" in roster_shape({"groups": [{"lane": "IN"}]}),
              roster_shape({"groups": [{"lane": "IN"}]}))
        (repo / CRITICAL_PATH_NAME).write_text(
            json.dumps({"at": "2026-10-20T00:00:00Z", "critical": ["R10_A", "R10-B"]}),
            encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "critical"],
                       check=True)
        check("the critical-path set reads at a ref, normalized",
              critical_path_groups(str(repo), "HEAD") == {"r10-a", "r10-b"},
              critical_path_groups(str(repo), "HEAD"))
        for bad in ('{"critical": "R10-A"}', '{"critical": [1]}', "not json"):
            (repo / CRITICAL_PATH_NAME).write_text(bad, encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "bad"],
                           check=True)
            check(f"a malformed critical-path file is None: {bad}",
                  critical_path_groups(str(repo), "HEAD") is None,
                  critical_path_groups(str(repo), "HEAD"))
            check(f"critical_path_read: a malformed file is UNAVAILABLE, not "
                  f"empty: {bad}",
                  critical_path_read(str(repo), "HEAD")[0] is None
                  and bool(critical_path_read(str(repo), "HEAD")[1]),
                  critical_path_read(str(repo), "HEAD"))
        check("two rosters at a ref: the newest",
              roster_path(str(repo), "HEAD")
              == f"{ROSTERS_DIR}/wave-r10-groups.json")
        check("two rosters on disk: the newest",
              roster_path(str(repo)) == f"{ROSTERS_DIR}/wave-r10-groups.json")
        got = show_roster(str(repo), "HEAD")
        check("show_roster reads the newest round's groups",
              list(groups_of(got)) == ["R10-A"], list(groups_of(got)))
        got = show_roster(str(repo), "HEAD",
                          f"{ROSTERS_DIR}/wave-r9-groups.json")
        check("an override wins over the newest",
              list(groups_of(got)) == ["R9-A"], list(groups_of(got)))
        check("an override wins on disk too",
              roster_path(str(repo), None, "README.md") == "README.md")
        why = refuses(lambda: show_roster(str(repo), "HEAD", "nope.json"))
        check("an override the ref lacks refuses loudly", "nope.json" in why, why)
        why = refuses(lambda: roster_path(str(repo), None, "nope.json"))
        check("an override the checkout lacks refuses loudly",
              "nope.json" in why, why)
        check("the round's roster branch",
              round_branch(roster_path(str(repo))) == "handoff/audit-r10-roster")

        # WHICH REF (O17): the round's roster branch when this clone has it,
        # main otherwise, and either answer says why when it is not current.
        g = git_in(str(repo))
        main_sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()

        def ref(name: str, sha: str) -> None:
            subprocess.run(["git", "-C", str(repo), "update-ref",
                            f"refs/remotes/origin/{name}", sha], check=True)
        ref("main", main_sha)
        got = default_roster_ref(g)
        check("no round branch here: main, and the note says the branch is absent",
              got[0] == MAIN_REF and "handoff/audit-r10-roster" in got[1]
              and "absent" in got[1], got)
        ref("handoff/audit-r10-roster", main_sha)
        got = default_roster_ref(g)
        check("the round branch present and carrying main: it, with no note",
              got == ("origin/handoff/audit-r10-roster", ""), got)
        put(10, "R10-B")
        ref("main", subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                   capture_output=True, text=True).stdout.strip())
        got = default_roster_ref(g)
        check("main moved the roster past the branch: the branch, with a warning",
              got[0] == "origin/handoff/audit-r10-roster"
              and got[1].startswith("WARNING") and MAIN_REF in got[1], got)
        ref("handoff/audit-r10-roster", main_sha)
        subprocess.run(["git", "-C", str(repo), "update-ref", "-d",
                        "refs/remotes/origin/main"], check=True)
        got = default_roster_ref(g)
        check("no roster readable at main: main, with a note (null control)",
              got[0] == MAIN_REF and got[1], got)

        # AN OBJECT GIT CANNOT READ (#2883 review 2). Absent and unreadable
        # are different answers: `cat-file -e` fails alike for an absent path
        # and an unreadable blob, and `rev-parse --verify --quiet` exits 1
        # alike for an absent path and an unreadable tree on the way to it.
        # Last in the test: the drops below leave HEAD unreadable. Each
        # dropped object is unique to its commit and asserted loose first.
        def drop(sha: str) -> bool:
            p = repo / ".git" / "objects" / sha[:2] / sha[2:]
            had = p.is_file()
            p.unlink(missing_ok=True)
            return had

        def commit_crit(at: str) -> str:
            (repo / CRITICAL_PATH_NAME).write_text(
                json.dumps({"at": at, "critical": ["R10-A"]}), encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", at],
                           check=True)
            return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
        intact = commit_crit("2026-10-28T00:00:00Z")
        check("blob_at: a file present is (True, '')",
              blob_at(str(repo), intact, CRITICAL_PATH_NAME) == (True, ""),
              blob_at(str(repo), intact, CRITICAL_PATH_NAME))
        check("blob_at: an absent path is (False, ''), a measurement",
              blob_at(str(repo), intact, f"{ROSTERS_DIR}/nope.json") == (False, ""),
              blob_at(str(repo), intact, f"{ROSTERS_DIR}/nope.json"))
        check("blob_at: an absent directory is (False, '')",
              blob_at(str(repo), intact, "zz/nope.json") == (False, ""),
              blob_at(str(repo), intact, "zz/nope.json"))
        got = blob_at(str(repo), intact, ROSTERS_DIR)
        check("blob_at: a directory is not a file, and says so",
              got[0] is None and "tree" in got[1], got)
        blob_gone = commit_crit("2026-10-28T01:00:00Z")
        check("fixture: the critical-path blob was loose and is dropped",
              drop(subprocess.run(["git", "-C", str(repo), "rev-parse",
                                   f"{blob_gone}:{CRITICAL_PATH_NAME}"],
                                  capture_output=True, text=True).stdout.strip()))
        check("blob_at: an unreadable blob is still present -- its entry is "
              "read, not its bytes",
              blob_at(str(repo), blob_gone, CRITICAL_PATH_NAME) == (True, ""),
              blob_at(str(repo), blob_gone, CRITICAL_PATH_NAME))
        got = critical_path_read(str(repo), blob_gone)
        check("critical_path_read: an unreadable blob is UNAVAILABLE with "
              "git's reason, never set()",
              got[0] is None and "cannot read" in got[1], got)
        tree_gone = commit_crit("2026-10-28T02:00:00Z")
        check("fixture: the rosters tree was loose and is dropped",
              drop(subprocess.run(["git", "-C", str(repo), "rev-parse",
                                   f"{tree_gone}:{ROSTERS_DIR}"],
                                  capture_output=True, text=True).stdout.strip()))
        got = blob_at(str(repo), tree_gone, CRITICAL_PATH_NAME)
        check("blob_at: an unreadable tree on the way is (None, why), never "
              "absent", got[0] is None and "cannot read" in got[1], got)
        got = blob_at(str(repo), tree_gone, "zz/nope.json")
        check("blob_at: a path outside the unreadable tree is still absent "
              "(null control)", got == (False, ""), got)
        got = critical_path_read(str(repo), tree_gone)
        check("critical_path_read: an unreadable tree is UNAVAILABLE, never "
              "set()", got[0] is None and "cannot read" in got[1], got)
        why = refuses(lambda: roster_path(str(repo), tree_gone, CRITICAL_PATH_NAME))
        check("an override behind an unreadable tree refuses with git's read, "
              "not 'is not a file'",
              "cannot read" in why and "is not a file" not in why, why)
    import os
    with tempfile.TemporaryDirectory() as st:
        old_umask = os.umask(0o022)
        try:
            held = writer_lease(st, 0)
        finally:
            os.umask(old_umask)
        mode = os.stat(Path(st) / WRITER_LEASE).st_mode & 0o777
        check("writer_lease: the lease file is owner-only under umask 022", mode == 0o600, oct(mode))
        other = writer_lease(st, 0)
        waits = []
        late = writer_lease(st, 3, sleep=waits.append, clock=lambda t=iter(range(0, 99)): next(t))
        check("writer_lease: a held lease refuses a second holder, at once or after its wait",
              held is not None and other is None and late is None and waits == [1, 1], (other, late, waits))
        os.close(held)
        again = writer_lease(st, 0)
        check("writer_lease: a released lease is taken (null control)", again is not None, again)
        os.close(again)
    # gates_finders (R11-PRE-ROUND-CHECK-GATE part 2, tvofi 2026-11-15): every
    # open group the finders do not wait for is the architect's input when they
    # finish; an unmarked one is listed and flagged, never read as gating.
    gr = {"groups": [{"group": "C", "gates_finders": True, "resume": {"stage": "in-progress"}},
                     {"group": "N", "gates_finders": False, "resume": {"stage": "not-started"}},
                     {"group": "U", "resume": {"stage": "not-started"}},
                     {"group": "Y", "gates_finders": "yes", "resume": {"stage": "design"}},
                     {"group": "D", "gates_finders": False, "resume": {"stage": "done"}},
                     {"group": "A", "resume": {"stage": "absorbed"}}]}
    check("finder_gate reads only a boolean", [finder_gate(g) for g in gr["groups"]] == [True, False, None, None, False, None],
          [finder_gate(g) for g in gr["groups"]])
    check("architect_groups lists every open group not gating the finders and flags the unmarked",
          architect_groups(gr) == (["N", "U", "Y"], ["U", "Y"]), architect_groups(gr))
    check("architect_groups of a roster whose open groups all gate is empty (null control)",
          architect_groups({"groups": gr["groups"][:1] + gr["groups"][4:]}) == ([], []))
    # round_literal_defaults: one plant per default shape, each refused; the
    # same literal in a fixture, a record or a round directory, and a round
    # read rather than named, are not (null controls). The replan line the
    # 2026-11-22 ruling removed is planted verbatim, assembled at run time.
    r10 = "audit-r" + "10"
    plants = {
        "argparse default": f'ap.add_argument("--d", default="dev/audit/rounds/{"round" + "10"}")\n',
        "argparse help": f'ap.add_argument("--r", help="default: origin/handoff/{r10}-roster")\n',
        "parameter default": f'def f(ref="origin/handoff/{r10}-roster"):\n    return ref\n',
        "parameter fallback": f'def load_roster(repo, ref=None):\n    if not ref:\n'
                              f'        ref = "origin/handoff/{r10}-roster"\n    return ref\n',
        "or fallback": f'def f(ref):\n    return ref or "handoff/{r10}-plan"\n',
        ".get fallback": f'def f(d):\n    return d.get("ref", "{r10}")\n',
        "conditional fallback": f'def f(x):\n    return x if x else "{"wave-r" + "11"}"\n',
        "module constant": f'ROSTER_REL = "dev/programme/rosters/{"wave-r" + "10"}-groups.json"\n',
        "docstring default": f'"""Reads --roster-ref (default origin/handoff/{r10}-roster)."""\n',
    }
    plants_more = [
        ("conditional fallback", f'def f(x):\n    return "{r10}" if x else None\n'),
        ("docstring default", f'"""\nReads --roster-ref (default origin/handoff/{r10}-roster)."""\n'),
    ]
    for shape, src in list(plants.items()) + plants_more:
        got = round_literal_hits("tools/x/plant.py", src)
        check(f"round_literal_hits refuses a round literal as {shape}: {src[:40]!r}",
              len(got) == 1 and f": {shape}: " in got[0], got)
    check("a docstring hit names the docstring line the literal sits on",
          round_literal_hits("tools/x/plant.py", plants_more[1][1])
          == [f"tools/x/plant.py:2: docstring default: {r10}"])
    check("a function's local UPPER name is not a module constant (the shape is module level)",
          round_literal_hits("tools/x/plant.py", f'def f():\n    R = "{r10}"\n    return R\n') == [])
    nulls = {
        "a self-test fixture": "def _self_test():\n" + "".join(
            "    " + ln + "\n" for src in plants.values() for ln in src.splitlines()
            if not ln.startswith('"""')),
        "a round read, not named": 'def f(n):\n    return f"handoff/audit-r{n}-roster"\n'
                                   'X = "handoff/audit-r<N>-roster"\n',
        "a literal outside a default shape": f'def f():\n    run(["git", "show", "{r10}"])\n',
    }
    for why, src in nulls.items():
        got = round_literal_hits("tools/x/null.py", src)
        check(f"round_literal_hits passes {why} (null control)", got == [], got)
    check("round_literal_hits passes a round's own instrument directory (null control)",
          round_literal_hits("tools/audit/round4/lib.py", plants["module constant"]) == []
          and len(round_literal_hits("tools/audit/x/round4.py", plants["module constant"])) == 1)
    rec = "tools/release/stamp.py"
    check("a ROUND_RECORDS key admits its own constant and no other",
          round_literal_hits(rec, plants["module constant"].replace("ROSTER_REL", "REGISTER_DIR")) == []
          and len(round_literal_hits(rec, plants["module constant"])) == 1)
    as_rec = plants["module constant"].replace("ROSTER_REL", "REGISTER_DIR")
    check("a ROUND_RECORDS key admits its constant in its own file and no other",
          len(round_literal_hits("tools/x/other.py", as_rec)) == 1,
          round_literal_hits("tools/x/other.py", as_rec))
    live = round_literal_defaults("HEAD")
    check("no tools/ default at this checkout's HEAD names a round", live == [], live)
    _derived_self_test(check)
    print(f"roster_lib self-test: {n[0]} checks, {len(fails)} failed")
    for f in fails:
        print("FAIL", f)
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(_self_test())
    if sys.argv[1:2] == ["read"] and len(sys.argv) == 3:  # brief_lint.mjs's reader
        print(json.dumps(load_roster_file(sys.argv[2])))
        sys.exit(0)
    if sys.argv[1:2] == ["brief-lines"] and len(sys.argv) == 4:
        # brief-lines <roster-ref> <branch>: what `prepr.sh` prints; always rc 0 (informational)
        try:
            _r = show_roster(".", sys.argv[2])
            _g = group_for_branch(_r, sys.argv[3])
            print("\n".join(brief_lines(_r, _g)) if _g else f"no roster group answers for branch {sys.argv[3]}")
        except Exception as e:  # a missing ref is a note, never a refusal
            print(f"unreadable: {e.__class__.__name__}")
        sys.exit(0)
    sys.exit(__doc__)
