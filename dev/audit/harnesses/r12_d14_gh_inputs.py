#!/usr/bin/env python3
"""D14 GitHub and Actions reading arm: write the 7 input rows to one JSON file.

    python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --out PATH --since ISO
        [--until ISO] [--repo OWNER/NAME] [--base-ref REF] [--ref-mode all|base]
        [--only ROW,...] [--max-prs N]
    python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test

Writes schema ``r12-d14-gh-inputs/v1`` (conventionally ``d14-gh-inputs.json``
outside the git checkout) so the D14 finder seat reads GitHub and Actions
history from that file and never calls GitHub directly.

The 7 rows (round 11 D14.M3 and D14.M4 gaps that needed GitHub, Actions or
origin refs):
  N-postreview-merge-red     recarry merges and check-runs at merge vs parent 1
  N-approval-rebuy           merged PR verdicts with reviewed vs merged patch-id
  N-gate-yield               blocked/merge verdict population (comments + reviews)
  N-p2b-assembly-reader      main push-run history for ci.yml and tests.yml
  N-dispatch-overreach       workflow_dispatch runs and per-job runner minutes
  N-orphaned-handoff         origin handoff/handoff-body refs vs PRs and ancestry
  N-livehead-operator-cancel ci.yml run attempts and cancelled-job attributions

A reading that is missing is never a verdict: each row counts what it could not
measure apart from what it measured (no check-run at the reviewed parent, a
commit this clone lacks, an unfinished run, an unattributed cancel). Only a
measured item enters a class count.

Read-only on GitHub: every ``gh`` call passes ``tools/audit/seat/gh_read.py``'s
``is_read``. It runs under its bounded ``retry``/``gh_wait`` rule with explicit
``page=N`` pagination (never ``--paginate``).  In the local clone it only
fetches missing commit objects and writes no ref.  GitHub's silent 1000-run
listing cap refuses the slice into ``not_reached`` and ``errors`` rather than
dropping rows.  Exits 1 when ``errors`` or any row's ``not_reached`` is
non-empty (still writing the JSON so failures stay visible), 2 on invalid
arguments, 0 when complete.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

SCHEMA = "r12-d14-gh-inputs/v1"
DEFAULT_REPO = "tvofi/heatpump_optimizer"
DEFAULT_BASE_REF = "origin/main"
RECARRY_SUBJECT_PREFIX = "Merge remote-tracking branch 'origin/main' into "
PASS_CONCLUSIONS = frozenset({"success", "neutral", "skipped"})
FAIL_CONCLUSIONS = frozenset({"failure", "timed_out", "action_required", "startup_failure"})
ORPHAN_MIN_AGE_H = 2.0  # R9-ORPHAN-HANDOFF.md 5.1's AGED juncture, the default of bus.sh orphans
PUSH_WORKFLOWS = (("ci.yml", "CI"), ("tests.yml", "Tests"))
ALL_ROWS = (
    "N-postreview-merge-red",
    "N-approval-rebuy",
    "N-gate-yield",
    "N-p2b-assembly-reader",
    "N-dispatch-overreach",
    "N-orphaned-handoff",
    "N-livehead-operator-cancel",
)
PR_WINDOW_ROWS = ("N-approval-rebuy", "N-gate-yield")

ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})$")


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def _load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_verdict_regexes(root: Path) -> tuple[re.Pattern[str], re.Pattern[str]]:
    """Load the canonical verdict grammar from web-fix-wave.js (one source of truth)."""
    src = (root / ".claude" / "workflows" / "web-fix-wave.js").read_text(encoding="utf-8")
    marker = "const VERDICT_RE = new RegExp(\n"
    if marker not in src:
        raise RuntimeError("VERDICT_RE block missing from .claude/workflows/web-fix-wave.js")
    start = src.index(marker) + len(marker)
    end = src.index("\n)", start)
    parts = src[start:end].split("`")[1::2]
    if not parts:
        raise RuntimeError("VERDICT_RE template literals missing from .claude/workflows/web-fix-wave.js")
    pat = "".join(parts).replace("\\\\", "\\")
    verdict_re = re.compile(pat)
    prefix = pat.lstrip("^").split(r"\s+", 1)[0]
    prefix_re = re.compile(rf"^{prefix}\s*", re.IGNORECASE)
    return verdict_re, prefix_re


_ROOT = repo_root(Path(__file__))
VERDICT_RE, VERDICT_PREFIX_RE = _load_verdict_regexes(_ROOT)
gh_read = _load_module("hpo_gh_read", _ROOT / "tools" / "audit" / "seat" / "gh_read.py")
livehead = _load_module("hpo_livehead_cancels", _ROOT / "dev" / "audit" / "harnesses" / "livehead_cancels.py")
ledger = _load_module("hpo_ledger", _ROOT / "tools" / "audit" / "seat" / "ledger.py")
topic_grammar = _load_module("hpo_topic_grammar", _ROOT / "tools" / "audit" / "seat" / "topic_grammar.py")
flush_dispatch = _load_module("hpo_flush_dispatch", _ROOT / "dev" / "audit" / "harnesses" / "r10_rca_flush_dispatch.py")
#: The checks whose red says nothing of the diff they ran on, by job name.
MAIN_GRADED_CHECKS = frozenset(json.loads(
    (_ROOT / "dev/governance/config/cfr_exclusions.json").read_text(encoding="utf-8"))["diff_independent"])


def is_main_graded(check: str) -> bool:
    """A check run publishes as ``<caller> / <job>`` under the CI umbrella: the job is its last segment."""
    return check.rsplit(" / ", 1)[-1] in MAIN_GRADED_CHECKS


def parse_iso(value: str) -> datetime:
    if not ISO_RE.match(value):
        raise ValueError(f"invalid ISO timestamp (expected YYYY-MM-DDTHH:MM:SSZ): {value!r}")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def fmt_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_verdict(body: str | None) -> tuple[dict[str, Any] | None, str]:
    """Parse the first line of a comment/review body with VERDICT_RE.

    Returns ``(parsed_or_none, status)`` where status is ``"parsed"``,
    ``"out_of_grammar"``, or ``"non_verdict"``.
    """
    first = str(body or "").strip().split("\n", 1)[0]
    m = VERDICT_RE.match(first)
    if m:
        if m.group(1):
            return {
                "first_line": first,
                "kind": "merge",
                "head_sha": m.group(2),
                "block_class": None,
                "why": None,
            }, "parsed"
        return {
            "first_line": first,
            "kind": "blocked",
            "head_sha": m.group(4),
            "block_class": m.group(5) or "other",
            "why": (m.group(6) or m.group(7) or "").strip() or None,
        }, "parsed"
    if VERDICT_PREFIX_RE.match(first):
        return {"first_line": first}, "out_of_grammar"
    return None, "non_verdict"


def _empty_row(enumerator: str) -> dict[str, Any]:
    return {"enumerator": enumerator, "universe": 0, "examined": 0, "not_reached": [], "items": []}


def _append_query(path: str, **params: Any) -> str:
    sep = "&" if "?" in path else "?"
    encoded = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{path}{sep}{encoded}"


class GhReader:
    """Read-only ``gh api`` client guarded by gh_read.is_read and retry."""

    def __init__(self, run=subprocess.run, sleep=time.sleep, note=lambda _line: None) -> None:
        self._run = run
        self._sleep = sleep
        self._note = note

    def run_read(self, argv: list[str]) -> tuple[str | None, str | None]:
        if not gh_read.is_read(argv):
            raise ValueError(f"refusing non-read gh argv: {argv!r}")

        def attempt() -> tuple[str | None, str | None]:
            done = self._run(argv, text=True, capture_output=True)
            if done.returncode == 0:
                return done.stdout, None
            return None, (done.stderr or f"gh exit {done.returncode}").strip()

        out, failure, _, why = gh_read.retry(attempt, gh_read.gh_wait, self._sleep, self._note)
        if failure is None:
            return out, None
        return None, " ".join((failure, why)).strip()[:300]

    def get_json(self, path: str) -> tuple[Any, str | None]:
        if not path or any(ch.isspace() for ch in path) or path.startswith("-"):
            raise ValueError(f"refusing unsafe gh api path: {path!r}")
        out, err = self.run_read(["gh", "api", path])
        if err is not None:
            return None, err
        try:
            return json.loads(out or ""), None
        except ValueError as exc:
            return None, f"invalid JSON from {path}: {exc}"

    def get_list(self, path: str, key: str = "", per_page: int | None = None,
                 max_pages: int | None = None,
                 cap: int | None = None) -> tuple[list[Any] | None, str | None]:
        """Walk explicit ``page=N`` pages (never ``--paginate``) and check totals/caps."""
        pp = per_page or gh_read.PER_PAGE
        mp = max_pages or gh_read.MAX_PAGES
        items: list[Any] = []
        expected_total: int | None = None
        for page in range(1, mp + 1):
            url = _append_query(path, per_page=pp, page=page)
            data, err = self.get_json(url)
            if err is not None:
                return None, f"{url}: {err}"
            if key:
                if not isinstance(data, dict) or not isinstance(data.get(key), list):
                    return None, f"{url}: expected object with list key {key!r}"
                batch = data[key]
                tc = data.get("total_count")
                if isinstance(tc, int):
                    expected_total = tc
                    if cap is not None and tc >= cap:
                        return None, f"{path}: total_count={tc} reaches listing cap {cap}"
            else:
                if not isinstance(data, list):
                    return None, f"{url}: expected JSON array"
                batch = data
            items.extend(batch)
            if cap is not None and len(items) >= cap:
                return None, f"{path}: {len(items)} items reaches listing cap {cap}"
            if len(batch) < pp:
                if expected_total is not None and len(items) < expected_total:
                    return None, f"{path}: truncated at {len(items)} of {expected_total}"
                return items, None
        return None, f"{path}: exceeded {mp} pages of {pp}: refused, not truncated"


class GitReader:
    """Git wrapper bound to one repository directory; writes no ref."""

    def __init__(self, cwd: Path, run=subprocess.run) -> None:
        self.cwd = cwd
        self._run = run

    def call(self, *args: str) -> tuple[int, str, str]:
        p = self._run(["git", *args], cwd=self.cwd, capture_output=True, text=True, errors="surrogateescape")
        return p.returncode, p.stdout, p.stderr

    def pair(self, argv: list[str], env: dict[str, str] | None = None) -> tuple[int, str]:
        """``ledger.py``'s git signature: the argument list and extra environment, ``(rc, stdout)``."""
        p = self._run(["git", *argv], cwd=self.cwd, capture_output=True, text=True, errors="surrogateescape",
                      env={**os.environ, **env} if env else None)
        return p.returncode, p.stdout

    def commit_exists(self, sha: str) -> str | None:
        if not sha or not (7 <= len(sha) <= 40) or any(ch not in "0123456789abcdef" for ch in sha):
            return None
        rc, out, _ = self.call("rev-parse", "--verify", f"{sha}^{{commit}}")
        return out.strip() if rc == 0 else None

    def fetch_missing(self, shas: list[str]) -> set[str]:
        """Fetch the objects this clone lacks from origin; return the shas still missing."""
        def missing(among: list[str]) -> list[str]:
            return [s for s in among if self.commit_exists(s) is None]

        fetch = ("fetch", "-q", "--no-tags", "--no-write-fetch-head", "--no-auto-gc", "origin")
        lacking = missing(sorted({s for s in shas if len(s) == 40}))
        if lacking and self.call(*fetch, *lacking)[0] != 0:
            for sha in lacking:  # one sha origin refuses fails the whole batch
                self.call(*fetch, sha)
        return set(missing(lacking))

    def patch_id_for_diff(self, left: str, right: str) -> tuple[str | None, str]:
        rc, diff, err = self.call("diff", "--no-ext-diff", "--no-color", "--full-index", left, right)
        if rc != 0:
            return None, f"git diff failed: {err.strip()[:120]}"
        if not diff:
            return None, "empty_diff"
        p = self._run(["git", "patch-id", "--stable"], cwd=self.cwd,
                      input=diff, capture_output=True, text=True, errors="surrogateescape")
        if p.returncode != 0:
            return None, f"git patch-id failed: {p.stderr.strip()[:120]}"
        line = p.stdout.strip().splitlines()
        if not line:
            return None, "empty_diff"
        return line[0].split()[0], "ok"


def _latest_check_runs(runs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    latest: dict[str, dict[str, Any]] = {}
    for run in runs:
        name = str(run.get("name") or "")
        if not name:
            continue
        key = (str(run.get("completed_at") or ""), str(run.get("started_at") or ""), int(run.get("id") or 0))
        prev = latest.get(name)
        if prev is None or key > prev["_key"]:
            latest[name] = {
                "_key": key,
                "name": name,
                "status": run.get("status"),
                "conclusion": run.get("conclusion"),
                "started_at": run.get("started_at"),
                "completed_at": run.get("completed_at"),
            }
    return {k: {fk: fv for fk, fv in v.items() if fk != "_key"} for k, v in sorted(latest.items())}


def _parent_reading(run: dict[str, Any] | None) -> str:
    """What the reviewed parent says of one check: ``green``, ``red``, or why it says neither."""
    if run is None:
        return "no_run"
    concl = run.get("conclusion")
    if concl is None:
        return "unfinished"
    if concl in PASS_CONCLUSIONS:
        return "green"
    return "red" if concl in FAIL_CONCLUSIONS else str(concl)


def collect_postreview_merge_red(gh: GhReader, git: GitReader, repo: str,
                                 since: str, until: str, base_ref: str,
                                 ref_mode: str) -> tuple[dict[str, Any], list[str]]:
    scope_args = ["--merges", "--all" if ref_mode == "all" else base_ref]
    enum = f"git log {' '.join(scope_args)} --grep='^{RECARRY_SUBJECT_PREFIX}' --since={since} --until={until}"
    row = _empty_row(enum)
    rc, out, err = git.call(
        "log", *scope_args,
        f"--grep=^{RECARRY_SUBJECT_PREFIX}",
        f"--since={since}",
        f"--until={until}",
        "--format=%H%x09%P%x09%cI%x09%s",
    )
    if rc != 0:
        msg = f"git log failed: {err.strip()[:200]}"
        row["not_reached"].append({"id": "git-log", "reason": msg})
        return row, [msg]
    lines = [ln for ln in out.splitlines() if ln.strip()]
    row["universe"] = len(lines)
    errors: list[str] = []
    reddened_total = 0
    reddened_non_main_total = 0
    unproven_total = 0
    for line in lines:
        parts = line.split("\t", 3)
        if len(parts) < 4:
            row["not_reached"].append({"id": line[:40], "reason": "malformed git log line"})
            errors.append(f"malformed git log line: {line[:80]}")
            continue
        merge_sha, parents_str, committed_at, subject = parts
        p1, p2 = parents_str.split()[:2]
        m_runs, m_err = gh.get_list(f"repos/{repo}/commits/{merge_sha}/check-runs", key="check_runs")
        if m_err is not None or m_runs is None:
            row["not_reached"].append({"id": merge_sha, "reason": f"merge check-runs: {m_err}"})
            errors.append(f"check-runs {merge_sha[:12]}: {m_err}")
            continue
        p_runs, p_err = gh.get_list(f"repos/{repo}/commits/{p1}/check-runs", key="check_runs")
        if p_err is not None or p_runs is None:
            row["not_reached"].append({"id": merge_sha, "reason": f"parent1 check-runs: {p_err}"})
            errors.append(f"check-runs {p1[:12]}: {p_err}")
            continue
        m_latest = _latest_check_runs(m_runs)
        p_latest = _latest_check_runs(p_runs)
        m_fail = sorted(k for k, v in m_latest.items() if v.get("conclusion") in FAIL_CONCLUSIONS)
        p_fail = sorted(k for k, v in p_latest.items() if v.get("conclusion") in FAIL_CONCLUSIONS)
        # The class is "green at the reviewed parent, red at the merge" (R9-RC-POSTREVIEW-MERGE.md F5):
        # a failure is the merge's only against a pass read at the parent.
        at_parent = {k: _parent_reading(p_latest.get(k)) for k in m_fail}
        reddened = [k for k in m_fail if at_parent[k] == "green"]
        reddened_non_main = [k for k in reddened if not is_main_graded(k)]
        unproven = {k: v for k, v in at_parent.items() if v not in ("green", "red")}
        measurement = ("no_runs_at_merge" if not m_latest
                       else "no_runs_at_parent1" if not p_latest else "measured")
        if reddened:
            reddened_total += 1
        if reddened_non_main:
            reddened_non_main_total += 1
        if not all(map(is_main_graded, unproven)):
            unproven_total += 1
        row["items"].append({
            "merge_sha": merge_sha,
            "parent1_sha": p1,
            "parent2_sha": p2,
            "committed_at": committed_at,
            "subject": subject,
            "merge_checks": list(m_latest.values()),
            "parent1_checks": list(p_latest.values()),
            "merge_failures": m_fail,
            "parent1_failures": p_fail,
            "reddened_by_merge": reddened,
            "reddened_non_main": reddened_non_main,
            "unproven_at_parent1": unproven,
            "merge_unfinished": sorted(k for k, v in m_latest.items() if v.get("conclusion") is None),
            "measurement": measurement,
        })
    readings = Counter(i["measurement"] for i in row["items"])
    row["examined"] = readings["measured"]
    row["unmeasured_count"] = len(row["items"]) - readings["measured"]
    row["measurement_counts"] = dict(sorted(readings.items()))
    row["unproven_non_main_count"] = unproven_total
    row["reddened_merge_count"] = reddened_total
    row["reddened_non_main_count"] = reddened_non_main_total
    return row, errors


def collect_pr_window(gh: GhReader, repo: str, since_dt: datetime,
                      max_prs: int | None = None
                      ) -> tuple[list[dict[str, Any]], dict[int, dict[str, Any]], list[str], str | None]:
    """Read PRs updated at or after ``since_dt`` plus their reviews and comments once.

    The last value names why the listing stopped before ``since_dt``, or is None when it is whole.
    """
    errors: list[str] = []
    prs: list[dict[str, Any]] = []
    pp = gh_read.PER_PAGE
    hit_old = False
    for page in range(1, gh_read.MAX_PAGES + 1):
        url = _append_query(f"repos/{repo}/pulls", state="all", sort="updated", direction="desc",
                            per_page=pp, page=page)
        data, err = gh.get_json(url)
        if err is not None:
            errors.append(f"{url}: {err}")
            break
        if not isinstance(data, list):
            errors.append(f"{url}: expected JSON array")
            break
        if not data:
            hit_old = True
            break
        for pr in data:
            upd = pr.get("updated_at")
            if upd and parse_iso(upd) < since_dt:
                hit_old = True
                break
            prs.append(pr)
            if max_prs is not None and len(prs) >= max_prs:
                errors.append(f"pulls window hit --max-prs={max_prs} before updated_at < since")
                hit_old = True
                break
        if hit_old or len(data) < pp:
            break
    else:
        errors.append(f"pulls window exceeded {gh_read.MAX_PAGES} pages")

    window_cut = "; ".join(errors) or None
    threads: dict[int, dict[str, Any]] = {}
    for pr in prs:
        num = int(pr["number"])
        reviews, r_err = gh.get_list(f"repos/{repo}/pulls/{num}/reviews")
        comments, c_err = gh.get_list(f"repos/{repo}/issues/{num}/comments")
        if r_err is not None:
            errors.append(f"pr #{num} reviews: {r_err}")
        if c_err is not None:
            errors.append(f"pr #{num} comments: {c_err}")
        threads[num] = {
            "reviews": reviews if reviews is not None else [],
            "comments": comments if comments is not None else [],
            "reviews_error": r_err,
            "comments_error": c_err,
        }
    return prs, threads, errors, window_cut


def _thread_verdicts(num: int, thread: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    parsed: list[dict[str, Any]] = []
    bad: list[dict[str, Any]] = []
    entries = (
        ("comment", thread.get("comments", []), "created_at"),
        ("review", thread.get("reviews", []), "submitted_at"),
    )
    for source, items, ts_key in entries:
        for item in items:
            ts = item.get(ts_key) or item.get("created_at")
            res, status = parse_verdict(item.get("body"))
            if status == "non_verdict":
                continue
            user = item.get("user")
            login = user.get("login") if isinstance(user, dict) else user
            base = {
                "pr": num,
                "source": source,
                "id": item.get("id"),
                "user": login,
                "created_at": ts,
            }
            if status == "parsed" and res is not None:
                parsed.append({**base, **res, "in_grammar": True})
            elif res is not None:
                bad.append({**base, **res, "commit_id": item.get("commit_id"), "in_grammar": False})
    parsed.sort(key=lambda x: (str(x.get("created_at") or ""), str(x.get("id") or "")))
    bad.sort(key=lambda x: (str(x.get("created_at") or ""), str(x.get("id") or "")))
    return parsed, bad


def collect_approval_rebuy(git: GitReader, prs: list[dict[str, Any]],
                           pr_threads: dict[int, dict[str, Any]],
                           since_dt: datetime, until_dt: datetime) -> tuple[dict[str, Any], list[str]]:
    enum = f"pulls?state=all&sort=updated&direction=desc filtered merged_at in [{fmt_iso(since_dt)}, {fmt_iso(until_dt)}]"
    row = _empty_row(enum)
    merged = [
        pr for pr in prs
        if pr.get("merged_at") and since_dt <= parse_iso(pr["merged_at"]) <= until_dt
    ]
    merged.sort(key=lambda p: int(p["number"]))
    row["universe"] = len(merged)
    errors: list[str] = []
    totals: Counter[str] = Counter()
    read = {int(pr["number"]): _thread_verdicts(int(pr["number"]), pr_threads.get(int(pr["number"]), {}))[0]
            for pr in merged}
    git.fetch_missing([str(pr.get("merge_commit_sha") or "") for pr in merged]
                      + [v["head_sha"] for vs in read.values() for v in vs])
    for pr in merged:
        num = int(pr["number"])
        thread = pr_threads.get(num, {})
        if thread.get("reviews_error") or thread.get("comments_error"):
            row["not_reached"].append({"id": num, "reason": thread.get("reviews_error") or thread.get("comments_error")})
            continue
        merge_sha = pr.get("merge_commit_sha")
        resolved_merge = git.commit_exists(merge_sha or "")
        merge_p1 = None
        merged_pid = None
        merged_pid_status = "commit_missing_local"
        if resolved_merge:
            rc, pout, _ = git.call("rev-list", "--parents", "-n", "1", resolved_merge)
            toks = pout.strip().split() if rc == 0 else []
            if len(toks) >= 2:
                merge_p1 = toks[1]
                merged_pid, merged_pid_status = git.patch_id_for_diff(merge_p1, resolved_merge)
            else:
                merged_pid_status = "no_parent"
        reviewed: list[dict[str, Any]] = []
        prev: tuple[str | None, str | None] | None = None
        counts: Counter[str] = Counter()
        for v in read[num]:
            r_sha = git.commit_exists(v["head_sha"])
            pid = None
            pid_status = "commit_missing_local"
            if r_sha and merge_p1:
                rc, mb_out, _ = git.call("merge-base", merge_p1, r_sha)
                if rc == 0 and mb_out.strip():
                    pid, pid_status = git.patch_id_for_diff(mb_out.strip(), r_sha)
                else:
                    pid_status = "no_merge_base"
            elif r_sha and not merge_p1:
                pid_status = "merge_parent_unavailable"
            # A re-buy is a verdict on a MOVED head whose diff did not move; a repeat at one head is not.
            same_as_prev: bool | None = False
            if prev is not None:
                if r_sha is not None and r_sha == prev[0]:
                    counts["same_head_repeat"] += 1
                elif pid is None or prev[1] is None:
                    same_as_prev = None
                    counts["unresolved_comparison"] += 1
                elif pid == prev[1]:
                    same_as_prev = True
                    counts["unchanged_rebuy"] += 1
            prev = (r_sha, pid)
            reviewed.append({
                "source": v["source"],
                "id": v["id"],
                "created_at": v["created_at"],
                "kind": v["kind"],
                "head_sha": v["head_sha"],
                "patch_id": pid,
                "patch_id_status": pid_status,
                "matches_merged_patch_id": pid == merged_pid if pid and merged_pid else None,
                "same_patch_id_as_prev": same_as_prev,
            })
        totals += counts
        row["items"].append({
            "pr": num,
            "merged_at": pr["merged_at"],
            "merge_commit_sha": merge_sha,
            "merge_parent1_sha": merge_p1,
            "merged_patch_id": merged_pid,
            "merged_patch_id_status": merged_pid_status,
            "verdicts": reviewed,
            "unchanged_rebuy_verdicts": counts["unchanged_rebuy"],
            "same_head_repeats": counts["same_head_repeat"],
            "unresolved_comparisons": counts["unresolved_comparison"],
        })
    row["examined"] = len(row["items"])
    row["unchanged_rebuy_total"] = totals["unchanged_rebuy"]
    row["same_head_repeat_total"] = totals["same_head_repeat"]
    row["unresolved_comparison_total"] = totals["unresolved_comparison"]
    return row, errors


def collect_gate_yield(prs: list[dict[str, Any]], pr_threads: dict[int, dict[str, Any]],
                       since_dt: datetime, until_dt: datetime) -> tuple[dict[str, Any], list[str]]:
    enum = f"pulls/reviews + issues/comments matching VERDICT_RE in [{fmt_iso(since_dt)}, {fmt_iso(until_dt)}]"
    row = _empty_row(enum)
    row["universe"] = len(prs)
    verdicts: list[dict[str, Any]] = []
    out_of_grammar: list[dict[str, Any]] = []
    prs_map: dict[str, dict[str, Any]] = {}
    blocked_counts: Counter[str] = Counter()
    undated = 0
    for pr in sorted(prs, key=lambda p: int(p["number"])):
        num = int(pr["number"])
        thread = pr_threads.get(num, {})
        if thread.get("reviews_error") or thread.get("comments_error"):
            row["not_reached"].append({"id": num, "reason": thread.get("reviews_error") or thread.get("comments_error")})
            continue
        parsed, bad = _thread_verdicts(num, thread)
        undated += sum(not v.get("created_at") for v in parsed + bad)
        in_win_parsed = [v for v in parsed if v.get("created_at") and since_dt <= parse_iso(v["created_at"]) <= until_dt]
        in_win_bad = [v for v in bad if v.get("created_at") and since_dt <= parse_iso(v["created_at"]) <= until_dt]
        verdicts.extend(in_win_parsed)
        out_of_grammar.extend(in_win_bad)
        for v in in_win_parsed:
            if v["kind"] == "blocked":
                blocked_counts[str(v["block_class"] or "other")] += 1
        # Compact enumerate.mjs-compatible shape (first line only).
        comments_out = [
            {"id": v["id"], "user": v["user"], "created_at": v["created_at"], "body": v["first_line"]}
            for v in (in_win_parsed + in_win_bad) if v["source"] == "comment"
        ]
        reviews_out = [
            {"id": v["id"], "user": v["user"], "submitted_at": v["created_at"], "body": v["first_line"]}
            for v in (in_win_parsed + in_win_bad) if v["source"] == "review"
        ]
        prs_map[str(num)] = {
            "state": pr.get("state"),
            "merged_at": pr.get("merged_at"),
            "comments": comments_out,
            "reviews": reviews_out,
        }
    row["examined"] = len(prs_map)
    row["verdicts"] = verdicts
    row["out_of_grammar_verdicts"] = out_of_grammar
    row["blocked_counts"] = dict(sorted(blocked_counts.items()))
    row["blocked_total"] = sum(blocked_counts.values())
    row["undated_verdict_count"] = undated
    row["prs"] = prs_map
    row["items"] = verdicts
    return row, []


def collect_p2b_assembly_reader(gh: GhReader, repo: str,
                                since: str, until: str) -> tuple[dict[str, Any], list[str]]:
    wfs = ",".join(wf for wf, _ in PUSH_WORKFLOWS)
    enum = f"actions/workflows/{{{wfs}}}/runs?event=push&branch=main sliced {since}..{until}"
    row = _empty_row(enum)
    errors: list[str] = []
    win_slices = livehead.slices(since, until)
    row["universe"] = len(PUSH_WORKFLOWS) * len(win_slices)
    examined_slices = 0
    mismatches = 0
    for wf, expected_name in PUSH_WORKFLOWS:
        for lo, hi in win_slices:
            runs, err = _get_sliced_runs(gh, f"repos/{repo}/actions/workflows/{wf}/runs?event=push&branch=main", lo, hi)
            if err is not None or runs is None:
                row["not_reached"].append({"id": f"{wf}:{lo}..{hi}", "reason": err})
                errors.append(f"{wf} {lo}..{hi}: {err}")
                continue
            examined_slices += 1
            for r in runs:
                mismatch = r.get("name") != expected_name
                if mismatch:
                    mismatches += 1
                row["items"].append({
                    "id": r.get("id"),
                    "workflow_file": wf,
                    "expected_name": expected_name,
                    "name": r.get("name"),
                    "display_title": r.get("display_title"),
                    "path": r.get("path"),
                    "head_sha": r.get("head_sha"),
                    "status": r.get("status"),
                    "conclusion": r.get("conclusion"),
                    "run_attempt": r.get("run_attempt"),
                    "created_at": r.get("created_at"),
                    "run_started_at": r.get("run_started_at"),
                    "updated_at": r.get("updated_at"),
                    "name_mismatch": mismatch,
                })
    row["examined"] = examined_slices
    row["name_mismatch_count"] = mismatches
    return row, errors


def _get_sliced_runs(gh: GhReader, base_path: str, lo: str, hi: str) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Read one ``created=lo..hi`` slice explicitly, refusing GitHub's 1000-run cap."""
    pp = livehead.PAGE
    cap = livehead.CAP
    sep = "&" if "?" in base_path else "?"
    items: list[dict[str, Any]] = []
    for page in range(1, cap // pp + 1):
        url = f"{base_path}{sep}per_page={pp}&page={page}&created={lo}..{hi}"
        data, err = gh.get_json(url)
        if err is not None:
            return None, err
        if not isinstance(data, dict) or not isinstance(data.get("workflow_runs"), list):
            return None, f"{url}: expected workflow_runs list"
        batch = data["workflow_runs"]
        total = data.get("total_count")
        items.extend(batch)
        if isinstance(total, int) and total >= cap:
            return None, f"slice {lo}..{hi}: total_count={total} reaches listing cap {cap}"
        if len(batch) < pp:
            if isinstance(total, int) and total > len(items):
                return None, f"slice {lo}..{hi}: {len(items)} of {total} runs read (listing cap {cap})"
            return items, None
    return None, f"slice {lo}..{hi}: reached {len(items)} runs (listing cap {cap}); narrow the slice"


def collect_dispatch_overreach(gh: GhReader, repo: str,
                               since: str, until: str) -> tuple[dict[str, Any], list[str]]:
    enum = f"actions/runs?event=workflow_dispatch sliced {since}..{until} + jobs?filter=latest"
    row = _empty_row(enum)
    errors: list[str] = []
    runs: list[dict[str, Any]] = []
    for lo, hi in livehead.slices(since, until):
        part, err = _get_sliced_runs(gh, f"repos/{repo}/actions/runs?event=workflow_dispatch", lo, hi)
        if err is not None or part is None:
            row["not_reached"].append({"id": f"dispatch:{lo}..{hi}", "reason": err})
            errors.append(f"dispatch {lo}..{hi}: {err}")
            continue
        runs.extend(part)
    row["universe"] = len(runs)
    total_min = 0.0
    lost_total = 0.0
    unfinished = unknown_landing = 0
    for r in runs:
        run_id = r["id"]
        jobs, err = gh.get_list(f"repos/{repo}/actions/runs/{run_id}/jobs?filter=latest", key="jobs")
        if err is not None or jobs is None:
            row["not_reached"].append({"id": run_id, "reason": f"jobs: {err}"})
            errors.append(f"run {run_id} jobs: {err}")
            continue
        per_lane: dict[str, float] = {}
        jobs_out: list[dict[str, Any]] = []
        for j in jobs:
            mins = float(flush_dispatch.minutes(j))
            ln = flush_dispatch.lane(j)
            per_lane[ln] = per_lane.get(ln, 0.0) + mins
            jobs_out.append({
                "id": j.get("id"),
                "name": j.get("name"),
                "lane": ln,
                "conclusion": j.get("conclusion"),
                "started_at": j.get("started_at"),
                "completed_at": j.get("completed_at"),
                "runner_min": mins,
            })
        push = [j["conclusion"] for j in jobs if flush_dispatch.lane(j) == "mutation-ledger-push"]
        shards = [j for j in jobs if flush_dispatch.lane(j) == "mutation-ledger"]
        finished = r.get("status") == "completed"  # until then the ledger push may still land
        unfinished += not finished
        lost = flush_dispatch.lost_minutes(jobs) if finished else None
        unknown_landing += finished and lost is None
        run_total = sum(per_lane.values())
        total_min += run_total
        lost_total += lost or 0.0
        row["items"].append({
            "id": run_id,
            "name": r.get("name"),
            "display_title": r.get("display_title"),
            "path": r.get("path"),
            "head_branch": r.get("head_branch"),
            "head_sha": r.get("head_sha"),
            "event": r.get("event"),
            "status": r.get("status"),
            "conclusion": r.get("conclusion"),
            "created_at": r.get("created_at"),
            "total_runner_min": run_total,
            "lanes": dict(sorted(per_lane.items())),
            "shards_ok": sum(j.get("conclusion") == "success" for j in shards),
            "ledger_push": ",".join(str(p) for p in push) or "-",
            "lost_ledger_min": lost,
            "jobs": jobs_out,
        })
    row["examined"] = len(row["items"])
    row["total_runner_min"] = total_min
    row["lost_ledger_min"] = lost_total
    row["unfinished_run_count"] = unfinished
    row["unknown_landing_count"] = unknown_landing
    return row, errors


def _open_heads(open_prs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    heads = [{"pr": int(pr["number"]), "ref": str((pr.get("head") or {}).get("ref") or ""),
              "sha": str((pr.get("head") or {}).get("sha") or "")} for pr in open_prs]
    return sorted(heads, key=lambda h: h["pr"])


def collect_orphaned_handoff(gh: GhReader, git: GitReader, repo: str,
                             until_dt: datetime) -> tuple[dict[str, Any], list[str]]:
    """Every handoff topic against R9-ORPHAN-HANDOFF.md 5.1: owed, discharged, aged.

    ``orphaned`` is True only when each juncture was read; ``reason`` names the one that decided it.
    What carries a tip is ``ledger.py``'s ``landed``, the classifier ``bus.sh
    orphans`` asks. It runs over
    origin's main and every open pull-request head.  As there, a pull request's name discharges
    nothing by itself: an open one that lacks the tip owes the ``repair`` word, and an ended one
    must have ended at or after the tip's commit.  A topic ``topic_grammar.owes_pr`` exempts is not
    owed.  A further attempt (``attempt_base``) whose base merged at or after its tip may be spent or
    may still be owed: ``orphaned`` stays None under the reason ``attempt_base_merged``.
    """
    enum = ("git ls-remote --heads origin refs/heads/main refs/heads/handoff/* refs/heads/handoff-body/* "
            "vs pulls?state=open/all")
    row = _empty_row(enum)
    errors: list[str] = []
    owner = repo.split("/", 1)[0]

    def unread(ident: str, reason: str) -> None:
        row["not_reached"].append({"id": ident, "reason": reason})
        errors.append(f"orphan {ident}: {reason}")

    def closed_prs(ident: str, topic: str) -> list[dict[str, Any]] | None:
        """The closed pull requests of <topic>'s two head names; None, reported under <ident>, when unread."""
        got: list[dict[str, Any]] = []
        for name in (f"fix/{topic}", f"fix/{topic}-pr"):
            found, read_err = gh.get_list(f"repos/{repo}/pulls?state=all&head={owner}:{name}")
            if read_err is not None or found is None:
                unread(ident, f"pulls head={name}: {read_err}")
                return None
            got += [{"number": int(p["number"]), "merged_at": p.get("merged_at"), "closed_at": p.get("closed_at"),
                     "head_ref": name} for p in found if p.get("state") == "closed"]
        return got

    rc, out, err = git.call("ls-remote", "--heads", "origin", "refs/heads/main",
                            "refs/heads/handoff/*", "refs/heads/handoff-body/*")
    if rc != 0:
        unread("ls-remote", f"git ls-remote failed: {err.strip()[:200]}")
        return row, errors
    tips = {ref: sha for sha, ref in (ln.split() for ln in out.splitlines() if len(ln.split()) == 2)}
    families = {key: {ref[len(prefix):]: sha for ref, sha in tips.items() if ref.startswith(prefix)}
                for key, prefix in (("handoff", "refs/heads/handoff/"), ("body", "refs/heads/handoff-body/"))}
    topics = sorted(families["handoff"].keys() | families["body"].keys())
    open_prs, pr_err = gh.get_list(f"repos/{repo}/pulls?state=open")
    if pr_err is not None or open_prs is None:
        unread("open-pulls", f"open pulls: {pr_err}")
        return row, errors
    heads = _open_heads(open_prs)
    main_sha = tips.get("refs/heads/main", "")
    missing = git.fetch_missing([main_sha, *(h["sha"] for h in heads), *families["handoff"].values()])
    if topics and (not main_sha or main_sha in missing):
        unread("main", "origin's main could not be read")
        return row, errors
    unread_heads = [h for h in heads if git.commit_exists(h["sha"]) is None]
    for h in unread_heads:
        unread(f"open-head:#{h['pr']}", f"head {h['sha'] or '-'} is not in this clone and origin did not serve it")
    head_shas = [h["sha"] for h in heads if h not in unread_heads]

    # `landed` costs a dozen git reads a tip, so the owed tips are classified side by side.
    owed = sorted({t for topic, t in families["handoff"].items()
                   if topic in families["body"] and topic_grammar.owes_pr(topic) and t not in missing})
    with ThreadPoolExecutor(max_workers=4) as pool:
        carried = dict(zip(owed, pool.map(lambda t: ledger.landed(git.pair, main_sha, t, head_shas), owed)))
    row["universe"] = len(topics)
    for topic in topics:
        tip, body = families["handoff"].get(topic), families["body"].get(topic)
        names = (f"fix/{topic}", f"fix/{topic}-pr")
        opened = [h for h in heads if h["ref"] in names]
        ended: list[dict[str, Any]] = []
        item: dict[str, Any] = {
            "topic": topic, "handoff_sha": tip, "body_sha": body, "has_handoff": tip is not None,
            "has_body": body is not None, "open_prs": opened, "closed_prs": ended,
            "committer_date": None, "age_h": None, "orphaned": None, "reason": None, "repair": None,
        }
        local = bool(tip) and git.commit_exists(tip) is not None
        committed: datetime | None = None
        if local:
            drc, dout, _ = git.call("show", "-s", "--format=%cI", tip)
            if drc == 0 and dout.strip():
                committed = parse_iso(dout.strip())
                item["committer_date"] = dout.strip()
                item["age_h"] = round((until_dt - committed).total_seconds() / 3600.0, 2)
        # OWED: the body ref is the protocol's statement that this handoff owes a pull request.
        if tip is None:
            item.update(orphaned=False, reason="no_handoff_ref")
        elif body is None:
            item.update(orphaned=False, reason="no_body")
        elif not topic_grammar.owes_pr(topic):
            item.update(orphaned=False, reason="no_pr_owed")
        elif committed is None:
            item.update(reason="tip_unread")
        else:
            # DISCHARGED: main or a live head carries the tip, or its pull request ended after it.
            why = carried[tip]
            if why is not None:
                item.update(orphaned=False, reason=why)
            else:
                found = closed_prs(topic, topic)
                if found is None:
                    continue
                ended += found
                attempt_of = topic_grammar.attempt_base(topic)
                if any(p["closed_at"] and parse_iso(p["closed_at"]) >= committed for p in ended):
                    item.update(orphaned=False, reason="closed_pr")
                elif unread_heads:
                    item.update(reason="open_head_unread")
                elif committed > until_dt:
                    item.update(reason="tip_after_until")
                elif (until_dt - committed).total_seconds() < ORPHAN_MIN_AGE_H * 3600:  # AGED
                    item.update(orphaned=False, reason="young")
                elif attempt_of and (found := closed_prs(topic, attempt_of)) is None:
                    continue
                elif attempt_of and any(p["merged_at"] and parse_iso(p["merged_at"]) >= committed for p in found):
                    item.update(reason="attempt_base_merged")
                else:
                    behind = [git.call("merge-base", "--is-ancestor", h["sha"], tip)[0] == 0 for h in opened]
                    item.update(orphaned=True, reason="stranded",
                                repair="opener" if not opened else "update" if all(behind) else "review")
        row["items"].append(item)
    row["examined"] = len(row["items"])
    row["reason_counts"] = dict(sorted(Counter(i["reason"] for i in row["items"]).items()))
    row["orphaned_count"] = sum(i["orphaned"] is True for i in row["items"])
    row["unknown_count"] = sum(i["orphaned"] is None for i in row["items"])
    row["live_open_heads"] = heads
    return row, errors


def collect_livehead_cancels(gh: GhReader, repo: str,
                             since: str, until: str) -> tuple[dict[str, Any], list[str]]:
    enum = f"actions/workflows/ci.yml/runs sliced {since}..{until} + attempts/<n> + cancelled job annotations"
    row = _empty_row(enum)
    errors: list[str] = []
    keep = (
        "id", "run_attempt", "event", "status", "conclusion", "head_branch",
        "head_sha", "created_at", "run_started_at", "updated_at", "display_title",
    )
    attempts: list[dict[str, Any]] = []
    win_slices = livehead.slices(since, until)
    for lo, hi in win_slices:
        runs, err = _get_sliced_runs(gh, f"repos/{repo}/actions/workflows/ci.yml/runs", lo, hi)
        if err is not None or runs is None:
            row["not_reached"].append({"id": f"ci.yml:{lo}..{hi}", "reason": err})
            errors.append(f"ci.yml {lo}..{hi}: {err}")
            continue
        for r in runs:
            attempts.append({k: r.get(k) for k in keep})
            for n in range(1, int(r.get("run_attempt") or 1)):
                att, aerr = gh.get_json(f"repos/{repo}/actions/runs/{r['id']}/attempts/{n}")
                if aerr is not None or not isinstance(att, dict):
                    row["not_reached"].append({"id": f"{r['id']}/{n}", "reason": aerr or "invalid attempt payload"})
                    errors.append(f"attempt {r['id']}/{n}: {aerr or 'invalid payload'}")
                    continue
                attempts.append({k: att.get(k) for k in keep})

    cancellers: dict[str, str] = {}
    canceller_records: list[dict[str, Any]] = []
    for a in attempts:
        if a.get("conclusion") != "cancelled" or a.get("event") != "pull_request" or a.get("head_branch") == "main":
            continue
        key = f"{a['id']}/{a['run_attempt']}"
        jobs, jerr = gh.get_list(f"repos/{repo}/actions/runs/{a['id']}/attempts/{a['run_attempt']}/jobs", key="jobs")
        if jerr is not None or jobs is None:
            row["not_reached"].append({"id": key, "reason": f"jobs: {jerr}"})
            errors.append(f"attempt {key} jobs: {jerr}")
            continue
        cj = sorted(
            (j for j in jobs if j.get("conclusion") == "cancelled" and j.get("completed_at")),
            key=lambda j: j["completed_at"],
        )
        first: list[str] = []
        last: list[str] | None = None
        if cj:
            ann1, a1err = gh.get_json(f"repos/{repo}/check-runs/{cj[0]['id']}/annotations")
            if a1err is not None or not isinstance(ann1, list):
                row["not_reached"].append({"id": key, "reason": f"annotations first: {a1err}"})
                errors.append(f"annotations {cj[0]['id']}: {a1err}")
                continue
            first = [str(x.get("message") or "") for x in ann1 if isinstance(x, dict)]
            if livehead.canceller(first) == "timeout" and len(cj) > 1:
                ann2, a2err = gh.get_json(f"repos/{repo}/check-runs/{cj[-1]['id']}/annotations")
                if a2err is not None or not isinstance(ann2, list):
                    row["not_reached"].append({"id": key, "reason": f"annotations last: {a2err}"})
                    errors.append(f"annotations {cj[-1]['id']}: {a2err}")
                    continue
                last = [str(x.get("message") or "") for x in ann2 if isinstance(x, dict)]
        attr = livehead.attribute(first, last)
        cancellers[key] = attr
        canceller_records.append({"key": key, "first": first, "last": last, "by": attr})

    classified = livehead.classify(attempts, cancellers)
    in_cls = [r for r in classified if livehead.in_class(r)]
    row["universe"] = len(attempts)
    row["examined"] = sum(r["by"] != "unread" for r in classified)
    row["unattributed_live_count"] = sum(r["live"] and r["by"] == "unattributed" for r in classified)
    row["attempts"] = attempts
    row["cancellers"] = canceller_records
    row["items"] = classified
    row["class_count"] = len(in_cls)
    row["class_minutes_lost"] = round(sum(float(r["minutes"]) for r in in_cls), 1)
    row["null_control_head_class"] = sum(livehead.in_class(dict(r, live=False)) for r in classified)
    row["null_control_bot_class"] = sum(livehead.in_class(dict(r, by=f"@{livehead.BOT}")) for r in classified)
    return row, errors


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".d14-gh-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def exit_code(report: dict[str, Any]) -> int:
    """1 when anything was unread, whether or not the collector also called it an error."""
    return int(bool(report["errors"]) or any(r.get("not_reached") for r in report["rows"].values()))


def build_report(gh: GhReader, git: GitReader, repo: str, since: str, until: str,
                 base_ref: str, ref_mode: str = "all",
                 selected: tuple[str, ...] = ALL_ROWS,
                 max_prs: int | None = None,
                 generated_at: str | None = None) -> dict[str, Any]:
    since_dt = parse_iso(since)
    until_dt = parse_iso(until)
    if since_dt >= until_dt:
        raise ValueError(f"--since ({since}) must be strictly before --until ({until})")
    rc, out, err = git.call("rev-parse", "--verify", f"{base_ref}^{{commit}}")
    if rc != 0:
        raise ValueError(f"cannot resolve --base-ref {base_ref!r}: {err.strip()}")
    base_sha = out.strip()
    rows: dict[str, Any] = {}
    errors: list[str] = []
    pr_needed = any(r in selected for r in PR_WINDOW_ROWS)
    prs: list[dict[str, Any]] = []
    pr_threads: dict[int, dict[str, Any]] = {}
    window_cut: str | None = None
    if pr_needed:
        prs, pr_threads, pr_errs, window_cut = collect_pr_window(gh, repo, since_dt, max_prs=max_prs)
        errors.extend(f"pr-window: {e}" for e in pr_errs)
    for name in selected:
        if name == "N-postreview-merge-red":
            row, errs = collect_postreview_merge_red(gh, git, repo, since, until, base_ref, ref_mode)
        elif name == "N-approval-rebuy":
            row, errs = collect_approval_rebuy(git, prs, pr_threads, since_dt, until_dt)
        elif name == "N-gate-yield":
            row, errs = collect_gate_yield(prs, pr_threads, since_dt, until_dt)
        elif name == "N-p2b-assembly-reader":
            row, errs = collect_p2b_assembly_reader(gh, repo, since, until)
        elif name == "N-dispatch-overreach":
            row, errs = collect_dispatch_overreach(gh, repo, since, until)
        elif name == "N-orphaned-handoff":
            row, errs = collect_orphaned_handoff(gh, git, repo, until_dt)
        elif name == "N-livehead-operator-cancel":
            row, errs = collect_livehead_cancels(gh, repo, since, until)
        else:
            raise ValueError(f"unknown row: {name!r}")
        if window_cut and name in PR_WINDOW_ROWS:
            row["not_reached"].append({"id": "pulls-window", "reason": window_cut})
        rows[name] = row
        errors.extend(f"{name}: {e}" for e in errs)
    return {
        "schema": SCHEMA,
        "repo": repo,
        "generated_at": generated_at or fmt_iso(datetime.now(timezone.utc)),
        "window": {"since": fmt_iso(since_dt), "until": fmt_iso(until_dt),
                   "base_ref": base_ref, "base_sha": base_sha},
        "rows": rows,
        "errors": errors,
    }


def _make_stub_gh(routes: dict[str, Any], calls: list[list[str]] | None = None):
    def run(argv, **kw):
        if calls is not None:
            calls.append(list(argv))
        assert argv[:2] == ["gh", "api"], f"unexpected command: {argv}"
        path = argv[2]
        if path not in routes:
            return subprocess.CompletedProcess(argv, 1, "", f"gh: Not Found (HTTP 404) {path}")
        val = routes[path]
        if callable(val):
            return val(argv)
        if isinstance(val, tuple):
            rc, stdout, stderr = val
            return subprocess.CompletedProcess(argv, rc, stdout, stderr)
        return subprocess.CompletedProcess(argv, 0, json.dumps(val), "")
    return run


def _git_init_fixture(root: Path, note: str = "") -> dict[str, str]:
    """Create a real local git repository exercising recarry, patch-id and orphan arms."""
    tg = _load_module("hpo_throwaway_git", _ROOT / "tests" / "throwaway_git.py")
    env = tg.throwaway_git_init(root, "-q", "-b", "main")

    def g(*args: str, date: str = "2026-12-20T10:00:00Z") -> str:
        e = {**env, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        p = subprocess.run(["git", *args], cwd=root, env=e, capture_output=True, text=True, check=True)
        return p.stdout.strip()
    (root / "a.txt").write_text(f"base{note}\n", encoding="utf-8")
    g("add", "a.txt")
    g("commit", "-q", "-m", "base")
    base_sha = g("rev-parse", "HEAD")

    # Branch for N-approval-rebuy: rev1 (adds x), then rebase onto main2 -> rev2 (same patch-id),
    # then rev3 (adds y -> different patch-id), merged into main as merge_rebuy.
    g("checkout", "-q", "-b", "feat/rebuy")
    (root / "b.txt").write_text("feature-x\n", encoding="utf-8")
    g("add", "b.txt")
    g("commit", "-q", "-m", "feat x", date="2026-12-20T10:05:00Z")
    rev1 = g("rev-parse", "HEAD")

    g("checkout", "-q", "main")
    (root / "m.txt").write_text("main-advance\n", encoding="utf-8")
    g("add", "m.txt")
    g("commit", "-q", "-m", "main advance", date="2026-12-20T10:10:00Z")
    main2 = g("rev-parse", "HEAD")

    # Diff-identical recarry of rev1 on top of main2.
    g("checkout", "-q", "-b", "feat/rebuy-v2", main2)
    (root / "b.txt").write_text("feature-x\n", encoding="utf-8")
    g("add", "b.txt")
    g("commit", "-q", "-m", "feat x recarried", date="2026-12-20T10:15:00Z")
    rev2 = g("rev-parse", "HEAD")

    # Changed revision (different patch-id from rev1; branched from rev2 so merge is clean).
    g("checkout", "-q", "-b", "feat/changed", rev2)
    (root / "b.txt").write_text("feature-x\nfeature-y\n", encoding="utf-8")
    g("add", "b.txt")
    g("commit", "-q", "-m", "feat x and y", date="2026-12-20T10:20:00Z")
    rev3 = g("rev-parse", "HEAD")

    # Merge feat/rebuy-v2 into main (no-ff).
    g("checkout", "-q", "main")
    g("merge", "-q", "--no-ff", rev2, "-m", "Merge pull request #10 from tvofi/feat/rebuy-v2",
      date="2026-12-20T10:30:00Z")
    merge_pr10 = g("rev-parse", "HEAD")

    # Merge feat/changed into main (no-ff) as PR #11 (null control: changed patch-id).
    g("merge", "-q", "--no-ff", rev3, "-m", "Merge pull request #11 from tvofi/feat/changed",
      date="2026-12-20T10:35:00Z")
    merge_pr11 = g("rev-parse", "HEAD")
    g("update-ref", "refs/remotes/origin/main", "HEAD")

    # Recarry merge commit for N-postreview-merge-red (green parent1 -> red merge).
    g("checkout", "-q", "-b", "fix/recarry1", base_sha)
    (root / "r1.txt").write_text("recarry-1\n", encoding="utf-8")
    g("add", "r1.txt")
    g("commit", "-q", "-m", "recarry1 work", date="2026-12-20T10:06:00Z")
    recarry_red_p1 = g("rev-parse", "HEAD")
    g("merge", "-q", "--no-ff", "refs/remotes/origin/main",
      "-m", f"{RECARRY_SUBJECT_PREFIX}fix/recarry1", date="2026-12-20T11:00:00Z")
    recarry_red = g("rev-parse", "HEAD")

    # Second recarry merge commit (null control: inherited failure -> not newly reddened).
    g("checkout", "-q", "-b", "fix/recarry2", main2)
    (root / "r2.txt").write_text("recarry-2\n", encoding="utf-8")
    g("add", "r2.txt")
    g("commit", "-q", "-m", "recarry2 work", date="2026-12-20T10:16:00Z")
    recarry_clean_p1 = g("rev-parse", "HEAD")
    g("merge", "-q", "--no-ff", "refs/remotes/origin/main",
      "-m", f"{RECARRY_SUBJECT_PREFIX}fix/recarry2", date="2026-12-20T11:10:00Z")
    recarry_clean = g("rev-parse", "HEAD")

    def branch_commit(branch: str, start: str, date: str) -> str:
        g("checkout", "-q", "-b", branch, start)
        name = branch.replace("/", "-")
        (root / f"{name}.txt").write_text(f"{name}\n", encoding="utf-8")
        g("add", f"{name}.txt")
        g("commit", "-q", "-m", f"{name} work", date=date)
        return g("rev-parse", "HEAD")

    # Recarries whose readings are incomplete: no run at the parent, no run of the reddened check at the
    # parent, no run at the merge; and a one-parent commit carrying the subject, which is no recarry.
    unread: dict[str, str] = {}
    for name in ("noparent", "partial", "nomerge"):
        unread[f"{name}_p1"] = branch_commit(f"fix/{name}", main2, "2026-12-20T10:17:00Z")
        g("merge", "-q", "--no-ff", "refs/remotes/origin/main",
          "-m", f"{RECARRY_SUBJECT_PREFIX}fix/{name}", date="2026-12-20T11:20:00Z")
        unread[name] = g("rev-parse", "HEAD")
    g("commit", "-q", "--allow-empty", "-m", f"{RECARRY_SUBJECT_PREFIX}fix/squashed", date="2026-12-20T11:30:00Z")

    # Unmerged handoff commits for N-orphaned-handoff.
    orphan_sha = branch_commit("handoff/orphan", main2, "2026-12-19T12:00:00Z")
    hasopen_sha = branch_commit("handoff/hasopen", main2, "2026-12-20T09:00:00Z")
    hasclosed_sha = branch_commit("handoff/hasclosed", main2, "2026-12-20T08:00:00Z")
    unread["inside_sha"] = branch_commit("handoff/inside", main2, "2026-12-20T07:00:00Z")
    unread["live_head"] = branch_commit("fix/live", unread["inside_sha"], "2026-12-20T07:30:00Z")
    unread["behind_head"] = branch_commit("fix/behind", main2, "2026-12-20T07:00:00Z")
    unread["behind_sha"] = branch_commit("handoff/behind", unread["behind_head"], "2026-12-20T07:30:00Z")
    unread["diverged_sha"] = branch_commit("handoff/diverged", main2, "2026-12-20T07:30:00Z")
    unread["late_sha"] = branch_commit("handoff/late", main2, "2026-12-20T09:00:00Z")
    unread["young_sha"] = branch_commit("handoff/young", main2, "2026-12-20T10:00:01Z")
    unread["aged_sha"] = branch_commit("handoff/aged", main2, "2026-12-20T10:00:00Z")
    unread["future_sha"] = branch_commit("handoff/future", main2, "2026-12-20T12:00:01Z")

    g("checkout", "-q", "main")
    return {
        "base": base_sha, "rev1": rev1, "main2": main2, "rev2": rev2, "rev3": rev3,
        "merge_pr10": merge_pr10, "merge_pr11": merge_pr11,
        "recarry_red": recarry_red, "recarry_red_p1": recarry_red_p1,
        "recarry_clean": recarry_clean, "recarry_clean_p1": recarry_clean_p1,
        "orphan_sha": orphan_sha, "hasopen_sha": hasopen_sha, "hasclosed_sha": hasclosed_sha,
        **unread,
    }


def self_test() -> int:
    passed = failed = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"FAIL {name}" + (f": {detail}" if detail else ""))

    with tempfile.TemporaryDirectory() as tmp:
        repo_dir = Path(tmp) / "repo"
        repo_dir.mkdir()
        shas = _git_init_fixture(repo_dir)
        since = "2026-12-20T00:00:00Z"
        until = "2026-12-20T12:00:00Z"
        repo = "tvofi/heatpump_optimizer"
        a40 = "a" * 40
        b40 = "b" * 40
        missing40 = "9" * 40
        unowed = ("audit-r12-find-x", "audit-r12-plan-late", "prepr-r12-x")
        owed_near = ("audit-r11-land-x", "r10-prepr-cap", "audit-r10-roster-land-2", "audit-r11-register")
        ls_remote_out = "\n".join([
            f"{shas['merge_pr11']}\trefs/heads/main",
            *(f"{shas[t + '_sha']}\trefs/heads/handoff/{t}\n{'6' * 40}\trefs/heads/handoff-body/{t}"
              for t in ("inside", "behind", "diverged", "late", "young", "aged", "future")),
            f"{shas['rev2']}\trefs/heads/handoff/anc",
            f"{'1' * 40}\trefs/heads/handoff-body/anc",
            f"{shas['orphan_sha']}\trefs/heads/handoff/orphan",
            f"{'2' * 40}\trefs/heads/handoff-body/orphan",
            f"{shas['hasopen_sha']}\trefs/heads/handoff/hasopen",
            f"{'3' * 40}\trefs/heads/handoff-body/hasopen",
            f"{shas['hasclosed_sha']}\trefs/heads/handoff/hasclosed",
            f"{'4' * 40}\trefs/heads/handoff-body/hasclosed",
            f"{shas['orphan_sha']}\trefs/heads/handoff/nobody",
            *(f"{shas['orphan_sha']}\trefs/heads/handoff/{t}\n{'7' * 40}\trefs/heads/handoff-body/{t}"
              for t in (*unowed, *owed_near, "att-r2", "early-r2")),
            f"{missing40}\trefs/heads/handoff/missingcommit",
            f"{'5' * 40}\trefs/heads/handoff-body/missingcommit",
        ]) + "\n"

        def git_run(argv, **kw):
            if argv[:2] == ["git", "ls-remote"]:
                return subprocess.CompletedProcess(argv, 0, ls_remote_out, "")
            return subprocess.run(argv, **kw)

        def push_steps(record: str, report: str, routing: str) -> list[dict[str, str]]:
            return [{"name": n, "conclusion": c} for n, c in (
                ("Record the killed sites on main", record), ("Report whether the slice reached main", report),
                ("Grade the survivor routing on main", routing))]
        # The recording step stays green on a refused push; the routing grade runs after the push.
        push_refused = push_steps("success", "failure", "success")
        routing_red = push_steps("success", "success", "failure")
        # The graded name bare, as the CI umbrella publishes it, and as a caller's name, which it is not.
        graded_names = ("nightly-status", "tests / nightly-status", "nightly-status / closures")
        routes: dict[str, Any] = {
            # N-postreview-merge-red: paginated check-runs across 2 pages on recarry_red.
            f"repos/{repo}/commits/{shas['recarry_red']}/check-runs?per_page=100&page=1": {
                "total_count": 103,
                "check_runs": [{"id": 1, "name": "pr-contract", "status": "completed",
                                "conclusion": "failure", "started_at": "2026-12-20T11:01:00Z",
                                "completed_at": "2026-12-20T11:02:00Z"}] * 100,
            },
            f"repos/{repo}/commits/{shas['recarry_red']}/check-runs?per_page=100&page=2": {
                "total_count": 103,
                "check_runs": [{"id": 2, "name": name, "status": "completed",
                                "conclusion": "failure", "started_at": "2026-12-20T11:01:00Z",
                                "completed_at": "2026-12-20T11:03:00Z"} for name in graded_names],
            },
            f"repos/{repo}/commits/{shas['recarry_red_p1']}/check-runs?per_page=100&page=1": {
                "total_count": 4,
                "check_runs": [{"id": n, "name": name, "status": "completed",
                                "conclusion": "success", "started_at": "2026-12-20T10:06:00Z",
                                "completed_at": "2026-12-20T10:07:00Z"}
                               for n, name in enumerate(("pr-contract", *graded_names))],
            },
            f"repos/{repo}/commits/{shas['recarry_clean']}/check-runs?per_page=100&page=1": {
                "total_count": 2,
                "check_runs": [{"id": n, "name": name, "status": "completed",
                                "conclusion": "failure", "started_at": "2026-12-20T11:11:00Z",
                                "completed_at": "2026-12-20T11:12:00Z"}
                               for n, name in ((4, "pr-contract"), (8, "tests / nightly-status"))],
            },
            f"repos/{repo}/commits/{shas['recarry_clean_p1']}/check-runs?per_page=100&page=1": {
                "total_count": 1,
                "check_runs": [{"id": 5, "name": "pr-contract", "status": "completed",
                                "conclusion": "failure", "started_at": "2026-12-20T10:16:00Z",
                                "completed_at": "2026-12-20T10:17:00Z"}],
            },
            **{f"repos/{repo}/commits/{shas[k]}/check-runs?per_page=100&page=1": {
                "total_count": len(runs),
                "check_runs": [{"id": n, "name": name, "status": "completed" if concl else "in_progress",
                                "conclusion": concl} for n, (name, concl) in enumerate(runs)],
            } for k, runs in {
                "noparent": [("pr-contract", "failure")], "noparent_p1": [],
                "partial": [("pr-contract", "failure"), ("mutation", "failure"), ("closures", "failure"),
                            ("typing", "failure"), ("fast", None)],
                "partial_p1": [("pr-contract", "success"), ("mutation", "cancelled"), ("typing", None)],
                "nomerge": [], "nomerge_p1": [("pr-contract", "success")],
            }.items()},
            # Shared PR window (PR #10 merged rebuy, PR #11 merged changed, PR #12 open).
            f"repos/{repo}/pulls?state=all&sort=updated&direction=desc&per_page=100&page=1": [
                {"number": 10, "state": "closed", "merged_at": "2026-12-20T10:30:00Z",
                 "updated_at": "2026-12-20T10:31:00Z", "merge_commit_sha": shas["merge_pr10"],
                 "head": {"ref": "feat/rebuy-v2", "sha": shas["rev2"]}},
                {"number": 11, "state": "closed", "merged_at": "2026-12-20T10:35:00Z",
                 "updated_at": "2026-12-20T10:36:00Z", "merge_commit_sha": shas["merge_pr11"],
                 "head": {"ref": "feat/changed", "sha": shas["rev3"]}},
                {"number": 12, "state": "open", "merged_at": None,
                 "updated_at": "2026-12-20T10:40:00Z", "merge_commit_sha": None,
                 "head": {"ref": "fix/hasopen", "sha": shas["hasopen_sha"]}},
                {"number": 9, "state": "closed", "merged_at": "2026-12-18T10:00:00Z",
                 "updated_at": "2026-12-18T10:00:00Z", "merge_commit_sha": shas["base"],
                 "head": {"ref": "old", "sha": shas["base"]}},
            ],
            f"repos/{repo}/pulls/10/reviews?per_page=100&page=1": [
                {"id": 101, "user": {"login": "rev"}, "state": "COMMENTED",
                 "submitted_at": "2026-12-20T10:08:00Z", "commit_id": shas["rev1"],
                 "body": f"Fix review: merge {shas['rev1']}\n\ndetails"},
                {"id": 102, "user": {"login": "rev"}, "state": "COMMENTED",
                 "submitted_at": "2026-12-20T10:22:00Z", "commit_id": shas["rev2"],
                 "body": f"Fix review: merge {shas['rev2']}\n\nre-reviewed"},
            ],
            f"repos/{repo}/issues/10/comments?per_page=100&page=1": [
                {"id": 201, "user": {"login": "rev"}, "created_at": "2026-12-20T10:25:00Z",
                 "body": f"Fix review: blocked {a40} root-cause-unanswered: missing\nmore"},
                {"id": 202, "user": {"login": "rev"}, "created_at": "2026-12-20T10:26:00Z",
                 "body": f"Fix review: PASS -- merge {b40}"},
                {"id": 203, "user": {"login": "rev"}, "created_at": "2026-12-19T10:00:00Z",
                 "body": f"Fix review: blocked {a40} harness: outside window"},
            ],
            f"repos/{repo}/pulls/11/reviews?per_page=100&page=1": [
                {"id": 111, "user": {"login": "rev"}, "state": "COMMENTED",
                 "submitted_at": "2026-12-20T10:21:00Z", "commit_id": shas["rev1"],
                 "body": f"Fix review: merge {shas['rev1']}"},
                {"id": 112, "user": {"login": "rev"}, "state": "COMMENTED",
                 "submitted_at": "2026-12-20T10:29:00Z", "commit_id": shas["rev3"],
                 "body": f"Fix review: merge {shas['rev3']}"},
            ],
            f"repos/{repo}/issues/11/comments?per_page=100&page=1": [],
            f"repos/{repo}/pulls/12/reviews?per_page=100&page=1": [
                {"id": 121, "user": {"login": "rev"}, "state": "COMMENTED",
                 "submitted_at": "2026-12-20T10:39:00Z", "commit_id": missing40,
                 "body": f"Fix review: blocked {missing40} harness: open pr"},
            ],
            f"repos/{repo}/issues/12/comments?per_page=100&page=1": [],
            # N-p2b-assembly-reader (two 6-hour slices in 00:00..12:00).
            f"repos/{repo}/actions/workflows/ci.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1,
                "workflow_runs": [{"id": 301, "name": "CI code pr=- base=- sha=abc",
                                   "display_title": "CI code pr=- base=- sha=abc",
                                   "path": ".github/workflows/ci.yml", "head_sha": shas["main2"],
                                   "status": "completed", "conclusion": "success", "run_attempt": 1,
                                   "created_at": "2026-12-20T01:00:00Z",
                                   "run_started_at": "2026-12-20T01:00:00Z",
                                   "updated_at": "2026-12-20T01:05:00Z"}],
            },
            f"repos/{repo}/actions/workflows/ci.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/workflows/tests.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1,
                "workflow_runs": [{"id": 302, "name": "Tests", "display_title": "Tests",
                                   "path": ".github/workflows/tests.yml", "head_sha": shas["main2"],
                                   "status": "completed", "conclusion": "success", "run_attempt": 1,
                                   "created_at": "2026-12-20T01:10:00Z",
                                   "run_started_at": "2026-12-20T01:10:00Z",
                                   "updated_at": "2026-12-20T01:12:00Z"}],
            },
            f"repos/{repo}/actions/workflows/tests.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            # N-dispatch-overreach.
            f"repos/{repo}/actions/runs?event=workflow_dispatch&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1,
                "workflow_runs": [{"id": 401, "name": "Nightly", "display_title": "Nightly",
                                   "path": ".github/workflows/nightly.yml", "head_branch": "main",
                                   "head_sha": shas["main2"], "event": "workflow_dispatch",
                                   "status": "completed", "conclusion": "failure",
                                   "created_at": "2026-12-20T02:00:00Z"}],
            },
            f"repos/{repo}/actions/runs?event=workflow_dispatch&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/runs/401/jobs?filter=latest&per_page=100&page=1": {
                "total_count": 2,
                "jobs": [
                    {"id": 4011, "name": "mutation-ledger (1/4)", "conclusion": "success",
                     "started_at": "2026-12-20T02:00:00Z", "completed_at": "2026-12-20T02:10:00Z"},
                    {"id": 4012, "name": "mutation-ledger-push", "conclusion": "failure", "steps": push_refused,
                     "started_at": "2026-12-20T02:10:00Z", "completed_at": "2026-12-20T02:11:00Z"},
                ],
            },
            # N-orphaned-handoff.
            f"repos/{repo}/pulls?state=open&per_page=100&page=1": [
                {"number": 12, "state": "open", "head": {"ref": "fix/hasopen", "sha": shas["hasopen_sha"]}},
                {"number": 13, "state": "open", "head": {"ref": "fix/live", "sha": shas["live_head"]}},
                {"number": 14, "state": "open", "head": {"ref": "fix/behind", "sha": shas["behind_head"]}},
                {"number": 15, "state": "open", "head": {"ref": "fix/diverged-pr", "sha": shas["behind_head"]}},
            ],
            **{f"repos/{repo}/pulls?state=all&head=tvofi:fix/{t}{sfx}&per_page=100&page=1": []
               for t in ("behind", "diverged", "young", "aged", "future", *owed_near, "att-r2", "early-r2", "att", "early")
               for sfx in ("", "-pr")},
            # The attempts' tips were committed 2026-12-19T12:00:00Z: one base merged at that second, one before it.
            **{f"repos/{repo}/pulls?state=all&head=tvofi:fix/{t}-pr&per_page=100&page=1": [
                {"number": n, "state": "closed", "merged_at": at, "closed_at": at, "head": {"ref": f"fix/{t}-pr"}}]
               for n, t, at in ((96, "att", "2026-12-19T12:00:00Z"), (97, "early", "2026-12-19T11:59:59Z"))},
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/behind&per_page=100&page=1": [
                {"number": 14, "state": "open", "merged_at": None, "closed_at": None, "head": {"ref": "fix/behind"}}],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/late&per_page=100&page=1": [
                {"number": 98, "state": "closed", "merged_at": "2026-12-20T08:59:59Z",
                 "closed_at": "2026-12-20T08:59:59Z", "head": {"ref": "fix/late"}},
            ],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/late-pr&per_page=100&page=1": [],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/orphan&per_page=100&page=1": [],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/orphan-pr&per_page=100&page=1": [],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/hasclosed&per_page=100&page=1": [],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/hasclosed-pr&per_page=100&page=1": [
                {"number": 99, "state": "closed", "merged_at": None,
                 "closed_at": "2026-12-20T08:00:00Z", "head": {"ref": "fix/hasclosed-pr"}},
            ],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/missingcommit&per_page=100&page=1": [],
            f"repos/{repo}/pulls?state=all&head=tvofi:fix/missingcommit-pr&per_page=100&page=1": [],
            # N-livehead-operator-cancel.
            f"repos/{repo}/actions/workflows/ci.yml/runs?per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 2,
                "workflow_runs": [
                    {"id": 501, "run_attempt": 2, "event": "pull_request", "status": "completed",
                     "conclusion": "success", "head_branch": "fix/a", "head_sha": a40,
                     "created_at": "2026-12-20T03:00:00Z", "run_started_at": "2026-12-20T03:11:00Z",
                     "updated_at": "2026-12-20T03:20:00Z", "display_title": "CI code pr=1"},
                    {"id": 502, "run_attempt": 1, "event": "pull_request", "status": "completed",
                     "conclusion": "cancelled", "head_branch": "fix/b", "head_sha": b40,
                     "created_at": "2026-12-20T03:05:00Z", "run_started_at": "2026-12-20T03:05:00Z",
                     "updated_at": "2026-12-20T03:15:00Z", "display_title": "CI code pr=2"},
                ],
            },
            f"repos/{repo}/actions/workflows/ci.yml/runs?per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/runs/501/attempts/1": {
                "id": 501, "run_attempt": 1, "event": "pull_request", "status": "completed",
                "conclusion": "cancelled", "head_branch": "fix/a", "head_sha": a40,
                "created_at": "2026-12-20T03:00:00Z", "run_started_at": "2026-12-20T03:00:00Z",
                "updated_at": "2026-12-20T03:10:00Z", "display_title": "CI code pr=1",
            },
            f"repos/{repo}/actions/runs/501/attempts/1/jobs?per_page=100&page=1": {
                "total_count": 1,
                "jobs": [{"id": 5011, "conclusion": "cancelled", "completed_at": "2026-12-20T03:10:00Z"}],
            },
            f"repos/{repo}/check-runs/5011/annotations": [
                {"message": "The run was canceled by @owner."},
            ],
            f"repos/{repo}/actions/runs/502/attempts/1/jobs?per_page=100&page=1": {
                "total_count": 2,
                "jobs": [
                    {"id": 5021, "conclusion": "cancelled", "completed_at": "2026-12-20T03:14:00Z"},
                    {"id": 5022, "conclusion": "cancelled", "completed_at": "2026-12-20T03:15:00Z"},
                ],
            },
            f"repos/{repo}/check-runs/5021/annotations": [
                {"message": "The job has exceeded the maximum execution time of 30m0s"},
            ],
            f"repos/{repo}/check-runs/5022/annotations": [
                {"message": "The run was canceled by @github-actions[bot]."},
            ],
        }

        calls: list[list[str]] = []
        gh = GhReader(run=_make_stub_gh(routes, calls), sleep=lambda _s: None)
        git = GitReader(repo_dir, run=git_run)
        report = build_report(gh, git, repo, since, until, "origin/main",
                              ref_mode="all", generated_at="2026-12-20T12:00:00Z")

        check("schema and 7 rows", report["schema"] == SCHEMA and tuple(report["rows"]) == ALL_ROWS,
              str(list(report["rows"])))
        check("zero errors on healthy fixture", report["errors"] == [], str(report["errors"]))

        # 1. N-postreview-merge-red.
        r1 = report["rows"]["N-postreview-merge-red"]
        by_sha = {item["merge_sha"]: item for item in r1["items"]}
        check("postreview: universe is the 5 two-parent recarries, examined the 3 read at both ends",
              r1["universe"] == 5 and r1["examined"] == 3 and set(by_sha) == {
                  shas[k] for k in ("recarry_red", "recarry_clean", "noparent", "partial", "nomerge")},
              str(r1))
        check("postreview: paginated check-runs joined and nightly-status separated",
              by_sha.get(shas["recarry_red"], {}).get("reddened_by_merge")
              == ["nightly-status", "nightly-status / closures", "pr-contract", "tests / nightly-status"]
              and by_sha.get(shas["recarry_red"], {}).get("reddened_non_main") == ["nightly-status / closures", "pr-contract"],
              str(by_sha.get(shas["recarry_red"])))
        check("postreview null: inherited parent failure not counted as reddened",
              by_sha.get(shas["recarry_clean"], {}).get("reddened_by_merge") == [],
              str(by_sha.get(shas["recarry_clean"])))

        def post(key: str) -> dict[str, Any]:
            return by_sha.get(shas[key], {})
        check("postreview: a parent with no run is unmeasured, never green",
              post("noparent").get("measurement") == "no_runs_at_parent1"
              and post("noparent").get("reddened_by_merge") == []
              and post("noparent").get("unproven_at_parent1") == {"pr-contract": "no_run"}, str(post("noparent")))
        check("postreview: a check cancelled, unfinished or absent at the parent is unproven, a green one is reddened",
              post("partial").get("reddened_by_merge") == ["pr-contract"]
              and post("partial").get("unproven_at_parent1") == {
                  "closures": "no_run", "mutation": "cancelled", "typing": "unfinished"}
              and post("partial").get("merge_unfinished") == ["fast"], str(post("partial")))
        check("postreview: a main-graded check unproven at the parent under its published name is not counted non-main",
              post("recarry_clean").get("unproven_at_parent1") == {"tests / nightly-status": "no_run"}
              and r1.get("unproven_non_main_count") == 2, str(post("recarry_clean")))
        check("postreview: a merge with no run is unmeasured",
              post("nomerge").get("measurement") == "no_runs_at_merge", str(post("nomerge")))
        check("postreview: counts hold only the proven merges, and unmeasured ones have their own",
              (r1.get("reddened_merge_count"), r1.get("reddened_non_main_count"), r1.get("unmeasured_count"),
               r1.get("unproven_non_main_count")) == (2, 2, 2, 2),
              str({k: v for k, v in r1.items() if k != "items"}))

        # 2. N-approval-rebuy.
        r2 = report["rows"]["N-approval-rebuy"]
        by_pr = {item["pr"]: item for item in r2["items"]}
        check("rebuy: only merged PRs (10, 11) in row",
              set(by_pr) == {10, 11} and r2["universe"] == 2 and r2["examined"] == 2, str(r2))
        check("rebuy: diff-identical rev1->rev2 detected as 1 rebuy",
              by_pr.get(10, {}).get("unchanged_rebuy_verdicts") == 1
              and by_pr.get(10, {}).get("merged_patch_id") is not None,
              str(by_pr.get(10)))
        check("rebuy null: changed rev1->rev3 has 0 rebuys",
              by_pr.get(11, {}).get("unchanged_rebuy_verdicts") == 0,
              str(by_pr.get(11)))

        check("rebuy: the verdict on the merged diff matches it, the one on another diff does not",
              [v["matches_merged_patch_id"] for v in by_pr.get(11, {}).get("verdicts", [])] == [False, True]
              and [v["matches_merged_patch_id"] for v in by_pr.get(10, {}).get("verdicts", [])] == [None, True, True, None],
              str(r2))

        # 3. N-gate-yield.
        r3 = report["rows"]["N-gate-yield"]
        check("gate-yield: blocked verdicts across comments+reviews in window",
              r3.get("blocked_counts") == {"harness": 1, "root-cause-unanswered": 1}
              and r3.get("blocked_total") == 2,
              str(r3))
        check("gate-yield: out-of-grammar verdict separated, outside-window excluded",
              len(r3.get("out_of_grammar_verdicts", [])) == 1
              and len(r3.get("verdicts", [])) == 6,
              str(r3))
        pr10_calls = [c for c in calls if c[2].startswith(f"repos/{repo}/pulls/10/reviews")]
        check("shared PR window reads PR reviews once across rebuy and gate-yield",
              len(pr10_calls) == 1, str(pr10_calls))

        # 4. N-p2b-assembly-reader.
        r4 = report["rows"]["N-p2b-assembly-reader"]
        check("p2b: flags ci.yml run-name mismatch and keeps tests.yml clean",
              r4["universe"] == 4 and r4["examined"] == 4 and len(r4["items"]) == 2
              and r4.get("name_mismatch_count") == 1
              and any(i["name_mismatch"] and i["workflow_file"] == "ci.yml" for i in r4["items"])
              and any(not i["name_mismatch"] and i["workflow_file"] == "tests.yml" for i in r4["items"]),
              str(r4))

        # 5. N-dispatch-overreach.
        r5 = report["rows"]["N-dispatch-overreach"]
        check("dispatch: reuses minutes/lane and computes lost ledger minutes",
              r5["examined"] == 1 and r5.get("total_runner_min") == 11.0
              and r5.get("lost_ledger_min") == 10.0,
              str(r5))

        pushes = {"refused": ("failure", push_refused), "routing red": ("failure", routing_red),
                  "green": ("success", push_steps("success", "success", "success")), "no steps": ("cancelled", [])}
        check("dispatch: the slice landed as its report step says, whatever the job concluded; no such step is unknown",
              {k: flush_dispatch.landed({"conclusion": c, "steps": st}) for k, (c, st) in pushes.items()}
              == {"refused": False, "routing red": True, "green": True, "no steps": None}
              and flush_dispatch.landed({}) is None)
        jobs_401 = f"repos/{repo}/actions/runs/401/jobs?filter=latest&per_page=100&page=1"

        def dispatch_row(jobs: list[dict[str, Any]]) -> tuple[Any, ...]:
            row = build_report(GhReader(run=_make_stub_gh({**routes, jobs_401: {"total_count": len(jobs), "jobs": jobs}}),
                                        sleep=lambda _s: None), git, repo, since, until, "origin/main",
                               selected=("N-dispatch-overreach",))["rows"]["N-dispatch-overreach"]
            return row["items"][0]["lost_ledger_min"], row["lost_ledger_min"], row.get("unknown_landing_count")
        shard, push_job = routes[jobs_401]["jobs"]
        check("dispatch: a refused push loses its shards' minutes, a landed one none, an unread one is unknown and counted",
              {k: dispatch_row([shard, {**push_job, "conclusion": c, "steps": st}]) for k, (c, st) in pushes.items()}
              == {"refused": (10.0, 10.0, 0), "routing red": (0.0, 0.0, 0), "green": (0.0, 0.0, 0), "no steps": (None, 0.0, 1)}
              and dispatch_row([{**shard, "conclusion": "failure"}]) == (0.0, 0.0, 0))
        real_get = flush_dispatch.get
        try:
            sibling = {}
            for k, (c, st) in pushes.items():
                jobs = [shard, {**push_job, "conclusion": c, "steps": st}]
                flush_dispatch.get = lambda url: ({"jobs": jobs, "total_count": 2} if "/jobs?" in url else  # noqa: B023
                                                  {"event": "e", "created_at": "c", "conclusion": "x", "head_sha": "0" * 40})
                sibling[k] = flush_dispatch.measure(401)["lost"]
        finally:
            flush_dispatch.get = real_get
        check("dispatch: r10_rca_flush_dispatch.py measures the same loss",
              sibling == {"refused": 10.0, "routing red": 0.0, "green": 0.0, "no steps": None}, str(sibling))

        # 6. N-orphaned-handoff.
        r6 = report["rows"]["N-orphaned-handoff"]
        topics = {i["topic"]: i for i in r6["items"]}
        check("orphan: classifies anc/hasopen/hasclosed/nobody/orphan/missingcommit",
              topics.get("anc", {}).get("orphaned") is False
              and topics.get("anc", {}).get("reason") == "ancestor"
              and topics.get("hasopen", {}).get("orphaned") is False
              and topics.get("hasclosed", {}).get("orphaned") is False
              and topics.get("nobody", {}).get("orphaned") is False
              and topics.get("orphan", {}).get("orphaned") is True
              and topics.get("missingcommit", {}).get("orphaned") is None,
              str(topics))
        def why(topic: str) -> tuple[Any, Any, Any]:
            t = topics.get(topic, {})
            return t.get("orphaned"), t.get("reason"), t.get("repair")
        check("orphan: a tip inside an open head of another name is discharged",
              why("inside") == (False, "ancestor", None), str(topics.get("inside")))
        check("orphan: an open pull request behind or beside the tip is no discharge, and names its repair",
              why("behind") == (True, "stranded", "update") and why("diverged") == (True, "stranded", "review")
              and why("orphan") == (True, "stranded", "opener")
              and topics["behind"]["closed_prs"] == [], str([why("behind"), why("diverged"), why("orphan")]))
        check("orphan: a pull request closed before the tip was committed is no discharge, one closed at it is",
              why("late") == (True, "stranded", "opener") and why("hasclosed") == (False, "closed_pr", None),
              str([why("late"), why("hasclosed")]))
        check("orphan: the age window holds at its edge, and a tip newer than --until is unknown",
              why("young") == (False, "young", None) and why("aged") == (True, "stranded", "opener")
              and why("future") == (None, "tip_after_until", None), str([why("young"), why("aged"), why("future")]))
        check("orphan: a topic whose return is a seat or state ref owes no pull request; one beside such a family does",
              {why(t) for t in unowed} == {(False, "no_pr_owed", None)}
              and {why(t) for t in owed_near} == {(True, "stranded", "opener")}, str([why(t) for t in (*unowed, *owed_near)]))
        check("orphan: an attempt whose base merged at or after its tip is unknown under its own reason, never delivered",
              why("att-r2") == (None, "attempt_base_merged", None) and why("early-r2") == (True, "stranded", "opener"),
              str([why("att-r2"), why("early-r2")]))
        check("orphan: counts and open heads are what the items say",
              (r6["orphaned_count"], r6["unknown_count"]) == (10, 3)
              and [h["pr"] for h in r6["live_open_heads"]] == [12, 13, 14, 15],
              str({k: v for k, v in r6.items() if k != "items"}))
        lost_routes = {**routes, f"repos/{repo}/pulls?state=open&per_page=100&page=1": [
            {"number": 16, "state": "open", "head": {"ref": "fix/lost", "sha": missing40}},
            {"number": 12, "state": "open", "head": {"ref": "fix/hasopen", "sha": shas["hasopen_sha"]}},
            {"number": 13, "state": "open", "head": {"ref": "fix/live", "sha": shas["live_head"]}}]}
        lost_rep = build_report(GhReader(run=_make_stub_gh(lost_routes), sleep=lambda _s: None),
                                git, repo, since, until, "origin/main", selected=("N-orphaned-handoff",))
        lost_row = lost_rep["rows"]["N-orphaned-handoff"]
        check("orphan: an open head that cannot be fetched leaves undischarged tips unknown, and is reported",
              lost_row["orphaned_count"] == 0 and [n["id"] for n in lost_row["not_reached"]] == ["open-head:#16"]
              and {i["topic"]: i["reason"] for i in lost_row["items"]}["orphan"] == "open_head_unread"
              and {i["topic"]: i["orphaned"] for i in lost_row["items"]}["inside"] is False
              and bool(lost_rep["errors"]), str(lost_row))
        anc_queries = [c for c in calls if "head=tvofi:fix/anc" in c[2]]
        check("orphan: skips per-topic PR query for commit already in main",
              anc_queries == [], str(anc_queries))

        # 7. N-livehead-operator-cancel.
        r7 = report["rows"]["N-livehead-operator-cancel"]
        check("livehead: fetches earlier attempt 1 and finds @owner live cancel",
              r7.get("class_count") == 1
              and r7.get("null_control_head_class") == 0
              and r7.get("null_control_bot_class") == 0,
              str(r7))

        lh_by = {c["key"]: c["by"] for c in r7["cancellers"]}
        check("livehead: a timeout is attributed by the last cancelled job's annotation",
              lh_by.get("502/1") == "timeout+@github-actions[bot]", str(lh_by))
        un_routes = {**routes, f"repos/{repo}/check-runs/5011/annotations": [],
                     f"repos/{repo}/actions/runs/502/attempts/1/jobs?per_page=100&page=1": (1, "", "gh: Gone (HTTP 410)")}
        un_row = build_report(GhReader(run=_make_stub_gh(un_routes), sleep=lambda _s: None), git, repo, since, until,
                              "origin/main", selected=("N-livehead-operator-cancel",))["rows"]["N-livehead-operator-cancel"]
        check("livehead: an unattributed live cancel is counted apart, and an unread one is not examined",
              (un_row["class_count"], un_row.get("unattributed_live_count"), un_row["examined"],
               len(un_row["not_reached"])) == (0, 1, 1, 1) and r7.get("unattributed_live_count") == 0, str(un_row))

        # Fail-closed controls: CAP refusal, missing check-run, write refusal, retry, truncation.
        cap_routes = {
            f"repos/{repo}/actions/workflows/ci.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1001, "workflow_runs": [],
            },
            f"repos/{repo}/actions/workflows/ci.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/workflows/tests.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/workflows/tests.yml/runs?event=push&branch=main&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
        }
        cap_rep = build_report(GhReader(run=_make_stub_gh(cap_routes), sleep=lambda _s: None),
                               git, repo, since, until, "origin/main",
                               selected=("N-p2b-assembly-reader",))
        check("p2b refuses silent 1000-run listing cap",
              bool(cap_rep["errors"])
              and any("total_count=1001 reaches listing cap 1000" in nr["reason"]
                      for nr in cap_rep["rows"]["N-p2b-assembly-reader"]["not_reached"]),
              str(cap_rep))

        short_path = f"repos/{repo}/actions/runs?event=push"
        short_gh = GhReader(run=_make_stub_gh({
            f"{short_path}&per_page=100&page=1&created=a..b": {"total_count": 3, "workflow_runs": [{"id": 1}]},
        }), sleep=lambda _s: None)
        s_runs, s_err = _get_sliced_runs(short_gh, short_path, "a", "b")
        check("a slice shorter than its total_count is refused",
              s_runs is None and "1 of 3 runs read" in str(s_err), str(s_err))

        # Write refusal via gh_read.is_read (path + real argv flags).
        check("read-only guard refuses unsafe gh path",
              _raises_value_error(lambda: gh.get_json(f"repos/{repo}/issues/1/comments -f body=x")))
        check("read-only guard refuses POST argv",
              _raises_value_error(lambda: gh.run_read(["gh", "api", "-X", "POST", f"repos/{repo}/issues/1/comments"])))
        check("read-only guard refuses -f field argv",
              _raises_value_error(lambda: gh.run_read(["gh", "api", f"repos/{repo}/issues/1/comments", "-f", "body=x"])))

        # GhReader retry on transient 502 and immediate refusal on 404.
        seq = [
            subprocess.CompletedProcess([], 1, "", "gh: Bad Gateway (HTTP 502)"),
            subprocess.CompletedProcess([], 0, '{"ok": true}', ""),
        ]
        sleeps: list[float] = []
        retry_gh = GhReader(run=lambda argv, **kw: seq.pop(0), sleep=sleeps.append)
        rval, rerr = retry_gh.get_json("repos/o/r")
        check("GhReader retries transient 502 once with 5s settle",
              rerr is None and rval == {"ok": True} and sleeps == [5], f"{rval} {rerr} {sleeps}")
        sleeps404: list[float] = []
        n404 = 0

        def run404(argv, **kw):
            nonlocal n404
            n404 += 1
            return subprocess.CompletedProcess(argv, 1, "", "gh: Not Found (HTTP 404)")

        _, err404 = GhReader(run=run404, sleep=sleeps404.append).get_json("repos/o/r")
        check("GhReader refuses 404 after 1 attempt with no sleep",
              err404 is not None and n404 == 1 and sleeps404 == [], f"{err404} {n404} {sleeps404}")

        # GhReader.get_list refuses truncated object response.
        trunc_gh = GhReader(run=_make_stub_gh({
            "repos/o/r/check-runs?per_page=100&page=1": {"total_count": 5, "check_runs": [{"id": 1}, {"id": 2}]},
        }), sleep=lambda _s: None)
        tvals, terr = trunc_gh.get_list("repos/o/r/check-runs", key="check_runs")
        check("GhReader.get_list refuses truncated total_count",
              tvals is None and terr is not None and "truncated at 2 of 5" in terr, str(terr))

        # Latest check-run rerun overrides earlier failure.
        latest = _latest_check_runs([
            {"id": 1, "name": "ci", "conclusion": "failure", "started_at": "2026-12-20T01:00:00Z",
             "completed_at": "2026-12-20T01:02:00Z"},
            {"id": 2, "name": "ci", "conclusion": "success", "started_at": "2026-12-20T01:05:00Z",
             "completed_at": "2026-12-20T01:06:00Z"},
        ])
        check("latest check-run keeps newest conclusion per name",
              latest["ci"]["conclusion"] == "success", str(latest))

        # N-postreview-merge-red fails closed when check-runs API returns 404.
        miss_cr = build_report(GhReader(run=_make_stub_gh({}), sleep=lambda _s: None),
                               git, repo, since, until, "origin/main",
                               selected=("N-postreview-merge-red",))
        check("postreview records check-run failure in not_reached and errors",
              bool(miss_cr["errors"]) and len(miss_cr["rows"]["N-postreview-merge-red"]["not_reached"]) == 5,
              str(miss_cr))

        # N-approval-rebuy marks missing reviewed commit as commit_missing_local (never guesses).
        miss_rebuy, _ = collect_approval_rebuy(
            git,
            [{"number": 77, "merged_at": "2026-12-20T10:30:00Z", "merge_commit_sha": shas["merge_pr10"]}],
            {77: {"reviews": [{"id": 1, "submitted_at": "2026-12-20T10:20:00Z",
                               "body": f"Fix review: merge {missing40}"}], "comments": []}},
            parse_iso(since), parse_iso(until),
        )
        check("rebuy reports commit_missing_local instead of guessing patch-id",
              miss_rebuy["items"][0]["verdicts"][0]["patch_id"] is None
              and miss_rebuy["items"][0]["verdicts"][0]["patch_id_status"] == "commit_missing_local",
              str(miss_rebuy))
        gap_row, _ = collect_approval_rebuy(
            git,
            [{"number": 78, "merged_at": "2026-12-20T10:30:00Z", "merge_commit_sha": shas["merge_pr10"]}],
            {78: {"reviews": [{"id": n, "submitted_at": f"2026-12-20T10:2{n}:00Z", "body": f"Fix review: merge {sha}"}
                              for n, sha in enumerate([shas["rev1"], shas["rev1"], missing40, shas["rev2"]])],
                  "comments": []}},
            parse_iso(since), parse_iso(until),
        )
        check("rebuy: a repeat at the same head is no head move, and a gap leaves the comparison unknown",
              [v["same_patch_id_as_prev"] for v in gap_row["items"][0]["verdicts"]] == [False, False, None, None]
              and (gap_row["unchanged_rebuy_total"], gap_row.get("same_head_repeat_total"),
                   gap_row.get("unresolved_comparison_total")) == (0, 1, 2), str(gap_row))

        # A pull-request window that stopped early is named in both rows that read it.
        cut = build_report(gh, git, repo, since, until, "origin/main", max_prs=1,
                           selected=("N-approval-rebuy", "N-gate-yield"))
        check("a cut pull-request window reaches not_reached of both its rows",
              [[n["id"] for n in cut["rows"][k]["not_reached"]] for k in cut["rows"]] == [["pulls-window"]] * 2, str(cut))
        undated, _ = collect_gate_yield(
            [{"number": 79}], {79: {"reviews": [{"id": 1, "body": f"Fix review: merge {missing40}"}], "comments": []}},
            parse_iso(since), parse_iso(until))
        check("gate-yield: a verdict with no date is counted, not dropped",
              undated.get("undated_verdict_count") == 1 and undated["verdicts"] == [], str(undated))
        check("exit 1 on an unreached read even with no error, 0 on a complete report",
              exit_code({"errors": [], "rows": {"r": {"not_reached": [{"id": 1}]}}}) == 1 and exit_code(report) == 0
              and exit_code({"errors": ["e"], "rows": {}}) == 1)

        # N-dispatch-overreach null control when mutation-ledger-push succeeded.
        ok_disp_routes = {
            f"repos/{repo}/actions/runs?event=workflow_dispatch&per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1, "workflow_runs": [{"id": 402, "event": "workflow_dispatch", "status": "completed"}],
            },
            f"repos/{repo}/actions/runs?event=workflow_dispatch&per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
            f"repos/{repo}/actions/runs/402/jobs?filter=latest&per_page=100&page=1": {
                "total_count": 2,
                "jobs": [
                    {"id": 1, "name": "mutation-ledger (1/4)", "conclusion": "success",
                     "started_at": "2026-12-20T02:00:00Z", "completed_at": "2026-12-20T02:10:00Z"},
                    {"id": 2, "name": "mutation-ledger-push", "conclusion": "success", "steps": pushes["green"][1],
                     "started_at": "2026-12-20T02:10:00Z", "completed_at": "2026-12-20T02:11:00Z"},
                ],
            },
        }
        ok_disp = build_report(GhReader(run=_make_stub_gh(ok_disp_routes), sleep=lambda _s: None),
                               git, repo, since, until, "origin/main",
                               selected=("N-dispatch-overreach",))
        check("dispatch null: zero lost ledger minutes when ledger-push succeeds",
              ok_disp["rows"]["N-dispatch-overreach"]["lost_ledger_min"] == 0.0, str(ok_disp))
        live_key = next(k for k in ok_disp_routes if "/jobs?" not in k and ok_disp_routes[k]["total_count"])
        live_disp_routes = {**ok_disp_routes, live_key: {"total_count": 1, "workflow_runs": [
            {"id": 402, "event": "workflow_dispatch", "status": "in_progress"}]}}
        live_disp_routes[f"repos/{repo}/actions/runs/402/jobs?filter=latest&per_page=100&page=1"] = {
            "total_count": 1, "jobs": [{"id": 1, "name": "mutation-ledger (1/4)", "conclusion": "success",
                                        "started_at": "2026-12-20T02:00:00Z", "completed_at": "2026-12-20T02:10:00Z"}]}
        live_disp = build_report(GhReader(run=_make_stub_gh(live_disp_routes), sleep=lambda _s: None),
                                 git, repo, since, until, "origin/main",
                                 selected=("N-dispatch-overreach",))["rows"]["N-dispatch-overreach"]
        check("dispatch: an unfinished run's lost minutes are unknown, not lost",
              live_disp["lost_ledger_min"] == 0.0 and live_disp["items"][0]["lost_ledger_min"] is None
              and live_disp.get("unfinished_run_count") == 1, str(live_disp))

        # N-orphaned-handoff error and empty-refs null control.
        fail_git = GitReader(repo_dir, run=lambda argv, **kw: subprocess.CompletedProcess(argv, 128, "", "network down")
                             if argv[:2] == ["git", "ls-remote"] else subprocess.run(argv, **kw))
        fail_orph, fail_orph_errs = collect_orphaned_handoff(gh, fail_git, repo, parse_iso(until))
        check("orphan fails closed on git ls-remote failure",
              bool(fail_orph_errs) and bool(fail_orph["not_reached"]), str(fail_orph))
        empty_git = GitReader(repo_dir, run=lambda argv, **kw: subprocess.CompletedProcess(argv, 0, "", "")
                              if argv[:2] == ["git", "ls-remote"] else subprocess.run(argv, **kw))
        empty_orph, empty_orph_errs = collect_orphaned_handoff(gh, empty_git, repo, parse_iso(until))
        check("orphan null: zero refs yields zero orphans and zero errors",
              empty_orph_errs == [] and empty_orph["orphaned_count"] == 0, str(empty_orph))

        no_main = GitReader(repo_dir, run=lambda argv, **kw: subprocess.CompletedProcess(
            argv, 0, ls_remote_out.replace("refs/heads/main", "refs/heads/other"), "")
            if argv[:2] == ["git", "ls-remote"] else subprocess.run(argv, **kw))
        main_row, main_errs = collect_orphaned_handoff(gh, no_main, repo, parse_iso(until))
        check("orphan fails closed when origin's main is unread",
              [n["id"] for n in main_row["not_reached"]] == ["main"] and main_row["items"] == [] and bool(main_errs),
              str(main_row))
        shut_routes = {k: v for k, v in routes.items() if not k.endswith("head=tvofi:fix/orphan-pr&per_page=100&page=1")}
        shut_row, shut_errs = collect_orphaned_handoff(
            GhReader(run=_make_stub_gh(shut_routes), sleep=lambda _s: None), git, repo, parse_iso(until))
        check("orphan: a topic whose pull requests are unread is not_reached, never an item",
              [n["id"] for n in shut_row["not_reached"]] == ["orphan"] and bool(shut_errs)
              and "orphan" not in {i["topic"] for i in shut_row["items"]}, str(shut_row["not_reached"]))
        base_key = next(k for k, v in routes.items() if v and re.search("head=tvofi:fix/att(-pr)?&", k))
        base_rows = {}
        for name, answer in (("unread", None), ("one unmerged too", [*routes[base_key], {**routes[base_key][0], "number": 99, "merged_at": None}])):
            answers = {k: v for k, v in {**routes, base_key: answer}.items() if v is not None}
            base_rows[name], _ = collect_orphaned_handoff(
                GhReader(run=_make_stub_gh(answers), sleep=lambda _s: None), git, repo, parse_iso(until))
        reasons = {k: {i["topic"]: i["reason"] for i in r["items"]}.get("att-r2") for k, r in base_rows.items()}
        check("orphan: an attempt whose base's pull requests are unread is not_reached; one of several merged is enough",
              reasons == {"unread": None, "one unmerged too": "attempt_base_merged"}
              and "att-r2" in {n["id"] for n in base_rows["unread"]["not_reached"]}
              and "att-r2" not in {i["topic"] for i in base_rows["unread"]["items"]}, str(reasons))
        far_dir = Path(tmp) / "far"
        far_dir.mkdir()
        far_sha = _git_init_fixture(far_dir, note="far")["young_sha"]
        git.call("remote", "add", "origin", str(far_dir))
        refs_before = git.call("for-each-ref")[1]
        absent = git.commit_exists(far_sha) is None
        check("fetch_missing brings what origin serves past a sha it refuses, and writes no ref",
              absent and git.fetch_missing([missing40, far_sha, shas["base"]]) == {missing40}
              and git.commit_exists(far_sha) == far_sha and git.call("for-each-ref")[1] == refs_before)

        # N-livehead-operator-cancel CAP refusal.
        lh_cap = {
            f"repos/{repo}/actions/workflows/ci.yml/runs?per_page=100&page=1&created=2026-12-20T00:00:00Z..2026-12-20T05:59:59Z": {
                "total_count": 1001, "workflow_runs": [],
            },
            f"repos/{repo}/actions/workflows/ci.yml/runs?per_page=100&page=1&created=2026-12-20T06:00:00Z..2026-12-20T11:59:59Z": {
                "total_count": 0, "workflow_runs": [],
            },
        }
        lh_cap_rep = build_report(GhReader(run=_make_stub_gh(lh_cap), sleep=lambda _s: None),
                                  git, repo, since, until, "origin/main",
                                  selected=("N-livehead-operator-cancel",))
        check("livehead refuses silent 1000-run listing cap",
              bool(lh_cap_rep["errors"])
              and any("total_count=1001 reaches listing cap 1000" in nr["reason"]
                      for nr in lh_cap_rep["rows"]["N-livehead-operator-cancel"]["not_reached"]),
              str(lh_cap_rep))

        # Atomic write round-trip.
        out_path = Path(tmp) / "out" / "d14-gh-inputs.json"
        atomic_write_json(out_path, report)
        reloaded = json.loads(out_path.read_text(encoding="utf-8"))
        check("atomic write round-trips exact report", reloaded == report)

        # Canonical repo_root matches tools/audit/repo_root.py.
        canon = _load_module("hpo_canon_repo_root", _ROOT / "tools" / "audit" / "repo_root.py")
        check("repo_root matches canonical tools/audit/repo_root.py",
              repo_root(Path(__file__)) == canon.repo_root(Path(__file__)))

        # Invalid window / row CLI checks.
        check("parse_iso rejects naive timestamp", _raises_value_error(lambda: parse_iso("2026-12-20T00:00:00")))
        check("build_report rejects since >= until",
              _raises_value_error(lambda: build_report(gh, git, repo, until, since, "origin/main")))
        check("build_report rejects unknown row",
              _raises_value_error(lambda: build_report(gh, git, repo, since, until, "origin/main",
                                                       selected=("NO-SUCH-ROW",))))

    print(f"r12_d14_gh_inputs self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def _raises_value_error(fn: Callable[[], Any]) -> bool:
    try:
        fn()
    except ValueError:
        return True
    return False


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, help="output JSON path (conventionally d14-gh-inputs.json)")
    ap.add_argument("--since", help="window start UTC ISO (YYYY-MM-DDTHH:MM:SSZ)")
    ap.add_argument("--until", help="window end UTC ISO (default: current UTC)")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--base-ref", default=DEFAULT_BASE_REF)
    ap.add_argument("--ref-mode", choices=("all", "base"), default="all")
    ap.add_argument("--only", help="comma-separated subset of row keys")
    ap.add_argument("--max-prs", type=int, default=None)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.out or not args.since:
        ap.error("--out and --since are required (or pass --self-test)")
    until = args.until or fmt_iso(datetime.now(timezone.utc))
    if args.only:
        selected = tuple(x.strip() for x in args.only.split(",") if x.strip())
        bad = [x for x in selected if x not in ALL_ROWS]
        if bad or not selected:
            ap.error(f"unknown or empty --only row(s): {bad or selected}; valid: {', '.join(ALL_ROWS)}")
    else:
        selected = ALL_ROWS
    try:
        report = build_report(
            GhReader(), GitReader(_ROOT), args.repo, args.since, until,
            args.base_ref, ref_mode=args.ref_mode, selected=selected, max_prs=args.max_prs,
        )
    except ValueError as exc:
        print(f"r12_d14_gh_inputs: {exc}", file=sys.stderr)
        return 2
    atomic_write_json(args.out, report)
    examined = sum(1 for r in report["rows"].values() if not r.get("not_reached"))
    print(f"RESULT rows={len(report['rows'])} examined={examined} errors={len(report['errors'])} out={args.out}")
    return exit_code(report)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
