#!/usr/bin/env python3
"""The round's plan page: plan.json and the roster drawn as one HTML file.

    python3 tools/plan/replan.py --out plan.json
    python3 tools/audit/seat/plan_page.py --plan plan.json --html plan.html \
        [--repo .] [--roster-ref REF] [--roster-path PATH] \
        [--gh-repo OWNER/REPO] [--github-snapshot snapshot.json] [--no-fetch]
    python3 tools/audit/seat/plan_page.py --self-test

It draws; it does not plan. Every schedule fact on the page -- each group's
start, finish, wave and lane; the critical path; the stamps; the closure; the
duration model -- is read from `plan.json`, which `tools/plan/replan.py`
writes. A second computation would be a second answer, and the page would
disagree with the plan it claims to show. `plan_table.py` is the markdown
artifact over the roster alone; this is the page over the plan.

What it reads live is display state, not schedule: the roster (through
`roster_lib`, at the plan's own `generated.roster_ref` unless `--roster-ref`
names another; an `origin/` ref is fetched first unless `--no-fetch`). It reads
from GitHub the issue states, the open pull requests and the merged
pull-request titles, heads and merge commits. GitHub is read with `gh`, or from
a `--github-snapshot` JSON file of the same shape:
{"issues": [{number, title, state}],
"open_prs": [{number, head_ref, title}], "merged_prs": [{number, title,
head_ref, merge_commit_sha, merged_at}]}.

REFUSALS (exit 1): a plan `replan.stale_reason` calls stale -- its roster
blob is not the roster's blob at the ref now --, a plan `replan.check_plan`
refuses (a plan recording no duration model among them). Also refused: an
`origin/` roster ref that cannot be fetched. The freshness rule is
replan.py's, so `--check` and this page cannot disagree about which plans
are current. A refusal writes the
UNAVAILABLE page to `--html`: a heading naming what could not be read, every
figure a dash, no table -- never a page of zeros, and never a stale page left
in place as if current. `state_docs.py --plan` publishes this page beside the
plan table, keeping the last good page at the state ref when one exists.

Status classes, one per group:
  `done`    resume.stage in roster_lib.DONE_STAGES, or a discharged group (a
            merged carries-open one with every carry marked). Labelled with the
            PR it merged through (merge commit first, then the latest merged PR
            that answers for the group, then the commit's sha8, else
            "folded into another group").
  `live`    the plan's groups[g].live (queued for a slot when the group is not
            inherited and the plan starts it later than the replan instant).
  `partial` a merged `R<N>-GROUP:` titled PR delivered part of an open group.
  `blocked` an `after` target still gates it (`roster_lib.gates`; a discharged
            one does not), and nothing of it merged.
  `held`    resume.stage is a human disposition (roster_lib.DISPOSITION:
            absorbed, carries-open, deferred, ...), labelled with that word and,
            for an absorbed group, the group it went to (`absorbed_into`). It is
            neither merged nor ready to dispatch. A discharged one is done.
  `ready`   everything else.
A branch answers for a group by `roster_lib.group_for_branch`, then by its
last segment against the tails of the roster's `resume.branch` values (as it
is, then with every `-pr` in it removed): `fix/r10-ci-layout-g` names
R10-CI-LAYOUT only that way. A PR whose branch answers for no group goes to the
one roster group id its title names.

The round's phases (`plan_phases.py`, its file under `dev/programme/round<N>/`)
are drawn below the group lanes. `--phases FILE` names the file. Without it, the
file of the plan's own round is taken, and none if that round has no file. Only
a plan naming no round takes the highest-numbered round's file. An invalid file
is its section's PHASES UNAVAILABLE, never the page's.

`--self-test` drives every arm from fixtures in a throwaway repository, and
never reaches GitHub: the fetch is replaced by one that fails the test.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import html
import io
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

_SEAT = Path(__file__).resolve().parent
sys.path.insert(0, str(_SEAT))
sys.path.insert(0, str(_SEAT.parents[1] / "plan"))
import roster_lib  # noqa: E402 -- the one roster reader
import replan  # noqa: E402 -- the one owner of plan.json and its freshness
sys.path.insert(0, str(_SEAT.parents[1] / "ci"))
import batch_build  # noqa: E402  CODEOWNERS & Track B predicates
import prelude  # noqa: E402 -- Track A/B/S admission predicates
sys.path.insert(0, str(_SEAT.parent))
import merge_throughput as mt  # noqa: E402 -- the flow board's computations
import bottleneck_check  # noqa: E402 -- its alerts; 0.6, 0.7 and 2 h are also typed here
import plan_phases  # noqa: E402 -- the round's phases file and its section

SELF = "tools/audit/seat/plan_page.py"
sys.path.insert(0, str(_SEAT.parents[1] / "policy"))
from budget_raise_gate import RECORD_ISSUES  # noqa: E402 -- the one record-issue definition
# The programme's record issues (#201, and its continuation past GitHub's
# 2,500-comment cap): the open-issue count leaves them out, because they stay
# open for the whole programme by design. The page names the live one.
TRACKING_ISSUES = frozenset(RECORD_ISSUES)
TRACKING_ISSUE = RECORD_ISSUES[-1]
_ROUND_PREFIX = re.compile(r"\AR\d+-")
# roster_lib owns the group-id shape (a lower-case segment included: `R11-SEAM-store-cells`)
_GROUP_ID = re.compile(rf"\b(?:{roster_lib.GROUP_NAME})\b")
_DELIVERY_TITLE = re.compile(rf"\A({roster_lib.GROUP_NAME}):")
_ISO = "%Y-%m-%dT%H:%M:%SZ"
# The swimlanes' floor on a narrow screen: px per hour of timeline.
LANE_MIN_PX_PER_HOUR = 6
# Three-Route Hybrid routing (R12-OWNER-MERGE-METHODS), anchored to prelude.py.
_TRACK_S_CLAIMS = batch_build.CLAIM_FILES
_CODEOWNERS_FILE = _SEAT.parents[2] / ".github" / "CODEOWNERS"
_CODEOWNERS_RULES = batch_build.parse_codeowners(
    _CODEOWNERS_FILE.read_text(encoding="utf-8") if _CODEOWNERS_FILE.is_file() else ""
)
_PROD_LANES = frozenset({
    "CORE", "CO", "LE", "UX", "Core", "Learner", "Product UX",
    "Solver", "DHW", "Actuation",
})
_BATCH_BRANCH = re.compile(
    r"(?:^|/)(?:r\d+-)?batch-([a-z0-9][a-z0-9-]*?)(?:-r\d+|-v\d+.*)?$", re.I)
_BATCH_TITLE = re.compile(
    r"\b((?:Tools\s+)?Batch\s+[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b")
_TRACK_LABELS = {
    "A": "Track A (LIGHT)",
    "B": "Track B (Batch)",
    "S": "Track S (Serial)",
}
_BATCH_PALETTE_SIZE = 6


def _t(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, _ISO)


def short(group: str) -> str:
    """A group id without its round prefix: `R10-CI-LAYOUT` -> `CI-LAYOUT`."""
    return _ROUND_PREFIX.sub("", group)


def _stage(group: dict) -> str | None:
    return (group.get("resume") or {}).get("stage")


# ------------------------------------------------------------------- GitHub

def fetch_github(gh_repo: str) -> dict:
    """The snapshot this page reads, from `gh`. Not the only network use:
    `main` also runs `git fetch` for an `origin/` ref unless `--no-fetch`."""
    def gh(*args: str) -> str:
        return subprocess.run(["gh", *args], check=True, capture_output=True,
                              text=True).stdout

    issues = json.loads(gh("issue", "list", "-R", gh_repo, "--state", "all",
                           "--limit", "20000", "--json", "number,title,state"))
    open_prs = [{"number": p["number"], "head_ref": p["headRefName"],
                 "title": p["title"]}
                for p in json.loads(gh("pr", "list", "-R", gh_repo, "--state", "open",
                                       "--limit", "1000", "--json",
                                       "number,headRefName,title"))]
    # Every merged PR, no list cap: closed pulls carrying a merged_at.
    text = gh("api", "--paginate",
              f"repos/{gh_repo}/pulls?state=closed&per_page=100")
    dec, i, pulls = json.JSONDecoder(), 0, []
    while i < len(text):
        if text[i].isspace():
            i += 1
            continue
        page, i = dec.raw_decode(text, i)
        pulls.extend(page)
    merged = [{"number": p["number"], "title": p["title"],
               "head_ref": p["head"]["ref"], "merge_commit_sha": p.get("merge_commit_sha"),
               "merged_at": p["merged_at"]} for p in pulls if p.get("merged_at")]
    return {"issues": issues, "open_prs": open_prs, "merged_prs": merged}


def _fetch_or_offline(fetch, gh_repo: str) -> dict:
    """`fetch`, or an empty snapshot flagged `offline` when `gh` is missing or
    refuses: the page still draws, and the issues chart says it is omitted."""
    try:
        return fetch(gh_repo)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"plan_page: GitHub unavailable ({type(exc).__name__}); issue state "
              f"and the issues chart are omitted", file=sys.stderr)
        return {"issues": [], "open_prs": [], "merged_prs": [], "offline": True}


# -------------------------------------------------------------------- model

def group_of_branch(roster: dict, branch: str) -> str | None:
    """roster_lib's lookup first; the tail of a roster `resume.branch` only as
    the fallback (it is what maps `fix/r10-ci-layout-g` to R10-CI-LAYOUT)."""
    found = roster_lib.group_for_branch(roster, branch)
    if found or not branch:
        return found
    tails = {}
    for g in roster.get("groups", []):
        b = (g.get("resume") or {}).get("branch") or ""
        if b:
            tails[b.rsplit("/", 1)[-1]] = g["group"]
    tail = branch.rsplit("/", 1)[-1]
    return tails.get(tail) or tails.get(tail.replace("-pr", ""))


def group_of_pr(roster: dict, branch: str, title: str) -> str | None:
    """The group a PR answers for: by branch, else the one roster group id its
    title names (`... (R10-PREPR-CAP)`; #2528's branch names no group)."""
    found = group_of_branch(roster, branch)
    if found:
        return found
    ids = set(roster_lib.groups_of(roster))
    named = {m for m in _GROUP_ID.findall(title or "") if m in ids}
    return named.pop() if len(named) == 1 else None


def merged_pr(group: str, commit: str | None, by_sha: dict, by_group: dict):
    """The PR a done group landed through: by merge commit, else by branch."""
    if commit and len(commit) >= 7:
        for sha, n in by_sha.items():
            if sha.startswith(commit) or commit.startswith(sha[:len(commit)]):
                return n
    return by_group.get(group)


def _plain_key(key: list) -> str:
    """A sort key (replan's `sort_key`, always a list) as plain values: a null
    reads as a dash, never a Python repr."""
    return ", ".join("—" if v is None else str(v) for v in key)


def _wave_text(wave) -> str:
    """A group's wave for a tooltip or attribute: a dash when it has none."""
    return "—" if wave is None else str(wave)


def _norm_track(raw) -> str | None:
    if not isinstance(raw, str):
        return None
    val = raw.strip().upper().removeprefix("TRACK ").strip()
    return val if val in _TRACK_LABELS else None


def group_track(entry: dict, pg: dict | None = None) -> str:
    """Route a group under the Three-Route Hybrid Policy (R12-OWNER-MERGE-METHODS).

    Reads `tools/ci/prelude.py` predicates as the single source of truth:
    Track S (mandatory serial exception) for budget raises, code-owned policy
    paths, `.github/`, golden claim files, or owner-gated work; Track B
    (bounded joined batch) for production files or `tests/`/`tools/coverage/`
    that trigger `coverage`; Track A (fast-path `LIGHT`) otherwise.
    """
    explicit = _norm_track((pg or {}).get("track")) or _norm_track(entry.get("track"))
    if explicit:
        return explicit
    files = [str(p) for p in (*(entry.get("files") or []), *(entry.get("hot_files") or [])) if p]
    if entry.get("owner_gate") or any(
            p.endswith("_budgets.json") or p in _TRACK_S_CLAIMS
            or (p.startswith("tests/golden/") and p.endswith("claimed_drift.txt"))
            or batch_build.is_codeowned(p, _CODEOWNERS_RULES) for p in files):
        return "S"
    if any(batch_build.is_track_b_file(p) for p in files):
        return "B"
    if not files and (entry.get("kind") == "feature" or entry.get("lane") in _PROD_LANES):
        return "B"
    return "A"


def _fmt_batch_label(raw: str) -> str:
    s = str(raw).strip()
    if not s:
        return ""
    if s.lower().startswith(("batch ", "tools batch ")) or (s.startswith("B") and s[1:].isdigit()):
        return s
    if s.isdigit():
        return f"B{s}"
    return f"Batch {s.upper()}"


def resolve_batches(roster: dict, plan: dict, snap: dict | None,
                    rows: list) -> tuple[list[dict], dict[str, dict]]:
    """Collect visual merge batches from PR titles, roster fields, and `plan.json`.

    Solo single-group `plan.json` batches with no explicit name stay unbatched
    so the chart highlights genuine multi-group or named batches without noise.
    Returns `(batches, batch_by_group)` over scheduled open rows.
    """
    row_by_g = {r["g"]: r for r in rows}
    sched = {r["g"] for r in rows if r["st"] != "done" and r["start"]}
    if not sched:
        return [], {}
    G = roster_lib.groups_of(roster) if roster else {}
    claimed: set[str] = set()
    raw_batches: list[dict] = []

    def _add(label: str, members: list[str], at: str | None = None,
             pr: str | None = None, track: str | None = None,
             order: int | None = None, source: str = "plan") -> None:
        mems = sorted(g for g in dict.fromkeys(members) if g in sched and g not in claimed)
        if not mems:
            return
        claimed.update(mems)
        raw_batches.append({
            "label": label, "members": mems, "at": at, "pr": pr,
            "explicit_track": _norm_track(track), "explicit_order": order,
            "source": source,
        })

    # 1. Open batch PRs naming >= 2 scheduled open groups in their title.
    for p in sorted((snap or {}).get("open_prs") or [], key=lambda x: x.get("number", 0)):
        title = p.get("title") or ""
        bm = _BATCH_TITLE.search(title)
        if not bm:
            continue
        named = [m for m in _GROUP_ID.findall(title) if m in sched and m not in claimed]
        if len(dict.fromkeys(named)) >= 2:
            _add(bm.group(1), named, pr=f"#{p['number']}", source="pr")

    # 2. Explicit roster `batch`/`batch_id` fields, or >= 2 open groups sharing a batch branch.
    by_roster_batch: dict[str, list[str]] = {}
    by_branch_batch: dict[str, list[str]] = {}
    for g in sorted(sched):
        if g in claimed or g not in G:
            continue
        entry = G[g]
        eb = entry.get("batch") or entry.get("batch_id")
        if eb:
            by_roster_batch.setdefault(_fmt_batch_label(str(eb)), []).append(g)
            continue
        br = (entry.get("resume") or {}).get("branch") or ""
        m = _BATCH_BRANCH.search(br)
        if m:
            by_branch_batch.setdefault(_fmt_batch_label(m.group(1)), []).append(g)
    for lab, mems in sorted(by_roster_batch.items()):
        _add(lab, mems, source="roster")
    for lab, mems in sorted(by_branch_batch.items()):
        if len(mems) >= 2:
            _add(lab, mems, source="roster")

    # 3. Multi-group or explicitly named batches from `plan.json`.
    for b in plan.get("batches") or []:
        mems = [g for g in (b.get("groups") or []) if g in sched and g not in claimed]
        explicit_name = b.get("label") or b.get("name")
        if len(mems) >= 2 or (mems and (explicit_name or b.get("pr"))):
            lab = _fmt_batch_label(str(explicit_name or b.get("id", "")))
            pr_val = b.get("pr")
            pr_str = (f"#{pr_val}" if isinstance(pr_val, int) else (str(pr_val) if pr_val else None))
            _add(lab, mems, at=b.get("at"), pr=pr_str,
                 track=b.get("track"), order=b.get("order"), source="plan")

    if not raw_batches:
        return [], {}

    batches: list[dict] = []
    for rb in raw_batches:
        mems = rb["members"]
        finishes = [row_by_g[g]["finish"] for g in mems if row_by_g[g].get("finish")]
        at = rb["at"] or (max(finishes) if finishes else None)
        tracks = {row_by_g[g].get("track", "B") for g in mems}
        if rb["explicit_track"]:
            trk = rb["explicit_track"]
            mixed = len(tracks) > 1
            trk_lab = _TRACK_LABELS[trk]
        elif "S" in tracks:
            trk, mixed = "S", len(tracks) > 1
            trk_lab = "Track S (Serial split)" if len(mems) > 1 else _TRACK_LABELS["S"]
        elif "B" in tracks:
            trk, mixed = "B", "A" in tracks
            trk_lab = "Track B (mixed A+B)" if mixed else _TRACK_LABELS["B"]
        else:
            trk, mixed = "A", False
            trk_lab = _TRACK_LABELS["A"]
        waves = sorted({row_by_g[g]["wave"] for g in mems if row_by_g[g].get("wave") is not None})
        batches.append({
            "label": rb["label"], "members": mems, "at": at, "pr": rb["pr"],
            "track": trk, "track_label": trk_lab, "mixed": mixed,
            "waves": waves, "source": rb["source"], "explicit_order": rb["explicit_order"],
        })

    batches.sort(key=lambda b: (
        b["explicit_order"] if b["explicit_order"] is not None else 999999,
        b["at"] or "",
        b["label"],
    ))
    by_group: dict[str, dict] = {}
    for idx, b in enumerate(batches):
        b["order"] = idx + 1
        b["key"] = f"batch-{idx + 1}"
        b["color_idx"] = idx % _BATCH_PALETTE_SIZE
        for g in b["members"]:
            by_group[g] = b
    return batches, by_group


def build_rows(roster: dict, plan: dict, snap: dict) -> list:
    """One row per roster group: status, PR, issues, blockers, schedule."""
    G = roster_lib.groups_of(roster)
    PG = plan["groups"]
    demoted = set((plan.get("generated") or {}).get("demoted_live") or [])
    start0 = plan["generated"]["start"]
    crit = set(plan["critical_path"])
    # `done` holds what the roster's `is_open` calls closed (done stages,
    # `absorbed`, `refused`, `deferred`): no blocker, part or schedule is drawn.
    # Which after-edge gates is `roster_lib.gates` (a deferred one does).
    # `merged` is the narrower class that renders done; an absorbed group stays
    # held, naming the group it went to.
    # A discharged group (replan's `discharged`: merged, carries-open, every
    # carry marked) is closed in the plan, so it renders merged and clears the
    # edges on it; the roster's own stage is left as written.
    discharged = {g for g in G if (PG.get(g) or {}).get("discharged")}
    done = {g for g in G if not roster_lib.is_open(G[g])} | discharged
    merged = {g for g in done if _stage(G[g]) in roster_lib.DONE_STAGES} | discharged

    open_pr: dict = {}
    for p in sorted(snap["open_prs"], key=lambda p: p["number"]):
        g = group_of_pr(roster, p["head_ref"], p.get("title", ""))
        if g:
            open_pr.setdefault(g, []).append(p["number"])
    delivered: dict = {}
    by_sha, by_group = {}, {}
    for p in sorted(snap["merged_prs"], key=lambda p: p["merged_at"]):
        m = _DELIVERY_TITLE.match(p["title"])
        if m and m.group(1) in G:
            delivered.setdefault(m.group(1), []).append(p["number"])
        if p.get("merge_commit_sha"):
            by_sha[p["merge_commit_sha"]] = p["number"]
        g = group_of_pr(roster, p["head_ref"], p.get("title", ""))
        if g:
            by_group[g] = p["number"]  # the latest merge for the group
    state = {i["number"]: i for i in snap["issues"]}
    # A hotfix that a critical-path group waits on holds the path, whether or
    # not the longest chain runs through it: the same gating edges as `blk`.
    # A discharged predecessor is in `done`, which the row's `hot` excludes.
    gating_crit = {a for c in crit if c in G for a in G[c].get("after") or []
                   if a in G and roster_lib.gates(G[a])}

    rows = []
    for g, entry in G.items():
        pg = PG[g]
        # An edge gates by the predecessor's stage (`roster_lib.gates`), except
        # that a discharged predecessor is closed work, as replan reads it.
        blk = [a for a in entry.get("after") or []
               if a in G and a not in discharged and roster_lib.gates(G[a])]
        if g in done:
            blk = []  # a merged group waits on nothing (the legend's not-yet-done rule)
        # A closed group delivered no part of an open one: the label
        # and the strip's count share this one predicate.
        part = [] if g in done else sorted(delivered.get(g) or [])
        sfx = f", part merged #{', #'.join(map(str, part))}" if part else ""
        pr = ", ".join(f"#{n}" for n in open_pr.get(g, [])) or "—"
        if g in merged:
            commit = (entry.get("resume") or {}).get("commit")
            n = merged_pr(g, commit, by_sha, by_group)
            st = "done"
            if n:
                label, pr = f"merged PR #{n}", f"#{n}"
            elif commit:
                label, pr = f"merged at {commit[:8]}", "merged"
            else:
                label, pr = "folded into another group (no merge of its own)", "merged"
            if g in discharged:
                owed = [n for n in entry.get("issues") or []
                        if (state.get(n) or {}).get("state") == "OPEN"]
                label += ", every carry discharged" + (
                    f"; record owed: close or re-own #{', #'.join(map(str, owed))}, "
                    "then set-stage done" if owed else "; record owed: set-stage done")
        elif _stage(entry) in roster_lib.DISPOSITION:
            st = "held"
            into = entry.get("absorbed_into")
            label = _stage(entry) + (f" into {short(into)}" if into else "") + sfx
        elif pg.get("live"):  # replan's liveness (groups[g].live): the stage word, or refs and open PRs
            st = "live"
            queued = not pg.get("inherited") and pg["start"] > start0
            word = _stage(entry) if _stage(entry) in replan.LIVE_STAGES else "running (open PR or work ref)"
            label = word + (", queued for a slot" if queued else "") + sfx
        elif blk and not part:
            st, label = "blocked", "waiting on " + ", ".join(map(short, blk))
        elif part:
            st = "partial"
            label = (f"part merged #{', #'.join(map(str, part))}, residual open"
                     + (", waiting on " + ", ".join(map(short, blk)) if blk else ""))
        else:
            st, label = "ready", "ready"
        if g in demoted:
            label += f", stage word {_stage(entry)} has no ref or PR"
        fixes = set(entry.get("fixes") or [])
        rows.append({
            "g": g, "lane": pg["lane"], "st": st, "label": label, "pr": pr,
            # The tier is the plan's computed dispatch priority (replan.py's
            # dispatch_tier, named by replan.TIER_LEGEND); a done group has none.
            # Why it is that tier and why it starts when it does are the plan's own words (`tier_reason`, `start_reason`).
            "tier": pg.get("tier"),
            "why": "; ".join(x for x in (
                pg.get("tier_reason"), pg.get("start_reason"), pg.get("duration_basis"),
                f"sort key {_plain_key(pg['sort_key'])}" if pg.get("sort_key") else None) if x),
            "issues": [(n, n in fixes, (state.get(n) or {}).get("state") != "CLOSED",
                        (state.get(n) or {}).get("title", ""))
                       for n in entry.get("issues") or []],
            "blk": blk, "desc": roster_lib.one_line_brief(entry, 170),
            "crit": g in crit,
            "hot": g in gating_crit and g not in done and roster_lib.is_hotfix(entry),
            "part": bool(part),
            # An owner-stated price is the owner's word, not a measurement: the row says so.
            "owner_priced": bool(pg.get("owner_priced")),
            "track": group_track(entry, pg),
            "plan_batch": pg.get("batch"),
            "wave": None if g in done else pg["wave"],
            "start": None if g in done else pg["start"],
            "finish": None if g in done else pg["finish"]})
        if pg.get("done"):  # done, or held behind a deferral: nothing to draw
            rows[-1].update(wave=None, start=None, finish=None)
    rows.sort(key=lambda r: (r["st"] != "done", r["finish"] or "", r["g"]))
    return rows


# ---------------------------------------------------------------------- svg

STAMP_LABEL_PX_PER_CHAR = 6.4  # a 10px bold label's advance, as the pause label's


def stamp_label_layout(marks: list, max_x: float | None = None) -> list:
    """`[(tx, row, version, anchor, lx)]`: each stamp's label in the first row
    free of intersecting label spans, flipping to `text-anchor="end"` near
    `max_x` so no stamp label overlaps another or clips outside the SVG."""
    placed: list[list[tuple[float, float]]] = []
    out = []
    for x, version in sorted(marks, key=lambda m: m[0]):
        width = len(version) * STAMP_LABEL_PX_PER_CHAR + 4
        if max_x is not None and x + 3 + width > max_x and x - 3 - width >= 0:
            anchor, tx, span_l, span_r = "end", x - 3, x - 3 - width, x
        else:
            anchor, tx, span_l, span_r = "start", x + 3, x, x + 3 + width
        row = next((i for i, ivs in enumerate(placed)
                    if all(b <= span_l or span_r <= a for a, b in ivs)), len(placed))
        if row == len(placed):
            placed.append([])
        placed[row].append((span_l, span_r))
        out.append((tx, row, version, anchor, x))
    return out


def stamp_label_rows(marks: list) -> list:
    """`[(x, row, version)]`: each stamp's label in the first row whose last
    label ends left of it, so two stamps close on the axis never print one
    label over the other (#4172). Row 0 sits under the lanes; each next row 12px
    lower."""
    return [(lx, row, version) for _, row, version, _, lx in stamp_label_layout(marks)]


def time_axis(plan: dict) -> tuple[dt.datetime, dt.datetime]:
    """The plan's time axis, `(start, end)`: the swimlanes' and the phases'.
    It runs to closure, which is the later of the round-close stamp and the
    last post-closure step, so no stamp lies past it."""
    return _t(plan["generated"]["start"]), max(
        [_t(plan["summary"]["closure"] or plan["generated"]["start"])]
        + [_t(g["finish"]) for g in plan["groups"].values()
           for _ in [0] if not plan["summary"]["closure"] and g.get("finish")]
        + [_t(plan["summary"]["post_closure_finish"])
           for _ in [0] if plan["summary"].get("post_closure_finish")])


def _pill_layout(items: list[tuple[float, str, object]], max_x: float,
                 px_per_char: float = STAMP_LABEL_PX_PER_CHAR,
                 pad: float = 8.0, min_x: float = 0.0) -> list[tuple[float, int, str, str, float, object]]:
    """Collision-free multi-row placement for axis pills: `[(tx, row, label, anchor, lx, payload)]`."""
    placed: list[list[tuple[float, float]]] = []
    out = []
    for x, label, payload in sorted(items, key=lambda it: (it[0], it[1])):
        width = len(label) * px_per_char + pad
        if x + 3 + width > max_x and x - 3 - width >= min_x:
            anchor, tx, span_l, span_r = "end", x - 3, x - 3 - width, x
        else:
            tx_start = max(min_x, x + 3)
            anchor, tx, span_l, span_r = "start", tx_start, tx_start - 2, tx_start + width
        row = next((i for i, ivs in enumerate(placed)
                    if all(b <= span_l or span_r <= a for a, b in ivs)), len(placed))
        if row == len(placed):
            placed.append([])
        placed[row].append((span_l, span_r))
        out.append((tx, row, label, anchor, x, payload))
    return out


def swimlanes(plan: dict, rows: list, pauses: list | None = None,
              batches: list[dict] | None = None,
              batch_by_group: dict[str, dict] | None = None) -> tuple[str, int]:
    """The SVG chart on the plan's time axis; and how many critical-path links
    it draws (a link crossing more than one lane or two hours is left to the
    ◆ marks and the caption). `pauses` (default: the plan's own
    `capacity.pauses`) are shaded across every lane, each labelled with its
    reason: no seat runs inside one. Wave markers and multi-group/named batch
    brackets are drawn when present and omitted cleanly otherwise."""
    now, end = time_axis(plan)
    slots = plan["generated"]["caps"]["slots"]
    span_h = max(1.0, (end - now).total_seconds() / 3600)
    W, LW, RH = 1180, plan_phases.AXIS_LW, 24
    # A phone never shrinks the lanes (tvofi 2026-12-07): the chart is drawn
    # at least its own width, so a lane is never under RH px, and at least
    # LANE_MIN_PX_PER_HOUR px per hour; a narrower screen scrolls the timeline.
    min_w = max(W, math.ceil(W * span_h * LANE_MIN_PX_PER_HOUR / (W - LW - 20)))

    def px(t: dt.datetime) -> float:
        return LW + (t - now).total_seconds() / 3600 / span_h * (W - LW - 20)

    if batches is None or batch_by_group is None:
        batches, batch_by_group = resolve_batches({}, plan, None, rows)

    segs_of = {n: [(_t(a), _t(b)) for a, b in g["segments"]]
               for n, g in plan["groups"].items() if g.get("segments")}
    open_rows = [dict(r, s=_t(r["start"]), f=_t(r["finish"]),
                      segs=segs_of.get(r["g"]) or [(_t(r["start"]), _t(r["finish"]))])
                 for r in rows if r["st"] != "done" and r["start"]]
    open_set = {r["g"] for r in open_rows}
    lanes = list(replan.LANES) + sorted({r["lane"] for r in open_rows} - set(replan.LANES))
    tracks_of: dict = {lane: [] for lane in lanes}
    for r in open_rows:
        for track in tracks_of[r["lane"]]:
            if all(r["s"] >= o["f"] or r["f"] <= o["s"] for o in track):
                track.append(r)
                break
        else:
            tracks_of[r["lane"]].append([r])

    wave_items = [w for w in (plan.get("waves") or [])
                  if w.get("opens") and any(g in open_set for g in (w.get("groups") or []))]
    wave_strip_h = 22 if wave_items else 0
    wave_y = 34 + 52 + 6
    parts, ypos, y = [], {}, wave_y + wave_strip_h
    # Occupancy: groups in flight each hour against the slot cap, from the
    # plan's own start and finish -- the constraint made visible, not re-run.
    occ = [(now + dt.timedelta(hours=h),
            sum(1 for r in open_rows if any(a <= now + dt.timedelta(hours=h) < b
                                            for a, b in r["segs"])))
           for h in range(int(span_h) + 1)]
    top = max([slots] + [c for _, c in occ])

    def oy(c: int) -> float:
        return 34 + 52 - (c / top) * 46

    for pz in (plan.get("capacity") or {}).get("pauses") or [] if pauses is None else pauses:
        x0 = max(LW, px(_t(pz["from"])))
        x1 = min(W - 20, px(_t(pz["to"])))
        if x1 <= x0:
            continue
        room = int((x1 - x0 - 8) / 6.4)
        why = f'paused: {pz["reason"]}' if pz.get("reason") else "paused"
        lab = why if room >= len(why) else (why[:room - 1] + "…" if room >= 6 else "")
        parts.append(f'<g class="pause"><title>{html.escape(why)}: {pz["from"]} to {pz["to"]}'
                     f'</title><rect x="{x0:.1f}" y="22" width="{x1 - x0:.1f}" height="__PH__" '
                     f'class="pauseband"/>'
                     + (f'<text x="{x0 + 4:.1f}" y="32" class="pauselab">{html.escape(lab)}</text>'
                        if lab else "") + '</g>')
    parts.append('<polyline points="' + " ".join(f"{px(t):.1f},{oy(c):.1f}" for t, c in occ)
                 + '" class="occ"/>')
    parts.append(f'<line x1="{LW}" y1="{oy(slots):.1f}" x2="{W - 20}" y2="{oy(slots):.1f}" '
                 f'class="slotcap"/><text x="10" y="46" class="lanelab">slots</text>'
                 f'<text x="10" y="62" class="tick">cap {slots}</text>')
    for t, gx, tx, anchor in plan_phases.time_axis_ticks(now, span_h * 3600, LW, W, right_pad=20):
        a_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        parts.append(f'<line x1="{gx:.1f}" y1="{wave_y}" x2="{gx:.1f}" y2="__H__" class="grid"/>'
                     f'<text x="{tx:.1f}" y="14" class="tick"{a_attr}>{t.strftime("%a %Hh")}</text>')
    if wave_items:
        parts.append(f'<rect x="0" y="{wave_y}" width="{W}" height="{wave_strip_h - 4}" class="waveband"/>'
                     f'<text x="10" y="{wave_y + 13}" class="tick">waves</text>')
        placed_w: list[tuple[float, float]] = []
        drawn_wx: set[int] = set()
        for w in sorted(wave_items, key=lambda x: (_t(x["opens"]), x["wave"])):
            wx = px(_t(w["opens"]))
            if wx < LW - 1 or wx > W - 18:
                continue
            rx_key = round(wx)
            wlabel = f'W{w["wave"]}'
            wopens = _when(w["opens"])
            wdrains = _when(w["drains"]) if w.get("drains") else "—"
            wgroups = ", ".join(short(g) for g in (w.get("groups") or []) if g in open_set)
            wbatches = ", ".join(f"B{b}" for b in (w.get("batch") or [])) or "—"
            wstamp = w.get("stamp") or "—"
            if rx_key not in drawn_wx and wx > LW + 1:
                drawn_wx.add(rx_key)
                parts.append(f'<line x1="{wx:.1f}" y1="{wave_y}" x2="{wx:.1f}" y2="__H__" '
                             f'class="waveline"/>')
            cw = len(wlabel) * 6.0 + 8.0
            cx = min(wx + 2.0, W - 2.0 - cw)
            if cx >= LW and all(b <= cx - 2.0 or cx + cw + 2.0 <= a for a, b in placed_w):
                placed_w.append((cx, cx + cw))
                parts.append(
                    f'<g class="wavemk" data-wlabel="Wave {w["wave"]}" data-wopens="{wopens}" '
                    f'data-wdrains="{wdrains}" data-wcount="{len(w.get("groups") or [])}" '
                    f'data-wbatches="{html.escape(wbatches)}" data-wstamp="{html.escape(wstamp)}">'
                    f'<title>Wave {w["wave"]}: opens {wopens}, drains {wdrains}, '
                    f'{len(w.get("groups") or [])} group(s), batches {html.escape(wbatches)}, '
                    f'stamp {html.escape(wstamp)} ({html.escape(wgroups[:140])})</title>'
                    f'<rect x="{cx:.1f}" y="{wave_y + 2}" width="{cw:.1f}" height="14" rx="3" '
                    f'class="wavechip"/>'
                    f'<text x="{cx + 4:.1f}" y="{wave_y + 12}" class="wavelab">{wlabel}</text></g>')

    lane_idx = {}
    for li, lane in enumerate(lanes):
        lane_idx[lane] = li
        tracks = tracks_of[lane] or [[]]
        h = len(tracks) * (RH + 6) + 10
        parts.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" class="lane"/>'
                     f'<text x="10" y="{y + 18}" class="lanelab">{html.escape(lane)}</text>')
        for i, track in enumerate(tracks):
            for r in track:
                x0, x1 = px(r["s"]), px(r["f"])
                yy = y + 6 + i * (RH + 6)
                ypos[r["g"]] = (x0, x1, yy + RH / 2)
                name, w = short(r["g"]), max(x1 - x0, 4)
                bi = batch_by_group.get(r["g"])
                trk_code = r.get("track", "B")
                trk_lab = _TRACK_LABELS.get(trk_code, _TRACK_LABELS["B"])
                has_stripe = bool(bi and w >= 6)
                # A label stays inside its bar, cut to fit, or is not drawn:
                # text outside a box reads as naming the next bar along.
                stripe_pad = 4 if has_stripe else 0
                pad_l = (14 if r["crit"] else 5) + stripe_pad
                room = int((w - (pad_l + 4)) / 6.6)
                txt = name if room >= len(name) else (name[:room - 1] + "…" if room >= 4 else "")
                when = r["s"].strftime("%a %d %b %H:%M")
                b_attrs = ""
                b_title = f", {trk_lab}"
                if bi:
                    b_at = _when(bi["at"]) if bi.get("at") else "—"
                    b_mems = ", ".join(short(m) for m in bi["members"])
                    b_pr = bi.get("pr") or "—"
                    b_attrs = (
                        f' data-batch="{html.escape(bi["key"])}"'
                        f' data-batch-label="{html.escape(bi["label"])}"'
                        f' data-batch-order="#{bi["order"]}"'
                        f' data-batch-at="{html.escape(b_at)}"'
                        f' data-batch-track="{html.escape(bi["track_label"])}"'
                        f' data-batch-members="{html.escape(b_mems)}"'
                        f' data-batch-pr="{html.escape(b_pr)}"'
                    )
                    b_title = (f', {bi["label"]} (#{bi["order"]}, {bi["track_label"]}, '
                               f'target {b_at}, members: {b_mems})')
                parts.append(
                    f'<g class="grp" data-st="{r["st"]}" data-part="{int(r["part"])}" '
                    f'data-name="{html.escape(name)}" data-state="{html.escape(r["label"])}" '
                    f'data-start="{when}" data-eta="{r["finish"]}" '
                    f'data-wave="{_wave_text(r["wave"])}" data-track-code="{trk_code}" '
                    f'data-track="{html.escape(trk_lab)}"{b_attrs}>'
                    f'<title>{r["g"]}: {html.escape(r["label"])}{html.escape(b_title)}, '
                    f'starts {when}, ETA {r["finish"] or "—"}, wave {_wave_text(r["wave"])}</title>')
                if w < 16:  # widen a narrow bar's hover target, not the bar
                    parts.append(f'<rect x="{x0 - 3:.1f}" y="{yy}" width="{w + 8:.1f}" '
                                 f'height="{RH}" fill="transparent"/>')
                # One rect per work segment: a pause the plan moved the work
                # past is a gap in the bar, never drawn as work.
                for a, b in r["segs"]:
                    sx0, sx1 = px(a), px(b)
                    parts.append(f'<rect x="{sx0:.1f}" y="{yy}" width="{max(sx1 - sx0, 4):.1f}" '
                                 f'height="{RH}" rx="3" '
                                 f'class="bar {r["st"]}{" crit" if r["crit"] else ""}"/>')
                if has_stripe:
                    parts.append(f'<rect x="{x0 + 0.5:.1f}" y="{yy + 1}" width="3.5" '
                                 f'height="{RH - 2}" rx="1.5" class="bstripe bc-{bi["color_idx"]}"/>')
                if r["crit"]:
                    parts.append(f'<text x="{x0 + 3 + stripe_pad:.1f}" y="{yy + 16}" '
                                 f'class="critmark">◆</text>')
                if txt:
                    parts.append(f'<text x="{x0 + pad_l:.1f}" y="{yy + 16}" class="barlab">'
                                 f'{html.escape(txt)}</text>')
                parts.append("</g>")
        y += h + 4

    lanes_y = y
    batch_layer: list[str] = []
    batch_pill_items: list[tuple[float, str, object]] = []
    batch_ymax: dict[str, float] = {}
    for bi in batches:
        mem_pos = [ypos[g] for g in bi["members"] if g in ypos]
        if not mem_pos:
            continue
        bx = (min(W - 22.0, max(float(LW) + 4.0, px(_t(bi["at"]))))
              if bi.get("at") else max(m[1] for m in mem_pos))
        y_min = min(m[2] for m in mem_pos)
        y_max = max(m[2] for m in mem_pos)
        batch_ymax[bi["key"]] = y_max
        b_at = _when(bi["at"]) if bi.get("at") else "—"
        b_mems = ", ".join(short(m) for m in bi["members"])
        b_waves = ", ".join(f"w{w}" for w in bi["waves"]) or "—"
        b_pr = bi.get("pr") or "—"
        if len(mem_pos) >= 2:
            segs = [f"M{bx:.1f},{y_min:.1f} L{bx:.1f},{y_max:.1f}"]
            dots = []
            for _, mx1, my in mem_pos:
                tx0 = min(mx1, bx - 4.0) if abs(bx - mx1) < 2.0 else mx1
                segs.append(f"M{tx0:.1f},{my:.1f} L{bx:.1f},{my:.1f}")
                dots.append(f'<circle cx="{bx:.1f}" cy="{my:.1f}" r="2.8" '
                            f'class="bnode bc-{bi["color_idx"]}"/>')
            batch_layer.append(
                f'<g class="batch-conn bc-{bi["color_idx"]}" data-batch="{html.escape(bi["key"])}" '
                f'data-batch-label="{html.escape(bi["label"])}" data-batch-order="#{bi["order"]}" '
                f'data-batch-at="{html.escape(b_at)}" data-batch-track="{html.escape(bi["track_label"])}" '
                f'data-batch-members="{html.escape(b_mems)}" data-batch-waves="{html.escape(b_waves)}" '
                f'data-batch-pr="{html.escape(b_pr)}">'
                f'<title>{html.escape(bi["label"])} (merge #{bi["order"]} · {html.escape(bi["track_label"])}): '
                f'target {b_at}, waves {b_waves}, PR {html.escape(b_pr)} — '
                f'{html.escape(b_mems)}</title>'
                f'<path d="{" ".join(segs)}" class="brail"/>' + "".join(dots) + "</g>")
        batch_pill_items.append((bx, bi["label"], bi))

    stamp_base_y = lanes_y
    if batch_pill_items:
        parts.append(f'<text x="10" y="{lanes_y + 14}" class="tick">batches</text>')
        placed_b = _pill_layout(batch_pill_items, max_x=W - 2, px_per_char=6.4,
                                pad=10.0, min_x=float(LW))
        for tx, row, blab, anchor, lx, bi in placed_b:
            by = lanes_y + 14 + row * 15
            bw = len(blab) * 6.4 + 8.0
            rx = (tx - bw + 3.0) if anchor == "end" else (tx - 3.0)
            a_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
            b_at = _when(bi["at"]) if bi.get("at") else "—"
            b_mems = ", ".join(short(m) for m in bi["members"])
            b_waves = ", ".join(f"w{w}" for w in bi["waves"]) or "—"
            b_pr = bi.get("pr") or "—"
            stem_top = batch_ymax.get(bi["key"], float(lanes_y))
            batch_layer.append(
                f'<g class="batchpill bc-{bi["color_idx"]}" data-batch="{html.escape(bi["key"])}" '
                f'data-batch-label="{html.escape(bi["label"])}" data-batch-order="#{bi["order"]}" '
                f'data-batch-at="{html.escape(b_at)}" data-batch-track="{html.escape(bi["track_label"])}" '
                f'data-batch-members="{html.escape(b_mems)}" data-batch-waves="{html.escape(b_waves)}" '
                f'data-batch-pr="{html.escape(b_pr)}">'
                f'<title>{html.escape(bi["label"])} (merge #{bi["order"]} · {html.escape(bi["track_label"])}): '
                f'target {b_at}, waves {b_waves}, PR {html.escape(b_pr)} — '
                f'{html.escape(b_mems)}</title>'
                f'<line x1="{lx:.1f}" y1="{stem_top:.1f}" x2="{lx:.1f}" y2="{by - 10:.1f}" '
                f'class="bstem"/>'
                f'<rect x="{rx:.1f}" y="{by - 10}" width="{bw:.1f}" height="13" rx="3" '
                f'class="bpillbg"/>'
                f'<text x="{tx:.1f}" y="{by}" class="batchlab"{a_attr}>'
                f'{html.escape(blab)}</text></g>')
        stamp_base_y = lanes_y + 15 * (max(r for _, r, _, _, _, _ in placed_b) + 1) + 6

    PG, arrows = plan["groups"], []
    chain = plan["critical_path"]
    for a, b in zip(chain, chain[1:]):
        if a not in ypos or b not in ypos:
            continue
        gap_h = abs((_t(PG[b]["start"]) - _t(PG[a]["finish"])).total_seconds()) / 3600
        if abs(lane_idx[PG[a]["lane"]] - lane_idx[PG[b]["lane"]]) > 1 or gap_h > 2:
            continue
        (ax, ay), (bx, by) = ypos[a][1:], (ypos[b][0], ypos[b][2])
        if abs(bx - ax) < 2 and abs(by - ay) < 2:
            continue  # back to back: the bars already touch
        arrows.append(f'<path d="M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}" class="critline"/>')
    marks = stamp_label_layout([(px(_t(s["at"])), s["version"]) for s in plan["stamps"]
                                if px(_t(s["at"])) <= W - 10], max_x=W - 2)
    for tx, row, version, anchor, lx in marks:
        a_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        parts.append(f'<line x1="{lx:.1f}" y1="22" x2="{lx:.1f}" y2="{stamp_base_y + 4 + row * 12}" '
                     f'class="stampline"/>'
                     f'<text x="{tx:.1f}" y="{stamp_base_y + 14 + row * 12}" class="stamplab"{a_attr}>'
                     f'{html.escape(version)}</text>')
    final_y = stamp_base_y + 12 * max([r for _, r, _, _, _ in marks], default=0)
    batch_svg = (f'<g class="batch-layer">{"".join(batch_layer)}</g>' if batch_layer else "")
    svg = (f'<svg viewBox="0 0 {W} {final_y + 24}" width="{W}" class="lanes" '
           f'style="min-width:{min_w}px" role="img" aria-label="Swimlanes">'
           + "".join(parts).replace("__H__", str(lanes_y)).replace("__PH__", str(lanes_y - 22))
           + batch_svg + "".join(arrows) + "</svg>")
    return svg, len(arrows)


# ------------------------------------------------------- projected issues

def project_issues(roster: dict, plan: dict, open_now: set) -> dict:
    """Open GitHub issues carried by open roster groups, each projected to close
    at the planned finish of the LAST open group carrying it. An issue closed on
    GitHub (absent from `open_now`) is dropped; one with any carrier that has no
    planned finish stays flat (`unplanned`); every other open issue is counted
    in `other` (e.g. the tracking issue). `orphans` is `other` without the
    tracking issue: each open issue no open group carries, with every group it
    is wired to (done ones), which the page lists as unplanned rather than
    dropping. Pure: `open_now` is an argument."""
    close_at: dict = {}
    unplanned: set = set()
    wired: dict = {}
    for gid, entry in roster_lib.groups_of(roster).items():
        carried = list(dict.fromkeys([*(entry.get("issues") or []), *(entry.get("fixes") or [])]))
        for n in carried:
            wired.setdefault(n, []).append(gid)
        pg = plan["groups"].get(gid)
        if not pg or not roster_lib.is_open(entry):
            continue
        for n in carried:
            if n not in open_now:
                continue
            if not pg.get("finish"):
                unplanned.add(n)
            else:
                t = _t(pg["finish"])
                close_at[n] = max(close_at.get(n, t), t)
    for n in unplanned:
        close_at.pop(n, None)  # one unplanned carrier: no finish is knowable
    out = {"close_at": close_at, "unplanned": unplanned,
            "other": open_now - set(close_at) - unplanned}
    out["orphans"] = {n: sorted(wired.get(n, [])) for n in sorted(out["other"])
                      if n not in TRACKING_ISSUES}
    return out


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _other_issues_sentence(proj: dict) -> str:
    """The open issues on no open group, pluralised from the count; the
    unplanned clause is dropped when none are listed."""
    other, orphans = len(proj["other"]), len(proj["orphans"])
    rec = ", ".join(f"#{n}" for n in RECORD_ISSUES if n in proj["other"])
    head = _plural(other, "other open issue is", "other open issues are") + " on no open group"
    if not other:
        return "no other open issue is on no open group."
    parts = ([f"{rec} (the record issue{'s' if rec.count('#') > 1 else ''})"] if rec else [])
    if orphans:
        parts.append(f"the {orphans} listed below as unplanned")
    return head + (": " + " and ".join(parts) if parts else "") + "."


def issues_section(roster: dict, plan: dict, snap: dict) -> str:
    """The section after the phases: the open-issue count stepping down at each
    projected close. Omitted, with a note, when the snapshot has no GitHub state."""
    if snap.get("offline"):
        return ('<section>\n  <h2>Projected open issues</h2>\n  <p class="note">Omitted: '
                'GitHub state was not available (no <code>gh</code> and no '
                '<code>--github-snapshot</code>).</p>\n</section>\n')
    open_now = {i["number"] for i in snap["issues"] if i["state"] == "OPEN"}
    proj = project_issues(roster, plan, open_now)
    close_at, unplanned = proj["close_at"], proj["unplanned"]
    start = _t(plan["generated"]["start"])
    cl = plan["summary"]["closure"] and _t(plan["summary"]["closure"])
    events = sorted(close_at.values())
    end = max(events + [cl or time_axis(plan)[1]])
    total = len(close_at) + len(unplanned)
    pts, left = [(start, total)], total
    for t in events:
        t = max(t, start)
        pts += [(t, left), (t, left - 1)]
        left -= 1
    pts.append((end, left))
    W, H, L, R, T, B = 1180, 272, 50, 20, 26, 36
    span = (end - start).total_seconds() or 1
    ymax = max(total, 1)

    def px(t: dt.datetime) -> float:
        return L + (t - start).total_seconds() / span * (W - L - R)

    def py(v: float) -> float:
        return T + (1 - v / ymax) * (H - T - B)

    path = " ".join(f"{px(t):.1f},{py(v):.1f}" for t, v in pts)
    parts = []
    step = max(1, round(ymax / 5))
    for v in range(0, ymax + 1, step):
        parts.append(f'<line x1="{L}" y1="{py(v):.1f}" x2="{W - R}" y2="{py(v):.1f}" class="grid"/>'
                     f'<text x="{L - 8}" y="{py(v) + 4:.1f}" text-anchor="end" class="tick">{v}</text>')
    for t, gx, tx, anchor in plan_phases.time_axis_ticks(start, span, L, W, right_pad=R, centered=True):
        parts.append(f'<line x1="{gx:.1f}" y1="{T}" x2="{gx:.1f}" y2="{H - B}" class="grid"/>'
                     f'<text x="{tx:.1f}" y="{H - B + 20}" text-anchor="{anchor}" class="tick">'
                     f'{t.strftime("%a %Hh")}</text>')
    if cl:
        cl_txt = f'closure {cl.strftime("%d %b")}'
        cl_x = px(cl)
        if cl_x - 4 - len(cl_txt) * 6.4 < L:
            cl_tx, cl_anch = cl_x + 4, "start"
        else:
            cl_tx, cl_anch = cl_x - 4, "end"
        parts.append(f'<line x1="{cl_x:.1f}" y1="{T}" x2="{cl_x:.1f}" y2="{H - B}" class="closeline"/>'
                     f'<text x="{cl_tx:.1f}" y="{T + 12}" text-anchor="{cl_anch}" class="closelab">'
                     f'{cl_txt}</text>')
    parts.append(f'<polygon points="{px(start):.1f},{py(0):.1f} {path} {px(end):.1f},{py(0):.1f}" '
                 f'class="issarea"/><polyline points="{path}" class="occ"/>'
                 f'<text x="{px(start) + 6:.1f}" y="{py(total) - 8:.1f}" class="tick">'
                 f'{total} open now</text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="{W}" role="img" '
           f'aria-label="Projected open issues">' + "".join(parts) + "</svg>")
    note = (f"Open issues carried by not-done roster groups, as GitHub had them at the plan's "
            f"start; each is projected to close at the planned finish of the last group "
            f"carrying it. {len(unplanned)} sit on groups with no planned finish and stay "
            f"flat; {_other_issues_sentence(proj)} The status strip counts "
            f"{len(open_now - TRACKING_ISSUES)} open issues, the record issues left out: the "
            f"{total} drawn here plus the {len(proj['orphans'])} unplanned.")
    title = {i["number"]: i.get("title") or "" for i in snap["issues"]}
    orphans = "".join(
        f'<li class="unplanned">#{n} {html.escape(title.get(n, ""))}: unplanned: no open '
        f'group (wired to {html.escape(", ".join(gs)) if gs else "no group"})</li>'
        for n, gs in proj["orphans"].items())
    flag = (f'  <p class="note flag">Unplanned: no open group ({len(proj["orphans"])})</p>\n'
            f'  <ul class="orphans">{orphans}</ul>\n' if orphans else "")
    return (f'<section>\n  <h2>Projected open issues</h2>\n  <div class="scroll">{svg}</div>\n'
            f'  <p class="note">{html.escape(note)}</p>\n{flag}</section>\n')


# --------------------------------------------------------------------- page

def _hours(xs) -> str:
    return "—" if not xs else f"{sorted(xs)[len(xs) // 2]:.1f} h (n {len(xs)})"


def pill(st: str, label: str) -> str:
    """The status pill. A "waiting on A, B, ..." label past three groups shows
    the first three and "+N more"; the full list stays in `title`."""
    pre = "waiting on "
    names = label[len(pre):].split(", ") if label.startswith(pre) else []
    if len(names) > 3:
        shown = f'{pre}{", ".join(names[:3])} +{len(names) - 3} more'
        return (f'<span class="pill {st}" title="{html.escape(label)}">'
                f'{html.escape(shown)}</span>')
    return f'<span class="pill {st}">{html.escape(label)}</span>'


def flow_section(plan: dict, rows: list, flow: dict | None) -> str:
    """The flow metrics (proposal 2, tvofi 2026-11-07): throughput against
    takt, first-pass yield and the blocked-class mix, lead time per size,
    in-progress WIP against the slot cap, merge-wait per PR and train skips
    per batch, all `merge_throughput.bottleneck_metrics`. Also the breaches
    `bottleneck_check.judge` prints; and the critical-path lane as the full
    set, each group with its status. A source that cannot be read is
    UNAVAILABLE with its reason, never a zero."""
    e = html.escape
    by = {r["g"]: r for r in rows}
    lane = "".join(
        f'<tr><td class="g">{e(short(g))}</td><td class="st">{pill(by[g]["st"], by[g]["label"])}</td><td class="mono">{e(by[g]["pr"])}</td>'
        f'<td class="mono">{by[g]["finish"] or "—"}</td></tr>'
        for g in plan["critical_path"] if g in by)
    head = ('<section>\n  <h2>Flow</h2>\n'
            f'  <h3>Critical-path lane ({len(plan["critical_path"])} groups, the plan\'s full set)</h3>\n'
            '  <div class="scroll"><table><thead><tr><th>Group</th><th>Status</th><th>PR</th><th>ETA</th></tr></thead>'
            f'<tbody>{lane or "<tr><td colspan=4>—</td></tr>"}</tbody></table></div>\n')
    if flow is None:
        return head + '  <p class="note">Flow metrics not drawn (--no-flow).</p>\n</section>\n'

    def cell(pair, fmt):
        v, why = pair
        return f'<span class="na">UNAVAILABLE — {e(why)}</span>' if v is None else fmt(v)

    takt = flow["takt"]
    stats = [
        ("Throughput, 6 h", cell(flow["closed"], lambda v: f"{v / 6:.2f}/h vs takt {takt:g}/h "
                                 f"({v} groups closed; alert below {0.7 * takt:.2f}/h)")),
        ("First-pass yield, 24 h", cell(flow["yield"], lambda v: (
            f"{v[0] / v[1]:.2f} ({v[0]}/{v[1]}; alert below 0.6)" if v[1] else "0/0"))),
        ("Blocked classes, 24 h", cell(flow["classes"], lambda v: ", ".join(
            f"{k or 'unclassed'} {n} ({n / sum(v.values()):.0%})" for k, n in v.most_common()) or "none")),
        ("Lead time per size, 24 h", cell(flow["lead"], lambda v: ", ".join(
            f"{k} {_hours(xs)}" for k, xs in sorted(v[0].items())) or "no group merge")),
        ("WIP, in progress", cell(flow["wip"], lambda v: f"{len(v)} vs cap {flow['wip_cap']}")),
        ("Merge-wait, 24 h", cell(flow["merge_wait"], lambda v: (
            f"median {_hours([r['hours'] for r in v[0]])}; alert above 2 h; "
            f"{v[1]} merges with no verdict before them"))),
    ]
    strip = "".join(f'<tr><th>{e(k)}</th><td>{v}</td></tr>' for k, v in stats)
    waits = flow["merge_wait"][0]
    wait_rows = "".join(
        f'<tr><td class="mono">#{r["pr"]}</td><td>{e(r["kind"])}</td>'
        f'<td class="mono">{r["hours"]:.1f} h</td><td>{"yes" if r["at_head"] else "carried"}</td></tr>'
        for r in sorted(waits[0], key=lambda r: -r["hours"])) if waits else ""
    batches = flow["batches"][0] or []
    batch_rows = "".join(
        f'<tr><td class="mono">{e(b["tag"])}</td><td class="mono">{len(b["skips"])}/{b["queue"]}</td>'
        f'<td>{e("; ".join(f"#{pr} {why}" for pr, why in b["skips"])) or "—"}</td>'
        f'<td>{"done" if b["done"] else "running"}</td></tr>' for b in batches[-8:][::-1])
    alerts = bottleneck_check.judge(flow)
    alert = ("".join(f"<li class=\"mono\">{e(a)}</li>" for a in alerts)
             if alerts else "<li>no metric past its threshold</li>")
    return (head
            + f'  <h3>Bottlenecks ({len(alerts)})</h3>\n  <ul class="alerts">{alert}</ul>\n'
            + '  <p class="note">Each line suggests an action and takes none; the orchestrator '
              'decides. Thresholds and their minimum samples are <code>bottleneck_check.THRESHOLDS</code>.</p>\n'
            + f'  <h3>Flow metrics (to {e(str(flow["until"]))})</h3>\n  <div class="scroll"><table><tbody>{strip}</tbody></table></div>\n'
            + '  <h3>Merge-wait per PR, 24 h (merge verdict to merge)</h3>\n'
            + '  <div class="scroll"><table><thead><tr><th>PR</th><th>Kind</th><th>Wait</th><th>Verdict at merged head</th>'
              f'</tr></thead><tbody>{wait_rows or "<tr><td colspan=4>—</td></tr>"}</tbody></table></div>\n'
            + '  <p class="note">Under the Three-Route Hybrid policy (R12-OWNER-MERGE-METHODS), '
              'Track A / Track S single-PR waits measure train-to-merge latency directly, whereas '
              'Track B joined batches include batch-assembly queueing and detached-worktree join '
              'review even when PR-opened-to-merge CI wall time is shorter.</p>\n'
            + '  <h3>Train skips per batch (latest 8)</h3>\n'
            + '  <div class="scroll"><table><thead><tr><th>Batch (UTC)</th><th>Skipped</th><th>Why</th><th>State</th>'
              f'</tr></thead><tbody>{batch_rows or "<tr><td colspan=4>—</td></tr>"}</tbody></table></div>\n'
            + '  <p class="note">Reads <code>train.log</code> for Track A / Track S serial '
              '<code>merge_train.py</code> runs (distinct from Track B joined batches built via '
              '<code>batch_build.py</code>). Note that <code>CI code</code> PR cancellations stem '
              'from <code>synchronize</code> pushes and repeated <code>CI edit</code> updates '
              '(<code>cancel-in-progress: true</code>), whereas Track B batching reduces '
              '<code>push</code>-on-<code>main</code> cancellations and amortizes the 31-script '
              '<code>coverage</code> run.</p>\n'
            + "</section>\n")


def _chip(n, closer, is_open, title) -> str:
    cls = "chip" + (" closer" if closer else "") + ("" if is_open else " closed")
    return f'<span class="{cls}" title="{html.escape(title)}">#{n}</span>'


def _track_pill(track: str, label: str | None = None, mixed: bool = False) -> str:
    e = html.escape
    cls = f"trk trk-{track.lower()}" + (" trk-warn" if mixed or (track == "S" and label and "split" in label) else "")
    txt = label or f"Track {track}"
    return f'<span class="{cls}">{e(txt)}</span>'


def _batch_pill(bi: dict) -> str:
    e = html.escape
    pr_txt = f" {bi['pr']}" if bi.get("pr") else ""
    return (f'<span class="bpill bc-{bi["color_idx"]}" '
            f'title="merge #{bi["order"]} · {e(bi["track_label"])}">'
            f'{e(bi["label"])}{e(pr_txt)}</span>')


def group_rows(rows: list, batch_by_group: dict[str, dict] | None = None) -> str:
    """The Groups table's body: one row per group row, the page's one drawing of it."""
    e, chip = html.escape, _chip
    by_g = batch_by_group or {}
    out = []
    for r in rows:
        trk = r.get("track", "B")
        bi = by_g.get(r["g"])
        meta = ""
        if r["st"] != "done":
            pills = [_track_pill(trk)]
            if bi:
                pills.append(_batch_pill(bi))
            meta = f'<div class="meta-pills">{" ".join(pills)}</div>'
        b_attr = f' data-batch="{e(bi["key"])}"' if bi else ""
        out.append(
            f'<tr class="{r["st"]}" data-st="{r["st"]}" data-track-code="{trk}"{b_attr} '
            f'data-part="{int(r["part"])}"><td class="g">'
            + ('<span class="cp" title="critical path">◆</span>' if r["crit"] else "")
            + ('<span class="cp hotcp" title="hotfix blocking a critical-path group">▲</span>'
               if r["hot"] else "")
            + f'{e(short(r["g"]))}<div class="lanec">{e(r["lane"])}</div>{meta}</td>'
            f'<td class="d">{e(r["desc"])}</td>'
            f'<td class="st">{pill(r["st"], r["label"])}</td>'
            f'<td class="tier">{r["tier"] if r["tier"] is not None else "—"}</td>'
            f'<td class="mono">{e(r["pr"])}</td>'
            f'<td>{"".join(chip(*i) for i in r["issues"]) or "—"}</td>'
            f'<td class="blk">{e(", ".join(map(short, r["blk"]))) or "—"}</td>'
            f'<td class="mono" title="{e(r["why"])}">{r["finish"] or "—"}'
            f'{" <span class=\"owner-priced\">owner-stated price, not measured</span>" if r["owner_priced"] else ""}</td>'
            f'<td class="mono">{r["wave"] or "—"}</td></tr>')
    return "".join(out)


def batches_section(batches: list[dict], rows: list) -> str:
    """Planned and active multi-group or named merge batches with Three-Route Hybrid tracks."""
    if not batches:
        return ""
    e = html.escape
    by_g = {r["g"]: r for r in rows}
    brows = []
    for bi in batches:
        mems = ", ".join(
            f'<span class="bmem {by_g[g]["st"]}" title="{e(by_g[g]["label"])}">'
            f'{e(short(g))}</span>' for g in bi["members"] if g in by_g)
        waves = ", ".join(f"w{w}" for w in bi["waves"]) or "—"
        brows.append(
            f'<tr data-batch="{e(bi["key"])}">'
            f'<td class="num">#{bi["order"]}</td>'
            f'<td>{_batch_pill(bi)}</td>'
            f'<td>{_track_pill(bi["track"], bi["track_label"], bi["mixed"])}</td>'
            f'<td class="mono">{e(bi.get("pr") or "—")}</td>'
            f'<td class="mono">{_when(bi["at"]) if bi.get("at") else "—"}</td>'
            f'<td class="mono">{e(waves)}</td>'
            f'<td class="bmembers">{mems}</td></tr>')
    return (
        '<section id="merge-batches">\n'
        f'  <h2>Merge batches ({len(batches)})</h2>\n'
        '  <p class="note">Grouped by the Three-Route Hybrid policy (R12-OWNER-MERGE-METHODS), '
        'partitioned using <code>tools/ci/prelude.py</code> predicates: '
        '<b>Track A</b> (fast-path <code>LIGHT</code>, coverage stand-down: docs, governance, '
        'non-coverage tools — serial <code>merge_train.py</code> or pure Track A batch when ≥3 ready), '
        '<b>Track B</b> (bounded joined batch of 2–4 groups, ≤45 production files, ≤3,500 gross changed '
        'production LOC: <code>custom_components/</code>, production root files, or '
        '<code>tests/</code>/<code>tools/coverage/</code> — built via <code>batch_build.py</code> '
        'to amortize <code>coverage</code> and reduce <code>push</code>-on-<code>main</code> '
        'cancellations), and <b>Track S</b> (mandatory serial exception: <code>*_budgets.json</code> '
        'raises, code-owned policy paths, <code>.github/</code>, or golden claim files — never '
        'auto-batched). Ruleset-toggle admin merge is retired from standing operations; a red '
        'Track B batch recovers by one localized repair or deterministic member eviction.</p>\n'
        '  <div class="scroll"><table>\n'
        '    <thead><tr><th class="num">Order</th><th>Batch</th><th>Route</th><th>PR</th>'
        '<th>Target merge (UTC)</th><th>Waves</th><th>Constituent groups</th></tr></thead>\n'
        f'    <tbody>{"".join(brows)}</tbody>\n'
        '  </table></div>\n'
        '</section>\n'
    )


def swim_toolbar(rows: list, batches: list[dict]) -> str:
    """Track-focus and batch-connector controls above the swimlanes."""
    sched = [r for r in rows if r["st"] != "done" and r["start"]]
    if not sched:
        return ""
    e = html.escape
    tcnt = {k: sum(1 for r in sched if r.get("track") == k) for k in ("A", "B", "S")}
    tbtns = [
        '<button type="button" data-tf="all" aria-pressed="true">All tracks</button>',
        f'<button type="button" data-tf="A" aria-pressed="false">Track A ({tcnt["A"]})</button>',
        f'<button type="button" data-tf="B" aria-pressed="false">Track B ({tcnt["B"]})</button>',
        f'<button type="button" data-tf="S" aria-pressed="false">Track S ({tcnt["S"]})</button>',
    ]
    btoggle = (
        '<label class="chk"><input type="checkbox" id="toggle-batches" checked> '
        'Batch connectors</label>' if batches else ""
    )
    bchips = ""
    if batches:
        pills = "".join(
            f'<button type="button" class="bchip bc-{bi["color_idx"]}" '
            f'data-bf="{e(bi["key"])}" aria-pressed="false" '
            f'title="merge #{bi["order"]} · {e(bi["track_label"])}: '
            f'{e(", ".join(short(m) for m in bi["members"]))}">'
            f'{e(bi["label"])} ({len(bi["members"])})</button>'
            for bi in batches[:18])
        more = (f'<span class="note">+{len(batches) - 18} more in Merge batches</span>'
                if len(batches) > 18 else "")
        bchips = f'\n  <div class="batch-chips" role="group" aria-label="Focus batch">{pills}{more}</div>'
    return (f'  <div class="swim-tools" role="group" aria-label="Swimlane routing controls">'
            f'{"".join(tbtns)}{btoggle}</div>{bchips}\n')


def next_round_pane(roster: dict, plan: dict, snap: dict) -> str:
    """The second tab: the next round's groups on their own preliminary Gantt,
    from the plan's `next_round` (replan.build_round_plan), which prices them on
    the same duration model and caps, from this round's closure. Pure."""
    e = html.escape
    nr = plan["next_round"]
    n, cur = nr["round"], plan["generated"]["round"]
    head = (f'  <h2>Round {n} (preliminary)</h2>\n'
            f'  <p class="note preliminary">Preliminary: round {n}\'s groups, priced on the same '
            f'duration model and caps as round {cur}, starting at round {cur}\'s planned closure '
            f'({e(_date(nr["starts_at"]) if nr["starts_at"] else "not known")}). It moves when that closure does and when the '
            f'roster changes; round {cur}\'s tab, lanes and closure do not count these groups.'
            + (f' {nr["beyond"]} more group(s) belong to rounds after {n} and are not scheduled.'
               if nr.get("beyond") else "") + '</p>\n')
    if "plan" not in nr:
        return ('<section id="next-round">\n' + head
                + f'  <p class="note flag">UNAVAILABLE: {e(nr.get("unavailable") or "no plan")}</p>\n'
                '</section>\n')
    sub = nr["plan"]
    ids = set(sub["groups"])
    nroster = {**roster, "groups": [g for g in roster.get("groups", []) if g["group"] in ids]}
    rows = build_rows(nroster, sub, snap)
    nbatches, nby_g = resolve_batches(nroster, sub, snap, rows)
    svg, _ = swimlanes(sub, rows, (plan.get("capacity") or {}).get("pauses") or [],
                       nbatches, nby_g)
    svg = svg.replace('<g class="grp"', '<g class="grp" data-tab="next"')
    stamps = "".join(
        f'<tr><td class="mono">{e(x["version"])}</td><td class="mono">{_when(x["at"])}</td>'
        f'<td>{e(", ".join(map(short, x["carries"])) or "—")}</td>'
        f'<td class="mono">{e(x["kind"])}</td></tr>' for x in sub["stamps"])
    return ('<section id="next-round">\n' + head
            + f'  <p class="note">{len(rows)} groups; preliminary closure '
              f'{e(_t(sub["summary"]["closure"]).strftime("%a %d %b %H:%M"))} UTC, stamp '
              f'{e(sub["summary"]["closure_stamp"])}.</p>\n'
            + f'  <h3>Swimlanes (preliminary)</h3>\n  <div class="scroll">{svg}</div>\n'
            + '  <h3>Groups</h3>\n  <div class="scroll"><table>\n    <thead><tr><th>Group</th>'
              '<th>Description</th><th>Status</th><th>Tier</th><th>PR</th><th>Issues</th>'
              '<th>Blocked by</th><th>ETA (UTC)</th><th>Wave</th></tr></thead>\n'
            + f'    <tbody id="rows-next">{group_rows(rows, nby_g)}</tbody>\n  </table></div>\n'
            + '  <h3>Planned stamps (preliminary)</h3>\n  <div class="scroll"><table>\n'
              '    <thead><tr><th>Version</th><th>Projected (UTC)</th><th>Carries</th>'
              f'<th>Kind</th></tr></thead>\n    <tbody>{stamps}</tbody>\n  </table></div>\n'
            + '</section>\n')


_TABS_NAV = (
    '\n<nav class="tabs" role="tablist" aria-label="Round">'
    '<button type="button" role="tab" data-tab="cur" aria-selected="true">Round {cur}</button>'
    '<button type="button" role="tab" data-tab="next" aria-selected="false">'
    'Round {nxt} (preliminary)</button></nav>')

_TABS_JS = """<script>
(function(){
  var ts=document.querySelectorAll('.tabs button');
  ts.forEach(function(t){t.addEventListener('click',function(){
    ts.forEach(function(x){x.setAttribute('aria-selected',x===t?'true':'false')});
    document.getElementById('tab-cur').hidden=t.getAttribute('data-tab')!=='cur';
    document.getElementById('tab-next').hidden=t.getAttribute('data-tab')!=='next';
  })});
})();
</script>
"""


# ---------------------------------------------------------- token capacity

def _pct(v) -> str:
    return "—" if v is None else f"{v:g} %"


def capacity_strip(plan: dict) -> str:
    """The header's capacity strip, from plan.json's `capacity` (replan.py
    `--capacity`): which account runs each window, the pauses with their
    reasons, every reset, and the measured burn and the instant it spends the
    account. Empty when the plan was drawn with no capacity file."""
    cap = plan.get("capacity")
    if not cap:
        return ""
    e = html.escape
    now, end = time_axis(plan)
    span = max(60.0, (end - now).total_seconds())
    W, LW = 1180, plan_phases.AXIS_LW

    def px(t: dt.datetime) -> float:
        return LW + max(0.0, min(1.0, (t - now).total_seconds() / span)) * (W - LW - 20)
    parts = [f'<text x="10" y="27" class="lanelab">seats</text>']
    for r in cap["runs"]:
        a = max(now, _t(r["from"]))
        z = min(end, _t(r["to"])) if r.get("to") else end
        if z <= a:
            continue
        acct = str(r.get("account") or "?")
        rw = max(2.0, px(z) - px(a))
        parts.append(f'<g><title>account {e(acct)} runs {_when(iso_(a))} to '
                     f'{_when(iso_(z)) if r.get("to") else "open end"}</title>'
                     f'<rect x="{px(a):.1f}" y="12" width="{rw:.1f}" '
                     f'height="22" rx="3" class="acct acct{e(acct[:1])}"/>'
                     + (f'<text x="{px(a) + 5:.1f}" y="27" class="accttxt">{e(acct)}</text>'
                        if rw >= len(acct) * 7.0 + 10 else "") + '</g>')
    for pz in cap["pauses"]:
        a, z = max(now, _t(pz["from"])), min(end, _t(pz["to"]))
        if z <= a:
            continue
        pw = px(z) - px(a)
        ptxt = f'paused {pz["hours"]:g} h'
        parts.append(f'<g><title>paused: {e(pz["reason"])}</title><rect x="{px(a):.1f}" y="12" '
                     f'width="{pw:.1f}" height="22" rx="3" class="pauseband solid"/>'
                     + (f'<text x="{px(a) + 5:.1f}" y="27" class="pausetxt">{ptxt}</text>'
                        if pw >= len(ptxt) * 6.4 + 10 else "") + '</g>')
    y = 50
    for acc in cap["accounts"]:
        if acc.get("resets_at"):
            t = _t(acc["resets_at"])
            if now <= t <= end:
                rlab = f'{acc["id"]} resets {_when(acc["resets_at"])}'
                rx = px(t)
                ranch = ' text-anchor="end"' if rx + 3 + len(rlab) * 6.4 > W - 2 else ""
                rtx = rx - 3 if ranch else rx + 3
                parts.append(f'<line x1="{rx:.1f}" y1="8" x2="{rx:.1f}" y2="40" '
                             f'class="resetline"/><text x="{rtx:.1f}" y="{y}" '
                             f'class="resetlab"{ranch}>{e(rlab)}</text>')
                y += 12
    exh_placed: list[list[tuple[float, float]]] = []
    for i, at in cap.get("exhaustion", {}).items():
        t = _t(at)
        if now <= t <= end:
            elab = f'{i} at 100 %'
            ew = len(elab) * 6.4
            ex = px(t)
            if ex + 6 + ew > W - 2:
                etx, eanch, el, er = ex - 6, ' text-anchor="end"', ex - 6 - ew, ex - 6
            else:
                etx, eanch, el, er = ex + 6, "", ex + 6, ex + 6 + ew
            row = next((k for k, ivs in enumerate(exh_placed)
                        if all(b <= el or er <= a for a, b in ivs)), len(exh_placed))
            if row == len(exh_placed):
                exh_placed.append([])
            exh_placed[row].append((el, er))
            parts.append(f'<path d="M{ex:.1f},8 l-4,-6 h8 z" class="exhmark"/>'
                         f'<text x="{etx:.1f}" y="{8 - row * 12}" class="resetlab"{eanch}>{e(elab)}</text>')
    vy = -6 - 12 * max(0, len(exh_placed) - 1)
    svg = (f'<svg viewBox="0 {vy} {W} {y + 6 - vy}" width="{W}" role="img" '
           f'aria-label="Token capacity">' + "".join(parts) + "</svg>")
    burn = "; ".join(f"{e(i)} burns {v:g} % of its week per hour" for i, v in
                     cap.get("burn_pct_per_hour", {}).items())
    accts = "; ".join(
        f"{e(str(a['id']))}: "
        + (f"{a['weekly_used_pct']:g} % used" if "weekly_used_pct" in a else
           (f"{a['usable_hours_after_reset']:g} h usable after its reset"
            if "usable_hours_after_reset" in a else "no use measured"))
        + (f", resets {_when(a['resets_at'])} UTC" if a.get("resets_at") else "")
        for a in cap["accounts"])
    exh = "; ".join(f"{e(i)} reaches 100 % at {_when(at)} UTC at that burn"
                    for i, at in cap.get("exhaustion", {}).items())
    return ('<section class="capstrip" id="capacity-strip">\n  <h2>Token capacity</h2>\n'
            f'  <div class="scroll">{svg}</div>\n'
            f'  <p class="note">Measured {e(str(cap.get("measured_at") or "—"))}: {accts}. '
            f'{burn}{"; " + exh if exh else ""}. No seat runs in a shaded pause: '
            f'{cap["paused_hours"]:g} h of pause fall before the close.</p>\n</section>\n')


def iso_(t: dt.datetime) -> str:
    return t.strftime(_ISO)


def capacity_section(plan: dict) -> str:
    """Below the lanes: how the pauses moved the plan (groups a pause cuts and
    the resume cost each pays, groups that wait for the next window instead).
    Then the allocation of estimated cost to each run window against its budget,
    and the cost model's per-class figures, all copied from plan.json."""
    cap = plan.get("capacity")
    if not cap:
        return ""
    e = html.escape
    cut = cap.get("cut") or {}
    defer = cap.get("deferred") or []
    out = ['<section id="capacity">\n  <h2>Capacity allocation</h2>\n',
           f'  <p class="note">The schedule is drawn in seat time and moved past every pause; '
           f'order, caps and the critical path are the model\'s own. A pause cuts every running '
           f'seat and each cut costs {cap["straddle_resume_minutes"]} min to resume. A group not '
           f'yet started that a pause would cut waits for the next window when the wait costs '
           f'no more than the cut, and its slot goes to the next group in priority order. '
           f'Closure {_closure(plan)} with pauses'
           + (f', {_when(cap["closure_without_pauses"])} UTC without'
              if cap.get("closure_without_pauses") and not plan.get("closing") else "") + '.</p>\n',
           f'  <h3>Cut by a pause ({len(cut)})</h3>\n  <p class="note mono wrap">'
           + (e(", ".join(f"{short(n)}" + (f" ×{k}" if k > 1 else "") for n, k in cut.items()))
              or "none") + '</p>\n',
           f'  <h3>Waiting for the next window ({len(defer)})</h3>\n  <p class="note mono wrap">'
           + (e(", ".join(map(short, defer))) or "none") + '</p>\n']
    alloc = cap.get("allocation")
    costs = cap.get("costs") or {}
    if alloc is None:
        out.append('  <p class="note">No group cost file was given (replan.py '
                   '<code>--group-costs</code>): the per-window allocation is not drawn.</p>\n')
    else:
        rows = "".join(
            f'<tr><td class="mono">{e(str(r["account"]))}</td><td class="mono">{_when(r["from"])}</td>'
            f'<td class="mono">{"open end" if r["open_ended"] else _when(r["to"])}</td>'
            f'<td class="num" title="{e(r["budget_basis"])}">{_pct(r["budget_pct"])}</td>'
            f'<td class="num">{_pct(r["overhead_pct"])}</td><td class="num">{_pct(r["p50_pct"])}</td>'
            f'<td class="num">{_pct(r["p90_pct"])}</td>'
            f'<td class="num{" neg" if (r["left_pct"] or 0) < 0 else ""}">{_pct(r["left_pct"])}</td>'
            f'<td class="num">{len(r["groups"])}</td>'
            f'<td class="blk">{e(", ".join(map(short, r["groups"]))) or "—"}'
            + (f'<div class="lanec">unpriced: {e(", ".join(map(short, r["unpriced"])))}</div>'
               if r["unpriced"] else "") + '</td></tr>' for r in alloc)
        out.append('  <h3>Per run window</h3>\n  <div class="scroll"><table><thead><tr><th>Account</th>'
                   '<th>From (UTC)</th><th>To (UTC)</th><th class="num">Budget</th>'
                   '<th class="num">Overhead</th><th class="num">Est. p50</th><th class="num">Est. p90</th>'
                   '<th class="num">Left (p50)</th><th class="num">Groups</th><th>Groups in it</th></tr></thead>'
                   f'<tbody>{rows}</tbody></table></div>\n'
                   '  <p class="note">Units: % of account A\'s week. A group\'s estimate is spread over '
                   'its seat minutes; a window holds the part that runs in it. Left below zero means the '
                   'window\'s work outruns its budget and the pause comes earlier than drawn; left above '
                   'zero at a reset is budget that expires unused. A group the cost file does not price '
                   'is listed as unpriced, never given a cost.</p>\n')
    classes = costs.get("classes") or {}
    if classes:
        crow = "".join(
            f'<tr><td class="mono">{e(k)}</td><td class="num">{_num(v.get("prior"))}</td>'
            f'<td class="num">{_num(v.get("recent"))}</td><td class="num">{_num(v.get("blended"))}</td>'
            f'<td class="num">{_num(v.get("samples"))}</td></tr>' for k, v in sorted(classes.items()))
        out.append(f'  <h3>Cost per class (scale {_num(costs.get("scale"))}, '
                   f'{e(str(costs.get("generated_at") or "—"))})</h3>\n'
                   '  <div class="scroll"><table><thead><tr><th>Class</th><th class="num">Prior</th>'
                   '<th class="num">Recent</th><th class="num">Blended</th><th class="num">Samples</th>'
                   f'</tr></thead><tbody>{crow}</tbody></table></div>\n'
                   '  <p class="note">The cost model\'s own figures (tools/plan/group_costs.py), copied: '
                   'the plan reads the blended estimate and computes none.</p>\n')
    out.append('</section>\n')
    return "".join(out)


def _num(v) -> str:
    if v is None:
        return "—"
    return f"{v:g}" if isinstance(v, (int, float)) and not isinstance(v, bool) else html.escape(str(v))


def hero(plan: dict, rows: list | None = None, batches: list[dict] | None = None) -> str:
    """The compact header: the closure (with and without pauses when the plan
    carries a capacity record), the critical path's length and slack, and the
    Three-Route Hybrid / joined-batch summary when open groups exist."""
    summ, b = plan["summary"], plan.get("binding") or {}
    cap = plan.get("capacity") or {}
    told = plan.get("closing")
    ap = (told or {}).get("approved")
    about = []
    if summ["closure"] and told:
        about.append(replan.closing_error(told))
    if summ["closure"] and cap:
        about.append("with token pauses")
    tiles = [f'  <div class="stat end"><b>{_date(summ["closure"]) if summ["closure"] else "not known"}</b>'
             f'<span>projected programme close</span>'
             + (f'<em>{html.escape("; ".join(about))}</em>' if about else "") + '</div>\n']
    if ap:
        tiles.append(f'  <div class="stat alt"><b>{_day(ap["p50"])}</b><span>close in the approved plan</span>'
                     f'<em>even odds; four in five by {_day(ap["p80"])}</em></div>\n')
    if cap.get("closure_without_pauses") and not told:
        tiles.append(f'  <div class="stat alt"><b>{_when(cap["closure_without_pauses"])}</b>'
                     f'<span>close without pauses</span>'
                     f'<em>{cap["paused_hours"]:g} h paused before close</em></div>\n')
    if b:
        tiles.append(f'  <div class="stat"><b>{b.get("critical_path_hours", 0):g} h</b>'
                     f'<span>critical path, {len(plan["critical_path"])} groups</span>'
                     f'<em>slack {b.get("critical_path_slack_hours", 0):g} h</em></div>\n')
    sched = [r for r in (rows or []) if r["st"] != "done" and r["start"]]
    if sched:
        ta = sum(1 for r in sched if r.get("track") == "A")
        tb = sum(1 for r in sched if r.get("track") == "B")
        ts = sum(1 for r in sched if r.get("track") == "S")
        nb = len(batches or [])
        tiles.append(f'  <div class="stat"><b>{nb}</b>'
                     f'<span>joined/named batches ({summ["batches"]} plan merges)</span>'
                     f'<em>Track A {ta} · Track B {tb} · Track S {ts}</em></div>\n')
    return '<div class="strip hero">\n' + "".join(tiles) + '</div>\n'


def _closure(plan: dict) -> str:
    """The plan's one closing date in words: every text on the page takes it here."""
    c = plan["summary"]["closure"]
    return _date(c) if c else "not known"


def _date(s: str) -> str:
    """An instant as its day: the closing date is not known to the minute."""
    return _t(s).strftime("%a %d %b")


def _day(s: str) -> str:
    return dt.date.fromisoformat(s).strftime("%a %d %b")


#: The closing inputs (`replan.closing_inputs`) in a reader's words.
CLOSING_INPUTS = {"terms": "the round's closing terms", "approved": "the approved plan",
                  "notes": "the design notes owed", "pace": "the pace of merges a week's allowance gives",
                  "accounts": "what each account has left", "late": "the late groups still to come"}


#: The most batches the closing list names; past it the table of groups does.
CLOSING_NAMES_MAX = 20


def closing_block(plan: dict) -> str:
    """Under the header: what the one closing date is made of and what is left
    before the round can close, from plan.json's `closing`. With an input
    unread it names the input and gives no date. Empty for a plan without it."""
    c = plan.get("closing")
    if not c:
        return ""
    e, n = html.escape, plan["generated"].get("round")
    rows = []
    if c["unread"]:
        why = "; ".join(f"{CLOSING_INPUTS.get(x['input'], x['input'])}: {x['why']}" for x in c["unread"])
        head = (f"No closing date is given: something it rests on could not be read ({why}). The other "
                f"dates on this page leave it out and are earlier than they will prove.")
    else:
        head = (f"The round closes {_closure(plan)}, as the record stands now; {replan.closing_error(c)}. "
                f"The date moves when the record does; the approved plan's date stays beside it, so that "
                f"a slip shows.")
        span = (_t(c["work_list_at"]) - _t(plan["generated"]["start"])).total_seconds() / 3600
        rows += [("The work listed today", f"{span:.1f} h", "from now, if nothing below came in the way")]
        rows += [(x["term"][:1].upper() + x["term"][1:], f"{x['hours']:+.1f} h", f"{x['value']}; {x['source']}")
                 for x in c["parts"]]
    table = "".join(f'<tr><td>{e(a)}</td><td class="num">{e(b)}</td><td>{e(w)}</td></tr>' for a, b, w in rows)
    f, said = c.get("left"), []
    if f:
        def names(xs: list) -> str:
            if len(xs) > CLOSING_NAMES_MAX:
                return " (named in the table of groups)"
            return f" ({', '.join(map(short, xs))})" if xs else ""
        said = [f"Still open: {len(f['to_do']) + len(f['merged'])} batches. {len(f['to_do'])} are not finished"
                f"{names(f['to_do'])}. {len(f['merged'])} are merged but have follow-ups without a decision, "
                f"{f['merged_carries']} in all{names(f['merged'])}.",
                "Last step after these: " + ("; ".join(f"the closing stamp {short(k)}, {s}" for k, s in f["stamp"])
                                             or "the closing stamp, which the roster does not list") + ".",
                f"After the closing stamp: {len(f['after'])} batches, {f['after_merged']} of them merged, with "
                f"{f['after_carries']} follow-ups without a decision.",
                f"Follow-ups without a decision on finished batches: {f['closed_carries']}.",
                "The list holds what is known today; new work can still be added."]
    return (f'<section id="closing">\n  <h2>When round {e(str(n))} closes</h2>\n  <p class="note">{e(head)}</p>\n'
            + (f'  <div class="scroll"><table><thead><tr><th>Part</th><th class="num">Hours</th>'
               f'<th>What it counts, and its source</th></tr></thead><tbody>{table}</tbody></table></div>\n'
               if rows else "")
            + (f'  <h3>What is left before round {e(str(n))} can close</h3>\n'
               + "".join(f'  <p class="note">{e(x)}</p>\n' for x in said) if said else "") + '</section>\n')


def _when(s: str) -> str:
    return _t(s).strftime("%a %d %b %H:%M")


def render(roster: dict, roster_src: str, plan: dict, snap: dict,
           flow: dict | None = None, phases: tuple | None = None) -> str:
    """The page. Pure: every input is an argument. `phases` is the round's
    phases file as `(doc, violations, shown path)`, drawn below the lanes."""
    # The page covers the plan's round only: a later round's groups are the
    # second tab's (`next_round_pane`), and the issues only they carry are not
    # this round's open issues.
    whole, round_n = roster, plan["generated"].get("round")
    later = (roster_lib.next_round_groups(roster, round_n) if isinstance(round_n, int) else {})
    roster = roster_lib.round_roster(roster, round_n) if later else roster
    theirs = {i for g in later.values() for i in (*(g.get("issues") or []), *(g.get("fixes") or []))}
    mine = {i for g in roster.get("groups", []) for i in (*(g.get("issues") or []), *(g.get("fixes") or []))}
    full_snap = snap
    if theirs - mine:
        snap = {**snap, "issues": [i for i in snap["issues"] if i["number"] not in theirs - mine]}
    if not plan["summary"]["closure"]:
        # No closing date: nothing on the page may give one by another name, so
        # the closing stamp and the work after it are drawn without a time.
        post = set(plan["summary"].get("post_closure") or [])
        plan = {**plan, "stamps": [x for x in plan["stamps"] if x["kind"] != replan.ROUND_CLOSE],
                "summary": {**plan["summary"], "post_closure_finish": None},
                "groups": {k: {**g, "start": None, "finish": None} if k in post else g
                           for k, g in plan["groups"].items()}}
    rows = build_rows(roster, plan, snap)
    batches, batch_by_group = resolve_batches(roster, plan, snap, rows)
    svg, drawn = swimlanes(plan, rows, None, batches, batch_by_group)
    gen, summ = plan["generated"], plan["summary"]
    caps, model = gen["caps"], gen["model"]
    slots, every = caps["slots"], caps["stamp_every"]
    chain = plan["critical_path"]
    waves_of = {g: w["wave"] for w in plan["waves"] for g in w["groups"]}
    counts = {k: sum(1 for r in rows if r["st"] == k) for k in _STRIP}
    # One predicate for the strip and the row label: a not-done group with a
    # merged part (a carries-open one included) is part merged.
    counts["partial"] = sum(1 for r in rows if r["part"])
    open_iss = ("—" if snap.get("offline") else str(sum(
        1 for i in snap["issues"]
        if i["state"] == "OPEN" and i["number"] not in TRACKING_ISSUES)))
    n_open_rows = sum(1 for r in rows if r["st"] != "done")
    n_sched = sum(1 for r in rows if r["st"] != "done" and r["finish"])
    order = {k: i for i, k in enumerate(("S", "M", "L", "XL"))}
    sizes = ", ".join(f"{k} {v:g} h" for k, v in sorted(
        model["sizes_hours"].items(), key=lambda kv: (order.get(kv[0], 99), kv[0])))
    e = html.escape
    tabbed = bool(later and plan.get("next_round"))

    trs = group_rows(rows, batch_by_group)
    stamps = "".join(
        f'<tr><td class="mono">{e(s["version"])}</td><td class="mono">{_when(s["at"])}</td>'
        f'<td>{e(", ".join(map(short, s["carries"])) or "—")}</td>'
        f'<td class="mono">{e(s["kind"])}</td></tr>' for s in plan["stamps"])
    wave_batches_of: dict[int, list[dict]] = {}
    for bi in batches:
        for wn in bi["waves"]:
            wave_batches_of.setdefault(wn, []).append(bi)
    waves = "".join(
        f'<tr><td class="mono">{w["wave"]}</td><td class="mono">{_when(w["opens"])}</td>'
        f'<td class="mono">{_when(w["drains"])}</td>'
        f'<td>{e(", ".join(map(short, w["groups"])) or "—")}</td>'
        f'<td>{" ".join(_batch_pill(bi) for bi in wave_batches_of.get(w["wave"], [])) or "—"}</td>'
        f'<td class="mono">{e(w["stamp"] or "—")}</td></tr>' for w in plan["waves"])
    crit = " → ".join(f'{e(short(g))} <span class="cpw">w{waves_of.get(g, "—")}</span>'
                      for g in chain)
    inherited = len((gen.get("inherited_coordinator") or {}).get("groups") or [])
    try:
        rnd = f"Round {roster_lib.roster_round(roster_src.rsplit(':', 1)[-1])} "
    except roster_lib.RosterNotFound:
        rnd = ""
    has_waves = any(w.get("opens") for w in (plan.get("waves") or []))
    wave_leg = ('\n    <span><i style="background:var(--wave-bg);border-color:var(--wave-bd)">'
                '</i>wave opening</span>' if has_waves else "")
    batch_leg = ('\n    <span><i style="background:var(--b0);border-color:var(--b0)">'
                 '</i>joined/named merge batch (color stripe + merge-target bracket)</span>'
                 if batches else "")
    fill = {
        "title": f"{rnd}Fix Plan",
        "now": _t(gen["start"]).strftime("%d %b %H:%M"),
        "source": e(f'{roster_src} @ {gen["roster_blob"][:12]}'),
        "tracking": str(TRACKING_ISSUE), "open_iss": open_iss,
        "tabs_nav": (_TABS_NAV.format(cur=round_n, nxt=plan["next_round"]["round"])
                     if tabbed else ""),
        "pane_open": '<div id="tab-cur" class="tabpane">\n' if tabbed else "",
        "next_pane": ('</div>\n<div id="tab-next" class="tabpane" hidden>\n'
                      + next_round_pane(whole, plan, full_snap) + '</div>\n' + _TABS_JS
                      if tabbed else ""),
        "phases": plan_phases.section(*phases, axis=time_axis(plan),
                                                      phase_hours=model.get("phase_hours")) if phases else "",
        "issues_chart": issues_section(roster, plan, snap),
        "flow": flow_section(plan, rows, flow),
        "hero": hero(plan, rows, batches),
        "closing_block": closing_block(plan),
        "capacity_strip": capacity_strip(plan),
        "capacity_section": capacity_section(plan),
        "swim_tools": swim_toolbar(rows, batches),
        "batches_section": batches_section(batches, rows),
        "wave_legend": wave_leg,
        "batch_legend": batch_leg,
        "pause_legend": ('\n    <span><i style="background:var(--pause);opacity:.35;border-color:var(--pause)">'
                         '</i>token pause: no seat runs</span>' if plan.get("capacity") else ""),
        "svg": svg, "crit": crit or "—", "trs": trs, "stamps": stamps, "waves": waves,
        "tier_legend": e(", ".join(f"{t} {w}" for t, w in sorted(replan.TIER_LEGEND.items()))),
        "slots": str(slots), "every": str(every),
        "slots_note": e(
            ("Running groups are read from refs and open pull requests. "
             if gen.get("liveness") == "evidence" else "")
            + f"Read from plan.json: {summ['groups_open']} scheduled open groups (the lanes), "
            f"of the {n_open_rows} the table lists as not merged; the other {n_open_rows - n_sched} "
            f"are held without a schedule. {summ['batches']} "
            f"merge batches, closure {_closure(plan)}. The programme is closed only when "
            f"{', '.join(summ.get('closure_conditions') or ['(conditions not in plan.json)'])}. "
            f"A wave is the set of groups "
            f"dispatched at one instant; the next opens as soon as one of the {slots} "
            f"pull-request slots frees. Coordinator cap {caps['coordinator_cap']}; "
            f"{inherited} inherited in-progress coordinator groups are recorded in "
            f"plan.json. The line above the lanes is how many groups are in flight at "
            f"each hour, riding the cap. Stamps: one minor per production feature and one patch per {every} production fixes, "
            f"the round's major at closure. {summ.get('production_since_tag', 0)} production "
            f"groups already merged since the last tag count toward the next patch stamp"
            + (f"; {len(summ['post_closure'])} post-closure group(s) run after the "
               f"round-close stamp, in no stamp: {', '.join(map(short, summ['post_closure']))}"
               if summ.get("post_closure") else "")
            + f". Hover any bar, however narrow, for its name, state, "
            f"start, ETA and wave. {drawn} of {max(0, len(chain) - 1)} critical-path links "
            f"are drawn; the ◆ and the caption carry the rest."
            + (f" {len(batches)} joined/named batch(es) are linked with colored merge-target "
               f"brackets; hover any batch pill or bar to highlight all constituent groups."
               if batches else "")),
        "sizes": e(sizes),
        "sizes_provenance": e(model.get("sizes_provenance") or ""),
        "live_pct": f"{model['live_remaining_fraction'] * 100:g}",
        "window": f"{caps['batch_window_minutes']:g}",
    }
    fill.update({f"n_{k}": str(v) for k, v in counts.items()})
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], _TEMPLATE)
    return page


def unavailable_page(what: str) -> str:
    """The refusal page: what could not be read, every figure a dash, no
    table. A reader sees that the plan is unknown, not that it is empty."""
    e = html.escape
    stats = "".join(f'<div class="stat"><b>—</b><span>{e(v)}</span></div>'
                    for v in (*_STRIP.values(), "open issues", "projected programme close"))
    return ("<!doctype html>\n<meta charset=\"utf-8\">\n<title>PLAN UNAVAILABLE</title>\n"
            f"<main>\n<h1>PLAN UNAVAILABLE — {e(what)}</h1>\n"
            f'<div class="strip">{stats}</div>\n'
            "<p>No figure on this page is a measurement. Re-run "
            "<code>tools/plan/replan.py</code> and this page's generator.</p>\n</main>\n")


def _refuse(html_out: str, what: str, detail: list) -> int:
    """Exit 1 with the UNAVAILABLE page written where the page would be."""
    print(f"plan_page: refused, wrote the UNAVAILABLE page: {what}", file=sys.stderr)
    for d in detail:
        print(f"  {d}", file=sys.stderr)
    Path(html_out).write_text(unavailable_page(what), encoding="utf-8")
    return 1


# ---------------------------------------------------------------------- cli

def flow_metrics(repo: str, ref: str, path: str, roster: dict, plan: dict,
                 train_log: str | None) -> dict:
    """`merge_throughput.bottleneck_metrics` over the roster this page drew,
    WIP against the plan's own slot cap."""
    crit, cwhy = mt.critical_read(Path(repo), ref, roster)
    ctx = mt.FlowCtx(repo=Path(repo), tree="origin/main", remote="origin", roster=roster,
                     roster_unavailable="", roster_ref=ref, roster_path=path, prefix="",
                     record_prefix="record/", critical=crit, critical_unavailable=cwhy)
    until = mt.flow_default_until(Path(repo), "origin/main", ref)
    return mt.bottleneck_metrics(ctx, until, Path(train_log) if train_log else None,
                                 int(plan["generated"]["caps"]["slots"]))


def main(argv=None, fetch=fetch_github) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--plan")
    p.add_argument("--html", help="the page to write")
    p.add_argument("--repo", default=".")
    p.add_argument("--roster-ref", default=None,
                   help="default: the plan's own generated.roster_ref")
    p.add_argument("--roster-path", default=None)
    p.add_argument("--gh-repo", default="tvofi/heatpump_optimizer")
    p.add_argument("--github-snapshot", default=None,
                   help="read GitHub state from this JSON file instead of gh")
    p.add_argument("--no-fetch", action="store_true",
                   help="read an origin/ roster ref as this clone has it")
    p.add_argument("--train-log", default=None,
                   help="the live merge train's train.log, for the skip measure")
    p.add_argument("--no-flow", action="store_true", help="draw no flow metrics")
    p.add_argument("--phases", default=None,
                   help="the round's phases file. Default: "
                        "dev/programme/round<N>/phases.json for the plan's own round, "
                        "none if absent. A plan naming no round takes the "
                        "highest N (plan_phases.discover).")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        return _self_test()
    if not (a.plan and a.html):
        p.error("--plan and --html are required")
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    ref = a.roster_ref or plan["generated"].get("roster_ref") or ""
    if ref.startswith("origin/") and not a.no_fetch:
        r = subprocess.run(["git", "-C", a.repo, "fetch", "-q", "origin",
                            f"+refs/heads/{ref[7:]}:refs/remotes/{ref}"],
                           capture_output=True, text=True)
        if r.returncode:
            return _refuse(a.html, f"cannot fetch {ref} to test freshness",
                           [r.stderr.strip()[:200], "--no-fetch reads it as it is"])
    bad = replan.check_plan(plan)
    stale = replan.stale_reason(plan, a.repo, ref, a.roster_path)
    if stale:
        bad.append(f"freshness: {stale}")
    if bad:
        return _refuse(a.html, f"{len(bad)} plan violation(s): {bad[0]}", bad)
    path = roster_lib.roster_path(a.repo, ref, a.roster_path)
    roster = roster_lib.show_roster(a.repo, ref, path)
    snap = (json.loads(Path(a.github_snapshot).read_text(encoding="utf-8"))
            if a.github_snapshot else _fetch_or_offline(fetch, a.gh_repo))
    flow = None if a.no_flow else flow_metrics(a.repo, ref, path, roster, plan, a.train_log)
    pf = a.phases or plan_phases.discover(a.repo, round_n=plan["generated"].get("round"))
    phases = None
    if pf:
        doc, pbad = plan_phases.load(pf)
        for b in pbad:
            print(f"plan_page: phases {pf}: {b}", file=sys.stderr)
        phases = (doc, pbad, plan_phases.shown(pf, a.repo))
    page = render(roster, f"{ref}:{path}", plan, snap, flow, phases)
    Path(a.html).write_text(page, encoding="utf-8")
    print(f"wrote {a.html}: {len(roster_lib.groups_of(roster))} groups, "
          f"closure {plan['summary']['closure'] or 'not known'}")
    return 0


# ------------------------------------------------------------------ self-test

_CLASS_METRICS = {
    "tick": (6.2, 10.0),
    "barlab": (6.4, 11.0),
    "stamplab": (6.2, 10.5),
    "lanelab": (10.5, 13.0),
    "critmark": (6.5, 10.5),
    "closelab": (6.2, 10.0),
    "pauselab": (6.2, 10.0),
    "pausetxt": (6.2, 10.0),
    "accttxt": (6.8, 11.0),
    "resetlab": (6.2, 10.0),
    "wavelab": (6.0, 9.5),
    "batchlab": (6.4, 10.5),
}


def svg_geometry_issues(page_html: str) -> list[str]:
    """Check every `<svg>` in `page_html` for overlapping or clipped `<text>` boxes."""
    issues: list[str] = []
    for svg_m in re.finditer(r"<svg\b([^>]*)>(.*?)</svg>", page_html, re.S):
        attrs, body = svg_m.group(1), svg_m.group(2)
        vb_m = re.search(r'viewBox="([^"]+)"', attrs)
        if not vb_m:
            continue
        vx, vy, vw, vh = (float(v) for v in vb_m.group(1).split())
        la_m = re.search(r'aria-label="([^"]*)"', attrs)
        label = la_m.group(1) if la_m else "svg"
        boxes: list[tuple[float, float, float, float, str]] = []
        for tm in re.finditer(r"<text\b([^>]*)>([^<]*)</text>", body):
            ta, raw_txt = tm.group(1), html.unescape(tm.group(2)).strip()
            if not raw_txt:
                continue
            xm = re.search(r'\bx="([-\d.]+)"', ta)
            ym = re.search(r'\by="([-\d.]+)"', ta)
            if not (xm and ym):
                continue
            x, y = float(xm.group(1)), float(ym.group(1))
            cm = re.search(r'\bclass="([^"]*)"', ta)
            cls = (cm.group(1).split()[0] if cm and cm.group(1).strip() else "tick")
            am = re.search(r'\btext-anchor="([^"]*)"', ta)
            anchor = am.group(1) if am else "start"
            px_ch, h = _CLASS_METRICS.get(cls, (6.2, 10.0))
            w = len(raw_txt) * px_ch
            x0 = x - w if anchor == "end" else (x - w / 2 if anchor == "middle" else x)
            x1 = x0 + w
            y0, y1 = y - h, y + 2.0
            tag = f'{label}:{cls}:"{raw_txt}"'
            if x0 < vx - 0.5 or x1 > vx + vw + 0.5 or y0 < vy - 0.5 or y1 > vy + vh + 0.5:
                issues.append(f"CLIP {tag} box=({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f}) vb=({vx},{vy},{vw},{vh})")
            boxes.append((x0, y0, x1, y1, tag))
        for i, (ax0, ay0, ax1, ay1, atag) in enumerate(boxes):
            for bx0, by0, bx1, by1, btag in boxes[i + 1:]:
                if ax0 < bx1 - 0.5 and bx0 < ax1 - 0.5 and ay0 < by1 - 0.5 and by0 < ay1 - 0.5:
                    issues.append(f"OVERLAP {atag} <-> {btag}")
    return issues


def _self_test() -> int:
    """Every status class, the PR lookups, the struck chip, the summary strip,
    the filled methodology text, and the stale refusal -- all offline."""
    import tempfile
    sys.path.insert(0, str(_SEAT.parents[2] / "tests"))
    from throwaway_git import throwaway_git_environ, throwaway_git_init
    import plan_public  # the public staging's privacy refusal, over a page with phases
    fails: list = []
    n = [0]

    def check(name, ok, got=""):
        n[0] += 1
        if not ok:
            fails.append(f"{name} (got: {str(got)[:300]})")

    def grp(gid, lane, after=(), stage="not-started", branch="", commit=None,
            issues=(), fixes=(), **kw):
        resume = {"stage": stage}
        if branch:
            resume["branch"] = branch
        if commit:
            resume["commit"] = commit
        return {"group": gid, "lane": lane, "kind": "defect", "size": "S",
                "after": list(after), "issues": list(issues), "fixes": list(fixes),
                "brief": f"tvofi, 2026-01-01: Does {gid}. More.", "resume": resume, **kw}

    # the group-id readers take roster_lib.GROUP_NAME's shape: a lower-case segment is part of
    # the id, never its end (R11-CARRY-PREDICT verdict); the upper-case id is the null control
    gr = {"groups": [grp("R11-SEAM", "a"), grp("R11-SEAM-store-cells", "a"),
                     grp("R11-CARRY-PREDICT", "a")]}
    check("a title naming a group with a lower-case segment answers for that group",
          group_of_pr(gr, "", "R11-SEAM-store-cells: carries") == "R11-SEAM-store-cells",
          group_of_pr(gr, "", "R11-SEAM-store-cells: carries"))
    check("an upper-case group id in a title still answers (null control)",
          group_of_pr(gr, "", "R11-CARRY-PREDICT: carries") == "R11-CARRY-PREDICT")
    dm = _DELIVERY_TITLE.match("R11-SEAM-store-cells: carries")
    check("a delivery title naming a lower-case-segment group is read whole",
          bool(dm) and dm.group(1) == "R11-SEAM-store-cells", dm and dm.group(1))
    dm = _DELIVERY_TITLE.match("R11-CARRY-PREDICT: carries")
    check("an upper-case delivery title is read as before (null control)",
          bool(dm) and dm.group(1) == "R11-CARRY-PREDICT")

    roster = {"groups": [
        grp("R9-DONE-SHA", "CO", stage="done", commit="aaaaaaa1", issues=(11,), fixes=(11,)),
        grp("R9-DONE-BR", "CO", stage="done", commit="bbbbbbbb"),
        grp("R9-DONE-NONE", "LE", stage="done", commit="cccccccc"),
        grp("R9-LIVE", "LE", stage="in-progress", branch="fix/r9-live-g", issues=(12,)),
        grp("R9-PART", "UX"),
        grp("R9-BLOCK", "UX", after=("R9-LIVE",)),
        grp("R9-READY", "IN", after=("R9-DONE-SHA",), issues=(13,), fixes=(13,),
            source=roster_lib.OUTSIDE),
        dict(grp("R9-HELD", "IN", stage="absorbed"), absorbed_into="R9-DONE-SHA"),
    ]}
    snap = {
        "issues": [{"number": 11, "title": "eleven", "state": "CLOSED"},
                   {"number": 12, "title": "twelve", "state": "OPEN"},
                   {"number": 13, "title": "thirteen", "state": "OPEN"},
                   {"number": TRACKING_ISSUE, "title": "tracking", "state": "OPEN"}],
        # head `handoff/r9-live-g-pr`: not resume.branch, and its tail is not
        # the group id, so only the tail fallback answers for R9-LIVE.
        "open_prs": [{"number": 31, "head_ref": "handoff/r9-live-g-pr", "title": "x"},
                     {"number": 32, "head_ref": "fix/other", "title": "ci: y (R9-READY)"},
                     {"number": 33, "head_ref": "fix/two", "title": "R9-READY and R9-PART"}],
        "merged_prs": [
            # #21 names its group by neither branch nor title: only the merge
            # commit the roster records ties it to R9-DONE-SHA.
            {"number": 21, "title": "x", "head_ref": "elsewhere",
             "merge_commit_sha": "aaaaaaa1" + "0" * 32, "merged_at": "2026-01-01T00:00:00Z"},
            {"number": 22, "title": "y", "head_ref": "fix/r9-done-br",
             "merge_commit_sha": "d" * 40, "merged_at": "2026-01-02T00:00:00Z"},
            {"number": 23, "title": "R9-PART: part one", "head_ref": "fix/r9-part-1",
             "merge_commit_sha": "e" * 40, "merged_at": "2026-01-03T00:00:00Z"}]}
    durations = json.loads((_SEAT.parents[1] / "plan" / "durations.json").read_text())
    start = dt.datetime(2026, 1, 5, 0, 0)

    def fetch_refused(_repo):
        fails.append("the self-test reached for GitHub")
        raise SystemExit(3)

    # Projected open issues: the pure data function, on its own roster and plan.
    def pg(finish):
        return {"finish": finish}
    ir = {"groups": [
        grp("R9-EARLY", "CO", issues=(1, 2, 5)), grp("R9-LATE", "CO", issues=(1,)),
        grp("R9-NOFIN", "CO", issues=(3, 5)), grp("R9-GONE", "CO", stage="done", issues=(6,)),
        grp("R9-ONLY", "CO", issues=(4, 7))]}
    ip = {"groups": {"R9-EARLY": pg("2026-01-05T10:00:00Z"), "R9-LATE": pg("2026-01-06T10:00:00Z"),
                     "R9-NOFIN": pg(None), "R9-GONE": pg("2026-01-05T01:00:00Z"),
                     "R9-ONLY": pg("2026-01-05T20:00:00Z")}}
    pr_ = project_issues(ir, ip, {1, 2, 3, 4, 5, 6, 99})
    check("issue on two groups closes at the later finish",
          pr_["close_at"].get(1) == _t("2026-01-06T10:00:00Z"), pr_["close_at"])
    check("an issue closed on GitHub is not counted (7 is absent from the open set)",
          7 not in pr_["close_at"] and 7 not in pr_["unplanned"] and 7 not in pr_["other"], pr_)
    check("a group with no planned finish stays flat",
          pr_["unplanned"] == {3, 5} and 3 not in pr_["close_at"], pr_)
    check("an issue with one unplanned carrier is flat, not also closing",
          5 not in pr_["close_at"], pr_["close_at"])
    check("an open issue on a done group or none is excluded and counted",
          pr_["other"] == {6, 99} and set(pr_["close_at"]) == {1, 2, 4}, pr_)
    check("an open issue wired only to a done group, or to none, is an unplanned orphan "
          "naming the groups it was wired to",
          pr_["orphans"] == {6: ["R9-GONE"], 99: []}, pr_["orphans"])
    fr = {"groups": [grp("R9-FIXONLY", "CO", fixes=(8,))]}
    fp = project_issues(fr, {"groups": {"R9-FIXONLY": pg("2026-01-05T10:00:00Z")}}, {8})
    check("an open issue wired only via `fixes` to an open group closes at its finish, "
          "not an unplanned orphan",
          fp["close_at"].get(8) == _t("2026-01-05T10:00:00Z") and not fp["orphans"], fp)
    check("no record issue, #201 or its continuation, is ever an orphan",
          not TRACKING_ISSUES & set(project_issues(ir, ip, {1, *TRACKING_ISSUES})["orphans"]))
    osec = issues_section(ir, dict(ip, generated={"start": "2026-01-05T00:00:00Z"},
                                   summary={"closure": "2026-01-07T00:00:00Z"}),
                          {"issues": [{"number": n, "title": f"t{n}", "state": "OPEN"}
                                      for n in (1, 6, 99, TRACKING_ISSUE)]})
    check("the page lists each orphan as unplanned and flags it",
          'class="note flag">Unplanned: no open group (2)' in osec
          and "#6 t6: unplanned: no open group (wired to R9-GONE)" in osec
          and "#99 t99: unplanned: no open group (wired to no group)" in osec
          and f"#{TRACKING_ISSUE} t{TRACKING_ISSUE}:" not in osec, osec[-600:])
    check("null control: an issue on a not-done group closes at its finish, not unplanned",
          pr_["close_at"].get(4) == _t("2026-01-05T20:00:00Z") and 4 not in pr_["orphans"])

    # A crash mid-arm is a failure of its own, reported with the checks that
    # failed before it (a mutant that breaks the renderer reads as killed).
    try:
        with throwaway_git_environ(), tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            rpath = repo / roster_lib.ROSTERS_DIR / "wave-r9-groups.json"
            rpath.parent.mkdir(parents=True)
            throwaway_git_init(repo, "-q", "-b", "main")

            def commit(r: dict) -> None:
                rpath.write_text(json.dumps(r), encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
                subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "r"], check=True)
            commit(roster)
            r_, ref_, blob_ = replan.load_roster(str(repo), "main")
            plan = replan.build_plan(r_, durations, dict(replan.DEFAULT_CAPS), start,
                                     "v1.0.0", ref_, blob_,
                                     round_n=roster_lib.roster_round(str(rpath)))
            planf, snapf = Path(td) / "plan.json", Path(td) / "snap.json"
            planf.write_text(json.dumps(plan), encoding="utf-8")
            snapf.write_text(json.dumps(snap), encoding="utf-8")

            rows = {r["g"]: r for r in build_rows(roster, plan, snap)}
            st = {g: (r["st"], r["label"], r["pr"]) for g, r in rows.items()}
            check("done: the PR is found by merge commit",
                  st["R9-DONE-SHA"] == ("done", "merged PR #21", "#21"), st["R9-DONE-SHA"])
            check("done: the PR is found by branch when no merge commit matches",
                  st["R9-DONE-BR"] == ("done", "merged PR #22", "#22"), st["R9-DONE-BR"])
            check("done: no PR found falls back to the commit's sha8",
                  st["R9-DONE-NONE"] == ("done", "merged at cccccccc", "merged"),
                  st["R9-DONE-NONE"])
            check("live", st["R9-LIVE"][0] == "live" and st["R9-LIVE"][1] == "in-progress",
                  st["R9-LIVE"])
            check("the open PR maps by the branch-tail fallback",
                  st["R9-LIVE"][2] == "#31", st["R9-LIVE"])
            check("the fallback is needed: roster_lib alone does not map it",
                  roster_lib.group_for_branch(roster, "handoff/r9-live-g-pr") is None)
            check("an open PR whose branch names no group maps by its title",
                  st["R9-READY"][2] == "#32", st["R9-READY"])
            check("a title naming two groups maps to neither",
                  "#33" not in st["R9-PART"][2] + st["R9-READY"][2], st["R9-PART"])
            check("partial: a merged R9-PART: title on an open group",
                  st["R9-PART"][:2] == ("partial", "part merged #23, residual open"),
                  st["R9-PART"])
            check("blocked: an after target not done",
                  st["R9-BLOCK"][:2] == ("blocked", "waiting on LIVE"), st["R9-BLOCK"])
            check("ready: its only after target is done", st["R9-READY"][0] == "ready",
                  st["R9-READY"])
            check("held: a disposition stage is its own class, naming the group it went to",
                  st["R9-HELD"][:2] == ("held", "absorbed into DONE-SHA"), st["R9-HELD"])

            # The scratch generator's five defects, each as a fixture carrying its
            # pre-fix shape; a mutant renderer line restoring the shape fails the
            # arm (r10_plan_page_mutants.py).
            # 1: `groups["R10-ARCH-DOCS"] = {... "stage": "not-started"}` overrode a
            # group the roster calls done. The status is the roster's, every group.
            check("defect 1: every row's status is the roster's own stage",
                  all((rows[g]["st"] == "done") == (_stage(e) in roster_lib.DONE_STAGES)
                      for g, e in roster_lib.groups_of(roster).items()),
                  {g: rows[g]["st"] for g in rows})
            # 2: `EDGES = json.load(REPLAN-EDGES.json)`, a scratch graph differing
            # from the roster's `after`. The fixture graph says R9-READY waits on
            # R9-LIVE; the roster says it waits on a done group.
            scratch_edges = {"R9-READY": ["R9-LIVE"]}
            check("defect 2: the blockers are the roster's after, never a scratch graph",
                  all(rows[g]["blk"] == [a for a in e.get("after") or []
                                         if roster_lib.is_open(roster_lib.groups_of(roster)[a])]
                      for g, e in roster_lib.groups_of(roster).items())
                  and rows["R9-READY"]["blk"] != scratch_edges["R9-READY"],
                  {g: rows[g]["blk"] for g in rows})
            # 3 is the open-issue count, checked on the page below (the issue list
            # holds a closed issue and the tracking issue: `len(ISS) - 1` reads 3).
            # 4: `pr=f"#{MERGED[g]}"` printed a commit prefix as a PR number.
            check("defect 4: a done group with no merged PR names its sha8, never #sha8",
                  st["R9-DONE-NONE"][2] == "merged" and "#cccccccc" not in st["R9-DONE-NONE"][2]
                  and not any(r["pr"].startswith("#c") for r in rows.values()), st["R9-DONE-NONE"])
            # 5: the status text said folded while the pill class stayed `done`. An
            # absorbed group is held, in text and class, and is not counted merged.
            check("defect 5: an absorbed group is not rendered done or delivered",
                  rows["R9-HELD"]["st"] == "held" and "merged" not in rows["R9-HELD"]["label"]
                  and "deliver" not in rows["R9-HELD"]["label"], rows["R9-HELD"])
            check("blocked-by is the roster's after less the done groups",
                  rows["R9-BLOCK"]["blk"] == ["R9-LIVE"] and rows["R9-READY"]["blk"] == [],
                  (rows["R9-BLOCK"]["blk"], rows["R9-READY"]["blk"]))

            page = render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                          plan, snap)
            # An owner-stated price is drawn as the owner's word, on its own row.
            pr_roster = json.loads(json.dumps(roster))
            for g_ in pr_roster["groups"]:
                if g_["group"] == "R9-READY":
                    g_.update(owner_price_minutes=240, owner_price_cite="tvofi: Price it at 4h")
            pr_r, pr_ref, pr_blob = json.loads(json.dumps(r_)), ref_, blob_
            for g_ in pr_r["groups"]:
                if g_["group"] == "R9-READY":
                    g_.update(owner_price_minutes=240, owner_price_cite="tvofi: Price it at 4h")
            pr_plan = replan.build_plan(pr_r, durations, dict(replan.DEFAULT_CAPS), start,
                                        "v1.0.0", pr_ref, pr_blob,
                                        round_n=roster_lib.roster_round(str(rpath)))
            pr_page = render(pr_roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                             pr_plan, snap)
            check("a priced row says its price is owner-stated, not measured",
                  pr_page.count("owner-stated price, not measured") == 1
                  and pr_plan["groups"]["R9-READY"]["duration_minutes"] == 240,
                  pr_plan["groups"]["R9-READY"].get("duration_basis"))
            check("an unpriced plan draws no such tag (null control)",
                  "owner-stated price, not measured" not in page
                  and not any("owner_priced" in g_ for g_ in plan["groups"].values()))
            check("a closed issue's chip is struck",
                  '<span class="chip closer closed" title="eleven">#11</span>' in page)
            check("an open issue's chip is not",
                  '<span class="chip" title="twelve">#12</span>' in page
                  and '<span class="chip closer" title="thirteen">#13</span>' in page)
            for cls, want in (("done", 3), ("live", 1), ("ready", 1), ("partial", 1),
                              ("blocked", 1), ("held", 1)):
                check(f"rows carry the {cls} class", page.count(f'<tr class="{cls}"') == want,
                      page.count(f'<tr class="{cls}"'))
                check(f"the summary strip counts {cls}",
                      f"<b>{want}</b><span>{_STRIP[cls]}</span>" in page)
            check("defect 3: the open-issue count is the open set less the tracking issue",
                  "<b>2</b><span>open issues" in page
                  and len(snap["issues"]) - 1 != 2, re.findall(r"<b>\d+</b><span>open issues", page))
            check("a page that drew is not the UNAVAILABLE page (null control)",
                  "UNAVAILABLE" not in page and "<table" in page)
            check("every template field is filled", "{{" not in page,
                  re.findall(r"\{\{\w+\}\}", page))
            check("the round comes from the roster path", "<h1>Round 9 Fix Plan</h1>" in page)

            # PROPOSAL 1 (tvofi 2026-11-07): a merged carries-open group with
            # every carry marked is closed in the plan and renders merged, with
            # the record step it still owes; one unmarked carry keeps it held.
            def dis_roster(carry):
                return {"groups": roster["groups"] + [
                    dict(grp("R9-DIS", "CO", stage="carries-open", commit="fffffff1",
                             issues=(12,)), carry=carry),
                    grp("R9-AFTER", "CO", after=("R9-DIS",))]}
            for carry, want in ((["a [moved: R9-READY]", "b [dismissed: a duplicate]"], True),
                                (["a [moved: R9-READY]", "b"], False)):
                rd = dis_roster(carry)
                pd = replan.build_plan(rd, durations, dict(replan.DEFAULT_CAPS), start,
                                       "v1.0.0", round_n=9)
                rr = {r["g"]: r for r in build_rows(rd, pd, snap)}
                if want:
                    check("discharged: rendered merged, naming the record step it owes",
                          rr["R9-DIS"]["st"] == "done"
                          and "every carry discharged" in rr["R9-DIS"]["label"]
                          and "close or re-own #12" in rr["R9-DIS"]["label"]
                          and rr["R9-AFTER"]["blk"] == [], (rr["R9-DIS"], rr["R9-AFTER"]["blk"]))
                else:
                    check("discharged (null): one unmarked carry keeps it held and its "
                          "dependent blocked", rr["R9-DIS"]["st"] == "held"
                          and rr["R9-AFTER"]["blk"] == ["R9-DIS"], (rr["R9-DIS"], rr["R9-AFTER"]))

            # PROPOSAL 2: the flow section draws bottleneck_metrics' dict, the
            # alert's lines, and the critical-path lane as the full set.
            flow = bottleneck_check._fixture(
                closed=(4, ""), batches=(None, "no train log named"),
                merge_wait=(([{"pr": 7, "hours": 3.0, "kind": "group", "at_head": True}], 0), ""))
            flow.update(until="2026-01-05 00:00:00+00:00", lead=(({"S": [1.5, 2.5]}, 0), ""))
            fp = render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json", plan, snap, flow)
            check("flow: the alert's breach line is drawn",
                  "BOTTLENECK: throughput 0.67/h" in fp and "<h3>Bottlenecks (2)</h3>" in fp,
                  re.findall(r"BOTTLENECK[^<]*", fp))
            check("flow: an unreadable source is UNAVAILABLE with its reason, the page is not",
                  "BOTTLENECK-UNREADABLE: skip-share -- no train log named" in fp
                  and "PLAN UNAVAILABLE" not in fp)
            check("flow: the critical-path lane lists the plan's full set",
                  f"Critical-path lane ({len(plan['critical_path'])} groups" in fp
                  and all(f'<td class="g">{short(g)}</td>' in fp for g in plan["critical_path"]))
            check("flow: merge-wait and WIP are drawn from the dict",
                  "#7</td><td>group</td><td class=\"mono\">3.0 h" in fp and "19 vs cap 20" in fp)
            check("flow (null): with no metrics the section says not drawn, no zero",
                  "Flow metrics not drawn" in page and "BOTTLENECK" not in page)
            model = plan["generated"]["model"]
            check("the methodology states the plan's sizes and live fraction",
                  f"S {model['sizes_hours']['S']:g} h" in page
                  and f"{model['live_remaining_fraction'] * 100:g}%" in page)
            # The planner's own class: a closed group (merged, or absorbed into
            # another) is not scheduled, so it has no bar, tier or ETA reason.
            def scheduled(g):
                return not plan["groups"][g].get("done")
            check("an absorbed group is held, unscheduled, and has no bar or tier",
                  rows["R9-HELD"]["st"] == "held" and not scheduled("R9-HELD")
                  and rows["R9-HELD"]["tier"] is None
                  and 'data-name="HELD"' not in page)
            check("every open group has a bar; no done group does",
                  all(f'data-name="{short(g)}"' in page for g in rows
                      if rows[g]["st"] != "done" and scheduled(g))
                  and 'data-name="DONE-SHA"' not in page)
            check("critical-path groups carry the mark",
                  all(rows[g]["crit"] for g in plan["critical_path"])
                  and page.count('class="critmark"') == len(plan["critical_path"]))
            # A hotfix that a critical-path group waits on is marked, on or off the chain.
            import copy
            cg = next(g for g in plan["critical_path"] if g != "R9-PART")
            hot_roster = copy.deepcopy(roster)
            for e_ in hot_roster["groups"]:
                if e_["group"] == "R9-PART":
                    e_["hotfix"] = True
                if e_["group"] == cg:
                    e_["after"] = list(e_["after"]) + ["R9-PART"]
            hot_rows = {r["g"]: r for r in build_rows(hot_roster, plan, snap)}
            cold_roster = copy.deepcopy(hot_roster)
            for e_ in cold_roster["groups"]:
                if e_["group"] == "R9-PART":  # kind bug and no flag: no hotfix (roster_lib.is_hotfix)
                    e_.pop("hotfix")
                    e_["kind"] = "bug"
            cold_rows = {r["g"]: r for r in build_rows(cold_roster, plan, snap)}
            def marked(roster_, plan_=plan):
                """The rows whose rendered name cell carries the hotfix mark."""
                return re.findall(r'class="cp hotcp" title="hotfix blocking a critical-path '
                                  r'group">▲</span>([^<]*)<div', render(
                                      roster_, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                                      plan_, snap))

            def staged(stage):
                r_ = copy.deepcopy(hot_roster)
                for e_ in r_["groups"]:
                    if e_["group"] == "R9-PART":
                        e_["resume"] = dict(e_.get("resume") or {}, stage=stage)
                return r_
            nc = next(g for g, r in rows.items()
                      if not r["crit"] and r["st"] != "done" and g != "R9-PART")
            off_cp = copy.deepcopy(roster)
            for e_ in off_cp["groups"]:
                if e_["group"] == "R9-PART":
                    e_["hotfix"] = True
                if e_["group"] == nc:
                    e_["after"] = list(e_.get("after") or []) + ["R9-PART"]
            dis_plan = copy.deepcopy(plan)
            dis_plan["groups"]["R9-PART"]["discharged"] = True
            check("a hotfix a critical-path group waits on is marked, on its row of the page",
                  [g for g, r in hot_rows.items() if r["hot"]] == ["R9-PART"]
                  and marked(hot_roster) == [short("R9-PART")], marked(hot_roster))
            nulls = {"non-hotfix": marked(cold_roster), "no crit edge": marked(roster),
                     "off-path edge": marked(off_cp) if roster_lib.is_hotfix(
                         roster_lib.groups_of(off_cp)["R9-PART"]) and "R9-PART" in
                     roster_lib.groups_of(off_cp)[nc]["after"] else ["fixture lost its edge"],
                     "released (refuted)": marked(staged("refuted")),
                     "closed (deferred)": marked(staged("deferred")),
                     "discharged": marked(hot_roster, dis_plan)}
            check("hotfix mark (null): a non-hotfix on the edge, a hotfix only an off-path "
                  "group waits on, a released, a closed and a discharged predecessor mark no row",
                  not any(nulls.values())
                  and not any(r["hot"] for r in cold_rows.values())
                  and not any(r["hot"] for r in rows.values()), str(nulls))
            check("the closure conditions are stated on the page",
                  "The programme is closed only when no open pull requests, no handoffs, "
                  "no carries, no findings, no leads, only the coordination issue open." in page,
                  re.findall(r"The programme is closed[^.]*\.", page))
            check("every open group's tier is shown, and a merged group's is not",
                  all(f'<td class="tier">{rows[g]["tier"]}</td>' in page
                      for g in rows if rows[g]["tier"] is not None)
                  and all(rows[g]["tier"] is None for g in rows if not scheduled(g))
                  and '<td class="tier">—</td>' in page
                  and '<th title="dispatch tier' in page,
                  {g: rows[g]["tier"] for g in rows})
            check("an outside request off the critical path is the top tier, and its "
                  "hover and the legend say so",
                  "R9-READY" not in plan["critical_path"]
                  and rows["R9-READY"]["tier"] == replan.TIER_TOP
                  and "outside request" in rows["R9-READY"]["why"]
                  and all(f"{t} {html.escape(w)}" in page
                          for t, w in replan.TIER_LEGEND.items()),
                  (rows["R9-READY"], plan["critical_path"]))
            check("the critical path is the top tier and production tier 4 (the owner's order)",
                  all(rows[g]["tier"] == replan.TIER_TOP for g in plan["critical_path"])
                  and any(rows[g]["tier"] == replan.TIER_PRODUCTION_WORK
                          for g in rows if scheduled(g)),
                  {g: rows[g]["tier"] for g in rows})
            check("each open group's ETA cell names why it starts when it does",
                  all(f'title="{html.escape(rows[g]["why"])}"' in page and plan["groups"][g]["start_reason"]
                      in rows[g]["why"] for g in rows
                      if rows[g]["st"] != "done" and scheduled(g)),
                  {g: rows[g]["why"] for g in rows})
            check("a planned stamp is drawn", 'class="stampline"' in page)
            check("every planned stamp is drawn on the axis, the round-close one after "
                  "closure included",
                  page.count('class="stampline"') == len(plan["stamps"])
                  and _t(plan["stamps"][-1]["at"]) >= _t(plan["summary"]["closure"]),
                  (page.count('class="stampline"'), plan["stamps"], plan["summary"]["closure"]))
            # Stamps close on the axis (#4172: nine of thirteen within 50px,
            # two on one x) each keep a readable label: the chart's own label
            # boxes, read back from the SVG, never intersect.
            near = json.loads(json.dumps(plan))
            at0 = _t(near["stamps"][0]["at"])
            near["stamps"] = [dict(near["stamps"][0], version=f"v1.0.{i}",
                                   at=(at0 + dt.timedelta(minutes=11 * (i // 2)))
                                   .strftime("%Y-%m-%dT%H:%M:%SZ"))
                              for i in range(6)] + near["stamps"][-1:]
            nsvg, _ = swimlanes(near, build_rows(roster, near, snap))
            labs = [(float(a), float(b), anch or "start", v) for a, b, anch, v in re.findall(
                r'<text x="([\d.]+)" y="([\d.]+)" class="stamplab"(?: text-anchor="(end)")?>([^<]*)<', nsvg)]
            boxes = [((a - len(v) * STAMP_LABEL_PX_PER_CHAR, b - 10, a, b) if anch == "end"
                      else (a, b - 10, a + len(v) * STAMP_LABEL_PX_PER_CHAR, b))
                     for a, b, anch, v in labs]
            clash = [(p_, q) for i, p_ in enumerate(boxes) for q in boxes[i + 1:]
                     if p_[0] < q[2] and q[0] < p_[2] and p_[1] < q[3] and q[1] < p_[3]]
            clipped = [bx for bx in boxes if bx[0] < 0 or bx[2] > 1180]
            check("stamps close on the axis draw labels that never overlap (#4172)",
                  len(labs) == len(near["stamps"]) and not clash and not clipped,
                  (labs, clash, clipped))
            check("the closure stamp renders as the round's major, kind round-close",
                  '<td class="mono">v9.0.0</td>' in page
                  and f'<td class="mono">{replan.ROUND_CLOSE}</td></tr>' in page
                  and "v1.1.0" not in page, plan["stamps"][-1])
            check("the filter and hide-merged controls ship",
                  'id="hide-done"' in page and 'data-f="blocked"' in page)
            check("no machine path in the page", not re.search(r"/(home|Users|tmp)/", page))
            # The caption's figure is the links the chart draws, not the ones it
            # leaves to the marks: two fixtures where those differ, one each way.
            links = max(0, len(plan["critical_path"]) - 1)
            check("the caption counts the links drawn (none drawn, one left)",
                  page.count('class="critline"') == 0 and links == 1
                  and f"0 of {links} critical-path links are drawn" in page,
                  re.findall(r"\d+ of \d+ critical-path links", page))
            apart = json.loads(json.dumps(plan))
            apart["groups"]["R9-BLOCK"]["lane"] = "Product UX"  # adjacent lane: drawn
            page2 = render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                           apart, snap)
            check("the caption counts the links drawn (one drawn, none left)",
                  page2.count('class="critline"') == 1
                  and f"1 of {links} critical-path links are drawn" in page2,
                  re.findall(r"\d+ of \d+ critical-path links", page2))

            # Token capacity (tvofi 2026-12-06): each pause a shaded band labelled
            # with its reason, the capacity strip, both closures; none without it.
            a0, z0 = time_axis(plan)
            p_from = a0 + (z0 - a0) / 3
            p_to = a0 + (z0 - a0) / 2
            capd = json.loads(json.dumps(plan))
            capd["capacity"] = {
                "measured_at": iso_(a0), "straddle_resume_minutes": 60,
                "pauses": [{"from": iso_(p_from), "to": iso_(p_to), "reason": "A spent",
                            "hours": 1.0}],
                "paused_hours": 1.0, "deferred": [], "cut": {},
                "runs": [{"from": iso_(a0), "to": iso_(p_from), "account": "A"},
                         {"from": iso_(p_to), "to": None, "account": "B"}],
                "accounts": [{"id": "A", "weekly_used_pct": 90, "resets_at": iso_(p_to)}],
                "burn_pct_per_hour": {"A": 2.0}, "exhaustion": {"A": iso_(p_from)},
                "closure_without_pauses": iso_(z0 - (p_to - p_from))}
            cpage = render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json", capd, snap)
            check("capacity: a pause is a shaded band across the lanes, labelled with its "
                  "reason; the strip and both closures are drawn",
                  cpage.count('class="pauseband"') == 1 and "paused: A spent" in cpage
                  and 'id="capacity-strip"' in cpage and "close without pauses" in cpage
                  and "A resets" in cpage and "A burns 2 % of its week per hour" in cpage
                  and 0 <= cpage.find('id="capacity-strip"') < cpage.find("<h2>Swimlanes"))
            # The one closing date (R13-PLAN-one-date), at every place that gives it.
            told = json.loads(json.dumps(capd))
            at_ = told["summary"]["closure"]
            told["closing"] = {
                "at": at_, "work_list_at": iso_(a0 + dt.timedelta(hours=10)), "unread": [],
                "error": {"early_days": 2, "late_days": 3},
                "approved": {"p50": "2026-02-01", "p80": "2026-02-03", "start": iso_(a0), "source": "f"},
                "parts": [{"term": "late groups", "value": "3 of 4 still to come", "source": "the plan", "hours": 7.5}],
                "left": {"to_do": ["R9-LIVE"], "merged": ["R9-PART"], "merged_carries": 2,
                         "stamp": [["R9-STAMP-ROUND-MAJOR", "not-started"]], "after": ["R9-X"],
                         "after_carries": 3, "after_merged": 1, "closed_carries": 4}}
            src9 = f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json"
            tpage = render(roster, src9, told, snap)
            check("closing date: the tile, the block, the capacity note and the slots note give the "
                  "plan's one date, and no second one without pauses",
                  f'<b>{_date(at_)}</b><span>projected programme close</span><em>measured error from '
                  f'2 days too early to 3 days too late; with token pauses</em>' in tpage
                  and f"The round closes {_date(at_)}, as the record stands now; measured error from 2 days" in tpage
                  and f"Closure {_date(at_)} with pauses.</p>" in tpage
                  and f"merge batches, closure {_date(at_)}." in tpage and "without pauses" not in tpage
                  and at_ not in tpage and _when(at_) not in tpage.split("<h2>Swimlanes")[0],
                  [x for x in (at_, _when(at_)) if x in tpage.split("<h2>Swimlanes")[0]])
            check("closing date: the issue chart labels the closure line with the day, not the minute",
                  f'class="closelab">closure {_t(at_).strftime("%d %b")}</text>' in tpage,
                  re.findall(r'class="closelab">[^<]+', tpage))
            check("closing date: the approved plan's date stands beside it, and each part with its "
                  "hours and its source",
                  "<b>Sun 01 Feb</b><span>close in the approved plan</span><em>even odds; four in five "
                  "by Tue 03 Feb</em>" in tpage
                  and '<td>The work listed today</td><td class="num">10.0 h</td>' in tpage
                  and '<td>Late groups</td><td class="num">+7.5 h</td><td>3 of 4 still to come; the plan</td>' in tpage)
            check("closing list: what is open, the closing stamp as the last step, and what was put after it",
                  "Still open: 2 batches. 1 are not finished (LIVE). 1 are merged but have follow-ups without "
                  "a decision, 2 in all (PART)." in tpage
                  and "Last step after these: the closing stamp STAMP-ROUND-MAJOR, not-started." in tpage
                  and "After the closing stamp: 1 batches, 1 of them merged, with 3 follow-ups" in tpage)
            many = json.loads(json.dumps(told))
            many["closing"]["left"]["to_do"] = [f"R9-N{i}" for i in range(CLOSING_NAMES_MAX + 1)]
            check("closing list: more names than a reader can use are left to the table",
                  f"{CLOSING_NAMES_MAX + 1} are not finished (named in the table of groups)."
                  in closing_block(many) and "N3, N4" not in closing_block(many))
            dark = json.loads(json.dumps(told))
            dark["closing"].update(at=None, parts=[], unread=[{"input": "pace", "why": "no such round"}])
            dark["summary"]["closure"] = None
            dpage = render(roster, src9, dark, snap)
            check("closing date: with an input unread the page names it, gives no date of its own under "
                  "any name, and keeps the approved one",
                  "<b>not known</b><span>projected programme close</span></div>" in dpage
                  and "No closing date is given" in dpage
                  and "the pace of merges a week&#x27;s allowance gives: no such round" in dpage
                  and "merge batches, closure not known." in dpage and "Closure not known with pauses" in dpage
                  and at_ not in dpage and _when(at_) not in dpage and 'class="closeline"' not in dpage
                  and f'<td class="mono">{replan.ROUND_CLOSE}</td>' not in dpage
                  and "close in the approved plan" in dpage,
                  [x for x in (at_, _when(at_), 'class="closeline"') if x in dpage])
            # Work after the stamp has no time without a date: its own times cannot show.
            def dark_after(day: str) -> str:
                d = json.loads(json.dumps(dark))
                d["summary"].update(post_closure=["R9-LIVE"], post_closure_finish=f"{day}T06:00:00Z")
                d["groups"]["R9-LIVE"].update(start=f"{day}T01:00:00Z", finish=f"{day}T05:00:00Z")
                return render(roster, src9, d, snap)
            first, second = dark_after("2026-03-05"), dark_after("2026-04-09")
            check("closing date: with no date the work after the closing stamp has no time on the page",
                  first == second, [i for i, (x, y) in enumerate(zip(first, second)) if x != y][:1])
            check("closing null control: a plan without the record draws no block and no approved date",
                  'id="closing"' not in page and "approved plan" not in page)
            # From durations.json through replan.closing_inputs and closing_plan to the rendered tile.
            with tempfile.TemporaryDirectory() as err_td:
                def git_(*args, at="2026-12-25T00:00:00Z"):
                    env_ = {**os.environ, "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}
                    return subprocess.run(
                        ["git", "-C", err_td, "-c", "user.name=f", "-c", "user.email=f@example.invalid", *args],
                        check=True, capture_output=True, text=True, env=env_).stdout.strip()
                git_("init", "-q")
                git_("commit", "-q", "--allow-empty", "-m", "m", at="2026-12-25T00:00:00Z")
                sha12 = git_("rev-parse", "HEAD")
                r12p = Path(err_td) / roster_lib.ROSTERS_DIR / "wave-r12-groups.json"
                r12p.parent.mkdir(parents=True)
                r12p.write_text(json.dumps({"groups": [{"group": "R12-A", "size": "M",
                                                        "resume": {"stage": "done", "commit": sha12}}]}))
                pl13 = Path(err_td) / "dev/audit/rounds/round13/PLAN/PLAN.json"
                pl13.parent.mkdir(parents=True)
                pl13.write_text(json.dumps({"closing": {"p50": "2027-01-10", "p80": "2027-01-15",
                                                        "start": "2026-12-30T00:00:00Z"},
                                            "groups": [{"group": "R13-A"}]}))
                git_("add", "-A")
                git_("commit", "-q", "-m", "records", at="2026-12-30T00:00:00Z")
                git_("update-ref", "refs/remotes/origin/main", "HEAD")
                r13 = {"groups": [grp("R13-A", "CO", size="S")]}
                cap13 = {"doc": {"measured_at": "2026-12-31T00:00:00Z", "accounts": [
                    {"id": "A", "weekly_used_pct": 10, "resets_at": "2027-01-05T00:00:00Z"}]}, "pauses": []}
                now13 = dt.datetime(2026, 12, 31, 0, 0)
                terms13 = replan.closing_inputs(err_td, 13, r13, durations, cap13, now13)
                e13 = durations["closing"]["13"]["error"]
                plan13 = replan.closing_plan(
                    lambda d, p: replan.build_round_plan(r13, d, dict(replan.DEFAULT_CAPS), now13,
                                                         "v1.0.0", "main", "", round_n=13),
                    durations, [], terms13, now13)
                plan13["closing"]["left"] = replan.closing_left(r13, {})
                page13 = render(r13, f"main:{roster_lib.ROSTERS_DIR}/wave-r13-groups.json", plan13,
                                {"issues": [], "open_prs": [], "merged_prs": []})
                want_err = (f"measured error from {e13['early_days']} days too early "
                            f"to {e13['late_days']} days too late")
                check("closing error: durations.json reaches plan.closing.error and the rendered tile",
                      terms13["unread"] == [] and plan13["closing"]["error"] == e13
                      and f'<span>projected programme close</span><em>{want_err}</em>' in page13,
                      (terms13["unread"], plan13["closing"].get("error")))
            # No work drawn in a pause (tvofi 2026-12-07): a group's bar is one
            # rect per plan segment, a gap where the plan moved its work past a
            # pause; a group without segments is one rect (the null control).
            segd = json.loads(json.dumps(plan))
            sg_n, sg = next((n, g) for n, g in sorted(segd["groups"].items())
                            if g.get("start") and g.get("finish") and not g.get("done")
                            and _t(g["finish"]) - _t(g["start"]) >= dt.timedelta(hours=3))
            s0, f0 = _t(sg["start"]), _t(sg["finish"])
            sg["segments"] = [[sg["start"], iso_(s0 + (f0 - s0) / 3)],
                              [iso_(s0 + 2 * (f0 - s0) / 3), sg["finish"]]]
            rows_s = build_rows(roster, segd, snap)

            def bars_of(svg_, name):
                m_ = re.search(r'<g class="grp"[^>]*data-name="%s".*?</g>' % re.escape(short(name)),
                               svg_, re.S)
                return re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" '
                                  r'height="[\d.]+" rx="3" class="bar', m_.group(0)) if m_ else None
            two, one = bars_of(swimlanes(segd, rows_s)[0], sg_n), bars_of(
                swimlanes(plan, build_rows(roster, plan, snap))[0], sg_n)
            check("swimlanes: a group's bar is one rect per plan segment, with a gap where "
                  "the plan moved its work past a pause; no segments, one rect",
                  two is not None and len(two) == 2 and one is not None and len(one) == 1
                  and float(two[0][0]) + float(two[0][1]) < float(two[1][0]), (two, one))
            # A phone never shrinks the lanes (tvofi 2026-12-07): the chart keeps
            # at least its own width and LANE_MIN_PX_PER_HOUR, and scrolls instead.
            mw = re.search(r'<svg viewBox="0 0 (\d+) [\d.]+" width="\d+" class="lanes" '
                           r'style="min-width:(\d+)px"', page)
            ax0, ax1 = time_axis(plan)
            span_ = max(1.0, (ax1 - ax0).total_seconds() / 3600)
            check("swimlanes: drawn at least their own width and LANE_MIN_PX_PER_HOUR px per "
                  "hour, unshrunk on a narrow screen (the timeline scrolls)",
                  mw is not None and int(mw.group(2)) >= int(mw.group(1))
                  and (int(mw.group(2)) * (int(mw.group(1)) - (plan_phases.AXIS_LW + 20)) / int(mw.group(1))
                       >= span_ * LANE_MIN_PX_PER_HOUR - 1)
                  and "svg.lanes{max-width:none" in page and page.count('class="lanes"') == 1,
                  mw.groups() if mw else page[:0])
            check("capacity null control: a plan without capacity draws no band, strip or "
                  "allocation",
                  "pauseband" not in page.split("</style>", 1)[1]
                  and 'id="capacity' not in page and "close without pauses" not in page)
            sec = issues_section(roster, plan, snap)
            check("the issues chart is the first section after the swimlanes, drawn from the "
                  "open set",
                  0 <= page.find("<h2>Swimlanes") < page.find("Projected open issues")
                  < page.find("<h2>Groups</h2>")
                  and "2 open now" in page and "1 other open issue is on no open group: #3394 (the record issue)." in page
                  and "Unplanned: no open group" not in page
                  and sec.count("<polyline") == 1, re.findall(r"\d+ open now", page))
            # Count sentence: pluralised from the count, the unplanned clause
            # dropped when none are listed (carry 2).
            one = _other_issues_sentence({"other": {201}, "orphans": {}})
            many = _other_issues_sentence({"other": {201, 77, 78}, "orphans": {77: [], 78: []}})
            check("the other-issues sentence for none says none, not a zero count",
                  _other_issues_sentence({"other": set(), "orphans": {}})
                  == "no other open issue is on no open group.")
            held_n = sum(1 for g in rows if rows[g]["st"] != "done" and not scheduled(g))
            check("the lede counts the open groups held without a schedule",
                  held_n >= 1 and f"the other {held_n} are held without a schedule" in page,
                  re.findall(r"the other \d+ are held", page))
            check("the other-issues sentence is singular for one and drops the zero clause",
                  one == "1 other open issue is on no open group: #201 (the record issue)."
                  and "0 listed" not in one, one)
            check("null control: several with unplanned orphans pluralise and keep the clause",
                  many == "3 other open issues are on no open group: #201 (the record issue) "
                  "and the 2 listed below as unplanned.", many)
            # Wave None and a null in the sort key never render as Python (carry 3).
            nowave = json.loads(json.dumps(plan))
            nowave["groups"]["R9-BLOCK"].update(wave=None, sort_key=[None, 4, "R9-BLOCK"])
            npage = render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                           nowave, snap)
            check("a group with no wave and a null in its sort key renders no None",
                  'data-wave="None"' not in npage and "wave None" not in npage
                  and "sort key [" not in npage and "None" not in
                  "".join(re.findall(r"<svg.*?</svg>", npage, re.S))
                  and "sort key —, 4, R9-BLOCK" in npage, re.findall(r".{30}None.{20}", npage)[:3])
            check("null control: a group at a wave renders wave N and data-wave=N",
                  re.search(r'data-wave="\d+"', page) and re.search(r"wave \d+</title>", page),
                  re.findall(r'data-wave="[^"]*"', page)[:3])
            # One predicate for the strip's part-merged count and the row label.
            co_roster = {"groups": roster["groups"] + [grp("R9-CO", "CO", stage="carries-open")]}
            co_snap = dict(snap, merged_prs=snap["merged_prs"] + [
                {"number": 24, "title": "R9-CO: part one", "head_ref": "fix/r9-co-1",
                 "merge_commit_sha": "f" * 40, "merged_at": "2026-01-04T00:00:00Z"}])
            co_plan = json.loads(json.dumps(plan))
            co_plan["groups"]["R9-CO"] = dict(co_plan["groups"]["R9-PART"])
            co_rows = {r["g"]: r for r in build_rows(co_roster, co_plan, co_snap)}
            co_page = render(co_roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                             co_plan, co_snap)
            want_part = sum(1 for r in co_rows.values() if "part merged" in r["label"]
                            and r["st"] != "done")
            check("a carries-open group holding a merged part counts in the strip as its row does",
                  co_rows["R9-CO"]["st"] == "held" and "part merged #24" in co_rows["R9-CO"]["label"]
                  and want_part >= 2
                  and f"<b>{want_part}</b><span>part merged, residual open</span>" in co_page,
                  (want_part, re.findall(r"<b>\d+</b><span>part merged", co_page)))
            check("null control: no part-merged group reads 0",
                  "<b>0</b><span>part merged, residual open</span>" in render(
                      roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                      plan, dict(snap, merged_prs=snap["merged_prs"][:2])))
            check("the group note and the issues note state how the two counts relate",
                  f"of the {sum(1 for r in build_rows(roster, plan, snap) if r['st'] != 'done')} "
                  "the table lists as not merged" in page
                  and "The status strip counts 2 open issues, the record issues left out: the 2 "
                  "drawn here plus the 0 unplanned." in page, re.findall(r"status strip counts[^.]*", page))
            # A markdown heading in a brief renders as plain text (carry 4).
            hb = roster_lib.one_line_brief({"brief": "# Fixer brief\n\nDo the thing.\nMore."})
            dr = {r["g"]: r for r in build_rows(
                {"groups": [grp("R9-D", "CO", after=("R9-OPEN",), stage="done", commit="aaaaaaa1"),
                            grp("R9-OPEN", "CO")]}, dict(plan, groups={
                                "R9-D": plan["groups"]["R9-DONE-SHA"],
                                "R9-OPEN": plan["groups"]["R9-READY"]}), snap)}
            check("a done row lists no open group under Blocked by",
                  dr["R9-D"]["blk"] == [], dr["R9-D"]["blk"])
            check("the Part merged filter matches the held part-merged row",
                  'data-part="1"' in co_page and "f==='partial'&&part==='1'" in co_page
                  and 'data-part="1"' not in render(roster, f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json",
                                                    plan, dict(snap, merged_prs=snap["merged_prs"][:2])))
            check("a description beginning '# Fixer brief' renders without the '#', lines joined",
                  hb.startswith("Fixer brief") and "#" not in hb and "\n" not in hb, hb)
            check("null control: a description with no heading is unchanged",
                  roster_lib.one_line_brief({"brief": "Does X. More."}) == "Does X.")
            no_gh = {"issues": [], "open_prs": [], "merged_prs": [], "offline": True}
            check("no GitHub state: the chart is omitted with a note",
                  "Omitted" in issues_section(roster, plan, no_gh)
                  and "<polyline" not in issues_section(roster, plan, no_gh))

            out = Path(td) / "page.html"
            argv = ["--plan", str(planf), "--html", str(out), "--repo", str(repo),
                    "--github-snapshot", str(snapf)]
            check("a fresh plan renders (null control)",
                  main(argv, fetch=fetch_refused) == 0 and out.is_file())
            check("null control: a checkout with no phases file draws no phases section",
                  'id="phases"' not in out.read_text(encoding="utf-8")
                  and "PHASES UNAVAILABLE" not in out.read_text(encoding="utf-8"))
            out.unlink()
            plan_phases.fixture_checks(check)
            # The three cases of one page: groups and phases, phases only, groups only.
            src = f"main:{roster_lib.ROSTERS_DIR}/wave-r9-groups.json"
            fx = (plan_phases.fixture(), [], "dev/programme/round9/phases.json")
            groups_only = render(roster, src, plan, snap)
            both = render(roster, src, plan, snap, None, fx)
            sec = plan_phases.section(*fx, axis=time_axis(plan))
            check("groups and phases: the page is the groups-only page plus the phases section, "
                  "every section, table and control of it kept",
                  sec in both and both.replace(sec, "", 1) == groups_only,
                  [ln for ln in both.replace(sec, "", 1).splitlines() if ln not in groups_only][:3])
            check("groups and phases: the phases section sits below the swimlanes, above "
                  "the issues chart and the tables",
                  0 <= both.find("<h2>Swimlanes</h2>") < both.find('id="phases"')
                  < both.find("<h2>Groups</h2>"))
            word = ("above" if both.index("<h2>Swimlanes</h2>")
                    < both.index("<h2>Round 9 phases</h2>") else "below")
            check("groups and phases: the printed direction to the group lanes is the page's order",
                  f"The fix waves are the group lanes {word}, " in both,
                  re.findall(r"group lanes \w+", both))
            ticks = [re.findall(r'<text x="([\d.]+)" y="14" class="tick">([^<]*)', x)[:4]
                     for x in (sec, swimlanes(plan, build_rows(roster, plan, snap))[0])]
            check("groups and phases: the phases are drawn on the swimlanes' own time axis",
                  ticks[0] and ticks[0] == ticks[1], ticks)
            # durations.json, then build_plan, then render: the production path.
            plan_m = replan.build_plan(r_, dict(durations, phase_hours={"finders": 7.5}),
                                       dict(replan.DEFAULT_CAPS), start, "v1.0.0", ref_, blob_,
                                       round_n=roster_lib.roster_round(str(rpath)))
            measured = render(roster, src, plan_m, snap, None, fx)
            check("a phase durations.json prices reaches the plan's model and the page prints "
                  "its figure; one it does not prints 'duration unmeasured', never a zero or a "
                  "typed constant; the rest a dash",
                  plan_m["generated"]["model"].get("phase_hours") == {"finders": 7.5}
                  and "phase_hours" not in plan["generated"]["model"]
                  and replan.check_plan(plan_m) == []
                  and "7.5 h (plan model)" in measured and "duration unmeasured" in measured
                  and "duration unmeasured" in both and "plan model)" not in both
                  and measured.count("duration unmeasured") == both.count("duration unmeasured") - 1,
                  (both.count("duration unmeasured"), measured.count("duration unmeasured")))
            check("null control, groups only: no phases section, nothing of the phases drawn",
                  'id="phases"' not in groups_only and "PHASES UNAVAILABLE" not in groups_only)
            empty = replan.build_plan({"groups": []}, json.loads(
                (_SEAT.parents[1] / "plan" / "durations.json").read_text(encoding="utf-8")),
                dict(replan.DEFAULT_CAPS), _t(plan["generated"]["start"]), "v1.0.0", "main",
                "", round_n=9)
            phases_only = render({"groups": []}, src, empty, snap, None, fx)
            check("phases only (a round with no fix group yet): the page renders the phases "
                  "and the group sections, with no group row",
                  'id="phases"' in phases_only and "<h2>Swimlanes</h2>" in phases_only
                  and '<tbody id="rows"></tbody>' in phases_only, phases_only[:200])
            check("null control, phases only: the same empty roster with no phases file draws none",
                  'id="phases"' not in render({"groups": []}, src, empty, snap))
            # A round's page covers that round's groups only; the next round's are
            # the second tab, on a preliminary schedule from this round's closure
            # (owner, 2026-11-13). The roster of round 9 plus two groups of round 10.
            def later_roster(*extra):
                return {"groups": roster["groups"] + [
                    grp("R10-NEXT-A", "IN", issues=(77,)),
                    grp("R10-NEXT-B", "IN", after=("R10-NEXT-A", "R9-LIVE"), size="M")]
                    + [grp(x, "IN") for x in extra]}
            caps_ = dict(replan.DEFAULT_CAPS)

            def planned(r):
                return replan.build_round_plan(r, durations, caps_, start, "v1.0.0", "main",
                                               "", round_n=9)
            p0, p2, p3 = planned(roster), planned(later_roster()), planned(later_roster("R10-NEXT-C"))
            snap77 = dict(snap, issues=snap["issues"] + [
                {"number": 77, "title": "seventy-seven", "state": "OPEN"}])
            check("a roster with a next-round group plans the same closure, groups, stamps "
                  "and waves as the roster without it (null control: the plans differ in "
                  "next_round alone)",
                  {k: v for k, v in p2.items() if k != "next_round"} == p0
                  and "next_round" not in p0 and p2["next_round"]["round"] == 10,
                  [k for k in p0 if p0[k] != p2.get(k)])
            nsub = p2["next_round"]["plan"]
            check("the next round is scheduled apart, from this round's closure, on the same "
                  "model; an after-edge to this round's group is dropped, one inside it kept",
                  set(nsub["groups"]) == {"R10-NEXT-A", "R10-NEXT-B"}
                  and nsub["generated"]["start"] == p2["summary"]["closure"]
                  and nsub["groups"]["R10-NEXT-B"]["after"] == ["R10-NEXT-A"]
                  and nsub["groups"]["R10-NEXT-B"]["start"] >= nsub["groups"]["R10-NEXT-A"]["finish"]
                  and nsub["generated"]["model"] == p2["generated"]["model"]
                  and nsub["summary"]["closure_stamp"] == "v10.0.0"
                  and replan.check_plan(p2) == [], str(nsub["summary"])[:200])
            try:
                replan.build_round_plan({"groups": roster["groups"] + [
                    grp("R10-NEXT-A", "IN"), grp("R9-BAD", "IN", after=("R10-NEXT-A",))]},
                    durations, caps_, start, "v1.0.0", "main", "", round_n=9)
                check("a group of this round waiting on a later round's group is refused", False)
            except replan.PlanError as exc:
                check("a group of this round waiting on a later round's group is refused",
                      "later round" in str(exc), str(exc))
            only = render(roster, src, p0, snap)
            tabbed = render(later_roster(), src, p2, snap77)
            tabbed3 = render(later_roster("R10-NEXT-C"), src, p3, snap77)

            def panes(page):
                a_ = page.index('<div id="tab-cur" class="tabpane">\n') + len('<div id="tab-cur" class="tabpane">\n')
                b_ = page.index('</div>\n<div id="tab-next"')
                return page[a_:b_], page[b_:]
            cur2, nxt2 = panes(tabbed)
            cur3, nxt3 = panes(tabbed3)
            check("the current round's tab is the page without the next round's groups: strip, "
                  "closure, lanes, rows and every section, though a next-round group carries an "
                  "open issue",
                  cur2 == only[only.index('<div class="strip hero">'):only.index("</main>")],
                  [ln for ln in cur2.splitlines() if ln not in only][:3])
            check("adding a next-round group changes nothing on the current tab and adds one "
                  "bar to the other",
                  cur3 == cur2 and nxt2.count('<g class="grp" data-tab="next"') == 2
                  and nxt3.count('<g class="grp" data-tab="next"') == 3
                  and 'data-name="NEXT-' not in cur3)
            check("the second tab is labelled preliminary, names the closure it starts at, and "
                  "lists its groups; the first tab names none of them",
                  "Round 10 (preliminary)" in tabbed and "Preliminary: round 10" in nxt2
                  and f"starting at round 9's planned closure ({_date(p2['summary']['closure'])})." in nxt2
                  and _when(p2["summary"]["closure"]) not in nxt2.split('<p class="note preliminary">')[1].split("</p>")[0]
                  and "NEXT-A" in nxt2
                  and "NEXT-A" not in cur2 and 'id="rows-next"' in nxt2)
            check("null control: a page whose roster has no next-round group has no tabs",
                  'class="tabs"' not in only and "tab-next" not in only)
            check("a plan recorded without a next-round schedule draws no round-10 row and no tab",
                  "NEXT-A" not in render(later_roster(), src, p0, snap)
                  and "tab-next" not in render(later_roster(), src, p0, snap))
            broken = {**p2, "next_round": {**{k: v for k, v in p2["next_round"].items()
                                              if k != "plan"}, "unavailable": "boom"}}
            check("a next round that cannot be planned is an UNAVAILABLE tab, never an absent one",
                  "UNAVAILABLE: boom" in render(later_roster(), src, broken, snap))
            bad_nxt = json.loads(json.dumps(p2))
            del bad_nxt["next_round"]["plan"]["generated"]["model"]
            check("check_plan checks the next round's plan: a violation in it is the round "
                  "plan's, named by the next round (null control: p2 reads [] above)",
                  replan.check_plan(bad_nxt)
                  == ["next round 10: model: the plan records no duration model (generated.model)"],
                  replan.check_plan(bad_nxt))
            unplannable = later_roster()
            unplannable["groups"][-2] = dict(unplannable["groups"][-2], savings="lots")
            try:
                pu = planned(unplannable)
                nu = pu["next_round"]
                check("a later round the model refuses is next_round.unavailable, the round's "
                      "own plan unchanged, drawn as an UNAVAILABLE tab",
                      "plan" not in nu and "R10-NEXT-A: savings is not a number" in nu["unavailable"]
                      and {k: v for k, v in pu.items() if k != "next_round"} == p0
                      and "UNAVAILABLE: R10-NEXT-A: savings is not a number"
                      in render(unplannable, src, pu, snap77), nu)
            except replan.PlanError as exc:
                check("a later round the model refuses is next_round.unavailable, the round's "
                      "own plan unchanged, drawn as an UNAVAILABLE tab", False, str(exc))
            far = later_roster("R11-FAR-A", "R12-FAR-B")
            pf_ = planned(far)
            check("groups of rounds past the nearest are counted in beyond, not scheduled, and "
                  "the tab says so (null control: a roster with none counts 0 and says nothing)",
                  pf_["next_round"]["round"] == 10 and pf_["next_round"]["beyond"] == 2
                  and set(pf_["next_round"]["plan"]["groups"]) == {"R10-NEXT-A", "R10-NEXT-B"}
                  and "2 more group(s) belong to rounds after 10" in render(far, src, pf_, snap77)
                  and p2["next_round"]["beyond"] == 0 and "more group(s) belong" not in tabbed,
                  pf_["next_round"].get("beyond"))
            # Liveness is replan's (groups[g].live), not the stage word: a group running by
            # evidence is live, a demoted stage word is not; the lede names refs only on evidence.
            pe = json.loads(json.dumps(p0))
            pe["groups"]["R9-READY"]["live"] = True
            pe["groups"]["R9-LIVE"]["live"] = False
            pe["generated"].update(liveness="evidence", demoted_live=["R9-LIVE"])
            re_ = {r["g"]: r for r in build_rows(roster, pe, snap)}
            r0 = {r["g"]: r for r in build_rows(roster, p0, snap)}
            check("a group live by evidence (no live stage word) renders live and running; one "
                  "whose stage word has no ref or PR renders not live, saying so (null control: "
                  "the stage-word plan keeps both as before)",
                  re_["R9-READY"]["st"] == "live" and re_["R9-READY"]["label"].startswith("running (open PR or work ref)")
                  and re_["R9-LIVE"]["st"] != "live"
                  and re_["R9-LIVE"]["label"].endswith(", stage word in-progress has no ref or PR")
                  and r0["R9-READY"]["st"] == "ready" and r0["R9-LIVE"]["st"] == "live"
                  and r0["R9-LIVE"]["label"].startswith("in-progress"),
                  {g: (re_[g]["st"], re_[g]["label"], r0[g]["st"], r0[g]["label"]) for g in ("R9-READY", "R9-LIVE")})
            clause = "Running groups are read from refs and open pull requests."
            check("the lede names refs and open PRs only on an evidence plan (null control: a "
                  "stage-word plan's page carries no such clause)",
                  clause in render(roster, src, pe, snap) and p0["generated"]["liveness"] == "stage word"
                  and clause not in only, p0["generated"].get("liveness"))
            # Carry 3: a figure on the page equals the rows it counts.
            part_snap = dict(snap, merged_prs=snap["merged_prs"] + [
                {"number": 24, "title": "R9-HELD: part", "head_ref": "fix/held",
                 "merge_commit_sha": "f" * 40, "merged_at": "2026-01-04T00:00:00Z"}])
            pp = render(roster, src, p0, part_snap)
            n_strip = int(re.search(r"<b>(\d+)</b><span>part merged", pp).group(1))
            n_rows = pp.count('data-part="1"><td class="g">')
            n_label = len(re.findall(r'<span class="pill [a-z]+"[^>]*>[^<]*part merged', pp))
            check("the strip's part-merged count equals the rows that read part merged "
                  "(an absorbed group a merged PR names is not one)",
                  n_strip == n_rows == n_label and n_strip >= 1
                  and "part merged" not in {r["g"]: r for r in build_rows(
                      roster, p0, part_snap)}["R9-HELD"]["label"], (n_strip, n_rows, n_label))
            n_open = len(re.findall(r'<tr class="(?!done)[a-z]+" data-st', pp))
            m_ = re.search(r"of the (\d+) the table lists as not merged; the other (\d+) are held", pp)
            check("the lede's open-group figures equal the rows: not-merged rows, and the "
                  "held remainder against the plan's scheduled groups",
                  m_ and int(m_.group(1)) == n_open
                  and int(m_.group(2)) == n_open - p0["summary"]["groups_open"], (m_ and m_.groups(), n_open))
            check("a markdown brief renders as its title or first sentence, never a bare list marker",
                  roster_lib.one_line_brief({"brief": "1. N-x (#1): does a thing. More."}) == "N-x (#1): does a thing."
                  and roster_lib.one_line_brief({"brief": "# Fixer brief X: land Y\nState found: z."})
                  == "Fixer brief X: land Y"
                  and roster_lib.one_line_brief({"brief": "Plain. Two."}) == "Plain.")
            pf = Path(td) / "outside" / "phases.json"
            pf.parent.mkdir()
            pf.write_text(json.dumps(plan_phases.fixture()), encoding="utf-8")
            check("--phases FILE: the page draws the round's phases, below the group lanes",
                  main(argv + ["--phases", str(pf)], fetch=fetch_refused) == 0
                  and 0 <= out.read_text(encoding="utf-8").find("<h2>Swimlanes</h2>")
                  < out.read_text(encoding="utf-8").find('id="phases"'))
            text = out.read_text(encoding="utf-8")
            check("a page with phases names no host path: plan_public's privacy refusal passes",
                  str(pf.parent) not in text and plan_public.refusal(text) is None,
                  plan_public.refusal(text))
            home = repo / "dev" / "programme" / "round9"
            home.mkdir(parents=True)
            (home / "phases.json").write_text(json.dumps(plan_phases.fixture()), encoding="utf-8")
            main(argv, fetch=fetch_refused)
            text = out.read_text(encoding="utf-8")
            check("with no --phases, the checkout's newest round phases file is drawn",
                  'id="phases"' in text and "dev/programme/round9/phases.json" in text, text[:300])
            (home / "phases.json").write_text('{"round": 9, "phases": [{"phase": "x"}]}')
            main(argv, fetch=fetch_refused)
            text = out.read_text(encoding="utf-8")
            check("an invalid phases file draws PHASES UNAVAILABLE; the group lanes still stand",
                  "PHASES UNAVAILABLE" in text and "<h2>Swimlanes</h2>" in text, text[:300])
            (home / "phases.json").unlink()
            out.unlink()

            # Round mismatch: a Round 12 plan rendered from a checkout carrying
            # only round11/phases.json must not pull Round 11's phases (and v10.0.0).
            r11d = repo / "dev" / "programme" / "round11"
            r11d.mkdir(parents=True, exist_ok=True)
            r11_ph = plan_phases.fixture()
            r11_ph["round"] = 11
            r11_ph["phases"][0]["entry"] = "round 10 closed by the v10.0.0 tag"
            (r11d / "phases.json").write_text(json.dumps(r11_ph), encoding="utf-8")
            r12_rpath = repo / roster_lib.ROSTERS_DIR / "wave-r12-groups.json"
            r12_roster = {"groups": [
                {**grp(f"R12-G{i:03d}", "CO"),
                 "kind": "feature" if i % 15 == 0 else "defect",
                 "size": "L" if i % 4 == 0 else "M",
                 "after": [f"R12-G{i - 15:03d}"] if i >= 15 else []}
                for i in range(131)]}
            r12_rpath.write_text(json.dumps(r12_roster), encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "r12"], check=True)
            r12_r, r12_ref, r12_blob = replan.load_roster(str(repo), "main",
                                                          f"{roster_lib.ROSTERS_DIR}/wave-r12-groups.json")
            r12_plan = replan.build_plan(r12_r, durations, dict(replan.DEFAULT_CAPS), start,
                                         "v11.0.0", r12_ref, r12_blob, round_n=12)
            r12_pf = Path(td) / "r12_plan.json"
            r12_pf.write_text(json.dumps(r12_plan), encoding="utf-8")
            r12_out = Path(td) / "r12_page.html"
            main(["--plan", str(r12_pf), "--html", str(r12_out), "--repo", str(repo),
                  "--roster-path", f"{roster_lib.ROSTERS_DIR}/wave-r12-groups.json",
                  "--github-snapshot", str(snapf), "--no-flow"], fetch=fetch_refused)
            r12_html = r12_out.read_text(encoding="utf-8")
            check("round mismatch: Round 12 page does not discover round11/phases.json or leak v10.0.0",
                  'id="phases"' not in r12_html and "v10.0.0" not in r12_html,
                  re.findall(r"Round 11 phases|v10\.0\.0", r12_html))
            # SVG geometry check: zero text overlaps and zero right/left/top/bottom
            # clips across swimlanes, round phases (with long title + t0 forecast),
            # issues chart, and capacity strip on a 131-group long-span plan.
            r12_ph = {"round": 12, "as_of": r12_plan["generated"]["start"], "phases": [
                {"phase": "round-start", "status": "not-started",
                 "forecast": {"start_from": r12_plan["generated"]["start"],
                              "start_to": iso_(_t(r12_plan["generated"]["start"]) + dt.timedelta(hours=12)),
                              "basis": "projection"}},
                {"phase": "plan", "status": "done"},
                {"phase": "instrument-triage", "status": "not-started"}]}
            r12_ax0, r12_ax1 = time_axis(r12_plan)
            r12_cap = dict(r12_plan, capacity={
                "measured_at": iso_(r12_ax0), "straddle_resume_minutes": 60,
                "pauses": [{"from": iso_(r12_ax0 + (r12_ax1 - r12_ax0) * 0.4),
                            "to": iso_(r12_ax0 + (r12_ax1 - r12_ax0) * 0.45),
                            "reason": "A spent", "hours": 6.0}],
                "paused_hours": 6.0, "deferred": [], "cut": {},
                "runs": [{"from": iso_(r12_ax0), "to": iso_(r12_ax0 + (r12_ax1 - r12_ax0) * 0.4), "account": "A"},
                         {"from": iso_(r12_ax0 + (r12_ax1 - r12_ax0) * 0.45), "to": None, "account": "B"}],
                "accounts": [{"id": "A", "weekly_used_pct": 90,
                              "resets_at": iso_(r12_ax1 - dt.timedelta(hours=2))}],
                "burn_pct_per_hour": {"A": 2.0},
                "exhaustion": {"A": iso_(r12_ax1 - dt.timedelta(hours=1))},
                "closure_without_pauses": iso_(r12_ax1)})
            r12_geo_html = render(r12_r, f"main:{roster_lib.ROSTERS_DIR}/wave-r12-groups.json",
                                  r12_cap, snap, None, (r12_ph, [], "dev/programme/round12/phases.json"))
            geo_bad = svg_geometry_issues(r12_geo_html)
            check("svg geometry: 131-group Round 12 page has zero text overlaps and zero clips",
                  not geo_bad, geo_bad[:8])
            # Restore repo HEAD to the original round-9 roster for downstream refusal arms.
            r12_rpath.unlink()
            (r11d / "phases.json").unlink()
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "restore"], check=True)
            r12_out.unlink(missing_ok=True)
            r12_pf.unlink(missing_ok=True)

            def no_gh_binary(_repo):
                raise FileNotFoundError("gh")
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    rc = main(argv[:-2], fetch=no_gh_binary)
            except Exception as exc:  # a crash is the failure this check names
                rc = f"raised {type(exc).__name__}"
            check("no gh binary: the page is still written, chart omitted, no crash",
                  rc == 0 and out.is_file() and "Omitted" in out.read_text(encoding="utf-8"), rc)
            out.unlink(missing_ok=True)

            def refused(variant: dict, why: str) -> tuple:
                """main on a fresh variant of the plan: rc, a file, the refusal."""
                vf = Path(td) / "variant.json"
                vf.write_text(json.dumps(variant), encoding="utf-8")
                err = io.StringIO()
                try:
                    with contextlib.redirect_stderr(err):
                        rc = main(["--plan", str(vf)] + argv[2:], fetch=fetch_refused)
                except Exception as exc:  # a refusal that crashes is not one
                    rc = f"raised {type(exc).__name__}"
                text = out.read_text(encoding="utf-8") if out.exists() else ""
                out.unlink(missing_ok=True)
                return rc, unavailable(text), why in err.getvalue()
            def unavailable(text: str) -> bool:
                """The refusal page: the heading, no table, no figure but a dash."""
                return (text.startswith("<!doctype html>") and "<h1>PLAN UNAVAILABLE — " in text
                        and "<table" not in text and not re.search(r"<b>\d", text))
            modelless = json.loads(json.dumps(plan))
            del modelless["generated"]["model"]
            check("a fresh plan recording no duration model is refused: the UNAVAILABLE page",
                  refused(modelless, "generated.model") == (1, True, True),
                  refused(modelless, "generated.model"))
            violating = json.loads(json.dumps(plan))
            violating["summary"]["stamps"] += 1
            check("the violating variant is fresh: only check_plan can refuse it",
                  replan.stale_reason(violating, str(repo)) is None
                  and replan.check_plan(violating))
            check("a fresh plan that check_plan refuses is refused: the UNAVAILABLE page",
                  refused(violating, "summary: stamp count") == (1, True, True),
                  refused(violating, "summary: stamp count"))
            moved = json.loads(json.dumps(roster))
            moved["groups"][3]["resume"]["stage"] = "done"
            commit(moved)
            with contextlib.redirect_stderr(io.StringIO()):
                rc = main(argv, fetch=fetch_refused)
            text = out.read_text(encoding="utf-8") if out.exists() else ""
            check("a stale plan is refused: the UNAVAILABLE page names the freshness rule",
                  rc == 1 and unavailable(text) and "freshness" in text, (rc, text[:300]))
            out.unlink(missing_ok=True)
            unfetchable = ["--plan", str(planf), "--html", str(out), "--repo", str(repo),
                           "--roster-ref", "origin/no-such-roster", "--github-snapshot", str(snapf)]
            with contextlib.redirect_stderr(io.StringIO()):
                rc = main(unfetchable, fetch=fetch_refused)
            text = out.read_text(encoding="utf-8") if out.exists() else ""
            check("an unfetchable roster ref is refused: the UNAVAILABLE page names it",
                  rc == 1 and unavailable(text) and "origin/no-such-roster" in text,
                  (rc, text[:300]))
            out.unlink(missing_ok=True)
            check("and replan --check refuses the same plan",
                  bool(replan.stale_reason(plan, str(repo))))

            # Batch & wave visualization + Three-Route Hybrid routing (R12-OWNER-MERGE-METHODS).
            # 1. Track classification reads prelude.py predicates cleanly.
            t_roster = {"groups": [
                grp("R12-T-A", "DOCS", files=["docs/configuration.md", "tools/plan/replan.py"]),
                grp("R12-T-B1", "CORE", files=["custom_components/heatpump_optimizer/optimizer.py"]),
                grp("R12-T-B2", "IN", files=["tests/test_smoke.py"]),
                grp("R12-T-S1", "CORE", files=["tests/structure_budgets.json"]),
                grp("R12-T-S2", "CORE", files=["tests/golden/claimed_drift.txt"]),
                grp("R12-T-S3", "IN", files=[".github/workflows/governance.yml"]),
                grp("R12-T-S4", "IN", files=["dev/governance/roles/orchestrator.md"]),
                grp("R12-T-S5", "DOCS", files=["docs/readme_note.md"], owner_gate="tvofi"),
                grp("R12-T-S6", "IN", files=["tools/ci/prelude.py"]),
                grp("R12-T-B3", "IN", files=[".github/ISSUE_TEMPLATE/1-bug_report.yml"]),
            ]}
            tracks_got = {e_["group"]: group_track(e_) for e_ in t_roster["groups"]}
            check("track routing: Track A (LIGHT), Track B (prod + tests/ + unowned .github/), Track S "
                  "(budgets, claims, CODEOWNERS paths, owner_gate)",
                  tracks_got == {
                      "R12-T-A": "A", "R12-T-B1": "B", "R12-T-B2": "B", "R12-T-B3": "B",
                      "R12-T-S1": "S", "R12-T-S2": "S", "R12-T-S3": "S",
                      "R12-T-S4": "S", "R12-T-S5": "S", "R12-T-S6": "S",
                  }, tracks_got)

            # 2. Multi-group plan batches + open batch PR + wave markers render cleanly.
            b_roster = {"groups": [
                grp("R12-B1", "CORE", files=["custom_components/heatpump_optimizer/optimizer.py"]),
                grp("R12-B2", "CORE", files=["custom_components/heatpump_optimizer/dhw_planner.py"]),
                grp("R12-A1", "DOCS", files=["docs/setup.md"]),
                grp("R12-A2", "DOCS", files=["docs/faq.md"]),
                grp("R12-SOLO", "IN", files=["dev/governance/rules/gate-scoping.md"]),
            ]}
            b_plan = replan.build_plan(b_roster, durations, dict(replan.DEFAULT_CAPS), start,
                                       "v11.3.2", "main", "b" * 40, round_n=12)
            # Ensure a multi-group batch in plan.json and a named batch PR in snapshot.
            b_plan["batches"] = [
                {"id": 1, "at": b_plan["groups"]["R12-B1"]["finish"], "groups": ["R12-B1", "R12-B2"]},
                {"id": 2, "at": b_plan["groups"]["R12-SOLO"]["finish"], "groups": ["R12-SOLO"]},
            ]
            b_plan["summary"]["batches"] = 2
            b_snap = {
                "issues": [],
                "open_prs": [
                    {"number": 4964, "head_ref": "fix/r12-batch-l",
                     "title": "feat(r12): Batch L — R12-A1 + R12-A2"},
                ],
                "merged_prs": [],
            }
            b_page = render(b_roster, "main:dev/programme/rosters/wave-r12-groups.json", b_plan, b_snap)
            check("batch viz: multi-group plan batch + named batch PR draw brackets, pills, stripes, "
                  "wave markers, Merge batches table, and Track A/B/S routing",
                  'class="batch-layer"' in b_page and 'class="batch-conn ' in b_page
                  and 'class="batchpill ' in b_page and 'class="bstripe ' in b_page
                  and 'class="wavemk"' in b_page and 'id="merge-batches"' in b_page
                  and "Batch L" in b_page and "#4964" in b_page and "B1" in b_page
                  and "Track A (LIGHT)" in b_page and "Track B (Batch)" in b_page
                  and "Track S (Serial)" in b_page
                  and "Three-Route Hybrid policy (R12-OWNER-MERGE-METHODS)" in b_page
                  and not svg_geometry_issues(b_page)
                  and plan_public.refusal(b_page) is None,
                  (svg_geometry_issues(b_page), plan_public.refusal(b_page)))

            # 3. Graceful empty-batch null control: solo-only batches draw no batch brackets/pills/table.
            solo_plan = json.loads(json.dumps(b_plan))
            solo_plan["batches"] = [
                {"id": i + 1, "at": solo_plan["groups"][g]["finish"], "groups": [g]}
                for i, g in enumerate(["R12-B1", "R12-B2", "R12-A1", "R12-A2", "R12-SOLO"])
            ]
            solo_plan["summary"]["batches"] = 5
            solo_page = render(b_roster, "main:dev/programme/rosters/wave-r12-groups.json",
                               solo_plan, {"issues": [], "open_prs": [], "merged_prs": []})
            solo_body = solo_page.split("</style>", 1)[1]
            check("batch viz (null control): solo-only batches draw zero batch brackets, pills, "
                  "stripes, or Merge batches table while keeping wave markers and Track labels",
                  'class="batch-layer"' not in solo_body and 'class="batch-conn' not in solo_body
                  and 'class="batchpill' not in solo_body and 'class="bstripe' not in solo_body
                  and 'id="merge-batches"' not in solo_body
                  and 'class="wavemk"' in solo_body and 'data-track-code="S"' in solo_body
                  and not svg_geometry_issues(solo_page),
                  svg_geometry_issues(solo_page))

            # 4. Account C CSS styling present in both light and dark themes.
            check("capacity strip: acctC has explicit light and dark CSS color variables",
                  "--accC:" in b_page and ".acctC{fill:var(--accC)}" in b_page)
    except Exception as exc:  # noqa: BLE001 -- reported, never swallowed
        check("the fixture arms ran to the end", False, f"{type(exc).__name__}: {exc}")
    print(f"plan_page self-test: {n[0]} checks, {len(fails)} failed")
    for f in fails:
        print("FAIL", f)
    return 1 if fails else 0


_STRIP = {"done": "groups merged", "live": "fixers working", "ready": "ready, not started",
          "blocked": "waiting on a group", "partial": "part merged, residual open",
          "held": "held by a disposition"}

# The page. `{{name}}` is filled by `render`; every value is escaped there.
_TEMPLATE = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}}</title>
<style>
:root{
  --bg:#f3f5f6; --panel:#ffffff; --fg:#17232b; --muted:#5d6b74; --line:#d8dee2;
  --accent:#d9561f; --done:#2f8f5b; --live:#1f6fb0; --ready:#a07a00; --blocked:#8a96a0; --partial:#75508f;
  --done-bg:#e3f2ea; --live-bg:#e2eef8; --ready-bg:#f6efd6; --blocked-bg:#eceff1; --partial-bg:#efe8f6;
  --display:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --body:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --zebra:#f7f9fa; --hover:#eef3f6; --pause:#6b7780;
  --accA:#2f6fa8; --accB:#7a4fa3; --accC:#2d8a6e; --accD:#b56b26;
  --wave-bg:#e9eff3; --wave-bd:#b6c4ce; --wave-fg:#394c59;
  --trkA:#247a57; --trkA-bg:#e2f3ec; --trkB:#1e62a0; --trkB-bg:#e2eef9;
  --trkS:#a84b18; --trkS-bg:#fbeae0; --warn:#b03a2e; --warn-bg:#fdedec;
  --b0:#1f6fb0; --b1:#7a4fa3; --b2:#218368; --b3:#b8611a; --b4:#a33b6e; --b5:#4f68b5;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#10171c; --panel:#162028; --fg:#e4ebef; --muted:#93a3ad; --line:#2a3842;
  --accent:#f07a42; --done:#5cc48a; --live:#5aa7e6; --ready:#d9b440; --blocked:#76848e; --partial:#b78be0;
  --done-bg:#173226; --live-bg:#152b3d; --ready-bg:#33290f; --blocked-bg:#1e2a32; --partial-bg:#2a1f38;
  --zebra:#19242c; --hover:#1f2d37; --pause:#8a97a1;
  --accA:#4d8fcc; --accB:#a07ad0; --accC:#4db896; --accD:#d9954c;
  --wave-bg:#1e2c36; --wave-bd:#3a4e5c; --wave-fg:#b6c6d0;
  --trkA:#5cc48a; --trkA-bg:#163126; --trkB:#69b0ec; --trkB-bg:#142b40;
  --trkS:#f08c55; --trkS-bg:#381f14; --warn:#f07468; --warn-bg:#381b19;
  --b0:#5aa7e6; --b1:#b58ae6; --b2:#4ec9a3; --b3:#e5944d; --b4:#de75a6; --b5:#839ce8;
  color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#10171c; --panel:#162028; --fg:#e4ebef; --muted:#93a3ad; --line:#2a3842;
  --accent:#f07a42; --done:#5cc48a; --live:#5aa7e6; --ready:#d9b440; --blocked:#76848e; --partial:#b78be0;
  --done-bg:#173226; --live-bg:#152b3d; --ready-bg:#33290f; --blocked-bg:#1e2a32; --partial-bg:#2a1f38;
  --zebra:#19242c; --hover:#1f2d37; --pause:#8a97a1;
  --accA:#4d8fcc; --accB:#a07ad0; --accC:#4db896; --accD:#d9954c;
  --wave-bg:#1e2c36; --wave-bd:#3a4e5c; --wave-fg:#b6c6d0;
  --trkA:#5cc48a; --trkA-bg:#163126; --trkB:#69b0ec; --trkB-bg:#142b40;
  --trkS:#f08c55; --trkS-bg:#381f14; --warn:#f07468; --warn-bg:#381b19;
  --b0:#5aa7e6; --b1:#b58ae6; --b2:#4ec9a3; --b3:#e5944d; --b4:#de75a6; --b5:#839ce8;
  color-scheme:dark}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{background:var(--bg);color:var(--fg);font:15px/1.45 var(--body);margin:0;padding:20px 16px 40px}
main{max-width:1240px;margin:0 auto;display:flex;flex-direction:column;gap:18px}
h1{font:700 1.9rem/1.05 var(--display);letter-spacing:-.01em;margin:0}
h2{font:600 1.05rem/1.15 var(--display);letter-spacing:.06em;text-transform:uppercase;margin:0 0 10px}
h3{font:600 .92rem/1.2 var(--display);letter-spacing:.03em;color:var(--muted);margin:14px 0 8px}
.alerts{margin:0;padding-left:1.2em}
.alerts li{overflow-wrap:break-word}
pre,code{white-space:pre-wrap;overflow-wrap:break-word}
.sub{color:var(--muted);margin:6px 0 0;font-size:.9rem}
.strip{display:flex;flex-wrap:wrap;gap:10px}
.strip.hero .stat{flex:1 1 200px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 14px;min-width:120px;flex:1}
.stat b{display:block;font:600 1.55rem/1.15 var(--mono);font-variant-numeric:tabular-nums}
.stat span{display:block;font-size:.76rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-top:2px}
.stat em{display:block;font-style:normal;font-size:.78rem;color:var(--muted);margin-top:3px}
.stat.end b{color:var(--accent);font-size:1.15rem;padding-top:4px;white-space:nowrap}
.stat.alt b{font-size:1.15rem;padding-top:4px;white-space:nowrap}
section{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px 18px;min-width:0}
.scroll{max-width:100%;overflow-x:auto}
.scroll:has(> table){max-height:78vh;overflow:auto;border:1px solid var(--line);border-radius:6px}
@media (max-width:480px){body{padding:14px 10px 32px}section{padding:12px}h1{font-size:1.65rem}}
svg{display:block;font-family:var(--mono);max-width:100%;height:auto}
svg.lanes{max-width:none;width:100%}
.grid{stroke:var(--line);stroke-width:1}
.tick{fill:var(--muted);font-size:10px}
.lane{fill:transparent;stroke:var(--line)}
.lanelab{fill:var(--muted);font:600 13px var(--display);letter-spacing:.05em;text-transform:uppercase}
.waveband{fill:var(--zebra);stroke:var(--line);stroke-width:.7}
.waveline{stroke:var(--wave-bd);stroke-width:.9;stroke-dasharray:2 4;opacity:.65}
.wavemk{cursor:pointer}
.wavechip{fill:var(--wave-bg);stroke:var(--wave-bd);stroke-width:.9}
.wavelab{fill:var(--wave-fg);font-size:9.5px;font-weight:600}
.bar{stroke-width:1;transition:opacity .12s ease}
.bar.live{fill:var(--live-bg);stroke:var(--live)}
.bar.ready{fill:var(--ready-bg);stroke:var(--ready)}
.bar.blocked{fill:var(--blocked-bg);stroke:var(--blocked)}
.bar.partial{fill:var(--partial-bg);stroke:var(--partial);stroke-dasharray:3 2}
.bar.held{fill:var(--blocked-bg);stroke:var(--blocked);stroke-dasharray:1 2}
.bar.crit{stroke:var(--accent);stroke-width:2.2}
.barlab{fill:var(--fg);font-size:10.5px;paint-order:stroke;stroke:var(--panel);stroke-width:3;stroke-linejoin:round}
.critline{fill:none;stroke:var(--accent);stroke-width:1.6;stroke-dasharray:4 3;opacity:.85}
.critmark{fill:var(--accent);font-size:10px;paint-order:stroke;stroke:var(--panel);stroke-width:2.5;stroke-linejoin:round}
.cpw{color:var(--muted);font:600 .8em var(--mono)}
.occ{fill:none;stroke:var(--accent);stroke-width:1.6;opacity:.9}
.slotcap{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 3}
.stampline{stroke:var(--done);stroke-width:1.2;stroke-dasharray:1 3}
.stamplab{fill:var(--done);font-size:10px;font-weight:600}
.issarea{fill:var(--accent);fill-opacity:.12}
.closeline{stroke:var(--done);stroke-width:1.2;stroke-dasharray:1 3}
.closelab{fill:var(--done);font-size:10px;font-weight:600}
/* Batch connectors, stripes, pills and focus highlighting */
.bc-0{--bc:var(--b0)} .bc-1{--bc:var(--b1)} .bc-2{--bc:var(--b2)}
.bc-3{--bc:var(--b3)} .bc-4{--bc:var(--b4)} .bc-5{--bc:var(--b5)}
.bstripe{fill:var(--bc)}
.batch-conn{cursor:pointer;opacity:.45;transition:opacity .12s ease}
.batch-conn .brail{fill:none;stroke:var(--bc);stroke-width:1.5;stroke-dasharray:3 2}
.batch-conn .bnode{fill:var(--bc);stroke:var(--panel);stroke-width:1.2}
.batchpill{cursor:pointer;transition:opacity .12s ease}
.batchpill .bstem{stroke:var(--bc);stroke-width:1;stroke-dasharray:2 2;opacity:.45}
.batchpill .bpillbg{fill:var(--panel);stroke:var(--bc);stroke-width:1.1}
.batchpill .batchlab{fill:var(--bc);font-size:9.8px;font-weight:700}
svg.lanes.hide-batches .batch-layer{display:none}
svg.lanes.batch-focus g.grp{opacity:.26}
svg.lanes.batch-focus g.grp.batch-hi{opacity:1}
svg.lanes.batch-focus g.grp.batch-hi .bar{stroke-width:2}
svg.lanes.batch-focus .batch-conn{opacity:.12}
svg.lanes.batch-focus .batch-conn.batch-hi{opacity:1}
svg.lanes.batch-focus .batch-conn.batch-hi .brail{stroke-width:2.3;stroke-dasharray:none}
svg.lanes.batch-focus .batchpill{opacity:.25}
svg.lanes.batch-focus .batchpill.batch-hi{opacity:1}
svg.lanes.batch-focus .batchpill.batch-hi .bstem{opacity:.95;stroke-width:1.6}
svg.lanes.track-focus g.grp{opacity:.2}
svg.lanes.track-focus g.grp.track-hi{opacity:1}
.swim-tools{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:8px}
.swim-tools button,.batch-chips button{font:600 .78rem var(--body);background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:999px;padding:3px 10px;cursor:pointer}
.swim-tools button[aria-pressed="true"]{background:var(--fg);color:var(--panel);border-color:var(--fg)}
.batch-chips{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:10px}
.batch-chips .bchip{font:600 .75rem var(--mono);border-color:var(--bc);color:var(--bc);background:var(--panel);padding:2px 9px}
.batch-chips .bchip[aria-pressed="true"]{background:var(--bc);color:#fff}
.chk{display:inline-flex;align-items:center;gap:6px;font-size:.84rem;color:var(--muted);margin-left:6px;cursor:pointer}
.legend{display:flex;flex-wrap:wrap;gap:12px 16px;font-size:.84rem;color:var(--muted);margin-top:10px}
.legend i{display:inline-block;width:14px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px;border:1px solid}
.cpnote{font-size:.86rem;margin-top:10px}
.cpnote b{color:var(--accent)}
table{border-collapse:collapse;width:100%;font-size:.86rem}
th{font:600 .78rem var(--display);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);text-align:left;padding:7px 8px;white-space:nowrap}
thead th{position:sticky;top:0;z-index:2;background:var(--panel);box-shadow:inset 0 -2px 0 var(--line);border-bottom:0}
td{border-bottom:1px solid var(--line);padding:7px 8px;vertical-align:top}
tbody tr:nth-child(even){background:var(--zebra)}
tbody tr:hover{background:var(--hover)}
td.g{font:600 .84rem var(--mono);white-space:nowrap}
td.d{min-width:200px;max-width:420px;overflow-wrap:anywhere}
td.blk{color:var(--muted);font-size:.82rem;max-width:200px;overflow-wrap:anywhere}
td.tier,td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono);white-space:nowrap}
td.num.neg{color:var(--accent);font-weight:600}
.lanec{font:400 .71rem var(--body);color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-top:2px}
.meta-pills{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}
.trk{display:inline-block;font:600 .69rem var(--mono);border-radius:4px;padding:1px 6px;border:1px solid transparent;white-space:nowrap}
.trk-a{background:var(--trkA-bg);color:var(--trkA);border-color:var(--trkA)}
.trk-b{background:var(--trkB-bg);color:var(--trkB);border-color:var(--trkB)}
.trk-s{background:var(--trkS-bg);color:var(--trkS);border-color:var(--trkS)}
.trk-warn{background:var(--warn-bg);color:var(--warn);border-color:var(--warn)}
.bpill{display:inline-block;font:600 .71rem var(--mono);border-radius:4px;padding:1px 6px;border:1px solid var(--bc);color:var(--bc);background:var(--panel);white-space:nowrap}
.bmembers{font-size:.82rem;line-height:1.55;overflow-wrap:anywhere}
.bmem{font-family:var(--mono);font-size:.78rem}
.bmem.live{color:var(--live);font-weight:600}
.bmem.ready{color:var(--ready);font-weight:600}
.bmem.blocked{color:var(--muted)}
.mono{font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap;font-size:.82rem}
.alerts li.mono{white-space:normal}
.wrap{white-space:normal;overflow-wrap:anywhere}
.cp{color:var(--accent);margin-right:4px}
.cp.hotcp{color:var(--ready)}
.pill{display:inline-block;max-width:100%;box-sizing:border-box;border-radius:999px;padding:1px 9px;font-size:.78rem;line-height:1.35;white-space:normal;overflow-wrap:break-word;word-break:normal;border:1px solid}
td.st{min-width:11rem}
.pill.done{background:var(--done-bg);color:var(--done);border-color:var(--done)}
.pill.live{background:var(--live-bg);color:var(--live);border-color:var(--live)}
.pill.ready{background:var(--ready-bg);color:var(--ready);border-color:var(--ready)}
.pill.blocked{background:var(--blocked-bg);color:var(--blocked);border-color:var(--blocked)}
.pill.partial{background:var(--partial-bg);color:var(--partial);border-color:var(--partial);border-style:dashed}
.pill.held{background:var(--blocked-bg);color:var(--blocked);border-color:var(--blocked);border-style:dotted}
.owner-priced{display:inline-block;font:600 .68rem var(--body);color:var(--ready);background:var(--ready-bg);border:1px solid var(--ready);border-radius:4px;padding:0 5px;margin-left:4px;vertical-align:middle}
.na{display:inline-block;font:600 .78rem var(--mono);color:var(--warn);background:var(--warn-bg);border:1px solid var(--warn);border-radius:4px;padding:1px 6px}
.note.flag{color:var(--warn);font-weight:600;border-left:3px solid var(--warn);padding-left:8px}
.note.preliminary{border-left:3px solid var(--accent);padding-left:10px}
.orphans{margin:6px 0 0;padding-left:1.3em;font-size:.83rem}
.orphans li.unplanned{font-family:var(--mono);color:var(--fg);margin:2px 0}
.chip{display:inline-block;font:.76rem var(--mono);border:1px solid var(--line);border-radius:4px;padding:0 5px;margin:0 3px 3px 0}
.chip.closer{border-color:var(--fg);font-weight:600}
.chip.closed{text-decoration:line-through;color:var(--muted)}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}
.filters button{font:600 .8rem var(--body);background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:999px;padding:4px 12px;cursor:pointer}
.filters button[aria-pressed="true"]{background:var(--fg);color:var(--panel);border-color:var(--fg)}
.filters button:focus-visible,.swim-tools button:focus-visible,.batch-chips button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.note{color:var(--muted);font-size:.86rem;max-width:78ch}
.tabs{display:flex;gap:8px;margin-top:10px}
.tabs button{font:600 .9rem var(--body);background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px 6px 0 0;padding:6px 16px;cursor:pointer}
.tabs button[aria-selected="true"]{background:var(--fg);color:var(--panel);border-color:var(--fg)}
.tabpane{display:flex;flex-direction:column;gap:18px}
.tabpane[hidden]{display:none}
.tip{position:fixed;z-index:20;max-width:340px;background:var(--panel);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:8px 11px;font:12px/1.45 var(--body);box-shadow:0 8px 22px rgba(0,0,0,.2);pointer-events:none}
.tip b{font-family:var(--mono);font-size:12.5px}
.tip span{color:var(--muted)}
.tip .tip-meta{display:block;margin-top:3px;padding-top:3px;border-top:1px solid var(--line);font-size:11.5px}
.pauseband{fill:var(--pause);fill-opacity:.16}
.pauseband.solid{fill-opacity:.35}
.pauselab,.pausetxt{fill:var(--fg);font-size:10px;font-weight:600;paint-order:stroke;stroke:var(--panel);stroke-width:3;stroke-linejoin:round}
.acct{stroke:none;fill:var(--accA);fill-opacity:.88}
.acctA{fill:var(--accA)}
.acctB{fill:var(--accB)}
.acctC{fill:var(--accC)}
.acctD{fill:var(--accD)}
.accttxt{fill:#fff;font-size:11px;font-weight:700}
.resetline{stroke:var(--fg);stroke-width:1.2;stroke-dasharray:2 2}
.resetlab{fill:var(--muted);font-size:10px}
.exhmark{fill:var(--accent)}
@media (max-width:1100px){td.d{min-width:160px}}
</style>
<main>
<header>
  <h1>{{title}}</h1>
  <p class="sub">heatpump_optimizer audit programme · snapshot {{now}} UTC · schedule read from <code>plan.json</code> (roster {{source}}) · tracking issue #{{tracking}}</p>
</header>{{tabs_nav}}

{{pane_open}}{{hero}}{{closing_block}}{{capacity_strip}}<section>
  <h2>Swimlanes</h2>
{{swim_tools}}  <div class="scroll">{{svg}}</div>
  <div class="legend">
    <span><i style="background:var(--live-bg);border-color:var(--live)"></i>fixer working</span>
    <span><i style="background:var(--ready-bg);border-color:var(--ready)"></i>ready</span>
    <span><i style="background:var(--blocked-bg);border-color:var(--blocked)"></i>waiting</span>
    <span><i style="background:var(--partial-bg);border-color:var(--partial);border-style:dashed"></i>part merged</span>
    <span><i style="background:var(--blocked-bg);border-color:var(--blocked);border-style:dotted"></i>held</span>
    <span><i style="background:transparent;border-color:var(--accent);border-width:2px"></i>critical path (◆ marks each link)</span>
    <span><i style="background:transparent;border-color:var(--done);border-style:dashed"></i>planned stamp</span>
    <span><i style="background:transparent;border:0;border-top:2px solid var(--accent)"></i>groups in flight above the {{slots}}-slot cap line</span>{{wave_legend}}{{batch_legend}}{{pause_legend}}
  </div>
  <p class="cpnote"><b>Critical path:</b> {{crit}}</p>
  <p class="note">{{slots_note}}</p>
</section>
{{capacity_section}}
<div class="strip">
  <div class="stat"><b>{{n_done}}</b><span>groups merged</span></div>
  <div class="stat"><b>{{n_live}}</b><span>fixers working</span></div>
  <div class="stat"><b>{{n_ready}}</b><span>ready, not started</span></div>
  <div class="stat"><b>{{n_blocked}}</b><span>waiting on a group</span></div>
  <div class="stat"><b>{{n_partial}}</b><span>part merged, residual open</span></div>
  <div class="stat"><b>{{n_held}}</b><span>held by a disposition</span></div>
  <div class="stat"><b>{{open_iss}}</b><span>open issues (excl. the record issues)</span></div>
</div>

{{phases}}{{issues_chart}}
{{flow}}
<section>
  <h2>Groups</h2>
  <div class="filters" role="group" aria-label="Filter by status">
    <button type="button" data-f="all" aria-pressed="true">All</button>
    <button type="button" data-f="live" aria-pressed="false">Working</button>
    <button type="button" data-f="ready" aria-pressed="false">Ready</button>
    <button type="button" data-f="blocked" aria-pressed="false">Waiting</button>
    <button type="button" data-f="partial" aria-pressed="false">Part merged</button>
    <button type="button" data-f="held" aria-pressed="false">Held</button>
    <button type="button" data-f="done" aria-pressed="false">Merged</button>
    <label class="chk"><input type="checkbox" id="hide-done"> Hide merged</label>
  </div>
  <div class="scroll"><table>
    <thead><tr><th>Group</th><th>Description</th><th>Status</th><th title="dispatch tier: {{tier_legend}}">Tier</th><th>PR</th><th>Issues</th><th>Blocked by</th><th>ETA (UTC)</th><th>Wave</th></tr></thead>
    <tbody id="rows">{{trs}}</tbody>
  </table></div>
  <p class="note">Issue chips: bold border = this group closes it; struck through = the issue is closed. ◆ marks the critical path; ▲ marks a hotfix blocking a critical-path group. Route pills show the Three-Route Hybrid track (<code>Track A</code> fast-path <code>LIGHT</code>, <code>Track B</code> bounded joined batch, <code>Track S</code> mandatory serial exception). Tier is the plan's dispatch priority: {{tier_legend}} (— for a merged group); an ETA's hover names the roster field that decided it. Blocked-by lists the roster's <code>after</code> groups not yet done. <b>Part merged</b> means a merged pull request titled with the group delivered part of it and its brief names the residual, so the group stays open and is not counted as merged.</p>
</section>

{{batches_section}}<section>
  <h2>Waves</h2>
  <p class="note">Waves overlap. A wave is the set of groups dispatched at one moment, and the next opens as soon as one of the {{slots}} pull-request slots frees; the cap still binds, no more than {{slots}} groups in flight. A minor stamp is cut per production feature and a patch stamp once {{every}} production fixes have landed. Every row is the plan model's output.</p>
  <div class="scroll"><table>
    <thead><tr><th>wave</th><th>opens (UTC)</th><th>last merge (UTC)</th><th>groups</th><th>batches</th><th>stamp it cuts</th></tr></thead>
    <tbody>{{waves}}</tbody>
  </table></div>
</section>

<section>
  <h2>Planned stamps</h2>
  <div class="scroll"><table>
    <thead><tr><th>Version</th><th>Projected (UTC)</th><th>Carries</th><th>Kind</th></tr></thead>
    <tbody>{{stamps}}</tbody>
  </table></div>
  <p class="note">Cadence: one minor stamp per production feature and one patch stamp per {{every}} production fixes merged, once main's Tests are green and the release notes name every merged PR. The round-close stamp closes the programme: round N's major, vN.0.0, the version <code>stamp.py --round-close N</code> assigns.</p>
</section>

<section>
  <h2>How the ETAs are computed</h2>
  <p class="note">Every figure on this page is <code>plan.json</code>'s, written by <code>tools/plan/replan.py</code>; this renderer draws it and computes no schedule of its own. A wave is the set of groups dispatched at one moment, and the next opens as soon as one of {{slots}} pull-request slots frees, so a wave never waits for the previous one to drain; the cap limits concurrency, not the wave boundary. Duration is dispatch to merge by roster size, as the plan recorded it from <code>tools/plan/durations.json</code>: {{sizes}}. {{sizes_provenance}} A group whose fixer is already working gets {{live_pct}}% of its size duration as the remaining estimate, and starts now, past the slot cap, unless an unmerged dependency holds it; a held (carries-open) group is priced by its open carries, not its size. Hover an ETA for the group's tier, why it starts when it does, its duration basis and its sort key, all the plan's own fields. Those are measured lead times, not effort: review rounds and queueing are inside them. The plan's batching window is {{window}} minutes (solo-PR trade measured in <code>durations.json</code>); in live merge execution (R12-OWNER-MERGE-METHODS), work routes across Track A (<code>LIGHT</code> fast-path where <code>coverage</code> stands down), Track B (bounded 2–4 group joined batches via <code>batch_build.py</code> amortizing the 31-script <code>coverage</code> run and reducing <code>push</code>-on-<code>main</code> cancellations), and Track S (mandatory serial exceptions for budget raises, code-owned policy paths, and golden claim files).</p>
</section>
{{next_pane}}</main>
<div id="tip" class="tip" hidden></div>
<script>
(function(){
  var tip=document.getElementById('tip');
  function move(e){
    var w=tip.offsetWidth||320, h=tip.offsetHeight||120;
    var lx=e.clientX+14; if(lx+w>window.innerWidth-8) lx=Math.max(8,e.clientX-w-14);
    var ty=e.clientY-12; if(ty+h>window.innerHeight-8) ty=Math.max(8,window.innerHeight-h-8);
    tip.style.left=Math.max(8,lx)+'px';
    tip.style.top=Math.max(8,ty)+'px';
  }
  function addLine(parent, text, cls){
    var d=document.createElement('div');
    if(cls) d.className=cls;
    d.textContent=text;
    parent.appendChild(d);
  }
  var pinnedBatch='';
  function setBatchFocus(svg, key){
    if(!svg) return;
    svg.querySelectorAll('.batch-hi').forEach(function(el){el.classList.remove('batch-hi')});
    if(!key){ svg.classList.remove('batch-focus'); return; }
    svg.classList.add('batch-focus');
    svg.querySelectorAll('[data-batch="'+key+'"]').forEach(function(el){el.classList.add('batch-hi')});
  }
  function showBatchTip(d, e){
    var b=document.createElement('b');
    b.textContent=d.batchLabel+' (merge '+d.batchOrder+')';
    tip.replaceChildren(b);
    addLine(tip, d.batchTrack+(d.batchPr&&d.batchPr!=='—'?' · PR '+d.batchPr:''));
    addLine(tip, 'target merge '+d.batchAt+' UTC'+(d.batchWaves&&d.batchWaves!=='—'?' · '+d.batchWaves:''));
    addLine(tip, 'members: '+d.batchMembers, 'tip-meta');
    tip.hidden=false; move(e);
  }
  document.querySelectorAll('svg g.grp').forEach(function(g){
    g.addEventListener('mouseenter',function(e){
      var d=g.dataset, b=document.createElement('b'), s=document.createElement('span');
      b.textContent=d.name; s.textContent=d.state;
      tip.replaceChildren(b, document.createElement('br'), s);
      addLine(tip, 'route '+d.track+' · wave '+d.wave);
      addLine(tip, 'starts '+d.start+' · ETA '+d.eta);
      if(d.batch){
        addLine(tip, d.batchLabel+' (merge '+d.batchOrder+', '+d.batchTrack
          +(d.batchPr&&d.batchPr!=='—'?', PR '+d.batchPr:'')+', target '+d.batchAt
          +'): '+d.batchMembers, 'tip-meta');
        if(!pinnedBatch) setBatchFocus(g.closest('svg'), d.batch);
      }
      tip.hidden=false; move(e);
    });
    g.addEventListener('mousemove',move);
    g.addEventListener('mouseleave',function(){
      tip.hidden=true;
      if(!pinnedBatch) setBatchFocus(g.closest('svg'), '');
    });
  });
  document.querySelectorAll('svg g.batchpill, svg g.batch-conn').forEach(function(el){
    el.addEventListener('mouseenter',function(e){
      if(!pinnedBatch) setBatchFocus(el.closest('svg'), el.dataset.batch);
      showBatchTip(el.dataset, e);
    });
    el.addEventListener('mousemove',move);
    el.addEventListener('mouseleave',function(){
      tip.hidden=true;
      if(!pinnedBatch) setBatchFocus(el.closest('svg'), '');
    });
  });
  document.querySelectorAll('svg g.wavemk').forEach(function(el){
    el.addEventListener('mouseenter',function(e){
      var d=el.dataset, b=document.createElement('b');
      b.textContent=d.wlabel+' ('+d.wcount+' groups)';
      tip.replaceChildren(b);
      addLine(tip, 'opens '+d.wopens+' · drains '+d.wdrains);
      addLine(tip, 'batches: '+d.wbatches+' · stamp: '+d.wstamp, 'tip-meta');
      tip.hidden=false; move(e);
    });
    el.addEventListener('mousemove',move);
    el.addEventListener('mouseleave',function(){tip.hidden=true});
  });
  var mainSvg=document.querySelector('#tab-cur svg.lanes')||document.querySelector('svg.lanes');
  var btog=document.getElementById('toggle-batches');
  if(btog && mainSvg){
    btog.addEventListener('change',function(){mainSvg.classList.toggle('hide-batches', !btog.checked)});
  }
  var bchips=document.querySelectorAll('.batch-chips .bchip');
  bchips.forEach(function(btn){btn.addEventListener('click',function(){
    var key=btn.getAttribute('data-bf');
    pinnedBatch=(pinnedBatch===key)?'':key;
    bchips.forEach(function(x){x.setAttribute('aria-pressed', x.getAttribute('data-bf')===pinnedBatch?'true':'false')});
    setBatchFocus(mainSvg, pinnedBatch);
  })});
  var tbtns=document.querySelectorAll('.swim-tools button[data-tf]');
  tbtns.forEach(function(btn){btn.addEventListener('click',function(){
    var tf=btn.getAttribute('data-tf');
    tbtns.forEach(function(x){x.setAttribute('aria-pressed', x===btn?'true':'false')});
    if(!mainSvg) return;
    mainSvg.querySelectorAll('.track-hi').forEach(function(el){el.classList.remove('track-hi')});
    if(tf==='all'){ mainSvg.classList.remove('track-focus'); return; }
    mainSvg.classList.add('track-focus');
    mainSvg.querySelectorAll('g.grp[data-track-code="'+tf+'"]').forEach(function(el){el.classList.add('track-hi')});
  })});
  var bs=document.querySelectorAll('.filters button'), rows=document.querySelectorAll('#rows tr'),
      bars=document.querySelectorAll('svg g.grp:not([data-tab])'), hide=document.getElementById('hide-done'), f='all';
  function shown(st,part){ return (f==='all'||st===f||(f==='partial'&&part==='1')) && !(hide.checked && st==='done'); }
  function apply(){
    rows.forEach(function(r){ r.hidden=!shown(r.getAttribute('data-st'),r.getAttribute('data-part')); });
    bars.forEach(function(b){ b.style.display=shown(b.getAttribute('data-st'),b.getAttribute('data-part'))?'':'none'; });
  }
  bs.forEach(function(b){b.addEventListener('click',function(){
    bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    f=b.getAttribute('data-f'); apply();
  })});
  hide.addEventListener('change',apply);
})();
</script>
"""


if __name__ == "__main__":
    sys.exit(main())
