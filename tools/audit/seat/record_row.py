#!/usr/bin/env python3
"""The record-autofix generator: rows for merges no branch rowed (R9-FR-10).

    python3 tools/audit/seat/record_row.py --enumerate --repo O/R --since v6.7.6
    python3 tools/audit/seat/record_row.py --plan --merges-file F \
        [--roster-ref GITREF [--roster-path PATH] | --roster-file PATH]
    python3 tools/audit/seat/record_row.py --apply --plan-file F [--root DIR]
    python3 tools/audit/seat/record_row.py --row-numbers --plan-file F
    python3 tools/audit/seat/record_row.py --batch-due --plan-file F --event E
    python3 tools/audit/seat/record_row.py --pitch-check --merges-file F --event E
    python3 tools/audit/seat/record_row.py --write-self-row --pr N [--root DIR]
    python3 tools/audit/seat/record_row.py --self-test

The `record-autofix` job (.github/workflows/nightly.yml) drives the three modes
in order: `--enumerate` reads the window's merges off the REST API (the
commit-to-pull-request map `policy_lint --record` reads, then `/pulls/{n}` for
title, state and head branch). `--plan` computes the rows the checked-out
tree still lacks. `--apply` writes them behind a guarded write set. Stateless
like the other seat tools: every input is a flag, the roster through
`--roster-ref` or `--roster-file`, nothing about a session
hardcoded. A ref's roster is
read with `git show`. It is `roster_lib.roster_path`'s pick, the newest
`dev/programme/rosters/wave-r<N>-groups.json` there unless `--roster-path` names one.

A row records the MERGE, not merely the pull request, so a row the tree already
carries is not automatically done. `--plan` drops a merge whose row exists AND
already tells it (`row_matches_merge`). It plans a rewrite for one that reads
`**open**` for a merged request, or `**merged**` at a sha the API does not
report. `has_row` stays the "is there any row at all" question, because the
beat's own `self_row` and every pre-merge row are answered by it.

THE REVIEW IS A PREDICATE (tvofi, 2026-10-07): `--automerge-check` is the
guard under which the job approves the record pull request as the approver
App. It merges it at the judged head once its required checks pass, with no
review seat; `automerge_refusals` states what it requires. A STATUS REWRITE
IS A MODIFIED FILE, so a beat that carries one was refused
here. Measured: the same generated line answers `[]` as `status:
added` and `['not a new file adding exactly one line (status modified,
-1)']` as `status: modified`. That staled every review, because the hold
in `tests.yml` engages only on a guard pass. The beat rebuilt its branch on
every main push instead. The guard now reads a rewrite in exactly the shape
`_rewrite_granted` writes: the deleted line is the generator's own
`**open**` row, the added line is byte-equal to the API's facts, one line each
way, nothing else. It refuses every other modified file as before. WHAT STAYS
MANUAL, by design (issue #1952,
owner-approved 2026-10-04): the review of a record pull request the guard
refuses, and the `dev/programme/HANDOVER.md` `updated-for:` line -- tied to
merges that change owed work, not every beat, which a job would over-write.
This module's write set cannot express the second: `write_rows` refuses every
path that is not `dev/programme/delivery/<N>.md`. So a row can never be
appended to the plan's Delivery-status table (a row at the table's end
conflicts every open branch, and past the freeze `policy_lint` refuses it)
nor to the handover.

The generated body closes nothing. GitHub closes issues from a pull request's
body prose, so the generated prose carries no closing keyword before an issue
number anywhere; the record pull request disposes itself as record-class.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import http.client
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_lib  # noqa: E402  the branch-to-group lookup (#1948's product)
import gh_read  # noqa: E402  the bounded retry of GitHub reads (R10-FLY-GH-READ-RETRY)

_TESTS = Path(__file__).resolve().parents[3] / "tests"
if str(_TESTS) not in sys.path:
    sys.path.insert(0, str(_TESTS))
import delivery_status  # noqa: E402  anchored, mentions, merge_parents

SELF = "tools/audit/seat/record_row.py"
DEFAULT_REPO = "tvofi/heatpump_optimizer"

#: The body checker this generator's output is graded by: `pr-contract` and
#: `prepr.sh` run `tools/policy/policy_lint.mjs` from a current tree, and a CI
#: job may restore the base's copy where the fallback below finds it. The
#: self-test resolves it the same way, so it drives the check rather than a
#: copy of its rule.
ROOT = Path(__file__).resolve().parents[3]
_LINT_JS = ROOT / "tools/policy/policy_lint.mjs"
if not _LINT_JS.is_file():
    _LINT_JS = ROOT / ".claude/workflows/policy_lint.mjs"  # or tools/policy/policy_lint.mjs

#: Where a row lives, and the WHOLE write surface. The digits are load-bearing:
#: `dev/programme/delivery/<N>.md` rows <N> through a line anchoring <N> itself, as
#: `tests/delivery_status.py`'s `ROW_ANCHOR` and `policy_lint.mjs`'s
#: `rowAnchor` read it, so a misnamed file rows nobody.
ROW_PATH = re.compile(r"^dev/programme/delivery/(\d+)\.md$")
#: The pre-merge row's title. It names no other pull request. `mentions`
#: reads the whole anchored line, so a second number on it would row a merge
#: this file does not anchor, while `has_row` would still plan that merge.
OPEN_ROW_TITLE = "record: delivery rows (autofix)"

#: The plan of record and the living handover are dispositions a seat writes,
#: never this generator: a row appended to the plan's table sits at the
#: table's end, conflicts every open branch, and past the freeze policy_lint
#: refuses it (delivery-status-tracking.md). They are named here so the guard's
#: refusal can name what it refused.
PLAN_FILE = "dev/programme/plan-2026-09-open-issues.md"
HANDOVER_FILE = "dev/programme/HANDOVER.md"

#: The reds a record pull request answers, by full check-run name
#: `<caller job> / <job>` (ci.yml calls tests.yml and governance.yml from jobs
#: `tests` and `governance`; no called job sets `name:`), which is what
#: `review_packet.py` gate_digest passes `policy_lint.mjs --pr-body` as `--red`.
#: The short form is what a scheduled run of the called workflow alone reports.
#: The body text and the self-test both read this one definition.
RED_CHECKS = {
    "record": "governance / record",
    "nightly-status": "tests / nightly-status",
    "delivery-status": "governance / delivery-status",
}

#: GitHub's own closing-keyword families. The generated prose must carry none
#: of them before an issue number, because GitHub closes an issue from a pull
#: request's body prose -- a generated `Closes #N` would close an issue the
#: beat never meant to touch.
CLOSING_KEYWORD = re.compile(
    r"(?i)\b(closes?|closed|fixes?|fixed|resolves?|resolved)\s+#\d+")


class Refuse(Exception):
    """A guard refusal with its reason; the caller prints it, fail-closed."""


# ----------------------------------------------------------------- row facts

def row_line(number: int, title: str, merge_sha: str,
             group: str | None) -> str:
    """The one-line row, in `dev/programme/delivery/<N>.md`'s established shape.

    `- [#N](url) — **merged `sha7`**, <title> (<GROUP>).` The title is a
    GitHub API fact and may carry pipes or newlines. A `|` would read as
    a table cell wherever the line is quoted, and a newline would break
    the one-line rule. So both are flattened: pipes to `/`, which
    `roster_lib.one_line_brief` does for the same reason.
    """
    safe = " ".join(str(title).split()).replace("|", "/")
    tail = f" ({group})" if group else ""
    return (f"- [#{number}](https://github.com/{DEFAULT_REPO}/pull/{number})"
            f" — **merged `{str(merge_sha)[:7]}`**, {safe}{tail}.")


def row_path(number: int) -> str:
    return f"dev/programme/delivery/{number}.md"


def open_row_line(number: int, title: str) -> str:
    """The row written before the pull request merges.

    ``row_line`` embeds the merge SHA. That SHA does not exist until the
    merge, so this line does not carry one. It anchors ``number`` and says
    the pull request is open. A title that names another pull request is
    refused: ``mentions`` would read it as that pull request's row.
    """
    safe = " ".join(str(title).split()).replace("|", "/")
    if re.search(r"#\d+", safe):
        raise Refuse(
            "a pre-merge row title names a pull request; mentions() would "
            "read that as a row and has_row would not")
    return (f"- [#{int(number)}](https://github.com/{DEFAULT_REPO}/pull/"
            f"{int(number)}) — **open**, {safe}")


def self_row(number: int) -> dict:
    """The record pull request's own row. No merge SHA."""
    line = open_row_line(number, OPEN_ROW_TITLE)
    return {"number": int(number), "path": row_path(int(number)),
            "line": line, "title": OPEN_ROW_TITLE, "merge_sha": "",
            "group": None}


def rowed_line(number: int, text: str) -> bool:
    """Whether `text` anchors <N>. ``delivery_status.anchored``, not a copy."""
    return delivery_status.anchored(number, text)


def has_row(number: int, root: Path) -> bool:
    """Whether <N> carries a row in `root`: its own anchored row file, or a
    mention in the plan of record or the handover. The file half is
    ``anchored``; the prose half is ``mentions``. A number in some other
    row file's title is neither."""
    path = root / row_path(number)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if rowed_line(number, line):
                return True
    texts = []
    for name in (PLAN_FILE, HANDOVER_FILE):
        p = root / name
        if p.exists():
            texts.append(p.read_text(encoding="utf-8"))
    return bool(texts) and delivery_status.mentions(number, texts)


#: The status a row records, read back from the one line a row writer emits.
#: This is not a second row grammar: `rowed_line` still decides WHOSE row a
#: line is, and what is matched here is only the status run -- `**open**` or
#: `**merged `sha`**` -- between the em-dash and the title. Anything else
#: reads None, deliberately: a seat's multi-line disposition, and the pre-
#: 2026-10 hand style that carries extra facts INSIDE the bold. An example is `**merged
#: `e602e65`, 2026-09-16 13:09Z, by `tvofi`; roster owed**`. These are
#: records a seat wrote and a generator does not overwrite.
_ROW_STATUS = re.compile(
    r"^- \[#\d+\]\([^()\s]*/pull/\d+\) — \*\*(open|merged `([0-9a-f]+)`)\*\*"
    r"(?:,.*)?$")


def line_status(line: str) -> tuple[str, str] | None:
    """`("open", "")`, `("merged", <recorded sha>)`, or None for a line no row
    writer emits. Ownership is `rowed_line`'s question, not this one."""
    m = _ROW_STATUS.match(line)
    if not m:
        return None
    return ("open", "") if m.group(1) == "open" else ("merged", m.group(2))


def recorded_row_status(number: int, root: Path) -> tuple[str, str] | None:
    """What `dev/programme/delivery/<N>.md` says about its merge, or None when
    the file is outside the rewrite grant: absent, more than one line, not
    anchored on <N>, or carrying a status no row writer emits."""
    path = root / row_path(number)
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != 1 or not rowed_line(number, lines[0]):
        return None
    return line_status(lines[0])


def row_matches_merge(number: int, merge_sha: str, root: Path) -> bool:
    """Whether the row that exists already tells THIS merge the truth.

    Beside `has_row`, never inside it. `has_row` is the question the
    beat's own `self_row` and every pre-merge row need: is there a row at all? And a
    row can exist while saying the wrong thing about a merge that has since
    landed. False is what plans a rewrite, and it is only ever returned for a
    row this generator wrote: `**open**` for a pull request that has merged, or
    `**merged**` at a sha the API does not report. True when there is no merge
    sha to record, when the file is outside the grant, and when the row already
    carries this merge's own sha -- which is what makes the rewrite idempotent.
    """
    if not merge_sha:
        return True
    rec = recorded_row_status(number, root)
    if rec is None:
        return True
    status, sha = rec
    return status == "merged" and merge_sha.startswith(sha)


def plan_merges(merges: list[dict], root: Path,
                roster: dict | None = None,
                self_disposing=None) -> list[dict]:
    """The rows `merges` still owe in `root`, oldest number first.

    Each merge carries the API facts `--enumerate` printed: `number`, `title`,
    `state`, `head_ref`, `merge_sha`. A merge whose row exists AND already
    records it is dropped. That happens because it landed on main between enumeration
    and this call, or because a seat wrote it, or because a previous beat rewrote
    it. So a plan is recomputed against the tree it is applied to, and a
    main that moved re-derives rather than conflicts. A merge whose
    row exists but reads `**open**`, or `**merged**` at a sha the API does not
    report, is PLANNED. A row is a record of the MERGE, not merely of the pull
    request, and `has_row` alone cannot see the difference (R9-ROW-STALE). A
    branch no roster group claims rows in the neutral phrasing (no group
    suffix); a seat edits it at approval.

    A merge `self_disposing(merge_sha)` answers true for is record-class and
    owes no row (`delivery_status.self_disposing`). Without it every
    record merge planned the rewrite of its own `**open**` self-row, so each
    record pull request's merge owed the next one. Measured: every record merge
    on main from round 10 rowed the previous record merge (R10-FLOW-RECORD-
    PITCH). The CLI passes it; the default plans as before.
    """
    rows = []
    for m in sorted(merges, key=lambda x: int(x["number"])):
        n = int(m["number"])
        merge_sha = m.get("merge_sha") or ""
        if self_disposing and merge_sha and self_disposing(merge_sha):
            continue
        # A pull request the API still reports OPEN attests no merge, whatever
        # sha its entry carries: `merge_commit_sha` is filled for an open
        # request too, as the test-merge commit. That is the difference between
        # a stale row and a row that is simply early.
        if has_row(n, root) and (str(m.get("state") or "") == "open"
                                 or row_matches_merge(n, merge_sha, root)):
            continue
        group = roster_lib.group_for_branch(roster, m.get("head_ref") or "") \
            if roster else None
        rows.append({
            "number": n,
            "path": row_path(n),
            "line": row_line(n, m.get("title") or "", merge_sha, group),
            "title": m.get("title") or "",
            "merge_sha": merge_sha,
            "group": group,
        })
    return rows


# --------------------------------------------------- the batch and the pitch
# THE BATCH (tvofi, 2026-10-24 and 2026-10-25): a push to main opens or
# updates the record pull request only for a batch. Each record
# merge is a push to main that moves every open head and can force a train
# re-prove. The floor is bounded by `delivery_status.STALE_AFTER_COMMITS`,
# not chosen: at a floor of F rowless merges the oldest has F - 1 commits
# after it when the pull request opens. It waits a further few for its
# checks and its merge (dev/audit/harnesses/record_batch_measure.py: commits
# landed on main between a record head's base and its merge, p90 3 over
# round 10). BATCH_MARGIN_COMMITS covers that wait, so the oldest row lands
# before the ledger reads it OVERDUE; a floor above BATCH_AGE_COMMITS would
# spend the margin. The age arm opens a short batch whose oldest merge has
# reached the same bound (direct pushes and record merges age a row without
# adding one). `schedule` and `workflow_dispatch` flush at any count, so the
# nightly drains every window and a dispatch drains one on demand (a stamp's:
# `stamp.py`'s rule "flush" dispatches one, because its rule 5 refuses a
# rowless merge).
BATCH_MARGIN_COMMITS = 4
BATCH_AGE_COMMITS = delivery_status.STALE_AFTER_COMMITS - BATCH_MARGIN_COMMITS
BATCH_FLOOR_ROWS = BATCH_AGE_COMMITS
#: GitHub refuses a pull-request title longer than this; `pr_title` names
#: every row, so the ceiling is the most rows a five-digit-numbered title
#: carries (34 + 8 * rows characters). Rows past it wait for the next batch.
PR_TITLE_MAX = 256
BATCH_CEILING_ROWS = 27
#: THE PITCH (Lean study K6). A record pull request does not merge from a
#: push beat while the last record merge on main is younger than one pitch,
#: unless its oldest owed merge is two pitches old or BATCH_AGE_COMMITS
#: commits old. That is bounded staleness, so one row per merge
#: stays the truth condition while the train's `--bot-prs` sweep lands it
#: inside the pitch.
PITCH_S = 3600
#: `--batch-due` and `--pitch-check` exit with this to say "wait"; 3 is the
#: guard's pending.
WAIT_RC = 4


def batch_due(rows: int, oldest_after: int | None, event: str) -> str | None:
    """Why a beat with `rows` owed opens or updates the record pull request
    now, or None while the batch waits. `oldest_after` is the first-parent
    commits on main after the oldest owed merge; unreadable (None) proceeds,
    the pre-batch behaviour, so a gate that cannot look never strands a row."""
    if rows <= 0:
        return None
    if event != "push":
        return f"{event} flushes at any count ({rows} row(s))"
    if rows >= BATCH_FLOOR_ROWS:
        return f"{rows} row(s), at or above the floor of {BATCH_FLOOR_ROWS}"
    if oldest_after is None:
        return "the oldest owed merge's age is unreadable; proceeding"
    if oldest_after >= BATCH_AGE_COMMITS:
        return (f"the oldest owed merge is {oldest_after} commit(s) old, at or "
                f"past {BATCH_AGE_COMMITS}")
    return None


def pitch_wait(last_record_age_s: int | None, oldest_age_s: int | None,
               oldest_after: int | None, event: str) -> str | None:
    """Why a beat's automerge waits a pitch, or None to proceed. Only a push
    beat pitches. An age ahead of the clock is unknowable, never young (#775),
    and an unreadable age is no pitch: the bound decides only what it can
    read, and the train hold beside it still keeps a live train clear."""
    if event != "push" or last_record_age_s is None:
        return None
    if not 0 <= last_record_age_s < PITCH_S:
        return None
    if oldest_age_s is None or not 0 <= oldest_age_s < 2 * PITCH_S:
        return None
    if oldest_after is None or oldest_after >= BATCH_AGE_COMMITS:
        return None
    return (f"the last record merge is {last_record_age_s}s old (pitch "
            f"{PITCH_S}s) and the oldest owed merge {oldest_age_s}s and "
            f"{oldest_after} commit(s) old")


def _git_out(root: Path, *args: str) -> str | None:
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def merge_age(root: Path, sha: str, now: float) -> tuple[int | None, int | None]:
    """(seconds since `sha` was committed, first-parent commits after it on
    HEAD); each None where git cannot answer."""
    ct = _git_out(root, "show", "-s", "--format=%ct", sha)
    after = _git_out(root, "rev-list", "--first-parent", "--count", f"{sha}..HEAD")
    return (int(now) - int(ct) if ct and ct.isdigit() else None,
            int(after) if after and after.isdigit() else None)


def oldest_owed(root: Path, plan: list[dict], now: float) -> tuple[int | None, int | None]:
    """`merge_age` of the plan's oldest merge -- the most commits after it --
    or (None, None) for an empty plan or one git cannot age."""
    ages = [merge_age(root, str(r.get("merge_sha") or ""), now) for r in plan]
    ages = [a for a in ages if a[1] is not None]
    return max(ages, key=lambda a: a[1]) if ages else (None, None)


# ---------------------------------------------------------------- write side

def _rewrite_granted(number: int, line: str, root: Path) -> bool:
    """Whether an EXISTING row file may be overwritten by `line`.

    The grant is the STATUS and nothing else: the file must be a single row
    this generator recognizes (`recorded_row_status`), the plan's line must
    record a merge, and the two statuses must differ. So a rewrite moves a row
    toward the merge -- `**open**` to `**merged `sha`**`, or a recorded sha the
    API does not report to the one it does. It never spends a seat's title
    on a row that already says what the plan says, never downgrades a merged
    row to an open one. A file outside the shapes -- a seat's multi-line
    disposition, a status the bold carries past the merge -- is left alone
    exactly as before: the plan was stale, the tree won.
    """
    now = recorded_row_status(number, root)
    want = line_status(line)
    return (now is not None and want is not None and want[0] == "merged"
            and now != want)


def write_rows(rows: list[dict], root: Path) -> list[str]:
    """Write row files behind the guarded write set; returns what was written.

    Every path must match `dev/programme/delivery/<N>.md`. The plan
    table, the handover, and any other path are refused, not skipped. A row file
    that already exists is rewritten only on `_rewrite_granted`'s terms: a
    status that contradicts the merge the plan attests. Anything else that
    already exists is left alone (the plan was stale, the tree won).
    Each file is exactly one line and a trailing newline: one line can
    neither split a table nor trail one.
    """
    written = []
    for r in rows:
        path = str(r.get("path") or "")
        m = ROW_PATH.match(path)
        if not m:
            raise Refuse(
                f"outside the row writer's grant: {path!r} -- the write set "
                f"is {ROW_PATH.pattern} only ({PLAN_FILE} and {HANDOVER_FILE} "
                "are a seat's dispositions, never this generator's)")
        # The FILE's number, the same key `automerge_refusals` reads the diff
        # by: a plan that names one number and paths another cannot aim a
        # rewrite at a row it does not describe.
        number = int(m.group(1))
        if not rowed_line(number, str(r.get("line") or "")):
            raise Refuse(
                f"the row written to {path} does not anchor #{number}: "
                f"{str(r.get('line'))[:60]!r}")
        target = root / path
        if target.exists() and not _rewrite_granted(number, str(r["line"]),
                                                    root):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(str(r["line"]) + "\n", encoding="utf-8")
        written.append(path)
    return written


# ------------------------------------------------------------------ the body

def sections(body: str) -> dict:
    """`## Heading` -> text, the same split `checkPrBody` applies.

    The h2 heading grammar's canonical form lives in `policy_lint.mjs`
    (`sections()` there). This reader reads ONLY the headings
    `pr_body` emits, so it parses them with plain string ops and holds no second
    copy of that grammar. The agreement lane (decision 0003 discovery) refuses
    a governance grammar written twice, and registering a copy beside the
    canonical one would be the weaker repair.
    """
    out: dict = {}
    cur = None
    for line in body.split("\n"):
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
            continue
        if cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def _no_closing_where(label: str, text: str) -> None:
    if CLOSING_KEYWORD.search(text):
        raise Refuse(
            f"generated {label} carries a closing keyword before an issue "
            "number; GitHub closes issues from a pull request's body prose, "
            "and the record pull request closes nothing")


def pr_body(head_sha: str, base_sha: str, rows: list[dict]) -> str:
    """The record pull request's body, in the shape `pr-contract` grades.

    Every required heading is content or an explicit `n/a: <reason>`; the
    figures name instruments, never numbers; the Red checks section answers
    `record` and the two reporters that grade `main`. The head SHA is
    load-bearing: `checkPrBody` refuses a body whose `## Head` does not name
    the head CI runs on, so the caller passes the SHA the row commit was
    pushed at.
    """
    nums = ", ".join(f"#{r['number']} (`{str(r['merge_sha'])[:7]}`)"
                     for r in rows) or "(none listed)"
    lines = [
        "_Requested by **tvofi**_",
        "",
        "The mechanical record beat (R9-FR-10): delivery rows for the merges "
        "that landed without one, generated from REST API facts by "
        f"`tools/audit/seat/row` automation and written behind a guarded "
        "write set. Rows for merged pull requests " + nums + ". This pull "
        "request disposes itself as record-class (only row files change); a "
        "row whose subject no roster group claimed carries the neutral "
        "phrasing. The handover's updated-for line stays manual by design.",
        "",
        "## Head",
        "",
        f"`{head_sha}` (the row commit this pull request opens at, computed "
        f"against main at `{str(base_sha)[:7]}`; a main that moved under the "
        "push is re-derived by the fetch/reset loop, never merged or forced)",
        "",
        "## Figures",
        "",
        "- delivery-status ledger at this head: "
        "`python3 tests/delivery_status.py` -- the instrument; re-derive at "
        "the head.",
        "- each row file is exactly one line anchoring its own pull request "
        "number, never a table row: read back through the same anchor "
        "`policy_lint --record` applies.",
        "",
        "## Mutation proof",
        "",
        "n/a: record-only diff -- every file in this pull request is a "
        "`dev/programme/delivery/<N>.md` row file; there is no production, test or "
        "check code here to mutate.",
        "",
        "## Null control",
        "",
        "n/a: no quantified production claim; the one figure names its "
        "instrument and re-derives at the head.",
        "",
        "## Red checks",
        "",
        _red_names_line() + " may stand red on main at the base this beat "
        "was computed against; each is answered here.",
        "",
        f"- `{RED_CHECKS['record']}` (`record`): a rowless merge is the batch interval the record "
        "protocol promises, and this pull request is that batch, which is "
        "the answer the check's own refusal text names. No cheaper detector "
        "exists than the check that already fired; its standing cost is one "
        "beat per batch.",
        f"- `{RED_CHECKS['nightly-status']}` (`nightly-status`) and "
        f"`{RED_CHECKS['delivery-status']}` (`delivery-status`) grade `main`, not this "
        "pull request. This beat's delivery rows are precisely the drain "
        "`delivery-status` batches, so the red is the batch this beat "
        "exists to close; `nightly-status` executes nothing this diff "
        "changes and is answered because the shared reporter-input rule "
        "counts a row the diff rewrites. No cheaper detector exists than "
        "the check that already fired; its standing cost is one beat per "
        "batch.",
        "",
        "## Forward-carry",
        "",
        "none",
        "",
        "## Friction",
        "",
        "none",
        "",
        "## Contribution licence",
        "",
        "- [x] Written by this repository's own record automation under the three "
        "points of the contributing guide's licence section.",
        "Third-party: none",
        "",
        "## Approval",
        "",
        "Opened by the hpo-author App. No review seat: where "
        "`record_row.py --automerge-check` passes at the head, the "
        "approver App approves and the beat merges it at that head "
        "once its required checks pass (tvofi, "
        "2026-10-07); where it refuses, the review stays manual. The "
        "HANDOVER updated-for line stays manual; this automation never "
        "writes it.",
    ]
    body = "\n".join(lines) + "\n"
    _no_closing_where("body", body)
    return body


def pr_title(rows: list[dict]) -> str:
    nums = ", ".join(f"#{r['number']}" for r in rows)
    return f"record: delivery rows for {nums} (autofix)"


def coord_comment(pr_number: int, rows: list[dict]) -> str:
    """The beat's coordination comment on the record issue
    (budget_raise_gate.RECORD_ISSUE; delivery-status-tracking item 3).

    States what landed and what stayed manual; carries no closing keyword.
    """
    nums = ", ".join(f"#{r['number']} (`{str(r['merge_sha'])[:7]}`)"
                     for r in rows) or "none"
    text = (
        f"record-autofix beat: opened #{pr_number} with delivery rows for "
        f"{nums}, generated from REST API facts "
        "(`tools/audit/seat/record_row.py`). It merges with no review seat "
        "where `--automerge-check` passes; the HANDOVER updated-for line "
        "stays manual by design. A seat's edit to a neutral row takes it "
        "off the automerge path and back to a manual review.")
    _no_closing_where("record-issue comment", text)
    return text


# ------------------------------------------------------ the automerge guard

#: Who may author a pull request the guard passes, pinned by numeric id as
#: `tools/pr/app_approve.sh` pins the approver: a `[bot]` login cannot be
#: registered by a user and the id cannot be renamed. The id was read off
#: `GET /repos/tvofi/heatpump_optimizer/pulls/2002` (`.user.id`) on 2026-10-07.
RECORD_AUTHOR = "hpo-author[bot]"
RECORD_AUTHOR_ID = 331381602
RECORD_BRANCH = "record/autofix"
#: The roster suffix `row_line` appends, from `roster_lib.GROUP_NAME`;
#: everything before it is re-derived.
GROUP_TAIL = re.compile(rf" \({roster_lib.GROUP_NAME}\)\.")


def added_lines(patch: str) -> list[str] | None:
    """The added lines of a new file's patch, or None if it removes or keeps
    any line -- an added file's patch is one hunk of `+` lines only."""
    out = []
    for ln in str(patch or "").split("\n"):
        if ln.startswith("@@") or ln == "\\ No newline at end of file" or ln == "":
            continue
        if not ln.startswith("+"):
            return None
        out.append(ln[1:])
    return out


def modified_lines(patch: str) -> tuple[str, str] | None:
    """The `(deleted, added)` line pair of a one-line rewrite's patch, or None.

    A status rewrite of a one-line row file is one hunk carrying exactly one
    `-` line and one `+` line and nothing else. Any context line, a second
    change, or an empty side returns None, the same fail-closed answer
    `added_lines` gives a patch that is not one hunk of `+` lines. The
    markers are the only thing read; the lines themselves are judged by
    `_row_refusal` and `_rewrite_refusal`, never parsed here."""
    old: list[str] = []
    new: list[str] = []
    for ln in str(patch or "").split("\n"):
        if ln.startswith("@@") or ln == "\\ No newline at end of file" or ln == "":
            continue
        if ln.startswith("-"):
            old.append(ln[1:])
        elif ln.startswith("+"):
            new.append(ln[1:])
        else:
            return None
    if len(old) != 1 or len(new) != 1:
        return None
    return old[0], new[0]


def _rewrite_refusal(number: int, old: str, new: str, own: int,
                     fact: dict | None) -> str:
    """Why replacing row line `old` with `new` is not the status rewrite
    the beat plans for `number`.

    A rewrite moves a row TOWARD the merge (`_rewrite_granted`'s write-side
    grant, read back here). The deleted line must be a row of `number` whose status run is the
    generator's own `**open**`. It is read by `line_status`, the same parser
    the write side grants with. It is deliberately not regenerated,
    because the title an open row carried is often one the API no longer
    reports. The added line is judged by `_row_refusal` exactly as an added
    row would be: byte-equal to what the API's live facts generate."""
    if number == own:
        return (f"#{number}: the record pull request's own row is never "
                "rewritten")
    if not rowed_line(number, old) or line_status(old) != ("open", ""):
        return (f"#{number}: the deleted line is not the open row this "
                "generator wrote")
    return _row_refusal(number, new, own, fact)


def _row_refusal(number: int, line: str, own: int, fact: dict | None) -> str:
    """Why `line` is not the row the generator would write for `number`."""
    if not rowed_line(number, line):
        return f"#{number}: the line does not anchor its own number"
    if number == own:
        return "" if line == open_row_line(own, OPEN_ROW_TITLE) else \
            f"#{number}: this pull request's own row is not the generated open row"
    if not fact or fact.get("merged") is not True \
            or (fact.get("base") or {}).get("ref") != "main":
        return (f"#{number}: the row cites a pull request the API does not "
                "report merged into main")
    stem = row_line(number, fact.get("title") or "",
                    fact.get("merge_commit_sha") or "", None)[:-1]
    if line.startswith(stem) and (line[len(stem):] == "."
                                  or GROUP_TAIL.fullmatch(line[len(stem):])):
        return ""
    return (f"#{number}: the row is not the API's facts (merge "
            f"`{str(fact.get('merge_commit_sha'))[:7]}`, title "
            f"{fact.get('title')!r}); expected {stem!r}")


def automerge_refusals(pr: dict, files: list[dict],
                       facts: dict[int, dict]) -> list[str]:
    """Every reason the record pull request `pr` may NOT merge unreviewed.

    Empty means it passes: the author is the hpo-author App by id, from the
    record branch of this repository into main; every file of the
    three-dot diff (`/pulls/{n}/files`) is a canonical
    `dev/programme/delivery/<N>.md` of one of two shapes. ADDED: exactly one
    added line and nothing removed, anchoring <N>
    (`delivery_status.anchored`). It is byte-equal to what `row_line` writes
    from the API's own facts for <N> (merged, its merge commit, its title). Or,
    for the pull request's own number, it is the `open_row_line` self-row.
    MODIFIED (R9-ROW-STALE): exactly one deleted and one added line, where
    the deleted line is the generator's own `**open**` row for <N> and the
    added line passes the same regenerate-and-compare -- the status rewrite
    the beat plans, and nothing more. No line is ever parsed back beyond
    that status run. Both are re-generated (or judged by the writer's own
    `line_status`, for the deleted side whose title the API may no longer
    carry) and compared. So there is no second row grammar to drift.
    """
    why = []
    user = pr.get("user") or {}
    if (user.get("login"), user.get("type"), user.get("id")) != \
            (RECORD_AUTHOR, "Bot", RECORD_AUTHOR_ID):
        why.append(f"author is {user.get('login')!r} (id {user.get('id')}), "
                   f"not {RECORD_AUTHOR} (id {RECORD_AUTHOR_ID})")
    head, base = pr.get("head") or {}, pr.get("base") or {}
    if head.get("ref") != RECORD_BRANCH or base.get("ref") != "main" or \
            (head.get("repo") or {}).get("full_name") != \
            (base.get("repo") or {}).get("full_name"):
        why.append(f"not {RECORD_BRANCH} -> main within one repository")
    if pr.get("mergeable") is False:
        why.append("conflicts with main")
    if not files:
        why.append("the diff is empty")
    own = int(pr.get("number") or 0)
    for f in files:
        path = str(f.get("filename") or "")
        m = ROW_PATH.match(path)
        # Canonical only: the path must be exactly what `row_path` writes for
        # its number. `\d` and `int` take any Unicode digit, `$` matches
        # before a trailing newline and `int` drops a leading zero. So a
        # pattern match alone passes names the generator never writes, and
        # two names that row one pull request (#2029 review, round 1).
        if not m or f.get("previous_filename") \
                or path != row_path(int(m.group(1))):
            why.append(f"{path!r}: renamed, or not a canonical "
                       "dev/programme/delivery/<N>.md")
            continue
        n = int(m.group(1))
        status = f.get("status")
        if status == "modified":
            # The rewrite arm: one deleted line, one added line, nothing
            # else. `facts` carries <N> here -- `automerge_check` reads it
            # for every row number but the pull request's own, and the own
            # number is refused inside `_rewrite_refusal` before the fact
            # would be read.
            pair = modified_lines(f.get("patch") or "")
            if pair is None:
                why.append(f"{path}: not a one-line status rewrite "
                           f"(status {status}, -{f.get('deletions')})")
                continue
            r = _rewrite_refusal(n, pair[0], pair[1], own, facts.get(n))
        else:
            lines = added_lines(f.get("patch") or "")
            if status != "added" or lines is None or len(lines) != 1:
                why.append(f"{path}: not a new file adding exactly one line "
                           f"(status {status}, -{f.get('deletions')})")
                continue
            r = _row_refusal(n, lines[0], own, facts.get(n))
        if r:
            why.append(r)
    return why


def _latest(runs: list[dict]) -> dict:
    """Each check name's newest run (highest id): a re-run supersedes."""
    out: dict = {}
    for r in runs:
        n = r.get("name")
        if n not in out or int(r.get("id") or 0) > int(out[n].get("id") or 0):
            out[n] = r
    return out


def failed_required(runs: list[dict], required: set[str]) -> list[str]:
    """The required contexts whose latest check run at a head failed.

    A red that is not required -- `delivery-status` and `nightly-status`
    grade main, not the pull request -- holds nothing up, and the ruleset
    already ignores it."""
    bad = ("failure", "cancelled", "timed_out", "action_required")
    return sorted(n for n, r in _latest(runs).items()
                  if n in required and r.get("conclusion") in bad)


def not_green(runs: list[dict], required: set[str]) -> list[str]:
    """The required contexts whose latest run at a head is not a pass yet:
    missing, still running, or concluded anything but success, skipped or
    neutral. The beat merges only when this is empty."""
    last = _latest(runs)
    ok = ("success", "skipped", "neutral")
    return sorted(n for n in required
                  if n not in last or last[n].get("conclusion") not in ok)


def automerge_check(repo: str, number: int, head: str, token: str,
                    hold: bool, moved: bool = False,
                    green: bool = False) -> list[str]:
    """`automerge_refusals` over the live API; `hold` adds the required-check
    reds, which decide whether a beat may leave an open pull request alone
    (a `gate` red while a ci.yml run is still judging is `pending:` instead).
    `green` adds every required context not yet passed at the head, and `gate`
    whether required or not unless it concluded success, each as a `pending:`
    line, which decide whether the beat may merge now.
    `moved` is for replaying a pull request older than the row directory's
    move: each filename is read through `tests/layout.json`'s move map
    (`delivery_status.locate`). So a row written at the old path is judged as
    the same row at today's; the CI step never passes it."""
    pr = _api(repo, f"/pulls/{number}", token)
    if head and pr["head"]["sha"] != head:
        return [f"head moved: asked {head}, live {pr['head']['sha']}"]
    files = []
    for page in range(1, 31):  # the endpoint's own cap is 3000 files
        chunk = _api(repo, f"/pulls/{number}/files?per_page=100&page={page}",
                     token)
        files += chunk
        if len(chunk) < 100:
            break
    if moved:
        for f in files:
            f["filename"] = delivery_status.locate(
                str(f.get("filename") or ""), is_file=lambda _p: False,
                exists=lambda q: bool(ROW_PATH.match(q)))
    facts = {}
    for f in files:
        m = ROW_PATH.match(str(f.get("filename") or ""))
        if m and int(m.group(1)) != number:
            facts[int(m.group(1))] = _api(repo, f"/pulls/{m.group(1)}", token)
    why = automerge_refusals(pr, files, facts)
    if hold or green:
        import merge_train  # noqa: PLC0415  it imports this module lazily
        rules = _api(repo, "/rules/branches/main", token)
        required = {c["context"] for r in rules
                    if r.get("type") == "required_status_checks"
                    for c in r["parameters"]["required_status_checks"]}
        runs = _api(repo, f"/commits/{pr['head']['sha']}/check-runs?per_page=100",
                    token)["check_runs"]
        red = failed_required(runs, required)
        if "gate" in red:
            # A deferred gate red is a wait, read as merge_train reads it.
            ci = _api(repo, "/actions/workflows/ci.yml/runs?head_sha="
                      f"{pr['head']['sha']}&per_page=100", token)["workflow_runs"]
            busy = (merge_train.gate_busy(ci, runs)
                    or merge_train.gate_rerunning(ci, runs))
            if busy:
                red.remove("gate")
                why.append(f"pending: gate deferred to run(s) {list(busy)}")
        why += [f"required check {n} failed" for n in red]
        if green and not why:
            why += [f"pending: {n}" for n in not_green(runs, required - {"gate"})]
            # By name, and by merge_train's reading: `required` lists no `gate` while its rule is off.
            if merge_train.run_state(merge_train.latest_runs(runs).get("gate") or {}) != "green":  # mut:rowgate
                why.append("pending: gate")
    return why


def automerge_rc(why: list[str]) -> int:
    """`--automerge-check`'s exit: 0 nothing stands in the way, 3 only
    required contexts not yet passed or a deferred gate (the beat waits, keeping its review),
    1 anything else. A refusal beside a pending context is still a refusal,
    which nightly.yml's record beat answers by dismissing its approval."""
    pending = [w for w in why if w.startswith("pending: ")]
    return 0 if not why else 3 if len(pending) == len(why) else 1


def find_open(repo: str, owner: str, token: str) -> int:
    """The open record pull request's number, or 0."""
    got = _api(repo, f"/pulls?head={owner}:{RECORD_BRANCH}&state=open", token)
    return int(got[0]["number"]) if got else 0


# --------------------------------------------------------------- enumeration

def _api(repo: str, path: str, token: str) -> object:
    url = f"https://api.github.com/repos/{repo}{path}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": "hpo-record-autofix",
    })

    def attempt():
        try:
            with urllib.request.urlopen(req) as resp:  # nosec - fixed https host
                return json.load(resp), None
        except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
            return None, e
    value, failure, _, why = gh_read.retry(
        attempt, gh_read.urllib_wait, _read_sleep,
        lambda line: print(f"record_row: GET {path}: {line}", file=sys.stderr))
    if failure is not None:
        if why:
            failure.add_note(why)
        raise failure
    return value


#: `_api`'s settle between reads; the self-test swaps it for a recorder.
_read_sleep = time.sleep


def attribute_merge(repo: str, sha: str, subject: str, token: str) -> dict:
    """The pull request a first-parent merge commit landed, from the REST API.

    The ONE reader of `/commits/<sha>/pulls` in this module. The endpoint
    answers `merged: null` on this surface, so the merge that landed on main
    is matched by its OWN merge_commit_sha -- the commit-to-pull-request map's
    authoritative join, true for both the merge-commit and the squash shape.

    The map is eventually consistent and answers `[]` for a real merge
    (#3179 at 616868bd). Then the number is read from the commit's own first
    line and CONFIRMED against `/pulls/<n>`: that pull request's
    merge_commit_sha must equal `sha`. A subject naming a pull request whose
    merge commit differs, or naming none, is REFUSED, not skipped: a
    collection that cannot read the window must fail this run, never report
    an empty one.
    """
    pulls = _api(repo, f"/commits/{sha}/pulls", token) or []
    matched = [p for p in pulls if (p.get("merge_commit_sha") or "") == sha]
    if matched:
        return matched[0]
    number = delivery_status.subject_number(subject)
    if number is not None:
        pull = _api(repo, f"/pulls/{number}", token)
        if isinstance(pull, dict) and (pull.get("merge_commit_sha") or "") == sha:
            return pull
    raise Refuse(
        f"merge commit {sha[:7]} attributes to no pull request via "
        "the REST API, nor via its subject confirmed against the pull "
        "request's merge commit; the window is UNCHECKED this run, not "
        "confirmed empty")


def enumerate_merges(repo: str, since: str, token: str) -> list[dict]:
    """The window's merged pull requests, from the REST API, oldest first.

    The window is `<since>..HEAD` over the FIRST-PARENT log, the same window
    `record` reads. Each first-parent merge commit is attributed through `attribute_merge` (the
    `/commits/<sha>/pulls` commit-to-pull-request map). Its matched
    entry already carries the title, state and head branch the rows carry. That is one
    read per merge, on the GITHUB_TOKEN bucket every required check shares
    (dev/audit/rca/ratelimit-recur.md); an empty map answer falls back to the
    subject, confirmed. A commit neither attributes is
    REFUSED, not skipped: a collection that cannot read the window must fail
    this run, never report an empty one.
    """
    span = f"{since}..HEAD" if since else "HEAD"
    log = subprocess.run(
        ["git", "log", "--first-parent", "--format=%H%x1f%P%x1f%s", span],
        check=True, capture_output=True, text=True).stdout.splitlines()
    # A single-parent first-parent commit is a direct push and owes no row.
    # `merge_parents` is `collect`'s predicate: a two-parent commit is a
    # merged pull request and is never skipped, the record beat included.
    # Skipping that beat here while `collect` still ages it is the loop.
    # The beat's own row is `self_row`, written once its number exists.
    merges = []
    for line in log:
        sha, _, rest = line.partition("\x1f")
        parents, _, subject = rest.partition("\x1f")
        if not delivery_status.merge_parents(len(parents.split())):
            continue
        pr = attribute_merge(repo, sha, subject, token)
        merges.append({
            "number": int(pr["number"]),
            "title": pr.get("title") or "",
            "state": pr.get("state") or "",
            "head_ref": (pr.get("head") or {}).get("ref") or "",
            "merge_sha": pr.get("merge_commit_sha") or sha,
        })
    merges.sort(key=lambda m: m["number"])
    return merges


# ----------------------------------------------------------------- entry CLI

def _load_roster(args) -> dict | None:
    if getattr(args, "roster_file", None):
        return roster_lib.load_roster_file(args.roster_file)
    if getattr(args, "roster_ref", None):
        return roster_lib.show_roster(".", args.roster_ref,
                                      getattr(args, "roster_path", None) or None)
    return None


def _red_names_line() -> str:
    """The Red checks lead-in: each reporter by full name, short beside it."""
    parts = [f"`{full}` (`{short}`)" for short, full in RED_CHECKS.items()]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _body_check(body: str, reds: list[str], workdir: Path,
                title: str) -> tuple[int, str]:
    """Run `policy_lint.mjs`'s own body check on `body` with `reds`.

    The rule that a red must be named in `## Red checks` is `checkPrBody`'s,
    so the self-test drives that script instead of holding a second copy of
    it (the module's `sections()` says why a copy is the weaker repair). The
    red-history read is cut off by clearing the token variables: it reaches
    the network, and a self-test whose answer depended on that would pass or
    fail on the runner's environment rather than on the body.

    The fixture paths are a record pull request's: two delivery rows that
    already existed at the base (so the main-state reporters' exemption is
    void, which is the case this section exists for) and the pull request's
    own added row. The required set is given EMPTY (`--required-file` is
    the null device), which policy_lint reads as unreadable. That is the pre-ruling rule a record
    body still answers where the live set is out of reach (`defect-root-cause.md`), and no
    ruleset read decides this self-test (tvofi 2026-11-07 made a readable set
    owe these reporters nothing).
    """
    paths = ["dev/programme/delivery/2480.md",
             "dev/programme/delivery/2483.md",
             "dev/programme/delivery/2484.md"]
    workdir.mkdir(parents=True, exist_ok=True)
    body_path, paths_path, existing_path = (workdir / "body.md",
                                            workdir / "paths.txt",
                                            workdir / "existing.txt")
    body_path.write_text(body, encoding="utf-8")
    paths_path.write_text("\n".join(paths) + "\n", encoding="utf-8")
    existing_path.write_text("\n".join(paths[:2]) + "\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items()
           if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
    argv = ["node", str(_LINT_JS), "--pr-body", str(body_path),
            "--head", "a" * 40, "--title", title,
            "--paths-file", str(paths_path),
            "--existing-file", str(existing_path),
            "--required-file", os.devnull]
    for name in reds:
        argv += ["--red", name]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, env=env)
    except FileNotFoundError:
        return -1, "node not found, so the body check could not be run"
    return r.returncode, r.stdout + r.stderr


def self_test() -> int:
    """Offline: every trap the issue names, driven from fixtures."""
    fails: list[str] = []

    def ok(name: str, cond: bool) -> None:
        if not cond:
            fails.append(name)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # the row: shape, pipe safety, one line
        line = row_line(2052, "fix: a | piped title", "3f7ed8161234",
                        "R9-FR-4")
        ok("row shape", rowed_line(2052, line) and "|" not in line
           and "\n" not in line and line.endswith("(R9-FR-4)."))
        neutral = row_line(2053, "policy: hotfix", "451a078f9876", None)
        ok("neutral row", rowed_line(2053, neutral)
           and neutral.endswith("hotfix."))
        # the write set: row files only. Each bad path carries a well-formed
        # anchored line, so only the path guard can refuse it -- a line-shape
        # refusal here would read exactly like a passing path guard.
        _good_line = row_line(2052, "fix: one", "a" * 40, None)
        (root / "dev/programme/delivery").mkdir(parents=True)
        for _bad in (PLAN_FILE, HANDOVER_FILE, "dev/programme/delivery/1.md.bak"):
            try:
                write_rows([{"number": 2052, "path": _bad,
                             "line": _good_line}], root)
                ok(f"{_bad} refused", False)
            except Refuse:
                pass
        try:
            write_rows([{"number": 1, "path": "dev/programme/delivery/1.md",
                         "line": "not anchored"}], root)
            ok("unanchored line refused", False)
        except Refuse:
            pass
        # plan/apply: idempotent, re-derives, numbers only its own
        merges = [
            {"number": 2052, "title": "fix: one", "state": "merged",
             "head_ref": "fix/r9-fr-4", "merge_sha": "a" * 40},
            {"number": 2053, "title": "fix: two", "state": "merged",
             "head_ref": "claude/x", "merge_sha": "b" * 40},
        ]
        plan1 = plan_merges(merges, root, roster=None)
        ok("plan both", [r["number"] for r in plan1] == [2052, 2053])
        ok("plan paths", all(ROW_PATH.match(r["path"]) for r in plan1))
        wrote = write_rows(plan1, root)
        ok("wrote both", wrote == ["dev/programme/delivery/2052.md",
                                   "dev/programme/delivery/2053.md"])
        ok("re-plan empty", plan_merges(merges, root, roster=None) == [])
        ok("re-apply empty", write_rows(plan1, root) == [])
        # a row file the anchor does not read is not a disposition
        (root / "dev/programme/delivery/2060.md").write_text(
            "| [#2060](https://github.com/o/r/pull/2060) | merged |\n")
        ok("table shape not a row",
           [r["number"] for r in plan_merges(
               [{"number": 2060, "title": "t", "state": "merged",
                 "head_ref": "", "merge_sha": "c" * 40}], root,
               roster=None)] == [2060])
        # ------------------------------------------------ R9-ROW-STALE ----
        # A row's STATUS is part of what it records. A pre-merge row -- the
        # shape `open_pr.sh`, `handoff_push.sh` and `self_row` all write --
        # anchors its number, so `has_row` answers for it forever, and a merge
        # that landed after it is never recorded. These arms are the tree the
        # next beat actually meets; the two controls at the end are what the
        # rewrite must never touch.
        STALE_SHA, OTHER_SHA = "f" * 40, "b" * 40
        pre_row = (f"- [#2100](https://github.com/{DEFAULT_REPO}/pull/2100)"
                   " — **open**, fix(R9-ROW-STALE): a row written before the "
                   "merge (R9-ROW-STALE)")
        (root / "dev/programme/delivery/2100.md").write_text(pre_row + "\n")
        stale_merge = {"number": 2100,
                       "title": "fix(R9-ROW-STALE): a row written before the "
                                "merge",
                       "state": "closed", "head_ref": "fix/r9-row-stale",
                       "merge_sha": STALE_SHA}
        stale_plan = plan_merges([stale_merge], root, roster=None)
        ok("a stale open row for a merged PR is planned for rewrite",
           [r["number"] for r in stale_plan] == [2100])
        ok("the rewrite is row_line's own line, byte for byte",
           len(stale_plan) == 1
           and stale_plan[0]["line"] == row_line(2100, stale_merge["title"],
                                                 STALE_SHA, None))
        ok("apply rewrites the row",
           write_rows(stale_plan, root) == ["dev/programme/delivery/2100.md"]
           and (root / "dev/programme/delivery/2100.md").read_text()
           == row_line(2100, stale_merge["title"], STALE_SHA, None) + "\n")
        ok("the rewritten row reads merged at the API's sha",
           f"**merged `{STALE_SHA[:7]}`**"
           in (root / "dev/programme/delivery/2100.md").read_text())
        ok("a row that already records this merge is not planned again",
           plan_merges([stale_merge], root, roster=None) == []
           and write_rows(stale_plan, root) == [])
        # A row at a SHA the API does not report is corrected to the API's.
        (root / "dev/programme/delivery/2101.md").write_text(
            row_line(2101, "fix: misrowed", "a" * 40, None) + "\n")
        wrong_sha = {"number": 2101, "title": "fix: misrowed",
                     "state": "closed", "head_ref": "", "merge_sha": OTHER_SHA}
        ok("a row at the wrong merge sha is corrected",
           [r["number"] for r in plan_merges([wrong_sha], root, roster=None)]
           == [2101])
        _wrote_2101 = write_rows(plan_merges([wrong_sha], root, roster=None),
                                 root)
        ok("the correction lands, and the row stays a one-line row",
           _wrote_2101 == ["dev/programme/delivery/2101.md"]
           and (root / "dev/programme/delivery/2101.md").read_text()
           == row_line(2101, "fix: misrowed", OTHER_SHA, None) + "\n"
           and rowed_line(2101, (root / "dev/programme/delivery/2101.md")
                          .read_text().rstrip("\n")))
        # A rewrite keeps the group suffix and the neutral tail, so the readers
        # of the row see the same shape they saw before the status moved.
        _rr_roster = {"groups": [{"group": "R9-ROW-STALE",
                                  "resume": {"branch": "fix/r9-row-stale"}}]}
        (root / "dev/programme/delivery/2102.md").write_text(
            f"- [#2102](https://github.com/{DEFAULT_REPO}/pull/2102)"
            " — **open**, fix: grouped (R9-ROW-STALE)\n")
        _grouped_rewrite = plan_merges(
            [{"number": 2102, "title": "fix: grouped", "state": "closed",
              "head_ref": "fix/r9-row-stale", "merge_sha": OTHER_SHA}],
            root, roster=_rr_roster)
        ok("a rewrite keeps the group suffix",
           len(_grouped_rewrite) == 1 and _grouped_rewrite[0]["line"].endswith(
               "(R9-ROW-STALE).") and _grouped_rewrite[0]["group"]
           == "R9-ROW-STALE")
        # CONTROL A, and the reason it is a control: the API fills
        # `merge_commit_sha` for an OPEN pull request too (the test-merge
        # commit), so a status-only predicate would call a legitimately open
        # row stale. The plan's own attestation -- a PR the API still reports
        # open is not a merge -- is what keeps it untouched.
        (root / "dev/programme/delivery/2104.md").write_text(
            f"- [#2104](https://github.com/{DEFAULT_REPO}/pull/2104)"
            " — **open**, fix(R9-ROW-STALE): still in review (R9-ROW-STALE)\n")
        _open_before = (root / "dev/programme/delivery/2104.md").read_text()
        _still_open = {"number": 2104, "title": "fix(R9-ROW-STALE): still in "
                       "review", "state": "open",
                       "head_ref": "fix/r9-row-stale", "merge_sha": OTHER_SHA}
        ok("control A: an open pull request with an open row is untouched",
           plan_merges([_still_open], root, roster=_rr_roster) == []
           and (root / "dev/programme/delivery/2104.md").read_text()
           == _open_before)
        # The arm that makes CONTROL A an arm of the STATE test rather than of
        # the sha: read on status alone the row IS stale, so a predicate on the
        # row cannot be what holds this entry. `plan_merges`'s `open` clause is,
        # and mutating that clause turns this check red -- which clause a
        # control is watching has to be said in the fixture, not the prose.
        ok("control A: the row alone does read stale, so it is the state that "
           "holds the plan",
           row_matches_merge(2104, OTHER_SHA, root) is False
           and row_matches_merge(2100, STALE_SHA, root) is True
           and row_matches_merge(2102, OTHER_SHA, root) is False
           and row_matches_merge(2104, "", root) is True)
        # CONTROL B: a merge with no row at all still gets the new-row path,
        # and the pre-merge beat still gets its `open` row from `self_row`.
        _no_row = {"number": 2105, "title": "fix: unrowed", "state": "closed",
                   "head_ref": "", "merge_sha": OTHER_SHA}
        _plan_2105 = plan_merges([_no_row], root, roster=None)
        ok("control B: a merge with no row still plans and writes a row",
           [r["number"] for r in _plan_2105] == [2105]
           and write_rows(_plan_2105, root)
           == ["dev/programme/delivery/2105.md"]
           and f"**merged `{OTHER_SHA[:7]}`**" in (
               root / "dev/programme/delivery/2105.md").read_text())
        ok("control B: the pre-merge self-row still writes an open row",
           write_rows([self_row(2106)], root)
           == ["dev/programme/delivery/2106.md"]
           and "**open**" in (root / "dev/programme/delivery/2106.md")
           .read_text() and "**merged `"
           not in (root / "dev/programme/delivery/2106.md").read_text())
        # A rewrite moves a row TOWARD the merge, never away from it: writing
        # the beat's own open self-row over a row that already reads merged
        # would be a downgrade. And re-writing it over an open row a sibling
        # instrument titled more richly would spend that title for nothing.
        rich = (f"- [#2107](https://github.com/{DEFAULT_REPO}/pull/2107)"
                " — **open**, record: delivery rows for #1992 (autofix)\n")
        (root / "dev/programme/delivery/2107.md").write_text(rich)
        ok("an open row is never rewritten toward another open row's title",
           write_rows([self_row(2107)], root) == []
           and (root / "dev/programme/delivery/2107.md").read_text() == rich
           and write_rows([self_row(2106)], root) == [])
        # THE DIRECTION, driven. #2100 now records its merge, and the beat
        # writing its own OPEN self-row at that number must not undo the
        # record. The grant is one-way -- toward the merge -- and dropping its
        # `want[0] == "merged"` clause turns this check red, so the property the
        # docstring claims has a witness rather than a sentence.
        ok("a merged row is never rewritten back to open",
           write_rows([self_row(2100)], root) == []
           and f"**merged `{STALE_SHA[:7]}`**" in (
               root / "dev/programme/delivery/2100.md").read_text())
        # THE GRANT BOUNDARY. Two row shapes a seat wrote are not the
        # generator's to overwrite: a multi-line disposition, and a status the
        # bold carries past the merge (the pre-2026-10 hand style). Both must
        # stay byte-identical, planned or not.
        seat_row = (f"- [#2108](https://github.com/{DEFAULT_REPO}/pull/2108)"
                    " — **open**, fix: owed a root cause\n"
                    "A D1 finding is owed before this merges.\n")
        (root / "dev/programme/delivery/2108.md").write_text(seat_row)
        prose_row = (f"- [#2109](https://github.com/{DEFAULT_REPO}/pull/2109)"
                     " — **merged `e602e65`, 2026-09-16 13:09Z, by `tvofi`;"
                     " roster owed**\n")
        (root / "dev/programme/delivery/2109.md").write_text(prose_row)
        _seat_merge = {"number": 2108, "title": "fix: owed a root cause",
                       "state": "closed", "head_ref": "",
                       "merge_sha": STALE_SHA}
        _prose_merge = {"number": 2109, "title": "fix: hand rowed",
                        "state": "closed", "head_ref": "",
                        "merge_sha": OTHER_SHA}
        ok("a seat's multi-line disposition is neither planned nor rewritten",
           recorded_row_status(2108, root) is None
           and plan_merges([_seat_merge], root, roster=None) == []
           and write_rows([{"number": 2108,
                            "path": row_path(2108),
                            "line": row_line(2108, "fix: owed a root cause",
                                             STALE_SHA, None)}], root) == []
           and (root / "dev/programme/delivery/2108.md").read_text()
           == seat_row)
        ok("a status a row writer never emits is outside the grant",
           recorded_row_status(2109, root) is None
           and plan_merges([_prose_merge], root, roster=None) == []
           and write_rows([{"number": 2109,
                            "path": row_path(2109),
                            "line": row_line(2109, "fix: hand rowed",
                                             OTHER_SHA, None)}], root) == []
           and (root / "dev/programme/delivery/2109.md").read_text()
           == prose_row)
        # The generator adds no closing keyword of its own: the row it writes
        # carries the API's title untouched, and a title that closes nothing
        # rows a merge that closes nothing.
        ok("the rewrite adds no closing keyword",
           not CLOSING_KEYWORD.search(row_line(2110, "fix: a plain title",
                                               STALE_SHA, "R9-ROW-STALE")))
        # A rewrite is aimed at a FILE, so the file's number is the key -- the
        # same key `automerge_refusals` reads a diff by. An entry whose `number`
        # names one pull request while its path names another would otherwise
        # point a status rewrite at a row it does not describe.
        try:
            write_rows([{"number": 2100, "path": row_path(2101),
                         "line": row_line(2100, "fix: misrowed", STALE_SHA,
                                          None)}], root)
            ok("a rewrite aimed at another row's file is refused", False)
        except Refuse:
            ok("a rewrite aimed at another row's file is refused", True)
        # the roster lookup rides roster_lib, one derivation only
        roster = {"groups": [
            {"group": "R9-FR-4", "resume": {"branch": "handoff/r9-fr-4"}},
            {"group": "R9-FR-10", "resume": {}},
        ]}
        ok("lookup exact",
           roster_lib.group_for_branch(roster, "handoff/r9-fr-4") == "R9-FR-4")
        ok("lookup tail",
           roster_lib.group_for_branch(roster, "fix/r9-fr-10") == "R9-FR-10")
        ok("lookup prefix is not a match",
           roster_lib.group_for_branch(roster, "fix/r9-fr-1") is None)
        ok("lookup unknown is neutral",
           roster_lib.group_for_branch(roster, "claude/x") is None)
        grouped = plan_merges(merges[:1], root, roster=roster)
        ok("row already there", grouped == [])  # 2052 rowed above
        fresh = plan_merges([dict(merges[0], number=2061,
                                  head_ref="fix/r9-fr-4")],
                            root, roster=roster)
        ok("group suffix", len(fresh) == 1 and fresh[0]["group"] == "R9-FR-4"
           and fresh[0]["line"].endswith("(R9-FR-4)."))
        fresh2 = plan_merges([dict(merges[0], number=2062,
                                   head_ref="claude/x")],
                             root, roster=roster)
        ok("neutral suffix", len(fresh2) == 1 and fresh2[0]["group"] is None
           and not fresh2[0]["line"].rstrip(".").endswith(")"))
        # the body: sections, closing keywords, table rows, head named
        rows = plan1
        body = pr_body("a" * 40, "0b9c8d7", rows)
        comment = coord_comment(1953, rows)
        secs = sections(body)
        for h in ("Head", "Mutation proof", "Null control", "Figures",
                  "Red checks", "Forward-carry", "Friction", "Approval"):
            ok(f"section {h}", bool(secs.get(h)))
        ok("bare na refused-shape", secs["Mutation proof"].startswith("n/a:"))
        ok("head named", "a" * 40 in secs["Head"])
        ok("red named", "record" in secs["Red checks"])
        # `nightly-status` and `delivery-status` grade `main`, but a record
        # pull request REWRITES delivery rows that already existed, which
        # voids their exemption (#2028's rule), and `checkPrBody` then refuses
        # a body that does not name them. The arm is driven through
        # policy_lint's own check -- not a copy of its rule -- and the
        # stripped body below is the null control: without the names the same
        # check must refuse, so a green here cannot be vacuous.
        ok("main-state reporters named",
           "nightly-status" in secs["Red checks"]
           and "delivery-status" in secs["Red checks"])
        _bc_rc, _bc_out = _body_check(
            body, list(RED_CHECKS.values()),
            root / "bodycheck", pr_title(rows))
        ok("body check passes the generated body over the reporter reds "
           f"(rc {_bc_rc}: {_bc_out.strip().splitlines()[-1] if _bc_out.strip() else ''})",
           _bc_rc == 0)
        _unnamed = body.replace(
            secs["Red checks"],
            secs["Red checks"].replace("nightly-status", "the nightly lane")
            .replace("delivery-status", "the delivery reporter"))
        _nc_rc, _nc_out = _body_check(_unnamed,
                                      [RED_CHECKS["nightly-status"]],
                                      root / "bodycheck-null",
                                      pr_title(rows))
        ok("a body that does not name nightly-status is refused (null "
           "control)", _nc_rc == 1 and "does not name it" in _nc_out)
        ok("approval manual", "hpo-author" in secs["Approval"]
           and HANDOVER_FILE not in body)
        ok("forward-carry none", secs["Forward-carry"] == "none")
        ok("friction none", secs["Friction"] == "none")
        _no_closing_where("self-test body", body)
        ok("no closing keyword", True)
        ok("no table row in body",
           not re.search(r"(?m)^\s*\|", body))
        _no_closing_where("self-test comment", comment)
        ok("comment no closing keyword", True)
        ok("title", pr_title(rows) == "record: delivery rows for #2052, "
                                     "#2053 (autofix)")
        # The record pull request's own row, written before it merges.
        # No merge SHA. Both readers see the anchor. A real unrowed merge,
        # including one this beat will itself be, still plans a row.
        try:
            open_row_line(2002, "record: delivery rows for #2001 (autofix)")
            ok("other number refused", False)
        except Refuse:
            pass
        opened = open_row_line(2002, OPEN_ROW_TITLE)
        ok("open row anchors and carries no merge sha",
           rowed_line(2002, opened) and "**open**" in opened
           and "**merged `" not in opened
           and re.findall(r"#(\d+)", opened) == ["2002"])
        try:
            _self_wrote = write_rows([self_row(2002)], root)
            _self_again = write_rows([self_row(2002)], root)
        except Refuse:
            _self_wrote = _self_again = None
        ok("self row written",
           _self_wrote == ["dev/programme/delivery/2002.md"])
        ok("self row already there", _self_again == [])
        saved_root = delivery_status.ROOT
        delivery_status.ROOT = root
        try:
            texts = delivery_status.read_texts()
        finally:
            delivery_status.ROOT = saved_root
        ok("readers agree the open row is a row",
           has_row(2002, root) and delivery_status.mentions(2002, texts))
        beat = {"number": 2001,
                "title": pr_title([{"number": 2000}]),
                "state": "merged", "head_ref": "record/autofix",
                "merge_sha": "d" * 40}
        ok("an unrowed record merge still plans a row",
           [r["number"] for r in plan_merges([beat], root, roster=None)]
           == [2001])
        ok("readers agree that merge is not rowed by the self-row",
           not has_row(2001, root)
           and not delivery_status.mentions(2001, texts))
        real = {"number": 1887, "title": "fix: a real change",
                "state": "merged", "head_ref": "fix/r9-x",
                "merge_sha": "e" * 40}
        ok("a real unrowed merge still plans a row",
           [r["number"] for r in plan_merges([real], root, roster=None)]
           == [1887])
        ok("one parent is not a merge",
           not delivery_status.merge_parents(1))
        ok("two parents is a merge", delivery_status.merge_parents(2))
        import inspect
        ok("enumerate and collect share the parent predicate",
           "delivery_status.merge_parents" in inspect.getsource(
               enumerate_merges)
           and "merge_parents(" in inspect.getsource(delivery_status.collect))
        led = delivery_status.classify(
            delivery_status.collect([{
                "sha": "a" * 40, "parents": 2,
                "subject": "Merge pull request #2001 from "
                           "tvofi/record/autofix",
                "body": pr_title([{"number": 2000}]),
            }])[0], [])
        ok("ledger still pending a record merge with no row",
           led["merges"][0]["state"] == "pending"
           and led["counts"]["overdue"] == 0)
        # The stale row is the reporter's class too (R9-ROW-STALE): a merge
        # carrying a sha is not rowed by a row that still
        # reads **open**. Reading it green hid the twelve stale rows on main, so classify
        # counts it not rowed and the reporter reddens.
        _stale_led = delivery_status.classify(
            [{"number": 2100, "title": "fix: t", "merge_sha": "d" * 40,
              "merged_at": "", "commits_after": 0}],
            [f"- [#2100](https://github.com/{DEFAULT_REPO}/pull/2100)"
             " — **open**, fix(R9-ROW-STALE): a row written before the "
             "merge"])
        _honest_led = delivery_status.classify(
            [{"number": 2100, "title": "fix: t", "merge_sha": "d" * 40,
              "merged_at": "", "commits_after": 0}],
            [row_line(2100, "fix: t", "d" * 40, None)])
        ok("classify: a merge whose row still reads open is not rowed",
           _stale_led["merges"][0]["state"] != "rowed"
           and _honest_led["merges"][0]["state"] == "rowed")

    # The automerge guard: one valid row-only pull request passes (the null
    # control). Each perturbation the guard exists for is refused
    # ALONE: every bad fixture is the good one with one field changed, so a
    # refusal can only come from the arm under test.
    def _pr(**kw):
        repo = {"full_name": DEFAULT_REPO}
        base = {"number": 2002, "mergeable": True,
                "user": {"login": RECORD_AUTHOR, "type": "Bot",
                         "id": RECORD_AUTHOR_ID},
                "head": {"ref": RECORD_BRANCH, "repo": repo},
                "base": {"ref": "main", "repo": repo}}
        base.update(kw)
        return base

    def _file(n, line, **kw):
        f = {"filename": row_path(n), "status": "added", "additions": 1,
             "deletions": 0, "patch": "@@ -0,0 +1 @@\n+" + line}
        f.update(kw)
        return f

    _sha = "1fa713f" + "0" * 33
    _facts = {1995: {"merged": True, "merge_commit_sha": _sha,
                     "base": {"ref": "main"},
                     "title": "fix(R9-RO-4): archive plans (#1917)"}}
    _good = [_file(1995, row_line(1995, _facts[1995]["title"], _sha, None)),
             _file(2002, open_row_line(2002, OPEN_ROW_TITLE))]
    _grouped = [_file(1995, row_line(1995, _facts[1995]["title"], _sha,
                                     "R9-RO-4"))]
    _grouped_lower = [_file(1995, row_line(1995, _facts[1995]["title"], _sha,
                                           "R13-LOOPS-end"))]
    ok("automerge: valid row-only PR passes",
       automerge_refusals(_pr(), _good, _facts) == [])
    ok("automerge: a roster-suffixed row passes",
       automerge_refusals(_pr(), _grouped, _facts) == [])
    ok("automerge: a roster-suffixed row with lower-case letters passes",
       automerge_refusals(_pr(), _grouped_lower, _facts) == [])
    # R9-ROW-STALE, the guard half: the beat PLANS a status rewrite of an
    # existing row file, so the guard must pass the generated shape (the
    # deleted line the generator's own open row, the added line the API's
    # facts) and refuse each perturbation of it alone. The deleted line is
    # judged by `line_status`, never regenerated: its title may be one the
    # API no longer reports, and the rewrite grant accepts exactly that.
    # A title the API no longer reports is the ordinary deleted line, and
    # `open_row_line` refuses a title naming another pull request, so the
    # deleted fixture carries neither the API's title nor a `#N` in it.
    _open1995 = open_row_line(1995, "fix(R9-RO-4): archive plans")
    _merged1995 = row_line(1995, _facts[1995]["title"], _sha, None)
    _rewrite = [_file(1995, _merged1995, status="modified", additions=1,
                      deletions=1,
                      patch="@@ -1 +1 @@\n-" + _open1995 + "\n+"
                      + _merged1995)]
    ok("automerge: a generated open->merged rewrite passes",
       automerge_refusals(_pr(), _rewrite, _facts) == [])
    ok("automerge: a rewrite with the roster suffix passes",
       automerge_refusals(_pr(), [_file(
           1995, row_line(1995, _facts[1995]["title"], _sha, "R9-RO-4"),
           status="modified", additions=1, deletions=1,
           patch="@@ -1 +1 @@\n-" + _open1995 + "\n+"
           + row_line(1995, _facts[1995]["title"], _sha, "R9-RO-4"))],
           _facts) == [])
    _bad = {
        "another file": (_pr(), _good + [{"filename": "tests/run.sh",
                                         "status": "modified",
                                         "patch": "@@ -1 +1 @@\n-a\n+b"}],
                         _facts),
        "edits a row": (_pr(), [_file(1995, _good[0]["patch"][15:],
                                      status="modified", deletions=1,
                                      patch="@@ -1 +1 @@\n-old\n+"
                                      + _good[0]["patch"][15:])], _facts),
        # The rewrite arms: each is the passing rewrite with ONE field moved,
        # so the refusal names the arm under test and no other.
        "a rewrite whose added line is not the API's facts": (
            _pr(), [_file(1995, row_line(1995, _facts[1995]["title"],
                                         "2" * 40, None),
                          status="modified", additions=1, deletions=1,
                          patch="@@ -1 +1 @@\n-" + _open1995 + "\n+"
                          + row_line(1995, _facts[1995]["title"], "2" * 40,
                                     None))], _facts),
        "a rewrite whose added line still reads open": (
            _pr(), [_file(1995, _open1995, status="modified", additions=1,
                          deletions=1,
                          patch="@@ -1 +1 @@\n-" + _open1995 + "\n+"
                          + _open1995)], _facts),
        "a rewrite that deletes a merged row, not an open one": (
            _pr(), [_file(1995, _merged1995, status="modified", additions=1,
                          deletions=1,
                          patch="@@ -1 +1 @@\n-" + _merged1995 + "\n+"
                          + row_line(1995, _facts[1995]["title"], _sha,
                                     "R9-RO-4"))], _facts),
        "a rewrite that deletes another number's row": (
            _pr(), [_file(1995, _merged1995, status="modified", additions=1,
                          deletions=1,
                          patch="@@ -1 +1 @@\n-"
                          + open_row_line(2000, "record: not this file")
                          + "\n+" + _merged1995)], _facts),
        "a rewrite of the record pull request's own row": (
            _pr(), [_file(2002, _merged1995, status="modified", additions=1,
                          deletions=1,
                          patch="@@ -1 +1 @@\n-"
                          + open_row_line(2002, OPEN_ROW_TITLE)
                          + "\n+" + _merged1995)], _facts),
        "a rewrite that keeps a context line": (
            _pr(), [_file(1995, _merged1995, status="modified", additions=1,
                          deletions=1,
                          patch="@@ -1,2 +1,2 @@\n-" + _open1995 + "\n+"
                          + _merged1995 + "\n prose a seat wrote")], _facts),
        "deletes a row": (_pr(), [{"filename": row_path(1995),
                                   "status": "removed", "deletions": 1,
                                   "patch": "@@ -1 +0,0 @@\n-x"}], _facts),
        "two lines": (_pr(), [_file(1995, "x", patch=_good[0]["patch"]
                                    + "\n+- [#1995](u/pull/1995) extra")],
                      _facts),
        "unmerged PR": (_pr(), _good[:1],
                        {1995: dict(_facts[1995], merged=False)}),
        "wrong merge commit": (_pr(), _good[:1],
                               {1995: dict(_facts[1995],
                                           merge_commit_sha="2" * 40)}),
        "non-bot author": (_pr(user={"login": "tvofi", "type": "User",
                                     "id": 1}), _good, _facts),
        "lookalike bot id": (_pr(user={"login": RECORD_AUTHOR, "type": "Bot",
                                       "id": 1}), _good, _facts),
        "foreign head branch": (_pr(head={"ref": "fix/x", "repo": {
            "full_name": DEFAULT_REPO}}), _good, _facts),
        "self row for another number": (_pr(number=2004), _good, _facts),
        "an altered self row": (_pr(), _good[:1] + [_file(
            2002, open_row_line(2002, "record: anything"))], _facts),
        "empty diff": (_pr(), [], _facts),
        "conflicting": (_pr(mergeable=False), _good, _facts),
        # Each of these three is a clean one-line add in every other field,
        # so only the path, rename or status arm can refuse it.
        "a one-line file outside the row directory": (
            _pr(), [dict(_good[0], filename=HANDOVER_FILE)], _facts),
        "a renamed row": (_pr(), [dict(_good[0],
                                       previous_filename=row_path(1))],
                          _facts),
        "a row added to an existing empty file": (
            _pr(), [dict(_good[0], status="modified")], _facts),
        "a row for a pull request merged into another branch": (
            _pr(), _good[:1], {1995: dict(_facts[1995],
                                          base={"ref": "side"})}),
        "a tail that is not a group name": (
            _pr(), [_file(1995, row_line(1995, _facts[1995]["title"], _sha,
                                         "see notes"))], _facts),
        "an edited title": (
            _pr(), [_file(1995, row_line(1995, _facts[1995]["title"] + " extra",
                                         _sha, "R13-LOOPS-end"))], _facts),
    }
    # The #2029 round-1 reviewer's path_attack cases: the exact generated
    # row at a name the generator never writes. Each must refuse alone.
    for _name, _path in {
            "arabic-indic digits": "dev/programme/delivery/\u0661\u0669\u0669\u0665.md",
            "fullwidth digits": "dev/programme/delivery/\uff11\uff19\uff19\uff15.md",
            "leading zero": "dev/programme/delivery/01995.md",
            "trailing newline in name": "dev/programme/delivery/1995.md\n",
            "other dir": "dev/programme/delivery2/1995.md"}.items():
        _bad[f"path attack: {_name}"] = (
            _pr(), [dict(_good[0], filename=_path)], _facts)
    _bad["path attack: one PR rowed at two paths"] = (
        _pr(), [_good[0], dict(_good[0],
                               filename="dev/programme/delivery/01995.md")],
        _facts)
    for _name, (_p, _fs, _fx) in _bad.items():
        try:
            _refused = bool(automerge_refusals(_p, _fs, _fx))
        except Exception:  # noqa: BLE001 -- a crash is not a refusal
            _refused = False
        ok(f"automerge refuses: {_name}", _refused)
    ok("failed_required reads a re-run over the red it supersedes",
       failed_required([{"name": "fast (3.14)", "id": 1, "conclusion": "failure"},
                        {"name": "fast (3.14)", "id": 2, "conclusion": "success"}],
                       {"fast (3.14)"}) == []
       and failed_required(
           [{"name": "fast (3.14)", "id": 2, "conclusion": "success"},
            {"name": "fast (3.14)", "id": 1, "conclusion": "failure"}],
           {"fast (3.14)"}) == [])
    ok("not_green names a required context missing or still running",
       not_green([{"name": "a", "id": 1, "conclusion": "success"},
                  {"name": "b", "id": 2, "conclusion": None}],
                 {"a", "b", "c"}) == ["b", "c"])
    ok("not_green is empty when every required context passed",
       not_green([{"name": "a", "id": 1, "conclusion": "success"},
                  {"name": "b", "id": 2, "conclusion": "skipped"}],
                 {"a", "b"}) == [])
    # automerge_check's head pin, driven through a stand-in for the API: the
    # judged head must be the live head, or nothing else is read.
    _real_api, _calls = _api, []

    def _fake_api(repo, path, token):
        _calls.append(path)
        if path == "/pulls/2002":
            return dict(_pr(), head=dict(_pr()["head"], sha="b" * 40))
        if path.startswith("/pulls/2002/files"):
            return list(_good)
        if path == "/pulls/1995":
            return _facts[1995]
        raise AssertionError(path)
    globals()["_api"] = _fake_api
    try:
        _moved = automerge_check(DEFAULT_REPO, 2002, "a" * 40, "t", False)
        _moved_calls = list(_calls)
        _same = automerge_check(DEFAULT_REPO, 2002, "b" * 40, "t", False)
    finally:
        globals()["_api"] = _real_api
    ok("automerge_check refuses a head that moved, before reading files",
       len(_moved) == 1 and _moved[0].startswith("head moved")
       and _moved_calls == ["/pulls/2002"])
    ok("and passes the same pull request at its live head (null control)",
       _same == [])

    # R9-RO-9a: `--require-green` lists the contexts not yet passed only when
    # nothing else refused, and the exit keeps a refusal a refusal beside them
    # -- the record beat dismisses its approval on 1 and waits on 3.
    def _green_api(runs):
        def _api_stub(repo, path, token):
            if path == "/rules/branches/main":
                return [{"type": "required_status_checks", "parameters": {
                    "required_status_checks": [{"context": "fast (3.14)"},
                                               {"context": "closures"}]}}]
            if "/check-runs" in path:
                return {"check_runs": runs}
            return _fake_api(repo, path, token)
        return _api_stub
    _red = [{"name": "fast (3.14)", "id": 1, "conclusion": "failure"}]
    _gate = {"name": "gate", "id": 9, "status": "completed", "conclusion": "success"}
    _half = [{"name": "fast (3.14)", "id": 1, "conclusion": "success"}, _gate]
    _got = []
    try:
        for _runs in (_red, _half, _half + [{"name": "closures", "id": 2,
                                            "conclusion": "success"}]):
            globals()["_api"] = _green_api(_runs)
            _got.append(automerge_check(DEFAULT_REPO, 2002, "b" * 40, "t",
                                        True, green=True))
    finally:
        globals()["_api"] = _real_api
    ok("automerge_check lists no pending context beside a refusal",
       _got[0] == ["required check fast (3.14) failed"])
    ok("and lists the contexts not yet passed once nothing refused, none when "
       "all passed (null control)",
       _got[1:] == [["pending: closures"], []])
    # R13-GATE step 1a: `gate` is asked by name -- _green_api's rules require it not, as with its
    # rule off -- and read as merge_train reads it: per check suite, success alone passing.
    _all = _half[:1] + [{"name": "closures", "id": 2, "conclusion": "success"}]
    _suite = lambda s, **kw: dict(_gate, id=s, check_suite={"id": s}, started_at=str(s), **kw)  # noqa: E731
    _arms = {"absent": [], "failure": [dict(_gate, conclusion="failure")],
             "cancelled": [dict(_gate, conclusion="cancelled")],
             "skipped": [dict(_gate, conclusion="skipped")],
             "pending": [dict(_gate, status="in_progress", conclusion=None)],
             "red in an older suite beside a green one": [_suite(1, conclusion="failure"), _suite(2)],
             "success (null control)": [_gate]}
    try:
        for _name, _g in _arms.items():
            globals()["_api"] = _green_api(_all + _g)
            _got = automerge_check(DEFAULT_REPO, 2002, "b" * 40, "t", False, green=True)
            ok(f"--require-green: gate {_name} at the head, every other fact green (got {_got})",
               _got == ([] if "null" in _name else ["pending: gate"]))
    finally:
        globals()["_api"] = _real_api
    _rc = globals().get("automerge_rc", lambda _w: None)
    ok("automerge_rc: a refusal beside a pending context exits 1, pending "
       "alone 3, nothing 0",
       [_rc(["pending: a", "required check b failed"]), _rc(["pending: a"]),
        _rc([])] == [1, 3, 0])
    # A deferred gate red (merge_train's reading: a ci.yml run at the head is
    # still adding a source) is a wait, under --hold and --require-green.
    def _gate_api(live, files=_good, other="success"):
        def _api_stub(repo, path, token):
            if path == "/rules/branches/main":
                return [{"type": "required_status_checks", "parameters": {
                    "required_status_checks": [{"context": "gate"},
                                               {"context": "closures"}]}}]
            if "/check-runs" in path:
                return {"check_runs": [
                    {"id": 1, "name": "gate", "status": "completed",
                     "conclusion": "failure", "check_suite": {"id": 11}},
                    {"id": 2, "name": "closures", "status": "completed",
                     "conclusion": other, "check_suite": {"id": 11}}]}
            if path == ("/actions/workflows/ci.yml/runs?head_sha=" + "b" * 40
                        + "&per_page=100"):
                return {"workflow_runs": [
                    {"id": 101, "status": "completed", "check_suite_id": 11},
                    {"id": 202, "status": live, "check_suite_id": 22}]}
            if path.startswith("/pulls/2002/files"):
                return list(files)
            return _fake_api(repo, path, token)
        return _api_stub

    # gate_busy reads nothing here: run 202 owes only units its suite lists as
    # done, so it is judging, and only gate_rerunning names it.
    def _rerun_api(live):
        inner = _gate_api(live)

        def _api_stub(repo, path, token):
            got = inner(repo, path, token)
            if "/check-runs" in path:
                got["check_runs"] += [
                    {"id": i, "name": n, "status": "completed",
                     "conclusion": c, "check_suite": {"id": 22}}
                    for i, (n, c) in enumerate((
                        ("arch-score", "success"), ("pr-contract", "success"),
                        ("budget-raise-gate", "success"), ("gate", "failure")), 3)]
            if "ci.yml/runs" in path:
                got["workflow_runs"][1]["display_title"] = (
                    "CI edit pr=2002 base=main sha=-")
            return got
        return _api_stub
    def _gate_rc(hold, green, stub=_gate_api, **kw):
        globals()["_api"] = stub(**kw)
        try:
            return automerge_rc(automerge_check(
                DEFAULT_REPO, 2002, "b" * 40, "t", hold, green=green))
        finally:
            globals()["_api"] = _real_api
    _arms = ((True, False), (False, True))
    for _live, _want in (("in_progress", 3), ("queued", 3), ("completed", 1)):
        _rcs = [_gate_rc(*a, live=_live) for a in _arms]
        ok(f"deferred gate: red beside a {_live} run exits {_want} under "
           f"--hold and --require-green (got {_rcs})", _rcs == [_want] * 2)
    for _live, _want in (("in_progress", 3), ("completed", 1)):
        _rcs = [_gate_rc(*a, stub=_rerun_api, live=_live) for a in _arms]
        ok(f"deferred gate: a judging re-run that is {_live} exits {_want} "
           f"(got {_rcs})", _rcs == [_want] * 2)
    _rcs = [_gate_rc(*a, live="in_progress", other="failure") for a in _arms]
    ok(f"deferred gate: another required failure still refuses (got {_rcs})",
       _rcs == [1, 1])
    _rcs = [_gate_rc(*a, live="in_progress", files=_good + [
        dict(_good[0], filename="README.md")]) for a in _arms]
    ok(f"deferred gate: a pending gate beside a refusal exits 1 (got {_rcs})",
       _rcs == [1, 1])
    ok("failed_required ignores a red that is not required",
       failed_required([{"name": "delivery-status", "conclusion": "failure"},
                        {"name": "fast (3.14)", "conclusion": "success"}],
                       {"fast (3.14)"}) == [])
    ok("failed_required names a red that is required",
       failed_required([{"name": "fast (3.14)", "conclusion": "failure"}],
                       {"fast (3.14)"}) == ["fast (3.14)"])

    # R10-FLY-GH-READ-RETRY: every read of the API is `_api`'s, under
    # gh_read's rule. P7's push run died on one unretried `HTTP Error 500`.
    import io as _io
    import urllib.error as _ue
    from contextlib import redirect_stderr as _rr_redirect

    def _served(answers):
        """A stand-in urlopen answering each queued status, then 200."""
        calls = []

        def urlopen(req, *a, **k):
            calls.append(req.full_url)
            code = answers.pop(0) if answers else 200
            if code != 200:
                raise _ue.HTTPError(req.full_url, code, "Server Error", {},
                                    _io.BytesIO(b'{"message": "Server Error"}'))
            return _io.BytesIO(b'{"number": 7}')
        return urlopen, calls
    _urlopen, _sleep0 = urllib.request.urlopen, globals().get("_read_sleep")
    _results = {}
    try:
        for _name, _queue in (("500x2", [500, 500]), ("404", [404]),
                              ("spent", [500, 502, 503, 504, 500])):
            _sleeps: list = []
            urllib.request.urlopen, _calls = _served(list(_queue))
            globals()["_read_sleep"] = _sleeps.append
            with _rr_redirect(_io.StringIO()) as _said:
                try:
                    _results[_name] = (_real_api(DEFAULT_REPO, "/pulls/7", "t"),
                                       len(_calls), _sleeps)
                except _ue.HTTPError as _e:
                    _results[_name] = (_e, len(_calls), _sleeps)
            _results[_name] += (_said.getvalue(),)
    finally:
        urllib.request.urlopen = _urlopen
        globals()["_read_sleep"] = _sleep0
    ok("_api: a 500 twice, then 200, is read after exactly 3 calls, settling 5/15 s",
       _results["500x2"][:3] == ({"number": 7}, 3, [5, 15]))
    ok("_api: and each settle is printed on stderr, never implied",
       _results["500x2"][3] == "".join(
           f"record_row: GET /pulls/7: read {n}/4: HTTP Error 500: Server Error; "
           f"sleeping {d}s\n" for n, d in ((1, 5), (2, 15))))
    ok("_api: a 404 raises after exactly 1 call, with no settle",
       isinstance(_results["404"][0], _ue.HTTPError)
       and _results["404"][0].code == 404 and _results["404"][1:] == (1, [], ""))
    ok("_api: five 5xx queued, one past the budget, raise the last read (504) "
       "after exactly 4 calls, settling 5/15/45 s, the count noted on it",
       isinstance(_results["spent"][0], _ue.HTTPError)
       and _results["spent"][0].code == 504
       and _results["spent"][1:3] == (4, [5, 15, 45])
       and "(after 4 attempts)" in getattr(_results["spent"][0], "__notes__", []))
    ok("gh_read's own self-test passes (the rule record_row reads under)",
       globals().get("gh_read") is not None and gh_read.self_test() == 0)

    # ------------------------------------ R10-RCA-RATELIMIT-RECUR ---------
    # The enumeration reads the repository's GITHUB_TOKEN bucket on every push
    # to main, over a window that grows until the next stamp
    # (dev/audit/rca/ratelimit-recur.md): one read per merge, because the
    # commit-to-pull-request map already carries every field a row needs. Two
    # merges and a direct push are walked; the null control is a window of
    # direct pushes only, which reads nothing.
    def _enum_pull(n, sha):
        return {"number": n, "title": f"fix: {n}", "state": "closed",
                "head": {"ref": f"fix/r10-{n}"}, "merge_commit_sha": sha}

    def _enum_api(repo, path, token):
        _enum_calls.append(path)
        if path.startswith("/pulls/"):
            n = int(path.split("/")[2])
            return next(_enum_pull(n, s) for s, m in _enum_by.items() if m == n)
        sha = path.split("/")[2]
        return [_enum_pull(_enum_by[sha], sha)] if sha in _enum_by else []
    _enum_by = {"a" * 40: 2101, "c" * 40: 2102}
    _enum_got, _real_sub = [], subprocess

    class _EnumLog:
        def __init__(self, text):
            self.text = text

        def run(self, *a, **k):
            return type("R", (), {"stdout": self.text})()
    try:
        globals()["_api"] = _enum_api
        for _text in ("a" * 40 + "\x1fp q\n" + "b" * 40 + "\x1fp\n"
                      + "c" * 40 + "\x1fp q\n", "b" * 40 + "\x1fp\n"):
            _enum_calls: list = []
            globals()["subprocess"] = _EnumLog(_text)
            _enum_got.append((enumerate_merges(DEFAULT_REPO, "v0", "t"),
                              list(_enum_calls)))
    finally:
        globals()["_api"], globals()["subprocess"] = _real_api, _real_sub
    ok("enumerate_merges reads one map per merge and nothing else",
       _enum_got[0][1] == [f"/commits/{'a' * 40}/pulls",
                           f"/commits/{'c' * 40}/pulls"])
    ok("and builds each row's facts from that map",
       _enum_got[0][0] == [
           {"number": n, "title": f"fix: {n}", "state": "closed",
            "head_ref": f"fix/r10-{n}", "merge_sha": s}
           for n, s in ((2101, "a" * 40), (2102, "c" * 40))])
    ok("a window of direct pushes reads nothing (null control)",
       _enum_got[1] == ([], []))

    # R10-HOTFIX-RECORD-ATTRIB: the map answered [] for a real merge (#3179).
    # Subject names the PR and its merge_commit_sha equals the sha -> recovered
    # (2 reads); the normal path stays one read; a different merge_commit_sha,
    # or a subject naming no PR, still refuses.
    def _attrib(sha, subject, pulls_ans, pull_ans):
        calls = []

        def api(repo, path, token):
            calls.append(path)
            return pulls_ans if path.endswith("/pulls") and "/commits/" in path \
                else pull_ans
        real = globals()["_api"]
        globals()["_api"] = api
        try:
            try:
                return attribute_merge("o/r", sha, subject, "t"), calls
            except Refuse as e:
                return e, calls
        finally:
            globals()["_api"] = real
    _s = "d" * 40
    _sub = "Merge pull request #3179 from tvofi/x"
    _p = {"number": 3179, "merge_commit_sha": _s}
    _r = _attrib(_s, _sub, [], _p)
    ok("attribute_merge: empty map, subject names a PR whose merge commit "
       "is the sha -> recovered by one confirming read",
       _r[0] == _p and _r[1] == [f"/commits/{_s}/pulls", "/pulls/3179"])
    _r = _attrib(_s, _sub, [{"number": 7, "merge_commit_sha": _s}], _p)
    ok("attribute_merge: map answers -> unchanged, no second read (null)",
       _r[0]["number"] == 7 and _r[1] == [f"/commits/{_s}/pulls"])
    _r = _attrib(_s, _sub, [], {"number": 3179, "merge_commit_sha": "e" * 40})
    ok("attribute_merge: empty map, subject's PR merged elsewhere -> refuses",
       isinstance(_r[0], Refuse))
    _r = _attrib(_s, "Bump the stamp", [], _p)
    ok("attribute_merge: empty map, subject names no PR -> refuses",
       isinstance(_r[0], Refuse) and _r[1] == [f"/commits/{_s}/pulls"])

    # ------------------------------------- R10-FLOW-RECORD-PITCH ----------
    # The record chain: a record-class merge owes no row, so the plan right
    # after a record-only merge is empty; the null control is the same merge
    # planned when nothing calls it self-disposing.
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "dev/programme/delivery").mkdir(parents=True)
        (root / row_path(2795)).write_text(open_row_line(2795, OPEN_ROW_TITLE) + "\n")
        rec = [{"number": 2795, "title": OPEN_ROW_TITLE, "state": "closed",
                "head_ref": RECORD_BRANCH, "merge_sha": "e" * 40},
               {"number": 2796, "title": "fix: x", "state": "closed",
                "head_ref": "fix/x", "merge_sha": "d" * 40}]
        _rc = (lambda sha: sha == "e" * 40)
        ok("chain: a record-class merge's own open row owes nothing",
           [r["number"] for r in plan_merges(rec, root, self_disposing=_rc)] == [2796])
        ok("chain: and without the predicate it is planned (null control)",
           [r["number"] for r in plan_merges(rec, root)] == [2795, 2796])
    # The batch: below the floor a push waits, at it a push opens; any
    # other event flushes; an old oldest merge opens a short batch.
    ok("batch: 3 rows on a push wait", batch_due(3, 2, "push") is None)
    ok("batch: one under the floor on a push waits",
       batch_due(BATCH_FLOOR_ROWS - 1, BATCH_AGE_COMMITS - 1, "push") is None)
    ok("batch: a full batch on a push opens (null control)",
       batch_due(BATCH_FLOOR_ROWS, 0, "push") is not None)
    ok("batch: a dispatch with 1 row flushes",
       batch_due(1, 0, "workflow_dispatch") is not None
       and batch_due(1, 0, "schedule") is not None)
    ok("batch: 2 rows whose oldest is BATCH_AGE_COMMITS old open",
       batch_due(2, BATCH_AGE_COMMITS, "push") is not None)
    ok("batch: nothing owed never opens", batch_due(0, 99, "schedule") is None)
    ok("batch: the age arm keeps the margin under the ledger's OVERDUE",
       BATCH_AGE_COMMITS + BATCH_MARGIN_COMMITS == delivery_status.STALE_AFTER_COMMITS
       and BATCH_FLOOR_ROWS <= BATCH_AGE_COMMITS <= BATCH_CEILING_ROWS)
    _wide = [{"number": 10000 + i} for i in range(BATCH_CEILING_ROWS)]
    ok("ceiling: a full batch of five-digit numbers titles within GitHub's limit, "
       "one more does not",
       len(pr_title(_wide)) <= PR_TITLE_MAX
       < len(pr_title(_wide + [{"number": 99999}])))
    # The pitch: a young record merge waits; a stale backlog, an old
    # record merge, a non-push event and an age ahead of the clock proceed.
    _young, _fresh = PITCH_S // 2, PITCH_S // 2
    ok("pitch: a young record merge with a fresh backlog waits",
       pitch_wait(_young, _fresh, 2, "push") is not None)
    ok("pitch: a backlog two pitches old proceeds",
       pitch_wait(_young, 2 * PITCH_S, 2, "push") is None)
    ok("pitch: an oldest merge BATCH_AGE_COMMITS old proceeds whatever the pitch",
       pitch_wait(_young, _fresh, BATCH_AGE_COMMITS, "push") is None)
    ok("pitch: a record merge one pitch old proceeds",
       pitch_wait(PITCH_S, _fresh, 2, "push") is None)
    ok("pitch: no record merge in the window, or one dated ahead of the clock, proceeds",
       pitch_wait(None, _fresh, 2, "push") is None
       and pitch_wait(-60, _fresh, 2, "push") is None)
    ok("pitch: the nightly and a dispatch never pitch",
       pitch_wait(_young, _fresh, 2, "schedule") is None
       and pitch_wait(_young, _fresh, 2, "workflow_dispatch") is None)
    # The CLI's exit mapping, driven through main() over a plan file and a
    # throwaway repository both ways: the nightly step keys on the exit alone,
    # so `--batch-due` swapped to 0-on-wait would open a batch on every push,
    # and to WAIT_RC-on-due would hold every flush, the nightly's and a
    # dispatch's included, until the ledger read OVERDUE.
    from throwaway_git import throwaway_git_init  # noqa: PLC0415  tests/ only here
    with tempfile.TemporaryDirectory() as td:
        g = Path(td)
        genv = throwaway_git_init(g, "-q")

        def _tip(msg: str) -> str:
            subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", msg],
                           cwd=g, env=genv, check=True)
            return _git_out(g, "rev-parse", "HEAD") or ""

        owed, rec = _tip("a rowless merge"), _tip("a record merge")
        _tip("the tip")
        (g / "plan.json").write_text(json.dumps([{"number": 7, "merge_sha": owed}]))
        (g / "merges.json").write_text(json.dumps([
            {"number": 7, "merge_sha": owed, "title": "fix: x", "head_ref": "fix/x",
             "state": "closed"},
            {"number": 8, "merge_sha": rec, "title": "record: rows",
             "head_ref": RECORD_BRANCH, "state": "closed"}]))

        def _cli(*flags: str) -> int:
            argv, sys.argv = sys.argv, ["record_row.py", "--root", str(g), *flags]
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    return main()
            finally:
                sys.argv = argv

        _batch = ("--batch-due", "--plan-file", str(g / "plan.json"), "--event")
        _pitch = ("--pitch-check", "--merges-file", str(g / "merges.json"), "--event")
        ok("cli: --batch-due exits WAIT_RC for 1 young row on a push, 0 on a dispatch",
           (_cli(*_batch, "push"), _cli(*_batch, "workflow_dispatch")) == (WAIT_RC, 0))
        ok("cli: --pitch-check exits WAIT_RC behind a young record merge on a push, "
           "0 on the nightly", (_cli(*_pitch, "push"), _cli(*_pitch, "schedule")) == (WAIT_RC, 0))

    if fails:
        print(f"{len(fails)} self-test check(s) failed: "
              + ", ".join(fails))
        return 1
    print("record_row self-test: all checks passed")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--enumerate", dest="enumerate_", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--row-numbers", action="store_true",
                    help="print the plan's numbers, space-separated")
    ap.add_argument("--print-body", action="store_true",
                    help="print the record pull request body for --plan-file")
    ap.add_argument("--print-title", action="store_true",
                    help="print the record pull request title for --plan-file")
    ap.add_argument("--print-comment", action="store_true",
                    help="print the record-issue comment for --plan-file and --pr")
    ap.add_argument("--write-self-row", action="store_true",
                    help="write dev/programme/delivery/<--pr>.md for the open record "
                         "pull request, anchoring its number and carrying no "
                         "merge SHA")
    ap.add_argument("--automerge-check", action="store_true",
                    help="exit 0 only if --pr may merge with no review seat")
    ap.add_argument("--hold", action="store_true",
                    help="with --automerge-check: also refuse a failed "
                         "required check (may a beat leave the PR alone?)")
    ap.add_argument("--require-green", action="store_true",
                    help="with --automerge-check: exit 3 while a required "
                         "context, or `gate`, is not yet passed at the head")
    ap.add_argument("--replay-moved", action="store_true",
                    help="with --automerge-check: read pre-move row paths "
                         "through tests/layout.json (replay of old PRs)")
    ap.add_argument("--find-open", action="store_true",
                    help="print the open record pull request's number, or 0")
    ap.add_argument("--batch-due", action="store_true",
                    help=f"exit 0 when --plan-file is a batch for --event, "
                         f"{WAIT_RC} while it waits")
    ap.add_argument("--pitch-check", action="store_true",
                    help=f"exit {WAIT_RC} while a push beat's automerge waits "
                         "the pitch, over --merges-file at --root")
    ap.add_argument("--event", default="push",
                    help="the workflow event, for --batch-due and --pitch-check")
    ap.add_argument("--owner", default="tvofi")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--since", default="")
    ap.add_argument("--merges-file", default="")
    ap.add_argument("--plan-file", default="")
    ap.add_argument("--roster-ref", default="")
    ap.add_argument("--roster-file", default="")
    ap.add_argument("--roster-path", default="",
                    help="the roster at --roster-ref (default: the newest "
                         "dev/programme/rosters/wave-r<N>-groups.json there)")
    ap.add_argument("--root", default=".")
    ap.add_argument("--head", default="", help="the pushed head SHA")
    ap.add_argument("--base", default="", help="the main SHA the beat ran on")
    ap.add_argument("--pr", type=int, default=0,
                    help="the record pull request number, for --print-comment")
    ap.add_argument("--token-env", default="GH_TOKEN",
                    help="env var carrying the read token for --enumerate")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.automerge_check or args.find_open:
        token = __import__("os").environ.get(args.token_env, "")
        if not token:
            print(f"::error::${args.token_env} is not set", file=sys.stderr)
            return 2
        if args.find_open:
            print(find_open(args.repo, args.owner, token))
            return 0
        why = automerge_check(args.repo, args.pr, args.head, token, args.hold,
                              args.replay_moved, args.require_green)
        pending = [w for w in why if w.startswith("pending: ")]
        for w in why:
            word = "PENDING" if w in pending else "REFUSE"
            print(f"AUTOMERGE {word} #{args.pr}: {w}")
        if not why:
            print(f"AUTOMERGE OK #{args.pr} at {args.head or '(live head)'}")
        return automerge_rc(why)
    if args.write_self_row:
        if args.pr <= 0:
            print("::error::--write-self-row needs --pr", file=sys.stderr)
            return 2
        written = write_rows([self_row(args.pr)], Path(args.root))
        print("wrote: " + (" ".join(written) if written else "(nothing)"))
        return 0
    if args.enumerate_:
        token = __import__("os").environ.get(args.token_env, "")
        if not token:
            print(f"::error::${args.token_env} is not set; --enumerate "
                  "refuses (fail-closed: an unread window is not an empty "
                  "one)", file=sys.stderr)
            return 2
        merges = enumerate_merges(args.repo, args.since, token)
        print(json.dumps(merges, indent=2))
        return 0
    if args.plan:
        merges = json.loads(Path(args.merges_file).read_text())
        roster = _load_roster(args)
        plan = plan_merges(merges, Path(args.root), roster=roster,
                           self_disposing=delivery_status.self_disposing)
        print(json.dumps(plan[:BATCH_CEILING_ROWS], indent=2))
        return 0
    if args.batch_due:
        plan = json.loads(Path(args.plan_file).read_text())
        _, after = oldest_owed(Path(args.root), plan, time.time())
        why = batch_due(len(plan), after, args.event)
        print(f"BATCH {'DUE' if why else 'WAIT'}: "
              + (why or f"{len(plan)} row(s) below the floor of "
                 f"{BATCH_FLOOR_ROWS}, the oldest {after} commit(s) old "
                 f"(opens at {BATCH_AGE_COMMITS})"))
        return 0 if why else WAIT_RC
    if args.pitch_check:
        root, now = Path(args.root), time.time()
        merges = json.loads(Path(args.merges_file).read_text())
        records = [merge_age(root, str(m["merge_sha"]), now)[0] for m in merges
                   if m.get("head_ref") == RECORD_BRANCH and m.get("merge_sha")
                   and m.get("state") != "open"]
        records = [a for a in records if a is not None]
        plan = plan_merges(merges, root, self_disposing=delivery_status.self_disposing)
        age_s, after = oldest_owed(root, plan, now)
        why = pitch_wait(min(records) if records else None, age_s, after, args.event)
        print(f"PITCH {'WAIT: ' + why if why else 'CLEAR'}")
        return WAIT_RC if why else 0
    if args.apply:
        plan = json.loads(Path(args.plan_file).read_text())
        written = write_rows(plan, Path(args.root))
        print("wrote: " + (" ".join(written) if written else "(nothing)"))
        return 0
    if args.print_body:
        plan = json.loads(Path(args.plan_file).read_text())
        sys.stdout.write(pr_body(args.head, args.base, plan))
        return 0
    if args.print_title:
        plan = json.loads(Path(args.plan_file).read_text())
        print(pr_title(plan))
        return 0
    if args.print_comment:
        plan = json.loads(Path(args.plan_file).read_text())
        print(coord_comment(args.pr, plan))
        return 0
    if args.row_numbers:
        plan = json.loads(Path(args.plan_file).read_text())
        print(" ".join(str(r["number"]) for r in plan))
        return 0
    ap.print_usage()
    return 2


if __name__ == "__main__":
    sys.exit(main())
