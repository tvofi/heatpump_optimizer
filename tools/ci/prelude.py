#!/usr/bin/env python3
"""The umbrella's prelude: what one `ci.yml` run is, computed once.

    python3 -I tools/ci/prelude.py [--changed-from FILE] >> "$GITHUB_OUTPUT"
    python3 -I tools/ci/prelude.py --self-test

Prints `key=value` lines: kind, pr, base, head, scope, workset, range_base, light,
stand_down, machinery, selftests, selftests_2, machinery_rowblind, fast_shards, fast_plan,
defer, legs. It reads the event from
GITHUB_EVENT_NAME / GITHUB_EVENT_PATH, and on a push the runs listing and the
checkout (`push_range`), and nothing else of the run. `derive` and `title` are also the gate's (gate.py derives the event's kind
itself and only cross-checks this job's outputs) and `run-name`'s: ci.yml's
title is the string `title` returns, `sha=` token included (rev2 item 5).

KIND (the same expression as `run-name`):
  review          pull_request_review
  edit            pull_request edited without changes.base
  kernel-points   pull_request labeled with the `kernel-points` label (A2 item 2)
  label           pull_request labeled with any other label: it owns no unit,
                  so its gate only re-judges
  code            everything else (a retarget, every other pull_request action,
                  push, merge_group, workflow_dispatch)
WORKSET is the units a kind's run owns; a code run on a PR carrying the
`kernel-points` label also owns `kernel-points`, which is never required.

A dispatch naming `pr` is VERIFIED against the live PR (open, from this
repository, headed by this SHA, based on `base`) or the prelude fails, and the
gate, which re-verifies, fails with it. A verified one is scoped like that PR's
pull_request run (CI-2): its legs, machinery and self-tests read the three-dot
diff against origin/<base>, which `dispatch_diff` reads from the checkout; an
unreadable or empty diff leaves it unscoped. A non-code run whose workset holds a
SOURCE_READERS unit (pr-contract: an edit run) DEFERS (`busy_sources`, #3885 L3
W1) while a run at its head that it orders after can still add a source: every
EARLIER run and every CODE run, whatever its id (a held run aside). GitHub
does not number a same-second push and body edit in event order
(R10-RCA-CODESCAN-WAIT: the edit run got the lower id in 27 of 94 pairs), so
an id alone orders nothing; a code run never waits, so no cycle forms. A run
can add no source once it is `judging` -- every unit ended and its gate
listed -- not only once it has finished, because that gate may itself be
waiting on this run (gate.py's bounded wait). The read is ONE runs listing, and a
jobs listing per unfinished run it orders after; it never sleeps, so no runner is
held while a source runs. A busy head prints `defer=<run ids>`, and ci.yml's step
`Defer: sources still running` fails the prelude at once; tools/ci/sweep.py re-runs
the failed jobs of that run when a run it deferred to completes (`sweep.undefer`).
A failed read or a rate limit (`RATE-LIMITED`) fails closed (A1 item 4).
Every exit past the argument check also prints one `PRELUDE-TIMING {json}` line to
stderr and the step summary (`timing`, #3885 L3): GET time, backoff time and the runs
deferred to, measured by a ghapi.Meter; it decides nothing and never fails the job.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))                      # -I drops the script's directory
import ghapi  # noqa: E402
import shards  # noqa: E402  (the fast lane's job names: FAST, owed_fast)

CODE_UNITS = ("tests", "codeql", "governance", "hassfest", "validate")
BODY_UNITS = ("arch-score", "budget-raise-gate", "pr-contract")
BODY_ON_EDIT = frozenset(BODY_UNITS)
BODY_ON_REVIEW = frozenset({"budget-raise-gate"})  # owner variant: a review re-runs only budget-raise-gate
# An edit run beside an unfinished code run whose pr-contract has not started
# (R10-CI-SLIM card C3, option A): it judges these two against the live body at
# once and holds no runner waiting; `pr-contract`, which reads the body off the
# API when it starts and needs every unit first, is the code run's, so the
# code run's gate judges the LATEST body.
EDIT_UNDER_CODE = BODY_ON_EDIT - {"pr-contract"}
STARTED = ("in_progress", "completed")
# #3885: the one unit that reads OTHER runs' sources (its red list). A non-code
# run whose workset holds none of these -- a review (budget-raise-gate reads
# reviews only), a label, kernel-points -- holds no runner waiting: its gate
# defers at once on a busy head (gate.py DEFERRAL) and gate-sweep.yml re-runs
# it when the deciding run completes, the completion-driven re-evaluation the
# wait predates. Measured: review run 45300212967's prelude held a runner
# 21.4 min to derive a one-unit verdict.
SOURCE_READERS = frozenset({"pr-contract"})
# R10-CI-SLIM card C7(a): the machinery lanes (tests / arch-instrument, tests /
# closures' recording, governance / env-matrix, governance /
# instrument-self-tests) stand down on a pull request whose every changed file
# is product: the package, its docs, a test script tests/closures.json
# measures, or the data those scripts read (golden fixtures, mutation-ledger
# pins). Anything else -- tools/, .github/, dev/, policy, tests
# infrastructure, a new or unmeasured script, an unknown root file -- runs
# them, and every push runs them.
#
# R10-CI-OWN-DELIVERY-ROW: every pull request carries its own delivery row,
# which is not product, so the rule above idled no pull request.
# dev/audit/harnesses/lane_reads_delivery.recording.json traced each lane's
# steps: tests / arch-instrument reads no path under DELIVERY_DIR, while tests /
# closures (its re-record), governance / env-matrix and governance /
# instrument-self-tests do (policy_lint and its tree-wide `git grep`), so those
# three keep `machinery`. #3885 L4: a lane that reads no row is blind to every
# row, its own pull request's or another's, so `machinery_rowblind` ignores every
# path under DELIVERY_DIR -- and a record branch's list (rows only) idles it.
PRODUCT_PREFIXES = ("custom_components/", "docs/", "tests/golden/", "tests/mutation_ledger/")
PRODUCT_FILES = frozenset({"README.md"})
DELIVERY_DIR = "dev/programme/delivery/"
# (workflow, job) -> the prelude output its steps gate on; the split is
# lane_reads_delivery.py's recording, above. `lane_gates` pins it.
LANE_GATE = {("tests.yml", "arch-instrument"): "machinery_rowblind",
             ("tests.yml", "closures"): "machinery",
             ("tests.yml", "closures-shard"): "machinery",
             ("governance.yml", "env-matrix"): "machinery",
             ("governance.yml", "instrument-self-tests"): "machinery",
             ("governance.yml", "instrument-self-tests-2"): "machinery"}
CLOSURES_JSON = HERE.parents[1] / "tests" / "closures.json"
# #3885 (owner, 2026-11-25): a change that touches no PRODUCTION file is graded
# LIGHT. Production is what an install receives or what HACS reads to publish it:
# the package, and the root files validate-hacs reads -- its ten checks in run
# 45328796343 (job 138271567259) are hacsjson, information (the README), license,
# integration_manifest and six read from the repository's API, not its tree;
# hassfest reads the package alone. `.github/` holds the lanes themselves, so a
# change there is never light: it grades every lane it can change.
PRODUCTION_PREFIXES = ("custom_components/",)
PRODUCTION_FILES = frozenset({"hacs.json", "README.md", "LICENSE"})
NEVER_LIGHT = (".github/",)
# The required lanes that grade only the product, so a light run stands them down
# at the step level and they report success -- unless the change reaches a file
# the lane itself reads: the measured closure of its driver script in
# tests/closures.json, plus the inputs no closure can record (`browser`'s node
# lane, which is NOT_A_TEST; `typing`'s mypy configuration, typing_ruler.py's
# CONFIG_BASENAMES; the pinned installs both lanes make).
LIGHT_LANES = {
    "browser": ("tests/plan_view.py", ("tests/card_browser.mjs", "tests/pwlane/", "tests/requirements-")),
    "typing": ("tests/typing_ruler.py", ("tests/requirements-", "mypy.ini", ".mypy.ini", "setup.cfg",
                                         "pyproject.toml")),
    "hassfest": (None, ()),
    "validate": (None, ()),
    # Coverage measures the package under the suite: it moves only with the package (never
    # light), the scripts and the tracer's own tools, which its cache key hashes. A light
    # push it stands down carries its range base's entry forward (tests.yml).
    "coverage": (None, ("tests/", "tools/coverage/")),
}
# A lane whose driver is a node script no closure records (NOT_A_TEST): its reads are
# derived from that script's own source by node_reads -- every relative import,
# transitively, and every repository path it joins literally -- so a read added to it
# keeps the lane grading without a list to keep in step (rev-3888).
NODE_DRIVERS = {"browser": "tests/card_browser.mjs"}
_NODE_IMPORT = re.compile(r"""(?:\bfrom|\bimport\(?)\s*["'](\.{1,2}/[^"']+)["']""")
_NODE_JOIN = re.compile(r"""path\.join\(\s*repo\s*,\s*((?:(?:"[^"]*"|'[^']*'|`[^`]*`)\s*,?\s*)+)""")
_NODE_LITERAL = re.compile(r""""([^"]*)"|'([^']*)'|`([^`]*)`""")
# The lanes whose every step past the first reads the stand-down; coverage keeps the
# steps that carry its cache entry forward, and the push lanes gate by MACHINERY_IDLE.
STEP_GATED = ("browser", "typing", "hassfest", "validate")
# Orchestrator ruling under mandate 6893738184 (2026-11-25): a light run's python leg
# stands down whatever its suffixes say; the next push that is not light analyzes it.
LIGHT_SKIP_LEGS = ("python",)
# On a light PUSH the full re-measurements its pull requests already made per
# diff stand down as well: the closures re-record and the environment matrix.
LIGHT_PUSH_LANES = ("closures", "env-matrix")
KP = "kernel-points"
UNITS = {                                          # every name a unit owes at a PR head (gate.py's sources)
    "tests": (shards.FAST, "arch-instrument", "browser", "briefs", "typing", "mutation", "closures",
              "closure-scope"),
    "codeql": ("Analyze (actions)", "Analyze (javascript-typescript)", "Analyze (python)"),
    "governance": ("policy-docs", "wave-script", "env-matrix"),
    "hassfest": ("hassfest",),
    "validate": ("validate-hacs",),
    "arch-score": ("arch-score",),                 # owner ruling D-2
    "budget-raise-gate": ("budget-raise-gate",),
    "pr-contract": ("pr-contract",),
}
UNFINISHED = ("queued", "pending", "waiting", "requested", "in_progress")
POLL_S = 60             # tvofi's 60 s floor on a GitHub poll (2026-10-19): gate.py uses it too
_QUEUE_PR = re.compile(r"/pr-([0-9]+)-[0-9a-f]{40}$")


def context(event_name: str, ev: dict, env: dict) -> dict:
    """The flat context `derive` and gate.py read, from the event payload."""
    pr = ev.get("pull_request") or {}
    mg = ev.get("merge_group") or {}
    inputs = ev.get("inputs") or {}
    q = _QUEUE_PR.search(mg.get("head_ref") or "")
    return {
        "event_name": event_name, "action": ev.get("action", ""), "before": ev.get("before") or "",
        "changes_base": bool((ev.get("changes") or {}).get("base")),
        "label": (ev.get("label") or {}).get("name", ""),
        "labels": [x.get("name") for x in pr.get("labels") or []],
        "pr_number": str(pr.get("number") or ""), "base_sha": (pr.get("base") or {}).get("sha") or "",
        "base_ref": (pr.get("base") or {}).get("ref")
        or (mg.get("base_ref") or "").removeprefix("refs/heads/"),
        "queue_pr": q.group(1) if q else "",
        "input_pr": inputs.get("pr") or "", "input_base": inputs.get("base") or "",
        "head": (pr.get("head") or {}).get("sha") or mg.get("head_sha") or env.get("GITHUB_SHA", ""),
        "sha": env.get("GITHUB_SHA", ""), "ref": env.get("GITHUB_REF", ""), "repo": env.get("GITHUB_REPOSITORY", ""),
        "run_id": int(env.get("GITHUB_RUN_ID") or 0), "run_attempt": int(env.get("GITHUB_RUN_ATTEMPT") or 1),
    }


def derive(ctx: dict) -> tuple[str, str, str]:
    """(kind, pr, base) from the event alone."""
    ev = ctx["event_name"]
    if ev == "pull_request_review":
        return "review", str(ctx["pr_number"]), ctx["base_ref"]
    if ev == "pull_request":
        if ctx["action"] == "labeled":
            return (KP if ctx.get("label") == KP else "label"), str(ctx["pr_number"]), ctx["base_ref"]
        k = "edit" if ctx["action"] == "edited" and not ctx.get("changes_base") else "code"
        return k, str(ctx["pr_number"]), ctx["base_ref"]
    if ev == "merge_group":
        return "code", str(ctx.get("queue_pr") or ""), ctx.get("base_ref") or ""
    if ev == "workflow_dispatch":
        return "code", ctx.get("input_pr") or "", ctx.get("input_base") or ""
    return "code", "", ""                    # push


def title(kind: str, pr: str, base: str, sha: str = "") -> str:
    """The run's `run-name`, fixed at creation: a past run's kind is read from it."""
    return f"CI {kind} pr={pr or '-'} base={base or '-'} sha={sha or '-'}"


def parse_title(t: str) -> tuple[str, str, str] | None:
    p = t.split()
    if (len(p) != 5 or p[0] != "CI" or not p[2].startswith("pr=") or not p[3].startswith("base=")
            or not p[4].startswith("sha=")):
        return None
    pr, base = p[2][3:], p[3][5:]
    return p[1], ("" if pr == "-" else pr), ("" if base == "-" else base)


def title_sha(t: str) -> str:
    """The `sha=` token of a title parse_title accepts ('' for '-')."""
    v = t.split()[4][4:]
    return "" if v == "-" else v


def workset(kind: str, pr: str, labels=()) -> set[str]:
    if kind == "edit":
        return set(BODY_ON_EDIT)
    if kind == "review":
        return set(BODY_ON_REVIEW)
    if kind == KP:
        return {KP}
    if kind != "code":
        return set()                         # another label: re-judges only
    return set(CODE_UNITS) | (set(BODY_UNITS) if pr else set()) | ({KP} if KP in labels else set())


def verify_dispatch(ctx: dict, get) -> str:
    """'' when a dispatch's `pr`/`base` name the open PR this SHA heads; else why not."""
    pr, base = ctx["input_pr"], ctx["input_base"]
    if not pr:
        return "" if not base else "dispatch names base without pr"
    if not base:
        return f"dispatch pr={pr} without base"
    st, _, lp = get(f"repos/{ctx['repo']}/pulls/{pr}")
    if st != 200 or not isinstance(lp, dict):
        return f"pulls/{pr}: HTTP {st}"
    if lp.get("state") != "open" or lp["head"]["sha"] != ctx["sha"]:
        return f"dispatch pr={pr} does not name the open PR headed by {ctx['sha'][:12]}"
    if (lp["head"].get("repo") or {}).get("full_name") != ctx["repo"]:
        return f"PR {pr}: its head is not in this repository"
    if lp["base"]["ref"] != base:
        return f"dispatch base={base}, PR {pr} is based on {lp['base']['ref']}"
    return ""


def run_jobs(get, repo: str, run_id, starts=None) -> dict:
    """A run's latest jobs, name -> (status, conclusion); `starts`, when given, is filled
    name -> started_at (gate.gate's source order)."""
    rows = ghapi.paginate(f"repos/{repo}/actions/runs/{run_id}/jobs", {"filter": "latest"}, get=get)
    if starts is not None:
        starts.update((j["name"], j.get("started_at")) for j in rows)
    return {j["name"]: (j["status"], j["conclusion"]) for j in rows}


def owed_needs(run: dict) -> list[str]:
    """The unit job names a run's own title owes (judging's workset rule), `tests /
    closure-scope` aside when the title names no PR; [] for an unreadable title. The fast
    lane owes the shards its listing names, each `tests / fast (3.14, K/N)` of their one N
    (shards.owed_fast), else the one unsharded job (#3902 review)."""
    t = parse_title(run.get("title") or "")
    if t is None:
        return []
    listed = list(run.get("jobs") or {})
    return [k for u in sorted(workset(t[0], t[1]) & set(UNITS)) for n in UNITS[u]
            if not (u == "tests" and n == "closure-scope" and not t[1])
            for k in (shards.owed_fast(listed) if (u, n) == ("tests", shards.FAST) else [f"{u} / {n}"])]


#: A previous attempt's conclusion that still stands while its re-queued need runs again (R4):
#: the need ran green, or never ran (a skipped need, C3). Failure, cancelled and timed_out are
#: what GitHub's "re-run failed jobs" re-queues: a new source, which busy() waits on.
STANDS = ("success", "skipped")


def requeued(run: dict) -> list[str]:
    """The owed needs of a run that its own gate re-run re-queued (GATE-BUSY-REQUEUED-NEEDS),
    from its latest listing alone; the one owner of the domain rule, read by prior_jobs (whether
    to read the previous attempt) and standing() (where to overlay it):
      R1 the run is past attempt 1;
      R2 its latest attempt did not re-run the prelude: the listed prelude completed green and
         started before the attempt's run_started_at. A re-run-all re-runs the prelude too, so
         its queued needs are new sources. Every job of run 43022147048's latest listing reports
         run_attempt 2, carried or re-run, so started_at is the separator; a run or prelude
         with no timestamp reads as today (no overlay);
      R3 the need is owed by the run's title and listed unfinished."""
    if int(run.get("attempt") or 1) <= 1:
        return []                                                                    # R1
    jobs, began = run.get("jobs") or {}, run.get("run_started_at") or ""
    pre = (run.get("starts") or {}).get("prelude") or ""
    if jobs.get("prelude") != ("completed", "success") or not began or not pre or pre >= began:
        return []                                                                    # R2
    return [k for k in owed_needs(run) if k in jobs and jobs[k][0] != "completed"]   # R3


def prior_jobs(get, repo: str, run: dict, log=lambda m: print(m, file=sys.stderr)) -> dict:
    """The previous attempt's jobs of a run, name -> (status, conclusion, started_at), read ONLY
    when requeued(run) names a need: a gate re-run re-queues its skipped needs (run 43022147048
    attempt 2: `pr-contract / pr-contract` queued 14:08:44Z, ran 14:12:53Z). One GET per such
    run per poll; `{}` (today's reading) when the read fails, logged with its reason."""
    if not requeued(run):
        return {}
    path = f"repos/{repo}/actions/runs/{run['id']}/attempts/{int(run['attempt']) - 1}/jobs"
    st, _, doc = get(path, {"per_page": 100})
    rows = doc.get("jobs") if st == 200 and isinstance(doc, dict) else None
    if rows is None or doc.get("total_count", len(rows)) > len(rows):
        log(f"prior attempt of run {run['id']} unread ({path}: HTTP {st}"
            f"{'' if rows is None else ', more than one page'}): judged from the latest listing")
        return {}
    return {j["name"]: (j["status"], j["conclusion"], j.get("started_at")) for j in rows}


def standing(run: dict) -> tuple[dict, dict]:
    """A run's jobs and job starts as both readers judge them, busy() through judging() and
    gate()'s source read: the latest listing, with each requeued() need whose previous attempt
    concluded in STANDS (R4) read from that attempt, its start included, until it finishes.
    A need absent from `prior`, or unfinished there, keeps its latest (unfinished) row."""
    jobs, starts = dict(run.get("jobs") or {}), dict(run.get("starts") or {})
    prior = run.get("prior") or {}
    for k in requeued(run):
        p = prior.get(k)
        if p and p[0] == "completed" and p[1] in STANDS:                             # R4
            jobs[k], starts[k] = (p[0], p[1]), (p[2] if len(p) > 2 else None)
    return jobs, starts


def judging(run: dict) -> bool:
    """A run that can add no source is not waited on (rev2 N2, rev3 R3-2): its
    `gate` is listed, no listed prelude or unit job is unfinished, and every name
    its own title's workset owes is listed and completed (`tests /
    closure-scope` aside when it names no PR), or its caller job is listed completed
    under the unit's bare name: a unit the run never expanded, as a deferring edit
    run's skipped `pr-contract` (C3), adds no source. Read as owed, it made every
    such run busy to every other gate and prelude at its head (#3263, run
    42338396358 beside code run 42338396871).
    The jobs are standing(run)'s (GATE-BUSY-REQUEUED-NEEDS): a need the run's own gate
    re-run re-queued is read where it concluded before, as gate()'s source read reads it."""
    jobs = standing(run)[0]
    if "gate" not in jobs or not all(st[0] == "completed" for k, st in jobs.items()
                                     if k == "prelude" or k.split(" / ")[0] in UNITS):
        return False
    t = parse_title(run.get("title") or "")
    if t is None:
        return False                        # unreadable: never treated as finished (gate() also refuses it)
    for u in workset(t[0], t[1]) & set(UNITS):
        if jobs.get(u, ("",))[0] == "completed":
            continue                        # the caller, never expanded: this run runs no such unit
        for k in owed_needs(run):
            if k.split(" / ")[0] != u:
                continue
            st = jobs.get(k)
            if st is None or st[0] != "completed":
                return False
    return True


def waits_on(run_id: int, run: dict) -> bool:
    """Whether a non-code run waits on `run` at its head: an earlier run, or a code run of any id."""
    t = parse_title(run.get("title") or "")
    return run["id"] != run_id and (run["id"] < run_id or t is None or t[0] == "code")


def busy_sources(ctx: dict, get) -> list[int]:
    """The runs at this head that this one waits on (`waits_on`) and that can still add a
    source (not `judging`), read ONCE: [] when none can. A failed read raises ghapi.ApiError."""
    st, _, doc = get(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs",
                     {"head_sha": ctx["head"], "per_page": 100})
    if st != 200 or not isinstance(doc, dict):
        raise ghapi.ApiError(f"runs at {ctx['head'][:12]}", st)
    busy = []
    for r in doc.get("workflow_runs", []):
        run = {"id": r["id"], "title": r.get("display_title") or "", "attempt": r.get("run_attempt"),
               "run_started_at": r.get("run_started_at"), "starts": {}}
        if r["status"] in UNFINISHED and waits_on(ctx["run_id"], run):
            run["jobs"] = run_jobs(get, ctx["repo"], r["id"], run["starts"])
            run["prior"] = prior_jobs(get, ctx["repo"], run)
            if not judging(run):
                busy.append(r["id"])
    return sorted(busy)


def _product(closures_json: Path):
    """The predicate `f is product` (C7(a)'s list above), or None when the
    script table is unreadable."""
    try:
        scripts = set(json.loads(closures_json.read_text())["closures"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return lambda f: f.startswith(PRODUCT_PREFIXES) or f in PRODUCT_FILES or f in scripts


def machinery(changed: "list[str] | None", closures_json: Path = CLOSURES_JSON, rowblind: bool = False) -> bool:
    """Whether the machinery lanes run: False only for a non-empty changed list
    whose every file is product (C7(a)) or, for the lanes that read no row
    (`rowblind`), a path under DELIVERY_DIR; an unreadable script table runs them."""
    files = [f for f in (changed or []) if f.strip()]
    is_product = _product(closures_json)
    if not files or is_product is None:
        return True
    return not all(is_product(f) or (rowblind and f.startswith(DELIVERY_DIR)) for f in files)


#: (workflow, job) -> the `stand_down` lane name its steps gate on; `light_gates` pins it.
LIGHT_GATE = {("tests.yml", "browser"): "browser", ("tests.yml", "typing"): "typing",
              ("tests.yml", "closures"): "closures", ("tests.yml", "closures-shard"): "closures", ("governance.yml", "env-matrix"): "env-matrix",
              ("hassfest.yml", "hassfest"): "hassfest", ("validate.yml", "validate-hacs"): "validate",
              ("tests.yml", "coverage"): "coverage", ("tests.yml", "coverage-ratchet"): "coverage"}


def _job_text(workflows: Path, wf: str, job: str) -> str:
    m = re.search(rf"\n  {re.escape(job)}:\n(.*?)(?=\n  [A-Za-z][\w-]*:\n|\Z)", (workflows / wf).read_text(), re.S)
    return m.group(1) if m else ""


def light_gates(workflows: Path = HERE.parents[1] / ".github" / "workflows") -> dict:
    """(workflow, job) -> the lane names its job-level `env:` or `if:` reads from `inputs.stand_down`,
    and for a LIGHT_LANES job whether every step past its first reads that variable."""
    pat = r"\n      (\w+): \$\{\{[^\n]*contains\(format\(' \{0\} ', inputs\.stand_down\), ' ([\w-]+) '\)"
    got = {}
    for k, lane in LIGHT_GATE.items():
        text = _job_text(workflows, *k)
        env = re.search(r"\n    env:\n((?:      [^\n]*\n)+)", "\n" + text)
        reads = re.findall(pat, "\n" + env.group(1)) if env else []
        names = {n for _, n in reads}
        # A job that stands down whole (closures-shard) negates the same call in its own `if:`.
        cond = re.search(r"\n    if: ([^\n]*\n(?:      [^\n]*\n)*)", "\n" + text)
        names |= set(re.findall(r"&& !contains\(format\(' \{0\} ', inputs\.stand_down\), ' ([\w-]+) '\)",
                                cond.group(1))) if cond else set()
        if lane in STEP_GATED:
            steps = re.split(r"\n      - ", text.split("\n    steps:\n", 1)[-1])[2:]
            var = reads[0][0] if reads else "-"
            names |= {"every step reads it"} if steps and all(f"env.{var} != 'true'" in s for s in steps) else set()
        got[k] = names
    return got


def lane_gates(workflows: Path = HERE.parents[1] / ".github" / "workflows") -> dict:
    """(workflow, job) -> the set of machinery inputs the job's text names
    (`inputs.machinery`, `inputs.machinery_rowblind`), for each LANE_GATE job."""
    return {k: set(re.findall(r"inputs\.(machinery\w*)", _job_text(workflows, *k))) for k in LANE_GATE}


def defer_to(ctx: dict, pr: str, get) -> "int | None":
    """The unfinished code run at this head for `pr` whose `pr-contract` has not
    started, or None. Its pr-contract will read the body after this edit, and its
    gate is listed only after that, so it is the later verdict at this head."""
    st, _, doc = get(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs",
                     {"head_sha": ctx["head"], "per_page": 100})
    if st != 200 or not isinstance(doc, dict):
        raise ghapi.ApiError(f"runs at {ctx['head'][:12]}", st, "")
    for r in sorted(doc.get("workflow_runs", []), key=lambda r: r["id"]):
        t = parse_title(r.get("display_title") or "")
        if r["id"] == ctx["run_id"] or r["status"] not in UNFINISHED or t is None or t[:2] != ("code", pr):
            continue
        contract = run_jobs(get, ctx["repo"], r["id"]).get("pr-contract / pr-contract")
        if contract is None or contract[0] not in STARTED:
            return r["id"]
    return None


def _codeql_scope():
    sys.path.insert(0, str(HERE.parent / "pr"))
    import codeql_scope
    return codeql_scope


def proof_scope(ctx: dict, get, entries=None, changed=None) -> tuple[list[str], dict | None]:
    """(the proof's changed files, {entry head: legs proven}) for a train
    proof (codeql_scope's rule); ([], None) when its chain does not verify or
    a read fails, and every leg analyzes. `entries`/`changed` default to
    codeql_scope.proof_entries/changed_files over this checkout."""
    cq = _codeql_scope()
    chain = (entries or cq.proof_entries)(ctx["sha"])
    if not chain:
        return [], None
    base, heads = chain
    try:
        files = (changed or cq.changed_files)(base, ctx["sha"])
        proven = {}
        for head in heads:
            legs: frozenset = frozenset()
            for r in ghapi.paginate(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs",
                                    {"head_sha": head, "event": "pull_request"}, get=get):
                if r.get("event") == "pull_request" and r.get("head_sha") == head:
                    legs |= cq.proven_legs(run_jobs(get, ctx["repo"], r["id"]))
            proven[head] = legs
    except (ghapi.ApiError, cq.subprocess.CalledProcessError):
        return [], None
    return files, proven


SELFTEST_PREFIXES = ("tools/", "tests/")


def selftests_touched(changed: "list[str] | None") -> bool:
    """Whether a PR diff touches paths that run instrument-self-tests (tools/ or tests/).
    An empty or unread changed list fails closed (True)."""
    files = [f for f in (changed or []) if f.strip()]
    return not files or any(f.startswith(SELFTEST_PREFIXES) for f in files)


def selftest_scope(ctx: dict) -> str:
    """instrument-self-tests' steps for a pull request (selftest_scope.py's rule):
    'all', 'none' or their ids, from the PR's base...head diff and the table."""
    import selftest_scope as st
    if not ctx.get("base_sha") or not ctx.get("head"):
        return "all"
    return st.selection(ctx["base_sha"], ctx["head"])


def selftest_halves(value: str) -> tuple[str, str]:
    """(instrument-self-tests' steps, instrument-self-tests-2's) for a pull
    request's selection: selftest_scope.py's `halves`, by main's recorded seconds."""
    import selftest_scope as st
    return st.split(value)


def dispatch_diff(ctx: dict, cwd: Path = HERE.parents[1]) -> "tuple[str, list[str]] | None":
    """(origin/<base>'s sha, the three-dot file list) for a dispatch naming a PR, from the
    checkout at `cwd`; None when git cannot say."""
    r = subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/remotes/origin/{ctx['input_base']}^{{commit}}"],
                       cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return r.stdout.strip(), _codeql_scope().changed_files(r.stdout.strip(), ctx["head"], cwd=str(cwd))
    except subprocess.CalledProcessError:
        return None


def light(changed: "list[str] | None") -> bool:
    """#3885: whether a run's changed list is graded light -- readable, non-empty, and
    holding no production file and nothing under NEVER_LIGHT. A git-quoted entry (a
    path git C-quoted, which no prefix can read) is never light (rev-3888)."""
    files = [f for f in (changed or []) if f.strip()]
    return bool(files) and not any(f.startswith(PRODUCTION_PREFIXES + NEVER_LIGHT + ('"',))
                                   or f in PRODUCTION_FILES for f in files)


def node_reads(entry: str, root: Path = HERE.parents[1]) -> "tuple[set[str], tuple[str, ...]] | None":
    """(files, prefixes) a node script reads: itself and every relative import,
    transitively, as files; each `path.join(repo, ...)` whose leading arguments are
    literals as that path (a file, or a directory: a prefix too), cut at a template's
    first `${` (a prefix only). None when a script in the chain is unreadable."""
    files: set[str] = set()
    prefixes: list[str] = []
    todo = [entry]
    while todo:
        rel = todo.pop()
        if rel in files:
            continue
        try:
            src = (root / rel).read_text()
        except (OSError, UnicodeDecodeError):
            return None
        files.add(rel)
        for imp in _NODE_IMPORT.findall(src):
            todo.append(os.path.normpath(os.path.join(os.path.dirname(rel), imp)))
        for args in _NODE_JOIN.findall(src):
            parts, cut = [], False
            for a, b, t in _NODE_LITERAL.findall(args):
                part = a or b or t
                if t and "${" in t:
                    parts.append(t.split("${")[0])
                    cut = True
                    break
                parts.append(part)
            joined = "/".join(p.strip("/") for p in parts if p.strip("/"))
            if cut:
                prefixes.append(joined + ("/" if parts[-1].endswith("/") else ""))
            elif joined:
                files.add(joined)
                prefixes.append(joined + "/")
    return files, tuple(sorted(set(prefixes)))


def stand_down(changed: "list[str] | None", push: bool, closures_json: Path = CLOSURES_JSON,
               root: Path = HERE.parents[1]) -> list[str]:
    """The lanes a run stands down: none unless `light(changed)`; then every LIGHT_LANES
    lane the change does not reach (and LIGHT_PUSH_LANES on a push). An unreadable
    script table, or node driver, stands nothing down."""
    if not light(changed):
        return []
    try:
        closures = json.loads(closures_json.read_text())["closures"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    lanes = []
    for lane, (driver, extra) in LIGHT_LANES.items():
        reads = set(closures.get(driver) or ()) if driver else set()
        if driver and not reads:
            return []                        # the driver's closure is unrecorded: nothing is proven
        node = node_reads(NODE_DRIVERS[lane], root) if lane in NODE_DRIVERS else (set(), ())
        if node is None:
            return []                        # the node driver is unreadable: nothing is proven
        if not any(f in reads or f in node[0] or f.startswith(extra + node[1]) or Path(f).name in extra
                   for f in changed):
            lanes.append(lane)
    return sorted(lanes + (list(LIGHT_PUSH_LANES) if push else []))


def _quote_probe() -> tuple[list[str], list[str]]:
    """(the changed list, git's default listing) over a throwaway repo
    (tests/throwaway_git.py) whose one commit adds `custom_components/\u00fc.py`."""
    import tempfile
    sys.path.insert(0, str(HERE.parents[1] / "tests"))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory() as td:
        env = throwaway_git_init(td, "-q")

        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=td, env=env, capture_output=True, text=True, check=True).stdout
        Path(td, "a.md").write_text("a\n")
        git("add", "-A")
        git("commit", "-qm", "base")
        base = git("rev-parse", "HEAD").strip()
        Path(td, "custom_components").mkdir()
        Path(td, "custom_components", "\u00fc.py").write_text("x = 1\n")
        git("add", "-A")
        git("commit", "-qm", "non-ASCII production path")
        # quote-null-control: git's default listing on purpose, the form rev-3888 found.
        porcelain = [l for l in git("diff", "--name-only", f"{base}...HEAD").splitlines() if l]
        return _codeql_scope().changed_files(base, "HEAD", cwd=td, env=env), porcelain


def _is_ancestor(base: str, head: str, cwd: Path) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=cwd,
                          capture_output=True).returncode == 0


def push_range(ctx: dict, get, diff=None, ancestor=None,
               cwd: Path = HERE.parents[1]) -> "tuple[str, list[str]] | None":
    """(base, the files changed base..head) for a push to main, or None (graded in full).
    The base is the head of the newest EARLIER push run on main that completed, was not
    cancelled and whose prelude succeeded, so its units ran: main-cancel.yml cancels a
    superseded run, so HEAD^1 would leave the cancelled run's commits graded by no
    run, and a production commit among them must never fall into a light range. A run
    whose prelude failed graded nothing, and its range stays in ours. None when the
    listing is unreadable, no such run is on its first page, or its head is not an
    ancestor of this one."""
    st, _, doc = get(f"repos/{ctx['repo']}/actions/workflows/ci.yml/runs",
                     {"branch": "main", "event": "push", "per_page": 100})
    if st != 200 or not isinstance(doc, dict):
        return None
    for r in sorted(doc.get("workflow_runs") or [], key=lambda r: -r["id"]):
        if (r["id"] >= ctx["run_id"] or r.get("event") != "push" or r.get("head_branch") != "main"
                or r.get("status") != "completed" or r.get("conclusion") == "cancelled"):
            continue
        try:
            if run_jobs(get, ctx["repo"], r["id"]).get("prelude") != ("completed", "success"):
                continue
        except ghapi.ApiError:
            return None
        base = r.get("head_sha") or ""
        if not base or not (ancestor or _is_ancestor)(base, ctx["head"], cwd):
            return None
        try:
            return base, (diff or _codeql_scope().changed_files)(base, ctx["head"])
        except subprocess.CalledProcessError:
            return None
    return None


def outputs(ctx: dict, changed: list[str] | None, get, proof=proof_scope,
            selftests=selftest_scope, halves=selftest_halves, dispatch_diff=dispatch_diff, push_range=push_range,
            fast=None) -> tuple[dict, str]:
    """(the outputs, '' or why the prelude fails). `fast` is shards.outputs (main passes it):
    the fast lane's shards, sized by the list the scope reads, its timings read at the base.
    `defer` names the runs a SOURCE_READERS run defers to (`busy_sources`), else ''."""
    kind, pr, base = derive(ctx)
    ev = ctx["event_name"]
    out = {"kind": kind, "pr": pr, "base": base, "head": ctx["head"],
           "scope": "full" if ev == "push" else "auto",
           "workset": " ".join(sorted(workset(kind, pr, ctx.get("labels", ()))))}
    codeql_scope = _codeql_scope()
    ref, proven = ("" if ctx.get("input_pr") else ctx.get("ref", "")), None
    why = verify_dispatch(ctx, get) if ev == "workflow_dispatch" else ""
    # `scoped` is the event the diff-scoped outputs read. CI-2 (owner, 2026-11-21): a VERIFIED
    # dispatch naming a PR -- the umbrella a bot head's token push dispatches -- is that PR's code
    # run, scoped by the same three-dot list; a batch/ proof keeps its own rule below, and a diff
    # git cannot read leaves the dispatch unscoped (every leg analyzes, every lane runs).
    scoped = ev
    if ev == "workflow_dispatch" and ctx.get("input_pr") and not why \
            and not ctx.get("ref", "").startswith(codeql_scope.PROOF_REF):
        got = dispatch_diff(ctx)
        if got and got[1]:
            scoped, changed, ctx = "pull_request", got[1], {**ctx, "base_sha": got[0]}
    # #3885: a push is graded over its RANGE (push_range). A light range is graded as a pull
    # request over it would be -- scoped, its legs, machinery and self-tests from that list --
    # and every other push in full, as before: `range_base` alone feeds the coverage restore.
    out["range_base"], out["light"] = "", "false"
    if ev == "push":
        rng = push_range(ctx, get)
        if rng:
            out["range_base"] = rng[0]
            if light(rng[1]):
                scoped, changed, ctx, out["scope"] = "pull_request", rng[1], {**ctx, "base_sha": rng[0]}, "auto"
    if scoped == "pull_request" and light(changed):
        out["light"] = "true"
    out["stand_down"] = " ".join(stand_down(changed, ev == "push") if out["light"] == "true" else [])
    if ev == "workflow_dispatch" and ref.startswith(codeql_scope.PROOF_REF):
        changed, proven = proof(ctx, get)
    out["machinery"] = "true" if scoped != "pull_request" or machinery(changed) else "false"
    # R10-CI-SELFTEST-SCOPE + owner 2026-12-22: on a pull request (and a light push,
    # graded as one) run instrument-self-tests only when tools/ or tests/ changed
    # (empty/unread fails closed); every other event runs every step and re-measures them.
    out["selftests"] = (
        "all" if scoped != "pull_request"
        else selftests(ctx) if selftests_touched(changed)
        else "none"
    )
    # A push keeps one job: its drift check folds every step's trace.
    out["selftests_2"] = "none"
    if scoped == "pull_request" and ev != "push":
        out["selftests"], out["selftests_2"] = halves(out["selftests"])
    out["machinery_rowblind"] = "true" if scoped != "pull_request" or machinery(changed, rowblind=True) else "false"
    # Both keys always: ci.yml declares them as prelude outputs; empty is one unsharded job.
    out.update({"fast_shards": "", "fast_plan": "", "defer": ""})
    if fast is not None:
        out.update(fast(changed if scoped == "pull_request" else None,
                        ctx.get("base_sha") or ctx.get("before") or ctx["head"]))
    out["legs"] = json.dumps({leg: "skip" if out["light"] == "true" and leg in LIGHT_SKIP_LEGS
                              else codeql_scope.decide(leg, scoped, changed or [], ref, proven)[0]
                              for leg in codeql_scope.LEGS}, separators=(",", ":"))
    if not why and kind == "edit":
        try:
            if defer_to(ctx, pr, get) is not None:
                out["workset"] = " ".join(sorted(EDIT_UNDER_CODE))
                return out, ""
        except ghapi.ApiError as e:
            return out, str(e)
    if not why and kind != "code" and set(out["workset"].split()) & SOURCE_READERS:
        try:
            out["defer"] = " ".join(str(i) for i in busy_sources(ctx, get))
        except ghapi.ApiError as e:
            why = str(e)
    return out, why


TIMING = "PRELUDE-TIMING"


def timing(meter: ghapi.Meter, wall_s: float, outcome: str, defer: str, attempt: int) -> str:
    """#3885 L3: the one machine-readable line of where this prelude's wall time went --
    `api_s` in GitHub GETs, `sleep_s` in their 5xx/transport backoffs (each nap and the path
    that caused it), the rest local work -- and the runs it DEFERRED to: a deferral holds no
    runner, so its wait is the gap to the attempt the sweep starts, `attempt` + 1."""
    r = lambda x: round(x, 3)  # noqa: E731
    return TIMING + " " + json.dumps({
        "outcome": outcome, "attempt": attempt, "wall_s": r(wall_s), "api_s": r(meter.api_s),
        "api_calls": meter.calls, "sleep_s": r(meter.sleep_s), "naps": [list(n) for n in meter.naps],
        "local_s": r(max(0.0, wall_s - meter.api_s - meter.sleep_s)),
        "defer": [int(i) for i in defer.split()]}, separators=(",", ":"))


def report(line: str, env) -> None:
    """The timing line to the job log (stderr: stdout is GITHUB_OUTPUT) and the step summary.
    A summary that cannot be written is named, never a failure: it decides nothing."""
    print(line, file=sys.stderr)
    path = env.get("GITHUB_STEP_SUMMARY")
    if path:
        try:
            with open(path, "a") as fh:
                fh.write(f"### prelude timing\n\n`{line}`\n")
        except OSError as e:
            print(f"NOTE step summary unwritten: {e}", file=sys.stderr)


def main(argv: list[str], get=None, env=os.environ, clock=None) -> int:
    """`get` is ghapi's client unless injected; either way it is metered (`timing`)."""
    if argv == ["--self-test"]:
        return self_test()
    changed = None
    if argv[:1] == ["--changed-from"] and len(argv) == 2:
        changed = Path(argv[1]).read_text().split()
    elif argv:
        print("usage: prelude.py [--changed-from FILE] | --self-test", file=sys.stderr)
        return 2
    meter = ghapi.Meter(get, **({"clock": clock} if clock else {}))
    t0, outcome, out = meter.clock(), "fail", {}
    try:
        ev = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text())
        try:
            out, why = outputs(context(env["GITHUB_EVENT_NAME"], ev, env), changed, meter, fast=shards.outputs)
        except ghapi.RateLimited as e:
            outcome = "rate-limited"
            print(f"RATE-LIMITED reset_epoch={e.reset_epoch} {e.path}", file=sys.stderr)
            return 3
        for k, v in out.items():
            print(f"{k}={v}")
        if why:
            print(f"FAIL {why}", file=sys.stderr)
            return 1
        outcome = "defer" if out.get("defer") else "ok"
        return 0
    finally:
        report(timing(meter, meter.clock() - t0, outcome, out.get("defer", ""),
                      int(env.get("GITHUB_RUN_ATTEMPT") or 1)), env)


def self_test() -> int:
    n, fails = 0, 0

    def check(name, got, want):
        nonlocal n, fails
        n += 1
        if got != want:
            fails += 1
            print(f"FAIL {name}: got {got!r}, want {want!r}")

    env = {"GITHUB_SHA": "H", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "50"}
    pr = {"number": 7, "base": {"ref": "main"}, "head": {"sha": "H"}, "labels": []}

    def ctx(ev_name, **ev):
        return context(ev_name, ev, env)
    check("synchronize", derive(ctx("pull_request", action="synchronize", pull_request=pr)), ("code", "7", "main"))
    check("body edit", derive(ctx("pull_request", action="edited", pull_request=pr)), ("edit", "7", "main"))
    check("retarget is code", derive(ctx("pull_request", action="edited", changes={"base": {"ref": {}}},
                                         pull_request=pr))[0], "code")
    check("review", derive(ctx("pull_request_review", action="submitted", pull_request=pr))[0], "review")
    check("labeled kernel-points", derive(ctx("pull_request", action="labeled", label={"name": KP},
                                              pull_request=pr))[0], KP)
    check("labeled other", derive(ctx("pull_request", action="labeled", label={"name": "x"}, pull_request=pr))[0], "label")
    check("kernel-points workset", workset(KP, "7"), {KP})
    check("other label owns nothing", workset("label", "7"), set())
    check("synchronize with the label adds kernel-points", KP in workset("code", "7", [KP]), True)
    check("code without the label", KP in workset("code", "7", []), False)
    check("push names no PR", derive(ctx("push")), ("code", "", ""))
    check("merge queue PR from its ref", derive(ctx("merge_group", merge_group={
        "head_ref": "refs/heads/gh-readonly-queue/main/pr-12-" + "a" * 40, "base_ref": "refs/heads/main"})), ("code", "12", "main"))
    check("dispatch inputs", derive(ctx("workflow_dispatch", inputs={"pr": "7", "base": "main"})), ("code", "7", "main"))
    t = title("edit", "7", "main", "abc")
    check("title round-trip", (parse_title(t), title_sha(t)), (("edit", "7", "main"), "abc"))
    check("unparseable title", parse_title("Tests"), None)
    check("label kind parses", parse_title(title("kernel-points", "7", "main"))[0], KP)
    live = {"state": "open", "head": {"sha": "H", "repo": {"full_name": "o/r"}}, "base": {"ref": "main"}}
    g = lambda lp: (lambda path, params=None: (200, {}, lp))  # noqa: E731
    dctx = ctx("workflow_dispatch", inputs={"pr": "7", "base": "main"})
    check("dispatch verified", verify_dispatch(dctx, g(live)), "")
    check("dispatch at another head refused", bool(verify_dispatch(dctx, g({**live, "head": {**live["head"], "sha": "X"}}))), True)
    check("dispatch naming the wrong base refused", bool(verify_dispatch(dctx, g({**live, "base": {"ref": "rel"}}))), True)
    check("dispatch of a fork PR refused", bool(verify_dispatch(dctx, g({**live, "head": {"sha": "H", "repo": {"full_name": "f/r"}}}))), True)
    check("dispatch pr without base refused", bool(verify_dispatch(ctx("workflow_dispatch", inputs={"pr": "7"}), g(live))), True)
    rctx = ctx("pull_request_review", pull_request=pr)          # run 50, a verdict run

    def run(i, kind, status, jobs=None):
        return {"id": i, "display_title": title(kind, "7", "main", "M"), "status": status, "jobs": jobs or []}

    def done(kind, gate=True):
        names = [f"{u} / {n}" for u in sorted(workset(kind, "7") & set(UNITS)) for n in UNITS[u]]
        return [{"name": x, "status": "completed", "conclusion": "success"} for x in ["prelude"] + names
                + (["gate"] if gate else [])]

    def timeline(*frames):
        """A get over a sequence of listings, one frame per poll (the count of naps so far)."""
        naps = []

        def get(path, params=None):
            frame = frames[min(len(naps), len(frames) - 1)]
            if path.endswith("ci.yml/runs"):
                return 200, {}, {"workflow_runs": [{k: v for k, v in r.items() if k != "jobs"} for r in frame]}
            rid = int(path.split("/runs/")[1].split("/")[0])
            return 200, {}, {"jobs": next(r["jobs"] for r in frame if r["id"] == rid)}
        return get, naps
    reads = []

    def once(*frame):
        """A get over ONE listing, counting the runs listings it serves: the defer reads once."""
        get = timeline(list(frame))[0]

        def counted(path, params=None):
            reads.append(path) if path.endswith("ci.yml/runs") else None
            return get(path, params)
        return counted
    check("W1: names an earlier busy run, not a later non-code one",
          busy_sources(rctx, once(run(40, "code", "in_progress", done("code", gate=False)), run(60, "edit", "queued"))),
          [40])
    check("W1: the defer is one runs listing, never a poll", len(reads), 1)
    check("W1 null: that run finished, beside a held later code run: defers to nothing",
          busy_sources(rctx, once(run(40, "code", "completed"), run(45, "code", "action_required"),
                                  run(60, "edit", "queued"))), [])
    check("M1: names a LATER code run (a same-second pair numbered out of order) until it is judging",
          busy_sources(rctx, once(run(60, "code", "in_progress", done("code", gate=False)))), [60])
    check("M1 null: that later code run, judging, is no source",
          busy_sources(rctx, once(run(60, "code", "in_progress", done("code")))), [])
    check("a run whose gate is listed and units ended adds no source: not deferred to (its gate may wait on us)",
          busy_sources(rctx, once(run(40, "edit", "in_progress", done("edit")))), [])
    check("poll floor is 60 s (gate.py's)", POLL_S >= 60, True)

    def down(path, params=None):
        return 502, {}, {}
    try:
        got = busy_sources(rctx, down)
    except ghapi.ApiError as e:
        got = str(e)
    check("W1: an unreadable runs listing fails closed (raises), never reads as idle", got, "runs at H: HTTP 502")
    # GATE-BUSY-REQUEUED-NEEDS through the defer: a re-run's re-queued need, finished in attempt 1, is no source.
    rqfx = json.loads((HERE / "fixtures" / "gate_requeued_needs_runs.json").read_text())

    def rq_get(path, params=None):
        if path.endswith("ci.yml/runs"):
            return 200, {}, {"workflow_runs": [{**rqfx["run"], "id": 40, "status": "in_progress"}]}
        att = "1" if "/attempts/1/" in path else "2"
        return 200, {}, {"jobs": rqfx["attempts"][att]}
    check("requeued needs: busy_sources does not name a lower run whose only unfinished job is a need finished "
          "in attempt 1", busy_sources(rctx, rq_get), [])

    def rq_failed_get(path, params=None):          # re-run failed jobs: `tests / mutation` failed in attempt 1
        if path.endswith("ci.yml/runs"):
            return 200, {}, {"workflow_runs": [{**rqfx["run"], "id": 40, "status": "in_progress"}]}
        if "/attempts/1/" in path:
            return 200, {}, {"jobs": [dict(j, conclusion="failure") if j["name"] == "tests / mutation" else j
                                      for j in rqfx["attempts"]["1"]]}
        return 200, {}, {"jobs": [dict(j, status="queued", conclusion=None, started_at=None)
                                  if j["name"] == "tests / mutation" else j for j in rqfx["attempts"]["2"]]}
    check("requeued needs null: busy_sources still names a lower run re-running a unit that failed in attempt 1",
          busy_sources(rctx, rq_failed_get), [40])
    # C3 (option A): an edit run beside a code run that has not started its
    # pr-contract exits at once with the body units less pr-contract; beside one
    # whose pr-contract has started, or a finished one, it waits as before.
    ectx = ctx("pull_request", action="edited", pull_request=pr)       # run 50
    in_units = [{"name": "prelude", "status": "completed", "conclusion": "success"},
                {"name": "tests / fast (3.14)", "status": "in_progress", "conclusion": None}]
    contract = lambda st: in_units + [{"name": "pr-contract / pr-contract", "status": st, "conclusion": None}]  # noqa: E731

    def edit_out(*frames):
        """outputs() of the edit run over the first frame (no defer reads twice), and the deferral."""
        get, naps = timeline(*frames)

        def run_it():
            o, why = outputs(ectx, None, lambda path, params=None: (200, {}, live) if "/pulls/" in path
                             else get(path, params))
            return {**o, "workset": o["workset"]}, why or o["defer"]
        return run_it, naps
    f, naps = edit_out([run(40, "code", "in_progress", in_units)])
    check("C3: beside a code run in its units, the edit run exits at once without pr-contract",
          ((lambda o: (o[0]["workset"], o[1]))(f()), naps), (("arch-score budget-raise-gate", ""), []))
    f, naps = edit_out([run(40, "code", "queued", [])])
    check("C3: beside a queued code run (nothing listed), it exits at once", (f()[0]["workset"], naps),
          ("arch-score budget-raise-gate", []))
    f, naps = edit_out([run(40, "code", "in_progress", contract("queued"))])
    check("C3: a queued pr-contract has not read the body: exits at once", (f()[0]["workset"], naps),
          ("arch-score budget-raise-gate", []))
    f, naps = edit_out([run(40, "code", "in_progress", contract("in_progress"))],
                       [run(40, "code", "in_progress", done("code"))])
    check("C3: beside a started pr-contract (it may have read the old body) the edit run defers and owns pr-contract",
          ((lambda o: (o[0]["workset"], o[1]))(f()), naps), (("arch-score budget-raise-gate pr-contract", "40"), []))
    f, naps = edit_out([run(40, "code", "completed", done("code"))])
    check("C3: beside a finished code run, the full edit workset and no deferral", ((lambda o: (o[0]["workset"], o[1]))(f()),
          naps), (("arch-score budget-raise-gate pr-contract", ""), []))
    other = title("code", "8", "main", "M")
    f, naps = edit_out([{**run(40, "code", "in_progress", in_units), "display_title": other}],
                       [{**run(40, "code", "in_progress", done("code")), "display_title": other}])
    check("C3: a code run for another PR at this head is no C3 deferral; the defer names it (null control)",
          ((lambda o: (o[0]["workset"], o[1]))(f()), naps), (("arch-score budget-raise-gate pr-contract", "40"), []))
    f, naps = edit_out([run(40, "edit", "in_progress", in_units)], [run(40, "edit", "in_progress", done("edit"))])
    check("C3: an unfinished EDIT run is no C3 deferral; the defer names it", ((lambda o: (o[0]["workset"], o[1]))(f()),
          naps), (("arch-score budget-raise-gate pr-contract", "40"), []))
    def no_wait(c):
        """(why, defer) of outputs() for `c` beside a busy code run: no outputs() argument can sleep."""
        o, why = outputs(c, None, timeline([run(40, "code", "in_progress", done("code", gate=False))])[0])
        return why, o["defer"]
    check("#3885: a review run beside a busy code run holds no runner: no defer, no failure (its gate defers)",
          no_wait(rctx), ("", ""))
    lctx = ctx("pull_request", action="labeled", label={"name": "x"}, pull_request=pr)
    check("#3885: a label run beside a busy code run holds no runner", no_wait(lctx), ("", ""))
    check("#3885 null control, W1: an edit run (pr-contract) beside the same busy code run defers to it, at once",
          no_wait(ctx("pull_request", action="edited", pull_request=pr)), ("", "40"))
    check("#3885: only pr-contract reads other runs' sources", SOURCE_READERS <= set(BODY_UNITS), True)
    check("C3: a review run never defers (only an edit does)",
          outputs(rctx, None, timeline([run(40, "code", "in_progress", done("code"))])[0])[0]["workset"], "budget-raise-gate")
    # C7(a): the machinery lanes stand down only on an all-product pull request.
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        cj = Path(td) / "closures.json"
        cj.write_text(json.dumps({"closures": {"tests/fast_case.py": []}}))
        cc = "custom_components/heatpump_optimizer/coordinator.py"
        check("C7a: a product-only diff (package + a measured script) idles the machinery lanes",
              machinery([cc, "tests/fast_case.py"], cj), False)
        check("C7a: ... and so do its docs, golden fixtures and ledger pins",
              machinery([cc, "docs/how-it-works.md", "README.md", "tests/golden/x.json",
                         "tests/mutation_ledger/a.json"], cj), False)
        for f in ("tools/ci/gate.py", ".github/workflows/ci.yml", "dev/programme/HANDOVER.md", "tests/closure.py",
                  "tests/new_script.py", "tests/closures.json", "tests/structure_budgets.json", "CLAUDE.md",
                  ".claude/settings.json", "pyproject.toml"):
            check(f"C7a: ... and {f} beside it runs them", machinery([cc, f], cj), True)
        check("C7a: an empty list runs them (fail closed)", machinery([], cj), True)
        check("C7a: an unreadable script table runs them (fail closed)", machinery([cc], Path(td) / "none.json"), True)
        # The row-blind lanes ignore every delivery row (#3885 L4): the lane reads no
        # path under DELIVERY_DIR (lane_reads_delivery.recording.json), so no row's
        # change can move it, whichever pull request the row belongs to.
        own = "dev/programme/delivery/3300.md"
        other = "dev/programme/delivery/3299.md"
        check("C7a-row: a package file plus its own delivery row idles the row-blind lanes",
              machinery([cc, own], cj, rowblind=True), False)
        check("C7a-row: ... and ANOTHER pull request's row idles them too",
              machinery([cc, other], cj, rowblind=True), False)
        check("C7a-row: ... the row beside tools/ still runs them (null control)",
              machinery([cc, own, "tools/ci/gate.py"], cj, rowblind=True), True)
        check("C7a-row: a row runs the row-READING lanes (rowblind off)", machinery([cc, own], cj), True)
        check("L4: a record branch's list (rows only) idles the row-blind lanes",
              machinery([own, other], cj, rowblind=True), False)
        check("L4: ... and runs the row-reading lanes", machinery([own, other], cj), True)
        check("L4: ... a file beside the rows outside product runs them (null control)",
              machinery([own, other, "dev/programme/HANDOVER.md"], cj, rowblind=True), True)
        check("L4: ... and so does a path beside delivery/ that only shares its stem (null control)",
              machinery([own, "dev/programme/delivery.md"], cj, rowblind=True), True)
        check("C7a-row: an empty list still runs them", machinery([], cj, rowblind=True), True)
        check("C7a-row: an unread changed list still runs them", machinery(None, cj, rowblind=True), True)
        check("C7a-row: an unreadable script table still runs them",
              machinery([own], Path(td) / "none.json", rowblind=True), True)
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                     ["custom_components/heatpump_optimizer/coordinator.py", "dev/programme/delivery/7.md"], g(live))
    check("C7a-row: package + row 7 on pull request 7 idles the row-blind lanes",
          out["machinery_rowblind"], "false")
    check("C7a-row: ... and runs the lanes that read rows", out["machinery"], "true")
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                     ["custom_components/heatpump_optimizer/coordinator.py", "dev/programme/delivery/8.md"], g(live))
    check("C7a-row: ... and row 8 on pull request 7 idles them too", (out["machinery_rowblind"], out["machinery"]), ("false", "true"))
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                     ["dev/programme/delivery/8.md", "dev/programme/delivery/9.md"], g(live))
    check("L4: a record pull request (other PRs' rows only) is light, idles the row-blind lanes, runs the row readers",
          (out["light"], out["machinery_rowblind"], out["machinery"]), ("true", "false", "true"))
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                     ["dev/programme/delivery/8.md", "tools/ci/gate.py"], g(live))
    check("L4: ... the same list plus tools/ci/gate.py runs them (null control)",
          (out["light"], out["machinery_rowblind"]), ("true", "true"))
    out = outputs(ctx("push"), ["custom_components/heatpump_optimizer/coordinator.py", "dev/programme/delivery/7.md"],
                  g(live))[0]
    check("C7a-row: a push with the row still runs them", (out["machinery_rowblind"], out["machinery"]), ("true", "true"))
    out, why = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                       ["custom_components/heatpump_optimizer/coordinator.py"], g(live))
    check("C7a: the prelude's output on a product-only pull request", (out["machinery"], out["machinery_rowblind"]),
          ("false", "false"))
    check("C7a: a push always runs them (null control)", outputs(ctx("push"), None, g(live))[0]["machinery"], "true")
    # R11-CI-CASE-SELECT P2: the fast shards are sized by the list the scope reads -- a pull
    # request's diff, nothing on a full push -- and read their timings at the event's base.
    seen = []

    def fast(changed, ref):
        seen.append((changed, ref))
        return {"fast_shards": '["1/2","2/2"]', "fast_plan": "{}"}
    bpr = {**pr, "base": {"ref": "main", "sha": "BASE"}}
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=bpr), ["README.md"], g(live), fast=fast)
    check("P2: the prelude emits the planner's two outputs", (out.get("fast_shards"), out.get("fast_plan")),
          ('["1/2","2/2"]', "{}"))
    out, _ = outputs(ctx("push", before="B"), None, g(live), fast=fast)
    check("P2: a pull request's plan reads its diff at its base; a full push reads all at `before`",
          seen, [(["README.md"], "BASE"), (None, "B")])
    check("P2: with no planner both outputs are still printed, empty (one unsharded job)",
          {k: outputs(ctx("push"), None, g(live))[0].get(k) for k in ("fast_shards", "fast_plan")},
          {"fast_shards": "", "fast_plan": ""})
    out, why = outputs(ctx("push"), None, g(live))
    check("push: full scope, code units", (out["scope"], out["workset"], why), ("full", "codeql governance hassfest tests validate", ""))
    # R10-CI-SELFTEST-SCOPE + owner 2026-12-22: on PRs (and light pushes) only tools/ and tests/ run self-tests.
    seen = []
    for label, files, want_out, want_seen in (
            ("README.md", ["README.md"], "none", []),
            ("docs", ["docs/how-it-works.md"], "none", []),
            ("product", ["custom_components/heatpump_optimizer/const.py"], "none", []),
            ("record row", ["dev/programme/delivery/7.md"], "none", []),
            ("product + record row", ["custom_components/heatpump_optimizer/const.py", "dev/programme/delivery/7.md"], "none", []),
            ("prefix boundary", ["tools-other/x.py", "tests-other/x.py"], "none", []),
            ("tools/", ["tools/ci/gate.py"], "picked", ["H"]),
            ("tests/", ["tests/entities.py"], "picked", ["H"]),
            ("product + tools/", ["custom_components/heatpump_optimizer/const.py", "tools/ci/gate.py"], "picked", ["H"]),
            ("product + tests/", ["custom_components/heatpump_optimizer/const.py", "tests/entities.py"], "picked", ["H"]),
            ("empty list (fail closed)", [], "picked", ["H"]),
            ("unread list (fail closed)", None, "picked", ["H"]),
    ):
        seen.clear()
        out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr), files, g(live),
                         selftests=lambda c: seen.append(c["head"]) or "picked")
        check(f"selftests: {label}", (out["selftests"], list(seen)), (want_out, want_seen))
    def two(value):
        return "one", f"two of {value}"
    for event, was, want in (
            (ctx("pull_request", action="synchronize", pull_request=pr), ["tools/ci/gate.py"], ("one", "two of picked")),
            (ctx("push"), None, ("all", "none"))):
        o = outputs(event, was, g(live), selftests=lambda c: "picked", halves=two)[0]
        check(f"the self-tests' two halves: {event['event_name']}", (o["selftests"], o["selftests_2"]), want)
    o = outputs(ctx("push"), None, lambda p, q=None: (200, {}, live), halves=two, selftests=lambda c: "picked",
                push_range=lambda c, g: ("P", ["tools/ci/gate.py"]))[0]
    check("the self-tests' two halves: a light push keeps one job", (o["selftests"], o["selftests_2"]), ("picked", "none"))
    check("selftests: a push runs every step (null control)",
          outputs(ctx("push"), None, g(live), selftests=lambda c: "none")[0]["selftests"], "all")
    import selftest_scope as _st
    _real, _st.selection = _st.selection, lambda base, head: f"chosen {base} {head}"
    try:
        check("selftests: a pull request with no base sha runs every step (fail closed)",
              selftest_scope(context("pull_request", {"pull_request": pr}, {})), "all")
        check("selftests: with a base sha the PR's base...head goes to the scope rule",
              selftest_scope(context("pull_request", {"pull_request": {**pr, "base": {"ref": "main", "sha": "B"}}},
                                     {})), "chosen B H")
    finally:
        _st.selection = _real
    out, _ = outputs(ctx("pull_request", action="synchronize", pull_request=pr), ["README.md"], g(live))
    check("legs from codeql_scope", json.loads(out["legs"]), {"actions": "skip", "javascript-typescript": "skip", "python": "skip"})
    # CI-2: a verified dispatch naming a PR (a bot head) is scoped by its own three-dot diff, as a
    # pull_request run is; anything unreadable leaves it analyzing every leg and running every step.
    doc_only = lambda c: ("B", ["README.md"])  # noqa: E731
    asked = []
    d_out, d_why = outputs(dctx, None, g(live), selftests=lambda c: asked.append(c["base_sha"]) or "none",
                           dispatch_diff=doc_only)
    check("CI-2: a verified PR dispatch of a doc-only diff skips every leg, idles machinery, skips self-tests",
          (json.loads(d_out["legs"]), d_out["machinery"], d_out["machinery_rowblind"], d_out["selftests"],
           asked, d_why),
          ({leg: "skip" for leg in _codeql_scope().LEGS}, "false", "false", "none", [], ""))
    asked.clear()
    t_out, t_why = outputs(dctx, None, g(live), selftests=lambda c: asked.append(c["base_sha"]) or "picked",
                           dispatch_diff=lambda c: ("B", ["tools/ci/gate.py"]))
    check("CI-2: a verified PR dispatch touching tools/ calls selftest_scope",
          (t_out["selftests"], asked, t_why), ("picked", ["B"], ""))
    import tempfile
    sys.path.insert(0, str(HERE.parents[1] / "tests"))
    try:
        from throwaway_git import throwaway_git_environ, throwaway_git_init
    finally:
        sys.path.pop(0)
    with tempfile.TemporaryDirectory() as td, throwaway_git_environ():
        def git(*a):
            return subprocess.run(["git", *a], cwd=td, capture_output=True, text=True, check=True).stdout.strip()
        throwaway_git_init(td, "-q")
        Path(td, "a.py").write_text("x = 1\n")
        git("add", "a.py")
        git("commit", "-qm", "base")
        b = git("rev-parse", "HEAD")
        git("update-ref", "refs/remotes/origin/main", b)
        Path(td, "README.md").write_text("doc\n")
        git("add", "README.md")
        git("commit", "-qm", "doc")
        h = git("rev-parse", "HEAD")
        check("CI-2: dispatch_diff reads origin/<base> and the three-dot list from the checkout",
              (dispatch_diff({"input_base": "main", "head": h}, Path(td)),
               dispatch_diff({"input_base": "gone", "head": h}, Path(td))), ((b, ["README.md"]), None))
    for name, c, gg, diff in (
            ("an unreadable diff", dctx, g(live), lambda c: None),
            ("an empty diff", dctx, g(live), lambda c: ("B", [])),
            ("an unverified dispatch", dctx, g({**live, "head": {**live["head"], "sha": "X"}}), doc_only),
            ("a dispatch naming no PR", ctx("workflow_dispatch"), g(live), doc_only),
            ("a batch/ proof naming a PR", context("workflow_dispatch", {"inputs": {"pr": "7", "base": "main"}},
                                                   {**env, "GITHUB_REF": "refs/heads/batch/t-1"}), g(live), doc_only)):
        o = outputs(c, None, gg, selftests=lambda c: "none", dispatch_diff=diff)[0]
        check(f"CI-2: {name} analyzes every leg and runs every lane (null control)",
              (set(json.loads(o["legs"]).values()), o["machinery"], o["machinery_rowblind"], o["selftests"]),
              ({"analyze"}, "true", "true", "all"))

    # A train proof (r10-proof-codeql): the evidence is each entry head's own
    # pull_request runs; a dispatch at that head carries none.
    def proof_get(legs_at):
        runs, jobs = {}, {}
        for head, per_run in legs_at.items():
            for ev, legs in per_run:
                rid = len(jobs) + 1
                runs.setdefault(head, []).append({"id": rid, "event": ev, "head_sha": head})
                jobs[rid] = [{"name": f"codeql / Analyze ({leg})", "status": "completed", "conclusion": "success"}
                             for leg in legs]

        def get(path, params=None):
            if path.endswith("ci.yml/runs"):
                return 200, {}, {"workflow_runs": runs.get((params or {}).get("head_sha"), [])}
            return 200, {}, {"jobs": jobs[int(path.split("/runs/")[1].split("/")[0])]}
        return get
    all3 = ("actions", "javascript-typescript", "python")
    two = {"h1": [("pull_request", all3)], "h2": [("pull_request", ("actions",)), ("pull_request", ("python",))]}
    chain = lambda tip: ("B", ["h1", "h2"])  # noqa: E731
    code = ["custom_components/heatpump_optimizer/coordinator.py"]
    pctx = context("workflow_dispatch", {"inputs": {"recheck": "true"}}, {**env, "GITHUB_REF": "refs/heads/batch/t-1"})

    def legs(c, ev_get, files=code, entries=chain):
        out, why = outputs(c, None, ev_get, proof=lambda c2, g2: proof_scope(c2, g2, entries, lambda b, h: files))
        return json.loads(out["legs"]), why
    check("proof: legs every entry proved skip, the one an entry lacks analyzes",
          legs(pctx, proof_get(two)), ({"actions": "skip", "javascript-typescript": "analyze", "python": "skip"}, ""))
    check("proof: an entry with no pull_request run analyzes every leg (a dispatch run is no evidence)",
          legs(pctx, proof_get({**two, "h2": [("workflow_dispatch", all3)]}))[0],
          {leg: "analyze" for leg in all3})
    check("proof: a .github/ change analyzes every leg",
          legs(pctx, proof_get(two), files=code + [".github/workflows/codeql.yml"])[0], {leg: "analyze" for leg in all3})
    check("proof: an unverifiable chain analyzes every leg",
          legs(pctx, proof_get(two), entries=lambda tip: None)[0], {leg: "analyze" for leg in all3})

    def broken(path, params=None):
        return 502, {}, None
    check("proof: a failed evidence read analyzes every leg", legs(pctx, broken)[0], {leg: "analyze" for leg in all3})
    full = {"h1": [("pull_request", all3)], "h2": [("pull_request", all3)]}
    check("proof: full evidence skips every leg", legs(pctx, proof_get(full))[0], {leg: "skip" for leg in all3})
    for name, c in (("push to main", context("push", {}, {**env, "GITHUB_REF": "refs/heads/main"})),
                    ("a dispatch on main", context("workflow_dispatch", {}, {**env, "GITHUB_REF": "refs/heads/main"})),
                    ("a batch/ dispatch naming a pr", context("workflow_dispatch", {"inputs": {"pr": "7", "base": "main"}},
                                                             {**env, "GITHUB_REF": "refs/heads/batch/t-1"}))):
        check(f"{name} analyzes every leg on full evidence (null control)",
              legs(c, lambda path, params=None: (200, {}, live) if "/pulls/" in path else proof_get(full)(path, params))[0],
              {leg: "analyze" for leg in all3})

    def limited(path, params=None):
        raise ghapi.RateLimited(path, 99)
    import tempfile
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"inputs": {"pr": "7", "base": "main"}}).encode())
    os.close(fd)
    try:
        import contextlib
        import io
        with contextlib.redirect_stderr(io.StringIO()) as err:
            rc = main([], limited, {**env, "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_EVENT_PATH": path})
        check("rate limit fails closed", (rc, err.getvalue().split()[:1]), (3, ["RATE-LIMITED"]))
        # #3885 L3: every exit reports where its wall time went, to the log and the step summary.
        tick = [0.0]

        def slow(gt, dt):
            return lambda p, q=None: (tick.__setitem__(0, tick[0] + dt), gt(p, q))[1]

        def timed(fake_outputs, get, attempt="1"):
            global outputs
            saved, outputs = outputs, fake_outputs
            fd2, summ = tempfile.mkstemp(suffix=".md")
            os.close(fd2)
            try:
                with contextlib.redirect_stderr(io.StringIO()) as e2, contextlib.redirect_stdout(io.StringIO()):
                    rc = main([], get, {**env, "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_EVENT_PATH": path,
                                        "GITHUB_STEP_SUMMARY": summ, "GITHUB_RUN_ATTEMPT": attempt},
                              clock=lambda: tick[0])
                lines = [x for x in e2.getvalue().splitlines() if x.startswith(TIMING + " ")]
                return rc, [json.loads(x.split(" ", 1)[1]) for x in lines], Path(summ).read_text()
            finally:
                outputs = saved
                os.unlink(summ)

        def deferring(c, ch, get, **kw):
            tick[0] += 0.5                                 # local work: no get is running
            return {"defer": " ".join(str(i) for i in busy_sources(c, get)), "kind": "review"}, ""
        busy = slow(once(run(40, "code", "in_progress", done("code", gate=False)),
                         run(41, "code", "in_progress", done("code", gate=False))), 2.0)
        rc, got, summ = timed(deferring, busy, attempt="2")
        t = got[0] if got else {}
        check("L3: a deferring prelude prints ONE timing line", (rc, len(got)), (0, 1))
        check("L3: ... naming the runs it deferred to, its attempt and outcome",
              (t.get("defer"), t.get("attempt"), t.get("outcome")), ([40, 41], 2, "defer"))
        check("L3: ... its GET time is API time, apart from local work and sleep",
              (t.get("api_calls"), t.get("api_s"), t.get("local_s"), t.get("sleep_s"), t.get("wall_s")),
              (3, 6.0, 0.5, 0.0, 6.5))
        check("L3: ... and the same line is in the step summary", bool(got) and json.dumps(t, separators=(",", ":"))
              in summ, True)
        rc, got, _ = timed(lambda c, ch, get, **kw: ({"defer": "", "kind": "review"}, ""), busy)
        check("L3 null: a prelude deferring to nothing names no run", (rc, [g["defer"] for g in got],
                                                                       [g["outcome"] for g in got]), (0, [[]], ["ok"]))
        rc, got, _ = timed(lambda c, ch, get, **kw: get("x"), lambda p, q=None: limited(p, q))
        check("L3: a rate-limited prelude still reports, as rate-limited", (rc, [g["outcome"] for g in got]),
              (3, ["rate-limited"]))
    finally:
        os.unlink(path)
    # The wiring: each machinery lane gates on exactly the output its
    # recording earned, so a row-reading lane cannot drift to the row-blind one.
    check("C7a-row: each machinery lane's job names exactly its own machinery input",
          lane_gates(), {k: {v} for k, v in LANE_GATE.items()})
    with tempfile.TemporaryDirectory() as td:
        wd = Path(td)
        src = HERE.parents[1] / ".github" / "workflows"
        for wf in {w for w, _ in LIGHT_GATE}:
            (wd / wf).write_text((src / wf).read_text()
                                 .replace("&& !contains(format(' {0} ', inputs.stand_down), ' closures ')", ""))
        check("#3885: closures-shard's own `if:` reads the light stand-down, and losing it is seen (null control)",
              (light_gates()[("tests.yml", "closures-shard")], light_gates(wd)[("tests.yml", "closures-shard")]),
              ({"closures"}, set()))
    with tempfile.TemporaryDirectory() as td:
        wd = Path(td)
        for wf in {w for w, _ in LANE_GATE}:
            (wd / wf).write_text((HERE.parents[1] / ".github" / "workflows" / wf).read_text()
                                 .replace("inputs.machinery ", "inputs.machinery_rowblind "))
        check("C7a-row: ... and a row-reading lane moved to the row-blind input is seen (null control)",
              lane_gates(wd)[("tests.yml", "closures")] >= {"machinery_rowblind"}, True)
    # #3885: light grading. The production predicate, and NEVER_LIGHT beside it.
    rec = "dev/programme/delivery/3884.md"
    check("#3885: a records-only list is light", light([rec, "tools/ci/gate.py", "tests/entities.py"]), True)
    for f in ("custom_components/heatpump_optimizer/const.py", "hacs.json", "README.md", "LICENSE",
              ".github/workflows/tests.yml"):
        check(f"#3885: ... and {f} beside it is not light (null control)", light([rec, f]), False)
    check("#3885: an empty or unread list is not light (fail closed)", (light([]), light(None), light([" "])),
          (False, False, False))
    # rev-3888 (2): git C-quotes a path with a non-ASCII or special byte unless told not to.
    quoted = '"custom_components/heatpump_optimizer/\\303\\274.py"'
    check("#3885: a git-quoted path is not light (fail closed)", light([rec, quoted]), False)
    check("#3885: ... while an unquoted tools path beside it is (null control)", light([rec, "tools/ci/x.py"]), True)
    q_listed, q_porcelain = _quote_probe()
    check("#3885: the changed list names a non-ASCII production path unquoted, and it is not light",
          (q_listed, light(q_listed)), (["custom_components/\u00fc.py"], False))
    check("#3885: ... where git's default listing quotes it (null control: the probe reaches the quoting)",
          q_porcelain, ['"custom_components/\\303\\274.py"'])
    with tempfile.TemporaryDirectory() as td:
        cj = Path(td) / "closures.json"
        cj.write_text(json.dumps({"closures": {"tests/plan_view.py": ["tests/harness.py", "tests/plan_view.py"],
                                               "tests/typing_ruler.py": ["tests/typing_budgets.json"]}}))
        prod_lanes = ["browser", "coverage", "hassfest", "typing", "validate"]
        check("#3885: a light pull request stands the product lanes down",
              stand_down([rec], False, cj), prod_lanes)
        check("#3885: a light push also stands down the re-measurements its pull requests made",
              stand_down([rec], True, cj), sorted(prod_lanes + ["closures", "env-matrix"]))
        for f, lane in (("tests/harness.py", "browser"), ("tests/card_browser.mjs", "browser"),
                        ("tests/pwlane/package.json", "browser"), ("tests/typing_budgets.json", "typing"),
                        ("pyproject.toml", "typing"), ("tests/requirements-ci.txt", "typing"),
                        ("tests/other.py", "coverage"), ("tools/coverage/coverage_tree.sh", "coverage")):
            check(f"#3885: {f}, a file {lane} reads, keeps {lane} grading", lane in stand_down([rec, f], False, cj),
                  False)
        check("#3885: a file no lane reads keeps none (null control)", stand_down([rec, "tools/ci/gate.py"], False, cj),
              prod_lanes)
        # rev-3888 (1): the node driver's own reads, derived from its source, keep browser grading.
        for f in ("tests/card_rig.mjs", "tests/dom_stub.mjs", "docs/img/card/pages.json"):
            check(f"#3885: {f}, a file tests/card_browser.mjs reads, keeps browser grading",
                  "browser" in stand_down([rec, f], False, cj), False)
        check("#3885: ... while a docs file it does not read stands browser down (null control)",
              "browser" in stand_down([rec, "docs/img/other.png"], False, cj), True)
        nd = Path(td) / "tests"
        nd.mkdir()
        (nd / "drv.mjs").write_text('import { a } from "./lib.mjs";\nimport fs from "node:fs";\n'
                                    'const repo = 1;\nconst M = path.join(repo, "docs/img", NAME);\n'
                                    'const T = path.join(repo, `pkg/translations/${l}.json`);\n')
        (nd / "lib.mjs").write_text('import { b } from "../tests/leaf.mjs";\n')
        (nd / "leaf.mjs").write_text("export const b = 1;\n")
        check("#3885: node_reads follows relative imports transitively and reads literal repo joins",
              node_reads("tests/drv.mjs", Path(td)),
              ({"tests/drv.mjs", "tests/lib.mjs", "tests/leaf.mjs", "docs/img"},
               ("docs/img/", "pkg/translations/")))
        check("#3885: an unreadable node driver reads as unknown (fail closed)",
              node_reads("tests/none.mjs", Path(td)), None)
        check("#3885: ... and an unreadable node driver stands nothing down",
              stand_down([rec], True, cj, Path(td) / "nowhere"), [])
        check("#3885: a tests/ file keeps coverage and stands the rest down",
              stand_down([rec, "tests/other.py"], False, cj), ["browser", "hassfest", "typing", "validate"])
        check("#3885: a production file stands nothing down", stand_down([rec, "hacs.json"], True, cj), [])
        check("#3885: an unreadable script table stands nothing down", stand_down([rec], True, Path(td) / "x"), [])
        cj.write_text(json.dumps({"closures": {"tests/plan_view.py": ["tests/plan_view.py"]}}))
        check("#3885: a lane driver with no recorded closure stands nothing down", stand_down([rec], True, cj), [])
    # The push range. Run 50 is this one; GitHub lists the newest first.
    pctx0 = context("push", {}, {**env, "GITHUB_REF": "refs/heads/main"})

    def listing(*runs, prelude="success", jobs_status=200):
        def get(path, params=None):
            if path.endswith("ci.yml/runs"):
                return 200, {}, {"workflow_runs": [{"event": "push", "head_branch": "main", "status": "completed", **r}
                                                   for r in runs]}
            if jobs_status != 200:
                return jobs_status, {}, {"message": "boom"}
            rid = int(path.split("/runs/")[1].split("/")[0])
            pre = prelude.get(rid, "success") if isinstance(prelude, dict) else prelude
            return 200, {}, {"jobs": [{"name": "prelude", "status": "completed", "conclusion": pre}]}
        return get
    files_since = {"B": [rec, "custom_components/heatpump_optimizer/const.py"], "P": [rec], "Q": [rec]}
    rng = lambda get, anc=True: push_range(pctx0, get, lambda b, h: files_since[b], lambda b, h, c: anc)  # noqa: E731
    replaced = listing({"id": 49, "head_sha": "P", "conclusion": "cancelled"},
                       {"id": 48, "head_sha": "B", "conclusion": "failure"})
    check("#3885: a replaced (cancelled) pending run is no base: its production commit stays in the range",
          (rng(replaced), light(rng(replaced)[1])), (("B", files_since["B"]), False))
    check("#3885: ... null control: had it run, its head is the base and the range is light",
          rng(listing({"id": 49, "head_sha": "P", "conclusion": "failure"},
                      {"id": 48, "head_sha": "B", "conclusion": "failure"})), ("P", [rec]))
    check("#3885: a run whose prelude failed graded nothing and is no base",
          rng(listing({"id": 49, "head_sha": "P", "conclusion": "failure"}, {"id": 48, "head_sha": "B",
                       "conclusion": "success"}, prelude={49: "failure"}))[0], "B")
    check("#3885: a later run, this run and an unfinished one are no base",
          rng(listing({"id": 51, "head_sha": "Q", "conclusion": "success"},
                      {"id": 50, "head_sha": "Q", "conclusion": "success"},
                      {"id": 49, "head_sha": "Q", "conclusion": None, "status": "in_progress"},
                      {"id": 47, "head_sha": "B", "conclusion": "success"}))[0], "B")
    for name, got in (("an unreadable listing", rng(lambda p, q=None: (502, {}, None))),
                      ("no earlier run", rng(listing({"id": 51, "head_sha": "Q", "conclusion": "success"}))),
                      ("an unreadable jobs listing", rng(listing({"id": 48, "head_sha": "B", "conclusion": "success"},
                                                                 jobs_status=502))),
                      ("a base that is no ancestor", rng(listing({"id": 48, "head_sha": "P", "conclusion": "success"}),
                                                         anc=False))):
        check(f"#3885: {name} leaves the push unranged (graded in full)", got, None)

    def push_out(r):
        return outputs(pctx0, None, lambda p, q=None: (200, {}, live), push_range=lambda c, g: r,
                       selftests=lambda c: f"sel {c['base_sha']}..{c['head']}")[0]
    o = push_out(("P", [rec]))
    check("#3885: a light push is graded as a pull request over its range (record-only skips self-tests)",
          (o["scope"], o["light"], o["range_base"], o["selftests"], o["stand_down"], set(json.loads(o["legs"]).values())),
          ("auto", "true", "P", "none", "browser closures coverage env-matrix hassfest typing validate", {"skip"}))
    o = push_out(("P", ["tools/ci/gate.py"]))
    check("#3885: a light push touching tools/ calls selftest_scope over its range",
          (o["scope"], o["light"], o["range_base"], o["selftests"]),
          ("auto", "true", "P", "sel P..H"))
    o = push_out(("B", files_since["B"]))
    check("#3885: a push whose range holds production is graded in full, its range base kept (null control)",
          (o["scope"], o["light"], o["range_base"], o["selftests"], o["stand_down"], set(json.loads(o["legs"]).values())),
          ("full", "false", "B", "all", "", {"analyze"}))
    o = push_out(None)
    check("#3885: an unranged push is graded in full", (o["scope"], o["light"], o["range_base"]), ("full", "false", ""))
    o = outputs(ctx("pull_request", action="synchronize", pull_request=pr), [rec], g(live))[0]
    check("#3885: a light pull request keeps its scope and stands only the product lanes down",
          (o["scope"], o["light"], o["stand_down"]), ("auto", "true", "browser coverage hassfest typing validate"))
    py = "tools/ci/gate.py"
    o = outputs(ctx("pull_request", action="synchronize", pull_request=pr), [rec, py], g(live))[0]
    check("#3885: a light pull request touching python stands the python leg down",
          json.loads(o["legs"])["python"], "skip")
    # codeql_scope analyzes every leg when its own file changes; light still stands python down,
    # since the next push that is not light analyzes it, and leaves the other legs to the scoper.
    o = outputs(ctx("pull_request", action="synchronize", pull_request=pr), [rec, _codeql_scope().SELF], g(live))[0]
    check("#3885: ... even where codeql_scope would analyze it, the other legs kept",
          json.loads(o["legs"]), {"actions": "analyze", "javascript-typescript": "analyze", "python": "skip"})
    o = outputs(ctx("pull_request", action="synchronize", pull_request=pr),
                [py, "custom_components/heatpump_optimizer/const.py"], g(live))[0]
    check("#3885: ... and a production python file beside it analyzes (null control)",
          (o["light"], json.loads(o["legs"])["python"], o["stand_down"]), ("false", "analyze", ""))
    o = outputs(ctx("merge_group", merge_group={"head_ref": "refs/heads/gh-readonly-queue/main/pr-12-" + "a" * 40}),
                [rec], g(live))[0]
    check("#3885: a merge-queue run is never light", (o["light"], o["stand_down"]), ("false", ""))
    check("#3885: each light lane's job env reads exactly its own stand_down name, and every step of a "
          "product lane past its first reads that variable",
          light_gates(), {k: {v} | ({"every step reads it"} if v in STEP_GATED else set())
                          for k, v in LIGHT_GATE.items()})
    check("#3885: the step-gated lanes are light lanes", set(STEP_GATED) <= set(LIGHT_LANES), True)
    check("#3885: the light lanes are exactly LIGHT_LANES and LIGHT_PUSH_LANES",
          sorted(set(LIGHT_GATE.values())), sorted(set(LIGHT_LANES) | set(LIGHT_PUSH_LANES)))

    # #3902 review: a sharded run lists `tests / fast (3.14, K/N)` jobs in place of the one fast
    # job; judging(), owed_needs() and requeued() owe exactly those shards.
    def shard_run(fast, unfinished=(), attempt=1):
        jobs = {"prelude": ("completed", "success"), "gate": ("completed", "success")}
        for u in sorted(workset("code", "7") & set(UNITS)):
            for nm in UNITS[u]:
                for f in (fast if (u, nm) == ("tests", shards.FAST) else [nm]):
                    jobs[f"{u} / {f}"] = ("in_progress", None) if f in unfinished else ("completed", "success")
        return {"id": 1, "title": title("code", "7", "main", "abc"), "attempt": attempt, "jobs": jobs,
                "run_started_at": "2026-11-25T10:00:00Z", "starts": {"prelude": "2026-11-25T09:00:00Z"}}
    three = [f"fast (3.14, {k}/3)" for k in (1, 2, 3)]
    check("#3902: a completed unsharded run is judging (null control)", judging(shard_run([shards.FAST])), True)
    check("#3902: a completed sharded run is judging", judging(shard_run(three)), True)
    check("#3902: a sharded run missing one shard from its listing is not judging",
          judging(shard_run(three[:2])), False)
    check("#3902: a sharded run with one shard unfinished is not judging",
          judging(shard_run(three, unfinished=(three[1],))), False)
    check("#3902: owed_needs owes every shard of the listed count, not the unsharded name",
          [k for k in owed_needs(shard_run(three)) if "fast" in k], [f"tests / {f}" for f in three])
    check("#3902: a re-run's re-queued shard is requeued",
          requeued(shard_run(three, unfinished=(three[2],), attempt=2)), [f"tests / {three[2]}"])
    print(f"prelude self-test: {n} checks, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
