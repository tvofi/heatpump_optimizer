#!/usr/bin/env python3
"""SessionStart and PostCompact hook: say what the orchestrator must restart or re-read.

    python3 -I tools/audit/seat/hooks/liveness.py [--state DIR]      (payload JSON on stdin)
    python3 -I tools/audit/seat/hooks/liveness.py --check-lease --register OUT [--repo DIR]
        (--lease FILE | --owner-session S --end-time T --sign-of-effect E [--pinned-head H --head-ref R])
    python3 -I tools/audit/seat/hooks/liveness.py --watch-lease REGISTERED --pid PARENT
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
--check-lease runs without orch-checkout: it writes the lease to OUT and judges it there, rc 0
valid, rc 1 ended (expired or head moved), rc 2 refused (missing, malformed or unreadable). OUT is
the caller's to remove. The hook and --watch-lease read it again; a lease FILE is read in that
file each time, so its owner renews there. A head is what origin answers, never a local ref.
--watch-lease runs as a child of the loop and ends it (`watch_lease` states when).
"""
from __future__ import annotations

import contextlib
import datetime
import hashlib
import io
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


MAX_LEASE_SECONDS = 30 * 86400
SLEEP_GAP_S = 60.0
WATCH_POLL_S = 5.0
# Readings in a row that may fail before the watcher ends its loop: 5 minutes at WATCH_POLL_S (a
# reading that hangs adds up to 15 s each), longer than a network fault or a half-written file.
MAX_FAILED_READINGS = 60
# What an owner gets to renew in once the machine is awake again. It acts only when its own wake
# loop fires, at most 5 minutes apart, so this holds two of those passes.
WAKE_GRACE_S = 600.0


def _single_line_text(val: object) -> str | None:
    if not isinstance(val, str) or "\n" in val or "\r" in val:
        return None
    return val.strip() or None


def _fmt_utc(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))


def parse_end_time(val: object) -> float | None:
    """A positive finite epoch, as a number or its text, or a timezone-aware ISO-8601 timestamp."""
    if isinstance(val, bool) or not isinstance(val, (int, float, str)):
        return None
    try:
        ts = float(val)
    except OverflowError:
        return None
    except ValueError:
        try:
            dt = datetime.datetime.fromisoformat(re.sub(r"[Zz]$", "+00:00", str(val).strip()))
            if dt.tzinfo is None:
                return None  # naive timestamps are refused
            ts = dt.timestamp()
        except (ValueError, OverflowError, OSError):
            return None
    return ts if math.isfinite(ts) and ts > 0 else None


def origin_head(repo: str | None, head_ref: str) -> str | None:
    """What origin says `head_ref` is now; None is no answer, whatever the reason. No local ref
    is ever read: it is as old as the last fetch, so it could hide a move or invent one."""
    if not repo:  # git -C "" would read the caller's own directory
        return None
    ref = re.sub(r"^(refs/remotes/)?origin/", "refs/heads/", head_ref)
    try:
        r = subprocess.run(["git", "-C", repo, "ls-remote", "--exit-code", "origin", ref], capture_output=True,
                           text=True, timeout=15, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    for ln in r.stdout.splitlines() if r.returncode == 0 else []:
        sha, _, name = ln.partition("\t")
        if name == ref:
            return sha
    return None


def lease_end(lease: object, now: float) -> tuple[float | None, str]:
    """(the end time of a well-formed lease, "") or (None, why it is refused)."""
    if not isinstance(lease, dict):
        return None, "lease must be a JSON object"
    end = parse_end_time(lease.get("end_time"))
    bad = [k for k, ok in (("owner_session", _single_line_text(lease.get("owner_session"))), ("end_time", end),
                           ("sign_of_effect", _single_line_text(lease.get("sign_of_effect")))) if not ok]
    if bad or end is None:
        return None, f"missing/invalid {', '.join(bad)}"
    if end - now > MAX_LEASE_SECONDS:
        return None, f"end_time exceeds max lease duration ({MAX_LEASE_SECONDS // 86400}d)"
    return end, ""


def head_moved(lease: dict, repo: str | None = None) -> tuple[str, str]:
    """(how the pinned head moved, "" when it did not or none is pinned; why it cannot be read, or "")."""
    if lease.get("pinned_head") is None:
        return "", ""
    pin = _single_line_text(lease["pinned_head"]) or ""
    ref = _single_line_text(lease.get("head_ref"))
    if not (7 <= len(pin) <= 40 and set(pin) <= set("0123456789abcdef")):
        return "", "invalid pinned_head"
    if ref is None:
        return "", "pinned_head requires head_ref"
    live = origin_head(_single_line_text(lease.get("repo")) or repo, ref)
    if live is None:
        return "", f"head unreadable ({ref} at origin)"
    return ("" if live.startswith(pin) else f"head moved ({pin[:12]} -> {live[:12]})"), ""


def load_lease(path: Path) -> tuple[object, str]:
    """(lease, "") or (None, why). A registration that names a `source_lease` stands for that file as
    it reads now, so its owner renews there; the repo is always the registered one."""
    try:
        data = json.loads(path.read_text())
        if isinstance(data, dict) and data.get("source_lease"):
            data = {**json.loads(Path(data["source_lease"]).read_text()), "repo": data.get("repo")}
        return data, ""
    except (OSError, ValueError, TypeError) as e:
        return None, f"unreadable lease ({type(e).__name__})"


def evaluate_lease_file(path: Path, *, repo: str | None = None, now: float | None = None) -> tuple[int, str]:
    """0 `LEASE OK`; 1 `LEASE END`: expired or head moved; 2 `LEASE REFUSE`: malformed or unreadable.
    Silence (log mtime, last_write_at) is never consulted: silence alone never ends a loop."""
    now = time.time() if now is None else now
    lease, err = load_lease(path)
    end, err = (None, err) if err else lease_end(lease, now)
    if end is None or not isinstance(lease, dict):
        return 2, f"LEASE REFUSE {path.stem}: {err}"
    nm = _single_line_text(lease.get("name")) or path.stem
    moved, err = head_moved(lease, repo) if end > now else (f"lease expired (end={_fmt_utc(end)})", "")
    if err:
        return 2, f"LEASE REFUSE {nm}: {err}"
    if moved:
        return 1, f"LEASE END {nm}: {moved}"
    return 0, f"LEASE OK {nm} owner={lease['owner_session']} end={_fmt_utc(end)} effect={lease['sign_of_effect']}"


def check_leases(state: Path, *, repo: str | None = None, now: float | None = None) -> list[tuple[int, str]]:
    return [evaluate_lease_file(p, repo=repo, now=now) for p in sorted((state / "leases").glob("*.json"))]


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


def _run_check_lease(argv: list[str]) -> int:
    """Register the lease at OUT, then judge what stands there: the start check and the watcher read
    one record. The caller owns OUT and removes it, a refused one too."""
    import argparse
    ap = argparse.ArgumentParser(prog="liveness.py --check-lease", allow_abbrev=False)
    ap.add_argument("--register", type=Path, required=True)
    ap.add_argument("--repo")
    ap.add_argument("--lease", type=Path)
    for flag in ("--owner-session", "--end-time", "--sign-of-effect", "--pinned-head", "--head-ref"):
        ap.add_argument(flag)
    a = vars(ap.parse_args(argv))
    out, repo, file = a.pop("register"), a.pop("repo"), a.pop("lease")
    record = {k: v for k, v in a.items() if v is not None}
    if file is not None and record:  # which of the two the watcher should follow would be a guess
        rc, line = 2, f"LEASE REFUSE {out.stem}: pass either a lease file or inline lease fields, not both"
    else:
        if file is not None:
            record = {"source_lease": str(file.resolve())}
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({**record, "repo": repo}) + "\n")
            rc, line = evaluate_lease_file(out)
        except OSError as e:
            rc, line = 2, f"LEASE REFUSE {out.stem}: could not register at {out} ({type(e).__name__})"
    _safe_print(line, stream=sys.stderr if rc else sys.stdout)
    return rc


def _safe_print(line: str, stream=None, flush: bool = False) -> None:
    """Print a line without raising UnicodeEncodeError on lone surrogates."""
    st = sys.stdout if stream is None else stream
    enc = getattr(st, "encoding", None) or "utf-8"
    print(line.encode(enc, "replace").decode(enc), file=st, flush=flush)


def _say(line: str) -> None:
    """Print a watcher line; a log that cannot be written (a full disk) must not end the watcher."""
    try:
        _safe_print(line, flush=True)
    except OSError:
        pass


def watch_lease(registered: Path, pid: int, poll_s: float) -> int:
    """End the loop `pid`, this process's parent, by SIGTERM when its lease has ended.

    One reading each `poll_s`. The loop ends when its end time has passed, when its pinned head reads
    as moved, or after MAX_FAILED_READINGS readings in a row that failed. A single failed reading
    is logged and read again; the last good lease's end time holds meanwhile. An end time that passed
    while the machine slept ends it only WAKE_GRACE_S after the wake, unless the lease is renewed.
    The parent is compared, not probed by number: once it is gone its number may be a stranger's."""
    import signal
    nm, end, failed, last_wall, grace_until, ended = registered.stem, math.inf, 0, time.time(), -math.inf, ""
    while os.getppid() == pid:
        wall = time.time()
        lease, err = load_lease(registered)
        got, err = (None, err) if err else lease_end(lease, wall)
        if got is not None and isinstance(lease, dict):
            end = got
            if end > wall:
                ended, err = head_moved(lease)
        failed = failed + 1 if err else 0
        if err:
            _say(f"train.sh: LEASE REFUSE {nm}: {err}; failed reading {failed} of {MAX_FAILED_READINGS}")
            if failed >= MAX_FAILED_READINGS:
                ended = err
        if not ended and end <= wall:
            if last_wall < end and wall - last_wall >= SLEEP_GAP_S:  # once: a second sleep gets no new grace
                grace_until = time.monotonic() + WAKE_GRACE_S
                _say(f"train.sh: LEASE RENEW {nm}: end_time passed during sleep (end={_fmt_utc(end)}, "
                     f"gap={int(wall - last_wall)}s); {int(WAKE_GRACE_S)} s to renew")
            if time.monotonic() >= grace_until:
                ended = f"lease expired (end={_fmt_utc(end)})"
        if ended:
            _say(f"train.sh: LEASE END {nm}: {ended}; ending pid {pid}")
            if os.getppid() == pid:
                os.kill(pid, signal.SIGTERM)
            return 1
        last_wall = wall
        left = end - time.time()
        time.sleep(max(0.05, min(poll_s, left)) if left > 0 else poll_s)
    _say(f"train.sh: LEASE UNWATCHED {nm}: pid {pid} is not this watcher's parent")
    return 0


def _run_watch_lease(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="liveness.py --watch-lease")
    ap.add_argument("registered", type=Path)
    ap.add_argument("--pid", type=int, required=True)
    a = ap.parse_args(argv)
    # Under SLEEP_GAP_S with a reading that hangs, so a slow pass is never taken for a sleep.
    return watch_lease(a.registered, a.pid, min(30.0, max(0.05, _env_min("HPO_LOOP_POLL_S", WATCH_POLL_S))))


def _self_test_judge(ck, tmp: Path, o: Path, c: Path, commit) -> None:
    from throwaway_git import throwaway_git_clone
    now, f = time.time(), tmp / "judge.json"

    def said(repo: Path | None = c, **more: object) -> tuple[int, str]:
        lease = {"owner_session": "s", "end_time": now + 3600, "sign_of_effect": "e", **more}
        f.write_text(json.dumps({k: v for k, v in lease.items() if v != "ABSENT"}))
        return evaluate_lease_file(f, repo=repo and str(repo), now=now)

    def refused(why: str, **more: object) -> bool:
        rc, line = said(**more)
        return rc == 2 and why in line

    ck("a whole lease is OK, silent for a day or not", said(last_write_at=now - 86400)[0] == 0)
    for field in ("owner_session", "end_time", "sign_of_effect"):
        ck(f"without {field} it is refused, naming the field", refused(field, **{field: "ABSENT"}))
    ck("a blank, two-line or non-text field is refused",
       refused("owner_session", owner_session="  ") and refused("sign_of_effect", sign_of_effect="a\nb")
       and refused("sign_of_effect", sign_of_effect=["a"]))
    ck("a naive, boolean, zero, negative, non-finite or worded end time is refused",
       all(refused("invalid end_time", end_time=v) for v in (_fmt_utc(now + 86400)[:-1], True, 0, -5, float("nan"), "inf", 10**400, "soon", [1])))
    ck("an end time over the limit is refused",
       all(refused("exceeds", end_time=v) for v in ("9999-12-31T23:59:59Z", 1e300, 1_800_000_000_000, now + MAX_LEASE_SECONDS + 60)))
    ck("an end time in any spelling of the same moment is read; a past one ends",
       all(said(end_time=v)[0] == 0 for v in (str(int(now + 60)), _fmt_utc(now + 60),
           datetime.datetime.fromtimestamp(now + 60, datetime.timezone(datetime.timedelta(hours=5, minutes=30))).isoformat()))
       and said(end_time=now - 10)[0] == 1 and "expired" in said(end_time=_fmt_utc(now - 10))[1])
    for text in ("[]", '"x"', "42", "{not json"):
        f.write_text(text)
        ck(f"a lease file reading {text} is refused", evaluate_lease_file(f)[0] == 2)

    # Every local ref of the clone holds the first head, so an answer taken from one is a wrong answer.
    head = (_git(str(o), "rev-parse", "HEAD") or "").strip()
    refs = ("origin/main", "refs/remotes/origin/main", "refs/heads/main")
    ck("an unmoved head is OK, by its short name too",
       all(said(pinned_head=p, head_ref=r)[0] == 0 for r in refs for p in (head, head[:12])))
    ck("a pin that is no head, or has no head_ref, is refused",
       refused("invalid pinned_head", pinned_head="nope", head_ref=refs[0]) and refused("invalid pinned_head", pinned_head="", head_ref=refs[0])
       and refused("requires head_ref", pinned_head=head))
    ck("a pin without a repo is refused, never read in the caller's directory", refused("head unreadable", repo=None, pinned_head=head, head_ref="HEAD"))
    subprocess.run(["git", "-C", str(c), "branch", "gone"], check=True)
    ck("a head that origin does not hold is unreadable", all(refused("head unreadable", pinned_head=head, head_ref=r) for r in ("refs/heads/gone", "origin/gone", "main", "main\0")))
    run, limits = subprocess.run, []
    def hung(*a: object, **k: object) -> None: limits.append(k.get("timeout")); raise subprocess.TimeoutExpired("git", 15)
    subprocess.run = hung
    try: ck("an origin that hangs is no answer, and the reading is time-limited", origin_head(str(c), "origin/main") is None and limits == [15])
    finally: subprocess.run = run
    away = o.with_name("judge-away")
    o.rename(away)
    ck("a head is unreadable while origin does not answer", all(refused("head unreadable", pinned_head=head, head_ref=r) for r in refs))
    away.rename(o)
    lone = tmp / "lone"
    throwaway_git_clone(c, lone, "-q")
    subprocess.run(["git", "-C", str(lone), "remote", "remove", "origin"], check=True)
    subprocess.run(["git", "-C", str(lone), "update-ref", "refs/remotes/origin/main", head], check=True)
    ck("without an origin no local ref stands in for it", all(refused("head unreadable", repo=lone, pinned_head=head, head_ref=r) for r in refs))
    commit()
    ck("a head that moved on origin ends, with nothing fetched",
       all((got := said(pinned_head=head, head_ref=r))[0] == 1 and "head moved" in got[1] for r in refs))


def _self_test_register(ck, tmp: Path, c: Path) -> None:
    reg, src = tmp / "reg" / "leases" / "train-1.json", tmp / "reg-src.json"
    fields = ["--owner-session", "s", "--end-time", str(time.time() + 3600), "--sign-of-effect", "e"]
    base = {"owner_session": "s", "end_time": time.time() + 3600, "sign_of_effect": "e"}
    pin = {"pinned_head": (origin_head(str(c), "origin/main") or "")[:12], "head_ref": "origin/main"}

    def cli(*argv: str, out: Path = reg) -> tuple[int, str]:
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            try:
                return main(["--check-lease", "--register", str(out), "--repo", str(c), *argv]), said.getvalue()
            except SystemExit as e:
                return int(str(e.code)), said.getvalue()
    ck("inline fields are registered where check_leases reads them",
       cli(*fields)[0] == 0 and [x[1][:16] for x in check_leases(reg.parents[1])] == ["LEASE OK train-1"])
    ck("a missing field, an unknown option and an option without its value are refused",
       (cli(*fields[:4])[0], cli(*fields, "--bogus", "x")[0], cli("--owner-session")[0], cli(*fields, "--head", "x")[0]) == (2, 2, 2, 2))
    src.write_text(json.dumps(base))
    ok = cli("--lease", str(src))[0]
    src.write_text(json.dumps({**base, "end_time": time.time() - 9}))
    ck("a registered lease file is read in that file each time", (ok, evaluate_lease_file(reg)[0]) == (0, 1))
    for repo in (None, "", 7, str(tmp / "no-such")):
        src.write_text(json.dumps({**base, **pin, "repo": repo}))
        ck(f"the start and each later reading use the registered repo, not the file's {type(repo).__name__} {str(repo)[-7:]!r}",
           (cli("--lease", str(src))[0], evaluate_lease_file(reg)[0]) == (0, 0))
    ck("any field beside a lease file is refused, a pin too",
       all("not both" in cli("--lease", str(src), k, "a" * 40)[1]
           for k in ("--owner-session", "--end-time", "--sign-of-effect", "--pinned-head", "--head-ref")))
    src.write_text("[1]")
    ck("a registered lease file that reads as a list is refused", evaluate_lease_file(reg)[0] == 2)
    rc, line = cli("--lease", str(tmp / "no-such.json"))
    ck("an unreadable lease file is refused by that name", rc == 2 and "unreadable lease (FileNotFoundError)" in line)
    rc, line = cli(*fields, out=src / "x" / "r.json")
    ck("a lease that cannot be registered is refused", rc == 2 and "could not register" in line)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            rc = main(["--watch-lease", str(reg)])
        except SystemExit as e:
            rc = int(str(e.code))
    ck("--watch-lease without its parent's pid is refused", rc == 2)


def _self_test_report(ck, tmp: Path, c: Path) -> None:
    st, now = tmp / "state", time.time()
    (st / "leases").mkdir(parents=True)
    (st / "orch-checkout").write_text(f"{c}\n")
    ok = {"owner_session": "s", "end_time": _fmt_utc(now + 3600), "sign_of_effect": "e"}
    for nm, lease in (("relay", ok), ("quiet", {**ok, "last_write_at": _fmt_utc(now - 86400)}),
                      ("waiter", {**ok, "pinned_head": "a" * 40, "head_ref": "refs/heads/main"})):
        (st / "leases" / f"{nm}.json").write_text(json.dumps(lease))
    (st / "leases" / "bad.json").write_text("{not json\n")
    loops = [ln for ln in report(st, "SessionStart", "", now) if ln.startswith(("END loop", "REFUSE loop"))]
    ck("the hook names a moved and an unreadable lease, and neither a healthy nor a silent one",
       [ln.split(" (")[0] for ln in loops] == ["REFUSE loop bad: unreadable lease", "END loop waiter: head moved"])


# The watched loop, and its child: the watcher with a short limit and grace, and a wall clock that a file moves.
_LOOP = """import os, subprocess, sys, time
subprocess.Popen([sys.executable, "-I", "-c", sys.argv[1], str(os.getpid()), *sys.argv[2:]]); time.sleep(90)"""
_WATCHER = """import importlib.util, pathlib, sys, time
pid, mod, reg, skew = sys.argv[1:]
spec = importlib.util.spec_from_file_location("lv", mod); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.MAX_FAILED_READINGS, m.WAKE_GRACE_S = 40, 5.0
real, nap, skew = time.time, time.sleep, pathlib.Path(skew)
time.time = lambda: real() + (10800 * len(skew.read_text()) if skew.exists() else 0)
time.sleep = lambda s: (print("pass", flush=True), nap(s))
sys.exit(m.watch_lease(pathlib.Path(reg), int(pid), 0.1))"""


def _self_test_watch(ck, tmp: Path, o: Path, c: Path) -> None:
    import signal
    from concurrent.futures import ThreadPoolExecutor
    head = origin_head(str(c), "origin/main")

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
        return once and healthy and n < 40 and w.ended() and [w.out.read_text().count(f"failed reading {k} of 40") for k in (1, 40)] == [2, 1]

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
        w.skew.write_text("x")
        granted = w.says("5 s to renew") and w.runs(1)
        if renew:
            w.put(lease(10800 + 3600))
            return granted and w.runs(6)
        w.skew.write_text("xx")  # a second sleep inside the grace
        return granted and w.ended() and w.says("lease expired", 0) and w.out.read_text().count("to renew") == 1

    def stranger() -> bool:  # a live number that is not this process's parent
        w = Loop("stranger", lease(3600))
        past = tmp / "w-past.json"
        past.write_text(lease(-5))
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--watch-lease", str(past), "--pid", str(w.p.pid)],
                           capture_output=True, text=True, timeout=20)
        return r.returncode == 0 and "LEASE UNWATCHED" in r.stdout and w.runs(0.3)

    cases = {
        "watcher: the end time ends the loop by SIGTERM, with no grace while awake": expiry,
        "watcher: a half-written lease is read again, and ends the loop after the stated number in a row": lambda: torn("half", "{"),
        "watcher: a lease that is no object likewise": lambda: torn("list", "[]"),
        "watcher: a lease without an end time likewise": lambda: torn("no-end", '{"owner_session": "s", "sign_of_effect": "e"}'),
        "watcher: a lease ending too far ahead likewise": lambda: torn("far", lease(MAX_LEASE_SECONDS * 2)),
        "watcher: an unreadable lease does not outlive the end time last read": torn_past_end,
        "watcher: an unreachable origin is read again; a moved head ends the loop": origin,
        "watcher: after a sleep past the end time the owner has one grace to renew, a second sleep or not, then the loop ends": lambda: slept(False),
        "watcher: a lease renewed in the grace keeps the loop": lambda: slept(True),
        "watcher: a number that is not its parent's is never signalled, and the log says so": stranger,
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


def _self_test_full_log(ck, tmp: Path) -> None:
    """A stdout that raises stands for a full disk under the log, so no mount is needed."""
    f, full = tmp / "w-full.json", io.StringIO()
    def no_space(_: str) -> int: raise OSError(28, "No space left on device")
    def expired() -> None: f.write_text(json.dumps({"owner_session": "s", "end_time": time.time() - 5, "sign_of_effect": "e"}))
    def freed(_: float) -> None: expired(); full.write = len
    real = os.getppid, os.kill, time.sleep
    for label, first, nap in (("E1: disk full at the end time", expired, real[2]),
                              ("E2: disk full for one failed reading, then free", lambda: f.write_text("{"), freed)):
        first()
        sent: list[tuple] = []
        full.write = no_space
        os.getppid, os.kill, time.sleep = lambda: 77, lambda *a: sent.append(a), nap
        try:
            with contextlib.redirect_stdout(full):
                watch_lease(f, 77, 0.1)
        except OSError:
            pass
        finally:
            os.getppid, os.kill, time.sleep = real
        ck(f"watcher: {label}: the loop is still ended", [a[0] for a in sent] == [77])
    # E3 (#5038 carry): disk full at the sleep-wake LEASE RENEW line; watcher waits out grace and ends the loop.
    end_t = time.time() + 10.0
    f.write_text(json.dumps({"owner_session": "s", "end_time": end_t, "sign_of_effect": "e"}))
    late_wall = end_t + SLEEP_GAP_S + 5.0
    walls = iter([end_t - 5.0, late_wall])
    monos = iter([0.0, 0.0])
    sent3: list[tuple] = []
    full.write = no_space
    real_t = os.getppid, os.kill, time.sleep, time.time, time.monotonic
    os.getppid, os.kill, time.sleep = lambda: 77, lambda *a: sent3.append(a), lambda _: None
    time.time = lambda: next(walls, late_wall)
    time.monotonic = lambda: next(monos, WAKE_GRACE_S + 1.0)
    try:
        with contextlib.redirect_stdout(full):
            watch_lease(f, 77, 0.1)
    except OSError:
        pass
    finally:
        os.getppid, os.kill, time.sleep, time.time, time.monotonic = real_t
    ck("watcher: E3: disk full at LEASE RENEW: the loop is still ended", [a[0] for a in sent3] == [77])
    # #5038 carry: lone surrogate in head_ref or name must not raise past _say, --check-lease, or the hook's print.
    strict_buf = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="strict")
    surr_ok = True
    try:
        with contextlib.redirect_stdout(strict_buf):
            _say("train.sh: LEASE REFUSE bad\ud800: head_ref=refs/heads/\ud800")
            strict_buf.flush()
    except UnicodeEncodeError:
        surr_ok = False
    ck("surrogate: _say survives a lone surrogate in name/head_ref", surr_ok)
    reg = tmp / "bad\udc80.json"
    reg_out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="strict")
    reg_err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="strict")
    reg_ok = True
    try:
        with contextlib.redirect_stdout(reg_out), contextlib.redirect_stderr(reg_err):
            _run_check_lease(["--register", str(reg), "--owner-session", "s", "--end-time", str(time.time() + 3600),
                              "--sign-of-effect", "e", "--pinned-head", "a" * 40, "--head-ref", "refs/heads/\ud800"])
            reg_out.flush()
            reg_err.flush()
    except UnicodeEncodeError:
        reg_ok = False
    ck("surrogate: --check-lease survives a lone surrogate in name/head_ref", reg_ok)
    hook_state = tmp / "hook-surr"
    (hook_state / "loops").mkdir(parents=True, exist_ok=True)
    (hook_state / "loops" / "bad\udc80.json").write_text("{")
    hook_out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="strict")
    hook_ok = True
    real_stdin = sys.stdin
    try:
        sys.stdin = io.StringIO("{}")
        with contextlib.redirect_stdout(hook_out):
            main(["--state", str(hook_state)])
            hook_out.flush()
    except UnicodeEncodeError:
        hook_ok = False
    finally:
        sys.stdin = real_stdin
    ck("surrogate: hook print survives a lone surrogate in lease name", hook_ok)


def self_test() -> int:
    import tempfile
    sys.path.insert(0, str(SEAT.parents[2] / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    results: list[bool] = []

    def ck(label: str, cond: bool) -> None:
        results.append(cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {label}")

    with tempfile.TemporaryDirectory(prefix="liveness-st-") as td:
        tmp = Path(td)
        o, c = tmp / "orig", tmp / "clone"

        def commit() -> None:
            subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t",
                            "commit", "-q", "--allow-empty", "-m", "c"], check=True)
        throwaway_git_init(o, "-q", "-b", "main")
        commit()
        throwaway_git_clone(o, c, "-q")
        _self_test_judge(ck, tmp, o, c, commit)
        _self_test_register(ck, tmp, c)
        _self_test_report(ck, tmp, c)
        _self_test_watch(ck, tmp, o, c)
        _self_test_full_log(ck, tmp)

    failed = results.count(False)
    print(f"liveness self-test: {len(results)} checks, {failed} failed")
    return 0 if failed == 0 else 1


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    state = os.environ.get("HPO_STATE_DIR", "")
    if argv[:1] == ["--state"] and len(argv) > 1:
        state, argv = argv[1], argv[2:]
    if argv[:1] == ["--check-lease"]:
        return _run_check_lease(argv[1:])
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
        _safe_print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
