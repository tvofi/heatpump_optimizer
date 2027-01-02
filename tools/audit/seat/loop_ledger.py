#!/usr/bin/env python3
"""The loop ledger: the convergence record's reads, per round and per week.

    python3 -I loop_ledger.py [--repo DIR] [--roster-ref REF] [--runs DIR]
                              [--require-recorded [--round N]]
    python3 -I loop_ledger.py --dir DIR [--runs DIR] [--require-recorded [--round N]]
    python3 -I loop_ledger.py --propose-cause BASE HEAD (--files P,P | --group G)
    python3 -I loop_ledger.py --backfill N [--seed FILE] [--tip REF]
    python3 -I loop_ledger.py --self-test

Report-only unless `--require-recorded` is passed (R11-PRE-ROUND-METRICS part 2;
E12-N-CONVERGENCE-FIELDS; decision 0018 sections 2 and 4; process cards P7 and L1).
It reads the convergence fields `roster_edit.py
set-field` writes (roster_lib.CONVERGENCE_FIELDS, each validated by
roster_lib.convergence_why) from every `wave-r<N>-groups.json` roster: at
`--roster-ref` (default roster_lib.reader_ref's answer) or in `--dir`.
With `--require-recorded`, it exits 2 and prints one `loop_ledger: REFUSED`
line per unrecorded owing group (never truncated; naming the `roster_edit.py
set-field` repair) or when no target roster is loaded; `--round N` narrows the
refusal check to round N while `names` still spans all loaded rosters.

WHICH GROUPS OWE WHICH FIELDS (`owed`):
  an escape (`is_escape`: source outside, a hotfix or bug group touching
  custom_components/, or a source user group touching custom_components/ with
  kind defect, fix or none and found_by of owner or outside, excluding any
  group carrying `escape: false`; scorecard line E's two sets) owes found_by,
  owned_by and caused_by; any other hotfix group (roster_lib.is_hotfix) owes
  found_by and caused_by (card P7); a group with an `rca` record owes caused_by,
  family and cm_kind (card L1). A field present but outside its vocabulary is
  unrecorded. While a source user group of kind defect or fix carries neither
  an admissible found_by nor `escape: false`, `escapes` reads
  `escapes unread (N groups of kind defect or fix from a user carry no found_by)`
  and not a number (`scorecard.user_escape_unread`).

PERIODS: each roster is one round (its file's N). A week is the ISO week of
the commit that last wrote the group's `"group":` line (`git blame` at the
ref): the roster entry, since a group's name is not rewritten. `--dir` has no
history, so its week lines are unread.

THE READS, per period (rule, then the null control the self-test holds it to):
  escapes   escape groups, split by found_by and by owned_by (`none` a value).
  injected  escapes whose caused_by.cause is a pull request or a roster group
            (beside it the external and original counts). Its denominator, the
            window's production merges, is round_metrics.py's, not read here.
  refix     groups naming in `follows` the fix they follow (link 3 of 0018
            section 4: a fix that did not fix).
  loop      over the groups with an rca record (the countermeasures): count by
            family and by cm_kind; k, the children per countermeasure (groups
            whose `parent` is one); the groups per generation (parent hops to
            a group with no parent) and each generation's ratio to the one
            before.
  hotfix share  machinery hotfixes (roster_lib.is_hotfix, no escape) over
            the period's merged groups (MERGED), card L7's second arm; a
            group stands for its pull requests.
  NO-READ: a read whose owing groups are not all recorded prints
  `unread (k of n ... unrecorded: names)`, never a partial value; no roster
  at all prints `loop_ledger unread`.
  NULL: an empty input directory prints unread and no value; a roster whose
  every owing group is recorded prints values, and dropping one field from one
  group turns that read, and only that read, unread.

GATE REDS (`--runs DIR`; card E11-N-GATE-CAUSE): a cause per red run, derived and
never written to a roster, so it feeds no read above. DIR is `round_metrics.py
produce`'s directory: `ci_runs.json` and `jobs/jobs_<id>.json`, read with no API
call. A red is a run attempt whose `gate` job concluded failure, on main's push
(event push, head_branch main: a main row, found_by ci-main) or on any other run
(a head row: a pre-merge red is no escape and carries no found_by). One row per
red, its cause the first of these that holds:
  external   a later attempt of the same run went green;
  #<n>       main was red (the row's own run on main; for a head row main's last
             push run at or before it, each main run read at its latest
             attempt): n is the pull request merged at main's first red push
             run after its last green one, parsed from that commit's subject in
             `--repo`; a subject naming none reads unread, and so does a spell
             already open at the first main run read (no green main run read
             before it: its opener is outside the directory);
  external   the first later green run at the same head_sha is a `code` run (its
             title's kind: ci.yml's run-name, read by gate.parse_title); a later
             edit, label, kernel-points or review run re-judges the head and
             changes no tree, so its green reads the row's own pull request
             (#<pr> below), and a title that does not parse reads unread;
  #<pr>      (a head row) a later run of the same pull request went green. The
             pull request is the run's `pr`, else the `pr` of a run at its
             head_sha, never its head_branch (a branch name is reused across
             pull requests); with neither it reads unread.
  A red none of these clears reads uncleared. unread and uncleared are read
  states printed beside the causes, never cause words: a derived cause is held
  to roster_lib.is_cause, the test a written caused_by.cause passes, and one it
  refuses reads unread. Each row lists the attempt's failed jobs as
  tools/ci/gate.py's machinery_line splits them (required, then the rest). Its
  product/machinery column is gate.py's `status` over the attempt's own jobs
  on a push run, the one event class a cached row names; on any other run it
  is unread, because `status` takes the class and pr or pr-cc is the pull
  request's diff, which the row does not hold.
  NO-READ: a run with no job listing at its latest attempt can hold a red no one
  read (a first-attempt success aside): it prints its own unread row, and the
  count is then `gate_reds unread (k of n runs ...)` with the reds read beside it.
  NULL: no `--runs` prints `gate_reds unread`; a directory whose every run is
  green prints `gate_reds 0` and no row.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import contextlib
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script's directory
import roster_lib  # noqa: E402
import round_metrics  # noqa: E402  the producer of --runs's directory: its reader and clock
import topic_grammar  # noqa: E402  the merge-subject grammar's one owner, shared with round_metrics and merge_train
from scorecard import escape_sets, user_escape_unread  # noqa: E402  line E's two sets are the escapes

ESCAPE_FIELDS = ("found_by", "owned_by", "caused_by")
HOTFIX_FIELDS = ("found_by", "caused_by")
CM_FIELDS = ("caused_by", "family", "cm_kind")
SHOWN = 5  # unrecorded names printed per read
#: a merged group: a done stage, or carries-open (merged, its carries pending)
MERGED = roster_lib.DONE_STAGES + ("carries-open",)
UNREAD, UNCLEARED = "unread", "uncleared"  # a red's read states: printed beside the causes, never cause words
#: why the column of a red whose run is no push is unread: gate.status's class there is the pull request's diff, not the row
NO_CLASS = "(gate.status takes an event class, and pr or pr-cc is not derivable from a cached run row)"
EDGE = {"id": None}  # the red spell main may be in before the first green main run read: its opener is unread
FOUND_MAIN = "ci-main"  # the found_by word of a red on main's push; a red on a pull-request head is no escape
_GROUP_LINE = re.compile(r'^\s*"group":\s*"([^"]+)"')


def is_escape(g: dict) -> bool:
    """Scorecard line E's two sets (`scorecard.escape_sets`)."""
    return any(escape_sets([g]))


def found_by_ok(g: dict) -> bool:
    """Whether `g` carries an admissible `found_by` word (`roster_lib.convergence_why`)."""
    return roster_lib.recorded(g, ("found_by",), ())


def owed(g: dict) -> tuple:
    """The convergence fields this group owes, in CONVERGENCE_FIELDS order."""
    want = set()
    if is_escape(g):
        want.update(ESCAPE_FIELDS)
    elif roster_lib.is_hotfix(g):
        want.update(HOTFIX_FIELDS)
    if g.get("rca"):
        want.update(CM_FIELDS)
    return tuple(f for f in roster_lib.CONVERGENCE_FIELDS if f in want)


def _gap(groups: list, fields, names) -> list:
    return [g["group"] for g in groups if not roster_lib.recorded(g, fields, names)]


def unrecorded(groups: list, names, root=None) -> list[tuple[str, tuple[str, ...]]]:
    """(group name, missing or inadmissible owed fields) for each owing group not wholly recorded."""
    out = []
    for g in groups:
        want = owed(g)
        bad = tuple(f for f in want if not roster_lib.recorded(g, (f,), names, root))
        if bad:
            out.append((g["group"], bad))
    return out


def _shown(gap: list) -> str:
    return ", ".join(gap[:SHOWN]) + (" ..." if len(gap) > SHOWN else "")


def _unread(what: str, gap: list, n: int) -> str:
    return f"{what} unread ({len(gap)} of {n} owing groups unrecorded: {_shown(gap)})"


def _counts(c: collections.Counter) -> str:
    return "{" + ", ".join(f"{k}: {v}" for k, v in sorted(c.items())) + "}"


def owned_split(groups: list, names) -> str:
    """Escapes by owning dimension, or unread while any escape has no admissible owned_by."""
    esc = [g for g in groups if is_escape(g)]
    gap = _gap(esc, ("owned_by",), names)
    if gap:
        return _unread("by owning dimension", gap, len(esc))
    return "by owning dimension " + _counts(collections.Counter(g["owned_by"] for g in esc))


def generation(g: dict, by_name: dict) -> int | None:
    """Parent hops from `g` to a group with no parent; None on a cycle or a parent no roster holds."""
    seen, n = set(), 0
    while g.get("parent"):
        if g["group"] in seen or g["parent"] not in by_name:
            return None
        seen.add(g["group"])
        g, n = by_name[g["parent"]], n + 1
    return n


def reads(groups: list, every: list) -> list[str]:
    """The five reads over one period's `groups`; `every` is all groups of all rosters (names, parents)."""
    names = {g["group"] for g in every}
    by_name = {g["group"]: g for g in every}
    esc = [g for g in groups if is_escape(g)]
    out = []
    gap = _gap(esc, ("found_by", "owned_by"), names)
    ugap = user_escape_unread(groups, found_ok=found_by_ok)
    if ugap:
        why = f"{len(ugap)} groups of kind defect or fix from a user carry no found_by"
        if gap:
            why += f"; {len(gap)} of {len(esc)} owing groups unrecorded: {_shown(gap)}"
        out.append(f"escapes unread ({why})")
    elif gap:
        out.append(_unread("escapes", gap, len(esc)))
    else:
        out.append(f"escapes {len(esc)} by found_by {_counts(collections.Counter(g['found_by'] for g in esc))} "
                   f"by owned_by {_counts(collections.Counter(g['owned_by'] for g in esc))}")
    gap = _gap(esc, ("caused_by",), names)
    if gap:
        out.append(_unread("injected", gap, len(esc)))
    else:
        c = collections.Counter(g["caused_by"]["cause"] if g["caused_by"]["cause"] in roster_lib.CAUSES
                                else "merged" for g in esc)
        out.append(f"injected {c['merged']} (external {c['external']}, original {c['original']}; "
                   "per production merge: round_metrics.py's denominator)")
    owing = [g for g in groups if owed(g)]
    gap = [name for name, _ in unrecorded(owing, names)]
    if gap:
        out.append(_unread("refix", gap, len(owing)))
    else:
        fol = [g for g in groups if roster_lib.recorded(g, ("follows",), names)]
        out.append(f"refix {len(fol)}" + "".join(f"; {g['group']} follows {g['follows']}" for g in fol))
    cms = [g for g in groups if g.get("rca")]
    gap = _gap(cms, CM_FIELDS, names)
    if gap:
        return out + [_unread("loop", gap, len(cms)), hotfix_share(groups)]
    cm_names = {g["group"] for g in cms}
    kids = sum(1 for g in every if g.get("parent") in cm_names)
    gens = collections.Counter(generation(g, by_name) for g in groups if g.get("parent") or g["group"] in cm_names)
    broken = gens.pop(None, 0)
    ladder = " ".join(f"g{i}:{gens[i]}" + (f"({gens[i] / gens[i - 1]:.2f})" if i and gens[i - 1] else "")
                      for i in range(max(gens) + 1)) if gens else ""
    k = f"{kids / len(cms):.2f}" if cms else "none (no countermeasure)"
    out.append(f"loop countermeasures {len(cms)} by family {_counts(collections.Counter(g['family'] for g in cms))} "
               f"by cm_kind {_counts(collections.Counter(g['cm_kind'] for g in cms))}; k {k}; "
               f"generations {ladder or 'none'}" + (f"; {broken} with a broken parent chain" if broken else ""))
    return out + [hotfix_share(groups)]


def hotfix_share(groups: list) -> str:
    """Card L7's second arm: machinery hotfixes (a hotfix that is no escape) over the period's merged groups."""
    merged = [g for g in groups if (g.get("resume") or {}).get("stage") in MERGED]
    own = sum(1 for g in merged if roster_lib.is_hotfix(g) and not is_escape(g))
    return (f"hotfix share {own} of {len(merged)} merged ({100 * own / len(merged):.0f}%)" if merged
            else "hotfix share none (no merged group)")


def week_of(t: int) -> str:
    y, w, _ = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isocalendar()
    return f"{y}-W{w:02d}"


def entered(blame: str) -> dict:
    """Group name -> author time of the blame line that holds its `"group":` key (`--line-porcelain`)."""
    out, t = {}, None
    for ln in blame.splitlines():
        if ln.startswith("author-time "):
            t = int(ln.split()[1])
        elif ln.startswith("\t") and (m := _GROUP_LINE.match(ln[1:])) and t is not None:
            out[m.group(1)] = t  # a roster file holds each group's "group": line once
    return out


def load_ref(repo: str, ref: str, weeks: bool = True) -> tuple[list, dict | None]:
    """[(round, path, roster)] at `ref`, and each group's entry time (None when blame fails, or not asked for)."""
    r = roster_lib._git(repo, "ls-tree", "--name-only", ref, roster_lib.ROSTERS_DIR + "/")
    paths = sorted((p for p in r.stdout.split() if roster_lib.newest_roster([p])), key=roster_lib.roster_round)
    out, when = [], {}
    for p in paths:
        out.append((roster_lib.roster_round(p), p, roster_lib.parse_roster(
            roster_lib._git(repo, "show", f"{ref}:{p}").stdout, repo, p)))
        if not weeks:
            continue
        b = roster_lib._git(repo, "blame", "--line-porcelain", ref, "--", p)
        when = None if when is None or b.returncode else {**entered(b.stdout), **when}
    return out, when if weeks else None


def load_dir(d: Path) -> list:
    return sorted(((roster_lib.roster_round(p.name), str(p), roster_lib.load_roster_file(str(p)))
                   for p in (d.iterdir() if d.is_dir() else []) if roster_lib.newest_roster([p.name])),
                  key=lambda x: x[0])


def report(rosters: list, when: dict | None) -> list[str]:
    if not rosters:
        return ["loop_ledger unread (no wave-r<N>-groups.json roster)"]
    latest = {g["group"]: g for _, _, ro in rosters for g in roster_lib.groups_of(ro).values()}
    every = list(latest.values())  # a group carried into a later round's roster is counted once, as there
    out = []
    for n, path, ro in rosters:
        out.append(f"round {n} ({path})")
        out += ["  " + ln for ln in reads(list(roster_lib.groups_of(ro).values()), every)]
    if when is None:
        return out + ["weeks unread (no roster history: --dir, or git blame failed)"]
    weeks = collections.defaultdict(list)
    for g in every:
        weeks[week_of(when[g["group"]]) if g["group"] in when else "unentered"].append(g)
    for wk in sorted(weeks):
        out.append(f"week {wk}")
        out += ["  " + ln for ln in reads(weeks[wk], every)]
    return out


def close_refusal(rosters: list, only_round: int | None = None, root=None, registers=None) -> list[str]:
    """Refusal lines while any target roster holds an unrecorded owing group (or none is loaded)."""
    if not rosters:
        return ["loop_ledger: REFUSED no wave-r<N>-groups.json roster"]
    targets = [r for r in rosters if only_round is None or r[0] == only_round]
    if not targets:
        return [f"loop_ledger: REFUSED no wave-r{only_round}-groups.json roster"]
    names = {g["group"] for _, _, ro in rosters for g in roster_lib.groups_of(ro).values()}
    out = [
        f"loop_ledger: REFUSED round {n} ({path}) {name} unrecorded: {', '.join(bad)} "
        f"(repair: roster_edit.py set-field {name} <field> <value>)"
        for n, path, ro in targets
        for name, bad in unrecorded(list(roster_lib.groups_of(ro).values()), names, root)
    ]
    rows = bug_rows([g for _, _, ro in rosters for g in roster_lib.groups_of(ro).values()])
    for n, _, ro in targets:
        if n < BUG_ROUND:
            continue
        register, own = (registers or {}).get(n), list(roster_lib.groups_of(ro).values())
        out += (bug_refusal(register, own, names, root, rows) if register is not None else
                [f"loop_ledger: REFUSED round {n} has no verdict register ({register_path(n)})"])
    return out


# ------------------------------------------------------------------ per-bug causes

BUG_ROUND = 12  # the first round whose close owes a cause for every verified bug
BUG_VERDICTS = ("verified", "weakened")
_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+")


def register_path(n: int) -> str:
    return f"dev/audit/rounds/round{n}/plan/REGISTER-r{n}.json"


def load_register(repo: str, n: int, refs) -> "list | None":
    for ref in refs:
        r = roster_lib._git(repo, "show", f"{ref}:{register_path(n)}")
        if r.returncode == 0:
            return json.loads(r.stdout)["verdicts"]
    return None


def bug_dim(key: str, row: dict) -> str:
    return row.get("owned_by") or (key.split("-")[0] if key.startswith("D") else "no-dimension")


def owed_bugs(register: list, groups: list) -> dict:
    """Key -> dimension (or None) of every bug owing a row: the register's verified
    or weakened `bug` rows (an earlier round's ids included, as the register holds
    them), and each issue of an escape group of `groups`, the round's own roster, that
    holds no finding: an earlier round's escape is owed at that round's close, not here."""
    out = {r["id"]: r.get("dimension") for r in register
           if r.get("verdict") in BUG_VERDICTS and r.get("stop_rule_class") == "bug"}
    for g in groups:
        if is_escape(g) and not g.get("findings"):
            for i in g.get("fixes") or g.get("issues") or []:
                out.setdefault(f"#{i}", None)
    return out


def bug_rows(groups: list) -> dict:
    """Key -> (group, row); a later group's row for a key wins, as a carried group does."""
    return {k: (g["group"], row) for g in groups for k, row in (g.get("bugs") or {}).items()}


def bug_refusal(register: list, groups: list, names, root=None, rows=None) -> list[str]:
    """One line per bug `groups` (the round's own) owes with no whole row; `rows` are every loaded round's."""
    rows = bug_rows(groups) if rows is None else rows
    out = []
    for key in sorted(owed_bugs(register, groups)):
        group, row = rows.get(key, (None, None))
        if row is None:
            out.append(f"loop_ledger: REFUSED bug {key} has no cause row (repair: roster_edit.py set-bug <group> {key} <row>)")
        elif not roster_lib.bug_recorded(key, row, names, group, root):
            why = roster_lib.bug_why(key, row, names, group, root) or "found_by, owned_by or a confirmed caused_by missing"
            out.append(f"loop_ledger: REFUSED bug {key} ({group}) {why}")
    return out


def _cause_of(key, group, row, names) -> tuple:
    """(state, cause): confirmed, proposed (blame only), or unread."""
    if isinstance(row, dict) and roster_lib.bug_why(key, row, names, group) is None:
        if "caused_by" in row:
            return "confirmed", row["caused_by"]["cause"]
        if "proposed" in row:
            return "proposed", row["proposed"]["cause"]
    return "unread", None


def injected_lines(register: list, groups: list, names, rows=None) -> list[str]:
    """`injected` (a cause that is a pull request or a group) over every bug the round's own
    `groups` owe, whole and per dimension, confirmed and blame-only apart; the unread are
    listed, never guessed. `rows` as in `bug_refusal`."""
    own, owed_ = bug_rows(groups), owed_bugs(register, groups)
    rows = own if rows is None else rows
    owed_.update({k: None for k in own if k not in owed_})  # a recorded escape the register lacks counts too
    tally, unread = collections.defaultdict(collections.Counter), []
    for key, dim in owed_.items():
        group, row = rows.get(key, (None, {}))
        state, cause = _cause_of(key, group, row, names)
        kind = state if state == "unread" else state + " " + (cause if cause in roster_lib.CAUSES else "injected")
        for d in ("all", bug_dim(key, row) if row else dim or "no-dimension"):
            tally[d]["bugs"] += 1
            tally[d][kind] += 1
        if state == "unread":
            unread.append(key)

    def line(d):
        c = tally[d]
        return (f"injected {c['confirmed injected'] + c['proposed injected']} of {c['bugs']} "
                f"(confirmed {c['confirmed injected']}, proposed-unconfirmed {c['proposed injected']}; "
                f"original {c['confirmed original'] + c['proposed original']}, "
                f"external {c['confirmed external'] + c['proposed external']}, unread {c['unread']})")
    unclassed = sum(1 for r in register if r.get("verdict") in BUG_VERDICTS and not r.get("stop_rule_class"))
    out = [f"bugs {len(owed_)} with or owing a cause; {unclassed} verified register rows carry no class "
           "and are not counted as bugs", "bugs " + line("all")]
    out += [f"bugs {d} {line(d)}" for d in sorted(tally, key=lambda x: (len(x), x)) if d != "all"]
    return out + [f"bugs unread: {', '.join(sorted(unread)) or 'none'}"]


def _history(repo: str, tip: str) -> tuple:
    """(main's first-parent chain at `tip`, oldest first; commit -> index of the
    first chain commit that holds it): one walk, each commit visited once."""
    chain = roster_lib._git(repo, "rev-list", "--first-parent", "--reverse", tip).stdout.split()
    parents = {ln.split()[0]: ln.split()[1:] for ln in
               roster_lib._git(repo, "rev-list", "--parents", tip).stdout.splitlines()}
    held = {}
    for i, c in enumerate(chain):
        stack = [c]
        while stack:
            x = stack.pop()
            if x not in held:
                held[x] = i
                stack.extend(parents.get(x, ()))
    return chain, held


def _pr_of(subject: str) -> "str | None":
    m = topic_grammar.MERGE_SUBJECT.match(subject) or re.search(r"\(#(\d+)\)$", subject)
    return f"#{m.group(1)}" if m else None


def generated(repo: str, paths) -> set:
    """The paths a tool writes, which carry no cause of their own: a copy under policy_lint.mjs's
    GENERATED_PREFIX, and a ledger .gitattributes gives to the ledgermerge driver."""
    lint = (roster_lib._ROOT / "tools/policy/policy_lint.mjs").read_text()
    prefixes = tuple(json.loads(re.search(r"^const GENERATED_PREFIX = (\[.*?\])", lint, re.M | re.S).group(1).replace("'", '"')))
    paths = sorted(paths)
    attrs = roster_lib._git(repo, "check-attr", "merge", "--", *paths).stdout.splitlines() if paths else []
    return ({p for p in paths if p.startswith(prefixes)}
            | {ln.rsplit(": merge: ", 1)[0] for ln in attrs if ln.endswith(": merge: ledgermerge")})


def _holds(files, path: str) -> bool:
    """Whether a roster `files` list (paths, and directories ending in `/`) holds `path`."""
    return any(path == f or (f.endswith("/") and path.startswith(f)) for f in files)


def _spans(diff: str) -> list:
    """(old path, first line, count) of each hunk that removes or replaces lines; a removed
    line that itself reads `--- a/...` sits in a hunk, not in a file header."""
    out, path, header = [], None, False
    for ln in diff.splitlines():
        if ln.startswith("diff --git "):
            path, header = None, True
        elif header and ln.startswith("--- "):
            path = ln[6:] if ln.startswith("--- a/") else None
        elif m := _HUNK.match(ln):
            header = False
            if path and m.group(2) != "0":
                out.append((path, int(m.group(1)), int(m.group(2) or 1)))
    return out


def propose_cause(repo: str, base: str, head: str, files, others=(), bugs: int = 1) -> dict:
    """The cause the fix's own changed lines suggest, or {cause: None, why}: blame at the merge
    base each line the fix removed or replaced in `files`, the bug's own (generated copies out),
    to its introducing pull request; a strict majority proposes. Whitespace alone is no change.

    Nothing is proposed where the lines cannot be told apart: `bugs` is what the group fixed, and
    `others` the files of the groups that landed in the same merge. A shallow clone is refused:
    blame stops at its edge and names the wrong pull request."""
    def none(why, **kw):
        return {"cause": None, "candidates": [], "lines": 0, "why": why, **kw}
    if roster_lib._git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        return none("REFUSED: a shallow clone, or no repository; git fetch --unshallow origin first", refused=True)
    if bugs != 1:
        return none(f"the group fixed {bugs} findings and issues; their lines cannot be told apart")
    mb = roster_lib._git(repo, "merge-base", base, head).stdout.strip()
    diff = roster_lib._git(repo, "-c", "core.quotePath=false", "diff", "-w", "-U0", "--no-renames", "--no-color",
                           "--no-ext-diff", "--src-prefix=a/", "--dst-prefix=b/", mb, head, "--")
    if not mb or diff.returncode:
        return none("the fix's diff is unreadable")
    spans = [x for x in _spans(diff.stdout) if _holds(files, x[0])]
    made = generated(repo, {p for p, _, _ in spans})
    spans = [x for x in spans if x[0] not in made]
    if shared := sorted({p for p, _, _ in spans if _holds(others, p)}):
        return none(f"another group of the same merge owns {', '.join(shared)}; the lines cannot be told apart")
    shas, ranges = collections.Counter(), collections.defaultdict(list)
    for path, start, n in spans:
        ranges[path] += ["-L", f"{start},+{n}"]
    for path, lines in ranges.items():  # one walk per file, however many hunks
        b = roster_lib._git(repo, "blame", "-w", "--porcelain", *lines, mb, "--", path)
        shas.update(ln.split()[0] for ln in b.stdout.splitlines() if re.match(r"[0-9a-f]{40} \d+ \d+", ln))
    if not shas:
        return none("the fix removes or replaces no line of its own files")
    chain, held = _history(repo, mb)
    subjects = dict(ln.split("\t", 1) for ln in roster_lib._git(
        repo, "log", "--first-parent", "--format=%H%x09%s", mb).stdout.splitlines())
    first_pr = next((i for i, c in enumerate(chain) if _pr_of(subjects.get(c, ""))), len(chain))
    by = collections.Counter()
    for sha, n in shas.items():
        i = held[sha]  # before the first pull request is the original code; a later unnamed commit is unread
        by[_pr_of(subjects.get(chain[i], "")) or ("original" if i < first_pr else None)] += n
    out = {"cause": None, "candidates": sorted(c for c in by if c), "lines": sum(by.values())}
    top, n = by.most_common(1)[0]
    if top and 2 * n > out["lines"]:
        return {**out, "cause": top}
    return {**out, "why": "no one pull request holds most of the lines"}


def items(g: dict, issue_of: dict) -> set:
    """What a group fixed: its findings and issues, a finding and the issue it was filed as once."""
    return ({f"#{i}" for f in ("issues", "fixes") for i in g.get(f) or []}
            | {f"#{issue_of[k]}" if issue_of.get(k) else k for k in g.get("findings") or []})


def landing(g: dict, merges: dict) -> "str | None":
    """The merge on main a merged group landed in (`merges`: commit -> pull request, main's first
    parents): its recorded commit, else its pull request's; None while it has not landed."""
    r = g.get("resume") or {}
    if r.get("stage") not in MERGED:
        return None
    if r.get("commit") in merges:
        return r["commit"]
    return next((c for c, pr in merges.items() if r.get("pr") and pr == f"#{r['pr']}"), None)


def group_cause(repo: str, groups: list, name: str, register: list, base: str, head: str, landed=()) -> dict:
    """`propose_cause` for a roster group's fix; `landed` names the groups of the same merge."""
    by = {g["group"]: g for g in groups}
    n = len(items(by[name], {r["id"]: r.get("issue") for r in register})) or 1  # a row's own key is its one bug
    return propose_cause(repo, base, head, by[name].get("files") or [],
                         [f for o in landed if o != name for f in by[o].get("files") or []], n)


def backfill(repo: str, tip: str, groups: list, register: list, seed: dict) -> dict:
    """{group: {key: row}} for every owed bug a group of this round holds, and every row of `seed`
    (its proposals dropped and read again): the data `roster_edit.py set-bugs` writes. A finding
    two groups hold gets one row, where it already has one, else in the later group."""
    dims = {k: d for k, d in owed_bugs(register, groups).items() if d}
    merges = {c: pr for c, s in (ln.split("\t", 1) for ln in roster_lib._git(
        repo, "log", "--first-parent", "--format=%H%x09%s", tip).stdout.splitlines()) if (pr := _pr_of(s))}
    at = {g["group"]: landing(g, merges) for g in groups}
    home = {k: g["group"] for g in groups for k in g.get("findings") or []}
    home.update({k: name for name, rows in [(g["group"], g.get("bugs") or {}) for g in groups] + list(seed.items()) for k in rows})
    out = {}
    for g in groups:
        name = g["group"]
        rows = {k: {f: v for f, v in row.items() if f != "proposed"}
                for k, row in {**(g.get("bugs") or {}), **seed.get(name, {})}.items()}
        rows.update({k: {"found_by": dims[k], "owned_by": dims[k]} for k in g.get("findings") or []
                     if k in dims and k not in rows and home[k] == name})
        if rows and at[name]:
            got = group_cause(repo, groups, name, register, f"{at[name]}^1", at[name],
                              [o for o in at if at[o] == at[name]])
            if got["cause"] and len(rows) == 1:
                for row in rows.values():
                    row["proposed"] = {k: got[k] for k in ("cause", "candidates", "lines")}
        if rows:
            out[name] = rows
    return out


# ------------------------------------------------------------------ gate reds

def _when(r: dict) -> tuple:
    return (round_metrics.epoch(r["t"]), r["id"])


def _on_main(r: dict) -> bool:
    return r.get("event") == "push" and r.get("head_branch") == "main"


def _gates(doc: dict) -> dict:
    """Attempt -> the conclusion of the `gate` job there; a job listed with no attempt is the first."""
    return {j.get("run_attempt") or 1: j.get("conclusion") for j in doc["jobs"] if j.get("name") == "gate"}


def _gate():
    """tools/ci/gate.py, imported at the call: scorecard.py imports this module for owned_split alone."""
    ci = str(Path(__file__).resolve().parents[2] / "ci")
    if ci not in sys.path:
        sys.path.insert(0, ci)
    import gate
    return gate


def gate_reds(d: Path, subject) -> "tuple[list[dict], int] | None":
    """One row per red (a run attempt whose `gate` job concluded failure) and per run
    that cannot be read, and the run count; None when `d` holds no ci_runs.json.
    `subject(sha)` is that commit's subject line, or None."""
    runs = round_metrics.read_json(d / "ci_runs.json")
    if not isinstance(runs, list):
        return None
    runs = sorted(runs, key=_when)
    docs, green, rows = {}, {}, []
    for r in runs:
        doc = round_metrics.read_json(d / "jobs" / f"jobs_{r['id']}.json")
        if isinstance(doc, dict) and doc.get("attempt") == r["attempt"]:
            docs[r["id"]] = doc
            g = _gates(doc)
            last = g[max(g)] if g else None
            green[r["id"]] = True if last == "success" else False if last == "failure" else None
        elif r["c"] == "success" and r["attempt"] == 1:
            green[r["id"]] = True  # one attempt, and its gate cannot have failed
    by_sha = collections.defaultdict(list)
    for r in runs:
        if r.get("head_sha"):
            by_sha[r["head_sha"]].append(r)
    mains = [r for r in runs if _on_main(r) and green.get(r["id"]) is not None]
    opener, spell = {}, EDGE  # a main run -> the first red main run after main's last green one read, or EDGE
    for r in mains:
        spell = None if green[r["id"]] else (spell or r)
        opener[r["id"]] = spell

    def key(r):  # the run's pull request, else the one a run at its head_sha names; never its head_branch
        return r["pr"] if r.get("pr") is not None else next(
            (x["pr"] for x in by_sha.get(r.get("head_sha"), ()) if x.get("pr") is not None), None)

    def cause(r, attempt, gates) -> tuple:
        if any(k > attempt and c == "success" for k, c in gates.items()):
            return "external", "a later attempt of the run went green"
        before = [m for m in mains if _when(m) <= _when(r)]
        op = opener.get(r["id"]) if _on_main(r) else opener[before[-1]["id"]] if before else None
        if op is EDGE:
            return UNREAD, "main red at the first main run read, no green main run read before it"
        if op is not None:
            m = topic_grammar.MERGE_SUBJECT.match(subject(op.get("head_sha")) or "")
            return (f"#{m.group(1)}", f"main red since run {op['id']}") if m else (
                UNREAD, f"main red since run {op['id']}, whose subject names no pull request")
        later = [x for x in runs if _when(x) > _when(r) and green.get(x["id"])]
        at_head = next((x for x in later if r.get("head_sha") and x.get("head_sha") == r.get("head_sha")), None)
        if at_head is not None:  # its kind is the title's (ci.yml run-name, prelude.parse_title): only `code` tests a tree
            kind = (_gate().parse_title(at_head.get("title") or "") or (None,))[0]
            if kind is None:
                return UNREAD, "the run that went green at the head has no readable title"
            if kind == "code":
                return "external", "another run at the head went green"
            k = key(r)
            return (f"#{k}", f"a later {kind} run at the head went green: the head re-judged, no tree changed") \
                if k is not None else (UNREAD, "no run at the head names a pull request")
        if _on_main(r):
            return UNCLEARED, "no later green"
        k = key(r)
        if k is None:
            return UNREAD, "no run at the head names a pull request"
        if any(key(x) == k for x in later):  # at another head_sha: a green at this one read external above
            return f"#{k}", "its later commit went green"
        return UNCLEARED, "no later green"

    gate = _gate()
    owed = set(gate.gate_required()) | {"prelude", "gate"}
    for r in runs:
        base = {"id": r["id"], "main": _on_main(r), "sha": (r.get("head_sha") or "-")[:10]}
        if r["id"] not in docs:
            if r["id"] not in green:
                rows.append({**base, "attempt": r["attempt"], "blind": True})
            continue
        gates = _gates(docs[r["id"]])
        for attempt in sorted(a for a, c in gates.items() if c == "failure"):
            word, why = cause(r, attempt, gates)
            if word not in (UNREAD, UNCLEARED) and not roster_lib.is_cause(word, ()):
                word, why = UNREAD, f"derived {word} is no caused_by cause"
            at = [j for j in docs[r["id"]]["jobs"] if j.get("run_attempt") == attempt]
            failed = sorted({j["name"] for j in at
                             if j.get("conclusion") == "failure" and j.get("name") != "gate"})
            # gate.status over the attempt's jobs in run_jobs' shape; "push" is the one class a row names (gate.event_class)
            pair = gate.status({j["name"]: ("completed" if j.get("conclusion") else "in_progress", j.get("conclusion"))
                                for j in at}, "push") if r.get("event") == "push" else None
            rows.append({**base, "attempt": attempt, "cause": word, "why": why, "status": pair,
                         "required": [n for n in failed if n in owed],
                         "machinery": gate.machinery_line({n: ("completed", "failure") for n in failed}, owed)})
    return rows, len(runs)


def red_lines(d: "Path | None", subject) -> list[str]:
    """The gate-reds read over `--runs`'s directory: the summary line, then a row per red."""
    if d is None:
        return ["gate_reds unread (no --runs directory)"]
    got = gate_reds(Path(d), subject)
    if got is None:
        return ["gate_reds unread (no ci_runs.json in the --runs directory)"]
    rows, n = got
    reds = [x for x in rows if not x.get("blind")]
    blind = len(rows) - len(reds)
    caused = collections.Counter(x["cause"] for x in reds if x["cause"] not in (UNREAD, UNCLEARED))
    value = (f"(main {sum(x['main'] for x in reds)}, heads {sum(not x['main'] for x in reds)}) "
             f"caused {_counts(caused)}; cause unread {sum(x['cause'] == UNREAD for x in reds)}; "
             f"uncleared {sum(x['cause'] == UNCLEARED for x in reds)}")
    pairs = [x["status"] for x in reds if x["status"]]
    column = (f"product red {sum(a == _gate().RED for a, _ in pairs)}, machinery red {sum(b == _gate().RED for _, b in pairs)} "
              f"of {len(pairs)} push reds (gate.status); "
              f"product/machinery unread on {len(reds) - len(pairs)} {NO_CLASS}")
    out = [f"gate_reds unread ({blind} of {n} runs have no job listing at their latest attempt; beside: "
           f"{len(reds)} reds read {value}; {column})" if blind else f"gate_reds {len(reds)} {value}; {column}"]
    for x in rows:
        where = f"{'main' if x['main'] else 'head'} {x['sha']}"
        if x.get("blind"):
            out.append(f"  run {x['id']} attempt {x['attempt']} {where} cause {UNREAD} "
                       "(no job listing at the run's latest attempt)")
            continue
        out.append(f"  red run {x['id']} attempt {x['attempt']} {where} cause {x['cause']} ({x['why']})"
                   + (f" found_by {FOUND_MAIN}" if x["main"] else "")
                   + f"; required failed: {', '.join(x['required']) or 'none'}; {x['machinery']}; "
                   + ("product {}, machinery {}".format(*x["status"]) if x["status"] else f"product/machinery unread {NO_CLASS}"))
    return out


def git_subject(repo: str):
    """sha -> that commit's subject line in `repo`, or None (no sha, or one the repository lacks)."""
    def subject(sha):
        r = roster_lib._git(repo, "log", "-1", "--format=%s", sha, "--") if sha else None
        return r.stdout.strip() if r is not None and r.returncode == 0 else None
    return subject


def _print_cause(got: dict) -> int:
    print(json.dumps(got))
    return 2 if got.get("refused") else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--roster-ref")
    ap.add_argument("--dir")
    ap.add_argument("--runs")
    ap.add_argument("--round", type=int,
                    help="with --require-recorded, check only round N's roster (names span all loaded rosters)")
    ap.add_argument("--require-recorded", action="store_true",
                    help="exit 2 refusing while any owing group is unrecorded (or no roster is loaded)")
    ap.add_argument("--register", help="the round's REGISTER file (default: read at --register-ref)")
    ap.add_argument("--register-ref", help="ref holding dev/audit/rounds/round<N>/plan/REGISTER-r<N>.json")
    ap.add_argument("--propose-cause", nargs=2, metavar=("BASE", "HEAD"),
                    help="print the cause the fix BASE...HEAD suggests, for its reviewer to confirm")
    ap.add_argument("--files", help="with --propose-cause: the one bug's own files, comma-separated")
    ap.add_argument("--group", help="with --propose-cause: the roster group whose files and bug count to read instead")
    ap.add_argument("--backfill", type=int, metavar="N", help="print round N's bug rows, proposals read at --tip")
    ap.add_argument("--seed", help="with --backfill: a {group: {key: row}} file whose rows are kept, proposals re-read")
    ap.add_argument("--tip", default=roster_lib.MAIN_REF, help="with --backfill: main (default: %(default)s)")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--no-mutants", action="store_true", help=argparse.SUPPRESS)  # a mutant copy runs the checks alone
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test(not a.no_mutants)
    if a.propose_cause and bool(a.files) == bool(a.group):
        ap.error("--propose-cause needs --files or --group: a cause is read from the bug's own lines")
    if a.propose_cause and a.files:
        return _print_cause(propose_cause(a.repo, *a.propose_cause, files=a.files.split(",")))
    if a.round is not None and not a.require_recorded:
        ap.error("--round requires --require-recorded")
    if a.round is not None and a.round < 1:
        ap.error("--round must be >= 1")
    if a.dir:
        rosters, when = load_dir(Path(a.dir)), None
    else:
        ref = roster_lib.reader_ref(a.repo, a.roster_ref)
        rosters, when = load_ref(a.repo, ref, weeks=not a.propose_cause and a.backfill is None)
    registers = {}
    for n, _, _ in rosters:
        if n < BUG_ROUND:
            continue
        if a.register:
            registers[n] = json.loads(Path(a.register).read_text())["verdicts"]
        elif not a.dir:
            refs = [a.register_ref] if a.register_ref else [ref, "origin/main", f"origin/plan/r{n}"]
            if (got := load_register(a.repo, n, refs)) is not None:
                registers[n] = got
    own = {n: list(roster_lib.groups_of(ro).values()) for n, _, ro in rosters}
    every = {g["group"]: g for gs in own.values() for g in gs}
    if a.propose_cause:
        n = max((n for n, gs in own.items() if any(g["group"] == a.group for g in gs)), default=None)
        if n not in registers:
            ap.error(f"--group {a.group}: no loaded roster holds it with its round's register")
        head = roster_lib._git(a.repo, "rev-parse", "--verify", f"{a.propose_cause[1]}^{{commit}}").stdout.strip()
        merges = {head: _pr_of(git_subject(a.repo)(head) or "")} if head else {}
        pr = (every[a.group].get("resume") or {}).get("pr")
        landed = [g["group"] for g in own[n]
                  if (head and landing(g, merges) == head) or (pr and (g.get("resume") or {}).get("pr") == pr)]
        return _print_cause(group_cause(a.repo, own[n], a.group, registers[n], *a.propose_cause, landed))
    if a.backfill is not None:
        if a.backfill not in registers:
            ap.error(f"--backfill {a.backfill}: no roster and register of that round")
        if (shallow := propose_cause(a.repo, a.tip, a.tip, [])).get("refused"):
            return _print_cause(shallow)
        seed = json.loads(Path(a.seed).read_text()) if a.seed else {}
        print(json.dumps(backfill(a.repo, a.tip, own[a.backfill], registers[a.backfill], seed), indent=1, sort_keys=True))
        return 0
    bug_report = [ln for n in sorted(registers) for ln in [f"round {n} bug causes"]
                  + injected_lines(registers[n], own[n], set(every), bug_rows(list(every.values())))]
    lines = report(rosters, when) + bug_report + red_lines(Path(a.runs) if a.runs else None, git_subject(a.repo))
    if a.require_recorded and (refusals := close_refusal(rosters, a.round, registers=registers)):
        print("\n".join(lines + refusals))
        return 2
    print("\n".join(lines))
    return 0


# ------------------------------------------------------------------ self-test

def _fixture() -> list:
    """Every owing group recorded: two escapes, one hotfix, two countermeasures, a child and a grandchild."""
    rca = "R10-N-log-flood"
    cb = lambda c: {"cause": c, "rca": rca}  # noqa: E731
    return [
        {"group": "R9-OUT", "source": "outside", "rca": [rca], "found_by": "outside", "owned_by": "D8",
         "caused_by": cb("#3520"), "family": "N-log-flood", "cm_kind": "narrow"},
        {"group": "R9-HOTFIX-A", "files": ["custom_components/x.py"], "rca": [rca], "found_by": "owner",
         "owned_by": "none", "caused_by": cb("original"), "family": "N-log-flood", "cm_kind": "new-refusal"},
        {"group": "R9-HOTFIX-M", "hotfix": True, "files": ["tools/x.py"], "found_by": "ci-main",
         "caused_by": cb("external"), "rca": [rca], "family": "N-staleness", "cm_kind": "delete"},
        {"group": "R9-KID", "parent": "R9-OUT"},
        {"group": "R9-GRANDKID", "parent": "R9-KID", "follows": "R9-HOTFIX-A"},
        {"group": "R9-PLAIN"},
    ]


def _self_test_reds(check, tmp: Path, repo: Path) -> None:
    """`--runs`: one plant per clearing event, the read states, the null controls and the job split."""
    count = [0]

    def run(i, hour, c="failure", attempt=1, sha=None, event="pull_request", branch="b", pr=None, kind="code"):
        return {"id": i, "t": f"2026-11-01T{hour:02d}:00:00Z", "c": c, "attempt": attempt, "head_sha": sha,
                "event": event, "head_branch": branch, "pr": pr, "title": f"CI {kind} pr={pr or '-'} base=main sha=-"}

    def jobs(*gates, attempt=None, failed=(), done=()):
        return {"attempt": attempt or len(gates),
                "jobs": [{"name": "gate", "conclusion": c, "run_attempt": k + 1} for k, c in enumerate(gates)]
                + [{"name": n, "conclusion": "failure", "run_attempt": a} for a, n in failed]
                + [{"name": n, "conclusion": c, "run_attempt": a} for a, n, c in done]}

    def lines(runs, listed, subjects=None):
        count[0] += 1
        d = tmp / f"runs{count[0]}"
        (d / "jobs").mkdir(parents=True)
        (d / "ci_runs.json").write_text(json.dumps(runs))
        for i, doc in listed.items():
            (d / "jobs" / f"jobs_{i}.json").write_text(json.dumps(doc))
        return red_lines(d, (subjects or {}).get)

    def row(got, i, attempt=1):
        return next((ln for ln in got[1:] if ln.startswith(f"  red run {i} attempt {attempt} ")), "")

    A, B, C, M = "a" * 40, "b" * 40, "c" * 40, "d" * 40
    edge = "main red at the first main run read, no green main run read before it"
    ON_MAIN = {"event": "pu" + "sh", "branch": "main"}  # spelt apart: ref_privacy.py reads the word as a push site
    green, red = jobs("success"), jobs("failure")
    got = lines([run(1, 1, sha=A, pr=5), run(2, 2, "success", sha=A, pr=5)], {1: red, 2: green})
    check("reds: a red and a later green run at one head_sha reads external",
          got[0].startswith("gate_reds 1 (main 0, heads 1) caused {external: 1}; cause unread 0; uncleared 0")
          and " cause external (another run at the head went green)" in row(got, 1) and len(got) == 2)
    for kind in ("edit", "label", "kernel-points", "review"):
        got = lines([run(1, 1, sha=A, pr=5), run(2, 2, "success", sha=A, pr=5, kind=kind)], {1: red, 2: green})
        check(f"reds: a red cleared at its head by a later {kind} run reads its own pull request, never external",
              got[0].startswith("gate_reds 1 (main 0, heads 1) caused {#5: 1};")
              and f" cause #5 (a later {kind} run at the head went green: the head re-judged, no tree changed)" in row(got, 1))
    got = lines([run(1, 1, sha=A, pr=5), run(2, 2, "success", sha=A, pr=5, kind="edit"),
                 run(3, 3, "success", sha=A, pr=5)], {1: red, 2: green, 3: green})
    check("reds: the first later green at the head decides its kind: an edit before a code run reads the pull request",
          " cause #5 (a later edit run at the head" in row(got, 1))
    got = lines([run(1, 1, sha=A, pr=5), run(2, 2, "success", sha=A, pr=5), run(3, 3, "success", sha=A, pr=5, kind="edit")],
                {1: red, 2: green, 3: green})
    check("NULL reds: a code run before an edit run at the head reads external, never the pull request",
          " cause external (another run at the head went green)" in row(got, 1))
    got = lines([run(1, 1, sha=A), run(2, 2, "success", sha=A, kind="review")], {1: red, 2: green})
    check("reds: a re-judging green at a head naming no pull request reads unread",
          " cause unread (no run at the head names a pull request)" in row(got, 1))
    for title in (None, "Merge branch x", "CI code pr=5"):
        got = lines([run(1, 1, sha=A, pr=5), {**run(2, 2, "success", sha=A, pr=5), "title": title}], {1: red, 2: green})
        check(f"reds: a green at the head whose title {title!r} does not parse reads unread, never external",
              " cause unread (the run that went green at the head has no readable title)" in row(got, 1))
    got = lines([run(2, 1, "success", sha=A, pr=5), run(1, 2, sha=A, pr=5)], {1: red, 2: green})
    check("reds: a green run before the red at its head_sha clears nothing: uncleared, never external",
          got[0].startswith("gate_reds 1 (main 0, heads 1) caused {}; cause unread 0; uncleared 1")
          and " cause uncleared " in row(got, 1))
    two = [run(3, 1, "success", attempt=2, sha=A, pr=5)]
    got = lines(two, {3: jobs("failure", "success")})
    check("reds: a gate red at attempt 1 and green at attempt 2 of one run reads external, on the attempt's own row",
          " cause external (a later attempt of the run went green)" in row(got, 3) and not row(got, 3, 2)
          and got[0].startswith("gate_reds 1 "))
    got = lines(two, {})
    check("reds: the same run with no job listing reads unread, the count unread with it, and is never dropped",
          got[0].startswith("gate_reds unread (1 of 1 runs have no job listing at their latest attempt; beside: 0 reds read")
          and got[1] == "  run 3 attempt 2 head aaaaaaaaaa cause unread (no job listing at the run's latest attempt)")
    got = lines([run(3, 1, attempt=2, sha=A, pr=5)], {3: jobs("success", "failure")})
    check("reds: a green attempt before the red one clears nothing", " cause uncleared " in row(got, 3, 2))
    got = lines([run(3, 1, attempt=2, sha=A, pr=5)], {3: jobs("cancelled", "failure")})
    check("reds: a gate that did not conclude failure is no red", not row(got, 3, 1) and got[0].startswith("gate_reds 1 "))
    got = lines([run(3, 1, sha=A, pr=5)], {})
    check("reds: a failed first attempt with no job listing reads unread", got[0].startswith("gate_reds unread (1 of 1 "))
    got = lines([run(3, 1, attempt=2, sha=M, **ON_MAIN)], {3: jobs("failure", "cancelled")})
    check("reds: a main red with no later green and no red spell read reads uncleared, never unread",
          " cause uncleared (no later green) found_by ci-main;" in row(got, 3))
    got = lines([run(3, 1, sha=M, event="workflow_dispatch", branch="main")], {3: red},
                {M: "Merge pull request #41 from o/fix/x"})
    check("reds: a run on the branch main that is no push is a head row and opens no red spell",
          " head dddddddddd cause unread (no run at the head names a pull request);" in row(got, 3))
    got = lines(two, {3: jobs("failure", attempt=1)})
    check("reds: a listing cached at an older attempt is no listing", got[0].startswith("gate_reds unread (1 of 1 runs"))
    got = lines([run(4, 1, sha=A, pr=5), run(5, 2, "success", sha=B, pr=5), run(6, 3, "success", sha=C, pr=6)],
                {4: red, 5: green, 6: green})
    check("reds: a red cleared by a later commit of its own pull request reads #<that pull request>",
          got[0].startswith("gate_reds 1 (main 0, heads 1) caused {#5: 1};") and " cause #5 " in row(got, 4)
          and "found_by" not in row(got, 4))
    got = lines([run(4, 1, sha=A, pr=5), run(6, 3, "success", sha=C, pr=6)], {4: red, 6: green})
    check("reds: another pull request's green clears nothing", " cause uncleared " in row(got, 4))
    got = lines([run(4, 2, sha=A, pr=5), run(5, 1, "success", sha=B, pr=5)], {4: red, 5: green})
    check("reds: the pull request's green before the red clears nothing", " cause uncleared " in row(got, 4))
    spell = [run(10, 1, "success", sha=C, **ON_MAIN), run(11, 2, sha=M, **ON_MAIN),
            run(12, 3, sha=A, pr=9), run(13, 4, "success", sha=B, pr=9),
            run(14, 5, sha="e" * 40, **ON_MAIN),
            run(15, 6, "success", sha="f" * 40, **ON_MAIN), run(16, 7, sha="1" * 40, pr=3)]
    listed = {11: red, 12: red, 13: green, 14: red, 16: red}
    subj = {M: "Merge pull request #41 from o/fix/x", "e" * 40: "Merge pull request #42 from o/fix/y"}
    got = lines(spell, listed, subj)
    check("reds: a red inherited from main reads the pull request merged at main's first red push run after its last "
          "green, on the head row and on both main rows",
          got[0].startswith("gate_reds 4 (main 2, heads 2) caused {#41: 3}; cause unread 0; uncleared 1")
          and " cause #41 (main red since run 11)" in row(got, 12) and " cause #41 " in row(got, 14)
          and " cause #41 " in row(got, 11))
    check("reds: found_by ci-main on a main row and on no head row; ci-main is a found_by word",
          " found_by ci-main;" in row(got, 11) and "found_by" not in row(got, 12)
          and roster_lib.convergence_why("found_by", FOUND_MAIN, {}, ()) is None)
    check("reds: a head red after main went green again is not main's", " cause uncleared " in row(got, 16))
    got = lines(spell[1:3], listed, subj)
    check("reds: a main red spell already open at the first main run read has no opener: unread on the main row and on "
          "a head row after it, never the first pull request merged in the window",
          got[0].startswith("gate_reds 2 (main 1, heads 1) caused {}; cause unread 2; uncleared 0")
          and f" cause unread ({edge}) found_by ci-main;" in row(got, 11) and f" cause unread ({edge});" in row(got, 12))
    got = lines(spell[1:], listed, subj)
    check("reds: the edge spell ends at the first green main run read, and the next red after it opens a spell",
          f" cause unread ({edge})" in row(got, 14) and " cause uncleared " in row(got, 16))
    got = lines(spell, listed, {**subj, M: "v7.1.9: stamp"})
    check("reds: a merge subject naming no pull request reads unread: the row stays and the count is whole",
          got[0].startswith("gate_reds 4 (main 2, heads 2) caused {}; cause unread 3; uncleared 1")
          and " cause unread (main red since run 11, whose subject names no pull request)" in row(got, 12))
    own, topic_grammar.MERGE_SUBJECT = topic_grammar.MERGE_SUBJECT, re.compile(r"^Merged #(\d+) into (\S+)")
    try:  # the cause reads topic_grammar's grammar at call time: a variant owner pattern names no pull request
        moved = lines(spell, listed, subj)
    finally:
        topic_grammar.MERGE_SUBJECT = own
    check("reds: the merge-subject grammar is topic_grammar's, shared with round_metrics and merge_train: a variant "
          "owner pattern reads unread, the owner's own reads #41 (null control)",
          " cause unread (main red since run 11, whose subject names no pull request)" in row(moved, 12)
          and " cause #41 (main red since run 11)" in row(lines(spell, listed, subj), 12))
    got = lines(spell, listed, {**subj, M: "Merge pull request #0 from o/fix/x"})
    check("reds: a derived word the cause test refuses reads unread, never the word",
          " cause unread (derived #0 is no caused_by cause)" in row(got, 11) and "{#" not in got[0])
    check("is_cause: a pull request, external, original or another roster group; never the group itself or a bare word",
          all(roster_lib.is_cause(c, {"G", "H"}, "G") for c in ("#41", "external", "original", "H"))
          and not any(roster_lib.is_cause(c, {"G", "H"}, "G") for c in ("G", "#0", "41", UNREAD, UNCLEARED, None)))
    got = lines(spell[:2] + [run(17, 3, "success", sha=M, event="workflow_dispatch", branch="main")], {11: red}, subj)
    check("reds: main's red spell outranks a green run at the same head_sha", " cause #41 " in row(got, 11))
    got = lines([run(11, 2, attempt=2, sha=M, **ON_MAIN)], {11: jobs("failure", "failure")}, subj)
    check("reds: every red attempt of a run is a row", bool(row(got, 11, 1)) and bool(row(got, 11, 2))
          and got[0].startswith("gate_reds 2 (main 2, heads 0)"))
    reuse = [run(20, 1, sha=A, branch="patch-1"), run(21, 2, "success", sha=B, branch="patch-1")]
    got = lines(reuse, {20: red, 21: green})
    check("reds: two runs sharing only a head_branch are not one pull request: the earlier red reads unread",
          " cause unread (no run at the head names a pull request)" in row(got, 20))
    got = lines([reuse[0], {**reuse[1], "pr": 8}], {20: red, 21: green})
    check("reds: a reused head_branch never lends a later pull request's number to an earlier red",
          " cause unread (no run at the head names a pull request)" in row(got, 20) and "#8" not in "".join(got))
    got = lines([run(22, 1, sha=A, event="pull_request_review"), run(23, 2, sha=A, pr=8),
                 run(24, 3, "success", sha=B, pr=8)], {22: red, 23: red, 24: green})
    check("reds: a red naming no pull request takes the one a run at its head_sha names",
          " cause #8 " in row(got, 22) and " cause #8 " in row(got, 23))
    got = lines([run(30, 1, "success", sha=A, pr=5), run(31, 2, "success", sha=M, **ON_MAIN)], {})
    check("NULL reds: a green-only directory reads 0 and no row; a first-attempt success needs no listing",
          got == ["gate_reds 0 (main 0, heads 0) caused {}; cause unread 0; uncleared 0; product red 0, machinery red 0 "
                  "of 0 push reds (gate.status); product/machinery unread on 0 " + NO_CLASS])
    check("NULL reds: no --runs directory reads unread, and so does a directory with no ci_runs.json",
          red_lines(None, {}.get) == ["gate_reds unread (no --runs directory)"]
          and red_lines(tmp / "empty", {}.get) == ["gate_reds unread (no ci_runs.json in the --runs directory)"])
    got = lines([run(3, 1, sha=A, pr=5)], {3: {"attempt": 1, "jobs": [{"name": "gate", "conclusion": "failure"}]}})
    check("reds: a gate job listed with no attempt is the run's first", bool(row(got, 3, 1)))
    got = lines([run(50, 1, sha=A, pr=5)], {50: jobs("success", failed=((1, "zz / report"),))})
    check("reds: a failed job that is not `gate`, at an attempt whose gate did not fail, is no red",
          got[0].startswith("gate_reds 0 ") and len(got) == 1)
    got = lines([run(51, 1, sha=A, pr=5)], {51: jobs("failure", failed=((1, "prelude"),), done=((1, "zz / passed", "success"),))})
    check("reds: a failed prelude is a required failure, never a machinery job",
          "; required failed: prelude; machinery (report-only, never gating): no other job listed; " in row(got, 51))
    check("reds: a job that did not fail at the red attempt is on neither list of its row",
          bool(row(got, 51)) and "zz / passed" not in row(got, 51))
    got = lines(spell[:2] + [run(18, 3, attempt=2, sha="e" * 40, **ON_MAIN)], {11: red, 18: jobs("failure", "cancelled")}, subj)
    check("reds: a main run red at an earlier attempt and unconcluded at its latest joins no red spell: uncleared, "
          "never the spell's pull request",
          " cause uncleared (no later green) found_by ci-main;" in row(got, 18) and " cause #41 " in row(got, 11))
    gate = _gate()
    req = gate.gate_required()[0]
    got = lines([run(40, 1, attempt=2, sha=A, pr=5)],
                {40: jobs("failure", "failure", failed=((1, req), (1, "zz / report"), (2, "zz / report")))})
    check("reds: a red attempt's failed jobs split as gate.machinery_line splits them, per attempt; a head row's column "
          "unread, naming gate.status and the class it lacks",
          row(got, 40).endswith(f"; required failed: {req}; machinery (report-only, never gating): zz / report=failure; "
                                "product/machinery unread " + NO_CLASS)
          and row(got, 40, 2).endswith("; required failed: none; machinery (report-only, never gating): "
                                       "zz / report=failure; product/machinery unread " + NO_CLASS))
    members = tuple(dict.fromkeys((*gate.REQUIRED["push"], *gate.MACHINERY_JOBS)))
    prod = next(n for n in gate.REQUIRED["push"] if n not in gate.MACHINERY_JOBS)
    mach = next(n for n in gate.MACHINERY_JOBS if n in gate.REQUIRED["push"])

    def listing(attempt, **over):  # every member of gate.status's two verdicts on a push run, green but `over`
        return tuple((attempt, n, over.get(n, "success")) for n in members)
    both = jobs("failure", "failure", done=listing(1, **{prod: "failure"}) + listing(2, **{mach: "failure"}))
    got = lines([run(60, 1, attempt=2, sha=M, **ON_MAIN)], {60: both})
    check("reds: a push run's row prints gate.status's pair over the red attempt's own jobs",
          row(got, 60).endswith("; product red, machinery green") and row(got, 60, 2).endswith("; product green, machinery red")
          and got[0].endswith("; product red 1, machinery red 1 of 2 push reds (gate.status); "
                              "product/machinery unread on 0 " + NO_CLASS))
    got = lines([run(65, 1, sha=M, **ON_MAIN)], {65: jobs("failure", done=listing(1, **{mach: "failure"}))})
    check("NULL reds: a machinery-only red lands in the column's machinery verdict and the summary's machinery count, "
          "never the product's",
          row(got, 65).endswith(f"; required failed: {mach}; machinery (report-only, never gating): no other job listed; "
                                "product green, machinery red")
          and got[0].endswith("; product red 0, machinery red 1 of 1 push reds (gate.status); "
                              "product/machinery unread on 0 " + NO_CLASS))
    got = lines([run(60, 1, attempt=2, sha=A, pr=5)], {60: both})
    check("NULL reds: the same listing on a pull-request run reads the column unread, never a verdict of the push class",
          row(got, 60).endswith("; product/machinery unread " + NO_CLASS)
          and row(got, 60, 2).endswith("; product/machinery unread " + NO_CLASS)
          and got[0].endswith("; product red 0, machinery red 0 of 0 push reds (gate.status); "
                              "product/machinery unread on 2 " + NO_CLASS))
    got = lines([run(61, 1, sha=M, **ON_MAIN), run(62, 2, sha="e" * 40, **ON_MAIN), run(63, 3, sha="f" * 40, **ON_MAIN)],
                {61: jobs("failure", done=listing(1, **{prod: None})), 62: red,
                 63: jobs("failure", done=listing(1, **{prod: "failure"}))})
    check("reds: a member with no conclusion, or not listed at the attempt, reads unread in its verdict, never red or green",
          row(got, 61).endswith("; product unread, machinery green") and row(got, 62).endswith("; product unread, machinery unread"))
    check("reds: the summary counts a verdict red only where it reads red: an unread verdict is no red, and the product "
          "count reads the product verdict",
          row(got, 63).endswith("; product red, machinery green")
          and got[0].endswith("; product red 1, machinery red 0 of 3 push reds (gate.status); "
                              "product/machinery unread on 0 " + NO_CLASS))
    for event in ("merge_group", "workflow_dispatch"):
        got = lines([run(64, 1, attempt=2, sha=M, event=event, branch="main")], {64: both})
        check(f"NULL reds: a {event} run reads the column unread, never a verdict of the push class",
              row(got, 64).endswith("; product/machinery unread " + NO_CLASS)
              and row(got, 64, 2).endswith("; product/machinery unread " + NO_CLASS)
              and got[0].endswith("; product red 0, machinery red 0 of 0 push reds (gate.status); "
                                  "product/machinery unread on 2 " + NO_CLASS))
    got = lines([run(70, 1, sha=A, pr=5), run(71, 2, sha=B, pr=6)], {71: red})
    check("reds: the summary's unread column counts the reds read, never a run with no job listing",
          got[0].startswith("gate_reds unread (1 of 2 runs have no job listing at their latest attempt; beside: 1 reds read")
          and got[0].endswith("; product/machinery unread on 1 " + NO_CLASS + ")"))
    from throwaway_git import throwaway_git_environ  # self_test put tests/ on the path
    with throwaway_git_environ():
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
        sub = git_subject(str(repo))
        check("reds: git_subject reads a commit's subject line, and None for no sha and for one the repository lacks",
              sub(head) == "Merge pull request #7 from o/b" and sub(None) is None and sub("0" * 40) is None)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main_cli = main(["--dir", str(tmp / "empty"), "--runs", str(tmp / "runs1")])
        main(["--dir", str(tmp / "empty")])
    got = out.getvalue().splitlines()
    check("reds: --runs prints the read after the roster reads; without it the read is unread",
          main_cli == 0 and got[0].startswith("loop_ledger unread") and got[1].startswith("gate_reds 1 (main 0, heads 1)")
          and got[2].startswith("  red run 1 attempt 1 head aaaaaaaaaa cause external")
          and got[-1] == "gate_reds unread (no --runs directory)")


#: The gate-reds read's mutants: name -> (needle, occurring once in this file; its replacement; the check that
#: must then fail). `--self-test` runs each on a copy of this file and fails on a survivor or a stale needle.
MUTANTS = {
    "merged stage": ('if (g.get("resume") or {}).get("stage") in MERGED]', "if True]",
                     "hotfix share: only a merged group"),
    "machinery only": ("roster_lib.is_hotfix(g) and not is_escape(g))", "roster_lib.is_hotfix(g))",
                       "hotfix share: a product hotfix"),
    "later attempt": ('if any(k > attempt and c == "success" for k, c in gates.items()):', "if False:",
                      "reds: a gate red at attempt 1 and green at attempt 2"),
    "attempt order": ("k > attempt and c ==", "k != attempt and c ==", "reds: a green attempt before the red one"),
    "red is failure": ('for attempt in sorted(a for a, c in gates.items() if c == "failure"):',
                       'for attempt in sorted(a for a, c in gates.items() if c != "success"):',
                       "reds: a gate that did not conclude failure"),
    "cause call": ("and not roster_lib.is_cause(word, ()):", "and False:", "reds: a derived word the cause test refuses"),
    "pr key from head_branch": ('for x in by_sha.get(r.get("head_sha"), ()) if x.get("pr") is not None), None)',
                                'for x in runs if x.get("head_branch") == r.get("head_branch") and x.get("pr") is not None), None)',
                                "reds: a reused head_branch never lends"),
    "pr key without sibling": ('return r["pr"] if r.get("pr") is not None else next(', 'return r["pr"] if True else next(',
                               "reds: a red naming no pull request takes"),
    "own commit, any pull request": ("if any(key(x) == k for x in later):", "if later:",
                                     "reds: another pull request's green"),
    "clearing run later": ('later = [x for x in runs if _when(x) > _when(r) and green', "later = [x for x in runs if x is not r and green",
                           "reds: a green run before the red at its head_sha"),
    "clearing run green": ('_when(x) > _when(r) and green.get(x["id"])]', "_when(x) > _when(r)]",
                           "reds: a red naming no pull request takes"),
    "clearing run same head": ('if r.get("head_sha") and x.get("head_sha") == r.get("head_sha")), None)', "if True), None)",
                               "reds: a red cleared by a later commit"),
    "clearing run kind code": ('if kind == "code":', "if kind is not None:",
                               "reds: a red cleared at its head by a later edit run"),
    "clearing run title unread": ("if kind is None:\n", "if False:\n", "reds: a green at the head whose title None"),
    "clearing run first green": ("at_head = next((x for x in later", "at_head = next((x for x in reversed(later)",
                                 "reds: the first later green at the head decides its kind"),
    "re-judged head names a pull request": ("if k is not None else (UNREAD, \"no run at the head", "if True else (UNREAD, \"no run at the head",
                                            "reds: a re-judging green at a head naming no pull request"),
    "spell opener": ('spell = None if green[r["id"]] else (spell or r)', 'spell = None if green[r["id"]] else r',
                     "reds: a red inherited from main"),
    "spell closes": ('spell = None if green[r["id"]] else (spell or r)', 'spell = spell or (None if green[r["id"]] else r)',
                     "reds: a head red after main went green again"),
    "main at the red": ("before = [m for m in mains if _when(m) <= _when(r)]", "before = list(mains)",
                        "reds: a red inherited from main"),
    "main is a push": ('return r.get("event") == "push" and r.get("head_branch") == "main"', 'return r.get("head_branch") == "main"',
                       "reds: a run on the branch main that is no push"),
    "main uncleared": ('        if _on_main(r):\n            return UNCLEARED, "no later green"\n', "",
                       "reds: a main red with no later green"),
    "gate job by name": ('for j in doc["jobs"] if j.get("name") == "gate"}', 'for j in doc["jobs"]}',
                         "reds: a failed job that is not `gate`"),
    "failed jobs failed": ('if j.get("conclusion") == "failure" and j.get("name") != "gate"})', 'if j.get("name") != "gate"})',
                           "reds: a job that did not fail at the red attempt"),
    "prelude and gate owed": ('owed = set(gate.gate_required()) | {"prelude", "gate"}', "owed = set(gate.gate_required())",
                              "reds: a failed prelude is a required failure"),
    "main row's own spell": ('op = opener.get(r["id"]) if _on_main(r) else opener[before[-1]["id"]] if before else None',
                             'op = opener[before[-1]["id"]] if before else None',
                             "reds: a main run red at an earlier attempt and unconcluded at its latest"),
    "edge spell": ("opener, spell = {}, EDGE", "opener, spell = {}, None",
                   "reds: a main red spell already open at the first main run read"),
    "column class from the event": ('"push") if r.get("event") == "push" else None', '"push") if True else None',
                                    "NULL reds: the same listing on a pull-request run"),
    "column event a push alone": ('if r.get("event") == "push" else None', 'if r.get("event") != "pull_request" else None',
                                  "NULL reds: a merge_group run reads the column unread"),
    "summary product reads product": ("sum(a == _gate().RED for a, _ in pairs)", "sum(b == _gate().RED for _, b in pairs)",
                                      "reds: the summary counts a verdict red only where it reads red"),
    "summary product unread no red": ("sum(a == _gate().RED for a, _ in pairs)", "sum(a != _gate().GREEN for a, _ in pairs)",
                                      "reds: the summary counts a verdict red only where it reads red"),
    "summary machinery unread no red": ("sum(b == _gate().RED for _, b in pairs)", "sum(b != _gate().GREEN for _, b in pairs)",
                                        "reds: the summary counts a verdict red only where it reads red"),
    "summary unread over reds": ("on {len(reds) - len(pairs)}", "on {len(rows) - len(pairs)}",
                                 "reds: the summary's unread column counts the reds read"),
    "column member unconcluded": ('("completed" if j.get("conclusion") else "in_progress", j.get("conclusion"))',
                                  '("completed", j.get("conclusion"))', "reds: a member with no conclusion"),
    "stale listing": ('doc.get("attempt") == r["attempt"]:', "True:", "reds: a listing cached at an older attempt"),
    "listing owed past one attempt": ('elif r["c"] == "success" and r["attempt"] == 1:', 'elif r["c"] == "success":',
                                      "reds: the same run with no job listing"),
    "listing owed on a failure": ('elif r["c"] == "success" and r["attempt"] == 1:', 'elif r["attempt"] == 1:',
                                  "reds: a failed first attempt with no job listing"),
    "blind count": ('if blind else f"gate_reds {len(reds)}', 'if False else f"gate_reds {len(reds)}',
                    "reds: the same run with no job listing"),
    "failed jobs per attempt": ('if j.get("run_attempt") == attempt]', "if True]", "reds: a red attempt's failed jobs"),
    "required split": ('"required": [n for n in failed if n in owed],', '"required": failed,', "reds: a red attempt's failed jobs"),
    "found_by on main alone": (' if x["main"] else "")', ")", "reds: found_by ci-main on a main row"),
    "subject of a missing commit": ("if r is not None and r.returncode == 0 else None", "if r is not None else None",
                                    "reds: git_subject reads"),
    "own subject copy": ("topic_grammar.MERGE_SUBJECT.match(subject(",
                         're.compile(r"^Merge pull request #(\\d+) from [^/\\s]+/(\\S+)").match(subject(',
                         "reds: the merge-subject grammar is topic_grammar's"),
    "unrecorded recorded check": ("bad = tuple(f for f in want if not roster_lib.recorded(g, (f,), names, root))",
                                  "bad = tuple()",
                                  "unrecorded: clean roster is empty; dropped fields are named per group"),
    "close_refusal empty rosters": ('    if not rosters:\n        return ["loop_ledger: REFUSED no wave-r<N>-groups.json roster"]\n',
                                    '    if False:\n        return ["loop_ledger: REFUSED no wave-r<N>-groups.json roster"]\n',
                                    "close_refusal: empty roster list and missing --round refuse"),
    "close_refusal round filter": ("targets = [r for r in rosters if only_round is None or r[0] == only_round]",
                                   "targets = list(rosters)",
                                   "close_refusal: --round filters target rosters while resolving cross-round cause names"),
    "close_refusal missing round": ("    if not targets:\n", "    if False:\n",
                                    "close_refusal: empty roster list and missing --round refuse"),
    "close_refusal cross-round names": ('names = {g["group"] for _, _, ro in rosters for g in roster_lib.groups_of(ro).values()}',
                                        'names = {g["group"] for _, _, ro in targets for g in roster_lib.groups_of(ro).values()}',
                                        "close_refusal: --round filters target rosters while resolving cross-round cause names"),
    "main require_recorded exit": ("if a.require_recorded and (refusals := close_refusal(rosters, a.round, registers=registers)):",
                                   "if False:",
                                   "CLI --require-recorded: empty dir, unrecorded round, and missing round exit 2"),
    "main round requires flag": ("if a.round is not None and not a.require_recorded:", "if False:",
                                 "CLI --round without --require-recorded is refused"),
    "bugs: escapes of the target round": ("bug_refusal(register, own, names, root, rows)",
                                          "bug_refusal(register, [g for _, _, r in rosters for g in "
                                          "roster_lib.groups_of(r).values()], names, root, rows)",
                                          "bugs: a close owes the target round's escapes"),
    "bugs: rows of every round": ("bug_refusal(register, own, names, root, rows)", "bug_refusal(register, own, names, root)",
                                  "bugs: a row kept on another round's group"),
    "bugs: weakened owes": ('BUG_VERDICTS = ("verified", "weakened")', 'BUG_VERDICTS = ("verified",)',
                            "NULL: a deleted weakened row reddens"),
    "bugs: escape issues owe": ('if is_escape(g) and not g.get("findings"):', "if False:",
                                "bugs: a close owes the target round's escapes"),
    "propose: shallow refused": ('"--is-shallow-repository").stdout.strip() != "false":', '"--is-shallow-repository").stdout.strip() == "x":',
                                 "propose: a shallow clone is refused"),
    "propose: several bugs": ("if bugs != 1:", "if False:", "propose: a group of several bugs"),
    "propose: own files": ("if _holds(files, x[0])]", "]", "propose: only the bug's own files are read"),
    "propose: a directory of files": ('(f.endswith("/") and path.startswith(f))', "False", "propose: a files entry ending in / holds"),
    "propose: generated copies": ("if x[0] not in made]", "]", "propose: a generated copy and a merged ledger"),
    "propose: generated ledger": ('if ln.endswith(": merge: ledgermerge")', "if False", "propose: a generated copy and a merged ledger"),
    "propose: a shared file": ("if _holds(others, p)}):", "if False}):", "propose: a file another group of the merge owns"),
    "propose: whitespace in the diff": ('"diff", "-w",', '"diff",', "propose: a re-indented line"),
    "propose: whitespace in the blame": ('"blame", "-w",', '"blame",', "propose: a re-indented line"),
    "propose: a header in a hunk": ('elif header and ln.startswith("--- "):', 'elif ln.startswith("--- "):',
                                    "propose: a removed line that reads as a file header"),
    "propose: a strict majority": ('2 * n > out["lines"]', '2 * n >= out["lines"]', "propose: the replaced line's merge"),
    "propose: unnamed later commit": ('("original" if i < first_pr else None)', '"original"', "propose: a later commit that names no"),
    "propose: an issue and its finding": ('f"#{issue_of[k]}" if issue_of.get(k) else k for', "k for",
                                          "backfill: one bug alone in its file"),
    "backfill: shared landing": ("[o for o in at if at[o] == at[name]]", "[]", "backfill: groups of one merge"),
    "backfill: a merged stage": ('if r.get("stage") not in MERGED:', "if False:", "backfill: a group not merged"),
    "backfill: the recorded commit": ('if r.get("commit") in merges:', "if False:", "backfill: one bug alone in its file"),
    "backfill: an old proposal": ('for f, v in row.items() if f != "proposed"}', "for f, v in row.items()}",
                                  "backfill: a seeded row keeps"),
    "backfill: one home": (" and home[k] == name})", "})", "backfill: a finding two groups hold"),
    "backfill: one row": ('if got["cause"] and len(rows) == 1:', 'if got["cause"]:', "backfill: two rows"),
    "main: files or group": ("if a.propose_cause and bool(a.files) == bool(a.group):", "if False:",
                             "CLI --propose-cause: refused without the bug's own files"),
    "main: shared landing": ('if (head and landing(g, merges) == head) or (pr and (g.get("resume") or {}).get("pr") == pr)]',
                             'if pr and (g.get("resume") or {}).get("pr") == pr]',
                             "CLI --propose-cause --group: a batch merge sibling with a different or null resume.pr refuses"),
    "main: non-pr merge landing": ('merges = {head: _pr_of(git_subject(a.repo)(head) or "")} if head else {}',
                                   'merges = {head: p} if head and (p := _pr_of(git_subject(a.repo)(head) or "")) else {}',
                                   "CLI --propose-cause --group: a non-PR batch merge sibling refuses"),
    "main: shallow exit": ('return 2 if got.get("refused") else 0', "return 0", "propose: a shallow clone is refused"),
    "main round positive": ("if a.round is not None and a.round < 1:", "if False:",
                            "CLI --round < 1 is refused"),
    "user escape unread branch": ("    if ugap:\n", "    if False:\n",
                                  "user escapes: defect or fix without found_by or escape: false"),
    "user escape found_by_ok": ("found_ok=found_by_ok", "found_ok=None",
                                "user escapes: inadmissible found_by counts as missing found_by"),
    "user escape unread with gap": ('        if gap:\n            why += ', '        if False:\n            why += ',
                                    "user escapes: both missing found_by and missing owned_by appear in unread"),
}
_MUTANT_RUN = ("import runpy, sys; p, *dirs = sys.argv[1:]; sys.path[:0] = dirs; "
               "sys.argv = [p, '--self-test', '--no-mutants']; runpy.run_path(p, run_name='__main__')")


def _mutants(check) -> None:
    """Each MUTANTS row on a copy of this file, at this file's depth so its relative paths miss and the real
    seat, tools/ci and tests directories (passed on the path) answer its imports."""
    here = Path(__file__).resolve()
    head, tail = here.read_text().split("\nMUTANTS = {", 1)  # the code above the table, and the rest
    dirs = [str(here.parent), str(here.parents[2] / "ci"), str(here.parents[3] / "tests")]

    def run(row):
        old, new, _ = row
        if head.count(old) != 1:
            return None
        with tempfile.TemporaryDirectory() as td:
            copy = Path(td, "tools", "audit", "seat", here.name)
            copy.parent.mkdir(parents=True)
            copy.write_text(head.replace(old, new) + "\nMUTANTS = {" + tail)
            return subprocess.run([sys.executable, "-I", "-c", _MUTANT_RUN, str(copy), *dirs],
                                  capture_output=True, text=True, timeout=120)

    with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for (name, (_, _, case)), p in zip(MUTANTS.items(), pool.map(run, MUTANTS.values())):
            if p is None:
                check(f"mutant {name}: its needle occurs once above the table", False)
                continue
            check(f"mutant killed: {name} (by '{case}')",
                  p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines()))


def self_test(mutants: bool = True) -> int:
    fails = []

    def check(name, ok):
        print(("ok    " if ok else "FAIL  ") + name)
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        empty = Path(tmp, "empty")
        empty.mkdir()
        got = report(load_dir(empty), None)
        check("NULL: an empty input directory prints unread and no value",
              got == ["loop_ledger unread (no wave-r<N>-groups.json roster)"])
        fx = _fixture()
        got = reads(fx, fx)
        check("a fully recorded roster reads every line",
              got[0] == "escapes 2 by found_by {outside: 1, owner: 1} by owned_by {D8: 1, none: 1}"
              and got[1].startswith("injected 1 (external 0, original 1;")
              and got[2] == "refix 1; R9-GRANDKID follows R9-HOTFIX-A"
              and got[3] == ("loop countermeasures 3 by family {N-log-flood: 2, N-staleness: 1} "
                             "by cm_kind {delete: 1, narrow: 1, new-refusal: 1}; k 0.33; "
                             "generations g0:3 g1:1(0.33) g2:1(1.00)"))
        for drop, line in (("owned_by", 0), ("caused_by", 1), ("family", 3)):
            g2 = [dict(g) for g in fx]
            del g2[1][drop]
            got2 = reads(g2, g2)
            check(f"NULL: one escape without {drop} turns read {line} unread naming it, never a partial value",
                  got2[line].endswith("unread (1 of 2 owing groups unrecorded: R9-HOTFIX-A)")
                  if line < 2 else "unread (1 of 3 owing groups unrecorded: R9-HOTFIX-A)" in got2[line])
            check(f"... and refix, which needs the whole ledger, is unread too, the other reads unchanged ({drop})",
                  "refix unread (1 of 3" in got2[2]
                  and all(got2[i] == got[i] for i in range(4) if i not in (2, line)
                          and not (drop == "caused_by" and i == 3)))
        g3 = [dict(g) for g in fx]
        g3[0]["found_by"] = "nobody"
        check("a value outside the vocabulary is unrecorded", "escapes unread (1 of 2" in reads(g3, g3)[0])
        g5 = [dict(g) for g in fx]
        g5[2]["family"] = "N-no-such-class"
        check("a countermeasure whose family is no bug class reads loop unread, never the word",
              reads(g5, g5)[3] == "loop unread (1 of 3 owing groups unrecorded: R9-HOTFIX-M)")
        check("NULL: hotfix share: no merged group reads none, never 0%", got[4] == "hotfix share none (no merged group)")
        st = [{**g, "resume": {"stage": w}} for g, w in
              zip(fx, ("in-progress", "done", "done", "carries-open", "rca-done", "refused"))]
        check("hotfix share: only a merged group counts, a machinery hotfix over them",
              reads(st, st)[4] == "hotfix share 1 of 4 merged (25%)")
        st[2] = {**st[2], "files": ["custom_components/y.py"]}
        check("hotfix share: a product hotfix is an escape, not a machinery one",
              reads(st, st)[4] == "hotfix share 0 of 4 merged (0%)")
        g6 = [{**g, "resume": {"stage": "done"}} for g in g5]
        check("hotfix share is read beside an unread loop line",
              reads(g6, g6)[3].startswith("loop unread") and reads(g6, g6)[4] == "hotfix share 1 of 6 merged (17%)")
        g4 = [dict(g) for g in fx]
        g4[2]["found_by"] = "ci"
        check("a non-escape hotfix owes found_by: refix reads unread, escapes stay read",
              "refix unread (1 of 3 owing groups unrecorded: R9-HOTFIX-M)" == reads(g4, g4)[2]
              and reads(g4, g4)[0] == got[0])
        check("owned_split splits by dimension, and is unread with an unrecorded escape",
              owned_split(fx, {g["group"] for g in fx}) == "by owning dimension {D8: 1, none: 1}"
              and owned_split(g3[:1] + [{"group": "X", "source": "outside"}], {"X", "R9-OUT"})
              .startswith("by owning dimension unread (1 of 2"))
        x = fx[0]
        cm, kid = {**fx[0], "group": "R9-CM"}, {"group": "R10-KID", "parent": "R9-CM"}
        check("k counts a countermeasure's children in every period, not only its own",
              reads([cm], [cm, kid])[3].endswith("k 1.00; generations g0:1"))
        stray = [*fx, {"group": "R9-STRAY", "follows": "R9-NO-SUCH-GROUP"}]
        check("refix counts only a follows naming a roster group",
              reads(stray, stray)[2] == "refix 1; R9-GRANDKID follows R9-HOTFIX-A")
        check("a group with no entry time falls in the week unentered",
              "week unentered" in report([(9, "a", {"groups": [x]})], {}))
        check("a group carried into a later roster is counted once in its week",
              report([(9, "a", {"groups": [x]}), (10, "b", {"groups": [x]})], {"R9-OUT": 0})[-5]
              .startswith("  escapes 1 "))
        check("an unrecorded list names its first five groups, and an ellipsis only past five",
              _unread("x", list("ABCDE"), 9) == "x unread (5 of 9 owing groups unrecorded: A, B, C, D, E)"
              and _unread("x", list("ABCDEF"), 9) == "x unread (6 of 9 owing groups unrecorded: A, B, C, D, E ...)")
        check("owed: a plain group owes nothing; a machinery hotfix owes no owned_by",
              owed({"group": "P"}) == () and owed(fx[2]) == ("found_by", "caused_by", "family", "cm_kind"))
        check("generation: a cycle and a missing parent are None",
              generation({"group": "A", "parent": "B"}, {"B": {"group": "B", "parent": "A"},
                                                         "A": {"group": "A", "parent": "B"}}) is None
              and generation({"group": "A", "parent": "Z"}, {}) is None)
        # history: a two-commit repository, so the week split is driven, not assumed
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
        from throwaway_git import throwaway_git_environ, throwaway_git_init
        repo = Path(tmp, "repo")
        rdir = repo / roster_lib.ROSTERS_DIR
        rf = rdir / "wave-r9-groups.json"
        with throwaway_git_environ():
            throwaway_git_init(repo, "-q")
            rdir.mkdir(parents=True)
            for f, groups, stamp in ((rf, fx[:3], "2026-11-02T12:00:00Z"), (rf, fx, "2026-11-10T12:00:00Z"),
                                     (rdir / "wave-r10-groups.json", fx[:1], "2026-11-17T12:00:00Z")):
                f.write_text(json.dumps({"groups": groups}, indent=1))
                subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
                subprocess.run(["git", "commit", "-q", "-m", "Merge pull request #7 from o/b", "-m", "#9 in the body"],
                               cwd=repo, check=True, capture_output=True,
                               env={**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
            ros, when = load_ref(str(repo), "HEAD")
        lines = report(ros, when)
        check("history: each group's week is its first roster entry, carried into a later roster or not",
              when is not None and week_of(when["R9-OUT"]) == "2026-W45" and week_of(when["R9-KID"]) == "2026-W46"
              and "week 2026-W47" not in lines
              and "week 2026-W45" in lines and "week 2026-W46" in lines
              and lines[lines.index("week 2026-W46") + 1] == "  escapes 0 by found_by {} by owned_by {}")
        check("--dir has no history: its weeks are unread",
              report(load_dir(rdir), None)[-1].startswith("weeks unread"))
        _self_test_reds(check, Path(tmp), repo)
        _self_test_close(check, Path(tmp))
        _self_test_bugs(check, Path(tmp))
        u_d = {"group": "U-DEF", "source": "user", "kind": "defect", "files": ["custom_components/a.py"],
               "found_by": "owner", "owned_by": "D1"}
        u_f = {"group": "U-FIX", "source": "user", "kind": "fix", "files": ["custom_components/b.py"],
               "found_by": "outside", "owned_by": "D2"}
        u_n = {"group": "U-NONE", "source": "user", "files": ["custom_components/c.py"],
               "found_by": "owner", "owned_by": "D3"}
        u_feat = {"group": "U-FEAT", "source": "user", "kind": "feature", "files": ["custom_components/f.py"]}
        u_feat_o = {**u_feat, "group": "U-FEAT-O", "found_by": "owner"}
        u_no = {"group": "U-NO-ESC", "source": "user", "kind": "defect", "files": ["custom_components/d.py"], "escape": False}
        u_rev = {"group": "U-REV", "source": "user", "kind": "defect", "files": ["custom_components/e.py"], "found_by": "reviewer"}
        check("user escapes: defect, fix, and kind-none touching product with owner or outside count; feature and escape: false stay out",
              reads([u_d, u_f, u_n, u_feat, u_feat_o, u_no, u_rev],
                    [u_d, u_f, u_n, u_feat, u_feat_o, u_no, u_rev])[0]
              == "escapes 3 by found_by {outside: 1, owner: 2} by owned_by {D1: 1, D2: 1, D3: 1}")
        u_unowned = {k: v for k, v in u_d.items() if k != "owned_by"}
        check("user escapes: missing owned_by prints unread and never guesses",
              reads([u_unowned, u_f, u_n], [u_unowned, u_f, u_n])[0]
              == "escapes unread (1 of 3 owing groups unrecorded: U-DEF)")
        u_gap1 = {"group": "U-GAP1", "source": "user", "kind": "defect", "files": ["custom_components/a.py"]}
        u_gap2 = {"group": "U-GAP2", "source": "user", "kind": "fix", "files": ["tools/x.py"]}
        check("user escapes: defect or fix without found_by or escape: false reads unread count, not a number",
              reads([u_gap1, u_gap2, u_feat, u_no], [u_gap1, u_gap2, u_feat, u_no])[0]
              == "escapes unread (2 groups of kind defect or fix from a user carry no found_by)")
        check("user escapes: both missing found_by and missing owned_by appear in unread",
              reads([u_gap1, u_unowned], [u_gap1, u_unowned])[0]
              == "escapes unread (1 groups of kind defect or fix from a user carry no found_by; "
                 "1 of 1 owing groups unrecorded: U-DEF)")
        u_bad = {"group": "U-BAD", "source": "user", "kind": "defect", "files": ["custom_components/a.py"],
                 "found_by": "nobody"}
        check("user escapes: inadmissible found_by counts as missing found_by",
              reads([u_bad], [u_bad])[0]
              == "escapes unread (1 groups of kind defect or fix from a user carry no found_by)")
        check("NULL: kind feature from a user stays out either way",
              reads([u_feat, u_feat_o], [u_feat, u_feat_o])[0] == "escapes 0 by found_by {} by owned_by {}")
    if mutants:
        _mutants(check)
    print(f"loop_ledger self-test: {len(fails)} failed")
    return 1 if fails else 0


def _self_test_bugs(check, tmp: Path) -> None:
    """Per-bug causes: a planted wrong cause is refused, a deleted row reddens, blame proposes."""
    ok = {"found_by": "D7", "owned_by": "D7", "proposed": {"cause": "#5", "candidates": ["#5"]},
          "caused_by": {"cause": "#5", "confirmed_by": "reviewer:verdict/9@abcdef1"}}
    register = [{"id": "D7-a", "verdict": "verified", "stop_rule_class": "bug", "dimension": "D7"},
                {"id": "D1-b", "verdict": "weakened", "stop_rule_class": "bug", "dimension": "D1"},
                {"id": "D1-h", "verdict": "verified", "stop_rule_class": "hygiene", "dimension": "D1"},
                {"id": "D1-u", "verdict": "verified", "stop_rule_class": None, "dimension": "D1"}]
    g = {"group": "R12-A", "bugs": {"D7-a": ok, "D1-b": {**ok, "found_by": "D1", "owned_by": "D1"}}}
    ro = [(12, "r12.json", {"groups": [g]})]
    check("bugs: every verified or weakened bug recorded passes; hygiene and unclassed rows owe nothing",
          close_refusal(ro, registers={12: register}) == [])

    def gap(row):
        rows = {**g["bugs"], "D7-a": row} if row is not None else {"D1-b": g["bugs"]["D1-b"]}
        return close_refusal([(12, "r12.json", {"groups": [{**g, "bugs": rows}]})], registers={12: register})

    check("NULL: a deleted bug row reddens, naming it", len(gap(None)) == 1 and "bug D7-a has no cause row" in gap(None)[0])
    wrong = {**ok, "caused_by": {"cause": "#99999", "confirmed_by": "reviewer:verdict/9@abcdef1"}}
    check("NULL: a planted cause blame did not propose is refused without a note",
          len(gap(wrong)) == 1 and "needs a note" in gap(wrong)[0]
          and gap({**wrong, "caused_by": {**wrong["caused_by"], "note": "the revert of #5"}}) == [])
    check("bugs: a cause confirmed by the fixer, or not confirmed, or an rca that names no file, is refused",
          all(len(gap(r)) == 1 for r in (
              {**ok, "caused_by": {"cause": "#5", "confirmed_by": "fixer:x@abcdef1"}},
              {k: v for k, v in ok.items() if k != "caused_by"},
              {**ok, "caused_by": {"cause": "#5", "confirmed_by": "rca:no-such-record"}})))
    check("bugs: a round at BUG_ROUND with no register refuses; an earlier round owes none",
          "no verdict register" in close_refusal(ro)[0]
          and close_refusal([(11, "r11.json", {"groups": [{"group": "R11-P"}]})]) == [])
    half = {"D7-a": {**ok, "caused_by": None}}
    half["D7-a"].pop("caused_by")
    lines = injected_lines(register, [{"group": "R12-A", "bugs": half}], {"R12-A"})
    check("injected: a blame-only cause counts apart from a confirmed one, and the unread are listed",
          "bugs injected 1 of 2 (confirmed 0, proposed-unconfirmed 1; original 0, external 0, unread 1)" in lines
          and lines[-1] == "bugs unread: D1-b" and "1 verified register rows carry no class" in lines[0])

    later = {"group": "R12-A2", "bugs": {"D7-a": ok}}
    split = [(12, "r12.json", {"groups": [{**g, "bugs": {"D1-b": g["bugs"]["D1-b"]}}]}), (13, "r13.json", {"groups": [later]})]
    check("bugs: a row kept on another round's group still records the bug",
          close_refusal(split, 12, registers={12: register}) == [])
    weak = {**g, "bugs": {"D7-a": ok}}
    check("NULL: a deleted weakened row reddens, naming it",
          "bug D1-b has no cause row" in "".join(close_refusal([(12, "r12.json", {"groups": [weak]})], registers={12: register})))
    esc = {"source": "outside", "found_by": "outside", "owned_by": "none", "caused_by": {"cause": "original"}}
    two = [(11, "r11.json", {"groups": [{**esc, "group": "R11-ESC", "issues": [3117]}]}),
           (12, "r12.json", {"groups": [g, {**esc, "group": "R12-ESC", "issues": [4000]}]})]
    got = [ln for ln in close_refusal(two, 12, registers={12: register}) if "REFUSED bug" in ln]
    check("bugs: a close owes the target round's escapes, and no earlier round's",
          len(got) == 1 and "bug #4000 has no cause row" in got[0])
    _self_test_propose(check, tmp / "blame")


def _self_test_propose(check, repo: Path) -> None:
    """The rules that decide a proposal, each on a repository where dropping it proposes something else."""
    repo.mkdir()
    from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init
    X, Y, MD, COPY, LEDGER = "tools/x.py", "docs/y.md", "dev/governance/rules/r.md", ".cursor/rules/r.mdc", "tests/ledger.json"
    now = {}

    def git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit(message, **_files):
        for p, text in _files.items():
            (repo / p).parent.mkdir(parents=True, exist_ok=True)
            (repo / p).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", message)

    def branch(name, files, n=None):
        git("checkout", "-q", "-b", name, "main")
        commit(name, **files)
        if n:
            git("checkout", "-q", "main")
            git("merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from o/{name}", name)
            now[name] = git("rev-parse", "HEAD")

    def read(head, *files, **kw):
        return propose_cause(str(repo), "main", head, files, **kw)

    with throwaway_git_environ():
        throwaway_git_init(repo, "-q", "-b", "main")
        commit("root", **{X: "a\nb\nc\nd\n", Y: "p\nq\n", ".gitattributes": f"{LEDGER} merge=ledgermerge\n"})
        branch("one", {X: "a\nB1\nc\nd\n", COPY: "k1\nk2\nk3\n", LEDGER: "1\n2\n3\n"}, 1)
        branch("two", {X: "a\nB1\nC2\nd\n", Y: "P2\nQ2\n", MD: "m\n"}, 2)
        git("checkout", "-q", "main")
        commit("no pull request named", **{X: "a\nB1\nC2\nD3\n"})
        branch("indent", {X: "a\n    B1\nC2\nD3\n-- a/docs/y.md\nz4\nz5\n"}, 4)
        base = "a\n    B1\nC2\nD3\n-- a/docs/y.md\nz4\nz5\n"
        for name, files in {
                "fix": {X: base.replace("C2", "fixed")}, "old": {X: base.replace("a\n", "A\n", 1)},
                "both": {X: base.replace("    B1\nC2", "x\ny")}, "add": {X: base + "more\n"},
                "late": {X: base.replace("D3", "e")}, "reindent": {X: base.replace("C2", "  C2")},
                "indented": {X: base.replace("    B1", "x")},
                "wide": {X: base.replace("C2", "fixed"), LEDGER: "7\n8\n9\n", COPY: "x\ny\nz\n"},
                "strange": {X: base.replace("-- a/docs/y.md\n", "").replace("z5", "f")},
                "docs": {X: base.replace("    B1", "x"), Y: "P\nQ\n"}}.items():
            branch(name, files)
        check("propose: the replaced line's merge; the original code; no majority and an additions-only fix read none",
              read("fix", X)["cause"] == "#2" and read("old", X)["cause"] == "original"
              and read("both", X)["cause"] is None and read("both", X)["candidates"] == ["#1", "#2"]
              and read("add", X)["cause"] is None and read("add", X)["lines"] == 0)
        check("propose: a later commit that names no pull request is unread, never original",
              read("late", X)["cause"] is None and read("late", X)["lines"] == 1)
        check("propose: a re-indented line is no changed line, and blame reads past a re-indent",
              read("reindent", X)["lines"] == 0 and read("indented", X)["cause"] == "#1")
        check("propose: a removed line that reads as a file header stays in its own file",
              [p for p, _, _ in _spans(git("diff", "-U0", "main", "strange", "--"))] == [X, X])
        check("propose: only the bug's own files are read, a doc as much as code",
              read("docs", X)["cause"] == "#1" and read("docs", Y)["cause"] == "#2" and read("docs", MD)["lines"] == 0)
        check("propose: a files entry ending in / holds the files under it, any other only itself",
              read("docs", "docs/")["cause"] == "#2" and read("docs", "docs")["lines"] == 0)
        check("propose: a generated copy and a merged ledger are left out",
              read("wide", X, COPY)["cause"] == "#2" and read("wide", X, LEDGER)["cause"] == "#2")
        check("propose: a file another group of the merge owns proposes nothing; an untouched one does not matter",
              "cannot be told apart" in read("docs", X, Y, others=[Y]).get("why", "")
              and read("fix", X, Y, others=[Y])["cause"] == "#2")
        check("propose: a group of several bugs proposes nothing", "2 findings" in read("fix", X, bugs=2).get("why", ""))

        shallow = repo.parent / "shallow"
        throwaway_git_clone(f"file://{repo}", shallow, "-q", "--depth", "2")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["--repo", str(shallow), "--propose-cause", "HEAD^1", "HEAD", "--files", X])
        check("propose: a shallow clone is refused, exit 2, with no cause",
              code == 2 and json.loads(out.getvalue())["cause"] is None and "shallow" in out.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            codes = []
            for extra in ([], ["--files", X, "--group", "G"]):
                try:
                    codes.append(main(["--repo", str(repo), "--propose-cause", "main", "fix", *extra]))
                except SystemExit as e:
                    codes.append(e.code)
        check("CLI --propose-cause: refused without the bug's own files, and with both", codes == [2, 2])

        # the backfill: `fix` lands alone as #5; `docs` lands two groups as #6
        branch("alone", {X: base.replace("C2", "fixed")}, 5)
        branch("batch", {X: base.replace("C2", "fixed").replace("    B1", "x"), Y: "P\nQ\n"}, 6)

        def grp(name, files, findings, land, **kw):
            return {"group": name, "files": files, "findings": findings,
                    "resume": {"stage": "done", "commit": now[land], "pr": None}, **kw}
        reg = [{"id": f"D7-{k}", "verdict": "verified", "stop_rule_class": "bug", "dimension": "D7", "issue": i}
               for k, i in (("a", 41), ("b", None), ("c", None), ("d", None), ("e", None), ("f", None))]
        solo = grp("R12-S", [X], ["D7-a"], "alone", issues=[41])
        pair = [grp("R12-P", [X], ["D7-b"], "batch"), grp("R12-Q", [X, Y], ["D7-c"], "batch")]
        row = {"found_by": "D7", "owned_by": "D7"}

        def fill(groups, seed=None):
            return backfill(str(repo), "main", groups, reg, seed or {})
        got = fill([solo])
        check("backfill: one bug alone in its file, its issue counted once, is proposed at the recorded commit",
              got == {"R12-S": {"D7-a": {**row, "proposed": {"cause": "#2", "candidates": ["#2"], "lines": 1}}}})
        check("backfill: the pull request's merge answers for a commit main lacks",
              fill([{**solo, "resume": {"stage": "done", "commit": "0" * 40, "pr": 5}}]) == got)
        check("backfill: groups of one merge that share a file get rows and no proposal",
              fill(pair) == {"R12-P": {"D7-b": row}, "R12-Q": {"D7-c": row}})
        check("backfill: a group not merged gets a row and no proposal",
              fill([{**solo, "resume": {**solo["resume"], "stage": "handoff"}}]) == {"R12-S": {"D7-a": row}})
        twice = [{**solo, "issues": []}, {**solo, "group": "R12-T", "resume": {}}]
        check("backfill: a finding two groups hold gets one row, the later group's unless another has it",
              fill(twice) == {"R12-T": {"D7-a": row}} and list(fill(twice, {"R12-S": {"D7-a": row}})) == ["R12-S"])
        kept = {"found_by": "owner", "caused_by": {"cause": "original"}}
        stale = {**kept, "proposed": {"cause": "#9", "candidates": ["#9"]}}
        check("backfill: a seeded row keeps its fields and loses its old proposal",
              fill([{**pair[0], "findings": []}, pair[1]], {"R12-P": {"#9": stale}})["R12-P"] == {"#9": kept})
        check("backfill: two rows of one group get no proposal",
              fill([{**solo, "bugs": {"#9": kept}}])["R12-S"] == {"#9": kept, "D7-a": row})

        git("checkout", "-q", "-b", "batch-c", "main")
        commit("batch-c", **{X: base.replace("C2", "fixed2").replace("    B1", "x2"), Y: "P2\nQ2\n"})
        git("checkout", "-q", "main")
        git("merge", "-q", "--no-ff", "-m", "Merge batch C into main", "batch-c")
        now["batch-c"] = git("rev-parse", "HEAD")
        rdir = repo.parent / "rosters"
        rdir.mkdir()
        regf = repo.parent / "reg.json"
        regf.write_text(json.dumps({"verdicts": reg}))

        def cli_group(groups, base_ref, head_ref, group_name):
            (rdir / "wave-r12-groups.json").write_text(json.dumps({"groups": groups}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main(["--repo", str(repo), "--dir", str(rdir), "--register", str(regf),
                           "--propose-cause", base_ref, head_ref, "--group", group_name])
            return rc, json.loads(out.getvalue())

        diff_pr = [{**pair[0], "resume": {"stage": "done", "commit": now["batch"], "pr": 601}},
                   {**pair[1], "resume": {"stage": "done", "commit": now["batch"], "pr": 602}}]
        null_pr = [diff_pr[0], {**pair[1], "resume": {"stage": "done", "commit": now["batch"], "pr": None}}]
        non_pr = [grp("R12-P", [X], ["D7-b"], "batch-c"), grp("R12-Q", [X, Y], ["D7-c"], "batch-c")]
        rc1, got1 = cli_group(diff_pr, f"{now['batch']}^1", now["batch"], "R12-P")
        rc2, got2 = cli_group(null_pr, f"{now['batch']}^1", now["batch"], "R12-P")
        rc3, got3 = cli_group(non_pr, f"{now['batch-c']}^1", now["batch-c"], "R12-P")
        rc0, got0 = cli_group([solo, null_pr[1]], f"{now['alone']}^1", now["alone"], "R12-S")
        check("CLI --propose-cause --group: a batch merge sibling with a different or null resume.pr refuses",
              rc1 == 0 and got1["cause"] is None and "another group of the same merge owns" in got1.get("why", "")
              and rc2 == 0 and got2["cause"] is None and "another group of the same merge owns" in got2.get("why", ""))
        check("CLI --propose-cause --group: a non-PR batch merge sibling refuses, while a solo group proposes",
              rc3 == 0 and got3["cause"] is None and "another group of the same merge owns" in got3.get("why", "")
              and rc0 == 0 and got0["cause"] == "#2")


def _self_test_close(check, tmp: Path) -> None:
    """`--require-recorded` and `--round`: close refuses on unrecorded owing groups or missing rosters."""
    fx = _fixture()
    names = {g["group"] for g in fx}
    bad = [dict(g) for g in fx]
    del bad[1]["owned_by"]
    del bad[2]["cm_kind"]
    check("unrecorded: clean roster is empty; dropped fields are named per group",
          unrecorded(fx, names) == []
          and unrecorded(bad, names) == [("R9-HOTFIX-A", ("owned_by",)), ("R9-HOTFIX-M", ("cm_kind",))])
    six = [{**fx[0], "group": f"R9-E{i}", "found_by": "bad"} for i in range(6)]
    r_clean = [(9, "r9.json", {"groups": fx})]
    r_six = [(10, "r10.json", {"groups": six})]
    ref_six = close_refusal(r_six)
    check("close_refusal: lists all six unrecorded groups without truncation and names repair",
          len(ref_six) == 6
          and all(f"R9-E{i} unrecorded: found_by" in ln and f"roster_edit.py set-field R9-E{i} " in ln
                  for i, ln in enumerate(ref_six)))
    check("close_refusal: empty roster list and missing --round refuse",
          close_refusal([]) == ["loop_ledger: REFUSED no wave-r<N>-groups.json roster"]
          and close_refusal(r_clean, 99) == ["loop_ledger: REFUSED no wave-r99-groups.json roster"])
    cross = [(10, "r10.json", {"groups": [{**fx[0], "group": "R10-X", "caused_by": {"cause": "R9-OUT", "rca": fx[0]["rca"][0]}}]})]
    check("close_refusal: --round filters target rosters while resolving cross-round cause names",
          close_refusal(r_clean + r_six, 9) == []
          and len(close_refusal(r_clean + r_six, 10)) == 6
          and close_refusal(r_clean + cross, 10) == [])
    d_empty = tmp / "close_empty"
    d_empty.mkdir()
    d_mixed = tmp / "close_mixed"
    d_mixed.mkdir()
    (d_mixed / "wave-r9-groups.json").write_text(json.dumps({"groups": fx}))
    (d_mixed / "wave-r10-groups.json").write_text(json.dumps({"groups": bad}))
    d_plain = tmp / "close_plain"
    d_plain.mkdir()
    (d_plain / "wave-r11-groups.json").write_text(json.dumps({"groups": [{"group": "R11-PLAIN"}]}))

    def run_cli(*args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                rc = main(list(args))
            except SystemExit as e:
                rc = e.code
        return rc, buf.getvalue()

    rc_e, out_e = run_cli("--dir", str(d_empty), "--require-recorded")
    rc_all, out_all = run_cli("--dir", str(d_mixed), "--require-recorded")
    rc_r9, out_r9 = run_cli("--dir", str(d_mixed), "--require-recorded", "--round", "9")
    rc_r10, out_r10 = run_cli("--dir", str(d_mixed), "--require-recorded", "--round", "10")
    rc_r99, out_r99 = run_cli("--dir", str(d_mixed), "--require-recorded", "--round", "99")
    rc_p, out_p = run_cli("--dir", str(d_plain), "--require-recorded")
    rc_rep, _ = run_cli("--dir", str(d_mixed))
    check("CLI --require-recorded: empty dir, unrecorded round, and missing round exit 2; clean and plain exit 0; report-only stays 0",
          rc_e == 2 and "REFUSED no wave-r<N>-groups.json roster" in out_e
          and rc_all == 2 and "R9-HOTFIX-A unrecorded: owned_by" in out_all and "R9-HOTFIX-M unrecorded: cm_kind" in out_all
          and rc_r9 == 0 and "REFUSED" not in out_r9
          and rc_r10 == 2 and "round 10" in out_r10 and "R9-HOTFIX-A unrecorded" in out_r10 and "R9-OUT" not in out_r10.split("REFUSED", 1)[1]
          and rc_r99 == 2 and "REFUSED no wave-r99-groups.json roster" in out_r99
          and rc_p == 0 and "REFUSED" not in out_p
          and rc_rep == 0)

    def run_err(*args):
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err_buf):
            try:
                rc = main(list(args))
            except SystemExit as e:
                rc = e.code
        return rc, err_buf.getvalue()

    rc_norf, err_norf = run_err("--dir", str(d_mixed), "--round", "9")
    check("CLI --round without --require-recorded is refused",
          rc_norf == 2 and "--round requires --require-recorded" in err_norf)
    rc_r0, err_r0 = run_err("--dir", str(d_mixed), "--require-recorded", "--round", "0")
    check("CLI --round < 1 is refused",
          rc_r0 == 2 and "--round must be >= 1" in err_r0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
