#!/usr/bin/env python3
"""Measure Antigravity ('account C') weekly token consumption and sample capacity.

Scans Antigravity conversation transcripts (`*/.system_generated/logs/transcript.jsonl`
under `--brain-dir` / `$HPO_AGY_BRAIN_DIR`) for `PLANNER_RESPONSE` token
counts within Account C's current week, converts weighted token units
(`input_tokens + 0.1 * cache_read_tokens + 5.0 * output_tokens`) into `weekly_used_pct`
(calibrated from any `"source": "owner"` C anchor in the current week, else
`HPO_AGY_WEEKLY_TOKEN_BUDGET` defaulting to `1_000_000_000`), and appends Account C
samples to `usage-samples.jsonl` so `capacity_refresh.py` and `replan.py` fit a live
least-squares burn rate and exhaustion timestamp on every replan.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path

WEEK = dt.timedelta(days=7)
DEFAULT_BUDGET = float(os.environ.get("HPO_AGY_WEEKLY_TOKEN_BUDGET", "1000000000"))
DEFAULT_MIN_INTERVAL_S = int(os.environ.get("HPO_AGY_SAMPLE_MIN_S", "900"))
DEFAULT_RESETS_AT = "2026-12-20T23:00:00Z"
WEIGHT_INPUT = 1.0
WEIGHT_CACHE_READ = 0.1
WEIGHT_OUTPUT = 5.0


def parse_ts(raw: str) -> dt.datetime:
    return dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def fmt_iso(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def roll_reset(reset: dt.datetime, now: dt.datetime) -> dt.datetime:
    while reset <= now:
        reset += WEEK
    return reset


def resolve_cap_dir(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit.resolve()
    raw = os.environ.get("HPO_CAPACITY_DIR", "").strip()
    if raw:
        return Path(raw).resolve()
    state = os.environ.get("HPO_STATE_DIR", "").strip()
    if state:
        return Path(state).resolve() / "r11" / "capacity"
    raise SystemExit("agy_capacity_sample: REFUSE --cap-dir, HPO_CAPACITY_DIR, or HPO_STATE_DIR must be set")


def resolve_brain_dir(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit.resolve()
    raw = os.environ.get("HPO_AGY_BRAIN_DIR", "").strip()
    if raw:
        return Path(raw).resolve()
    raise SystemExit("agy_capacity_sample: REFUSE --brain-dir or HPO_AGY_BRAIN_DIR must be set")


def current_c_resets_at(cap_dir: Path, now: dt.datetime) -> str:
    cap_path = cap_dir / "capacity.json"
    if cap_path.is_file():
        try:
            doc = json.loads(cap_path.read_text(encoding="utf-8"))
            for acc in doc.get("accounts", []):
                if acc.get("id") == "C" and acc.get("resets_at"):
                    return fmt_iso(roll_reset(parse_ts(acc["resets_at"]), now))
        except (OSError, ValueError, KeyError):
            pass
    samples_path = cap_dir / "usage-samples.jsonl"
    if samples_path.is_file():
        for ln in reversed(samples_path.read_text(encoding="utf-8", errors="replace").splitlines()):
            if not ln.strip():
                continue
            try:
                rec = json.loads(ln)
                if rec.get("account") == "C" and rec.get("resets_at"):
                    return fmt_iso(roll_reset(parse_ts(rec["resets_at"]), now))
            except (ValueError, KeyError):
                continue
    return fmt_iso(roll_reset(parse_ts(DEFAULT_RESETS_AT), now))


def load_samples(samples_path: Path) -> list[dict]:
    if not samples_path.is_file():
        return []
    out: list[dict] = []
    for ln in samples_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.strip():
            out.append(json.loads(ln))
    return out


def collect_events(brain_dir: Path, week_start: dt.datetime, now: dt.datetime) -> tuple[list[tuple[dt.datetime, float, int, int, int]], int]:
    """Return sorted (created_at, weighted_tokens, input, cache_read, output) tuples and conv count."""
    events: list[tuple[dt.datetime, float, int, int, int]] = []
    convs = 0
    if not brain_dir.is_dir():
        return events, convs
    for p in sorted(brain_dir.glob("*/.system_generated/logs/transcript.jsonl")):
        conv_hit = 0
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for ln in lines:
            if '"PLANNER_RESPONSE"' not in ln:
                continue
            try:
                rec = json.loads(ln)
            except ValueError:
                continue
            if rec.get("type") != "PLANNER_RESPONSE":
                continue
            raw_at = rec.get("created_at")
            if not raw_at:
                continue
            try:
                t = parse_ts(str(raw_at))
            except ValueError:
                continue
            if not (week_start <= t <= now):
                continue
            inp = int(rec.get("input_tokens") or 0)
            cach = int(rec.get("cache_read_tokens") or 0)
            outp = int(rec.get("output_tokens") or 0)
            w = WEIGHT_INPUT * inp + WEIGHT_CACHE_READ * cach + WEIGHT_OUTPUT * outp
            if w > 0 or inp > 0 or cach > 0 or outp > 0:
                events.append((t, w, inp, cach, outp))
                conv_hit = 1
        convs += conv_hit
    events.sort(key=lambda e: e[0])
    return events, convs


def cumulative_at(events: list[tuple[dt.datetime, float, int, int, int]], cutoff: dt.datetime) -> tuple[float, int, int, int, int]:
    w_tot = 0.0
    inp_tot = cach_tot = out_tot = steps = 0
    for t, w, inp, cach, outp in events:
        if t > cutoff:
            break
        w_tot += w
        inp_tot += inp
        cach_tot += cach
        out_tot += outp
        steps += 1
    return w_tot, inp_tot, cach_tot, out_tot, steps


def tokens_per_pct_for_week(
    samples: list[dict],
    events: list[tuple[dt.datetime, float, int, int, int]],
    week_start: dt.datetime,
    budget: float,
) -> float:
    anchors = [
        s for s in samples
        if s.get("account") == "C"
        and s.get("source") == "owner"
        and float(s.get("pct") or 0.0) > 0.0
        and parse_ts(s["at"]) >= week_start
    ]
    if anchors:
        last = max(anchors, key=lambda s: parse_ts(s["at"]))
        w_at, *_ = cumulative_at(events, parse_ts(last["at"]))
        if w_at > 0:
            return w_at / float(last["pct"])
    return budget / 100.0


def record_samples(
    cap_dir: Path,
    brain_dir: Path,
    now: dt.datetime,
    budget: float = DEFAULT_BUDGET,
    min_interval_s: int = DEFAULT_MIN_INTERVAL_S,
    force: bool = False,
) -> list[dict]:
    samples_path = cap_dir / "usage-samples.jsonl"
    samples = load_samples(samples_path)
    resets_at = current_c_resets_at(cap_dir, now)
    reset_dt = parse_ts(resets_at)
    week_start = reset_dt - WEEK
    events, convs = collect_events(brain_dir, week_start, now)
    if not events:
        return []

    tpp = tokens_per_pct_for_week(samples, events, week_start, budget)
    in_week_c = [
        s for s in samples
        if s.get("account") == "C" and week_start <= parse_ts(s["at"]) <= now
    ]
    auto_c = [s for s in in_week_c if s.get("source") == "agy-brain-tokens"]

    to_add: list[dict] = []
    if not auto_c and len(in_week_c) < 2:
        t0 = events[0][0]
        span_h = (now - t0).total_seconds() / 3600.0
        for frac in (0.35, 0.70):
            if span_h >= 2.0:
                tc = (t0 + dt.timedelta(seconds=int((now - t0).total_seconds() * frac))).replace(second=0, microsecond=0)
                if not any(abs((parse_ts(s["at"]) - tc).total_seconds()) < 1800 for s in in_week_c):
                    w_c, _, _, _, st_c = cumulative_at(events, tc)
                    pct_c = min(100.0, max(0.0, round(w_c / tpp, 2)))
                    to_add.append({
                        "account": "C",
                        "pct": pct_c,
                        "resets_at": resets_at,
                        "at": fmt_iso(tc),
                        "source": "agy-brain-tokens",
                        "weighted_tokens": int(round(w_c)),
                        "steps": st_c,
                        "convs": convs,
                    })

    latest_auto = max((parse_ts(s["at"]) for s in auto_c), default=None)
    if force or latest_auto is None or (now - latest_auto).total_seconds() >= min_interval_s:
        w_now, inp_now, cach_now, out_now, st_now = cumulative_at(events, now)
        pct_now = min(100.0, max(0.0, round(w_now / tpp, 2)))
        to_add.append({
            "account": "C",
            "pct": pct_now,
            "resets_at": resets_at,
            "at": fmt_iso(now),
            "source": "agy-brain-tokens",
            "weighted_tokens": int(round(w_now)),
            "input_tokens": inp_now,
            "cache_read_tokens": cach_now,
            "output_tokens": out_now,
            "steps": st_now,
            "convs": convs,
        })

    if to_add:
        samples_path.parent.mkdir(parents=True, exist_ok=True)
        with samples_path.open("a", encoding="utf-8") as fp:
            for rec in to_add:
                fp.write(json.dumps(rec) + "\n")
    return to_add


def run_self_test() -> int:
    passed = 0
    failures = 0

    def chk(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed, failures
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failures += 1
            print(f"  FAIL {name} {detail}")

    print("=== agy_capacity_sample.py --self-test ===")
    saved = {k: os.environ.pop(k) for k in ("HPO_CAPACITY_DIR", "HPO_STATE_DIR", "HPO_AGY_BRAIN_DIR") if k in os.environ}
    try:
        cap_refused = False
        try:
            resolve_cap_dir(None)
        except SystemExit as e:
            cap_refused = "REFUSE" in str(e)
        chk("refuses unset HPO_CAPACITY_DIR / HPO_STATE_DIR", cap_refused)

        brain_refused = False
        try:
            resolve_brain_dir(None)
        except SystemExit as e:
            brain_refused = "REFUSE" in str(e)
        chk("refuses unset HPO_AGY_BRAIN_DIR", brain_refused)
    finally:
        os.environ.update(saved)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        cap_dir = root / "cap"
        brain = root / "brain"
        chk("resolve_cap_dir accepts explicit path", resolve_cap_dir(cap_dir) == cap_dir.resolve())
        chk("resolve_brain_dir accepts explicit path", resolve_brain_dir(brain) == brain.resolve())
        conv1 = brain / "conv-1" / ".system_generated" / "logs"
        conv2 = brain / "conv-2" / ".system_generated" / "logs"
        conv1.mkdir(parents=True)
        conv2.mkdir(parents=True)
        cap_dir.mkdir(parents=True)
        (cap_dir / "capacity.json").write_text(json.dumps({
            "accounts": [{"id": "C", "resets_at": "2026-12-20T23:00:00Z"}],
        }), encoding="utf-8")
        (cap_dir / "usage-samples.jsonl").write_text(
            json.dumps({"account": "C", "pct": 0.0, "resets_at": "2026-12-20T23:00:00Z", "at": "2026-12-13T23:08:10Z"}) + "\n",
            encoding="utf-8",
        )
        (conv1 / "transcript.jsonl").write_text("\n".join([
            json.dumps({"type": "PLANNER_RESPONSE", "created_at": "2026-12-12T10:00:00Z", "input_tokens": 9999999, "cache_read_tokens": 0, "output_tokens": 0}),
            json.dumps({"type": "PLANNER_RESPONSE", "created_at": "2026-12-14T02:00:00Z", "input_tokens": 10_000_000, "cache_read_tokens": 50_000_000, "output_tokens": 1_000_000}),
            json.dumps({"type": "USER_INPUT", "created_at": "2026-12-14T02:05:00Z"}),
        ]) + "\n", encoding="utf-8")
        (conv2 / "transcript.jsonl").write_text(
            json.dumps({"type": "PLANNER_RESPONSE", "created_at": "2026-12-14T10:00:00Z", "input_tokens": 5_000_000, "cache_read_tokens": 50_000_000, "output_tokens": 1_000_000}) + "\n",
            encoding="utf-8",
        )
        now = parse_ts("2026-12-14T16:00:00Z")
        added = record_samples(cap_dir, brain, now, budget=100_000_000.0, min_interval_s=900)
        chk("seeds hourly history + latest C sample", len(added) == 3, f"added={added}")
        chk("weighted pct matches 35.0%", abs(added[-1]["pct"] - 35.0) < 0.01, f"got {added[-1]}")

        added2 = record_samples(cap_dir, brain, now + dt.timedelta(minutes=5), budget=100_000_000.0, min_interval_s=900)
        chk("throttles duplicate auto-sample inside interval", len(added2) == 0, f"added2={added2}")

        with (cap_dir / "usage-samples.jsonl").open("a", encoding="utf-8") as fp:
            fp.write(json.dumps({"account": "C", "pct": 10.0, "resets_at": "2026-12-20T23:00:00Z", "at": "2026-12-14T02:00:00Z", "source": "owner"}) + "\n")
        added3 = record_samples(cap_dir, brain, now + dt.timedelta(minutes=20), budget=100_000_000.0, min_interval_s=900)
        chk("owner anchor calibrates pct accurately (17.5%)", len(added3) == 1 and abs(added3[0]["pct"] - 17.5) < 0.01, f"added3={added3}")

    print(f"agy_capacity_sample self-test: {passed + failures} checks, {failures} failed")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sample Antigravity (Account C) weekly token usage into capacity samples")
    ap.add_argument("cmd", nargs="?", choices=["sample"])
    ap.add_argument("--cap-dir", type=Path, default=None)
    ap.add_argument("--brain-dir", type=Path, default=None)
    ap.add_argument("--budget", type=float, default=DEFAULT_BUDGET)
    ap.add_argument("--min-interval-s", type=int, default=DEFAULT_MIN_INTERVAL_S)
    ap.add_argument("--now", default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.cmd != "sample":
        ap.print_help()
        return 2
    cap_dir = resolve_cap_dir(args.cap_dir)
    brain_dir = resolve_brain_dir(args.brain_dir)
    now = parse_ts(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    added = record_samples(cap_dir, brain_dir, now, budget=args.budget, min_interval_s=args.min_interval_s, force=args.force)
    for rec in added:
        print("AGY-CAPACITY-SAMPLE", json.dumps(rec))
    if not added:
        print("AGY-CAPACITY-SAMPLE unchanged (throttled or no events)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
