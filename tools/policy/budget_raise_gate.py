#!/usr/bin/env python3
"""budget_raise_gate.py -- a budget raise merges only on the owner's approval.

Decision 0013 as amended on 2026-09-24. The owner's direction that day: only
policy changes and budget RAISES are the code owner's, and a routine edit --
a ledger row, a structure metric re-recorded down -- runs without a human.
CODEOWNERS cannot draw that line, because it owns a path and not a direction:
owning `tests/mutation_budgets.json` put the owner's review on every fix that
re-pinned a ledger line. This check draws it, and the required context
`budget-raise-gate` enforces it.

WHAT IT COMPARES. Every tracked `*_budgets.json` at the merge base of the
pull request's base and head, against the same path at the head (added and
deleted files included). Each file is flattened to leaves -- a dict recurses, a
list and a scalar are one leaf -- and each leaf is classified by the first rule
in that file's SCHEMA whose key pattern matches it:

  max      a cap: higher is a raise, and so is a removed cap
  max0     a cap whose absence means zero (typing's per-code census)
  min      a floor: lower is a raise, and so is a removed floor
  override an owner-granted floor override: absent is the strict state, so its
           appearance is a raise, lowering it is a raise, removing it is not
  capfile  a per-file policy cap: max, but removing it is not a raise when the
           file it caps is gone from the head
  superset a list that may grow and never shrink (a role's `opens` sample)
  frozen   any change is a raise (the typing ruler's toolchain pins)
  free     metadata and records: comments, `recorded_at`, a run's
           measurements, the ledger's per-site dispositions

A leaf no rule matches is `frozen`, and a budget file with no SCHEMA entry is
entirely `frozen`: what the check cannot sign as routine counts as a raise.
A file that does not parse at either end is a raise, and so is a cap or floor
whose head value is not a finite number (NaN, an infinity, a string): the
ratchets compare against NaN and infinity as if they were caps, and pass.

WHAT IT DOES WITH ONE. No raise: exit 0, and the API is never asked. A raise:
exit 0 only when the owner's latest decisive review (APPROVED,
CHANGES_REQUESTED or DISMISSED; a COMMENTED review decides nothing) is APPROVED
and was submitted on this exact head SHA, by the login AND numeric id AND
account type pinned below, and does not say in its own body that an agent gave
it (AGENT_DECLARED below) -- or, if it does, cites one mandate the owner
recorded on a record issue (RECORD_ISSUES) that covers budget raises and was
in force when the review was submitted (MANDATE_GRAMMAR, mandate_check), and
the body carries the raise justification (JUSTIFICATION_HEADING,
justification). Anything else, a failed API read included, is exit 1.

WHAT IT DOES NOT SEE. A ledger disposition (`survivor_triage`, `killed_by`)
is a per-site record, not a cap, and is `free` here: an `equivalent` verdict
the fix reviewer accepted is routine work, not a raise. And a grader that
stops reading its cap file is not a budget edit at all -- that is the
enforcement surface's concern (`codeowners_gap.py`), not this check's.

HOW IT IS RUN. `.github/workflows/budget-raise-gate.yml` restores this file
from the base commit before running it under `python3 -I`, so a pull request
cannot edit the gate that grades it; `ci.yml` calls it on
`pull_request_review`, and `gate.py --sweep` re-judges a stale red after an approval
(`rerun-stale` retired with `budget-raise-gate-rerun.yml`).
`--check-body` runs justification() on a body file and exits 0 or 1; given
`--base` and `--head` it reads the diff too, and refuses a raise whose body has
no section (check_body). policy_lint.mjs --pr-body calls it, so pr-contract,
body_patch.sh and prepr.sh (body_push.sh's --body-check) refuse before this
gate does.

    python3 -I tools/policy/budget_raise_gate.py --check-body FILE [--base SHA --head SHA]
    python3 -I tools/policy/budget_raise_gate.py --base SHA --head SHA --pr N [--repo O/R]
    python3 tools/policy/budget_raise_gate.py --self-test
"""
from __future__ import annotations

import ast
import datetime
import fnmatch
import json
import math
import os
import re
import shutil
import tempfile
import warnings
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
from layout import canon, locate  # noqa: E402  the reorganisation's move map (R9-RO-2)

# The code owner, pinned three ways: a login alone can be renamed away and
# re-registered, an id alone says nothing about which account a reader meant.
# `gh api users/tvofi --jq '{login,id,type}'`, 2026-09-24.
OWNER_LOGIN = "tvofi"
OWNER_ID = 70032254
OWNER_TYPE = "User"
# D11-s1-04 (card C17, tvofi's refusal rather than a delegated identity): a
# seat driving the owner's own credentials posts a review GitHub records as the
# owner's, so login, id and type cannot separate the two -- only the body can,
# where the seat declares itself ("The orchestrator gives it under tvofi's
# explicit mandate") and where every agent-posted GitHub review carries the
# Claude Code footer. Such a review is not the owner's and is dropped before the
# decisive one is chosen, so it neither approves nor supersedes. The residual,
# stated rather than hidden: an agent that declares nothing is not separable
# from the owner on GitHub's record, which no in-tree check can change.
AGENT_DECLARED = re.compile(
    r"orchestrator|\bseats?\b|\bmandate\b|\b(?:on|under) tvofi's|on behalf of|delegat"
    r"|claude\.ai/code|generated (?:by|with) \[?claude", re.I)
# The owner's recorded mandate (tvofi, 2026-10-02, amending the refusal above):
# an agent may approve as tvofi, openly, while a mandate tvofi wrote is in
# force. The record is a comment on a record issue (RECORD_ISSUES) by the pinned owner
# account, read from the API at run time; no copy in the tree is trusted. Its
# first line is MANDATE_GRAMMAR, and a comment edited at any time grants
# nothing (anyone with write access can edit it and its author stays tvofi).
# Any later comment by the same account that names the id beside any form of
# "revoke" voids it (MANDATE_REVOKED): the grant is strict and the kill switch
# loose, because over-revoking fails safe. An agent's review names the id, as
# "mandate <id>" or as the comment's `issuecomment-<id>` URL, and that word
# keeps it declared an agent's: authorship is never hidden to pass.
DEFAULT_REPO = "tvofi/heatpump_optimizer"
# The programme's coordination and record issue, THE one definition every
# writer and reader imports (a shell or workflow that cannot import it is
# pinned to it by a self-test). #201 was the record until GitHub's
# 2,500-comment cap closed it to comments; tvofi, 2026-11-09, ruled "Yes" to a
# continuation issue. #201's comments stay the record and are still read: a
# reader of the record (a mandate, its revocation, a merge's line) reads every
# issue in RECORD_ISSUES, oldest first; a writer posts to RECORD_ISSUE only.
RECORD_ISSUES = (201, 3394)
RECORD_ISSUE = RECORD_ISSUES[-1]


def on_record_issue(comment) -> bool:
    """Whether the API issue comment `comment` is on one of DEFAULT_REPO's
    RECORD_ISSUES (a comment id is global, so its issue_url is what says)."""
    url = str(comment.get("issue_url") or "")
    return any(url.endswith(f"/repos/{DEFAULT_REPO}/issues/{n}") for n in RECORD_ISSUES)
MANDATE_GRAMMAR = re.compile(
    rf"MANDATE: agents may approve as {OWNER_LOGIN}, scope (code-owned|budget-raise|all), "
    r"from (\S+) until (\S+)")
MANDATE_REVOKED = re.compile(r"revok", re.I)
MANDATE_CITE = re.compile(r"\bmandate(?: comment)?:? #?(\d{6,})\b|issuecomment-(\d{6,})\b", re.I)
MANDATE_COVERS_RAISE = ("budget-raise", "all")
# What covers the merge train landing a POLICY head (merge_train.py's step 5,
# tvofi's ruling of 2026-10-09 on #201): only `all`. A `code-owned` scope
# licenses an approval of a code-owned path, and a `budget-raise` scope a
# raise; neither is the owner's written authority for the train to land their
# written record. The strictest reading is the safe one: a scope that does not
# name this act does not license it.
MANDATE_COVERS_POLICY = ("all",)
# What covers an agent's approval, as the owner, of a code-owned path that is
# neither policy nor a raise (merge_pr.sh's owner mode): the scope named for
# it, or `all`. A `budget-raise` scope licenses a raise and nothing else.
MANDATE_COVERS_CODE_OWNED = ("code-owned", "all")
# tvofi, 2026-10-14: an agent raises a cap only under a mandate, and only after
# showing no payment that improves the architecture exists -- moving, deleting,
# sharing or refactoring code that arch_score (tools/audit/archscore/) does not
# read as worse. So a mandated approval is decisive only when the pull request
# body carries this section, naming the payments tried (a `Payments tried:`
# line with text after it) and at least one report line score.py printed for
# them (`Architecture score: dS <n> <verdict>`). The owner's own approval owes
# no section; the gate checks the shape, review judges the substance.
JUSTIFICATION_HEADING = "## Raise justification"
JUSTIFICATION_PAID = re.compile(r"^[ \t]*(?:[-*][ \t]+)?Payments tried:[ \t]*\S", re.M)
JUSTIFICATION_SCORE = re.compile(
    r"^[ \t]*(?:[-*][ \t]+)?Architecture score: dS ([+-]?\d+(?:\.\d+)?) (IMPROVES|NULL|WORSENS)\b", re.M)
# The figure is also checked, not only its shape (the #3045 fix review,
# 2026-10-31): a body claiming "dS +0.0012 IMPROVES" on a diff that scores
# +0.0000 NULL reached a mandated approval. On the mandated arm the gate runs
# the BASE's scorer three-dot, as arch-score.yml does (measured_score), and the LAST
# score line of the section (the head's claim) must name that figure: the dS at score.py's four
# decimals and the verdict word. The other lines report payments tried, trees
# the gate cannot rebuild, so they are shape-checked only.
ARCH_SCORER = "tools/audit/archscore/score.py"
SUFFIX = "_budgets.json"

FREE, MAX, MAX0, MIN, OVERRIDE, CAPFILE, SUPERSET, FROZEN = (
    "free", "max", "max0", "min", "override", "capfile", "superset", "frozen")

# First match wins. A pattern is a tuple of fnmatch segments; a trailing "**"
# matches any remainder, including none.
SCHEMA: dict[str, list[tuple[tuple[str, ...], str]]] = {
    "tests/structure_budgets.json": [
        (("recorded_at",), FREE),
        (("*",), MAX),
    ],
    "tests/mutation_budgets.json": [
        (("_comment",), FREE),
        (("reason",), FREE),
        (("last_measured", "**"), FREE),
        (("survivor_triage", "**"), FREE),
        (("killed_by", "**"), FREE),
        (("max_survivor_fraction", "*"), MAX),
        (("unpinned_sites",), MAX),
    ],
    "tests/coverage_budgets.json": [
        (("recorded_at",), FREE),
        (("reason",), FREE),
        (("pragmas",), MAX),
        (("*_floor",), MIN),
        (("*_ceiling",), MIN),
    ],
    "tests/stress_budgets.json": [
        (("coverage_floor_override", "cites"), FREE),
        (("coverage_floor_override", "floor"), OVERRIDE),
        (("coverage_floor_override", "calls_floor"), OVERRIDE),
        (("*", "ratio"), MAX),
        (("*", "rss_peak_mb"), MAX),
        (("*", "rss_attrib_mb"), MAX),
        (("*", "traced_peak_mb"), MAX),
    ],
    # The coordinator-cycle lane (tests/cycle_lane.py): four ceilings and
    # one floor, the yields, which may only rise.
    "tests/cycle_budgets.json": [
        (("recorded_at",), FREE),
        (("*", "solves"), MAX),
        (("*", "payload_b"), MAX),
        (("*", "retained_b_per_cycle"), MAX),
        (("*", "loop_calls"), MAX),
        (("*", "yields"), MIN),
    ],
    "tests/typing_budgets.json": [
        (("_comment",), FREE),
        (("recorded_at",), FREE),
        (("census",), FREE),
        (("census", "recorded_at"), FREE),
        (("census", "environment", "**"), FREE),
        (("census", "errors"), MAX),
        (("census", "by_code", "*"), MAX0),
        (("type_ignores",), MAX),
        (("ruler", "**"), FROZEN),
    ],
    # The CI ratchet (tests/ci_ratchet.py, round 9): every metric is a cap the
    # ratchet's own compare refuses to see GROW, so `max` everywhere. The
    # metadata pair is the consumer's own METADATA_KEYS. A key no rule matches
    # falls to `frozen`, which is the reading the consumer itself gives an
    # unknown metric ("is not a metric this ratchet knows"): a new metric
    # reaches this file only through ci_ratchet.py, never past this gate.
    # critical_path_minutes is the one exception: the ratchet's REPORT_ONLY
    # reference (R10-CI-SLIM card C2), printed and never graded, so moving it
    # is no raise; its retired band falls to `frozen` like any unknown key.
    "tests/ci_budgets.json": [
        (("recorded_at",), FREE),
        (("reason",), FREE),
        (("critical_path_minutes",), FREE),
        (("archscore.*",), MAX),
        (("script_runs_per_push",), MAX),
        (("script_runs_full_case_pr",), MAX),
    ],
    "dev/governance/config/policy_budgets.json": [
        (("_band",), MAX),
        (("_*",), FREE),
        (("always_loaded_tokens",), MAX),
        (("corpus_tokens",), MAX),
        (("roles", "*", "cap"), MAX),
        (("roles", "*", "opens"), SUPERSET),
        (("files", "*"), CAPFILE),
        (("files_tokens", "*"), CAPFILE),
    ],
    # The machinery ratchet (tools/audit/machinery_ratchet.py,
    # R10-MACHINERY-RATCHETS): both caps and both bands are caps; the window
    # is frozen, since a longer one dilutes either metric; an exemption may be
    # appended and never removed, and the program, not this schema, refuses
    # an entry the merge it exempts did not add.
    "dev/governance/config/machinery_budgets.json": [
        (("_*",), FREE),
        (("window_merges",), FROZEN),
        (("exemptions",), SUPERSET),
        (("nonproduction_merges",), MAX),
        (("nonproduction_merges_band",), MAX),
        (("churn_per_kilo_product_lines",), MAX),
        (("churn_per_kilo_product_lines_band",), MAX),
    ],
    # The tests/features.py freeze manifest (dev/audit/harnesses/
    # features_freeze.py, R11-OWNER-FEATURES-SPLIT): `lines` is the file's
    # line cap, and the freeze never refuses a move down; the span ids and
    # each seam script's pins are frozen, since a new id or pin is exactly
    # what the freeze refuses, and a re-record dropping a deleted span's id
    # is owed nowhere (the harness reads live ids as a subset of the list).
    "tests/features_frozen_budgets.json": [
        (("lines",), MAX),
        (("spans",), FROZEN),
        (("seam_pins", "*"), FROZEN),
    ],
    # Its declining target (card P2): a later anchor restarts the decline, a
    # longer stride or a smaller step slows it; each is a raise.
    "dev/governance/config/machinery_target_budgets.json": [
        (("_*",), FREE),
        (("anchor",), FROZEN),
        (("every_merges",), MAX),
        (("step",), MIN),
    ],
}


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _finite(v) -> bool:
    return _num(v) and math.isfinite(v)


def flatten(obj, prefix: tuple[str, ...] = ()) -> dict[tuple[str, ...], object]:
    """Leaves by key path. A dict recurses (an empty one has no leaves); a
    list or a scalar is one leaf."""
    if isinstance(obj, dict):
        out: dict[tuple[str, ...], object] = {}
        for k, v in obj.items():
            out.update(flatten(v, prefix + (str(k),)))
        return out
    return {prefix: obj}


def _match(pattern: tuple[str, ...], path: tuple[str, ...]) -> bool:
    if pattern and pattern[-1] == "**":
        head = pattern[:-1]
        return len(path) >= len(head) and all(
            fnmatch.fnmatchcase(p, q) for p, q in zip(path, head))
    return len(pattern) == len(path) and all(
        fnmatch.fnmatchcase(p, q) for p, q in zip(path, pattern))


def kind_of(rules, path: tuple[str, ...]) -> str:
    for pattern, kind in rules:
        if _match(pattern, path):
            return kind
    return FROZEN


def _leaf_raise(kind: str, key: str, old, new, have_old: bool, have_new: bool,
                head_has) -> str | None:
    """Why this leaf's change is a raise, or None when it is not one."""
    if kind == FREE or (have_old and have_new and old == new):
        return None
    # `json` reads NaN and Infinity, and the ratchets compare against them as
    # caps: `x <= nan` and `x <= inf` never refuse, so either is no cap at all.
    if kind in (MAX, MAX0, MIN, OVERRIDE, CAPFILE) and have_new and not _finite(new):
        return f"{key}: {old!r} -> {new!r} (not a finite number, so no cap at all)"
    if kind == FROZEN:
        return f"{key}: {old!r} -> {new!r} (a pinned value the gate cannot sign as routine)"
    if kind == SUPERSET:
        if not have_new:
            return f"{key}: removed (a sample that may only grow)"
        if not have_old:
            return None
        if not isinstance(old, list) or not isinstance(new, list):
            return f"{key}: {old!r} -> {new!r} (not a list)"
        lost = [x for x in old if x not in new]
        return f"{key}: dropped {lost!r} (a sample that may only grow)" if lost else None
    if kind == OVERRIDE:
        if not have_new:
            return None
        if not have_old:
            return f"{key}: override added at {new!r} (absent is the strict state)"
    if kind == CAPFILE and not have_new:
        return None if not head_has(key.split(".", 1)[1]) else \
            f"{key}: cap removed while the file it caps is still in the tree"
    if not have_new:
        return f"{key}: removed at {old!r} (a removed cap is no cap)"
    if not have_old:
        if kind == MAX0 and (not _num(new) or new > 0):
            return f"{key}: new at {new!r} (an absent entry here is a cap of zero)"
        return None
    if not (_num(old) and _num(new)):
        return f"{key}: {old!r} -> {new!r} (not a number on both sides)"
    if kind in (MAX, MAX0, CAPFILE):
        return f"{key}: {old!r} -> {new!r} (a cap went up)" if new > old else None
    if kind in (MIN, OVERRIDE):
        return f"{key}: {old!r} -> {new!r} (a floor went down)" if new < old else None
    return f"{key}: unknown kind {kind!r}"


def _schema(path: str) -> list:
    """The rules for `path`. The key is the path the file has; `gate` spells a
    moved file by its old path (`canon`) before it asks, and `locate` is the
    other direction."""
    if path in SCHEMA:
        return SCHEMA[path]
    for alt in (locate(path), canon(path)):
        if alt in SCHEMA:
            return SCHEMA[alt]
    return []


def file_raises(path: str, old_text: str | None, new_text: str | None,
                head_has=lambda p: True) -> list[str]:
    """Every raise in one budget file between the base's text and the head's
    (None: the file is absent at that end)."""
    if old_text == new_text:
        return []
    docs = []
    for side, text in (("base", old_text), ("head", new_text)):
        if text is None:
            docs.append({})
            continue
        try:
            docs.append(json.loads(text))
        except ValueError as e:
            return [f"{path}: does not parse at the {side} ({e}); nothing can be signed as routine"]
    old, new = (flatten(d) for d in docs)
    rules = _schema(path)
    out = []
    for leaf in sorted(set(old) | set(new)):
        key = ".".join(leaf)
        why = _leaf_raise(kind_of(rules, leaf), key, old.get(leaf), new.get(leaf),
                          leaf in old, leaf in new, head_has)
        if why:
            out.append(f"{path}: {why}")
    if old_text is not None and new_text is None and not out:
        out.append(f"{path}: the file is deleted")
    return out


def _is_owner(user) -> bool:
    user = user or {}
    return (user.get("login") == OWNER_LOGIN and user.get("id") == OWNER_ID
            and user.get("type") == OWNER_TYPE)


def _when(text):
    """An ISO 8601 instant with a zone, or None: a time with no zone is no time."""
    try:
        t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo is not None else None


def revokes(body, cid) -> bool:
    """Whether the comment text `body` revokes the mandate comment `cid`, read
    as an owner-account comment on the tracking issue: any form of "revoke"
    (MANDATE_REVOKED, its first conjunct, which gh_comment.py's guard reads
    alone to skip its thread read) and the id as a whole number, so a longer
    number that contains it names another comment. THE one revocation test:
    mandate_state judges the thread with it, and gh_comment.py refuses a post
    or patch to a record issue it holds for (triage P336), by importing it."""
    body = body or ""
    return bool(MANDATE_REVOKED.search(body)) and re.search(rf"(?<!\d){cid}(?!\d)", body) is not None


def mandate_grant(comment):
    """The MANDATE_GRAMMAR match of `comment`'s first line, or None."""
    return MANDATE_GRAMMAR.fullmatch(((comment.get("body") or "").strip().splitlines() or [""])[0].strip())


def revocable(comment, now) -> bool:
    """Whether a revocation naming `comment`'s id would void a grant that can
    still bind at `now`: the owner's comment on a record issue, its first
    line the grammar, its window not closed (an end that does not parse counts
    as open: guarding too much fails safe). gh_comment.py's guard reads it."""
    m = mandate_grant(comment)
    if not (m and _is_owner(comment.get("user"))
            and on_record_issue(comment)):
        return False
    end = _when(m.group(3))
    return end is None or end > now


def mandate_state(cid, comment, thread, at, at_repr, when="review",
                  covers=MANDATE_COVERS_RAISE, what="budget raises"):
    """(in force, why) for the mandate comment `cid`, judged at the instant
    `at` (None: the caller has none and says so in its own refusal), for a
    reader whose act needs the scope in `covers` (`what` names that act in
    the refusal) and calls its moment `when`.

    THE one reading of a mandate, shared by its two readers (fixer.md step
    17): this gate's review check (mandate_check, judged at the review's
    submission and scoped for a raise) and merge_train.py's policy stop
    (judged at the merge itself, scoped for policy merging -- when the
    window has passed, the train falls back to refusing without further
    code). The rules are tvofi's 2026-10-02 amendment to decision 0013:
    the pinned owner's comment on the tracking issue, its first line the
    recorded grammar, no line after it matching AGENT_DECLARED (#4646; an
    undeclared agent post stays inseparable on GitHub's record), the window
    open at the instant asked for, never
    edited, and no later comment by the same owner account naming the id
    beside any form of "revoke" (loose on purpose: the grant is strict and
    the kill switch is lenient, because over-revoking fails safe)."""
    name = f"mandate {cid}"
    if comment is None:
        return False, f"{name} is not a comment that exists"
    if not on_record_issue(comment):
        return False, (f"{name} is not a comment on {DEFAULT_REPO}'s record issues "
                       f"({', '.join(f'#{n}' for n in RECORD_ISSUES)})")
    if not _is_owner(comment.get("user")):
        return False, (f"{name} was not written by {OWNER_LOGIN} (id {OWNER_ID}), "
                       "and only the owner grants a mandate")
    m = mandate_grant(comment)
    if not m:
        return False, f"{name}'s first line is not the mandate grammar"
    rest = "\n".join((comment.get("body") or "").strip().splitlines()[1:])
    if AGENT_DECLARED.search(rest):
        return False, (f"{name}'s body declares an agent posted it, "
                       "and only the owner grants a mandate")
    scope, start, until = m.group(1), _when(m.group(2)), m.group(3)
    end = None if until == "programme-end" else _when(until)
    created, updated = _when(comment.get("created_at")), _when(comment.get("updated_at"))
    if start is None or created is None or updated is None or (end is None and until != "programme-end"):
        return False, f"{name} carries a time that is not an ISO 8601 instant with a zone"
    if scope not in covers:
        return False, f"{name} has scope {scope}, which does not cover {what}"
    if at is None:
        return False, f"the {when} citing {name} carries no submission time"
    if at < max(start, created):
        return False, f"{name} was not yet in force at {at_repr}"
    if end is not None and at >= end:
        return False, f"{name} expired at {until}, before the {when} at {at_repr}"
    if updated != created:
        return False, f"{name} was edited, so the text tvofi gave it under is unknown"
    for c in thread:
        if _is_owner(c.get("user")) and revokes(c.get("body"), cid):
            return False, f"{name} was revoked by {OWNER_LOGIN}'s comment {c.get('id')}"
    return True, f"{name} (scope {scope}, from {m.group(2)} until {until})"


def mandate_check(review: dict, cid: int, comment, thread: list[dict]) -> tuple[bool, str]:
    """(in force, why) for the mandate comment `cid` that `review` cites.
    `comment` is that comment as the API returns it (None: it does not exist);
    `thread` is the tracking issue's comments, where a revocation would be.
    The reading itself is mandate_state's, judged at the review's submission
    and scoped for a budget raise; this is the gate's own reader."""
    return mandate_state(cid, comment, thread, _when(review.get("submitted_at")),
                         str(review.get("submitted_at")))


def _heading_at(lines: list[str]) -> list[int]:
    return [i for i, ln in enumerate(lines) if ln.strip() == JUSTIFICATION_HEADING]


def _section(body) -> str | None:
    """The body's JUSTIFICATION_HEADING section, up to the next heading of
    level one or two; None when it has none."""
    lines = str(body or "").splitlines()
    starts = _heading_at(lines)
    if not starts:
        return None
    section = []
    for ln in lines[starts[0] + 1:]:
        if re.match(r"#{1,2} ", ln):
            break
        section.append(ln)
    return "\n".join(section)


def justification(body) -> tuple[bool, str]:
    """(present, why): the body's JUSTIFICATION_HEADING section, up to the next
    heading of level one or two, holds both a payment line and a score line."""
    text = _section(body)
    if text is None:
        return False, f"the body has no `{JUSTIFICATION_HEADING}` section, which a mandated raise owes"
    missing = [what for what, rx in (("a `Payments tried:` line", JUSTIFICATION_PAID),
                                      ("an `Architecture score: dS` line from score.py", JUSTIFICATION_SCORE))
               if not rx.search(text)]
    if missing:
        return False, f"`{JUSTIFICATION_HEADING}` lacks {' and '.join(missing)}"
    return True, f"the body's `{JUSTIFICATION_HEADING}` names the payments tried and the arch_score figures"


def score_check(body, measured) -> tuple[bool, str]:
    """(agrees, why): the LAST score line of the body's section names the
    figure in `measured`, score.py's report line for this head (measured_score).
    Earlier lines are the payments' own reports (the contract asks for them), so
    the head's claim is the one that closes the section; a wrong figure after
    the true one is no longer accepted beside it (R10-RAISE-GATE-SHIM-P2)."""
    m = JUSTIFICATION_SCORE.search(str(measured or ""))
    if not m:
        return False, (f"the measured architecture score could not be read ({str(measured)[:120]!r}), "
                       "and an unread figure supports no claim")
    want = (round(float(m.group(1)), 4), m.group(2))
    got = [(round(float(a), 4), v) for a, v in JUSTIFICATION_SCORE.findall(_section(body) or "")]
    if got and got[-1] == want:
        return True, f"the body's arch_score figure is the measured one, dS {m.group(1)} {m.group(2)}"
    return False, (f"`{JUSTIFICATION_HEADING}` claims {', '.join(f'dS {a:+.4f} {v}' for a, v in got) or 'no figure'}, "
                   f"but {ARCH_SCORER} measures dS {m.group(1)} {m.group(2)} for this head three-dot: "
                   "a mandated raise rests on the true figure, as the section's last score line")


def justified(body, score_fn=None) -> tuple[bool, str]:
    """justification(), then, when `score_fn() -> report line` is given and the
    section is well formed, score_check() against the figure it measures."""
    ok, why = justification(body)
    if ok and score_fn is not None:
        return score_check(body, score_fn())
    return ok, why


def check_body(body, raises: list[str] | None = None, score_fn=None) -> tuple[bool, str]:
    """(ok, why) for `--check-body`: what a mandated approval of this body
    would meet at merge. `raises` is raises_between's reading of the diff, or
    None when no diff was named. A section present is judged by justification()
    whatever the diff; with none, a diff that raises a cap is refused (the
    train refuses it identically) and one that raises nothing owes nothing.
    A diff that raises a cap and a section that is well formed are also judged
    against `score_fn() -> report line` (justified), the figure the gate and the
    train read at merge; a diff that raises nothing is never mandated, so its
    section is shape-checked alone."""
    if raises is None or _heading_at(str(body or "").splitlines()):
        return justified(body, score_fn) if raises else justification(body)
    if raises:
        return False, (f"the diff raises {len(raises)} cap(s) ({'; '.join(raises)}) and the body has no "
                       f"`{JUSTIFICATION_HEADING}` section, which a mandated raise owes")
    return True, "the diff raises no cap, and the body has no raise section to judge"


SHA40 = re.compile(r"[0-9a-f]{40}\Z")


def _own_patch(git, base: str, tip: str) -> "list[str] | None":
    """The patch base..tip without what a clean merge of main moves on its own:
    blob ids, line numbers and the function name git prints after them. None
    when git fails."""
    rc, out = git("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames", "--binary", base, tip)
    if rc != 0:
        return None
    return ["@@" if ln.startswith("@@ ") else ln
            for ln in out.split("\n") if not ln.startswith("index ")]


def git_reader(cwd=None):
    """`git(*args) -> (rc, stdout)` in <cwd>: THE runner `approval_carries` reads
    with, for every program that asks it. stderr is never in the answer: a clean
    merge whose driver reports there (`.gitattributes`) would otherwise read as
    an edited one. The bytes are kept as they are, undecodable ones and line
    endings included, so two different outputs never compare equal."""
    def git(*args: str) -> tuple[int, str]:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
        return r.returncode, r.stdout.decode("utf-8", "surrogateescape")
    return git


def approval_carries(approved, head: str, main: str, git) -> tuple[bool, str]:
    """(carries, why): THE rule for an approval given on another commit of the
    pull request, asked by every gate that judges an owner approval against a
    head (#4546). It carries only when the pull request's own diff is unchanged:
    <head> descends from <approved>, its tree is git's automatic merge of
    <approved> onto the <main> it now sits on, and the two patches are equal.
    The tree check sees a change moved to other code with the same context,
    which the patch comparison, blind to line numbers, does not.
    `app_approve.sh --carry` is the reviewer's verdict's rule and is wider: it
    lets a bot's commit write a budget file, which an owner's approval of a
    raise must not follow. No path is exempt here. An outside contributor's
    class-O approval is `outside.py`'s, with its own rule (decision 0017).
    `git` is `git_reader`'s, over the caller's checkout; no caller brings a
    runner of its own (`_reader_barrier`). Anything unread is no carry."""
    a = str(approved or "")
    if not (SHA40.match(a) and SHA40.match(str(head or ""))):
        return False, "the approved commit or the head is not a 40-hex commit"
    if a == head:
        return True, "it was given on this head"
    for sha in (a, head):
        if git("cat-file", "-e", sha + "^{commit}")[0] != 0:
            git("fetch", "-q", "--no-tags", "origin", sha)
    if git("merge-base", "--is-ancestor", a, head)[0] != 0:
        return False, f"{a[:12]} is not a readable ancestor of {head[:12]}"
    forks = [git("merge-base", main, sha) for sha in (a, head)]
    old, new = (out.strip() for _, out in forks)
    if any(rc != 0 for rc, _ in forks) or not (SHA40.match(old) and SHA40.match(new)):
        return False, f"no merge base with {main}"
    rc, out = git("merge-tree", "--write-tree", "--no-messages", a, new)
    if rc != 0:
        return False, f"{a[:12]} does not merge automatically onto {new[:12]}"
    rc, tree = git("rev-parse", head + "^{tree}")
    if rc != 0 or out.strip() != tree.strip():
        return False, f"{head[:12]} is not {a[:12]} merged automatically onto {new[:12]}"
    was, now = _own_patch(git, old, a), _own_patch(git, new, head)
    if was is None or now is None or was != now:
        return False, f"the pull request's own diff is not the one approved at {a[:12]}"
    return True, f"the pull request's own diff is unchanged since {a[:12]}"


def approval(reviews: list[dict], head: str, mandate_fn=None, mandate_validator=None,
             justify=None, carries=None) -> tuple[bool, str]:
    """(approved, why): the owner's latest decisive review is an APPROVED one
    submitted on `head`, or on a commit `carries(commit) -> (bool, why)`
    (`approval_carries`) carries to it; omitted, only on `head`. A review under
    the owner's account whose body says an
    agent gave it is not the owner's (AGENT_DECLARED), unless it is an approval
    that cites one mandate `mandate_fn(id)` -> (comment, thread) shows in force
    (mandate_check). An agent's other reviews decide nothing, as before.
    `mandate_validator(review, cid, comment, thread) -> (bool, str)` replaces
    that reading for the gate's second reader -- merge_train.py, which judges
    the same mandate_state rules at the merge moment and scoped for policy
    merging (R9-RO-13); omitted, the gate's own raise reading stands.
    `justify() -> (bool, str)`, when given, must also pass for a mandated
    approval to decide (the raise justification); the owner's own never asks."""
    check_mandate = mandate_validator or mandate_check
    own = [r for r in reviews if _is_owner(r.get("user"))]
    decisive, under, notes = [], {}, []
    for r in own:
        if not AGENT_DECLARED.search(r.get("body") or ""):
            if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
                decisive.append(r)
            continue
        cited = {int(a or b) for a, b in MANDATE_CITE.findall(r.get("body") or "")}
        if r.get("state") != "APPROVED" or not cited:
            continue
        if len(cited) > 1:
            notes.append(f"review {r.get('id')} cites {len(cited)} mandates, and one decides")
            continue
        cid = cited.pop()
        ok, why = (False, "no mandate could be read") if mandate_fn is None else check_mandate(r, cid, *mandate_fn(cid))
        if ok:
            decisive.append(r)
            under[id(r)] = why
        else:
            notes.append(f"review {r.get('id')}: {why}")
    tail = "".join(f"; {n}" for n in notes)
    if not decisive:
        agent = len(own) - len([r for r in own if not AGENT_DECLARED.search(r.get("body") or "")])
        return False, (f"no decisive review by {OWNER_LOGIN} (id {OWNER_ID}) on this pull request"
                       + (f"; {agent} under that account declare an agent gave them, and an "
                          "agent-driven approval is the owner's only under a mandate in force" if agent else "")
                       + tail)
    last = decisive[-1]
    theirs = [r for r in decisive if id(r) not in under]
    if under and theirs and theirs[-1].get("state") == "CHANGES_REQUESTED":
        return False, (f"{OWNER_LOGIN}'s own latest decisive review is CHANGES_REQUESTED, and a "
                       f"mandated approval does not override it{tail}")
    if last.get("state") != "APPROVED":
        return False, f"{OWNER_LOGIN}'s latest decisive review is {last.get('state')}{tail}"
    commit = last.get("commit_id")
    ok, why = (carries or (lambda c: (c == head, "no carry was asked")))(commit)
    if not ok:
        return False, (f"{OWNER_LOGIN}'s approval is on {str(commit)[:12]}, "
                       f"not this head {head[:12]}, and does not carry: {why}{tail}")
    carried = "" if commit == head else f", carried: {why}"
    if id(last) in under:
        if justify is not None:
            ok, why = justify()
            if not ok:
                return False, f"a mandated approval is on this head, but {why}{tail}"
        return True, (f"an agent approved this head {head[:12]} under {OWNER_LOGIN}'s account, "
                      f"declared as an agent's, under {under[id(last)]}{carried}")
    return True, f"{OWNER_LOGIN} approved this head {head[:12]}{carried}"


def decide(raises: list[str], reviews_fn, head: str, mandate_fn=None, body_fn=None,
           score_fn=None, carries=None) -> tuple[int, list[str]]:
    lines = [f"RAISE {r}" for r in raises]
    lines.append(f"RESULT budget_raises={len(raises)} count")
    if not raises:
        lines.append("PASS: no budget raise; no owner review is owed")
        return 0, lines
    try:
        reviews = reviews_fn()
    except Exception as e:  # fail closed: a read that failed is not an approval
        lines.append(f"REFUSED: the reviews could not be read ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__}); "
                     "a raise needs the owner's approval, and an unread approval is none")
        return 1, lines
    read: dict = {}

    def mandate(cid):  # each cited mandate is read once per run
        if cid not in read:
            read[cid] = mandate_fn(cid)
        return read[cid]
    try:
        ok, why = approval(reviews, head, mandate if mandate_fn else None,
                           justify=lambda: justified(body_fn() if body_fn else None, score_fn),
                           carries=carries)
    except Exception as e:  # fail closed: an unread mandate, body or score grants nothing
        lines.append(f"REFUSED: a cited mandate, the body or its score could not be read ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__}); "
                     "a raise needs the owner's approval, and an unread mandate grants none")
        return 1, lines
    lines.append(("PASS: " if ok else "REFUSED: ") + why)
    return (0 if ok else 1), lines


# --- the live run ---------------------------------------------------------

def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def _show(sha: str, path: str) -> str | None:
    """The file at <sha>, None where that tree has none; a file the tree lists and git cannot read raises."""
    r = subprocess.run(["git", "show", f"{sha}:{path}"], capture_output=True, text=True)
    if r.returncode and _git("ls-tree", "--name-only", sha, "--", path).strip():
        r.check_returncode()
    return r.stdout if r.returncode == 0 else None


def _reviews(repo: str, pr: str) -> list[dict]:
    out = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", f"repos/{repo}/pulls/{pr}/reviews?per_page=100"],
        capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api exited {out.returncode}: {out.stderr.strip()}")
    pages = json.loads(out.stdout)
    return [r for page in pages for r in page]


def _mandate(repo: str, cid: int) -> tuple[dict | None, list[dict]]:
    """The cited comment (None when the API answers 404) and every record
    issue's comments since it was written, where a revocation would be."""
    out = subprocess.run(["gh", "api", f"repos/{repo}/issues/comments/{cid}"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        if "HTTP 404" in out.stderr:
            return None, []
        raise RuntimeError(f"gh api exited {out.returncode}: {out.stderr.strip()}")
    comment = json.loads(out.stdout)
    if not on_record_issue(comment):
        return comment, []
    thread = []
    for n in RECORD_ISSUES:
        out = subprocess.run(
            ["gh", "api", "--paginate", "--slurp",
             f"repos/{repo}/issues/{n}/comments?per_page=100&since={comment.get('created_at')}"],
            capture_output=True, text=True)
        if out.returncode != 0:
            raise RuntimeError(f"gh api exited {out.returncode}: {out.stderr.strip()}")
        thread += [c for page in json.loads(out.stdout) for c in page]
    return comment, thread


def _body(repo: str, pr: str) -> str:
    out = subprocess.run(["gh", "api", f"repos/{repo}/pulls/{pr}"], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api exited {out.returncode}: {out.stderr.strip()}")
    return json.loads(out.stdout).get("body") or ""


def measured_score(base: str, head: str) -> str:
    """score.py's report line for the merge base of `base` and `head` against
    `head` (three-dot), run from `base`'s own scorer in a scratch worktree, as
    arch-score.yml runs it, so a pull request cannot edit the figure that
    grades it. A scorer that fails raises, and decide() refuses."""
    mb = _git("merge-base", base, head).strip()
    tmp = tempfile.mkdtemp(prefix="brg-score-")
    wt = os.path.join(tmp, "base")
    try:
        _git("worktree", "add", "-q", "--detach", wt, base)
        r = subprocess.run([sys.executable, "-I", os.path.join(wt, ARCH_SCORER), "--diff", mb, head],
                           cwd=wt, capture_output=True, text=True)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt], capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError(f"{ARCH_SCORER} exited {r.returncode}: {r.stderr.strip()[-160:]}")
    return (r.stdout.splitlines() or [""])[0]


def raises_between(mb: str, head: str, ls, show) -> tuple[list[str], list[str]]:
    """(budget paths, raises) from the merge base `mb` to `head`: THE reading
    of which budget leaves went the wrong way, shared by `gate` and
    merge_train.py's `raise_hold` (the train's approve and its pre-flight),
    so the train holds exactly what this check refuses. `ls(sha)` names every
    tracked path at `sha`; `show(sha, path)` is its text, None when absent."""
    tree = {sha: set(ls(sha)) for sha in (mb, head)}
    # A budget file and a capped file are named old, and read where each end
    # holds them, so a move pull request compares a file with itself.
    head_files = {canon(f) for f in tree[head]}
    paths = sorted({canon(p) for t in tree.values() for p in t if p.endswith(SUFFIX)})
    raises: list[str] = []
    for p in paths:
        raises += file_raises(p, show(mb, locate(p, tree[mb].__contains__)),
                              show(head, locate(p, tree[head].__contains__)), head_files.__contains__)
    return paths, raises


def gate(base: str, head: str, pr: str, repo: str) -> int:
    mb = _git("merge-base", base, head).strip()
    paths, raises = raises_between(mb, head, lambda sha: _git("ls-tree", "-r", "--name-only", sha).splitlines(), _show)
    print(f"# merge base {mb[:12]}, head {head[:12]}: {len(paths)} budget file(s): {', '.join(paths)}")
    rc, lines = decide(raises, lambda: _reviews(repo, pr), head, lambda cid: _mandate(repo, cid),
                       lambda: _body(repo, pr), lambda: measured_score(base, head),
                       lambda sha: approval_carries(sha, head, base, git_reader()))
    print("\n".join(lines))
    return rc


# --- the self-test ----------------------------------------------------------

def _j(d) -> str:
    return json.dumps(d, indent=1)


def self_test() -> int:
    fails = 0
    n = 0

    def check(name: str, got, want) -> None:
        nonlocal fails, n
        n += 1
        ok = got == want
        fails += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f": got {got!r}, want {want!r}"))

    def raised(path, old, new, head_has=lambda p: True) -> bool:
        return bool(file_raises(path, None if old is None else _j(old),
                                None if new is None else _j(new), head_has))

    # One raise and one routine edit per budget file, each against a null
    # control (the same document on both sides).
    S = "tests/structure_budgets.json"
    s0 = {"coordinator_loc": 9062, "cut_views": 110, "recorded_at": "aaa"}
    check("structure: null control", raised(S, s0, s0), False)
    check("structure: a metric re-recorded down is routine",
          raised(S, s0, {**s0, "coordinator_loc": 9000, "recorded_at": "bbb"}), False)
    check("structure: a metric up is a raise", raised(S, s0, {**s0, "cut_views": 111}), True)
    check("structure: a metric deleted is a raise",
          raised(S, s0, {"coordinator_loc": 9062, "recorded_at": "aaa"}), True)
    check("structure: a new metric is not a raise", raised(S, s0, {**s0, "new_metric": 3}), False)

    M = "tests/mutation_budgets.json"
    m0 = {"_comment": "x", "max_survivor_fraction": {"changed": 0.2, "full": 0.3},
          "unpinned_sites": 3726, "last_measured": {"full": {"survivors": 12}},
          "survivor_triage": {"a.py:1 CONST": {"verdict": "gap"}},
          "killed_by": {"a.py:2 BOOLOP": {"killed_by": "tests/x.py"}}, "reason": "r"}
    check("mutation: null control", raised(M, m0, m0), False)
    check("mutation: ledger rows re-keyed after a line shift are routine",
          raised(M, m0, {**m0, "survivor_triage": {"a.py:5 CONST": {"verdict": "gap"}},
                         "killed_by": {"a.py:6 BOOLOP": {"killed_by": "tests/x.py"},
                                       "b.py:1 GUARD_OFF": {"killed_by": "tests/y.py"}},
                         "unpinned_sites": 3725, "last_measured": {"full": {"survivors": 30}}}), False)
    check("mutation: the unpinned count up is a raise", raised(M, m0, {**m0, "unpinned_sites": 3727}), True)
    check("mutation: a survivor fraction up is a raise",
          raised(M, m0, {**m0, "max_survivor_fraction": {"changed": 0.25, "full": 0.3}}), True)
    check("mutation: the committed count removed is a raise",
          raised(M, m0, {k: v for k, v in m0.items() if k != "unpinned_sites"}), True)

    C = "tests/coverage_budgets.json"
    c0 = {"package_percent_floor": 96.0, "package_percent_ceiling": 96.0, "pragmas": 12,
          "module_percent_floor": 95.0, "recorded_at": "t", "reason": "r"}
    check("coverage: null control", raised(C, c0, c0), False)
    check("coverage: a floor up, a pragma paid off, is routine",
          raised(C, c0, {**c0, "module_percent_floor": 95.5, "pragmas": 11, "reason": "s"}), False)
    check("coverage: a floor down is a raise", raised(C, c0, {**c0, "package_percent_floor": 95.9}), True)
    check("coverage: the ceiling down is a raise", raised(C, c0, {**c0, "package_percent_ceiling": 95.0}), True)
    check("coverage: a pragma added is a raise", raised(C, c0, {**c0, "pragmas": 13}), True)

    Y = "tests/cycle_budgets.json"
    y0 = {"recorded_at": "t", "winter/cycle": {"solves": 1, "payload_b": 89621,
                                               "retained_b_per_cycle": 1901, "yields": 517,
                                               "loop_calls": 2444}}
    check("cycle: null control", raised(Y, y0, y0), False)
    check("cycle: the file new at the head is routine", raised(Y, None, y0), False)
    check("cycle: fewer solves, more yields is routine",
          raised(Y, y0, {**y0, "winter/cycle": {**y0["winter/cycle"], "solves": 0, "yields": 600}}), False)
    check("cycle: a solve ceiling up is a raise",
          raised(Y, y0, {**y0, "winter/cycle": {**y0["winter/cycle"], "solves": 2}}), True)
    check("cycle: the yields floor down is a raise",
          raised(Y, y0, {**y0, "winter/cycle": {**y0["winter/cycle"], "yields": 400}}), True)

    T = "tests/stress_budgets.json"
    t0 = {"coverage_floor_override": {"cites": "ruling", "floor": 38},
          "flat/1z/dhw": {"ratio": 47.85, "rss_attrib_mb": 8.5, "rss_peak_mb": 84.3, "traced_peak_mb": 2.04}}
    check("stress: null control", raised(T, t0, t0), False)
    check("stress: a scenario re-recorded cheaper is routine",
          raised(T, t0, {**t0, "flat/1z/dhw": {"ratio": 40.0, "rss_attrib_mb": 8.0,
                                               "rss_peak_mb": 80.0, "traced_peak_mb": 2.0}}), False)
    check("stress: a ratio up is a raise",
          raised(T, t0, {**t0, "flat/1z/dhw": {**t0["flat/1z/dhw"], "ratio": 48.0}}), True)
    check("stress: a scenario dropped is a raise",
          raised(T, t0, {"coverage_floor_override": t0["coverage_floor_override"]}), True)
    check("stress: the override lowered is a raise",
          raised(T, t0, {**t0, "coverage_floor_override": {"cites": "ruling", "floor": 30}}), True)
    check("stress: the override withdrawn is routine (the literal is stricter)",
          raised(T, t0, {k: v for k, v in t0.items() if k != "coverage_floor_override"}), False)
    check("stress: an override granted is a raise",
          raised(T, {k: v for k, v in t0.items() if k != "coverage_floor_override"}, t0), True)
    # The override's optional production-call floor is a floor of its own
    # (D2-s2-01): absent is the share rule, the stricter state.
    t1 = {**t0, "coverage_floor_override": {**t0["coverage_floor_override"], "calls_floor": 6}}
    check("stress: a production-call floor added to an override is a raise",
          raised(T, t0, t1), True)
    check("stress: the production-call floor lowered is a raise",
          raised(T, t1, {**t1, "coverage_floor_override": {**t1["coverage_floor_override"], "calls_floor": 5}}), True)
    check("stress: the production-call floor raised is routine",
          raised(T, t1, {**t1, "coverage_floor_override": {**t1["coverage_floor_override"], "calls_floor": 7}}), False)
    check("stress: the production-call floor withdrawn is routine (the share rule is stricter)",
          raised(T, t1, t0), False)

    Y = "tests/typing_budgets.json"
    y0 = {"_comment": ["x"], "ruler": {"mypy": "2.3.1", "third_party": ["numpy"]}, "type_ignores": 0,
          "census": {"errors": 0, "by_code": {}, "environment": {"python": "3.13.15"}, "recorded_at": "a"},
          "recorded_at": "b"}
    check("typing: null control", raised(Y, y0, y0), False)
    check("typing: a re-measured environment and a new record sha are routine",
          raised(Y, y0, {**y0, "recorded_at": "c",
                         "census": {**y0["census"], "environment": {"python": "3.13.16"}, "recorded_at": "d"}}), False)
    check("typing: a type-ignore added is a raise", raised(Y, y0, {**y0, "type_ignores": 1}), True)
    check("typing: an error code appearing is a raise",
          raised(Y, y0, {**y0, "census": {**y0["census"], "by_code": {"arg-type": 1}}}), True)
    check("typing: the ruler's toolchain moved is a raise",
          raised(Y, y0, {**y0, "ruler": {"mypy": "2.4.0", "third_party": ["numpy"]}}), True)

    P = ".claude/workflows/policy_budgets.json"
    p0 = {"_comment": "c", "always_loaded_tokens": 3349, "_band": 500, "corpus_tokens": 55433,
          "roles": {"fixer": {"opens": ["a", "b"], "cap": 5852}},
          "files": {"CLAUDE.md": 211, "old.md": 10}}
    check("policy: null control", raised(P, p0, p0), False)
    check("policy: a cap down, a deleted file's cap dropped, a sample widened are routine",
          raised(P, p0, {**p0, "corpus_tokens": 55000, "files": {"CLAUDE.md": 211},
                         "roles": {"fixer": {"opens": ["a", "b", "c"], "cap": 5852}}},
                 head_has=lambda f: f != "old.md"), False)
    check("policy: a per-file cap up is a raise",
          raised(P, p0, {**p0, "files": {"CLAUDE.md": 212, "old.md": 10}}), True)
    # files_tokens is the per-file token cap beside `files`' line cap, so it
    # grades alike: with no rule it fell to `frozen` and even a deleted file's
    # token cap dropped read as a raise.
    tk0 = {**p0, "files_tokens": {"CLAUDE.md": 3605, "old.md": 120}}
    check("policy: a deleted file's token cap dropped, a token cap down, are routine",
          raised(P, tk0, {**tk0, "files_tokens": {"CLAUDE.md": 3600}}, head_has=lambda f: f != "old.md"), False)
    check("policy: a per-file token cap up is a raise",
          raised(P, tk0, {**tk0, "files_tokens": {"CLAUDE.md": 3606, "old.md": 120}}), True)
    check("policy: a token cap removed while its file is in the tree is a raise",
          raised(P, tk0, {**tk0, "files_tokens": {"CLAUDE.md": 3605}}), True)
    check("policy: the band widened is a raise", raised(P, p0, {**p0, "_band": 600}), True)
    check("policy: a role's sample narrowed is a raise",
          raised(P, p0, {**p0, "roles": {"fixer": {"opens": ["a"], "cap": 5852}}}), True)
    check("policy: a cap dropped while its file stays is a raise",
          raised(P, p0, {**p0, "files": {"CLAUDE.md": 211}}), True)

    I = "tests/ci_budgets.json"
    i0 = {"recorded_at": "a74520020", "reason": "initial", "archscore.family_splits": 0,
          "archscore.duplication_copies": 68, "script_runs_per_push": 53,
          "script_runs_full_case_pr": 53, "critical_path_minutes": 61.0}
    check("ci: null control", raised(I, i0, i0), False)
    check("ci: metrics tightened by a re-record are routine",
          raised(I, i0, {**i0, "script_runs_per_push": 40, "script_runs_full_case_pr": 40,
                         "critical_path_minutes": 60.5, "archscore.duplication_copies": 60,
                         "recorded_at": "bbb", "reason": "headroom landed"}), False)
    check("ci: a script-run count up is a raise",
          raised(I, i0, {**i0, "script_runs_per_push": 54}), True)
    check("ci: the full-case PR count up is a raise",
          raised(I, i0, {**i0, "script_runs_full_case_pr": 54}), True)
    check("ci: the report-only critical-path reference up is routine (C2)",
          raised(I, i0, {**i0, "critical_path_minutes": 61.5}), False)
    check("ci: an archscore vector entry up is a raise",
          raised(I, i0, {**i0, "archscore.duplication_copies": 69}), True)
    check("ci: an archscore cap removed is a raise",
          raised(I, i0, {k: v for k, v in i0.items() if k != "archscore.family_splits"}), True)
    # The retired timing band (C2) is a key the ratchet no longer knows: frozen,
    # so re-adding it and removing it are each a change only the owner signs.
    check("ci: the retired critical-path band re-added is frozen",
          raised(I, i0, {**i0, "critical_path_minutes_band": 1.3}), True)
    check("ci: the retired critical-path band removed is frozen (C2's own diff)",
          raised(I, {**i0, "critical_path_minutes_band": 1.3}, i0), True)
    check("ci: a key the ratchet does not know is frozen (the consumer refuses it too)",
          raised(I, i0, {**i0, "jobs_per_day": 3}), True)

    # A non-finite head value is no cap at all: each ratchet compares against
    # it and passes (`ok cut_views 110 <= nan`).
    for label, bad in (("NaN", float("nan")), ("+inf", float("inf")), ("-inf", float("-inf")),
                       ("a string", "110"), ("null", None), ("a bool", True)):
        check(f"structure: a metric set to {label} is a raise", raised(S, s0, {**s0, "cut_views": bad}), True)
        check(f"coverage: a floor set to {label} is a raise",
              raised(C, c0, {**c0, "package_percent_floor": bad}), True)
    check("structure: a new metric at NaN is a raise", raised(S, s0, {**s0, "new_metric": float("nan")}), True)
    check("structure: a new metric as a string is a raise", raised(S, s0, {**s0, "new_metric": "5"}), True)
    check("mutation: the survivor fraction at +inf is a raise",
          raised(M, m0, {**m0, "max_survivor_fraction": {"changed": float("inf"), "full": 0.3}}), True)
    check("stress: a ratio at NaN is a raise",
          raised(T, t0, {**t0, "flat/1z/dhw": {**t0["flat/1z/dhw"], "ratio": float("nan")}}), True)
    check("stress: the override floor at -inf is a raise",
          raised(T, t0, {**t0, "coverage_floor_override": {"cites": "ruling", "floor": float("-inf")}}), True)
    check("typing: a new error code at +inf is a raise",
          raised(Y, y0, {**y0, "census": {**y0["census"], "by_code": {"x": float("inf")}}}), True)
    check("policy: a per-file cap at NaN is a raise",
          raised(P, p0, {**p0, "files": {"CLAUDE.md": float("nan"), "old.md": 10}}), True)
    check("a NaN base lowered to a number is not a raise (null control)",
          raised(S, {**s0, "cut_views": float("nan")}, s0), False)

    G = "dev/governance/config/machinery_budgets.json"
    ex1 = {"pr": 3100, "measure": "ci_time", "before": 40, "after": 30, "before_command": "a",
           "after_command": "b", "evidence": "dev/x.txt"}
    g0 = {"_comment": "x", "window_merges": 580, "nonproduction_merges": 520,
          "nonproduction_merges_band": 5, "churn_per_kilo_product_lines": 13097,
          "churn_per_kilo_product_lines_band": 2436, "exemptions": [ex1]}
    check("machinery: null control", raised(G, g0, g0), False)
    check("machinery: a cap lowered is routine", raised(G, g0, {**g0, "nonproduction_merges": 519}), False)
    check("machinery: a cap raised is a raise", raised(G, g0, {**g0, "nonproduction_merges": 521}), True)
    check("machinery: a band widened is a raise",
          raised(G, g0, {**g0, "churn_per_kilo_product_lines_band": 2437}), True)
    check("machinery: an exemption appended is routine",
          raised(G, g0, {**g0, "exemptions": [ex1, {**ex1, "pr": 3101}]}), False)
    check("machinery: an exemption removed is a raise", raised(G, g0, {**g0, "exemptions": []}), True)
    check("machinery: an exemption edited in place is a raise",
          raised(G, g0, {**g0, "exemptions": [{**ex1, "after": 20}]}), True)
    check("machinery: the window changed is a raise, either way",
          (raised(G, g0, {**g0, "window_merges": 600}), raised(G, g0, {**g0, "window_merges": 560})),
          (True, True))
    check("machinery: a comment edited is routine", raised(G, g0, {**g0, "_comment": "y"}), False)

    T = "dev/governance/config/machinery_target_budgets.json"
    t0 = {"_recorded": "x", "anchor": "a" * 40, "every_merges": 290, "step": 48}
    check("target: null control", raised(T, t0, t0), False)
    check("target: a faster decline is routine",
          (raised(T, t0, {**t0, "step": 49}), raised(T, t0, {**t0, "every_merges": 289})), (False, False))
    check("target: a slower decline is a raise",
          (raised(T, t0, {**t0, "step": 47}), raised(T, t0, {**t0, "every_merges": 291})), (True, True))
    check("target: a moved anchor is a raise", raised(T, t0, {**t0, "anchor": "b" * 40}), True)
    check("target: the file removed is a raise", raised(T, t0, None), True)

    U = "tests/new_budgets.json"
    check("unknown file: a change with no schema is a raise", raised(U, {"x": 1}, {"x": 0}), True)
    check("unknown file: added is a raise", raised(U, None, {"x": 1}), True)
    check("a budget file deleted is a raise", raised(S, s0, None), True)
    check("a head that does not parse is a raise", bool(file_raises(S, _j(s0), "{")), True)

    # The owner's approval.
    H, OLD = "h" * 40, "o" * 40
    own = {"login": OWNER_LOGIN, "id": OWNER_ID, "type": OWNER_TYPE}
    app = {"login": "hpo-approver[bot]", "id": 330097732, "type": "Bot"}

    def rv(user, state, sha=H):
        return {"user": user, "state": state, "commit_id": sha}

    def rc(raises, reviews):
        def fn():
            if isinstance(reviews, Exception):
                raise reviews
            return reviews
        try:
            return decide(raises, fn, H)[0]
        except Exception as e:  # an escape is a verdict too, and never 0 or 1
            return f"raised {type(e).__name__}"

    R = ["x: 1 -> 2 (a cap went up)"]
    check("no raise: passes with no review at all (null control)", rc([], []), 0)
    check("no raise: never reads the API", rc([], RuntimeError("unreachable")), 0)
    check("an approved raise passes", rc(R, [rv(own, "APPROVED")]), 0)
    check("an unapproved raise fails", rc(R, []), 1)
    check("a raise approved only by the approver App fails", rc(R, [rv(app, "APPROVED")]), 1)
    check("a stale approval on an older SHA fails", rc(R, [rv(own, "APPROVED", OLD)]), 1)
    check("an approval then changes requested fails",
          rc(R, [rv(own, "APPROVED"), rv(own, "CHANGES_REQUESTED")]), 1)
    check("an approval then dismissed fails", rc(R, [rv(own, "APPROVED"), rv(own, "DISMISSED")]), 1)
    check("an approval then a comment still passes", rc(R, [rv(own, "APPROVED"), rv(own, "COMMENTED")]), 0)
    check("a stale approval then a fresh one passes",
          rc(R, [rv(own, "APPROVED", OLD), rv(own, "APPROVED")]), 0)
    check("an account named tvofi with another id fails",
          rc(R, [rv({**own, "id": OWNER_ID + 1}, "APPROVED")]), 1)
    check("the owner's id under another login fails (a rename is re-pinned, not followed)",
          rc(R, [rv({**own, "login": "tvofi-renamed"}, "APPROVED")]), 1)
    check("the owner's id and login on a non-User account fails",
          rc(R, [rv({**own, "type": "Bot"}, "APPROVED")]), 1)
    check("a reviews read that fails, fails closed", rc(R, RuntimeError("HTTP 502")), 1)

    # D11-s1-04 (card C17): an approval under the owner's account whose own
    # body says an agent gave it is not the owner's. The first five bodies are
    # the finder's reproduction, copied from merged PRs' owner reviews
    # (#1637, #1617, the 12-merge snapshot); the last is the footer every
    # agent-posted GitHub review carries.
    for label, body in (
            ("the orchestrator's mandate wording",
             "Owner approval of the code-owned tools/audit/prepr.sh at head e3d0d634. "
             "The orchestrator gives it under tvofi's explicit mandate"),
            ("the 'given by the orchestrator' wording",
             "Owner approval of policy and code-owned paths at head 240b96f3, "
             "given by the orchestrator under tvofi's explicit mandate"),
            ("a seat's wording", "Approved by the fix seat after review"),
            ("a delegation's wording", "Approving on tvofi's behalf"),
            ("a mandate named alone", "Approved under the owner's mandate"),
            ("the agent footer", "LGTM\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_")):
        check(f"a raise approved at the head by an agent-declared review fails ({label})",
              rc(R, [{**rv(own, "APPROVED"), "body": body}]), 1)
    decl = {**rv(own, "APPROVED"), "body": "The orchestrator gives it under tvofi's explicit mandate"}
    check("the owner's own approval at the head still passes beside an agent-declared one",
          rc(R, [rv(own, "APPROVED"), decl]), 0)
    check("an agent-declared approval does not revive the owner's stale one",
          rc(R, [rv(own, "APPROVED", OLD), decl]), 1)
    check("an owner approval with an empty body passes (null control)",
          rc(R, [{**rv(own, "APPROVED"), "body": ""}]), 0)
    check("an owner approval whose body names no agent passes (null control)",
          rc(R, [{**rv(own, "APPROVED"), "body": "Approved: the cap raise is worth it."}]), 0)
    check("the refusal names why",
          "agent" in approval([decl], H)[1], True)

    # The owner's recorded mandate (tvofi, 2026-10-02): an agent's review under
    # the owner's account, declared as such, is decisive when it cites a
    # MANDATE comment tvofi wrote on a record issue that covers budget raises and was in
    # force when the review was submitted. Each refusal arm below has a passing
    # neighbour that differs from it in the one field the arm reads.
    MID, RID = 4100000001, 4100000002
    MAND = (f"MANDATE: agents may approve as {OWNER_LOGIN}, scope budget-raise, "
            "from 2026-10-02T06:00Z until 2026-10-03T06:00Z")

    def mandate(body=MAND, user=own, created="2026-10-02T05:30:00Z", updated=None,
                issue=RECORD_ISSUE, cid=MID) -> dict:
        return {"id": cid, "user": user, "body": body, "created_at": created,
                "updated_at": updated or created,
                "issue_url": f"https://api.github.com/repos/{DEFAULT_REPO}/issues/{issue}"}

    def revoke(cid=MID, user=own, rid=RID) -> dict:
        return {"id": rid, "user": user, "body": f"MANDATE REVOKED {cid}",
                "created_at": "2026-10-02T08:00:00Z", "updated_at": "2026-10-02T08:00:00Z",
                "issue_url": f"https://api.github.com/repos/{DEFAULT_REPO}/issues/{RECORD_ISSUE}"}

    def agent(sha=H, at="2026-10-02T07:00:00Z", cite=f"mandate {MID}", state="APPROVED") -> dict:
        return {**rv(own, state, sha), "submitted_at": at,
                "body": f"Agent review of the raise, under {OWNER_LOGIN}'s {cite}.\n\n"
                        "---\n_Generated by [Claude Code](https://claude.ai/code)_"}

    # tvofi, 2026-10-14: a mandated raise also owes the body's justification
    # section (JUSTIFICATION_HEADING); the owner's own approval does not.
    JUST = ("## Summary\n\nRaise.\n\n## Raise justification\n\n"
            "Payments tried: moved the helper into its caller; reverted, arch_score worsened.\n"
            "Architecture score: dS -0.1234 WORSENS\n  hub_writes 70 -> 71  -0.0310\n\n## Tests\n\nx\n")

    def rcm(reviews, comment=None, thread=(), raises=R, body=JUST, score=None):
        if comment is None:
            comment = mandate()
        calls.clear()
        reads.clear()
        scored.clear()

        def fetch(cid):
            calls.append(cid)
            if isinstance(comment, Exception):
                raise comment
            return (comment if comment != "missing" else None), list(thread)

        def text():
            reads.append(1)
            if isinstance(body, Exception):
                raise body
            return body
        def measure():
            scored.append(1)
            if isinstance(score, Exception):
                raise score
            return score
        try:
            return decide(raises, lambda: reviews, H, fetch, text, None if score is None else measure)
        except Exception as e:  # an escape is a verdict too, and never 0 or 1
            return f"raised {type(e).__name__}", []
    calls: list = []
    reads: list = []
    scored: list = []

    ok_ = rcm([agent()])
    check("mandate: an agent's approval at the head under a budget-raise mandate passes", ok_[0], 0)
    check("mandate: ... and the verdict names the mandate it used",
          any(ln.startswith("PASS: ") and f"mandate {MID}" in ln for ln in ok_[1]), True)
    check("mandate: ... and the review stays declared an agent's (nothing hides authorship)",
          bool(AGENT_DECLARED.search(agent()["body"])), True)
    check("mandate: scope all covers a raise",
          rcm([agent()], mandate(MAND.replace("budget-raise", "all")))[0], 0)
    check("mandate: until programme-end is open-ended",
          rcm([agent(at="2027-06-01T00:00:00Z")],
              mandate(MAND.replace("2026-10-03T06:00Z", "programme-end")))[0], 0)
    check("mandate: the review's comment URL is a citation too",
          rcm([agent(cite=f"mandate https://github.com/{DEFAULT_REPO}/issues/201#issuecomment-{MID}")])[0], 0)
    check("mandate: no raise reads no mandate (null control)",
          (rcm([agent()], raises=[])[0], calls), (0, []))
    # Refusal arm: the mandate has expired.
    check("mandate: a review submitted after `until` fails",
          rcm([agent(at="2026-10-03T06:00:01Z")])[0], 1)
    check("mandate: a review submitted exactly at `until` fails", rcm([agent(at="2026-10-03T06:00:00Z")])[0], 1)
    check("mandate: a review submitted before `from` fails", rcm([agent(at="2026-10-02T05:59:59Z")])[0], 1)
    check("mandate: a `from` back-dated before the comment existed starts at the comment",
          rcm([agent(at="2026-10-02T06:30:00Z")], mandate(created="2026-10-02T06:45:00Z"))[0], 1)
    check("mandate: a mandate edited after the review fails",
          rcm([agent()], mandate(updated="2026-10-02T07:30:00Z"))[0], 1)
    check("mandate: a review with no submitted_at fails", rcm([{**agent(), "submitted_at": None}])[0], 1)
    # Refusal arm: the mandate was revoked.
    check("mandate: a mandate tvofi revoked fails", rcm([agent()], thread=[revoke()])[0], 1)
    check("mandate: ... and the refusal names the revocation",
          any(str(RID) in ln and "revoked" in ln for ln in rcm([agent()], thread=[revoke()])[1]), True)
    check("mandate: a revocation by another account revokes nothing (null control)",
          rcm([agent()], thread=[revoke(user={"login": "someone", "id": 1, "type": "User"})])[0], 0)
    check("mandate: a revocation of another mandate revokes nothing (null control)",
          rcm([agent()], thread=[revoke(cid=MID + 7)])[0], 0)
    # Refusal arm: the mandate comment is not tvofi's.
    check("mandate: a mandate comment by another account fails",
          rcm([agent()], mandate(user={"login": "someone", "id": 1, "type": "User"}))[0], 1)
    check("mandate: a mandate comment by an account named tvofi with another id fails",
          rcm([agent()], mandate(user={**own, "id": OWNER_ID + 1}))[0], 1)
    check("mandate: a mandate comment by the approver App fails", rcm([agent()], mandate(user=app))[0], 1)
    check("mandate: a mandate comment on another issue fails", rcm([agent()], mandate(issue=1838))[0], 1)
    check("mandate: a mandate on #201, the record before the comment cap, still passes",
          rcm([agent()], mandate(issue=201))[0], 0)
    check("mandate: ... and a revocation on the continuation issue still voids it",
          rcm([agent()], mandate(issue=201), thread=[revoke()])[0], 1)
    check("mandate: the record issue is the last of RECORD_ISSUES, and #201 one of them",
          (RECORD_ISSUE == RECORD_ISSUES[-1], 201 in RECORD_ISSUES, RECORD_ISSUE != 201), (True, True, True))
    check("mandate: a cited comment that does not exist fails", rcm([agent()], "missing")[0], 1)
    check("mandate: a mandate comment on #201 of another repository fails",
          rcm([agent()], {**mandate(), "issue_url": "https://api.github.com/repos/evil/other/issues/201"})[0], 1)
    check("mandate: a mandate read that fails, fails closed", rcm([agent()], RuntimeError("HTTP 502"))[0], 1)
    check("mandate: a body that is not the grammar fails",
          rcm([agent()], mandate("agents may approve as tvofi for budget raises until Friday"))[0], 1)
    check("mandate: a time with no zone fails",
          rcm([agent()], mandate(MAND.replace("2026-10-02T06:00Z", "2026-10-02T06:00")))[0], 1)
    # Refusal arm: the scope does not cover budget raises.
    check("mandate: scope code-owned does not cover a raise",
          rcm([agent()], mandate(MAND.replace("budget-raise", "code-owned")))[0], 1)
    # MANDATE_COVERS_CODE_OWNED, merge_pr.sh's owner mode: code-owned or all, never budget-raise.
    def covers_code_owned(scope):
        return mandate_state(MID, mandate(MAND.replace("budget-raise", scope)), [],
                             _when("2026-10-02T07:00:00Z"), "2026-10-02T07:00:00Z", "merge",
                             MANDATE_COVERS_CODE_OWNED, "an owner approval of code-owned paths")[0]
    check("mandate: scope code-owned covers an owner approval of code-owned paths",
          covers_code_owned("code-owned"), True)
    check("mandate: scope all covers an owner approval of code-owned paths", covers_code_owned("all"), True)
    check("mandate: scope budget-raise does not cover an owner approval of code-owned paths",
          covers_code_owned("budget-raise"), False)
    # Refusal arm: the review is not on the head.
    check("mandate: a mandated approval on a non-head commit fails", rcm([agent(sha=OLD)])[0], 1)
    # What the mandate leaves as it was.
    check("mandate: an agent's approval citing no mandate still fails (null control)",
          rcm([agent(cite="explicit mandate")])[0], 1)
    check("mandate: a review citing two mandates fails",
          rcm([agent(cite=f"mandate {MID} and mandate {MID + 1}")])[0], 1)
    check("mandate: an agent's CHANGES_REQUESTED under a mandate decides nothing",
          rcm([agent(), agent(state="CHANGES_REQUESTED")])[0], 0)
    check("mandate: the owner's own later CHANGES_REQUESTED still decides",
          rcm([agent(), rv(own, "CHANGES_REQUESTED")])[0], 1)
    check("mandate: a mandated approval from another account is not the owner's",
          rcm([{**agent(), "user": app}])[0], 1)
    # Round 2 (fix review of #1843). The kill switch is matched loosely, since
    # over-revoking fails safe and a near miss failed open: tvofi's comment
    # naming the id with any form of "revoke" voids it, on any line.
    for form in (f"MANDATE REVOKED {MID}.", f"MANDATE REVOKED #{MID}", f"MANDATE REVOKED: {MID}",
                 f"Mandate revoked {MID}", f"Ending it now.\nMANDATE REVOKED {MID}",
                 f"I revoke mandate https://github.com/{DEFAULT_REPO}/issues/201#issuecomment-{MID}"):
        check(f"mandate: the revocation {form!r} revokes",
              rcm([agent()], thread=[{**revoke(), "body": form}])[0], 1)
    check("mandate: a revocation naming a longer id that contains this one revokes nothing (null control)",
          rcm([agent()], thread=[{**revoke(), "body": f"MANDATE REVOKED {MID}9"}])[0], 0)
    check("mandate: a revocation naming a longer id that ends in this one revokes nothing (null control)",
          rcm([agent()], thread=[{**revoke(), "body": f"MANDATE REVOKED 9{MID}"}])[0], 0)
    check("mandate: tvofi's comment naming the id with no revocation word revokes nothing (null control)",
          rcm([agent()], thread=[{**revoke(), "body": f"Agents are working under mandate {MID}."}])[0], 0)
    # A mandate comment edited at any time grants nothing: anyone with write
    # access can edit tvofi's comment, and its user field stays tvofi.
    check("mandate: a mandate edited before the review fails",
          rcm([agent()], mandate(created="2026-09-01T00:00:00Z", updated="2026-10-02T06:30:00Z"))[0], 1)
    check("mandate: ... and the refusal says it was edited",
          any("edited" in ln for ln in rcm([agent()], mandate(updated="2026-10-02T05:31:00Z"))[1]), True)
    check("mandate: a body that is not the grammar is refused as such, not as an unread mandate",
          any("not the mandate grammar" in ln for ln in rcm([agent()], mandate("MANDATE: agents may approve"))[1]),
          True)
    # #4646 (D11-k2-5): a mandate body past its grammar line that declares an agent posted it
    # grants nothing, matching AGENT_DECLARED on reviews; plain human prose stays in force.
    for tag, extra in (
        ("orchestrator", "Posted by the round-11 orchestrator at the owner's explicit instruction."),
        ("seat", "Posted from a seat session."),
        ("mandate", "Successor to mandate 6715477401."),
        ("on behalf of", "Posted on behalf of the owner."),
        ("delegated", "Delegated posting."),
        ("claude.ai/code", "https://claude.ai/code"),
        ("generated by claude", "Generated by Claude"),
    ):
        decl = mandate(MAND + "\n" + extra)
        res = rcm([agent()], decl)
        check(f"mandate: body declaring '{tag}' past line 1 is refused",
              (res[0], any("declares an agent" in ln for ln in res[1])), (1, True))
        check(f"mandate: '{tag}' body stays revocable (fail-safe)",
              revocable(decl, _when("2026-10-02T07:00:00Z")), True)
    check("mandate: plain human note past line 1 stays in force (null control)",
          rcm([agent()], mandate(MAND + "\nExtended for the next round."))[0], 0)
    # A mandate lets an agent approve; it does not let one overrule tvofi.
    check("mandate: a mandated approval does not override tvofi's own earlier CHANGES_REQUESTED",
          rcm([rv(own, "CHANGES_REQUESTED"), agent()])[0], 1)
    check("mandate: ... and the refusal says so",
          any("CHANGES_REQUESTED" in ln for ln in rcm([rv(own, "CHANGES_REQUESTED"), agent()])[1]), True)
    check("mandate: tvofi's own later approval clears his CHANGES_REQUESTED, as before (null control)",
          rcm([rv(own, "CHANGES_REQUESTED"), agent(), rv(own, "APPROVED")])[0], 0)
    check("mandate: tvofi's own earlier DISMISSED blocks nothing",
          rcm([rv(own, "DISMISSED"), agent()])[0], 0)

    # The raise justification (tvofi, 2026-10-14): under a mandate, the body
    # names the payments tried and the arch_score figures; the owner's own
    # approval owes no section, and outside a mandate no section helps an agent.
    no_sec = "## Summary\n\nRaise.\n\n## Tests\n\nx\n"
    ok_ = rcm([agent()])
    check("justification: mandated + section passes", (ok_[0], len(reads)), (0, 1))
    check("justification: mandated + no section is refused", rcm([agent()], body=no_sec)[0], 1)
    check("justification: ... and the refusal names the section",
          any("Raise justification" in ln for ln in rcm([agent()], body=no_sec)[1]), True)
    check("justification: owner's own review passes without the section, body unread",
          (rcm([rv(own, "APPROVED")], body=no_sec)[0], reads), (0, []))
    check("justification: an expired mandate is refused, section or not",
          rcm([agent(at="2026-10-03T06:00:01Z")])[0], 1)
    check("justification: an agent with no mandate is refused, section or not",
          rcm([agent(cite="explicit mandate")])[0], 1)
    check("justification: no raise reads no body (null control)", (rcm([agent()], raises=[])[0], reads), (0, []))
    check("justification: a section with no arch_score figure is refused",
          rcm([agent()], body=JUST.replace("Architecture score: dS -0.1234 WORSENS", "Architecture score: worse"))[0], 1)
    check("justification: a section with no payment is refused",
          rcm([agent()], body=JUST.replace("Payments tried: moved", "Payments tried:\nmoved"))[0], 1)
    check("justification: figures under another heading do not count",
          rcm([agent()], body=JUST.replace("## Raise justification\n\n", "") .replace("## Tests", "## Raise justification\n\n## Tests"))[0], 1)
    check("justification: figures in a later section do not count for an empty one",
          rcm([agent()], body=("## Raise justification\n\nnone\n\n## Tests\n\n"
                               "Payments tried: x\nArchitecture score: dS +0.1000 IMPROVES\n"))[0], 1)
    check("justification: a heading only inside other text does not count",
          rcm([agent()], body=JUST.replace("## Raise justification", "See ## Raise justification"))[0], 1)
    check("justification: an empty body is refused", rcm([agent()], body=None)[0], 1)
    check("justification: a body read that fails, fails closed", rcm([agent()], body=RuntimeError("HTTP 502"))[0], 1)
    check("justification: a score line with no verdict word is refused",
          justification(JUST.replace(" WORSENS\n", "\n"))[0], False)

    # The figure itself (the #3045 fix review): on the mandated arm, the LAST score
    # line of the section must be the figure score.py measures for the head.
    TRUE = "Architecture score: dS +0.0000 NULL"
    PLANT = JUST.replace("dS -0.1234 WORSENS", "dS +0.0012 IMPROVES")
    TRUE_BODY = JUST.replace("dS -0.1234 WORSENS", "dS +0.0000 NULL")
    got = rcm([agent()], body=PLANT, score=TRUE)
    check("score: a planted false IMPROVES under a mandate is refused", got[0], 1)
    check("score: ... and the refusal names both figures",
          any("+0.0012 IMPROVES" in ln and "+0.0000 NULL" in ln for ln in got[1]), True)
    check("score: the true figure passes (null control)", (rcm([agent()], body=TRUE_BODY, score=TRUE)[0], len(scored)), (0, 1))
    check("score: the same dS with another verdict word is refused",
          rcm([agent()], body=TRUE_BODY.replace(" NULL", " IMPROVES"), score=TRUE)[0], 1)
    check("score: a figure at fewer decimals that equals the measured one passes",
          rcm([agent()], body=TRUE_BODY.replace("+0.0000", "+0.0"), score=TRUE)[0], 0)
    check("score: -0.0000 is the same figure as +0.0000",
          rcm([agent()], body=TRUE_BODY.replace("+0.0000", "-0.0000"), score=TRUE)[0], 0)
    check("score: the true figure last, after a payment's own line, passes (earlier lines are shape-only)",
          rcm([agent()], body=TRUE_BODY.replace(TRUE, "Architecture score: dS -0.0310 WORSENS\n" + TRUE),
              score=TRUE)[0], 0)
    check("score: a wrong figure after the true one is refused (carry 5)",
          rcm([agent()], body=TRUE_BODY.replace(TRUE, TRUE + "\nArchitecture score: dS -0.0310 WORSENS"),
              score=TRUE)[0], 1)
    check("score: the true figure under another heading does not count",
          rcm([agent()], body=PLANT.replace("## Tests\n", f"## Figures\n\n{TRUE}\n\n## Tests\n"), score=TRUE)[0], 1)
    check("score: score.py's inadmissible suffix still reads",
          rcm([agent()], body=JUST, score="Architecture score: dS -0.1234 WORSENS (inadmissible: hub_writes 70->71)")[0], 0)
    check("score: a scorer that fails is a refusal", rcm([agent()], body=TRUE_BODY, score=RuntimeError("exit 2"))[0], 1)
    check("score: a scorer line that does not read is a refusal", rcm([agent()], body=TRUE_BODY, score="Traceback")[0], 1)
    check("score: the owner's own approval measures nothing", (rcm([rv(own, "APPROVED")], score=TRUE)[0], len(scored)), (0, 0))
    check("score: a malformed section is refused before any measurement",
          (rcm([agent()], body=no_sec, score=TRUE)[0], len(scored)), (1, 0))

    # --check-body (Triage P-F): the same justification(), on a body file, as
    # the process policy_lint.mjs --pr-body runs. The three shapes the gate
    # refused after pr-contract passed them (#2633; #2647, twice) exit 1 with
    # the clause named; the accepted shape exits 0.
    with tempfile.TemporaryDirectory() as tmp:
        def cli(*argv: str, body: str | None = None) -> tuple[int, str]:
            path = os.path.join(tmp, "body.md")
            if body is not None:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
            r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), *argv],
                               capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        sec = "## Summary\n\nRaise.\n\n## Raise justification\n\n"
        good = sec + "Payments tried: x\nArchitecture score: dS +0.1000 IMPROVES\n\n## Tests\n\nx\n"
        body_path = os.path.join(tmp, "body.md")
        rc_, said = cli("--check-body", body_path, body=good)
        check("--check-body: payments and a verdict-bearing score in the section exit 0 (null control)",
              (rc_, "names the payments tried" in said), (0, True))
        for label, bad, clause in (
                ("a bare `Payments tried:` heading over a list",
                 sec + "- Payments tried:\n  - x\n- Architecture score: dS +0.1000 IMPROVES\n", "Payments tried"),
                ("a score line with no verdict word",
                 sec + "Payments tried: x\nArchitecture score: dS +0.1000\n", "Architecture score"),
                ("a verdict-bearing score line outside the section",
                 sec + "Payments tried: x\n\n## Figures\n\nArchitecture score: dS +0.1000 IMPROVES\n", "Architecture score")):
            rc_, said = cli("--check-body", body_path, body=bad)
            check(f"--check-body: {label} exits 1 and names the clause", (rc_, clause in said), (1, True))
        rc_, said = cli("--check-body", os.path.join(tmp, "absent.md"))
        check("--check-body: an unreadable body exits 1", (rc_, "unreadable" in said), (1, True))
        check("--check-body: no path exits 2", cli("--check-body")[0], 2)

    # Every tracked budget file, as it stands: the schema must know it, a copy
    # must not raise against itself, every cap moved the strict way must be
    # routine, and every cap moved the loose way must be a raise. A key the
    # schema no longer matches falls to `frozen`, which the strict move reds.
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        root = subprocess.run(["git", "-C", here, "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, check=True).stdout.strip()
        tracked = [p for p in subprocess.run(["git", "-C", root, "ls-files"], capture_output=True,
                                             text=True, check=True).stdout.splitlines() if p.endswith(SUFFIX)]
    except (OSError, subprocess.CalledProcessError) as e:
        root, tracked = "", []
        print(f"  FAIL the tracked budget files could not be listed ({e})")
        fails += 1
    check("the tree has budget files to read", len(tracked) >= len(SCHEMA), True)
    for p in tracked:
        text = open(os.path.join(root, p), encoding="utf-8").read()
        doc = json.loads(text)
        leaves = flatten(doc)
        rules = SCHEMA.get(p)
        check(f"{p}: has a schema", rules is not None, True)
        rules = rules or []
        caps = {k: v for k, v in leaves.items()
                if kind_of(rules, k) in (MAX, MAX0, MIN, CAPFILE) and _num(v)}
        check(f"{p}: carries at least one cap the gate reads", len(caps) > 0, True)
        check(f"{p}: null control, the file against itself", file_raises(p, text, text), [])

        def moved(sign: int) -> dict:
            out = json.loads(text)
            for k, v in caps.items():
                d = out
                for seg in k[:-1]:
                    d = d[seg]
                up = kind_of(rules, k) in (MIN,)
                step = 1 if isinstance(v, int) else 0.5
                d[k[-1]] = v + (step if up else -step) * sign
            return out
        strict = file_raises(p, text, _j(moved(1)))
        check(f"{p}: every cap moved the strict way is routine ({len(caps)} cap(s))", strict, [])
        loose = file_raises(p, text, _j(moved(-1)))
        check(f"{p}: every cap moved the loose way is a raise", len(loose), len(caps))

    for name, got, want in _carry_arms():
        check(name, got, want)

    for name, got, want in _commit_id_barrier(root) + _reader_barrier(root):
        check(name, got, want)

    for name, got, want in _end_to_end():
        check(name, got, want)

    print(f"budget_raise_gate self-test: {n} checks, {fails} failed")
    return 1 if fails else 0


# --- the carry rule, against a real scratch repository ------------------------

def _carry_arms() -> list[tuple[str, object, object]]:
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, "..", "..", "tests"))
    from throwaway_git import throwaway_git_init
    out: list[tuple[str, object, object]] = []
    with tempfile.TemporaryDirectory() as repo:
        env = throwaway_git_init(repo, "-q", "-b", "main")

        def git(*a):
            r = subprocess.run(["git", *a], cwd=repo, env=env, capture_output=True, text=True)
            return r.returncode, r.stdout

        def must(*a) -> str:
            rc, o = git(*a)
            if rc:
                raise RuntimeError(f"fixture git {' '.join(a)} exited {rc}")
            return o.strip()

        def write(path, text):
            full = os.path.join(repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)

        def commit(files, subject="c", *extra) -> str:
            for path, text in files.items():
                write(path, text)
            must("add", "-A")
            must("commit", "-q", "--allow-empty", "-m", subject, *extra)
            return must("rev-parse", "HEAD")

        def on(branch, start=None):
            must("checkout", "-q", "-B", branch, *([start] if start else []))

        def merged(branch, start, other, extra=None) -> str:
            on(branch, start)
            git("merge", "-q", "--no-commit", "--no-ff", other)
            return commit(extra or {}, "merge")

        # f.txt holds two identical blocks, far apart, so a change can move
        # between them with the same context.
        block = "a\nb\nc\n{}\nd\ne\nf\n"
        pad = "".join(f"p{i}\n" for i in range(20))

        def f_text(first="X", second="X", top="", tail="end"):
            return top + "start\n" + block.format(first) + pad + block.format(second) + pad + tail + "\n"
        budgets = "tests/mutation_budgets.json"
        m0 = commit({"f.txt": f_text(), "g.txt": "g\n", "other.txt": "o\n", budgets: '{"n": 1}\n'})
        on("pr", m0)
        a = commit({"f.txt": f_text("Y"), "g.txt": "g changed\n"})
        on("main", m0)
        commit({"other.txt": "o2\n"})
        m2 = commit({"f.txt": f_text(tail="END")})
        commit({"f.txt": f_text(top="t1\nt2\n", tail="END")})

        def carries(head, approved=a, main="main", runner=git_reader(repo)):
            return approval_carries(approved, head, main, runner)[0]

        def arm(name, want, *args, **kw):
            out.append((f"carry: {name}", carries(*args, **kw), want))

        arm("the approved commit is the head", True, a)
        other = merged("t1", a, "main~2")
        arm("a clean merge of a main that touched another file", True, other)
        shifted = merged("t2", a, "main")
        arm("a clean merge of a main that shifted the file's line numbers", True, shifted)
        on("t3", a)
        arm("an empty commit", True, commit({}, "empty"))
        on("t4", a)
        commit({"other.txt": "scratch\n"})
        arm("a change added and reverted", True, commit({"other.txt": "o\n"}))
        on("t5", a)
        arm("a branch commit changing code", False, commit({"g.txt": "g again\n"}))
        arm("a merge that smuggles a line into a file", False,
            merged("t6", a, "main", {"other.txt": "o2\nsmuggled\n"}))
        on("t7", a)
        arm("the approved change moved to other code with the same context", False,
            commit({"f.txt": f_text(second="Y")}))
        on("main_conflict", m0)
        commit({"f.txt": f_text("Z")})
        arm("a hand-resolved conflicting merge", False,
            merged("t8", a, "main_conflict", {"f.txt": f_text("YZ")}), main="main_conflict")
        on("t9", a)
        bot = commit({budgets: '{"n": 2}\n'}, "ci: pin killed mutants",
                     "--author=github-actions[bot] <bot@example.test>")
        arm("a bot commit writing a budget file", False, bot)
        on("main_part", m0)
        commit({"g.txt": "g changed\n"})
        arm("main landed part of the pull request's own diff", False,
            merged("t10", a, "main_part"), main="main_part")
        on("t11", m0)
        forced = commit({"f.txt": f_text("Y"), "g.txt": "g changed\n"}, "rewritten")
        arm("a force-pushed head that does not descend", False, forced)
        arm("an unknown head", False, "f" * 40)
        arm("an unknown approved commit", False, other, approved="f" * 40)
        arm("no approved commit", False, other, approved=None)
        arm("an abbreviated approved commit", False, other, approved=a[:12])
        arm("an abbreviated head", False, other[:12])
        for name, fails in (("merge-base --is-ancestor", lambda g: g[:2] == ("merge-base", "--is-ancestor")),
                            ("merge-base with main", lambda g: g[:2] == ("merge-base", "main")),
                            ("merge-tree", lambda g: g[0] == "merge-tree"),
                            ("rev-parse", lambda g: g[0] == "rev-parse"),
                            ("diff", lambda g: g[0] == "diff")):
            # The real output with rc 1, so only the rc is there to refuse on.
            arm(f"a failing {name} is no carry", False, shifted,
                runner=lambda *g: (1, git(*g)[1]) if fails(g) else git(*g))
        must("config", "alias.noisy", "!printf 'a\\r\\n\\377'; echo noise >&2; exit 3")
        out.append(("reader: the exit code and stdout alone, byte for byte, in the directory it was given",
                    (git_reader(repo)("noisy"), git_reader(repo)("rev-parse", "main")),
                    ((3, "a\r\n\udcff"), git("rev-parse", "main"))))
        arm("the approved head itself, with no git to ask", True, a, runner=lambda *g: (128, ""))
        for name, has, want in (("absent objects are fetched, each by its sha", 1, [a, shifted]),
                                ("objects at hand are not fetched", 0, [])):
            asked: list = []

            def fetching(*g):
                if g[0] == "fetch":
                    asked.append(g[-1])
                return (has, "") if g[0] in ("cat-file", "fetch") else git(*g)
            out.append((f"carry: {name}", (carries(shifted, runner=fetching), asked), (True, want)))
        arm("a merge base that does not read as a 40-hex commit is no carry", False, shifted,
            runner=lambda *g: (0, git(*g)[1][:12]) if g[:2] == ("merge-base", "main") else git(*g))

    reviews = [{"user": {"login": OWNER_LOGIN, "id": OWNER_ID, "type": OWNER_TYPE},
                "state": "APPROVED", "commit_id": "a" * 40, "body": "ok"}]
    head = "b" * 40
    yes, no = (lambda c: (True, "unchanged")), (lambda c: (False, "changed"))
    ok, why = approval(reviews, head, carries=yes)
    out.append(("approval: a carried approval passes and names the carry",
                (ok, "carried: unchanged" in why), (True, True)))
    ok, why = approval(reviews, head, carries=no)
    out.append(("approval: one that does not carry is refused as not this head",
                (ok, "not this head" in why and "changed" in why), (False, True)))
    ok, why = approval(reviews, head)
    out.append(("approval: with no predicate another commit is refused",
                (ok, "not this head" in why), (False, True)))
    ok, why = approval(reviews, "a" * 40)
    out.append(("approval: at the head no carry is named", (ok, "carried" in why), (True, False)))
    out.append(("approval: CHANGES_REQUESTED refuses though it would carry",
                approval([dict(reviews[0], state="CHANGES_REQUESTED")], head, carries=yes)[0], False))
    out.append(("decide: a raise passes on a carried approval, and not without the predicate",
                (decide(["r"], lambda: reviews, head, carries=yes)[0],
                 decide(["r"], lambda: reviews, head)[0]), (0, 1)))
    return out


# --- the barrier: no new reader of a review's commit that skips the carry ----

#: (path, function) -> why its own `commit_id` comparison is right.
COMMIT_ID_ALLOW = {
    ("tools/audit/seat/merge_train.py", "policy_approval_due"):
        "asks the carry in the same expression as the comparison",
    ("tools/pr/outside.py", "approve"):
        "reads back the review it has just posted at this head, where only that commit will do",
}
OWNER_NAMES = {"_is_owner", "OWNER", "OWNER_LOGIN"}


def _compares_commit_id(path: str, source: str) -> "list[tuple[str, str]]":
    """(path, function) of each function, self-tests apart, that names an owner
    test and compares a review's `commit_id` with something not a constant."""
    def reads(n) -> bool:
        if isinstance(n, ast.Subscript):
            key = n.slice
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
            key = n.args[0]
        else:
            return False
        return isinstance(key, ast.Constant) and key.value == "commit_id"

    tree = ast.parse(source, path)
    tops = [n for body in [tree.body] + [c.body for c in tree.body if isinstance(c, ast.ClassDef)]
            for n in body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    found = []
    for fn in tops:
        if "self_test" in fn.name:
            continue
        nodes = list(ast.walk(fn))
        if not OWNER_NAMES & {getattr(n, "id", getattr(n, "attr", None)) for n in nodes}:
            continue
        for c in (n for n in nodes if isinstance(n, ast.Compare)):
            sides = [c.left, *c.comparators]
            if any(isinstance(op, (ast.Eq, ast.NotEq))
                   and any(reads(x) and not isinstance(y, ast.Constant) for x, y in ((l, r), (r, l)))
                   for op, l, r in zip(c.ops, sides, sides[1:])):
                found.append((path, fn.name))
                break
    return found


def _commit_id_barrier(root: str) -> list[tuple[str, object, object]]:
    planted = ('def gate(r, h):\n    return g._is_owner(r["user"]) and r.get("commit_id") == h\n'
               'class C:\n    def m(self, r, h):\n        return OWNER and h != r["commit_id"]\n')
    null = ('def a(r, h):\n    return r.get("commit_id") == h\n'
            'def b(r):\n    return OWNER and r.get("commit_id") == "x"\n'
            'def c(r, h):\n    return OWNER and carries(r.get("commit_id"), h)\n'
            'def _self_test(r, h):\n    return OWNER and r["commit_id"] == h\n')
    paths = subprocess.run(["git", "-C", root, "ls-files", "tools/*.py"], capture_output=True,
                           text=True, check=True).stdout.splitlines()
    found: set = set()
    unread = []
    for p in paths:
        try:
            with open(os.path.join(root, p), encoding="utf-8") as f:
                source = f.read()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                found.update(_compares_commit_id(p, source))
        except (OSError, SyntaxError, ValueError) as e:
            unread.append(f"{p}: {type(e).__name__}")
    return [
        ("barrier: a planted comparison is caught", _compares_commit_id("p.py", planted),
         [("p.py", "gate"), ("p.py", "m")]),
        ("barrier: null control", _compares_commit_id("n.py", null), []),
        ("barrier: every tools file was parsed", (len(paths) > 0, unread), (True, [])),
        ("barrier: no unlisted comparison of a review's commit_id (ask approval_carries)",
         sorted(found - set(COMMIT_ID_ALLOW)), []),
        ("barrier: every allow-list entry still matches",
         sorted(set(COMMIT_ID_ALLOW) - found), []),
    ]


#: What a caller may hand `approval_carries` to read git with: the shared
#: runner, or the method by which the train and the tick reach it.
READERS = {"git_reader", "git_read"}


def _own_runners(path: str, source: str) -> "list[tuple[str, int]]":
    """(path, line) of each call of `approval_carries`, self-tests apart, whose
    reader is not one of READERS."""
    tree = ast.parse(source, path)
    tests = {id(n) for fn in ast.walk(tree) if isinstance(fn, ast.FunctionDef)
             and ("self_test" in fn.name or fn.name == "_carry_arms") for n in ast.walk(fn)}

    def name(n):
        n = n.func if isinstance(n, ast.Call) else n
        return getattr(n, "attr", getattr(n, "id", None))
    return [(path, c.lineno) for c in ast.walk(tree)
            if isinstance(c, ast.Call) and name(c) == "approval_carries" and id(c) not in tests
            and name(next((k.value for k in c.keywords if k.arg == "git"), c.args[3] if len(c.args) > 3 else None))
            not in READERS]


def _reader_barrier(root: str) -> list[tuple[str, object, object]]:
    planted = ("g.approval_carries(a, h, m, lambda *x: self.run(x))\napproval_carries(a, h, m, _git)\n"
               "approval_carries(a, h, m, git=run)\napproval_carries(a, h, m)\n")
    null = ("g.approval_carries(a, h, m, g.git_reader(root))\napproval_carries(a, h, m, git=self.git_read)\n"
            "def _self_test():\n    approval_carries(a, h, m, stub)\n")
    names = subprocess.run(["git", "-C", root, "grep", "-l", "approval_carries(", "--", "tools/*.py"],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    found = []
    for p in names:
        with open(os.path.join(root, p), encoding="utf-8") as f, warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            found += _own_runners(p, f.read())
    return [("readers: a planted runner of a caller's own is caught", _own_runners("p.py", planted),
             [("p.py", 1), ("p.py", 2), ("p.py", 3), ("p.py", 4)]),
            ("readers: null control", _own_runners("n.py", null), []),
            ("readers: the gate, the train and the tick were read", len(names) >= 3, True),
            ("readers: no caller of approval_carries brings its own runner (use git_reader)", found, [])]


# --- the entry point, end to end ---------------------------------------------
#
# The checks above drive the pure functions. These run this file as CI runs it
# -- `python3 -I <file> --base --head --pr`, its exit status read -- over a
# throwaway repository with a fork point, a base that moved after it and a
# head, and a stub `gh` first on PATH that serves a canned reviews listing and
# logs every call. So `gate()`, `main()` and the `sys.exit` line are graded by
# the status the required context would report.

_STUB_GH = """#!/usr/bin/env python3
import json, os, sys
d = os.environ["BRG_STUB"]
with open(os.path.join(d, "calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
spec = json.load(open(os.path.join(d, "reviews.json")))
for key, route in spec.get("routes", {}).items():
    if (sys.argv[-1] == key[1:]) if key.startswith("=") else (key in sys.argv[-1]):
        sys.stderr.write(route.get("err", ""))
        sys.stdout.write(json.dumps(route.get("out")))
        sys.exit(route.get("rc", 0))
sys.stdout.write(json.dumps(spec["pages"]))
sys.exit(spec["rc"])
"""


def _end_to_end() -> list[tuple[str, object, object]]:
    out: list[tuple[str, object, object]] = []
    me = os.path.abspath(__file__)
    root = tempfile.mkdtemp(prefix="brg-e2e-")
    try:
        repo, stub = os.path.join(root, "repo"), os.path.join(root, "stub")
        os.makedirs(repo)
        os.makedirs(stub)
        with open(os.path.join(stub, "gh"), "w") as f:
            f.write(_STUB_GH)
        os.chmod(os.path.join(stub, "gh"), 0o700)
        from throwaway_git import throwaway_git_env, throwaway_git_init  # tests/, on sys.path above
        env = throwaway_git_env({k: v for k, v in os.environ.items()
                                 if not k.startswith(("GIT_", "GH_", "GITHUB_"))})
        env.update(PATH=stub + os.pathsep + os.environ.get("PATH", ""), BRG_STUB=stub)

        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=repo, env=env, capture_output=True,
                                  text=True, check=True).stdout.strip()

        def write(files: dict) -> None:
            for rel, doc in files.items():
                full = os.path.join(repo, rel)
                if doc is None:
                    if os.path.exists(full):
                        os.remove(full)
                    continue
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w") as f:
                    f.write(doc if isinstance(doc, str) else _j(doc))

        def commit(files: dict, msg: str) -> str:
            write(files)
            git("add", "-A")
            git("commit", "-q", "--allow-empty", "-m", msg)
            return git("rev-parse", "HEAD")

        S, P = "tests/structure_budgets.json", ".claude/workflows/policy_budgets.json"
        s0 = {"coordinator_loc": 9062, "cut_views": 110, "recorded_at": "a"}
        p0 = {"always_loaded_tokens": 3349, "files": {"A.md": 10, "gone.md": 5}}
        throwaway_git_init(repo, "-q", "-b", "main")
        # The scorer measured_score runs is the base's copy, so the fork holds a
        # stub that prints one fixed figure and logs what it was asked.
        scorer = ("import os, sys\nopen(os.path.join(os.environ['BRG_STUB'], 'score_argv'), 'w')"
                  ".write(' '.join(sys.argv[1:]))\nprint('Architecture score: dS +0.0000 NULL')\n")
        fork = commit({S: s0, P: p0, "A.md": "a\n", "gone.md": "g\n",
                       "tests/zz_budgets.json": {"x": 1}, ARCH_SCORER: scorer}, "fork")
        # main moves on after the fork and TIGHTENS a cap: the head, which never
        # touched it, is above the base tip but not above the fork point.
        base = commit({S: {**s0, "coordinator_loc": 9000}}, "main tightens")

        def branch(name: str, files: dict) -> str:
            git("checkout", "-q", "-B", name, fork)
            head = commit(files, name)
            git("checkout", "-q", "main")
            return head

        routine = branch("routine", {S: {**s0, "cut_views": 100, "recorded_at": "b"},
                                     P: {**p0, "files": {"A.md": 10}}, "gone.md": None})
        raise_ = branch("raise", {S: {**s0, "cut_views": 111}})
        # A head that edits the scorer to print the figure its body claims.
        rigged = branch("rigged", {S: {**s0, "cut_views": 111},
                                   ARCH_SCORER: scorer.replace("+0.0000 NULL", "+0.0012 IMPROVES")})
        nan = branch("nan", {S: '{"coordinator_loc": 9062, "cut_views": NaN, "recorded_at": "a"}'})
        added = branch("added", {"tests/new_budgets.json": {"y": 1}})
        deleted = branch("deleted", {"tests/zz_budgets.json": None})
        kept = branch("kept-file", {P: {**p0, "files": {"A.md": 10}}})
        import layout  # RO-1's own reading of the move map, not the lookup under test
        NP = layout.target(P, layout.load(layout.ROOT)["retired"])
        moved = branch("moved", {P: None, NP: p0})
        moved_up = branch("moved-up", {P: None, NP: {**p0, "always_loaded_tokens": 3350}})
        own = {"login": OWNER_LOGIN, "id": OWNER_ID, "type": OWNER_TYPE}

        def run(head: str, pages=None, rc=0, argv=None, repo_env=None, routes=None):
            with open(os.path.join(stub, "reviews.json"), "w") as f:
                json.dump({"pages": pages if pages is not None else [[]], "rc": rc,
                           "routes": routes or {}}, f)
            open(os.path.join(stub, "calls"), "w").close()
            e = dict(env)
            if repo_env:
                e["GITHUB_REPOSITORY"] = repo_env
            r = subprocess.run([sys.executable, "-I", me, *(argv or ["--base", base, "--head", head, "--pr", "7"])],
                               cwd=repo, env=e, capture_output=True, text=True)
            calls = [json.loads(x) for x in open(os.path.join(stub, "calls")).read().splitlines()]
            return r.returncode, r.stdout + r.stderr, calls

        def approved(sha: str) -> dict:
            return {"user": own, "state": "APPROVED", "commit_id": sha}

        # A merge of a main that moved elsewhere, over the approved raise.
        other_main = branch("other-main", {"A.md": "a2\n"})
        git("checkout", "-q", "-B", "carried", raise_)
        git("merge", "-q", "--no-ff", "-m", "Merge main", other_main)
        carried = git("rev-parse", "HEAD").strip()
        edited = commit({"A.md": "a3\n"}, "edited")
        git("checkout", "-q", "main")
        for name, sha, want in (("whose own diff is unchanged passes", carried, 0),
                                ("with one more edit is refused", edited, 1)):
            rc_, text, _ = run(sha, [[approved(raise_)]], argv=["--base", other_main, "--head", sha, "--pr", "7"])
            out.append((f"e2e: a raise approved at an earlier head {name}",
                        (rc_, "carried: " in text), (want, want == 0)))
        rc_, text, calls = run(routine)
        out.append(("e2e: a routine edit exits 0 (null control)", rc_, 0))
        out.append(("e2e: ... reads no reviews", calls, []))
        out.append(("e2e: ... compares at the fork point, not the moved base",
                    "budget_raises=0" in text and f"merge base {fork[:12]}" in text, True))
        out.append(("e2e: ... and reports every budget file it read",
                    "3 budget file(s)" in text, True))
        rc_, text, calls = run(moved)
        out.append(("e2e: a budget file moved to its new path, unchanged, is no raise (R9-RO-2)",
                    (rc_, "budget_raises=0" in text, "3 budget file(s)" in text), (0, True, True)))
        rc_, text, _ = run(moved_up)
        out.append(("e2e: ... and one raised as it moved is a raise, named at its old path",
                    (rc_, f"RAISE {P}: always_loaded_tokens: 3349 -> 3350" in text), (1, True)))
        rc_, text, calls = run(raise_)
        out.append(("e2e: an unapproved raise exits 1", rc_, 1))
        out.append(("e2e: ... names the raise", "cut_views: 110 -> 111" in text, True))
        out.append(("e2e: ... after asking for this PR's reviews, every page",
                    calls, [["api", "--paginate", "--slurp",
                             "repos/tvofi/heatpump_optimizer/pulls/7/reviews?per_page=100"]]))
        rc_, text, calls = run(raise_, pages=[[approved(fork)], [approved(raise_)]])
        out.append(("e2e: a raise approved on the head, on the second page, exits 0", rc_, 0))
        rc_, _, _ = run(raise_, pages=[[approved(raise_)], [approved(fork)]])
        out.append(("e2e: a raise whose latest approval is stale exits 1", rc_, 1))
        # The mandate, read live: the cited comment by id, then every record
        # issue's comments since it was written, where a revocation would be.
        cid = 4100000001
        mand = {"id": cid, "user": own, "created_at": "2026-10-02T05:30:00Z",
                "updated_at": "2026-10-02T05:30:00Z",
                "issue_url": f"https://api.github.com/repos/{DEFAULT_REPO}/issues/201",
                "body": (f"MANDATE: agents may approve as {OWNER_LOGIN}, scope budget-raise, "
                         "from 2026-10-02T06:00Z until 2026-10-03T06:00Z")}
        agent_rv = {**approved(raise_), "id": 9, "submitted_at": "2026-10-02T07:00:00Z",
                    "body": f"Agent review under mandate {cid}.\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"}
        thread_key = "/comments?per_page=100&since="   # every record issue's thread
        pr_key = f"=repos/{DEFAULT_REPO}/pulls/7"
        just = {"body": (f"## Summary\n\nx\n\n{JUSTIFICATION_HEADING}\n\nPayments tried: none improved it.\n"
                         "Architecture score: dS +0.0000 NULL\n")}
        rc_, text, calls = run(raise_, pages=[[agent_rv]],
                               routes={f"issues/comments/{cid}": {"out": mand},
                                       thread_key: {"out": [[]]}, pr_key: {"out": just}})
        out.append(("e2e: a raise approved at the head under a mandate in force exits 0",
                    (rc_, f"under mandate {cid}" in text), (0, True)))
        out.append(("e2e: ... after reading the comment, every record issue since it was written, then the body",
                    [c[-1] for c in calls][1:],
                    [f"repos/tvofi/heatpump_optimizer/issues/comments/{cid}",
                     *(f"repos/tvofi/heatpump_optimizer/issues/{n}/comments?per_page=100&since=2026-10-02T05:30:00Z"
                       for n in RECORD_ISSUES),
                     pr_key[1:]]))
        out.append(("e2e: ... after running the base's scorer three-dot, fork to head",
                    (open(argv_f).read() if os.path.exists(argv_f := os.path.join(stub, "score_argv")) else None),
                    f"--diff {fork} {raise_}"))
        out.append(("e2e: ... and leaving no scratch worktree behind",
                    len(git("worktree", "list", "--porcelain").split("worktree ")) - 1, 1))
        planted = {"body": just["body"].replace("+0.0000 NULL", "+0.0012 IMPROVES")}
        for label, head_ in (("a planted false IMPROVES", raise_), ("... and on a head whose own scorer prints it", rigged)):
            agent_h = {**agent_rv, "commit_id": head_}
            rc_, text, _ = run(head_, pages=[[agent_h]],
                               routes={f"issues/comments/{cid}": {"out": mand},
                                       thread_key: {"out": [[]]}, pr_key: {"out": planted}})
            out.append((f"e2e: {label} under a mandate exits 1, naming the measured figure",
                        (rc_, "measures dS +0.0000 NULL" in text), (1, True)))
        rc_, text, _ = run(raise_, pages=[[agent_rv]],
                           routes={f"issues/comments/{cid}": {"out": mand}, thread_key: {"out": [[]]},
                                   pr_key: {"out": {"body": "## Summary\n\nx\n"}}})
        out.append(("e2e: ... and exits 1 when the body has no raise justification",
                    (rc_, JUSTIFICATION_HEADING in text), (1, True)))
        rc_, text, _ = run(raise_, pages=[[agent_rv]],
                           routes={f"issues/comments/{cid}": {"out": mand}, thread_key: {"out": [[]]},
                                   pr_key: {"rc": 1, "err": "HTTP 502"}})
        out.append(("e2e: ... and exits 1 when the body read fails", (rc_, "could not be read" in text), (1, True)))
        revoked = {**mand, "id": cid + 1, "created_at": "2026-10-02T08:00:00Z",
                   "body": f"MANDATE REVOKED {cid}"}
        rc_, text, _ = run(raise_, pages=[[agent_rv]],
                           routes={f"issues/comments/{cid}": {"out": mand},
                                   thread_key: {"out": [[revoked]]}})
        out.append(("e2e: ... and exits 1 once tvofi revokes it", (rc_, "revoked" in text), (1, True)))
        rc_, text, _ = run(raise_, pages=[[agent_rv]],
                           routes={f"issues/comments/{cid}": {"rc": 1, "err": "gh: Not Found (HTTP 404)"}})
        out.append(("e2e: a cited mandate that does not exist exits 1",
                    (rc_, "not a comment that exists" in text), (1, True)))
        rc_, text, _ = run(raise_, pages=[[agent_rv]],
                           routes={f"issues/comments/{cid}": {"rc": 1, "err": "HTTP 502"}})
        out.append(("e2e: a mandate read that fails otherwise exits 1",
                    (rc_, "could not be read" in text), (1, True)))
        rc_, _, _ = run(raise_, pages=[[approved(raise_)]], rc=1)
        out.append(("e2e: a reviews read that exits non-zero exits 1, whatever it printed", rc_, 1))
        rc_, text, _ = run(nan, pages=[[]])
        out.append(("e2e: a cap edited to NaN exits 1", rc_, 1))
        rc_, text, _ = run(added)
        out.append(("e2e: an added budget file with no schema exits 1",
                    (rc_, "tests/new_budgets.json: y: None -> 1" in text), (1, True)))
        rc_, text, _ = run(deleted)
        out.append(("e2e: a deleted budget file exits 1",
                    (rc_, "tests/zz_budgets.json: x: 1 -> None" in text), (1, True)))
        rc_, text, _ = run(kept)
        out.append(("e2e: a per-file cap dropped while the file stays exits 1",
                    (rc_, "files.gone.md" in text), (1, True)))
        rc_, _, calls = run(raise_, argv=["--base", base, "--head", raise_, "--pr", "9", "--repo", "o/r"])
        out.append(("e2e: --repo is the repository asked",
                    [c[-1] for c in calls], ["repos/o/r/pulls/9/reviews?per_page=100"]))
        rc_, _, calls = run(raise_, repo_env="e/f")
        out.append(("e2e: without --repo, GITHUB_REPOSITORY is",
                    [c[-1] for c in calls], ["repos/e/f/pulls/7/reviews?per_page=100"]))
        for label, argv in (("no --pr", ["--base", base, "--head", raise_]),
                            ("an unknown flag", ["--base", base, "--head", raise_, "--pr", "7", "--x", "1"]),
                            ("a trailing flag with no value", ["--base", base, "--head", raise_, "--pr", "7", "--repo"])):
            rc_, _, calls = run(raise_, argv=argv)
            out.append((f"e2e: {label} exits 2 and asks nothing", (rc_, calls), (2, [])))
        rc_, _, _ = run(raise_, argv=["--base", "no-such-ref", "--head", raise_, "--pr", "7"])
        out.append(("e2e: an unresolvable base fails closed", rc_ != 0, True))
        # --check-body with the diff named (C2): the raise is read by
        # raises_between, as the gate and the train read it, and no review is asked.
        bodyf = os.path.join(root, "body.md")

        def check_body_run(head: str, text: str, base_: str = base):
            with open(bodyf, "w") as f:
                f.write(text)
            return run(head, argv=["--check-body", bodyf, "--base", base_, "--head", head])
        bare = "## Summary\n\nx\n"
        planted_body = just["body"].replace("+0.0000 NULL", "+0.0012 IMPROVES")
        rc_, text, calls = check_body_run(raise_, bare)
        out.append(("e2e: --check-body: a raise whose body has no section exits 1, names the raise, asks nothing",
                    (rc_, "cut_views: 110 -> 111" in text, JUSTIFICATION_HEADING in text, calls), (1, True, True, [])))
        rc_, text, _ = check_body_run(routine, bare)
        out.append(("e2e: --check-body: ... a routine edit with no section exits 0 (null control)", rc_, 0))
        rc_, _, _ = check_body_run(raise_, just["body"])
        out.append(("e2e: --check-body: ... a raise with a well-formed section exits 0", rc_, 0))
        # The value, not only the shape (#3045 round 1): the stub scorer measures
        # dS +0.0000 NULL, so a body quoting +0.0012 IMPROVES is refused on a raise
        # and a body quoting the measured figure is not (just["body"], above).
        rc_, text, _ = check_body_run(raise_, planted_body)
        out.append(("e2e: --check-body: a raise whose body quotes a dS the scorer did not measure exits 1 and says so",
                    (rc_, "measures dS +0.0000 NULL" in text), (1, True)))
        rc_, _, _ = check_body_run(routine, planted_body)
        out.append(("e2e: --check-body: ... the same body on a diff that raises nothing is shape-checked alone (null control)", rc_, 0))
        rc_, text, _ = check_body_run(routine, just["body"].replace(" NULL", ""))
        out.append(("e2e: --check-body: a malformed section is refused on a diff that raises nothing",
                    (rc_, "Architecture score" in text), (1, True)))
        rc_, text, _ = check_body_run(raise_, bare, base_="no-such-ref")
        out.append(("e2e: --check-body: a diff that cannot be read exits 2", (rc_, "could not be read" in text), (2, True)))
        rc_, _, _ = run(raise_, argv=["--check-body", bodyf, "--base", base])
        out.append(("e2e: --check-body: --base without --head exits 2", rc_, 2))
        # A file the tree lists and git cannot read, as where a fetch of it failed.
        blob = git("rev-parse", f"{raise_}:tests/structure_budgets.json").strip()
        os.remove(os.path.join(repo, ".git", "objects", blob[:2], blob[2:]))
        rc_, text, _ = check_body_run(raise_, bare)
        out.append(("e2e: --check-body: a raised file git cannot read exits 2, and is no file the head lacks",
                    (rc_, "could not be read" in text), (2, True)))
    except (OSError, subprocess.CalledProcessError) as e:
        out.append((f"e2e: the throwaway repository could be built ({e})", False, True))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return out


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    if argv[:1] == ["--check-body"]:
        # justification() on a body file, for policy_lint.mjs --pr-body: the
        # lint asks this function rather than mirroring its regexes.
        # With --base and --head the diff is read too, so a raise whose body
        # has no section is refused here and not first at the train (C2).
        rest = dict(zip(argv[2::2], argv[3::2]))
        if len(argv) < 2 or len(argv) % 2 or set(rest) - {"--base", "--head"} or len(rest) == 1:
            print("usage: budget_raise_gate.py --check-body FILE [--base SHA --head SHA]", file=sys.stderr)
            return 2
        try:
            with open(argv[1], encoding="utf-8") as fh:
                body = fh.read()
        except OSError as e:
            print(f"{argv[1]}: unreadable ({e.strerror})")
            return 1
        raises = None
        if rest:
            try:
                mb = _git("merge-base", rest["--base"], rest["--head"]).strip()
                raises = raises_between(mb, rest["--head"], lambda sha: _git("ls-tree", "-r", "--name-only", sha).splitlines(),
                                        _show)[1]
            except subprocess.CalledProcessError as e:
                print(f"the diff {rest['--base'][:12]}...{rest['--head'][:12]} could not be read "
                      f"({(e.stderr or '').strip()[:120] or f'git exited {e.returncode}'})")
                return 2
        try:
            ok, why = check_body(body, raises, (lambda: measured_score(rest["--base"], rest["--head"])) if rest else None)
        except (RuntimeError, subprocess.CalledProcessError, OSError) as e:
            print(f"the architecture score could not be measured ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__}), "
                  "and an unread figure supports no claim")
            return 2
        print(why)
        return 0 if ok else 1
    args = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or not {"--base", "--head", "--pr"} <= set(args) or set(args) - {"--base", "--head", "--pr", "--repo"}:
        print(__doc__.strip().splitlines()[-2].strip(), file=sys.stderr)
        return 2
    return gate(args["--base"], args["--head"], args["--pr"],
                args.get("--repo") or os.environ.get("GITHUB_REPOSITORY") or DEFAULT_REPO)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
