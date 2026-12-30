#!/usr/bin/env python3
"""SessionStart and PostCompact hook: say what the orchestrator must restart or re-read.

    python3 -I tools/audit/seat/hooks/liveness.py [--state DIR]      (payload JSON on stdin)
    python3 -I tools/audit/seat/hooks/liveness.py --check-lease [FILE] [--name N]
        [--owner-session S --end-time T --sign-of-effect E]
        [--pinned-head H] [--live-head L | --head-ref R] [--repo DIR] [--now EPOCH]
        [--register OUT]
    python3 -I tools/audit/seat/hooks/liveness.py --watch-lease REGISTERED --pid PARENT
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
--check-lease --register OUT also writes a valid lease to OUT, where --check-leases and
--watch-lease read it; a lease FILE is read there again each time, so its owner renews in it.
--watch-lease runs as a child of the loop and ends it (`watch_lease` states when).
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


LEASE_NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
MAX_LEASE_SECONDS = 30 * 86400
SLEEP_GAP_S = 60.0
WATCH_POLL_S = 5.0
# Readings in a row that may fail before the watcher ends its loop: 5 minutes at WATCH_POLL_S (a
# reading that hangs adds up to 20 s each), longer than a network fault or a half-written file.
MAX_FAILED_READINGS = 60
# What an owner gets to renew in once the machine is awake again. It acts only when its own wake
# loop fires, at most 5 minutes apart, so this holds two of those passes.
WAKE_GRACE_S = 600.0


def _single_line_text(val: object) -> str | None:
    if not isinstance(val, str):
        return None
    if "\n" in val or "\r" in val:
        return None
    s = val.strip()
    return s or None


def _fmt_utc(ts: float) -> str:
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
    except (OverflowError, OSError, ValueError):
        return str(ts)


def _git_timeout(repo: str, timeout: float, *args: str) -> tuple[int, str]:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=timeout, env=env)
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 128, ""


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
    try:
        ts = dt.timestamp()
    except (ValueError, OverflowError, OSError):
        return None
    return ts if math.isfinite(ts) and ts > 0 else None


def _is_sha(s: str) -> bool:
    return 7 <= len(s) <= 40 and set(s) <= set("0123456789abcdef")


def _heads_match(pinned: str, live: str) -> bool:
    if len(pinned) == len(live):
        return pinned == live
    short, full = (pinned, live) if len(pinned) < len(live) else (live, pinned)
    return full.startswith(short)


def _ls_remote_head(repo: str, remote_ref: str) -> str | None:
    rc, out = _git_timeout(repo, 15.0, "ls-remote", "--exit-code", "origin", remote_ref)
    for ln in out.splitlines() if rc == 0 else []:
        sha, _, ref = ln.partition("\t")
        if ref.strip() == remote_ref and _is_sha(sha):
            return sha
    return None


def _resolve_head_ref(lease_repo: str, head_ref: str) -> tuple[str | None, str | None]:
    """The head `head_ref` names now. Where origin can hold it, only origin answers: a local
    ref is as old as the last fetch, so it never stands in for an origin that does not."""
    if not lease_repo:  # git -C "" would read the caller's own directory
        return None, f"head unreadable ({head_ref}: no repo)"
    remote_ref = re.sub(r"^(refs/remotes/)?origin/", "refs/heads/", head_ref)
    if remote_ref != head_ref or (
            head_ref.startswith(("refs/heads/", "refs/tags/", "refs/pull/"))
            and _git_timeout(lease_repo, 5.0, "remote", "get-url", "origin")[0] == 0):
        sha = _ls_remote_head(lease_repo, remote_ref)
        return (sha, None) if sha else (None, f"head unreadable (origin {remote_ref})")
    cand = (_git(lease_repo, "rev-parse", "--verify", head_ref) or "").strip()
    return (cand, None) if _is_sha(cand) else (None, f"head unreadable ({head_ref})")


def _resolve_live_head(lease: dict, repo: str | None) -> tuple[str | None, str | None]:
    if "live_head" in lease and lease["live_head"] is not None:
        raw = lease["live_head"]
        cand = raw.strip() if isinstance(raw, str) else ""
        return (cand, None) if _is_sha(cand) else (None, "invalid live_head")
    head_ref = _single_line_text(lease.get("head_ref"))
    if head_ref is not None:
        lease_repo = _single_line_text(lease.get("repo")) or repo or ""
        return _resolve_head_ref(lease_repo, head_ref)
    return None, "pinned_head requires head_ref or live_head"


def evaluate_lease(lease: object, *, name: str = "loop", repo: str | None = None,
                   now: float | None = None, last_check: float | None = None,
                   renew_used: bool = False) -> tuple[int, str]:
    """Validate one loop lease.

    Returns (rc, line):
      0  LEASE OK <name> owner=... end=... effect=...
         or LEASE RENEW <name>: end_time passed during sleep; 1 pass to renew
      1  LEASE END <name>: expired or pinned head moved
      2  LEASE REFUSE <name>: missing, malformed, excessive or unreadable lease/head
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
    if end_ts - now_ts > MAX_LEASE_SECONDS:
        return 2, f"LEASE REFUSE {nm}: end_time exceeds max lease duration ({MAX_LEASE_SECONDS // 86400}d)"
    end_label = _fmt_utc(end_ts)
    if end_ts <= now_ts:
        if (not renew_used and last_check is not None
                and last_check < end_ts and (now_ts - last_check) >= SLEEP_GAP_S):
            gap = int(now_ts - last_check)
            return 0, f"LEASE RENEW {nm}: end_time passed during sleep (end={end_label}, gap={gap}s); 1 pass to renew"
        return 1, f"LEASE END {nm}: lease expired (end={end_label})"
    if "pinned_head" in lease and lease["pinned_head"] is not None:
        raw_pin = lease["pinned_head"]
        pinned = raw_pin.strip() if isinstance(raw_pin, str) else ""
        if not _is_sha(pinned):
            return 2, f"LEASE REFUSE {nm}: invalid pinned_head"
        live, err = _resolve_live_head(lease, repo)
        if err is not None or live is None:
            return 2, f"LEASE REFUSE {nm}: {err or 'head unreadable'}"
        if not _heads_match(pinned, live):
            return 1, f"LEASE END {nm}: head moved ({pinned[:12]} -> {live[:12]})"
    return 0, f"LEASE OK {nm} owner={owner} end={end_label} effect={effect}"


def _lease_state_path(path: Path) -> Path:
    return path.parent / ".state" / f"{path.stem}.state"


def _read_lease_state(sf: Path) -> dict:
    try:
        d = json.loads(sf.read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_lease_state(sf: Path, last_check: float, grace_for: str | None) -> None:
    try:
        sf.parent.mkdir(parents=True, exist_ok=True)
        tmp = sf.with_name(f".{sf.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps({"last_check": last_check, "grace_for": grace_for}) + "\n")
        os.replace(tmp, sf)
    except OSError:
        pass


def load_lease(path: Path) -> tuple[dict | None, str]:
    """(lease, "") or (None, why). A registration naming a `source_lease` stands for that file as
    it reads now, never for the copy: its owner renews in the file."""
    try:
        data = json.loads(path.read_text())
        if isinstance(data, dict) and data.get("source_lease"):
            data = {"name": data.get("name"), "repo": data.get("repo"), **json.loads(Path(data["source_lease"]).read_text())}
        if not isinstance(data, dict):
            raise TypeError
        return data, ""
    except (OSError, ValueError, TypeError) as e:
        return None, f"unreadable lease ({type(e).__name__})"


def evaluate_lease_file(path: Path, *, repo: str | None = None, now: float | None = None,
                        record_state: bool = False) -> tuple[int, str]:
    data, err = load_lease(path)
    if data is None:
        return 2, f"LEASE REFUSE {path.stem}: {err}"
    sf = _lease_state_path(path) if record_state else None
    saved = _read_lease_state(sf) if sf is not None else {}
    last = saved.get("last_check")
    last_check = float(last) if isinstance(last, (int, float)) and not isinstance(last, bool) else None
    end_ts = parse_end_time(data.get("end_time"))
    now_ts = time.time() if now is None else now
    end_label = _fmt_utc(end_ts) if end_ts is not None and end_ts - now_ts <= MAX_LEASE_SECONDS else None
    renew_used = end_label is not None and saved.get("grace_for") == end_label
    rc, line = evaluate_lease(data, name=path.stem, repo=repo, now=now_ts, last_check=last_check, renew_used=renew_used)
    if sf is not None:
        if line.startswith("LEASE OK "):
            _write_lease_state(sf, now_ts, None)
        elif line.startswith("LEASE RENEW "):
            _write_lease_state(sf, now_ts, end_label)
        elif line.startswith("LEASE END "):
            _write_lease_state(sf, now_ts, saved.get("grace_for"))
    return rc, line


def check_leases(state: Path, *, repo: str | None = None, now: float | None = None) -> list[tuple[int, str]]:
    ldir = state / "leases"
    if not ldir.is_dir():
        return []
    return [evaluate_lease_file(p, repo=repo, now=now, record_state=True)
            for p in sorted(ldir.glob("*.json")) if p.is_file()]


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
        elif lline.startswith("LEASE RENEW "):
            out.append("RENEW loop " + lline[len("LEASE RENEW "):])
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


def _parse_finite_float(raw: str) -> float | None:
    try:
        v = float(raw)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def _run_check_lease(argv: list[str]) -> int:
    lease_file: str | None = None
    inline: dict[str, object] = {}
    name = "loop"
    repo: str | None = None
    register: str | None = None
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
            inline["live_head"] = val
        elif flag == "--head-ref":
            inline["head_ref"] = val
        elif flag == "--repo":
            repo = val
        elif flag == "--register":
            register = val
        elif flag == "--now":
            now = _parse_finite_float(val)
            if now is None:
                print(f"LEASE REFUSE {name}: invalid --now {val!r}", file=sys.stderr)
                return 2
        else:
            print(f"LEASE REFUSE {name}: unknown option {flag!r}", file=sys.stderr)
            return 2
    lease: dict | None = inline
    if lease_file is not None:
        if inline:  # a second place to look would be a field the running loop's watcher never reads again
            print(f"LEASE REFUSE {name}: pass either a lease file or inline lease fields, not both", file=sys.stderr)
            return 2
        lease, err = load_lease(Path(lease_file))
        if lease is None:
            print(f"LEASE REFUSE {name}: {err}", file=sys.stderr)
            return 2
    rc, line = evaluate_lease(lease, name=name, repo=repo, now=now)
    if rc == 0 and register is not None:
        record = {"name": name, "repo": repo, **lease}
        if lease_file is not None:
            record["source_lease"] = str(Path(lease_file).resolve())
        out = Path(register)
        tmp = out.with_name(f".{out.name}.{os.getpid()}.tmp")
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(json.dumps(record, sort_keys=True) + "\n")
            os.replace(tmp, out)
        except OSError as e:
            rc, line = 2, f"LEASE REFUSE {name}: could not register at {out} ({type(e).__name__})"
    print(line, file=sys.stdout if rc == 0 else sys.stderr)
    return rc


def _run_check_leases(state: str, argv: list[str]) -> int:
    now: float | None = None
    i = 0
    while i < len(argv):
        flag = argv[i]
        if flag == "--now":
            if i + 1 >= len(argv):
                print("LEASE REFUSE leases: --now needs a value", file=sys.stderr)
                return 2
            now = _parse_finite_float(argv[i + 1])
            if now is None:
                print(f"LEASE REFUSE leases: invalid --now {argv[i + 1]!r}", file=sys.stderr)
                return 2
            i += 2
        else:
            print(f"LEASE REFUSE leases: unknown option {flag!r}", file=sys.stderr)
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


def watch_lease(registered: Path, pid: int, poll_s: float) -> int:
    """End the loop `pid`, this process's parent, by SIGTERM when its lease has ended.

    One reading each `poll_s`. The loop ends when its end time has passed, when its pinned head reads
    as moved, or after MAX_FAILED_READINGS readings in a row that failed. A single failed reading
    is logged and read again; the last good lease's end time holds meanwhile. An end time that passed
    while the machine slept ends it only WAKE_GRACE_S after the wake, unless the lease is renewed.
    The parent is compared, not probed by number: once it is gone its number may be a stranger's."""
    import signal
    good: dict = {}
    failed, last_wall, grace_until, ended = 0, time.time(), -math.inf, ""
    while os.getppid() == pid:
        wall = time.time()
        lease, err = load_lease(registered)
        rc, line = (2, f"LEASE REFUSE {registered.stem}: {err}") if lease is None else \
            evaluate_lease({**lease, "pinned_head": None}, name=registered.stem, now=wall)
        if lease is not None and rc != 2:
            good = lease
            if rc == 0:  # an end time that passed is judged below, with the grace
                rc, line = evaluate_lease(lease, name=registered.stem, now=wall)
                ended = line if rc == 1 else ""
        failed = failed + 1 if rc == 2 else 0
        if failed:
            print(f"train.sh: {line}; failed reading {failed} of {MAX_FAILED_READINGS}", flush=True)
            if failed >= MAX_FAILED_READINGS:
                ended = line
        end = parse_end_time(good.get("end_time")) or math.inf
        if not ended and end <= wall:
            nm = f"{good.get('name') or registered.stem}"
            if last_wall < end and wall - last_wall >= SLEEP_GAP_S:
                grace_until = time.monotonic() + WAKE_GRACE_S
                print(f"train.sh: LEASE RENEW {nm}: end_time passed during sleep (end={_fmt_utc(end)}, "
                      f"gap={int(wall - last_wall)}s); {int(WAKE_GRACE_S)} s to renew", flush=True)
            if time.monotonic() >= grace_until:
                ended = f"LEASE END {nm}: lease expired (end={_fmt_utc(end)})"
        if ended:
            print(f"train.sh: {ended}; ending pid {pid}", flush=True)
            if os.getppid() == pid:
                os.kill(pid, signal.SIGTERM)
            return 1
        last_wall = wall
        left = end - time.time()
        time.sleep(max(0.05, min(poll_s, left)) if left > 0 else poll_s)
    return 0


def _run_watch_lease(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="liveness.py --watch-lease")
    ap.add_argument("registered", type=Path)
    ap.add_argument("--pid", type=int, required=True)
    a = ap.parse_args(argv)
    return watch_lease(a.registered, a.pid, min(60.0, max(0.05, _env_min("HPO_LOOP_POLL_S", WATCH_POLL_S))))


def _self_test_b5(ck, now: float, h1: str, st: Path) -> None:
    import contextlib
    import io
    fut = _fmt_utc(now + 3600)
    ck("non-object list/str/int leases refuse rc 2",
       all(evaluate_lease(bad, now=now)[0] == 2 for bad in ([], "x", 42)))
    list_f = st / "leases" / "list.tmp"
    list_f.write_text("[]\n")
    ck("non-object JSON list lease file refuses rc 2", evaluate_lease_file(list_f, now=now)[0] == 2)
    ck("end_time upper limit rejects year 9999, 1e300, and epoch-ms without raising",
       all(evaluate_lease({"owner_session": "s", "end_time": v, "sign_of_effect": "e"}, now=now)[0] == 2
           for v in ("9999-12-31T23:59:59Z", 1e300, 1_800_000_000_000)))
    ck("invalid live_head refuses rc 2",
       evaluate_lease({"owner_session": "s", "end_time": fut, "sign_of_effect": "e",
                           "pinned_head": h1, "live_head": "not-a-sha"}, now=now)[0] == 2)
    ok_st = st.parent / "b5-ok-state"
    (ok_st / "leases").mkdir(parents=True, exist_ok=True)
    (ok_st / "leases" / "ok.json").write_text(json.dumps(
        {"name": "ok", "owner_session": "s", "end_time": fut, "sign_of_effect": "e"}
    ))
    def _cap(fn, *a):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            return fn(*a), err.getvalue()
    rc, err = _cap(_run_check_lease, ["--owner-session", "s", "--end-time", fut, "--sign-of-effect", "e", "--bogus", "x"])
    ck("CLI --check-lease rejects unknown option", rc == 2 and "unknown option" in err)
    rc, err = _cap(_run_check_lease, ["--owner-session"])
    ck("CLI --check-lease rejects flag without value", rc == 2 and "needs a value" in err)
    ck("CLI --check-lease rejects invalid --now (abc, nan, inf)",
       all((r := _cap(_run_check_lease, ["--owner-session", "s", "--end-time", fut, "--sign-of-effect", "e", "--now", bad]))[0] == 2
           and "invalid --now" in r[1] for bad in ("abc", "nan", "inf")))
    rc, err = _cap(_run_check_lease, ["--owner-session", "s", "--end-time", fut, "--sign-of-effect", "e",
                                      "--pinned-head", h1, "--live-head", "nope"])
    ck("CLI --check-lease rejects invalid --live-head", rc == 2 and "invalid live_head" in err)
    rc1, e1 = _cap(_run_check_leases, str(ok_st), ["--bogus"])
    rc2, e2 = _cap(_run_check_leases, str(ok_st), ["--now"])
    ck("CLI --check-leases rejects unknown option and --now without value",
       rc1 == 2 and "unknown option" in e1 and rc2 == 2 and "needs a value" in e2)
    ck("CLI --check-leases rejects invalid --now (abc, nan, inf)",
       all((r := _cap(_run_check_leases, str(ok_st), ["--now", bad]))[0] == 2
           and "invalid --now" in r[1] for bad in ("abc", "nan", "inf")))
    rc, err = _cap(_run_check_leases, "", [])
    ck("CLI --check-leases rejects missing state folder", rc == 2 and "missing --state" in err)


def _self_test_origin_and_sleep(ck, tmp: Path, now: float, throwaway_git_init) -> None:
    import signal
    fut = _fmt_utc(now + 3600)
    o, c = tmp / "orig", tmp / "clone"
    throwaway_git_init(o, "-q", "-b", "main")
    (o / "f").write_text("1\n")
    subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "add", "f"], check=True)
    subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c1"], check=True)
    c1 = (_git(str(o), "rev-parse", "HEAD") or "").strip()
    subprocess.run(["git", "clone", "-q", str(o), str(c)], check=True)
    rc_ok, _ = evaluate_lease({"owner_session": "s", "end_time": fut, "sign_of_effect": "e",
                               "pinned_head": c1, "head_ref": "refs/remotes/origin/main"}, repo=str(c), now=now)
    (o / "f").write_text("2\n")
    subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "add", "f"], check=True)
    subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c2"], check=True)
    rc_mv, msg_mv = evaluate_lease({"owner_session": "s", "end_time": fut, "sign_of_effect": "e",
                                    "pinned_head": c1, "head_ref": "refs/remotes/origin/main"}, repo=str(c), now=now)
    ck("moved head on origin (no local fetch) ends rc 1; unmoved null control passes rc 0",
       rc_ok == 0 and rc_mv == 1 and "head moved" in msg_mv)
    # Sleep renewal: 1 pass to renew when end_time passes during sleep; 2nd pass ends; no-sleep ends immediately.
    sl = tmp / "sleep-st"
    (sl / "leases").mkdir(parents=True)
    lf = sl / "leases" / "w.json"
    lf.write_text(json.dumps({"name": "w", "owner_session": "s", "end_time": now + 3600, "sign_of_effect": "e"}))
    p0 = check_leases(sl, now=now)
    p1 = check_leases(sl, now=now + 10800)
    p2 = check_leases(sl, now=now + 10860)
    ck("sleep renewal grants 1 pass (LEASE RENEW rc 0), then ends on pass 2 (rc 1)",
       p0[0][0] == 0 and p0[0][1].startswith("LEASE OK ")
       and p1[0][0] == 0 and p1[0][1].startswith("LEASE RENEW ")
       and p2[0][0] == 1 and p2[0][1].startswith("LEASE END "))
    # Renewed before next pass clears grace and returns OK.
    lf.write_text(json.dumps({"name": "w", "owner_session": "s", "end_time": now + 14400, "sign_of_effect": "e"}))
    p_ren = check_leases(sl, now=now + 10860)
    ck("sleep renewal null control: renewed lease passes rc 0 LEASE OK",
       p_ren[0][0] == 0 and p_ren[0][1].startswith("LEASE OK "))
    # No sleep gap (20s < 60s) and no prior check both end immediately.
    no_sleep = evaluate_lease({"name": "n", "owner_session": "s", "end_time": now + 3600, "sign_of_effect": "e"},
                              now=now + 3610, last_check=now + 3590)
    no_prev = evaluate_lease({"name": "n", "owner_session": "s", "end_time": now + 3600, "sign_of_effect": "e"},
                             now=now + 10800, last_check=None)
    ck("expiry without sleep gap or without prior check ends immediately rc 1",
       no_sleep[0] == 1 and no_prev[0] == 1)
    _self_test_head_ref(ck, tmp, now, o, c, c1)


def _self_test_head_ref(ck, tmp: Path, now: float, o: Path, c: Path, c1: str) -> None:
    """Every local ref of clone `c` holds the pin, so an answer taken from one reads as OK."""
    def said(ref: str, repo: Path | None = c) -> str:
        return evaluate_lease({"owner_session": "s", "end_time": now + 3600, "sign_of_effect": "e",
                               "pinned_head": c1, "head_ref": ref}, repo=repo and str(repo), now=now)[1]
    subprocess.run(["git", "-C", str(c), "branch", "gone"], check=True)
    ck("a head origin does not hold is unreadable, never the local ref's",
       "head unreadable" in said("refs/heads/gone") and "head unreadable" in said("origin/gone"))
    away = tmp / "orig-away"
    o.rename(away)
    ck("an unreachable origin is unreadable, never the local ref's",
       all("head unreadable" in said(r) for r in ("refs/heads/main", "origin/main", "refs/remotes/origin/main")))
    away.rename(o)
    lone = tmp / "lone"
    subprocess.run(["git", "clone", "-q", str(c), str(lone)], check=True)
    subprocess.run(["git", "-C", str(lone), "update-ref", "refs/keep/main", c1], check=True)
    subprocess.run(["git", "-C", str(lone), "remote", "remove", "origin"], check=True)
    subprocess.run(["git", "-C", str(lone), "update-ref", "refs/remotes/origin/main", c1], check=True)
    ck("without an origin remote an origin ref is unreadable; a local branch answers for itself",
       "head unreadable" in said("refs/remotes/origin/main", lone) and "LEASE OK" in said("refs/heads/main", lone))
    ck("a head_ref without a repo is refused, never read from the caller's directory", "no repo" in said("HEAD", None))


def _self_test_register(ck, tmp: Path) -> None:
    import contextlib
    import io
    reg, src = tmp / "reg" / "leases" / "train-1.json", tmp / "reg-src.json"
    fields = ["--owner-session", "s", "--end-time", str(time.time() + 3600), "--sign-of-effect", "e"]

    def cli(*argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                return main([*argv]), out.getvalue()
            except SystemExit as e:
                return int(str(e.code)), out.getvalue()
    rc, _ = cli("--check-lease", *fields, "--name", "train-1", "--register", str(reg))
    ck("--register writes the checked lease where --check-leases reads it",
       rc == 0 and cli("--check-leases", "--state", str(reg.parents[1]))[0] in (0, 2) and evaluate_lease_file(reg)[1].startswith("LEASE OK train-1 "))
    reg.unlink()
    rc, _ = cli("--check-lease", *fields[:4], "--register", str(reg))
    ck("a refused lease is not registered", rc == 2 and not reg.exists())
    src.write_text(json.dumps({"owner_session": "s", "end_time": time.time() + 3600, "sign_of_effect": "e"}))
    rc, _ = cli("--check-lease", str(src), "--name", "train-1", "--register", str(reg))
    ok = evaluate_lease_file(reg)[0]
    src.write_text(json.dumps({"owner_session": "s", "end_time": time.time() - 9, "sign_of_effect": "e"}))
    ck("a registered lease FILE is read in that file each time", (rc, ok, evaluate_lease_file(reg)[0]) == (0, 0, 1))
    ck("any field beside a lease FILE is refused, a pin too",
       all("not both" in cli("--check-lease", str(src), k, "a" * 40)[1]
           for k in ("--owner-session", "--end-time", "--sign-of-effect", "--pinned-head", "--head-ref", "--live-head")))
    rc, out = cli("--check-lease", str(tmp / "no-such.json"))
    ck("an unreadable lease FILE is refused by that name", rc == 2 and "unreadable lease (FileNotFoundError)" in out)
    rc, out = cli("--check-lease", *fields, "--register", str(src / "x" / "r.json"))
    ck("a lease that cannot be registered is refused", rc == 2 and "could not register" in out)
    ck("--watch-lease without its parent's pid is refused", cli("--watch-lease", str(reg))[0] == 2)


# The watched loop, and its child: the watcher with a short limit and grace, and a wall clock that a file moves.
_LOOP = """import os, subprocess, sys, time
subprocess.Popen([sys.executable, "-I", "-c", sys.argv[1], str(os.getpid()), *sys.argv[2:]]); time.sleep(90)"""
_WATCHER = """import importlib.util, pathlib, sys, time
pid, mod, reg, skew = sys.argv[1:]
spec = importlib.util.spec_from_file_location("lv", mod); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.MAX_FAILED_READINGS, m.WAKE_GRACE_S = 40, 5.0
real, nap, skew = time.time, time.sleep, pathlib.Path(skew)
time.time = lambda: real() + (10800 if skew.exists() else 0)
time.sleep = lambda s: (print("pass", flush=True), nap(s))
sys.exit(m.watch_lease(pathlib.Path(reg), int(pid), 0.1))"""


def _self_test_watch(ck, tmp: Path, o: Path, c: Path) -> None:
    import contextlib
    import io
    import signal
    from concurrent.futures import ThreadPoolExecutor
    head = (_git(str(o), "rev-parse", "HEAD") or "").strip()

    def lease(end_in: float, **more: object) -> str:
        return json.dumps({"owner_session": "s", "end_time": time.time() + end_in, "sign_of_effect": "e", **more})

    loops: list[Loop] = []

    class Loop:
        def __init__(self, nm: str, text: str) -> None:
            self.f, self.skew, self.out = tmp / f"w-{nm}.json", tmp / f"w-{nm}.skew", tmp / f"w-{nm}.log"
            self.put(text)
            with open(self.out, "w") as fh:
                self.p = subprocess.Popen([sys.executable, "-I", "-c", _LOOP, _WATCHER, str(Path(__file__).resolve()),
                                           str(self.f), str(self.skew)], stdout=fh, stderr=fh)
            loops.append(self)
            self.passes(1)

        def put(self, text: str) -> None:
            t = self.f.with_suffix(".new")
            t.write_text(text)
            t.replace(self.f)

        def passes(self, n: int) -> None:  # n more passes of the watcher, so no arm counts on its speed
            want, end = self.out.read_text().count("pass\n") + n, time.monotonic() + 20
            while time.monotonic() < end and self.p.poll() is None and self.out.read_text().count("pass\n") < want:
                time.sleep(0.05)

        def says(self, what: str, secs: float = 20) -> bool:
            end = time.monotonic() + secs
            while time.monotonic() < end and what not in self.out.read_text():
                time.sleep(0.05)
            return what in self.out.read_text()

        def ended(self, secs: float = 20) -> bool:
            try:
                return self.p.wait(secs) == -signal.SIGTERM
            except subprocess.TimeoutExpired:
                return False

        def runs(self, secs: float) -> bool:
            time.sleep(secs)
            return self.p.poll() is None

    def expiry() -> bool:
        w = Loop("expiry", lease(1))
        return w.ended() and w.says("lease expired", 0) and not w.says("to renew", 0)

    def torn(nm: str, bad: str) -> bool:  # a few bad readings, a good one, then bad ones for good
        w = Loop(nm, lease(3600))
        w.put(bad)
        once = w.says("failed reading 3 of 40")
        w.put(lease(3600))
        healthy = w.runs(5)  # longer than 40 failed passes take
        n = w.out.read_text().count("failed reading")
        w.put(bad)
        return once and healthy and n < 40 and w.ended() and w.says("failed reading 40 of 40", 0)

    def torn_past_end() -> bool:
        w = Loop("torn-end", lease(3600))
        w.put(lease(1.5))
        w.passes(2)
        w.put("{")
        return w.ended() and w.says("lease expired", 0) and not w.says("failed reading 40", 0)

    def origin() -> bool:
        w = Loop("origin", lease(3600, repo=str(c), pinned_head=head, head_ref="origin/main"))
        away = o.with_name("orig-out")
        o.rename(away)
        once = w.says("failed reading 2 of 40")
        away.rename(o)
        healthy = w.runs(2) and not w.says("failed reading 40", 0)
        subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c3"], check=True)
        return once and healthy and w.ended() and w.says("head moved", 0)

    def slept(renew: bool) -> bool:
        w = Loop(f"slept-{renew}", lease(3600))
        w.skew.touch()
        granted = w.says("5 s to renew") and w.runs(1)
        if renew:
            w.put(lease(10800 + 3600))
            return granted and w.runs(6)
        return granted and w.ended() and w.says("lease expired", 0)

    def stranger() -> bool:  # a live number that is not this process's parent
        w = Loop("stranger", lease(3600))
        past = tmp / "w-past.json"
        past.write_text(lease(-5))
        return watch_lease(past, w.p.pid, 0.1) == 0 and w.runs(0.3)

    cases = {
        "watcher: the end time ends the loop by SIGTERM, with no grace while awake": expiry,
        "watcher: a half-written lease is read again, and ends the loop after the stated number in a row": lambda: torn("half", "{"),
        "watcher: a lease that is no object likewise": lambda: torn("list", "[]"),
        "watcher: a lease without an end time likewise": lambda: torn("no-end", '{"owner_session": "s", "sign_of_effect": "e"}'),
        "watcher: a lease ending too far ahead likewise": lambda: torn("far", lease(MAX_LEASE_SECONDS * 2)),
        "watcher: an unreadable lease does not outlive the end time last read": torn_past_end,
        "watcher: an unreachable origin is read again; a moved head ends the loop": origin,
        "watcher: after a sleep past the end time the owner has the grace to renew, then the loop ends": lambda: slept(False),
        "watcher: a lease renewed in the grace keeps the loop": lambda: slept(True),
        "watcher: a number that is not its parent's is never signalled": stranger,
    }
    try:
        with ThreadPoolExecutor(len(cases)) as ex:
            for label, got in [(k, ex.submit(fn)) for k, fn in cases.items()]:
                ck(label, got.result())
    finally:
        for w in loops:
            w.p.kill()
            w.p.wait()
    # The parent goes while the last reading is judged: its number is not signalled either.
    past, sent, parents = tmp / "w-gone.json", [], iter([77, 1])
    past.write_text(lease(-5))
    real = os.getppid, os.kill
    os.getppid, os.kill = lambda: next(parents), lambda *a: sent.append(a)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = watch_lease(past, 77, 0.1)
    finally:
        os.getppid, os.kill = real
    ck("watcher: a parent that goes between the reading and the signal is not signalled", rc == 1 and sent == [])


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
        _self_test_b5(ck, now, h1, st)
        _self_test_origin_and_sleep(ck, tmp, now, throwaway_git_init)
        _self_test_register(ck, tmp)
        _self_test_watch(ck, tmp, tmp / "orig", tmp / "clone")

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
    if argv[:1] == ["--watch-lease"]:
        return _run_watch_lease(argv[1:])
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
