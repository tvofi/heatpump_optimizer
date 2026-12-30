#!/usr/bin/env python3
"""SessionStart and PostCompact hook: say what the orchestrator must restart or re-read.

    python3 -I tools/audit/seat/hooks/liveness.py [--state DIR]      (payload JSON on stdin)
    python3 -I tools/audit/seat/hooks/liveness.py --check-lease [FILE] [--name N]
        [--owner-session S --end-time T --sign-of-effect E]
        [--pinned-head H] [--live-head L | --head-ref R] [--repo DIR] [--now EPOCH]
    python3 -I tools/audit/seat/hooks/liveness.py --check-leases [--state DIR] [--now EPOCH]
    python3 -I tools/audit/seat/hooks/liveness.py --self-test

WHY. After a compaction or a resume nobody re-armed the wake loop, and owed lines
stood unread for hours while every instrument had flagged them (2026-11-01).
This hook runs at both events and prints, on stdout (which the session reads):
  POLICY-REREAD  the session owes a fresh read of the policy corpus from
                 origin/main (policy_reread_check.py says OWED, or the event is
                 PostCompact, which has just replaced the corpus with a summary);
  DEAD / ALARM   one line per beat job that is late, per beatd alarm, and for
                 beatd itself when its lock is free -- beatd.py status over the
                 job table, so a new row is checked the day it lands;
  STALE          an alive file under $HPO_STATE_DIR/alive/ older than
                 HPO_ALIVE_STALE_MIN (default 120) minutes, and the digest when
                 neither digest/digest.txt nor beatd/journal.log moved within
                 HPO_DIGEST_STALE_MIN (default 30): digest.txt is rewritten only on
                 a change, so a quiet board is judged by the beat's own journal;
  RESTARTED      beatd, the one supervisor, was DEAD: it is relaunched through
                 daemonize.py from the cwd, HPO_* environment and argv beatd.py
                 recorded in beatd/launch.json, the seat venv's bin first on PATH
                 (else `auto-restart FAILED`); no other loop is ever relaunched;
  DEAD relay     cloud_relay.sh's log (cloud-relay.log) older than
                 HPO_RELAY_STALE_MIN (default 15, three tick passes): the relay
                 runs inside tick_loop.sh's pass, so no standalone process is sought;
  END / REFUSE   one line per loop lease under $HPO_STATE_DIR/leases/*.json that
                 lacks owner_session, timezone-aware/epoch end_time > now or one
                 single-line sign_of_effect (REFUSE, rc 2), is expired (END, rc 1),
                 or pins a head that has moved or cannot be read (END rc 1 / REFUSE rc 2);
                 silence alone (log mtime or last_write_at) never ends a loop;
  MISSING        a checkout the state names (orch-checkout and the *checkout* keys
                 of sweep-overlay.json) that is not a directory;
  READ-PROOF     the owed corpus at origin/main is written to policy-corpus.txt:
                 CLAUDE.md, orchestrator.md and every .claude/rules/ file in full,
                 and of the instrument pages and dev/programme/RULINGS.md only those
                 changed since the last accepted proof (its manifest,
                 policy-proven.json); its last line a
                 `--prove <sha256>` command; a compact-owed marker
                 stands, and the UserPromptSubmit event re-raises the obligation
                 every prompt until `liveness.py --state S --prove <sha256>` clears it;
  the digest     digest/digest.txt, verbatim;
  ARM            the one instruction line: restart what is reported dead, check the
                 standing seats, re-arm the wake loop (exit on a new
                 digest/new.stamp or digest/events.txt line) this turn.
INERT unless $HPO_STATE_DIR/orch-checkout names a directory: on any other host
it prints nothing and exits 0, so it can sit in a user's settings everywhere.
It never fails the session: an unreadable input prints UNREADABLE for that part.
The --check-lease and --check-leases modes run without orch-checkout: rc 0 valid,
rc 1 ended (expired or head moved), rc 2 refused (missing, malformed or unreadable).
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SEAT = Path(__file__).resolve().parents[1]


def _age_min(p: Path, now: float) -> float | None:
    try:
        return (now - p.stat().st_mtime) / 60
    except OSError:
        return None


def _env_min(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


# Owner rulings 2026-11-13 (cards P6 and R3) and 2026-11-15 ("Rules in full"; the
# rulings file re-read "on changes, just like instruments.md"): the core and the
# rules are read in full after every compaction; the instrument pages and the
# rulings file only where they changed since the last accepted proof. A missing
# rulings file is a removed page, not a missing core file.
CORE = ("CLAUDE.md", "dev/governance/roles/orchestrator.md")
FULL = (".claude/rules/",)
BY_CHANGE = ("tools/audit/seat/INSTRUMENTS.md", "tools/audit/seat/instruments/", "dev/programme/RULINGS.md")
PENDING, PROVEN = "policy-corpus.json", "policy-proven.json"


def _git(repo: str, *args: str) -> str | None:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def _blobs(repo: str, paths: tuple[str, ...]) -> dict[str, str] | None:
    """{path: blob sha} of every file under `paths` at origin/main, or None."""
    out = _git(repo, "ls-tree", "-r", "origin/main", "--", *paths)
    if out is None:
        return None
    blobs = {}
    for ln in out.splitlines():
        meta, _, name = ln.partition("\t")
        f = meta.split()
        if len(f) == 3 and f[1] == "blob":
            blobs[name] = f[2]
    return blobs


def write_corpus(state: Path, repo: str) -> str | None:
    """The owed corpus at origin/main in one file; returns the sha256 of its body, or None.

    Every CORE file and every file under FULL in full; of BY_CHANGE, only the files whose blob differs from the
    last accepted proof's manifest (all of them when no manifest reads), and the names
    of those gone since. A missing CORE file writes nothing: the read is not owed short."""
    core, full, rest = _blobs(repo, CORE), _blobs(repo, FULL), _blobs(repo, BY_CHANGE)
    if core is None or full is None or rest is None:
        return None
    try:
        proven = json.loads((state / PROVEN).read_text())
        assert isinstance(proven, dict)
    except (OSError, ValueError, AssertionError):
        proven = {}
    changed = sorted(n for n, b in rest.items() if proven.get(n) != b)
    gone = sorted(n for n in proven if n not in rest and n not in core and n not in full)
    body = ""
    for n in [*CORE, *sorted(full), *changed]:
        t = _git(repo, "show", f"origin/main:{n}")
        if t is None:
            return None
        body += f"=== {n} ===\n{t}\n"
    body += f"=== unchanged since the last proof: {len(rest) - len(changed)} page(s); removed: {', '.join(gone) or 'none'} ===\n"
    sha = hashlib.sha256(body.encode()).hexdigest()
    (state / PENDING).write_text(json.dumps({**core, **full, **rest}, sort_keys=True) + "\n")
    (state / "policy-corpus.txt").write_text(
        body + f"PROOF: python3 -I {Path(__file__).resolve()} --state {state} --prove {sha}\n")
    (state / "compact-owed").write_text(sha + "\n")
    return sha


def prove(state: Path, sha: str) -> int:
    try:
        want = (state / "compact-owed").read_text().strip()
    except OSError:
        print("no read-proof owed")
        return 0
    if sha.strip() != want:
        print("READ-PROOF refused: the sha256 is not the corpus file's; read policy-corpus.txt to its last line")
        return 1
    try:
        (state / PENDING).replace(state / PROVEN)
    except OSError:
        (state / PROVEN).unlink(missing_ok=True)  # no manifest: the next corpus carries every page
    (state / "compact-owed").unlink()
    print("read-proof accepted")
    return 0


def restart_beatd(state: Path, repo: str) -> str:
    """Relaunch beatd from its recorded launch; never any other loop."""
    try:
        rec = json.loads((state / "beatd" / "launch.json").read_text())
        argv, cwd, env = rec["argv"], rec["cwd"], rec["env"]
        assert isinstance(argv, list) and argv and Path(cwd).is_dir()
        cmd = [sys.executable, "-I", str(SEAT / "daemonize.py"), "--log", str(state / "beatd" / "restart.log"), "--cwd", cwd]
        for k, v in env.items():
            cmd += ["--env", f"{k}={v}"]
        venv = state / "venv-ci" / "bin"
        if venv.is_dir():
            cmd += ["--path-prepend", str(venv)]
        r = subprocess.run([*cmd, "--", *argv], capture_output=True, text=True)
        return "RESTARTED beatd" if r.returncode == 0 else "auto-restart FAILED beatd: daemonize refused"
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as e:
        return f"auto-restart FAILED beatd: {type(e).__name__}"


LEASE_HEX_RE = re.compile(r"^[0-9a-f]{7,40}$")
LEASE_NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")


def _single_line_text(val: object) -> str | None:
    if not isinstance(val, str):
        return None
    if "\n" in val or "\r" in val:
        return None
    s = val.strip()
    return s or None


def _fmt_utc(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))


def parse_end_time(val: object) -> float | None:
    """Parse a positive finite epoch number or timezone-aware ISO-8601 timestamp."""
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, (int, float)):
        f = float(val)
        return f if math.isfinite(f) and f > 0 else None
    if not isinstance(val, str):
        return None
    s = val.strip()
    if not s or "\n" in s or "\r" in s:
        return None
    if s.endswith(("Z", "z")):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None  # naive timestamps are refused
    return dt.timestamp()


def _heads_match(pinned: str, live: str) -> bool:
    if len(pinned) == len(live):
        return pinned == live
    short, full = (pinned, live) if len(pinned) < len(live) else (live, pinned)
    return full.startswith(short)


def _resolve_live_head(lease: dict, repo: str | None, live_head: str | None) -> tuple[str | None, str | None]:
    if live_head is not None:
        cand = live_head.strip() if isinstance(live_head, str) else ""
        return (cand, None) if LEASE_HEX_RE.match(cand) else (None, "invalid live_head")
    if "live_head" in lease and lease["live_head"] is not None:
        raw = lease["live_head"]
        cand = raw.strip() if isinstance(raw, str) else ""
        return (cand, None) if LEASE_HEX_RE.match(cand) else (None, "invalid live_head")
    head_ref = _single_line_text(lease.get("head_ref"))
    if head_ref is not None:
        lease_repo = _single_line_text(lease.get("repo")) or repo
        if not lease_repo or not Path(lease_repo).is_dir():
            return None, f"head unreadable ({head_ref})"
        got = _git(lease_repo, "rev-parse", "--verify", head_ref)
        cand = (got or "").strip()
        return (cand, None) if LEASE_HEX_RE.match(cand) else (None, f"head unreadable ({head_ref})")
    return None, "pinned_head requires head_ref or live_head"


def evaluate_lease(lease: object, *, name: str = "loop", repo: str | None = None,
                   now: float | None = None, live_head: str | None = None) -> tuple[int, str]:
    """Validate one loop lease.

    Returns (rc, line):
      0  LEASE OK <name> owner=... end=... effect=...
      1  LEASE END <name>: expired or pinned head moved
      2  LEASE REFUSE <name>: missing, malformed or unreadable lease/head
    Silence (log mtime, last_write_at) is never consulted: silence alone never ends a loop.
    """
    nm = _single_line_text(name) or "loop"
    if not isinstance(lease, dict):
        return 2, f"LEASE REFUSE {nm}: lease must be a JSON object"
    nm = _single_line_text(lease.get("name")) or nm
    now_ts = time.time() if now is None else now
    bad: list[str] = []
    owner = _single_line_text(lease.get("owner_session"))
    if owner is None:
        bad.append("owner_session")
    end_ts = parse_end_time(lease.get("end_time"))
    if end_ts is None:
        bad.append("end_time")
    effect = _single_line_text(lease.get("sign_of_effect"))
    if effect is None:
        bad.append("sign_of_effect")
    if bad:
        return 2, f"LEASE REFUSE {nm}: missing/invalid {', '.join(bad)}"
    assert owner is not None and end_ts is not None and effect is not None
    end_label = _fmt_utc(end_ts)
    if end_ts <= now_ts:
        return 1, f"LEASE END {nm}: lease expired (end={end_label})"
    if "pinned_head" in lease and lease["pinned_head"] is not None:
        raw_pin = lease["pinned_head"]
        pinned = raw_pin.strip() if isinstance(raw_pin, str) else ""
        if not LEASE_HEX_RE.match(pinned):
            return 2, f"LEASE REFUSE {nm}: invalid pinned_head"
        live, err = _resolve_live_head(lease, repo, live_head)
        if err is not None or live is None:
            return 2, f"LEASE REFUSE {nm}: {err or 'head unreadable'}"
        if not _heads_match(pinned, live):
            return 1, f"LEASE END {nm}: head moved ({pinned[:12]} -> {live[:12]})"
    return 0, f"LEASE OK {nm} owner={owner} end={end_label} effect={effect}"


def evaluate_lease_file(path: Path, *, repo: str | None = None, now: float | None = None,
                        live_head: str | None = None, name: str | None = None) -> tuple[int, str]:
    nm = name or path.stem or "loop"
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return 2, f"LEASE REFUSE {nm}: unreadable lease ({type(e).__name__})"
    return evaluate_lease(data, name=nm, repo=repo, now=now, live_head=live_head)


def check_leases(state: Path, *, repo: str | None = None, now: float | None = None) -> list[tuple[int, str]]:
    ldir = state / "leases"
    if not ldir.is_dir():
        return []
    return [evaluate_lease_file(p, repo=repo, now=now) for p in sorted(ldir.glob("*.json")) if p.is_file()]


def report(state: Path, event: str, transcript: str, now: float) -> list[str]:
    marker = state / "orch-checkout"
    try:
        repo = marker.read_text().strip()
    except OSError:
        return []
    if not repo or not Path(repo).is_dir():
        return []
    out: list[str] = []
    if event == "UserPromptSubmit":
        if (state / "compact-owed").exists():
            out.append(f"READ-PROOF owed: read {state / 'policy-corpus.txt'} to its last line and run the PROOF command there")
        return out
    py = sys.executable
    stamp = state / "policy-reread.stamp"
    if event == "PostCompact":
        out.append("POLICY-REREAD owed: this session was compacted; read policy-corpus.txt (the core and the rules in full, "
                   f"the instrument pages and rulings changed since the last proof), then python3 -I tools/audit/seat/policy_reread_check.py --stamp {stamp} --write-stamp")
    else:
        cmd = [py, "-I", str(SEAT / "policy_reread_check.py"), "--stamp", str(stamp),
               "--transcript", transcript or os.devnull + ".none"]  # no transcript: unreadable, so OWED
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 2:
            out.append(f"UNREADABLE policy_reread_check: {(r.stderr or r.stdout).strip()[-80:]}")
        elif r.returncode != 0 or not r.stdout.strip().startswith("OK"):
            out.append("POLICY-REREAD owed: read policy-corpus.txt (the core and the rules in full, the instrument "
                       f"pages and rulings changed since the last proof), then policy_reread_check.py --stamp {stamp} --write-stamp")
    owed = event == "PostCompact" or any(ln.startswith("POLICY-REREAD") for ln in out)
    if owed:
        if write_corpus(state, repo):
            out.append(f"READ-PROOF owed: read {state / 'policy-corpus.txt'} to its last line and run the PROOF command there")
        else:  # no partial corpus: the whole read is owed from the tree
            out.append(f"POLICY-CORPUS unwritten at origin/main: read {', '.join(CORE + FULL + BY_CHANGE)} in full instead")
    b = subprocess.run([py, "-I", str(SEAT / "beatd.py"), "status", "--state", str(state), "--repo", repo],
                       capture_output=True, text=True)
    if b.returncode == 2 or not b.stdout.strip():
        out.append(f"UNREADABLE beatd status: {(b.stderr or b.stdout).strip()[-80:]}")
    for ln in b.stdout.splitlines():
        f = ln.split()
        if ln.startswith("JOB ") and len(f) > 2:
            if f[2] == "late":
                out.append(f"DEAD loop {f[1]} {' '.join(f[3:])}")
            elif f[2] not in ("ok", "running", "idle"):
                out.append(f"ALARM job {f[1]} {f[2]}")
        elif ln.startswith(("DOWN ", "ALERT ", "STALE-CODE", "UNREADABLE")):
            out.append(("DEAD beatd " + ln[5:]) if ln.startswith("DOWN ") else f"ALARM {ln}")
            if ln.startswith("DOWN "):
                out.append(restart_beatd(state, repo))
    relay = state / "cloud-relay.log"
    age = _age_min(relay, now)
    if age is not None and age > _env_min("HPO_RELAY_STALE_MIN", 15):
        out.append(f"DEAD relay {relay.name} age_min={int(age)}")
    names = {"orch-checkout": repo}
    try:
        ov = json.loads((state / "sweep-overlay.json").read_text())
        names.update({k: v for k, v in ov.items() if "checkout" in k and isinstance(v, str)})
    except (OSError, ValueError, AttributeError):
        pass
    out += [f"MISSING checkout {k} {v}" for k, v in sorted(names.items()) if not Path(v).is_dir()]
    alive_stale = _env_min("HPO_ALIVE_STALE_MIN", 120)
    ad = state / "alive"
    for p in sorted(ad.iterdir()) if ad.is_dir() else []:
        if p.is_file():
            age = _age_min(p, now)
            if age is None or age > alive_stale:
                out.append(f"STALE alive {p.name} age_min={'?' if age is None else int(age)}")
    dig = state / "digest" / "digest.txt"
    ages = [a for a in (_age_min(dig, now), _age_min(state / "beatd" / "journal.log", now)) if a is not None]
    if not ages or min(ages) > _env_min("HPO_DIGEST_STALE_MIN", 30):
        out.append("STALE digest: neither digest.txt nor the beat journal moved in time")
    for lrc, lline in check_leases(state, repo=repo, now=now):
        if lrc == 1:
            out.append("END loop " + lline[len("LEASE END "):])
        elif lrc == 2:
            out.append("REFUSE loop " + lline[len("LEASE REFUSE "):])
    try:
        text = dig.read_text()
    except OSError:
        text = ""
    out += [ln for ln in text.splitlines() if ln.strip()]
    out.append("ARM: restart any loop reported dead above, check the standing seats, and re-arm the wake loop this turn "
               "(it exits on a new digest/new.stamp or digest/events.txt line)")
    return out


def _cli_end_time(raw: str) -> float | str:
    return float(raw) if LEASE_NUM_RE.match(raw.strip()) else raw


def _run_check_lease(argv: list[str]) -> int:
    lease_file: str | None = None
    inline: dict[str, object] = {}
    name = "loop"
    repo: str | None = None
    live_head: str | None = None
    now: float | None = None
    i = 0
    if argv and not argv[0].startswith("--"):
        lease_file = argv[0]
        i = 1
    while i < len(argv):
        flag = argv[i]
        if i + 1 >= len(argv):
            print(f"LEASE REFUSE {name}: {flag} needs a value", file=sys.stderr)
            return 2
        val = argv[i + 1]
        i += 2
        if flag == "--name":
            name = val
        elif flag == "--owner-session":
            inline["owner_session"] = val
        elif flag == "--end-time":
            inline["end_time"] = _cli_end_time(val)
        elif flag == "--sign-of-effect":
            inline["sign_of_effect"] = val
        elif flag == "--pinned-head":
            inline["pinned_head"] = val
        elif flag == "--live-head":
            live_head = val
        elif flag == "--head-ref":
            inline["head_ref"] = val
        elif flag == "--repo":
            repo = val
        elif flag == "--now":
            try:
                now = float(val)
            except ValueError:
                print(f"LEASE REFUSE {name}: invalid --now {val!r}", file=sys.stderr)
                return 2
        else:
            print(f"LEASE REFUSE {name}: unknown option {flag!r}", file=sys.stderr)
            return 2
    if lease_file is not None:
        if any(k in inline for k in ("owner_session", "end_time", "sign_of_effect")):
            print(f"LEASE REFUSE {name}: pass either a lease file or inline lease fields, not both", file=sys.stderr)
            return 2
        rc, line = evaluate_lease_file(Path(lease_file), repo=repo, now=now, live_head=live_head,
                                       name=None if name == "loop" else name)
    else:
        rc, line = evaluate_lease(inline, name=name, repo=repo, now=now, live_head=live_head)
    print(line, file=sys.stdout if rc == 0 else sys.stderr)
    return rc


def _run_check_leases(state: str, argv: list[str]) -> int:
    now: float | None = None
    i = 0
    while i < len(argv):
        if argv[i] == "--now" and i + 1 < len(argv):
            try:
                now = float(argv[i + 1])
            except ValueError:
                print(f"LEASE REFUSE leases: invalid --now {argv[i + 1]!r}", file=sys.stderr)
                return 2
            i += 2
        else:
            print(f"LEASE REFUSE leases: unknown option {argv[i]!r}", file=sys.stderr)
            return 2
    if not state:
        print("LEASE REFUSE leases: missing --state or HPO_STATE_DIR", file=sys.stderr)
        return 2
    st = Path(state)
    repo = None
    try:
        rtxt = (st / "orch-checkout").read_text().strip()
        if rtxt and Path(rtxt).is_dir():
            repo = rtxt
    except OSError:
        pass
    results = check_leases(st, repo=repo, now=now)
    worst = 0
    for rc, line in results:
        print(line, file=sys.stdout if rc == 0 else sys.stderr)
        if rc == 2:
            worst = 2
        elif rc == 1 and worst == 0:
            worst = 1
    return worst


def self_test() -> int:
    import tempfile

    passed = failed = 0

    def ck(label: str, cond: bool) -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {label}")
        else:
            failed += 1
            print(f"  FAIL {label}")

    now = 1_800_000_000.0
    future_iso = _fmt_utc(now + 3600)
    past_iso = _fmt_utc(now - 10)
    day_ago_iso = _fmt_utc(now - 86400)
    h1, h2 = "a" * 40, "b" * 40

    # 1. Missing / malformed lease fields are refused (rc 2).
    ck("missing lease object refuses rc 2",
       evaluate_lease(None, now=now)[0] == 2 and evaluate_lease({}, now=now)[0] == 2)
    for field in ("owner_session", "end_time", "sign_of_effect"):
        base = {"owner_session": "orch-s13", "end_time": future_iso, "sign_of_effect": "relay-log"}
        del base[field]
        rc, msg = evaluate_lease(base, now=now)
        ck(f"missing {field} refuses rc 2 naming field", rc == 2 and field in msg)
    ck("blank owner_session and multiline sign_of_effect refuse rc 2",
       evaluate_lease({"owner_session": "  ", "end_time": future_iso, "sign_of_effect": "a"}, now=now)[0] == 2
       and evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": "a\nb"}, now=now)[0] == 2
       and evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": ["a"]}, now=now)[0] == 2)
    ck("naive, bool, zero and non-finite end_time refuse rc 2",
       evaluate_lease({"owner_session": "s", "end_time": "2027-01-01T00:00:00", "sign_of_effect": "e"}, now=now)[0] == 2
       and evaluate_lease({"owner_session": "s", "end_time": True, "sign_of_effect": "e"}, now=now)[0] == 2
       and evaluate_lease({"owner_session": "s", "end_time": 0, "sign_of_effect": "e"}, now=now)[0] == 2
       and evaluate_lease({"owner_session": "s", "end_time": float("nan"), "sign_of_effect": "e"}, now=now)[0] == 2)

    # 2. Expired end_time ends (rc 1).
    rc, msg = evaluate_lease({"owner_session": "s", "end_time": past_iso, "sign_of_effect": "e"}, now=now)
    ck("expired lease ends rc 1", rc == 1 and "expired" in msg)

    # 3. Pinned head that has moved ends (rc 1); unreadable or unresolvable head refuses (rc 2).
    rc, msg = evaluate_lease(
        {"name": "pr-waiter", "owner_session": "s", "end_time": future_iso,
         "sign_of_effect": "pr-head-settled", "pinned_head": h1, "live_head": h2},
        now=now,
    )
    ck("moved head (inline live_head) ends rc 1", rc == 1 and "head moved" in msg and h1[:12] in msg and h2[:12] in msg)
    ck("unmoved head (exact and short prefix) passes rc 0",
       evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": "e",
                       "pinned_head": h1, "live_head": h1}, now=now)[0] == 0
       and evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": "e",
                           "pinned_head": h1[:12], "live_head": h1}, now=now)[0] == 0)
    ck("pinned_head without head_ref or live_head refuses rc 2",
       evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": "e",
                       "pinned_head": h1}, now=now)[0] == 2)
    ck("invalid pinned_head refuses rc 2",
       evaluate_lease({"owner_session": "s", "end_time": future_iso, "sign_of_effect": "e",
                       "pinned_head": "not-a-sha", "live_head": h1}, now=now)[0] == 2)

    # 4. Real throwaway repo head_ref check, relay loop, 24h-silent watcher, and report() hook integration.
    sys.path.insert(0, str(SEAT.parents[2] / "tests"))
    from throwaway_git import throwaway_git_init

    with tempfile.TemporaryDirectory(prefix="liveness-st-") as td:
        tmp = Path(td)
        repo = tmp / "repo"
        throwaway_git_init(repo, "-q", "-b", "main")
        (repo / "a").write_text("1\n")
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "add", "a"], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c1"], check=True)
        c1 = (_git(str(repo), "rev-parse", "HEAD") or "").strip()
        (repo / "a").write_text("2\n")
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "add", "a"], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c2"], check=True)
        c2 = (_git(str(repo), "rev-parse", "HEAD") or "").strip()

        rc_moved, msg_moved = evaluate_lease(
            {"name": "head-ref-waiter", "owner_session": "orch-s13", "end_time": future_iso,
             "sign_of_effect": "head-settled", "pinned_head": c1, "head_ref": "refs/heads/main"},
            repo=str(repo), now=now,
        )
        ck("moved head via git head_ref ends rc 1", rc_moved == 1 and "head moved" in msg_moved)
        rc_same, _ = evaluate_lease(
            {"name": "head-ref-ok", "owner_session": "orch-s13", "end_time": future_iso,
             "sign_of_effect": "head-settled", "pinned_head": c2, "head_ref": "refs/heads/main"},
            repo=str(repo), now=now,
        )
        ck("null control: unmoved git head_ref passes rc 0", rc_same == 0)
        rc_unr, _ = evaluate_lease(
            {"name": "head-ref-missing", "owner_session": "orch-s13", "end_time": future_iso,
             "sign_of_effect": "head-settled", "pinned_head": c1, "head_ref": "refs/heads/nope"},
            repo=str(repo), now=now,
        )
        ck("unreadable git head_ref refuses rc 2", rc_unr == 2)

        # Healthy relay loop lease + 24h-silent watcher lease + moved-head lease in state/leases/
        st = tmp / "state"
        (st / "leases").mkdir(parents=True)
        (st / "orch-checkout").write_text(f"{repo}\n")
        (st / "digest").mkdir()
        (st / "digest" / "digest.txt").write_text("OWED none 0\n")
        (st / "beatd").mkdir()
        (st / "beatd" / "journal.log").write_text("")
        relay_log = st / "cloud-relay.log"
        relay_log.write_text("pass\n")
        os.utime(relay_log, (now, now))
        wlog = st / "watcher.log"
        wlog.write_text("started\n")
        os.utime(wlog, (now - 86400, now - 86400))

        (st / "leases" / "cloud-relay.json").write_text(json.dumps({
            "name": "cloud-relay", "kind": "relay", "owner_session": "orch-s13",
            "end_time": future_iso, "sign_of_effect": "cloud-relay.log", "log": str(relay_log),
        }))
        (st / "leases" / "quiet-watcher.json").write_text(json.dumps({
            "name": "quiet-watcher", "kind": "watcher", "owner_session": "orch-s13",
            "end_time": future_iso, "sign_of_effect": "pr-alert",
            "log": str(wlog), "last_write_at": day_ago_iso,
        }))
        (st / "leases" / "pr-waiter.json").write_text(json.dumps({
            "name": "pr-waiter", "owner_session": "orch-s13", "end_time": future_iso,
            "sign_of_effect": "pr-head-settled", "pinned_head": c1, "head_ref": "refs/heads/main",
        }))
        (st / "leases" / "bad.json").write_text("{not json\n")

        import contextlib
        import io
        ck("relay loop lease passes rc 0", evaluate_lease_file(st / "leases" / "cloud-relay.json", now=now)[0] == 0)
        ck("24h-silent watcher lease passes rc 0 (silence alone never ends a loop)",
           evaluate_lease_file(st / "leases" / "quiet-watcher.json", now=now)[0] == 0)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            ck("CLI --check-leases returns 2 when malformed lease exists alongside ended/ok leases",
               _run_check_leases(str(st), ["--now", str(now)]) == 2)
            ck("CLI --check-lease rejects mixing file and inline owner_session",
               _run_check_lease([str(st / "leases" / "cloud-relay.json"), "--owner-session", "x"]) == 2)
            ck("CLI --check-lease rejects inline numeric epoch in the past",
               _run_check_lease(["--owner-session", "s", "--end-time", str(int(now - 5)),
                                 "--sign-of-effect", "e", "--now", str(now)]) == 1)
            ck("CLI --check-lease accepts inline numeric epoch in the future",
               _run_check_lease(["--owner-session", "s", "--end-time", str(int(now + 60)),
                                 "--sign-of-effect", "e", "--now", str(now)]) == 0)
        lines = report(st, "SessionStart", "", now)
        ck("report() emits END loop for moved head and REFUSE loop for unreadable lease, nothing for relay or 24h-silent watcher",
           any("END loop pr-waiter: head moved" in ln for ln in lines)
           and any("REFUSE loop bad: unreadable lease" in ln for ln in lines)
           and not any("DEAD relay" in ln for ln in lines)
           and not any("END loop cloud-relay" in ln or "REFUSE loop cloud-relay" in ln for ln in lines)
           and not any("quiet-watcher" in ln for ln in lines))

    print(f"liveness self-test: {passed + failed} checks, {failed} failed")
    return 0 if failed == 0 else 1


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    state = os.environ.get("HPO_STATE_DIR", "")
    if argv[:1] == ["--state"] and len(argv) > 1:
        state, argv = argv[1], argv[2:]
    if argv[:1] == ["--check-lease"]:
        return _run_check_lease(argv[1:])
    if argv[:1] == ["--check-leases"]:
        return _run_check_leases(state, argv[1:])
    if not state:
        return 0
    if argv[:1] == ["--prove"] and len(argv) > 1:
        return prove(Path(state), argv[1])
    event, transcript = "", ""
    try:
        if not sys.stdin.isatty():
            p = json.loads(sys.stdin.read() or "{}")
            if isinstance(p, dict):
                event = str(p.get("hook_event_name") or "")
                transcript = str(p.get("transcript_path") or "")
    except (ValueError, OSError):
        pass
    try:
        lines = report(Path(state), event, transcript, time.time())
    except Exception as e:  # a hook never fails the session
        lines = [f"UNREADABLE liveness hook: {type(e).__name__}"]
    if lines:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
