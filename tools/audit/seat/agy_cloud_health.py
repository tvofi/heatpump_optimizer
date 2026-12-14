#!/usr/bin/env python3
"""Read-only Cloud dispatcher heartbeat & queue health checker for dispatch/agy-cloud-queue.

Inspects:
  - heartbeats/<worker>.json (freshness <= 15m, state, active_jobs, free_slots)
  - queue/<job_id>.json vs status/<job_id>.json (UNCLAIMED >10m, STALE-CLAIM >90m, REQUEUE requested)

Usage:
  python3 -I agy_cloud_health.py [--dir <checkout>] [--expected cloud-1,cloud-2] [--strict]
  python3 -I agy_cloud_health.py --self-test
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/tvofi/heatpump_optimizer.git"
BRANCH = "dispatch/agy-cloud-queue"
DEFAULT_EXPECTED = ("cloud-1", "cloud-2")
STALE_HEARTBEAT_S = 15 * 60
STALE_CLAIM_S = 90 * 60
UNCLAIMED_WARN_S = 10 * 60


def _parse_ts(raw: str | None) -> dt.datetime | None:
    if not raw or not isinstance(raw, str):
        return None
    s = raw.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def _fmt_age(seconds: float | None) -> str:
    if seconds is None:
        return "?"
    sec = max(0, int(seconds))
    if sec < 120:
        return f"{sec}s"
    if sec < 7200:
        return f"{sec // 60}m"
    return f"{sec / 3600:.1f}h"


def evaluate_queue(
    root: Path,
    *,
    now: dt.datetime | None = None,
    expected_workers: tuple[str, ...] = DEFAULT_EXPECTED,
    hb_stale_s: int = STALE_HEARTBEAT_S,
    claim_stale_s: int = STALE_CLAIM_S,
    unclaimed_warn_s: int = UNCLAIMED_WARN_S,
) -> tuple[int, list[str]]:
    now = now or dt.datetime.now(dt.timezone.utc)
    lines: list[str] = []
    alerts = 0

    hb_dir = root / "heartbeats"
    seen_workers: dict[str, dict] = {}
    if hb_dir.is_dir():
        for p in sorted(hb_dir.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    seen_workers[p.stem] = data
            except (OSError, ValueError) as exc:
                lines.append(f"  HEARTBEAT-BAD {p.stem}: {exc}")
                alerts += 1

    all_workers = sorted(set(expected_workers) | set(seen_workers))
    for worker in all_workers:
        hb = seen_workers.get(worker)
        if hb is None:
            lines.append(f"  CLOUD-NO-HEARTBEAT {worker} (no heartbeats/{worker}.json)")
            alerts += 1
            continue
        ts = _parse_ts(hb.get("updated_at"))
        age = (now - ts).total_seconds() if ts else None
        stale = age is None or age > hb_stale_s
        tag = "CLOUD-STALE" if stale else "CLOUD-OK"
        if stale:
            alerts += 1
        state = hb.get("state", "?")
        active = hb.get("active_jobs") or []
        free = hb.get("free_slots", "?")
        max_s = hb.get("max_slots", "?")
        job_names = ",".join(
            f"{j.get('id', '?')}:{j.get('step', '?')}" if isinstance(j, dict) else str(j)
            for j in active[:4]
        ) or "none"
        note = str(hb.get("note") or "")[:70]
        extra = f" note={note}" if note else ""
        lines.append(
            f"  {tag} {worker}: age={_fmt_age(age)} state={state} free={free}/{max_s} active=[{job_names}]{extra}"
        )

    q_dir = root / "queue"
    s_dir = root / "status"
    if q_dir.is_dir():
        for qp in sorted(q_dir.glob("*.json")):
            jid = qp.stem
            try:
                q_meta = json.loads(qp.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                q_meta = {}
            sp = s_dir / f"{jid}.json"
            if not sp.exists():
                q_ts = _parse_ts(q_meta.get("created_at"))
                age = (now - q_ts).total_seconds() if q_ts else None
                if age is None or age > unclaimed_warn_s:
                    alerts += 1
                lines.append(f"  UNCLAIMED {jid}: waiting={_fmt_age(age)} role={q_meta.get('role', '?')}")
                continue
            try:
                st = json.loads(sp.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                lines.append(f"  STATUS-BAD {jid}: {exc}")
                alerts += 1
                continue
            state = st.get("state")
            if state == "claimed" or state == "running":
                ts = _parse_ts(st.get("updated_at") or st.get("claimed_at"))
                age = (now - ts).total_seconds() if ts else None
                worker = st.get("worker") or st.get("worker_conv") or "?"
                note = str(st.get("note") or "")[:70]
                if age is None or age > claim_stale_s:
                    alerts += 1
                    lines.append(f"  STALE-CLAIM {jid}: worker={worker} age={_fmt_age(age)} note={note}")
                else:
                    lines.append(f"  ACTIVE-CLAIM {jid}: worker={worker} age={_fmt_age(age)} note={note}")
            elif state == "failed" and st.get("requeue") is True:
                alerts += 1
                lines.append(f"  REQUEUE-OWED {jid}: {str(st.get('note') or '')[:80]}")

    return alerts, lines


def _clone_queue(repo_url: str, dest: Path) -> None:
    tests_dir = str(Path(__file__).resolve().parents[3] / "tests")
    added = tests_dir not in sys.path
    if added:
        sys.path.insert(0, tests_dir)
    try:
        from throwaway_git import throwaway_git_clone
    finally:
        if added and tests_dir in sys.path:
            sys.path.remove(tests_dir)
    throwaway_git_clone(repo_url, dest, "-q", "--depth", "1", "--no-tags", "--branch", BRANCH)


def _self_test() -> int:
    passed = 0
    fails: list[str] = []

    def ck(label: str, ok: bool, detail: str = "") -> None:
        nonlocal passed
        if ok:
            passed += 1
            print("  ok   " + label)
        else:
            fails.append(label)
            print("  FAIL " + label + (f" ({detail})" if detail else ""))

    now = dt.datetime(2026, 12, 14, 15, 30, 0, tzinfo=dt.timezone.utc)
    with tempfile.TemporaryDirectory(prefix="agy-cloud-health-") as td:
        root = Path(td)
        (root / "heartbeats").mkdir()
        (root / "queue").mkdir()
        (root / "status").mkdir()

        # Healthy cloud-2, stale cloud-1, missing cloud-3, fresh claim, stale claim, unclaimed, requeue
        (root / "heartbeats" / "cloud-2.json").write_text(json.dumps({
            "worker": "cloud-2",
            "updated_at": "2026-12-14T15:25:00Z",
            "state": "polling",
            "max_slots": 3,
            "free_slots": 2,
            "active_jobs": [{"id": "j1", "step": "testing"}],
        }), encoding="utf-8")
        (root / "heartbeats" / "cloud-1.json").write_text(json.dumps({
            "worker": "cloud-1",
            "updated_at": "2026-12-14T14:50:00Z",
            "state": "busy",
            "max_slots": 3,
            "free_slots": 0,
            "active_jobs": [],
        }), encoding="utf-8")

        (root / "queue" / "j-active.json").write_text(json.dumps({"role": "fixer", "created_at": "2026-12-14T15:00:00Z"}), encoding="utf-8")
        (root / "status" / "j-active.json").write_text(json.dumps({"state": "claimed", "worker": "cloud-2", "updated_at": "2026-12-14T15:20:00Z"}), encoding="utf-8")

        (root / "queue" / "j-stale.json").write_text(json.dumps({"role": "fixer", "created_at": "2026-12-14T10:00:00Z"}), encoding="utf-8")
        (root / "status" / "j-stale.json").write_text(json.dumps({"state": "claimed", "worker": "cloud-1", "updated_at": "2026-12-14T10:05:00Z"}), encoding="utf-8")

        (root / "queue" / "j-wait.json").write_text(json.dumps({"role": "reviewer", "created_at": "2026-12-14T15:10:00Z"}), encoding="utf-8")

        (root / "queue" / "j-requeue.json").write_text(json.dumps({"role": "fixer", "created_at": "2026-12-14T11:00:00Z"}), encoding="utf-8")
        (root / "status" / "j-requeue.json").write_text(json.dumps({"state": "failed", "requeue": True, "note": "orphaned on cloud-1"}), encoding="utf-8")

        alerts, lines = evaluate_queue(root, now=now, expected_workers=("cloud-1", "cloud-2", "cloud-3"))
        joined = "\n".join(lines)
        ck("reports CLOUD-OK for fresh cloud-2", "CLOUD-OK cloud-2" in joined, joined)
        ck("reports CLOUD-STALE for 40m-old cloud-1", "CLOUD-STALE cloud-1" in joined, joined)
        ck("reports CLOUD-NO-HEARTBEAT for missing cloud-3", "CLOUD-NO-HEARTBEAT cloud-3" in joined, joined)
        ck("distinguishes ACTIVE-CLAIM vs STALE-CLAIM", "ACTIVE-CLAIM j-active" in joined and "STALE-CLAIM j-stale" in joined, joined)
        ck("reports UNCLAIMED and REQUEUE-OWED", "UNCLAIMED j-wait" in joined and "REQUEUE-OWED j-requeue" in joined, joined)
        ck("counts exact 5 alerts", alerts == 5, f"alerts={alerts}")

        # Null control: all fresh & empty queue -> 0 alerts
        root2 = Path(td) / "clean"
        (root2 / "heartbeats").mkdir(parents=True)
        (root2 / "queue").mkdir()
        (root2 / "status").mkdir()
        for w in ("cloud-1", "cloud-2"):
            (root2 / "heartbeats" / f"{w}.json").write_text(json.dumps({
                "worker": w, "updated_at": "2026-12-14T15:29:00Z", "state": "polling", "max_slots": 3, "free_slots": 3, "active_jobs": [],
            }), encoding="utf-8")
        alerts2, lines2 = evaluate_queue(root2, now=now, expected_workers=("cloud-1", "cloud-2"))
        ck("null control: fresh workers with empty queue -> 0 alerts", alerts2 == 0 and all("CLOUD-OK" in ln for ln in lines2), str(lines2))

        # CLI --dir + --strict exit code verification
        ck("CLI --dir --strict exits 1 when stale alerts exist", main(["--dir", str(root), "--expected", "cloud-1,cloud-2,cloud-3", "--strict"]) == 1)

        # _clone_queue fetches queue branch with --no-tags (no tags fetched)
        tests_dir = str(Path(__file__).resolve().parents[3] / "tests")
        sys.path.insert(0, tests_dir)
        try:
            from throwaway_git import throwaway_git_environ, throwaway_git_init
        finally:
            if tests_dir in sys.path:
                sys.path.remove(tests_dir)
        with throwaway_git_environ():
            from throwaway_git import throwaway_git_clone
            seed = Path(td) / "seed"
            bare = Path(td) / "bare.git"
            s_env = throwaway_git_init(seed, "-q", "-b", BRANCH)
            (seed / "heartbeats").mkdir()
            (seed / "heartbeats" / "cloud-1.json").write_text(
                json.dumps({"worker": "cloud-1", "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "state": "idle"}),
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(seed), "add", "."], env=s_env, check=True)
            subprocess.run(["git", "-C", str(seed), "commit", "-qm", "init queue"], env=s_env, check=True)
            subprocess.run(["git", "-C", str(seed), "tag", "archive-tag"], env=s_env, check=True)
            throwaway_git_clone(seed, bare, "-q", "--bare")
            q_dest = Path(td) / "q_clone"
            _clone_queue(f"file://{bare}", q_dest)
            tags_out = subprocess.run(
                ["git", "-C", str(q_dest), "tag", "-l"],
                env=s_env, capture_output=True, text=True, check=True,
            ).stdout.strip()
            ck(
                "_clone_queue fetches queue branch with --no-tags (no tags fetched)",
                (q_dest / "heartbeats" / "cloud-1.json").is_file() and tags_out == "",
                f"tags={tags_out!r}",
            )

    print(f"agy_cloud_health self-test: {passed + len(fails)} checks, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return _self_test()
    strict = "--strict" in argv
    repo_url = os.environ.get("HPO_CLOUD_REPO_URL", REPO_URL)
    expected = DEFAULT_EXPECTED
    if "--expected" in argv:
        val = argv[argv.index("--expected") + 1]
        expected = tuple(x.strip() for x in val.split(",") if x.strip())

    if "--dir" in argv:
        d = Path(argv[argv.index("--dir") + 1]).resolve()
        alerts, lines = evaluate_queue(d, expected_workers=expected)
    else:
        with tempfile.TemporaryDirectory(prefix="agy-cloud-q-") as td:
            dest = Path(td) / "q"
            try:
                _clone_queue(repo_url, dest)
            except Exception as exc:
                print(f"  CLOUD-HEALTH-ERROR: could not read {BRANCH} ({exc})")
                return 1 if strict else 0
            alerts, lines = evaluate_queue(dest, expected_workers=expected)

    if not lines:
        print("  (no cloud workers or active queue jobs)")
    else:
        for ln in lines:
            print(ln)
    return (1 if alerts else 0) if strict else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
