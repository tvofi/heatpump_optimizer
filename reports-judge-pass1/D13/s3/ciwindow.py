#!/usr/bin/env python3
"""D13-s3 / round 13 -- shared readings for the M4 and M5 harnesses (no metric of its own).

Serves d11lib's REST paths from a cache, slimmed to the fields its callers read, and fills
that cache with 8 parallel readers so every head of the window is read. d11lib.merged_prs
speaks GraphQL, which this box's proxy refuses, so it is answered from REST `pulls`.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/ciwindow.py
  one line per 100 readings; safe to stop and start again (a reading on disk is kept).
CACHE: $D13S3_CACHE, else $HOME/work/d13s3-cache. BASELINE 9b111749ab. MACHINE: any (network).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import concurrent.futures as cf
import datetime as dt
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "tests/layout.py").is_file())
START = os.environ.setdefault("D11_WINDOW_START", "2026-12-12T14:15:42Z")
END = os.environ.setdefault("D11_WINDOW_END", "2026-12-31T19:15:35Z")
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
CACHE = Path(os.environ.get("D13S3_CACHE") or Path.home() / "work/d13s3-cache")
os.environ["D11_CACHE"] = str(CACHE)
sys.path[:0] = [str(ROOT / "tools/audit/round4/D11"), str(ROOT / "dev/audit/rounds/round4/D11")]
import d11lib as L  # noqa: E402

R = f"repos/{L.REPO}"
FLOOR = 2500  # the allowance is shared with other seats: wait for the reset below this
_lock, _n = threading.Lock(), [0]
_real_api = L.api


def pick(o, *ks):
    return {k: o.get(k) for k in ks}


def slim(path, pages):
    def one(d):
        if isinstance(d, dict) and "check_runs" in d:
            return {"check_runs": [{**pick(c, "id", "name", "conclusion", "status", "started_at", "completed_at", "head_sha"),
                                    "check_suite": pick(c["check_suite"], "id"), "app": pick(c.get("app") or {}, "slug")} for c in d["check_runs"]]}
        if isinstance(d, dict) and "workflow_runs" in d:
            return {"total_count": d.get("total_count"), "workflow_runs": [
                {**pick(r, "id", "path", "event", "head_sha", "head_branch", "conclusion", "status", "created_at", "updated_at",
                        "check_suite_id", "run_attempt"),
                 "prs": [p["number"] for p in r.get("pull_requests") or []]} for r in d["workflow_runs"]]}
        if isinstance(d, list) and "/pulls/" in path and "/commits" in path:
            return [{"sha": c["sha"], "date": c["commit"]["committer"]["date"], "message": c["commit"]["message"]} for c in d]
        if isinstance(d, list) and "/pulls?" in path:
            return [{**pick(p, "number", "title", "created_at", "updated_at", "merged_at", "merge_commit_sha"),
                     "head": pick(p["head"], "sha", "ref"), "base": pick(p["base"], "ref"), "user": pick(p["user"] or {}, "login")} for p in d]
        return d
    return [one(p) for p in pages] if isinstance(pages, list) and "--" not in path else one(pages)


def throttle():
    with _lock:
        _n[0] += 1
        if _n[0] % 100 != 1:
            return
        while True:
            p = subprocess.run(["gh", "api", "rate_limit", "--jq", ".resources.core|[.remaining,.reset]"], capture_output=True, text=True)
            left, reset = json.loads(p.stdout) if p.returncode == 0 else (FLOOR, 0)
            print(f"readings={_n[0]} allowance_left={left} {dt.datetime.now(dt.timezone.utc):%H:%M:%S}", flush=True)
            if left >= FLOOR:
                return
            time.sleep(min(300, max(20, reset - time.time() + 5)))


def api(path, paginate=False, cache=True):
    """d11lib.api over the same cache key, slimmed before it is written."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (L._key(path) + (".page.json" if paginate else ".json"))
    if f.exists() and f.stat().st_size:
        return json.loads(f.read_text())
    if os.environ.get("D13S3_OFFLINE"):
        L.FAILURES.append((path, "offline: not in the cache"))
        return None
    err = ""
    for attempt in range(5):
        throttle()
        p = subprocess.run(["gh", "api", path] + (["--paginate", "--slurp"] if paginate else []), capture_output=True, text=True)
        if p.returncode == 0:
            d = slim(path, json.loads(p.stdout))
            tmp = f.with_suffix(f".{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(d, separators=(",", ":")))
            tmp.replace(f)
            return d
        err = p.stderr.strip()[:200]
        if "404" in err or "422" in err:
            break
        time.sleep(15 * (attempt + 1))
    L.FAILURES.append((path, err))
    return None


def closed_pulls():
    """Every closed pull request updated at or after the window's start, newest first."""
    out = []
    for page in range(1, 60):
        d = api(f"{R}/pulls?state=closed&sort=updated&direction=desc&per_page=100&page={page}")
        if d is None:
            raise RuntimeError("closed pulls not read")
        out += d
        if not d or d[-1]["updated_at"] < START:
            return list({p["number"]: p for p in out}.values())
    raise RuntimeError("page cap")


def merged_prs(since=None, cache=True):
    return {p["number"]: {"number": p["number"], "title": p["title"], "createdAt": p["created_at"], "updatedAt": p["updated_at"],
                          "mergedAt": p["merged_at"], "headRefOid": p["head"]["sha"], "headRefName": p["head"]["ref"],
                          "baseRefName": p["base"]["ref"], "author": p["user"], "mergeCommit": {"oid": p["merge_commit_sha"]}}
            for p in closed_pulls() if p["merged_at"]}


def runs_between(a, b, query=""):
    """Every workflow run created in [a, b], halving a span the 1000-result cap would cut."""
    s = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    base = f"{R}/actions/runs?per_page=100{query}&created={s(a)}..{s(b)}"
    head = api(base)
    if head is None:
        return None
    if head["total_count"] >= 1000:
        m = a + (b - a) / 2
        m = m.replace(microsecond=0)
        x, y = runs_between(a, m, query), runs_between(m + dt.timedelta(seconds=1), b, query)
        return None if x is None or y is None else x + y
    runs = list(head["workflow_runs"])
    for page in range(2, (head["total_count"] + 99) // 100 + 1):
        d = api(f"{base}&page={page}")
        if d is None:
            return None
        runs += d["workflow_runs"]
    return list({r["id"]: r for r in runs}.values())


def day_runs(query="", before=1):
    """The window's runs of a query, a day at a time, in parallel."""
    a = dt.datetime.fromisoformat(START.replace("Z", "+00:00")).replace(hour=0, minute=0, second=0) - dt.timedelta(days=before)
    end = dt.datetime.fromisoformat(END.replace("Z", "+00:00"))
    days = []
    while a <= end:
        days.append((a, min(a + dt.timedelta(days=1, seconds=-1), end)))
        a += dt.timedelta(days=1)
    with cf.ThreadPoolExecutor(6) as ex:
        got = list(ex.map(lambda d: runs_between(*d, query), days))
    return None if any(g is None for g in got) else [r for g in got for r in g]


def install():
    L.api, L.merged_prs = api, merged_prs


def first_parent():
    return [(s, L.utc(t)) for s, t in (x.split() for x in L.git("log", "--first-parent", "--format=%H %cI", BASE).splitlines())]


def main():
    install()
    prs = merged_prs()
    win = [n for n, p in prs.items() if START <= p["mergedAt"] <= END]
    fp = first_parent()
    held = {s for s, _ in fp}
    main_shas = [s for s, t in fp if START <= t <= END]
    print(f"merges={len(win)} first_parent={len(main_shas)}", flush=True)
    runs = day_runs()
    print(f"workflow runs listed={None if runs is None else len(runs)}", flush=True)
    with cf.ThreadPoolExecutor(8) as ex:
        lists = list(ex.map(lambda n: api(f"{R}/pulls/{n}/commits?per_page=100", True), win))
        heads = {prs[n]["headRefOid"] for n in win}
        early = {c["sha"] for pages in lists for pg in pages or [] for c in pg} - held - heads
        print(f"heads={len(heads)} earlier={len(early)}", flush=True)
        jobs = [ex.submit(L.check_runs, s, True) for s in [*heads, *main_shas, *early]]
        jobs += [ex.submit(L.check_runs, s) for s in [*heads, *main_shas]]
        jobs += [ex.submit(api, f"{R}/actions/runs?head_sha={s}&per_page=100", True) for s in main_shas]
        for j in cf.as_completed(jobs):
            j.result()
    print(f"DONE failures={len(L.FAILURES)} {L.FAILURES[:5]}", flush=True)
    return bool(L.FAILURES)


if __name__ == "__main__":
    sys.exit(main())
