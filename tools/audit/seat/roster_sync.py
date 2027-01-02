#!/usr/bin/env python3
"""The roster-sync reconciler: derive the factual half of `resume` from the repository.

    python3 tools/audit/seat/roster_sync.py [--repo OWNER/REPO] [--checkout DIR]
        [--roster-ref GITREF | --roster-file PATH] [--roster-path PATH]
        [--branch BR] [--pr-state FILE] [--limit N] [--worktree DIR]
        [--lint-cwd DIR] [--message MSG] [--apply]
    python3 tools/audit/seat/roster_sync.py --self-test

WHY. `resume.stage` is a human claim and nothing compared it with the refs:
twelve complete handoffs sat unopened for up to 96 h while the roster recorded
stale stages. This step is that comparison, run every pass by
`state_docs.py beat --apply`, and it derives only what a read measures:

  MERGED   a group whose branch answers for a merged pull request is `done` at
           that merge commit (`resume.commit`); a merge first observed in this
           pass also has its body's `Carry: <GROUP>` items appended to the
           destination group's `carry` array. A group that still owes a
           carry (`roster_lib.pending_carries`) is written `carries-open`
           instead, the rule `roster_edit.py set-stage` shares (#2733).
           HELD: a group that still owns an open issue nothing else would
           own is written `carries-open` instead. `hold_open` asks carry_audit's
           `--issues` test at the transition rather than by a later
           sweep, so the merge never orphans its issue; a person disposes
           the issue and sets `done`.
  OPEN     a group whose branch answers for an open pull request is
           `in-progress`, with the number in `resume.pr`.
  no PR    a branch with no open or merged pull request makes no change:
           absence is not evidence, and a closed-unmerged PR is no evidence
           either.

It never overwrites a human disposition. Only a stage in DERIVABLE_STAGES is
rewritten; every other stage -- `deferred`, `refused`, `refuted`, `absorbed`,
`carries-open`, `rca-done`, and any wording a later roster introduces -- is left alone and
printed as skipped. The self-test refuses a stage the tree's rosters carry
that neither tuple classifies, so a new wording is classified deliberately.

BRANCH MATCHING: the topic is the basename of `resume.branch` (else the
lowercased group id). A pull request's head matches when its name, minus a
`handoff-body/`, `handoff/` or `fix/` prefix, equals the topic or starts with
`<topic>-`. A trailing `-pr` needs no strip of its own: `<topic>-pr` already starts with `<topic>-`.
A head two groups' topics match belongs to the LONGER topic only, so a
sibling's pull request (`r10-deeplink-census` against `r10-deeplink`) never
decides the shorter group's stage.

BRIEF-CHANGED is the handoff pin. The first pass that sees a group's open pull
request records a digest of its brief and carries in `resume.brief_pin`; every
later pass prints `BRIEF-CHANGED <group>` while the group is open and differs.
The pin is not moved, and a new pull request number takes a new one.

RECORD-INVALID is the commit predicate. Every `resume.commit` is resolved by
prefix (`git rev-parse --disambiguate`) in the checkout and must name one commit,
and a done group's must be an ancestor of `origin/main` (an open group's records
its handoff head, which is not yet). An unresolvable, ambiguous or off-main record is printed as
`RECORD-INVALID <group> <why>`. It is a finding about the record, not a
refusal of the pass, so it never stops the derived writes.

THE WRITE PATH is `roster_edit.py`'s, not a second one: its ops, its
load-validate-dump (`dump`) and its lint gate, through the one
`write_roster()` both callers use, push race included. A dry run is the default; `--apply`
writes. `--roster-file` is a read-only source: a file has no branch to push,
so `--apply` with it is refused.

OFFLINE. `--pr-state FILE` replaces the `gh pr list` read with recorded output
(the same shape: `number`, `state`, `headRefName`, `mergeCommit`).
`--issue-state FILE` (`{"<n>": "open" | "closed"}`) replaces the issue reads the hold
makes, so the self-test reaches no network. An issue it does not name is read
as open, the hold's own fail-safe direction. An unreadable read -- gh failing, a malformed
row, a missing file -- is `UNREADABLE` and a refusal, never "no mismatches".
The `gh` window is bounded by --limit and says when it is full: a pull request
older than the window is not measured, and the rule above leaves the group
unchanged rather than guessing.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

SELF = "tools/audit/seat/roster_sync.py"
SEAT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEAT))
sys.path.insert(0, str(SEAT.parent))
import carry_audit  # noqa: E402  the one `Carry:` parser; a second is refused
import ref_privacy  # noqa: E402  a ref or message never names this host (#2310)
import roster_edit  # noqa: E402  the one write path: dump, commit, lint gate
import roster_lib  # noqa: E402  which roster, and what a done stage is
import topic_grammar  # noqa: E402  the topic grammar's one owner

#: The stages a repository measurement may touch: the registry's closeable
#: view, imported rather than declared, so the reconciler and the writer cannot
#: disagree about a word. A stage outside it is a human disposition -- or an
#: unclassified word a hand-edited roster carries -- and is left alone.
DERIVABLE_STAGES = roster_lib.DERIVABLE
#: The human dispositions, named so a skip can say which rule protected it.
#: Not exhaustive by design: anything unclassified is protected too, and the
#: self-test refuses a roster stage the registry does not classify.
#: `deferred` and `refuted` are the tree's own rosters' words; `refused` and
#: `absorbed` are the orchestrator's (`rca-done` is a closed
#: stage in the registry's DONE view, not a disposition).
#: `carries-open`: the group's code is done but it still owns open carries (or,
#: written by `hold_open`, an open issue nothing else owns); a disposition, so
#: a merged PR must not turn it into `done`. It is not
#: `in-progress`, so `pr_cap.py` (WIP_STAGE equality) does not count it.
PROTECTED_STAGES = roster_lib.DISPOSITION


def roster_sizes(root) -> dict:
    """{size: the roster file carrying it} over every wave roster at `root`.

    The durations model IS the size vocabulary (R10-ORCH-ROSTER-SCHEMA), so
    this is the reading a drift check dials: a size a roster carries and the
    model does not is one `replan.build_plan` refuses with a PlanError, seen
    before it happens. `None` is not a size -- the r9 roster carries none and
    the planner defaults an absent one to M -- so it is skipped.
    """
    seen: dict[str, str] = {}
    for path in sorted((Path(root) / roster_lib.ROSTERS_DIR)
                       .glob("wave-*-groups.json")):
        groups = json.loads(path.read_text(encoding="utf-8")).get("groups", [])
        for g in groups:
            size = g.get("size")
            if size is not None:
                seen.setdefault(size, path.name)
    return seen


def unmodelled_sizes(seen: dict, model) -> dict:
    """The part of `seen` the duration model does not key: the drift."""
    return {s: w for s, w in seen.items() if s not in model}
#: The branch prefixes a topic is read past (BRANCH MATCHING above).
PREFIXES = ("handoff-body/", "handoff/", "fix/")
OPEN, MERGED, CLOSED = "OPEN", "MERGED", "CLOSED"
DEFAULT_LIMIT = 1000
SHA_RE = roster_edit.SHA_RE  # the one sha grammar: a second spelling is refused
#: A carry item is prose in the roster's array; the parser returns it as a
#: bullet, so the marker is dropped and the item's own words are kept.
BULLET = re.compile(r"\A\s*(?:[-*+]|\d+[.)])\s+")


class Refuse(Exception):
    """A guard refusal with its reason; the caller prints it, fail-closed."""


def run(cmd, cwd=None, input_text=None) -> str:
    r = subprocess.run(cmd, cwd=cwd, input=input_text, capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise Refuse(f"{' '.join(cmd)} (in {cwd or '.'}) failed: "
                     f"{(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


# ------------------------------------------------------------------- the read
class PR(NamedTuple):
    number: int
    state: str
    head: str
    merge_commit: str | None
    body: str | None


def normalize_pr(row, where: str) -> PR:
    """One pull-request row of the gh shape. A row that does not read is a
    refusal: a silently dropped row is a merge this pass would not see."""
    if not isinstance(row, dict):
        raise Refuse(f"UNREADABLE {where}: not an object")
    try:
        number = int(row["number"])
    except (KeyError, TypeError, ValueError):
        raise Refuse(f"UNREADABLE {where}: no integer number")
    state = str(row.get("state") or "").upper()
    if state not in (OPEN, MERGED, CLOSED):
        raise Refuse(f"UNREADABLE {where} (#{number}): state {state!r}")
    head = row.get("headRefName") or row.get("head") or ""
    if not isinstance(head, str) or not head:
        raise Refuse(f"UNREADABLE {where} (#{number}): no head branch")
    mc = row.get("mergeCommit")
    if isinstance(mc, dict):
        mc = mc.get("oid")
    if mc is None:
        mc = row.get("merge_commit")
    if mc is not None and not SHA_RE.match(str(mc)):
        raise Refuse(f"UNREADABLE {where} (#{number}): merge commit {mc!r}")
    body = row.get("body")
    return PR(number, state, head, None if mc is None else str(mc), body)


def load_prs(repo: str, pr_state: str | None, limit: int) -> tuple[list[PR], str]:
    """Every pull request the read returns, and the line saying what was read.

    Fail-closed: a failed `gh`, an unparseable fixture or a
    malformed row refuses the pass rather than reporting "no mismatches".
    """
    if pr_state:
        try:
            rows = json.loads(Path(pr_state).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Refuse(f"UNREADABLE --pr-state {pr_state}: {e}")
        if not isinstance(rows, list):
            raise Refuse(f"UNREADABLE --pr-state {pr_state}: not a list")
        note = f"pull requests: {len(rows)} read offline from --pr-state"
    else:
        r = subprocess.run(
            ["gh", "pr", "list", "--repo", repo, "--state", "all", "--limit",
             str(limit), "--json", "number,state,headRefName,mergeCommit,body"],
            capture_output=True, text=True)
        if r.returncode:
            raise Refuse(f"UNREADABLE gh pr list ({repo}): "
                         f"{(r.stderr or r.stdout).strip()[:300]}")
        try:
            rows = json.loads(r.stdout)
        except ValueError as e:
            raise Refuse(f"UNREADABLE gh pr list ({repo}): {e}")
        note = f"pull requests: {len(rows)} read from {repo} (--limit {limit})"
        if len(rows) >= limit:
            note += ("; WINDOW FULL: older pull requests are not measured, so "
                     "a branch whose pull request predates it makes no change")
    return [normalize_pr(r, f"row {i}") for i, r in enumerate(rows)], note


def pr_body(pr: PR, repo: str, pr_state: str | None) -> str:
    """The merged pull request's body: in the fixture when it carries one,
    else one targeted read. A failed read refuses the pass."""
    if pr.body is not None:
        return pr.body
    r = subprocess.run(["gh", "api", f"repos/{repo}/pulls/{pr.number}",
                        "--jq", ".body"], capture_output=True, text=True)
    if r.returncode:
        raise Refuse(f"UNREADABLE gh api pulls/{pr.number}: "
                     f"{(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


# --------------------------------------------------------------- the derive
def norm_head(name: str) -> str:
    """A pull request's head branch as the topic it answers for: one working
    prefix off (BRANCH MATCHING; a trailing `-pr` is the `<topic>-` arm's)."""
    for prefix in PREFIXES:
        if name.startswith(prefix):
            return name[len(prefix):]
    return name


def topic_of(group: dict) -> str:
    """The topic a group's work is named after: `resume.branch`'s basename,
    else the lowercased group id."""
    branch = (group.get("resume") or {}).get("branch")
    if branch:
        return branch.rstrip("/").rsplit("/", 1)[-1]
    return str(group.get("group") or "").lower()


WHAT_IT_HOLDS = re.compile(r"(?im)^##\s+What it holds\b[^\n]*\n(.*?)(?=^##\s+|\Z)", re.S)


def batch_members_of(body: str) -> list[tuple[str, str]]:
    """(item, reviewed_sha) rows from batch_build.py's `## What it holds` table."""
    m = WHAT_IT_HOLDS.search(body or "")
    if not m:
        return []
    rows: list[tuple[str, str]] = []
    for raw in m.group(1).splitlines():
        line = raw.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        first = cells[0]
        if not first or first.lower() in ("item", "group", "member", "pr"):
            continue
        if all(set(c) <= set("-: ") for c in cells if c):
            continue
        sha = cells[1] if SHA_RE.match(cells[1]) else ""
        rows.append((first, sha))
    return rows


def resolve_batch_groups(roster: dict, body: str) -> list[str]:
    """Ordered deduplicated roster group ids named in a batch PR's `## What it holds` table."""
    members = batch_members_of(body)
    if not members:
        return []
    groups = roster.get("groups", [])
    by_id = {g["group"]: g for g in groups}
    by_norm = {roster_lib.norm_group(g["group"]): g["group"] for g in groups}
    topics = {g["group"]: topic_of(g) for g in groups}
    found: list[str] = []
    for item, sha in members:
        gids: list[str] = []
        if item in by_id:
            gids = [item]
        elif roster_lib.norm_group(item) in by_norm:
            gids = [by_norm[roster_lib.norm_group(item)]]
        elif sha:
            hits = [g["group"] for g in groups
                    if (c := (g.get("resume") or {}).get("commit") or "")
                    and (c == sha or c.startswith(sha) or sha.startswith(c))]
            if len(hits) == 1:
                gids = hits
        pr_tok = re.sub(r"^(?:pr-|#)", "", item, flags=re.I)
        if not gids and pr_tok.isdigit():
            g = roster_lib.group_for_pr(roster, pr_tok)
            if g:
                gids = [g]
        if not gids:
            gids = topic_grammar.owner_topic(norm_head(topic_grammar.base(item)), topics)
        for gid in gids:
            if gid not in found:
                found.append(gid)
    return found


def matches(roster: dict, prs: list[PR]) -> dict[str, list[PR]]:
    """group id -> the pull requests whose normalized head or merged batch
    `## What it holds` table answers for it.

    A head is the longest matching topic's alone: `r10-stale-paths-2` is
    R10-STALE-PATHS-2's, never also R10-STALE-PATHS's, whose topic it only
    extends. Groups sharing one topic share its pull requests."""
    topics = {g["group"]: topic_of(g) for g in roster.get("groups", [])}
    out: dict[str, list[PR]] = {gid: [] for gid, t in topics.items() if t}
    for pr in prs:
        name = norm_head(pr.head)
        for gid in topic_grammar.owner_topic(name, topics):
            out[gid].append(pr)
    for pr in prs:
        if pr.state == MERGED and pr.body:
            for gid in resolve_batch_groups(roster, pr.body):
                hits = out.get(gid)
                if hits is not None and pr not in hits:
                    hits.append(pr)
    return {gid: sorted(v, key=lambda p: p.number) for gid, v in out.items()}


def chosen(hits: list[PR]) -> PR | None:
    """The pull request that decides a group's stage: an open one wins (work
    is in flight), else the newest merged one; a closed-unmerged PR decides
    nothing."""
    opened = [p for p in hits if p.state == OPEN]
    if opened:
        return max(opened, key=lambda p: p.number)
    merged = [p for p in hits if p.state == MERGED]
    return max(merged, key=lambda p: p.number) if merged else None


class Change(NamedTuple):
    group: str
    stage: str
    pr: int
    merge_commit: str | None
    was: str | None
    state: str
    held: tuple = ()  # the open issues a `carries-open` hold keeps owned


#: The stage a merge writes in place of `done` while the group still owns an
#: open issue nothing else owns: a disposition, so no later pass rewrites it.
HOLD_STAGE = "carries-open"


def hold_open(roster: dict, changes: list[Change], dests_for,
              legacy: dict | None = None) -> list[Change]:
    """`changes` with each `done` whose group would orphan an issue written
    `HOLD_STAGE` instead, the issues it keeps in `held`.

    The test is carry_audit's own (`orphaned`, the `sweep --issues` test),
    never a second copy, asked of the roster this pass leaves: `dests_for`
    builds the owners from it, so groups closing together do not count as
    each other's owner. The projection reads `legacy`, the cut-over set
    derive() judged with, or a legacy-only group would project
    `carries-open`, live, and own its own issue. Eight round-10 issues lost
    their owner at this transition and were found only by a later sweep,
    which read main's stale roster and missed three
    (R10-RCA-ROSTER-SYNC-ORPHANS)."""
    if not any(c.stage == "done" for c in changes):
        return changes
    projected = copy.deepcopy(roster)
    apply_plan(projected, changes, [], legacy)
    dests = dests_for(projected)
    groups = roster_lib.groups_of(roster)
    out = []
    for c in changes:
        held = carry_audit.orphaned(dests, groups[c.group]) if c.stage == "done" else []
        out.append(c._replace(stage=HOLD_STAGE, held=tuple(held)) if held else c)
    return out


def issue_reader(repo: str, issue_state: str | None):
    """carry_audit's issue reader, its refusals this module's: a failed read
    refuses the pass, as every read here does, and never escapes as the
    SystemExit carry_audit refuses with, which would kill a beat's loop."""
    try:
        read = carry_audit.issue_reader(repo, issue_state)
    except ValueError as e:
        raise Refuse(f"UNREADABLE {e}")

    def state(n: int):
        try:
            return read(n)
        except SystemExit as e:
            raise Refuse(f"UNREADABLE issue #{n}: {e}")
    return state


def derive(roster: dict, prs: list[PR], legacy: dict | None = None
           ) -> tuple[list[Change], list[tuple], list[PR]]:
    """(changes, skips, transitions): the stage writes a read supports, the
    groups a human disposition protected, and the merged pull requests whose
    group moves to done in this pass -- the only bodies read for `Carry:`.

    The registry decides what a stage allows. A disposition is skipped. A
    closed stage is a settled record and is left alone in both arms. A live
    claim (`review`, `in-review`) is left alone while its pull request is open
    and closed to `done` on the merge -- the transition that keeps a merged
    group from being stranded open. Every other derivable stage follows the
    read. An open pull request makes it `in-progress`; a merge makes it `done`
    -- or `carries-open` while the group still owes a carry
    (`roster_lib.closing_stage` over `legacy`, the roster's cut-over carries:
    the one rule `roster_edit.py set-stage` applies too; #2733 (b)).
    """
    by_group = matches(roster, prs)
    changes: list[Change] = []
    skips: list[tuple] = []
    transitions: list[PR] = []
    for g in roster.get("groups", []):
        gid = g["group"]
        resume = g.get("resume") or {}
        stage = resume.get("stage")
        pr = chosen(by_group.get(gid) or [])
        if pr is None:
            continue
        if stage not in DERIVABLE_STAGES:
            why = ("a human disposition"
                   if stage in PROTECTED_STAGES else
                   "unclassified: the writer refuses it and no read derives it")
            skips.append((gid, stage, pr, why))
            continue
        if stage in roster_lib.DONE_STAGES:
            continue
        if pr.state == OPEN:
            if stage in roster_lib.LIVE_CLAIM:
                continue
            if stage != "in-progress" or resume.get("pr") != pr.number:
                changes.append(Change(gid, "in-progress", pr.number, None, stage,
                                      pr.state))
            continue
        if not pr.merge_commit:
            skips.append((gid, stage, pr, "the merge carries no commit"))
            continue
        # A transition only: a group already done is a settled record, and its
        # commit is not re-recorded (the tick checks a done commit is in main;
        # a pull request's head is, once merged).
        closed, _ = roster_lib.closing_stage(g, "done", legacy or {})
        changes.append(Change(gid, closed, pr.number, pr.merge_commit,
                              stage, pr.state))
        if pr not in transitions:
            transitions.append(pr)
    return changes, skips, transitions


def commit_verdict(prefix: str, commits: list[str],
                   on_main: bool | None) -> str | None:
    """Why a `resume.commit` record is invalid, or None (RECORD-INVALID):
    `commits` are the commit objects the prefix resolves to, `on_main`
    whether the one commit is an ancestor of origin/main (None: unread)."""
    if not commits:
        return f"{prefix} does not resolve to a commit"
    if len(commits) > 1:
        return f"{prefix} is ambiguous ({len(commits)} commits)"
    if on_main is None:
        return f"{prefix}: ancestry against origin/main is unreadable"
    if not on_main:
        return f"{prefix} is not an ancestor of origin/main"
    return None


def invalid_commits(checkout: str, roster: dict) -> list[tuple[str, str]]:
    """(group, why) for every `resume.commit` that is not one commit, or,
    on a done group, not one on origin/main. The length test is gone: a
    unique 12-hex prefix on main is a valid record."""
    out = []
    for g in roster.get("groups", []):
        sha = (g.get("resume") or {}).get("commit")
        if not sha:
            continue
        sha = str(sha)
        if not SHA_RE.match(sha):
            out.append((g["group"], f"{sha!r} is not 7-40 lowercase hex"))
            continue
        r = subprocess.run(["git", "-C", checkout, "rev-parse",
                            f"--disambiguate={sha}"],
                           capture_output=True, text=True)
        objs = r.stdout.split() if r.returncode == 0 else []
        commits = []
        if objs:
            types = subprocess.run(
                ["git", "-C", checkout, "cat-file", "--batch-check"],
                input="\n".join(objs) + "\n", capture_output=True, text=True)
            commits = [ln.split()[0] for ln in types.stdout.splitlines()
                       if ln.split()[1:2] == ["commit"]]
        on_main = True  # an open group records its handoff head: resolve only
        if len(commits) == 1 and not roster_lib.is_open(g):
            rc = subprocess.run(["git", "-C", checkout, "merge-base",
                                 "--is-ancestor", commits[0], "origin/main"],
                                capture_output=True).returncode
            on_main = {0: True, 1: False}.get(rc)
        why = commit_verdict(sha, commits, on_main)
        if why:
            out.append((g["group"], why))
    return out


RULING_CITE = re.compile(r"\btriage:\s*(dev/programme/triage/[A-Za-z0-9_.-]+\.md)"
                         r"#(P\d+)\b")
RULING_PROSE = re.compile(r"\btriage\s+P(\d+)(?:/Q(\d+))?\s*\((s\d+)\)", re.I)
MARKUP = re.compile(r"[`*_]")


def finding_words(text: str) -> str:
    """<text> with markup dropped, whitespace collapsed, case folded: the form
    two records of one finding agree on even when they were written apart."""
    return " ".join(MARKUP.sub("", str(text)).lower().split())


#: The two wrappers a carry's finding is stored in: the queue's landing
#: (`carry_audit.land_ops`: `From <pr> (<topic>), body item <id>: <text> (items <id>)`)
#: and the body's own `Carry: <GROUP>` clause, which the sync's derived text ends with.
QUEUED_PREFIX = re.compile(r"\AFrom [^:]*?, body item [0-9a-f]{8}: ")
ITEMS_TAG = re.compile(r"\s*\(items? [0-9a-f]{8}(?:[ ,]+[0-9a-f]{8})*\)\s*\Z")
CARRY_CLAUSE = re.compile(r"\s*Carry:\s*[^\s()]+\s*\Z")
ITEM_ID = re.compile(r"\bbody item ([0-9a-f]{8})\b|\(items? ([0-9a-f]{8}(?:[ ,]+[0-9a-f]{8})*)\)")


def finding_core(text: str) -> str:
    """`finding_words` of <text> with the queue's `From ..., body item <id>: `
    prefix, its `(items <id>)` tag and the trailing `Carry: <GROUP>` clause
    stripped: the finding one body item records, however it was landed."""
    t = QUEUED_PREFIX.sub("", " ".join(str(text).split()))
    return finding_words(CARRY_CLAUSE.sub("", ITEMS_TAG.sub("", t)))


def item_ids(text: str) -> set[str]:
    """The carry_audit body-item ids <text> names as a landing's own tag."""
    return {i for a, b in ITEM_ID.findall(str(text)) for i in (a, *b.replace(",", " ").split()) if i}


def rulings(text: str) -> set[tuple[str, str]]:
    """(round, item) for every triage ruling <text> cites, in the resolvable
    form (`triage: <file>#P<n>`) or the routing seat's prose form
    (`triage P3 (s4)`). A triage item is one finding, so its ruling is the
    finding's identity across two phrasings; P ids are unique within a round
    (the s6 `## P<n>:` headings across `dev/programme/triage/s6-batch*.md`
    define 169 ids with no duplicate)."""
    out: set[tuple[str, str]] = set()
    for path, pid in RULING_CITE.findall(str(text)):
        m = re.match(r"s\d+", path.rsplit("/", 1)[-1])
        if m:
            out.add((m.group(0), pid))
    for p, q, rnd in RULING_PROSE.findall(str(text)):
        out.add((rnd.lower(), "P" + p))
        if q:
            out.add((rnd.lower(), "Q" + q))
    return out


def already_carried(carries: list, text: str, item: str | None = None) -> str | None:
    """The destination carry that records this same finding, or None.

    The key is the finding, never the pull request (#2889's B1): one pull
    request legitimately routes several findings to one destination. So a key
    on the number refuses a genuine second finding, and a carry that mentions
    a number in prose (`a second instance beside #2447's`) matches it too. Two
    records are the same finding when they cite the same triage ruling. They are
    also the same when their substantive text is equal once markup and whitespace are
    normalised (`finding_core`: the queue's landing and the body's own
    `Carry:` clause are wrappers, not the finding). A carry also matches when it is tagged
    with the body item's own carry_audit id `item`. A derived copy
    the destination already holds is refused before the write path's triage
    gate sees it. That gate refuses an unresolvable `triage P<n>` citation,
    and `write_roster` is atomic, so the duplicate would abort the stage
    changes that stop it being re-derived.
    """
    want = finding_core(text)
    want_rulings = rulings(text)
    for c in carries:
        if (want and finding_core(c) == want) or (item and item in item_ids(c)):  # mut:dupkey
            return str(c)
        if want_rulings & rulings(c):
            return str(c)
    return None


def carry_plan(roster: dict, transitions: list[PR], repo: str,
               pr_state: str | None) -> tuple[list[tuple], list[tuple]]:
    """(appends, refusals) from a merged body's `Carry: <GROUP>` items.

    The parser is `carry_audit.py`'s (`audit`, hence `items` and `carry_dests`);
    a second one is refused. Only a group token is appended -- an issue, an
    O-brief and a dismissal keep their own record -- and a destination
    `roster_lib.carry_receivable` refuses (done, carries-open, ruled, a
    receiver only) is refused, never appended. A destination that already records
    the same finding (`already_carried`) is refused too: the derived text is
    that finding again in the body's words, and re-appending it would
    duplicate the carry. A different finding from the same pull request
    still appends.
    """
    groups = roster_lib.groups_of(roster)
    appends: list[tuple] = []
    refusals: list[tuple] = []
    for pr in transitions:
        result = carry_audit.audit(pr_body(pr, repo, pr_state), [],
                                   carry_audit.Dests(roster, set()))
        for row in result["rows"]:
            for dest in row["dests"]:
                if not carry_audit.GROUP_TOK.match(dest):
                    continue
                g = groups.get(dest)
                if g is None:
                    refusals.append((pr.number, dest, "not a roster group"))
                elif not roster_lib.carry_receivable(g):
                    st = (g.get("resume") or {}).get("stage")
                    refusals.append((pr.number, dest,
                                     f"the destination is {'done' if st in roster_lib.DONE_STAGES else st} "
                                     f"(resume.stage {st}); a carry goes to the live group owning the seam, "
                                     "else the producing group keeps the fix"))
                else:
                    text = " ".join(BULLET.sub("", row["text"], count=1).split())
                    if text in (g.get("carry") or []) or (dest, text) in appends:
                        continue
                    held = already_carried(g.get("carry") or [], text, row["id"])
                    if held is not None:
                        refusals.append((pr.number, dest,
                                         "already carried (the same finding, "
                                         f"from #{pr.number}): {held[:60]!r}"))
                        continue
                    appends.append((dest, text))
    return appends, refusals


def apply_plan(roster: dict, changes: list[Change], appends: list[tuple],
               legacy: dict | None = None) -> None:
    """The derived ops, through roster_edit's own op functions. `legacy` is
    the cut-over set derive() judged with: op_set_stage re-applies the closing
    rule, so without it a `done` derived over a legacy-only group would be
    written `carries-open` (#2733; review X1)."""
    for c in changes:
        roster_edit.op_set_stage(roster, c.group, c.stage, c.merge_commit,
                                 legacy=legacy)
        if c.stage == "in-progress":
            # The open pull request's number is the one the ask records; a
            # done group's record is its merge commit.
            roster_lib.groups_of(roster)[c.group].setdefault("resume", {})["pr"] = c.pr
    for dest, text in appends:
        roster_edit.op_append_carry(roster, dest, text)


def brief_digest(group: dict) -> str:
    """The brief a seat is handed: `brief` and its carries, marks stripped."""
    text = [group.get("brief"),
            [roster_lib.carry_text(c) for c in group.get("carry") or []]]
    return hashlib.sha256(json.dumps(text).encode("utf-8")).hexdigest()[:16]


def pin_briefs(roster: dict, prs: list[PR]) -> list[str]:
    """Record in `resume.brief_pin` the brief of each derivable group whose pull
    request is open and not yet pinned; the groups pinned. The pin is taken on
    the first pass that sees the pull request, so growth before that is unseen."""
    by_group = matches(roster, prs)
    pinned = []
    for g in roster.get("groups", []):
        resume = g.get("resume") or {}
        pr = chosen(by_group.get(g["group"]) or [])
        if (pr is None or pr.state != OPEN or not roster_lib.is_open(g)
                or resume.get("stage") not in DERIVABLE_STAGES
                or (resume.get("brief_pin") or {}).get("pr") == pr.number):
            continue
        resume["brief_pin"] = {"pr": pr.number, "sha": brief_digest(g)}
        pinned.append(g["group"])
    return pinned


def grown_briefs(roster: dict) -> list[tuple[str, int]]:
    """(group, pr) for each open group whose brief is no longer the pinned one."""
    out = []
    for g in roster.get("groups", []):
        pin = (g.get("resume") or {}).get("brief_pin")
        if pin and roster_lib.is_open(g) and pin.get("sha") != brief_digest(g):
            out.append((g["group"], pin.get("pr")))
    return out


# ------------------------------------------------------------------ the flow
def branch_base(checkout: str, roster_ref: str | None) -> str:
    """`--roster-ref` reduced to a branch name: `origin/<b>` and
    `refs/remotes/origin/<b>` become `<b>`, so a base never doubles a remote."""
    name = roster_ref or "main"
    if name.startswith("refs/remotes/"):
        name = name[len("refs/remotes/"):]
    remotes = run(["git", "-C", checkout, "remote"]).split()
    if "/" in name:
        first, rest = name.split("/", 1)
        if first in remotes and rest:
            return rest
    return name


def target(checkout: str, roster_ref: str | None, branch: str | None,
           roster_path: str | None) -> tuple[str, str]:
    """(base ref, write branch). The write branch is --branch, else the round's
    roster branch -- never the base, so a sync never lands on main."""
    ref = branch_base(checkout, roster_ref)
    base = roster_ref or ("origin/main" if ref == "main" else f"origin/{ref}")
    try:
        rel = roster_lib.roster_path(checkout, base, roster_path)
    except roster_lib.RosterNotFound as e:
        raise Refuse(str(e))
    return ref, branch or roster_lib.round_branch(rel)


def has_ref(checkout: str, ref: str) -> bool:
    return subprocess.run(["git", "-C", checkout, "rev-parse", "--verify",
                           "--quiet", ref + "^{commit}"],
                          capture_output=True).returncode == 0


def _reset(worktree: str, base: str) -> None:
    """Drop a failed pass's local commit (best effort): a later pass would
    otherwise refuse the worktree for unpushed commits it cannot push."""
    subprocess.run(["git", "-C", worktree, "reset", "-q", "--hard", base],
                   capture_output=True)


def sync(a) -> int:
    """One pass: derive, print every change, write only with --apply."""
    try:
        if a.roster_file and a.apply:
            raise Refuse("--roster-file is a read-only source: a file has no "
                         "branch to push; give --roster-ref to write")
        prs, note = load_prs(a.repo, a.pr_state, a.limit)
        print(f"roster_sync: {note}")
        base_ref = a.roster_ref or "main"
        base_ref = base_ref[len("origin/"):] if base_ref.startswith("origin/") else base_ref
        try:  # the ref first: the round branch is named from the roster at origin/<ref>
            roster_edit.fetch_origin(a.checkout, [base_ref])
            ref, branch = target(a.checkout, a.roster_ref, a.branch, a.roster_path)
            if branch != base_ref:
                roster_edit.fetch_branch(a.checkout, branch)  # none at a round's first write
        except roster_edit.Refuse as e:  # not this module's class: it would
            raise Refuse(str(e))         # escape and kill a beat's loop
        msg = a.message or (f"roster_sync: derive stages from pull requests "
                            f"({SELF})")
        why = ref_privacy.refusal(branch, (("the message", msg),))
        if why:
            raise Refuse(f"{why} would publish this host (#2310); nothing written")
        base = (f"origin/{branch}" if has_ref(a.checkout, f"origin/{branch}")
                else f"origin/{ref}")
        rel = roster_lib.roster_path(a.checkout, base, a.roster_path)
        roster = json.loads(run(["git", "-C", a.checkout, "show",
                                 f"{base}:{rel}"]))
        try:
            legacy = roster_lib.read_legacy(a.checkout, rel)
        except roster_lib.RosterNotFound as e:
            raise Refuse(f"the carry cut-over is unreadable: {e}")
        state = issue_reader(a.repo, a.issue_state)
        briefs = os.environ.get("HPO_BRIEFS_DIR")

        def dests_for(where: str):
            carries = carry_audit.carry_issues(*where)
            return lambda r: carry_audit.Dests(r, carries, briefs, state)
        changes, skips, transitions = derive(roster, prs, legacy)
        changes = hold_open(roster, changes, dests_for((a.checkout, base)),
                            legacy)
        for gid, why in invalid_commits(a.checkout, roster):
            print(f"roster_sync: RECORD-INVALID {gid} {why}")
        for gid, number in grown_briefs(roster):
            print(f"roster_sync: BRIEF-CHANGED {gid}: brief or carry differs from "
                  f"what PR #{number} was handed; tell its seat")
        # The carries are judged against the roster this pass will write: a
        # destination this pass makes done refuses the carry, and the stage
        # writes are applied in memory first on a copy.
        projected = copy.deepcopy(roster)
        apply_plan(projected, changes, [], legacy)
        appends, refusals = carry_plan(projected, transitions, a.repo,
                                       a.pr_state)
        apply_plan(projected, [], appends, legacy)
        pins = pin_briefs(projected, prs)
        for gid in pins:
            print(f"roster_sync: {gid}: pin the brief its pull request was handed")
        for c in changes:
            if c.was == c.stage:
                print(f"roster_sync: {c.group}: record PR #{c.pr} for stage "
                      f"{c.stage}")
            else:
                owed = roster_lib.pending_carries(
                    roster_lib.groups_of(roster)[c.group], legacy)
                print(f"roster_sync: {c.group}: stage {c.was} -> {c.stage}"
                      + (f" at {c.merge_commit[:12]}" if c.merge_commit else "")
                      + (f" ({len(owed)} pending carries)"
                         if c.stage == "carries-open" and owed else "")
                      + f" (PR #{c.pr} {c.state})"
                      + (" HELD: owns open "
                         + ", ".join(f"#{n}" for n in c.held)
                         + " with no other live owner; dispose of it, then set done"
                         if c.held else ""))
        for s in skips:
            why = s[3] if len(s) > 3 else "a human disposition"
            print(f"roster_sync: SKIP {s[0]}: stage {s[1]} is {why} "
                  f"(PR #{s[2].number} {s[2].state}); left alone")
        for dest, text in appends:
            print(f"roster_sync: carry {dest} += {text[:100]!r}")
        for number, dest, why in refusals:
            print(f"roster_sync: REFUSED Carry: {dest} from #{number}: {why}")
        if not changes and not appends and not pins:
            print(f"roster_sync: no derived change on {branch}; nothing written")
            return 0
        if not a.apply:
            print(f"roster_sync: dry run: {len(changes)} stage change(s), "
                  f"{len(appends)} carry append(s) would be written to {branch} "
                  "(no --apply)")
            return 0
        parent = None
        made = a.worktree
        if not made:
            parent = Path(tempfile.mkdtemp(prefix="hpo-roster-sync-"))
            made = str(parent / "wt")
        def edit(roster, _rel) -> bool:
            # `_rel` is the roster's path, which write_roster hands every edit
            # for a refusal to name; a sync derives only classified stages, so
            # it has nothing to refuse and does not use it.
            # Re-derive on the bytes this write path is about to replace --
            # on every attempt of a push race -- so the edit is computed from
            # the file it lands in, never an older read.
            changes, _, transitions = derive(roster, prs, legacy)
            changes = hold_open(roster, changes, dests_for((made,)), legacy)
            projected = copy.deepcopy(roster)
            apply_plan(projected, changes, [], legacy)
            appends, _ = carry_plan(projected, transitions, a.repo, a.pr_state)
            due = copy.deepcopy(projected)
            apply_plan(due, [], appends, legacy)
            if not changes and not appends and not pin_briefs(due, prs):
                print(f"roster_sync: {branch} already carries these; "
                      "nothing written")
                return False
            apply_plan(roster, changes, appends, legacy)
            pin_briefs(roster, prs)  # after the appends: they are in the brief
            return True

        try:
            try:
                rc = roster_edit.write_roster(
                    a.checkout, ref, branch, made, a.roster_path, msg, True,
                    a.lint_cwd, "roster_sync", edit)
            except roster_edit.Refuse as e:  # the write path's own refusal
                _reset(made, base)
                raise Refuse(str(e))
            except Refuse:
                _reset(made, base)
                raise
            if rc != 0:
                _reset(made, base)
            return rc
        finally:
            if parent is not None:
                subprocess.run(["git", "-C", a.checkout, "worktree", "remove",
                                "--force", made], capture_output=True)
                shutil.rmtree(parent, ignore_errors=True)
    except Refuse as e:
        print(f"roster_sync: REFUSED: {e}", file=sys.stderr)
        return 2


# --------------------------------------------------------------------- main
def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", default="tvofi/heatpump_optimizer")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--roster-ref", default=None,
                     help="the base ref (default main)")
    src.add_argument("--roster-file",
                     help="a roster file to READ; --apply needs --roster-ref")
    p.add_argument("--roster-path", default=None,
                   help="the roster file, repo-relative (default: the newest "
                        "dev/programme/rosters/wave-r<N>-groups.json)")
    p.add_argument("--branch", default=None,
                   help="the branch the sync lands on (default: the round's "
                        "roster branch)")
    p.add_argument("--checkout", default=".",
                   help="the clone the git operations run in")
    p.add_argument("--pr-state",
                   help="JSON list of pull requests; replaces the gh read "
                        "(no network)")
    p.add_argument("--issue-state",
                   help="JSON object issue -> open|closed; replaces the gh "
                        "issue reads the done hold makes (no network)")
    p.add_argument("--limit", type=int, default=DEFAULT_LIMIT,
                   help=f"the gh pr list window (default {DEFAULT_LIMIT})")
    p.add_argument("--worktree", help="the worktree the write uses")
    p.add_argument("--lint-cwd", help="a fresh origin/main checkout to lint from")
    p.add_argument("--message", help="the commit message")
    p.add_argument("--apply", action="store_true",
                   help="write the derived changes; without it this is a dry run")
    p.add_argument("--self-test", action="store_true")
    return p


def main(argv=None) -> int:
    a = parser().parse_args(sys.argv[1:] if argv is None else argv)
    if a.self_test:
        return run_self_test()
    return sync(a)


def run_self_test() -> int:
    """The self-test under the throwaway-git environment, so every git call
    the ops make inherits a fixed identity and no inherited GIT_DIR."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_environ
    with throwaway_git_environ():
        return self_test()


# ---------------------------------------------------------------- self-test
def self_test() -> int:
    """Offline: a fixture repository, recorded gh-shaped rows, no network."""
    import contextlib
    import io
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init

    fails: list[str] = []
    n = [0]

    def check(name: str, ok, got="") -> None:
        # Printed as it fails, so a later crash cannot swallow a named red.
        n[0] += 1
        if not ok:
            fails.append(f"{name} (got: {got})")
            print("FAIL", fails[-1], flush=True)

    def git(*args, cwd=None, env=None, input_text=None) -> str:
        return run(["git", *args], cwd=cwd, input_text=input_text).strip()

    LINT_OK = ("console.log('TOTAL: 0 error(s) across 1 file(s)');\n")
    LINT_BAD = ("console.log('TOTAL: 1 error(s) across 1 file(s)');\n")
    ROSTER = f"{roster_lib.ROSTERS_DIR}/wave-r9-groups.json"

    # THE LIVE-CLAIM CLOSE (R10-ORCH-ROSTER-SCHEMA). `review` and `in-review`
    # are a seat's claim that the work is live. The reconciler leaves the claim
    # alone while its pull request is open and closes it to `done` on the merge,
    # so a live claim can never strand a merged group open. A done group is a
    # settled record in both arms.
    #
    # First, before any git fixture: these arms are pure. A mutant on the
    # done guard breaks the fixtures below in ways that abort them -- a plant
    # must turn its OWN arm red, not die in a later block first.
    live = {"groups": [
        {"group": "L-OPEN", "resume": {"stage": "in-review",
                                       "branch": "handoff/l-open"}},
        {"group": "L-MERGED", "resume": {"stage": "review",
                                         "branch": "handoff/l-merged"}},
        {"group": "L-GONE", "resume": {"stage": "done",
                                       "branch": "handoff/l-gone"}},
    ]}
    got_changes, got_skips, _ = derive(live, [
        PR(31, OPEN, "handoff/l-open", None, ""),
        PR(32, MERGED, "handoff/l-merged", "3" * 40, "## Friction\n\n- none\n"),
        PR(33, OPEN, "handoff/l-gone", None, ""),
    ])
    by = {c.group: c for c in got_changes}
    check("a live claim survives its open pull request (no change)",
          "L-OPEN" not in by and not [s for s in got_skips if s[0] == "L-OPEN"],
          (by, got_skips))
    check("a live claim is closed to done by its merge",
          "L-MERGED" in by and by["L-MERGED"].stage == "done"
          and by["L-MERGED"].merge_commit == "3" * 40, by)
    check("a done group stays settled under a matching open pull request",
          "L-GONE" not in by, by)

    # THE DONE HOLD (R10-RCA-ROSTER-SYNC-ORPHANS): a merge never orphans an
    # open issue. Pure, before any git fixture, for the mutants' sake.
    hz = {"groups": [
        {"group": "H-ORPHAN", "issues": [71], "resume": {"stage": "in-progress", "branch": "handoff/h-orphan"}},
        {"group": "H-SHARED", "issues": [72], "resume": {"stage": "in-progress", "branch": "handoff/h-shared"}},
        {"group": "H-OTHER", "issues": [72], "resume": {"stage": "not-started", "branch": "handoff/h-other"}},
        {"group": "H-SHUT", "fixes": [73], "resume": {"stage": "review", "branch": "handoff/h-shut"}},
        {"group": "H-TWIN-A", "issues": [74], "resume": {"stage": "in-progress", "branch": "handoff/h-twin-a"}},
        {"group": "H-TWIN-B", "issues": [74], "resume": {"stage": "in-progress", "branch": "handoff/h-twin-b"}},
    ]}
    hstates = {71: "open", 72: "open", 73: "closed", 74: "open"}
    hch, _, _ = derive(hz, [PR(51 + i, MERGED, f"handoff/{t}", f"{i + 5}" * 40, "")
                            for i, t in enumerate(("h-orphan", "h-shared", "h-shut",
                                                   "h-twin-a", "h-twin-b"))])
    hby = {c.group: c for c in hold_open(
        hz, hch, lambda r: carry_audit.Dests(r, set(), None, hstates.get))}
    check("a merged group owning an open issue nothing else owns is held carries-open, "
          "at its merge commit, naming the issue",
          hby.get("H-ORPHAN") is not None and hby["H-ORPHAN"].stage == "carries-open"
          and hby["H-ORPHAN"].held == (71,) and hby["H-ORPHAN"].merge_commit == "5" * 40, hby)
    check("... one whose issue a live group also lists is done (null control)",
          hby.get("H-SHARED") is not None and hby["H-SHARED"].stage == "done"
          and not hby["H-SHARED"].held, hby)
    check("... one whose issue is closed is done (null control)",
          hby.get("H-SHUT") is not None and hby["H-SHUT"].stage == "done", hby)
    check("two groups closing together are not each other's owner: both are held",
          [hby.get(g) and hby[g].stage for g in ("H-TWIN-A", "H-TWIN-B")]
          == ["carries-open", "carries-open"], hby)
    # The two closing rules together (the #3054 merge): a group whose only
    # carry is legacy derives `done`, and the hold's projection reads the
    # same cut-over set, so its open issue is still held. Read without it the
    # group would project carries-open, live, and own its own issue.
    lz = {"groups": [{"group": "H-LEG", "issues": [75], "carry": ["legacy one"],
                      "resume": {"stage": "in-progress", "branch": "handoff/h-leg"}}]}
    lleg = {"H-LEG": frozenset({"legacy one"})}
    lch, _, _ = derive(lz, [PR(61, MERGED, "handoff/h-leg", "6" * 40, "")], lleg)
    lby = {c.group: c for c in hold_open(
        lz, lch, lambda r: carry_audit.Dests(r, set(), None, {75: "open"}.get), lleg)}
    check("a legacy-only group owning an orphan open issue is held, the hold "
          "reading the cut-over",
          lby.get("H-LEG") is not None and lby["H-LEG"].stage == "carries-open"
          and lby["H-LEG"].held == (75,), lby)

    # The design steps' words (decision 0014) are derivable: the merge of the
    # group's pull request closes them to done, an open one makes them in-progress.
    dz = {"groups": [{"group": "D-ONE", "resume": {"stage": "design", "branch": "handoff/d-one"}},
                     {"group": "D-TWO", "resume": {"stage": "design-review", "branch": "handoff/d-two"}}]}
    dch, dsk, _ = derive(dz, [PR(41, MERGED, "handoff/d-one", "4" * 40, "## Friction\n\n- none\n"),
                              PR(42, OPEN, "handoff/d-two", None, "")])
    dby = {c.group: c for c in dch}
    check("a merge closes a design stage to done; an open pull request makes design-review in-progress",
          dby.get("D-ONE") is not None and dby["D-ONE"].stage == "done"
          and dby.get("D-TWO") is not None and dby["D-TWO"].stage == "in-progress" and not dsk, (dby, dsk))

    # The reader half of the vocabulary barrier: a word the registry does not
    # classify is skipped with that reason and never derived. A
    # classified word in the same fixture still derives -- so the skip is the
    # word's, not the fixture's shape.
    odd = {"groups": [
        {"group": "L-ODD", "resume": {"stage": "reviewed",
                                      "branch": "handoff/l-odd"}},
        {"group": "L-OK", "resume": {"stage": "not-started",
                                     "branch": "handoff/l-ok"}},
    ]}
    got_changes, got_skips, _ = derive(odd, [
        PR(34, OPEN, "handoff/l-odd", None, ""),
        PR(35, OPEN, "handoff/l-ok", None, ""),
    ])
    by = {c.group: c for c in got_changes}
    skip = {s[0]: s[3] for s in got_skips}
    check("an unclassified stage is skipped, named as unclassified, and not "
          "derived", "L-ODD" not in by and "unclassified" in skip.get("L-ODD", ""),
          (by, skip))
    check("a classified stage beside it still derives (null control)",
          by.get("L-OK") is not None and by["L-OK"].stage == "in-progress",
          by)

    # THE CARRY LEDGER (#2733 (b), carry 31): a merge over a group that still
    # owes a carry writes carries-open, through roster_lib.closing_stage (the
    # predicate roster_edit's set-stage shares), and a group whose carries
    # are all marked or legacy is written done. The body's carries are still
    # read: the transition is a merge either way.
    owed = {"groups": [
        {"group": "C-OWES", "carry": ["owed one", "x [implemented: 0123abcd]"],
         "resume": {"stage": "in-progress", "branch": "handoff/c-owes"}},
        {"group": "C-PAID", "carry": ["legacy one", "y [dismissed: dup]"],
         "resume": {"stage": "in-progress", "branch": "handoff/c-paid"}},
    ]}
    got_changes, _, got_tr = derive(owed, [
        PR(51, MERGED, "handoff/c-owes", "5" * 40, ""),
        PR(52, MERGED, "handoff/c-paid", "6" * 40, ""),
    ], {"C-PAID": frozenset({"legacy one"})})
    by = {c.group: c for c in got_changes}
    check("a merge over a pending carry writes carries-open, with its commit",
          by.get("C-OWES") is not None and by["C-OWES"].stage == "carries-open"
          and by["C-OWES"].merge_commit == "5" * 40, by)
    check("a merge with every carry marked or legacy writes done (null control)",
          by.get("C-PAID") is not None and by["C-PAID"].stage == "done", by)
    check("both merges are transitions whose bodies are read for carries",
          sorted(p.number for p in got_tr) == [51, 52], got_tr)



    def build(tmp: Path, lint_src: str, history=None
              ) -> tuple[Path, Path, Path]:
        """(bare origin, driver clone, fixture roster path at the driver).
        `history` is the rosters main commits in order, one commit each
        (default: ROSTER_FIXTURE alone); main's tip holds the last."""
        tmp.mkdir(parents=True, exist_ok=True)
        seed = tmp / "seed"
        seed.mkdir()
        (seed / roster_edit.BRIEF_LINT_NEW).parent.mkdir(parents=True)
        (seed / roster_edit.BRIEF_LINT_NEW).write_text(lint_src,
                                                      encoding="utf-8")
        (seed / ROSTER).parent.mkdir(parents=True, exist_ok=True)
        throwaway_git_init(seed, "-q", "-b", "main")
        for each in history or [ROSTER_FIXTURE]:
            (seed / ROSTER).write_text(roster_edit.dump(each),
                                       encoding="utf-8")
            git("-C", str(seed), "add", "-A")
            git("-C", str(seed), "commit", "-q", "-m", "fixture roster")
        bare = tmp / "origin.git"
        throwaway_git_clone(seed, bare, "-q", "--bare")
        drv = tmp / "drv"
        throwaway_git_clone(bare, drv, "-q")
        return bare, drv, drv / ROSTER

    def roster_at(bare: Path, branch: str) -> dict:
        return json.loads(git("-C", str(bare), "show", f"{branch}:{ROSTER}"))

    def branches(bare: Path) -> str:
        return git("-C", str(bare), "for-each-ref", "--format=%(refname)",
                   "refs/heads/")

    def calls(drv: Path, state: Path, *extra) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                issues = state.parent / "issues.json"
                if not issues.exists():
                    issues.write_text(json.dumps({"88": "open", "89": "closed"}),
                                      encoding="utf-8")
                rc = main(["--checkout", str(drv), "--repo", "fixture/roster",
                           "--pr-state", str(state), "--issue-state",
                           str(issues), *extra])
            except Exception as e:  # a crash is a named red, not an abort
                rc = f"CRASH {type(e).__name__}: {e}"
        return rc, out.getvalue(), err.getvalue()

    groups = [
        {"group": "R9-LIVE", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "live",
         "resume": {"stage": "not-started", "branch": "handoff/r9-live"}},
        {"group": "R9-OPEN", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "open",
         "resume": {"stage": "queued", "branch": "handoff/r9-open"}},
        {"group": "R9-DEFER", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "deferred",
         "resume": {"stage": "deferred", "branch": "handoff/r9-defer"}},
        {"group": "R9-CO", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "carries open",
         "resume": {"stage": "carries-open", "branch": "handoff/r9-co"}},
        {"group": "R9-DONE", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "done",
         "resume": {"stage": "done", "branch": "handoff/r9-done",
                    "commit": "b" * 40}},
        {"group": "R9-CARRY", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "carry",
         "resume": {"stage": "in-progress", "branch": "handoff/r9-carry"}},
        {"group": "R9-DEST", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "destination",
         "resume": {"stage": "not-started"}},
        {"group": "R9-OVER", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "over",
         "resume": {"stage": "done"}},
        {"group": "R9-NOPR", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "no pr",
         "resume": {"stage": "not-started", "branch": "handoff/r9-nopr"}},
        {"group": "R9-PREFIX", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "prefix",
         "resume": {"stage": "not-started", "branch": "handoff/r9-pre"}},
        # Matches only through the `<topic>-` arm: its PR rides `r9-arm-p0`.
        {"group": "R9-ARM", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "arm",
         "resume": {"stage": "not-started", "branch": "handoff/r9-arm"}},
        # Sibling pairs: a topic another group's topic extends.
        {"group": "R9-SIB", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "sib",
         "resume": {"stage": "done", "branch": "handoff/r9-sib",
                    "commit": "f" * 40}},
        {"group": "R9-SIB-2", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "sib 2",
         "resume": {"stage": "not-started", "branch": "handoff/r9-sib-2"}},
        {"group": "R9-PAIR", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "pair",
         "resume": {"stage": "not-started", "branch": "handoff/r9-pair"}},
        {"group": "R9-PAIR-2", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "pair 2",
         "resume": {"stage": "not-started", "branch": "handoff/r9-pair-2"}},
        # A destination already holding the item a merged body carries.
        {"group": "R9-HELD", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "held", "carry": ["already held. Carry: R9-HELD"],
         "resume": {"stage": "not-started"}},
        # A destination already holding THIS finding: both its carry and the
        # derived row cite triage ruling P3 of s4. So the derived copy is the
        # same finding in the body's words and is not appended (its unresolved
        # `triage P3` tail would otherwise reach the write path's triage gate).
        {"group": "R9-FROM", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "from",
         "carry": ["From #15 (R9-CARRY): the base-pinned replay, triage P3 (s4)."],
         "resume": {"stage": "not-started"}},
        # The NULL CONTROL for the finding key: this carry names a DIFFERENT
        # source pull request and a different finding, so #15's item appends.
        {"group": "R9-FROM-2", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "from 2", "carry": ["From #1525 (other): landed."],
         "resume": {"stage": "not-started"}},
        # (b-ii) The same pull request, a GENUINELY different finding: the
        # destination already carries one finding from #15, but this one is not
        # that finding, so it must still append (B1: the finding is the key,
        # never the pull request).
        {"group": "R9-FROM-3", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "from 3",
         "carry": ["From #15 (R9-CARRY): the widget parser drops a unit."],
         "resume": {"stage": "not-started"}},
        # A prose mention of the source number is not provenance: this carry
        # records a finding from another pull request and merely cites #15.
        {"group": "R9-PROSE", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "prose",
         "carry": ["From the R10-BRIEFS-FOLD body, a second instance beside "
                   "#15's: the page cache."],
         "resume": {"stage": "not-started"}},
        # The same finding with formatting drift: the held carry quotes its
        # destination marker in backticks, the derived row does not. The text
        # key normalises markup, so this is refused.
        {"group": "R9-ECHO", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "echo",
         "carry": ["the widget parser drops a unit. `Carry: R9-ECHO`"],
         "resume": {"stage": "not-started"}},
        # The queue landed #15's item first, wrapped as carry_audit.land_ops
        # writes it: the sync's own derived text is that finding again.
        {"group": "R9-QUEUED", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "queued",
         "carry": ["From #15 (r9-carry), body item 0badc0de: the queue landed "
                   "this first. Carry: R9-QUEUED (items 0badc0de)"],
         "resume": {"stage": "not-started"}},
        # The queue's landing reworded, so only its `(items <id>)` tag, the
        # body item's carry_audit id (set below, from BODY), names the item.
        {"group": "R9-QID", "lane": "L1", "issues": [], "fixes": [],
         "after": [], "brief": "qid", "carry": [],
         "resume": {"stage": "not-started"}},
        # The done hold: #88 is open and only R9-HOLD lists it; #89 is closed.
        {"group": "R9-HOLD", "lane": "L1", "issues": [88], "fixes": [],
         "after": [], "brief": "hold",
         "resume": {"stage": "in-progress", "branch": "handoff/r9-hold"}},
        {"group": "R9-FREE", "lane": "L1", "issues": [89], "fixes": [],
         "after": [], "brief": "free",
         "resume": {"stage": "in-progress", "branch": "handoff/r9-free"}},
    ]
    ROSTER_FIXTURE = {"repo": "fixture/roster", "session": "r9-sync",
                      "groups": groups}
    BODY = ("## Friction\n\n"
            "- the widget parser drops a unit. Carry: R9-DEST\n\n"
            "- a quoted example `Carry: R9-DEST` in a code span routes nothing.\n\n"
            "- a real finding for a done group. Carry: R9-OVER\n\n"
            "- already held. Carry: R9-HELD\n\n"
            "- the same finding again, where triage P3 (s4) gives it. "
            "Carry: R9-FROM\n\n"
            "- the same finding for a destination naming another pull request. "
            "Carry: R9-FROM-2\n\n"
            "- the batch loader double-counts; a genuinely distinct finding "
            "from #15. Carry: R9-FROM-3\n\n"
            "- the prose control: a distinct finding for a destination that "
            "only mentions the number. Carry: R9-PROSE\n\n"
            "- the widget parser drops a unit. Carry: R9-ECHO\n\n"
            "- the queue landed this first. Carry: R9-QUEUED\n\n"
            "- a distinct finding for the queued group. Carry: R9-QUEUED\n\n"
            "- the sync's words for the queued item. Carry: R9-QID\n\n"
            "- an issue keeps its own record. Carry: #77\n")
    qid = next(r["id"] for r in carry_audit.audit(BODY, [], carry_audit.Dests(ROSTER_FIXTURE, set()))["rows"]
               if "R9-QID" in r["dests"])
    qid_landing = (f"From #15 (r9-carry), body item {qid}: reworded when the queue "
                   f"landed it. Carry: R9-QID (items {qid})")
    next(g for g in groups if g["group"] == "R9-QID")["carry"] = [qid_landing]
    PRS = [
        {"number": 11, "state": "MERGED", "headRefName": "fix/r9-live-pr",
         "mergeCommit": {"oid": "a" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 12, "state": "OPEN", "headRefName": "handoff/r9-open"},
        {"number": 13, "state": "MERGED", "headRefName": "handoff/r9-defer",
         "mergeCommit": {"oid": "c" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 21, "state": "MERGED", "headRefName": "handoff/r9-co",
         "mergeCommit": {"oid": "3" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 14, "state": "MERGED", "headRefName": "handoff/r9-done",
         "mergeCommit": {"oid": "d" * 40}},
        {"number": 15, "state": "MERGED", "headRefName": "handoff/r9-carry",
         "mergeCommit": {"oid": "e" * 40}, "body": BODY},
        {"number": 16, "state": "CLOSED", "headRefName": "handoff/r9-nopr"},
        {"number": 17, "state": "OPEN", "headRefName": "handoff/r9-prefix"},
        {"number": 18, "state": "MERGED", "headRefName": "fix/r9-arm-p0",
         "mergeCommit": {"oid": "1" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 19, "state": "OPEN", "headRefName": "fix/r9-sib-2"},
        {"number": 20, "state": "MERGED", "headRefName": "fix/r9-pair-2",
         "mergeCommit": {"oid": "2" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 22, "state": "MERGED", "headRefName": "handoff/r9-hold",
         "mergeCommit": {"oid": "4" * 40}, "body": "## Friction\n\n- none\n"},
        {"number": 23, "state": "MERGED", "headRefName": "handoff/r9-free",
         "mergeCommit": {"oid": "5" * 40}, "body": "## Friction\n\n- none\n"},
    ]
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        bare, drv, _ = build(root / "one", LINT_OK)
        state = root / "prs.json"
        state.write_text(json.dumps(PRS), encoding="utf-8")
        branch = "handoff/audit-r9-roster"
        # NULL CONTROL 1: a dry run writes nothing and creates no branch.
        rc, out, err = calls(drv, state)
        check("dry run rc 0", rc == 0, (rc, err))
        check("dry run creates no roster branch (no --apply writes nothing)",
              branch not in branches(bare), branches(bare))
        check("the dry run prints each change it would make",
              "R9-LIVE: stage not-started -> done at " + "a" * 12 in out
              and "R9-OPEN: stage queued -> in-progress (PR #12 OPEN)" in out,
              out)
        check("the dry run names the carry append",
              "carry R9-DEST +=" in out, out)
        check("the dry run holds a merged group owning an open issue nothing "
              "else owns, naming the issue",
              "R9-HOLD: stage in-progress -> carries-open at " + "4" * 12
              + " (PR #22 MERGED) HELD: owns open #88" in out, out)
        check("... and closes one whose issue is closed (null control)",
              "R9-FREE: stage in-progress -> done at " + "5" * 12
              + " (PR #23 MERGED)\n" in out, out)
        check("the dry run refuses the done destination",
              "REFUSED Carry: R9-OVER from #15" in out
              and "the destination is done" in out, out)
        check("the dry run says the human disposition is left alone",
              "SKIP R9-DEFER: stage deferred is a human disposition" in out, out)
        check("the dry run plans no append of an item the destination holds",
              "carry R9-HELD +=" not in out, out)
        check("an item the destination holds verbatim is skipped silently, "
              "not refused as a near-duplicate (M9)",
              "REFUSED Carry: R9-HELD" not in out, out)
        check("the dry run refuses an item the destination already carries: "
              "same finding, same triage ruling", "REFUSED Carry: R9-FROM "
              "from #15: already carried" in out, out)
        check("a held carry naming another pull request does not suppress the "
              "append (#15 is not #1525)", "carry R9-FROM-2 +=" in out, out)
        check("a genuinely different finding from a pull request the "
              "destination already carries one from still appends (B1)",
              "carry R9-FROM-3 +=" in out, out)
        check("a prose mention of the source number does not suppress the "
              "append", "carry R9-PROSE +=" in out, out)
        check("a duplicate differing only in markup is refused",
              "REFUSED Carry: R9-ECHO from #15: already carried" in out, out)
        check("an issue destination is neither appended nor refused (it keeps "
              "its own record)", "#77" not in out, out)
        check("a commit the checkout does not hold is RECORD-INVALID, printed "
              "and not a refusal", rc == 0 and "RECORD-INVALID R9-DONE "
              + "b" * 40 + " does not resolve" in out, out)

        # APPLY: the derived stages, the merge commit, the carry, and nothing
        # for a branch without a deciding pull request.
        rc, out, err = calls(drv, state, "--apply")
        check("apply rc 0", rc == 0, (rc, out, err))
        check("apply pushes once", branches(bare).count(branch) == 1,
              branches(bare))
        r = roster_at(bare, branch)
        by = roster_lib.groups_of(r)
        check("merged PR: stage done at its merge commit",
              by["R9-LIVE"]["resume"]["stage"] == "done"
              and by["R9-LIVE"]["resume"].get("commit") == "a" * 40
              and "pr" not in by["R9-LIVE"]["resume"],
              by["R9-LIVE"]["resume"])
        check("the hold is written: carries-open at the merge commit",
              by["R9-HOLD"]["resume"].get("stage") == "carries-open"
              and by["R9-HOLD"]["resume"].get("commit") == "4" * 40,
              by["R9-HOLD"]["resume"])
        check("... and the closed issue's group is done (null control)",
              by["R9-FREE"]["resume"].get("stage") == "done",
              by["R9-FREE"]["resume"])
        check("open PR: stage in-progress with its number",
              by["R9-OPEN"]["resume"]["stage"] == "in-progress"
              and by["R9-OPEN"]["resume"].get("pr") == 12,
              by["R9-OPEN"]["resume"])
        check("the handoff is pinned: an open PR's group records its brief",
              (by["R9-OPEN"]["resume"].get("brief_pin") or {}).get("pr") == 12,
              by["R9-OPEN"]["resume"])
        check("... and a group with no open PR is not pinned (null control)",
              "brief_pin" not in by["R9-LIVE"]["resume"]
              and "brief_pin" not in by["R9-NOPR"]["resume"],
              (by["R9-LIVE"]["resume"], by["R9-NOPR"]["resume"]))
        check("a deferred stage is never overwritten",
              by["R9-DEFER"]["resume"]["stage"] == "deferred",
              by["R9-DEFER"]["resume"])
        check("a carries-open group with a merged PR is never overwritten",
              by["R9-CO"]["resume"] == {"stage": "carries-open",
                                        "branch": "handoff/r9-co"},
              by["R9-CO"]["resume"])
        check("an already-done stage is left alone (its commit is not rewritten)",
              by["R9-DONE"]["resume"]["stage"] == "done"
              and by["R9-DONE"]["resume"]["commit"] == "b" * 40,
              by["R9-DONE"]["resume"])
        check("the merged body's Carry item lands in the destination",
              by["R9-DEST"].get("carry")
              == ["the widget parser drops a unit. Carry: R9-DEST"],
              by["R9-DEST"].get("carry"))
        check("carry_audit's parser is used: a quoted marker in a code span "
              "routes nothing (a second parser would append it)",
              len(by["R9-DEST"].get("carry") or []) == 1,
              by["R9-DEST"].get("carry"))
        check("a Carry: to a done group is refused, not appended",
              "carry" not in by["R9-OVER"], by["R9-OVER"].get("carry"))
        check("a duplicate of a carry already landed from that pull request is "
              "not appended", by["R9-FROM"].get("carry")
              == ["From #15 (R9-CARRY): the base-pinned replay, triage P3 (s4)."],
              by["R9-FROM"].get("carry"))
        check("a genuinely different finding from the same pull request "
              "appends beside the one already held (B1)",
              by["R9-FROM-3"].get("carry")
              == ["From #15 (R9-CARRY): the widget parser drops a unit.",
                  "the batch loader double-counts; a genuinely distinct "
                  "finding from #15. Carry: R9-FROM-3"],
              by["R9-FROM-3"].get("carry"))
        check("a prose mention of the source number leaves the append alone",
              by["R9-PROSE"].get("carry")
              == ["From the R10-BRIEFS-FOLD body, a second instance beside "
                  "#15's: the page cache.",
                  "the prose control: a distinct finding for a destination "
                  "that only mentions the number. Carry: R9-PROSE"],
              by["R9-PROSE"].get("carry"))
        check("the queue's landing of the same item is not appended again: "
              "its prefix, tag and Carry clause stripped, the text is equal",
              by["R9-QUEUED"].get("carry")
              == ["From #15 (r9-carry), body item 0badc0de: the queue landed "
                  "this first. Carry: R9-QUEUED (items 0badc0de)",
                  "a distinct finding for the queued group. Carry: R9-QUEUED"],
              by["R9-QUEUED"].get("carry"))
        check("a reworded queue landing tagged with the item's own id is not "
              "appended again", by["R9-QID"].get("carry") == [qid_landing],
              by["R9-QID"].get("carry"))
        check("a duplicate differing only in markup is not appended",
              by["R9-ECHO"].get("carry")
              == ["the widget parser drops a unit. `Carry: R9-ECHO`"],
              by["R9-ECHO"].get("carry"))
        check("the dedupe's null control: a held carry naming another pull "
              "request leaves the append alone", by["R9-FROM-2"].get("carry")
              == ["From #1525 (other): landed.",
                  "the same finding for a destination naming another pull "
                  "request. Carry: R9-FROM-2"], by["R9-FROM-2"].get("carry"))
        check("a head matching only through the <topic>- arm decides its group",
              by["R9-ARM"]["resume"]["stage"] == "done"
              and by["R9-ARM"]["resume"].get("commit") == "1" * 40,
              by["R9-ARM"]["resume"])
        check("a sibling's open PR decides the sibling and never reopens the "
              "shorter topic's done group",
              by["R9-SIB-2"]["resume"]["stage"] == "in-progress"
              and by["R9-SIB-2"]["resume"].get("pr") == 19
              and by["R9-SIB"]["resume"]
              == roster_lib.groups_of(ROSTER_FIXTURE)["R9-SIB"]["resume"],
              (by["R9-SIB"]["resume"], by["R9-SIB-2"]["resume"]))
        check("a sibling's merge moves only the sibling to done",
              by["R9-PAIR-2"]["resume"]["stage"] == "done"
              and by["R9-PAIR"]["resume"]["stage"] == "not-started",
              (by["R9-PAIR"]["resume"], by["R9-PAIR-2"]["resume"]))
        check("a carry the destination already holds is not appended twice",
              by["R9-HELD"].get("carry") == ["already held. Carry: R9-HELD"],
              by["R9-HELD"].get("carry"))
        check("no group's carry takes an issue destination's item",
              not any("#77" in t for g in r["groups"] for t in g.get("carry") or []),
              [g.get("carry") for g in r["groups"]])
        check("no PR, or a closed-unmerged PR, changes nothing",
              by["R9-NOPR"]["resume"]["stage"] == "not-started"
              and by["R9-PREFIX"]["resume"]["stage"] == "not-started",
              (by["R9-NOPR"]["resume"], by["R9-PREFIX"]["resume"]))
        check("the branch is the round's roster branch, not main",
              "refs/heads/main" in branches(bare)
              and json.loads(git("-C", str(bare), "show", f"main:{ROSTER}"))
              == ROSTER_FIXTURE, branches(bare))
        # The round-trip rule, end to end: a no-op pass reproduces the bytes.
        tip = git("-C", str(bare), "rev-parse", f"refs/heads/{branch}")
        before = git("-C", str(bare), "show", f"{branch}:{ROSTER}")
        rc, out, err = calls(drv, state, "--apply")
        check("a no-op pass returns 0 and moves nothing",
              rc == 0 and git("-C", str(bare), "rev-parse",
                              f"refs/heads/{branch}") == tip, (rc, out, err))
        check("a no-op pass reproduces the roster's bytes exactly",
              git("-C", str(bare), "show", f"{branch}:{ROSTER}") == before)
        check("and it writes nothing (the round-trip rule's own words)",
              "nothing written" in out, out)
        check("an unchanged brief is not reported (null control)",
              "BRIEF-CHANGED" not in out, out)
        # The brief grows after its handoff: the next pass says so, and keeps
        # saying so, because the pin is the handoff's and is not moved.
        grow = root / "grow"
        throwaway_git_clone(bare, grow)
        git("-C", str(grow), "checkout", "-q", branch)
        grown = json.loads((grow / ROSTER).read_text(encoding="utf-8"))
        roster_lib.groups_of(grown)["R9-OPEN"]["carry"] = ["added late"]
        (grow / ROSTER).write_text(roster_edit.dump(grown), encoding="utf-8")
        git("-C", str(grow), "commit", "-qam", "a brief grows")
        git("-C", str(bare), "fetch", "-q", str(grow), f"{branch}:{branch}")
        for again in ("first", "second"):
            rc, out, err = calls(drv, state, "--apply")
            check(f"a brief grown after its handoff is reported, {again} pass",
                  rc == 0 and "BRIEF-CHANGED R9-OPEN" in out
                  and "BRIEF-CHANGED R9-SIB-2" not in out, (rc, out, err))
        tip = git("-C", str(bare), "rev-parse", f"refs/heads/{branch}")

        # UNREADABLE: a read that fails refuses and writes nothing.
        rc, out, err = calls(drv, root / "no-such.json", "--apply")
        check("an unreadable --pr-state refuses rc 2", rc == 2, rc)
        check("and the refusal is UNREADABLE, never 'no mismatches'",
              "UNREADABLE" in err, err)
        check("and nothing moved", git("-C", str(bare), "rev-parse",
                                       f"refs/heads/{branch}") == tip)
        rc, out, err = calls(drv, state, "--apply", "--roster-file",
                             str(drv / ROSTER))
        check("--roster-file with --apply is refused (no branch to write)",
              rc == 2 and "read-only" in err, (rc, err))

        # THE CUT-OVER, END TO END through sync() (#2733; review X1, X2). A
        # carry the group held while closed at roster_lib.CARRY_CUTOVER is
        # legacy: the merge of a group whose only carry is legacy is written
        # done -- by the write path's own re-derive, not only the dry run's
        # print. A cut-over the clone cannot read refuses and writes nothing:
        # read as "no legacy", every legacy carry would be pending and the
        # merge would write carries-open.
        def leg_group(stage):
            return {"group": "R9-LEG", "lane": "L1", "issues": [], "fixes": [],
                    "after": [], "brief": "legacy", "carry": ["legacy one"],
                    "resume": {"stage": stage, "branch": "handoff/r9-leg"}}
        leg_at_cut = {"repo": "fixture/roster", "session": "r9-sync",
                      "groups": [leg_group("done")]}
        leg_tip = {"repo": "fixture/roster", "session": "r9-sync",
                   "groups": [leg_group("in-progress")]}
        leg_prs = root / "prs-leg.json"
        leg_prs.write_text(json.dumps([
            {"number": 61, "state": "MERGED", "headRefName": "handoff/r9-leg",
             "mergeCommit": {"oid": "6" * 40},
             "body": "## Friction\n\n- none\n"}]), encoding="utf-8")
        saved_cut = dict(roster_lib.CARRY_CUTOVER)
        try:
            for name, cut_of, want in (
                    ("readable", lambda d: git("-C", str(d), "rev-parse",
                                                "origin/main~1"), "done"),
                    ("absent", lambda d: None, "carries-open")):
                bare_l, drv_l, _ = build(root / f"leg-{name}", LINT_OK,
                                         [leg_at_cut, leg_tip])
                roster_lib.CARRY_CUTOVER.clear()
                cut = cut_of(drv_l)
                if cut:
                    roster_lib.CARRY_CUTOVER[ROSTER] = cut
                rc, out, err = calls(drv_l, leg_prs, "--apply",
                                     "--worktree", str(root / f"wt-leg-{name}"))
                got = (roster_lib.groups_of(roster_at(bare_l, branch))
                       ["R9-LEG"]["resume"].get("stage")
                       if branch in branches(bare_l) else None)
                if name == "readable":
                    check("sync --apply writes done over a group whose only "
                          "carry is legacy (the write path reads the cut-over)",
                          rc == 0 and got == "done"
                          and "R9-LEG: stage in-progress -> done" in out,
                          (rc, got, out[-300:], err[-300:]))
                else:
                    check("with no cut-over the same carry is pending and sync "
                          "--apply writes carries-open (null control)",
                          rc == 0 and got == "carries-open",
                          (rc, got, out[-300:], err[-300:]))
            # The projections (review round 2, A4 dry run, A5 write path): a
            # same-pass `Carry:` to a group this pass closes is judged against
            # the projected stage, so the projection reads the cut-over too.
            # One pass merges R9-LEG and R9-OTH, whose body routes a carry to
            # R9-LEG. Legacy-only: R9-LEG projects done, the carry is refused
            # in the dry run's print and in the write, and R9-LEG is written
            # done with nothing stranded. Null: R9-LEG also holds a
            # post-cut-over carry, so it projects carries-open, the carry
            # appends, and it is written carries-open.
            oth = {"group": "R9-OTH", "lane": "L1", "issues": [], "fixes": [],
                   "after": [], "brief": "other", "carry": [],
                   "resume": {"stage": "in-progress", "branch": "handoff/r9-oth"}}
            routed = "the oth finding the leg group takes up next. Carry: R9-LEG"
            pass_prs = root / "prs-pass.json"
            pass_prs.write_text(json.dumps([
                {"number": 61, "state": "MERGED", "headRefName": "handoff/r9-leg",
                 "mergeCommit": {"oid": "6" * 40},
                 "body": "## Friction\n\n- none\n"},
                {"number": 62, "state": "MERGED", "headRefName": "handoff/r9-oth",
                 "mergeCommit": {"oid": "7" * 40},
                 "body": "## Forward-carry\n\n- " + routed + "\n"}]),
                encoding="utf-8")
            for name, tip_carry in (("legacy-only", ["legacy one"]),
                                    ("post-cut-over", ["legacy one", "post one"])):
                at_cut = {"repo": "fixture/roster", "session": "r9-sync",
                          "groups": [leg_group("done"), oth]}
                tip_leg = leg_group("in-progress") | {"carry": tip_carry}
                at_tip = {"repo": "fixture/roster", "session": "r9-sync",
                          "groups": [tip_leg, oth]}
                bare_p, drv_p, _ = build(root / f"pass-{name}", LINT_OK,
                                         [at_cut, at_tip])
                roster_lib.CARRY_CUTOVER.clear()
                roster_lib.CARRY_CUTOVER[ROSTER] = git(
                    "-C", str(drv_p), "rev-parse", "origin/main~1")
                rc_d, out_d, err_d = calls(drv_p, pass_prs)
                rc, out, err = calls(drv_p, pass_prs, "--apply", "--worktree",
                                     str(root / f"wt-pass-{name}"))
                w = (roster_lib.groups_of(roster_at(bare_p, branch))["R9-LEG"]
                     if branch in branches(bare_p) else {})
                got = ((w.get("resume") or {}).get("stage"), w.get("carry"))
                stranded_w = (roster_lib.stranded(roster_at(bare_p, branch),
                                                  roster_lib.read_legacy(
                                                      str(drv_p), ROSTER))
                              if w else None)
                if name == "legacy-only":
                    check("the dry run's projection reads the cut-over: a "
                          "same-pass Carry: to a legacy-only group it closes "
                          "is refused, not planned",
                          rc_d == 0 and "REFUSED Carry: R9-LEG from #62" in out_d
                          and "the destination is done" in out_d
                          and "carry R9-LEG +=" not in out_d,
                          (rc_d, out_d[-400:], err_d[-200:]))
                    check("the write path's projection reads the cut-over: the "
                          "group is written done, the carry not appended, "
                          "nothing stranded",
                          rc == 0 and got == ("done", ["legacy one"])
                          and stranded_w == [],
                          (rc, got, stranded_w, out[-300:], err[-300:]))
                else:
                    # The sink barrier (R10-CARRY-SINK-BARRIER): a group the pass
                    # closes carries-open takes no new carry, in either path.
                    check("a destination holding a post-cut-over carry projects "
                          "carries-open: the dry run refuses the append, naming "
                          "the stage", rc_d == 0 and "carry R9-LEG +=" not in out_d
                          and "REFUSED Carry: R9-LEG from #62: the destination is "
                          "carries-open" in out_d,
                          (rc_d, out_d[-400:], err_d[-200:]))
                    check("and the write refuses it too and writes carries-open "
                          "with its own carries only",
                          rc == 0 and got == ("carries-open",
                                              ["legacy one", "post one"]),
                          (rc, got, out[-300:], err[-300:]))
            bare_u, drv_u, _ = build(root / "leg-unreadable", LINT_OK,
                                     [leg_at_cut, leg_tip])
            roster_lib.CARRY_CUTOVER.clear()
            roster_lib.CARRY_CUTOVER[ROSTER] = "f" * 40
            rc, out, err = calls(drv_u, leg_prs, "--apply",
                                 "--worktree", str(root / "wt-leg-unreadable"))
            check("an unreadable cut-over refuses sync --apply rc 2, naming it",
                  rc == 2 and "the carry cut-over is unreadable" in err,
                  (rc, out[-300:], err[-300:]))
            check("and the unreadable cut-over wrote nothing",
                  branch not in branches(bare_u), branches(bare_u))
        finally:
            roster_lib.CARRY_CUTOVER.clear()
            roster_lib.CARRY_CUTOVER.update(saved_cut)

        # THE LINT GATE is in the path: a refused roster is never pushed.
        bare2, drv2, _ = build(root / "two", LINT_BAD)
        wt2 = root / "wt-two"
        rc, out, err = calls(drv2, state, "--apply", "--worktree", str(wt2))
        check("the lint gate refuses the push rc 3", rc == 3, (rc, out, err))
        check("and the branch did not land", branch not in branches(bare2),
              branches(bare2))
        check("and the refused pass leaves no local commit (the rc path's reset)",
              git("-C", str(wt2), "rev-parse", "HEAD")
              == git("-C", str(bare2), "rev-parse", "refs/heads/main"),
              git("-C", str(wt2), "log", "--oneline", "-3"))

        # RECORD-INVALID: resolution by prefix, not length.
        main_sha = git("-C", str(drv), "rev-parse", "origin/main")
        tree = git("-C", str(drv), "rev-parse", "origin/main^{tree}")
        side = git("commit-tree", tree, "-p", main_sha, "-m", "off main",
                   cwd=str(drv))
        rec = {"groups": [
            {"group": "C-FULL", "resume": {"stage": "done", "commit": main_sha}},
            {"group": "C-SHORT", "resume": {"stage": "done",
                                            "commit": main_sha[:12]}},
            {"group": "C-NONE", "resume": {"commit": "c35302773738"}},
            {"group": "C-OFF", "resume": {"stage": "done", "commit": side[:12]}},
            {"group": "C-OPEN", "resume": {"stage": "in-progress",
                                           "commit": side[:12]}},
            {"group": "C-UPPER", "resume": {"commit": "ABCDEF123456"}},
            {"group": "C-NULL", "resume": {"commit": None}},
        ]}
        bad = dict(invalid_commits(str(drv), rec))
        check("a full sha on origin/main is a valid record",
              "C-FULL" not in bad, bad)
        check("a unique 12-hex prefix on origin/main is valid (no length test)",
              "C-SHORT" not in bad, bad)
        check("an unresolvable prefix is RECORD-INVALID",
              "does not resolve" in bad.get("C-NONE", ""), bad)
        check("a done group's commit off origin/main is RECORD-INVALID",
              "not an ancestor of origin/main" in bad.get("C-OFF", ""), bad)
        check("an open group's handoff head off origin/main is valid",
              "C-OPEN" not in bad, bad)
        check("a value outside the sha grammar is RECORD-INVALID, by the grammar",
              "lowercase hex" in bad.get("C-UPPER", "")
              and "C-NULL" not in bad, bad)
        check("an ambiguous prefix is RECORD-INVALID",
              "ambiguous" in (commit_verdict("abcdef1", ["a" * 40, "b" * 40],
                                             None) or ""))
        check("an unreadable ancestry is RECORD-INVALID, never valid",
              commit_verdict("abcdef1", ["a" * 40], None) is not None)
        # The call sites, not the pure verdict: a prefix resolving only to a
        # blob is no commit, and a checkout with no origin/main (rc 128) reads
        # as unreadable ancestry, never as a valid done record.
        blob = git("hash-object", "-w", "--stdin", cwd=str(drv),
                   input_text="a blob, not a commit\n")
        bad = dict(invalid_commits(str(drv), {"groups": [
            {"group": "C-BLOB", "resume": {"stage": "done",
                                           "commit": blob[:12]}}]}))
        check("a prefix resolving only to a blob does not resolve to a commit",
              "does not resolve" in bad.get("C-BLOB", ""), bad)
        lone = root / "no-origin"
        throwaway_git_init(lone, "-q")
        git("-C", str(lone), "commit", "-q", "--allow-empty", "-m", "x")
        head = git("-C", str(lone), "rev-parse", "HEAD")
        bad = dict(invalid_commits(str(lone), {"groups": [
            {"group": "C-NOMAIN", "resume": {"stage": "done", "commit": head}}]}))
        check("a checkout with no origin/main reads the ancestry as unreadable",
              "unreadable" in bad.get("C-NOMAIN", ""), bad)
        # Groups sharing one topic share its pull requests: neither is the
        # first group's alone.
        twin = PR(77, MERGED, "fix/r9-twin", "f" * 40, "")
        got = matches({"groups": [
            {"group": "T-ONE", "resume": {"branch": "fix/r9-twin"}},
            {"group": "T-TWO", "resume": {"branch": "handoff/r9-twin"}}]}, [twin])
        check("groups sharing one topic share its pull requests",
              got.get("T-ONE") == [twin] and got.get("T-TWO") == [twin], got)

        # A roster branch deleted on origin: this clone still tracks its old tip,
        # which is neither the roster a pass derives from nor a base to write on.
        bare_g, drv_g, _ = build(root / "gone", LINT_OK)
        wt_g = root / "wt-gone"
        old = git("-C", str(bare_g), "hash-object", "-w", str(state))
        tree = subprocess.run(["git", "-C", str(bare_g), "mktree"], capture_output=True, text=True, check=True,
                              input=git("-C", str(bare_g), "ls-tree", "main") + f"\n100644 blob {old}\told.log\n").stdout.strip()
        tip_g = git("-C", str(bare_g), "commit-tree", tree, "-p", "main", "-m", "an earlier edit")

        def old_log() -> str:
            return git("-C", str(bare_g), "log", "--format=%h", f"refs/heads/{branch}", "--", "old.log").strip()
        git("-C", str(bare_g), "update-ref", f"refs/heads/{branch}", tip_g)
        rc, out, err = calls(drv_g, state, "--apply", "--worktree", str(wt_g))
        check("null: over a live branch the pass is sent, its old lines with it", rc == 0 and old_log() != "", (rc, out, err))
        git("-C", str(bare_g), "update-ref", "-d", f"refs/heads/{branch}")
        rc, out, err = calls(drv_g, state, "--apply", "--worktree", str(wt_g))
        check("a pass after the branch was deleted on origin derives from the ref, and sends nothing the branch held",
              rc == 0 and branch in branches(bare_g) and old_log() == ""
              and roster_lib.groups_of(roster_at(bare_g, branch))["R9-LIVE"]["resume"]["stage"] == "done", (rc, out, err))

        # A REFUSED PUSH is recoverable: the pass's local commit is dropped, so
        # the next pass in the same --worktree is not refused for an unpushed
        # edit (roster_edit.prepare_worktree's guard).
        bare3, drv3, _ = build(root / "three", LINT_OK)
        hook = bare3 / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        wt3 = root / "wt-three"
        rc, out, err = calls(drv3, state, "--apply", "--worktree", str(wt3))
        check("a refused push returns non-zero", rc != 0, (rc, err))
        check("and the branch did not land", branch not in branches(bare3),
              branches(bare3))
        check("and no unpushed commit is left in the worktree "
              "(it is back at the base it was cut from)",
              git("-C", str(wt3), "rev-parse", "HEAD")
              == git("-C", str(bare3), "rev-parse", "refs/heads/main"))
        hook.unlink()
        rc, out, err = calls(drv3, state, "--apply", "--worktree", str(wt3))
        check("the retry lands once the refusal is cleared", rc == 0, (rc, err))
        check("and the retried roster carries the derived stage",
              roster_lib.groups_of(roster_at(bare3, branch))["R9-LIVE"]
              ["resume"]["stage"] == "done")

    # The live roster's own words: every stage a round's roster carries is
    # classified, so a new wording cannot be silently overwritten.
    root = Path(__file__).resolve().parents[3]
    seen: dict[str, str] = {}
    for path in sorted((root / roster_lib.ROSTERS_DIR).glob("wave-*-groups.json")):
        for g in json.loads(path.read_text(encoding="utf-8")).get("groups", []):
            stage = (g.get("resume") or {}).get("stage")
            if stage is not None:
                seen.setdefault(stage, path.name)
    unknown = {s: f for s, f in seen.items()
               if s not in DERIVABLE_STAGES and s not in PROTECTED_STAGES}
    check("every stage the tree's rosters carry is classified (derivable or "
          "protected)", not unknown, unknown)
    check("carries-open is classified protected and not derivable (a roster "
          "may carry it before the tree's does)",
          "carries-open" in PROTECTED_STAGES
          and "carries-open" not in DERIVABLE_STAGES)
    check("the classification covers the tree's rosters at all",
          bool(seen), sorted(seen))

    # The same rule for the size vocabulary: the durations model IS the
    # vocabulary, so a roster size the model does not carry breaks the planner
    # (`size_hours[...]` raises KeyError) with no gate to see it. Driven first
    # on a planted roster, so the tree's green is a measurement, not a scan
    # that could have returned the same nothing while reading nothing.
    model = roster_lib.sizes(roster_lib.read_durations(root))
    planted = Path(tempfile.mkdtemp(prefix="hpo-size-scan-"))
    try:
        (planted / roster_lib.ROSTERS_DIR).mkdir(parents=True)
        (planted / roster_lib.ROSTERS_DIR / "wave-r1-groups.json").write_text(
            json.dumps({"groups": [{"group": "P1", "size": "S"},
                                   {"group": "P2", "size": "__unmodelled__"},
                                   {"group": "P3"}]}), encoding="utf-8")
        p_seen = roster_sizes(planted)
        check("the size scan reads a roster and skips an absent size",
              p_seen == {"S": "wave-r1-groups.json",
                         "__unmodelled__": "wave-r1-groups.json"}, p_seen)
        check("the size scan refuses a size the model lacks (null control)",
              unmodelled_sizes(p_seen, model)
              == {"__unmodelled__": "wave-r1-groups.json"},
              unmodelled_sizes(p_seen, model))
    finally:
        shutil.rmtree(planted, ignore_errors=True)
    sizes_seen = roster_sizes(root)
    check("every size the tree's rosters carry is in the durations model",
          not unmodelled_sizes(sizes_seen, model),
          unmodelled_sizes(sizes_seen, model))
    check("the size scan covers the tree's rosters at all",
          bool(sizes_seen), sorted(sizes_seen))

    # Batch PR `## What it holds` parsing (R12-OWNER-MERGE-METHODS): feeds each
    # constituent group through the existing MERGED transition (`closing_stage`,
    # `pending_carries`, `hold_open` -> `carries-open`, `#2733`), never unconditionally `done`.
    bsha = "f" * 40
    batch_body = (
        "Joined batch.\n\n"
        "## What it holds\n\n"
        "| item | reviewed sha | merged by | its body | its verdict |\n"
        "|---|---|---|---|---|\n"
        "| r12-clean | `1111111111111111111111111111111111111111` | `aaaa11112222` | hb | v1 |\n"
        "| R12-CARRY | `2222222222222222222222222222222222222222` | `bbbb11112222` | hb | v2 |\n"
        "| r12-held | `3333333333333333333333333333333333333333` | `cccc11112222` | hb | v3 |\n"
        "| r12-def | `4444444444444444444444444444444444444444` | `dddd11112222` | hb | v4 |\n"
    )
    b_roster = {"groups": [
        {"group": "R12-CLEAN", "issues": [901], "carry": [],
         "resume": {"stage": "in-progress", "branch": "fix/r12-clean", "commit": "1" * 40}},
        {"group": "R12-CARRY", "issues": [], "carry": ["unmarked carry item"],
         "resume": {"stage": "review", "branch": "fix/r12-carry", "commit": "2" * 40}},
        {"group": "R12-HELD", "issues": [902], "carry": [],
         "resume": {"stage": "in-progress", "branch": "fix/r12-held", "commit": "3" * 40}},
        {"group": "R12-DEF", "issues": [], "carry": [],
         "resume": {"stage": "deferred", "branch": "fix/r12-def", "commit": "4" * 40}},
    ]}
    b_pr_merged = PR(900, MERGED, "fix/r12-batch-z", bsha, batch_body)
    b_pr_open = PR(901, OPEN, "fix/r12-batch-z", None, batch_body)
    # Null control: OPEN batch PR does not close constituent groups
    o_chg, _, _ = derive(b_roster, [b_pr_open], {})
    check("batch What-it-holds null: OPEN batch PR makes no stage change", o_chg == [], o_chg)
    # Merged batch PR: transitions clean -> done, pending carry -> carries-open, deferred -> skipped, transitions deduped
    b_chg, b_skips, b_trans = derive(b_roster, [b_pr_merged], {})
    by_g = {c.group: c for c in b_chg}
    check("batch What-it-holds: clean group transitions to done at batch merge commit",
          "R12-CLEAN" in by_g and by_g["R12-CLEAN"].stage == "done" and by_g["R12-CLEAN"].merge_commit == bsha,
          b_chg)
    pr_roster = {"groups": [{"group": "R12-PRITEM", "issues": [], "carry": [],
                             "resume": {"stage": "in-progress", "pr": 4812}}]}
    pr_body_t = "## What it holds\n\n| item | reviewed sha |\n|---|---|\n| pr-4812 | `5555555555555555555555555555555555555555` |\n"
    check("batch What-it-holds: pr-<N> item resolves via group_for_pr",
          resolve_batch_groups(pr_roster, pr_body_t) == ["R12-PRITEM"],
          resolve_batch_groups(pr_roster, pr_body_t))
    check("batch What-it-holds: pending_carries group transitions to carries-open, never unconditionally done (#2733)",
          "R12-CARRY" in by_g and by_g["R12-CARRY"].stage == "carries-open", b_chg)
    check("batch What-it-holds: deferred constituent group stays protected (skipped)",
          any(s[0] == "R12-DEF" for s in b_skips) and "R12-DEF" not in by_g, (b_skips, b_chg))
    check("batch What-it-holds: transitions deduplicates the shared batch PR",
          len(b_trans) == 1 and b_trans[0].number == 900, b_trans)
    # hold_open over batch changes: R12-HELD owns open #902 -> carries-open; R12-CLEAN's #901 closed -> stays done
    b_held = hold_open(
        b_roster, b_chg,
        lambda proj: carry_audit.Dests(proj, set(), issue_state=lambda i: "closed" if i == 901 else "open"),
        {},
    )
    by_gh = {c.group: c for c in b_held}
    check("batch What-it-holds: hold_open holds group owning open issue at carries-open while closed sibling stays done",
          by_gh["R12-HELD"].stage == "carries-open" and by_gh["R12-HELD"].held == (902,)
          and by_gh["R12-CLEAN"].stage == "done" and by_gh["R12-CARRY"].stage == "carries-open",
          b_held)

    print(f"roster_sync self-test: {n[0]} checks, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
