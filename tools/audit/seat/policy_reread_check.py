#!/usr/bin/env python3
"""Say whether a session owes a policy re-read: OK, or OWED.

    python3 -I tools/audit/seat/policy_reread_check.py --transcript <session.jsonl> --stamp <file>
    python3 -I tools/audit/seat/policy_reread_check.py --stamp <file> --write-stamp
    python3 -I tools/audit/seat/policy_reread_check.py --self-test

WHY THIS EXISTS. A compaction replaces the session's copy of CLAUDE.md, the
rules and the role contracts with a summary of them. The sweep's first step
(`tools/audit/seat/sweep_template.md`) re-reads the corpus from fresh
origin/main after each one, and this is the predicate that says whether that is
owed. Round 10 kept it as a session-local shell script under the orchestration
scratch; decision 0013 puts an instrument the programme runs in the tree.

THE RULE. OK when the stamp is strictly later than the newest compaction in
the transcript; otherwise OWED. A compaction is a parsed JSON event or Cortex
step whose structured marker indicates compaction or a checkpoint. Markers are
`compact_boundary`, `compaction`, `compaction_summary`, `compaction_checkpoint`,
`context_compaction`, `checkpoint`, `CORTEX_STEP_TYPE_CHECKPOINT`,
`CORTEX_STEP_TYPE_COMPACTION`, or an `isCompaction` / `checkpoint` / `compaction`
payload. It is timed by `timestamp`, `createdAt`, `created_at`, or `metadata` timestamps. The stamp
file holds one
ISO-8601 UTC instant, the moment the re-read finished, written by `--write-stamp`
so its format is this file's own.

FAIL CLOSED. Each shape below prints OWED, never OK, because OK is the answer
that skips the re-read:
  - no stamp file, an empty one, or one that does not parse;
  - a stamp later than this host's clock (an age computed from a stamp ahead of
    the reading clock is unknowable, fixer.md step 16);
  - a transcript that cannot be read;
  - a line naming `compact` or `checkpoint` markers that is not JSON (a compaction
    whose time cannot be read is not evidence there was none) or whose timestamp
    does not parse.
A transcript with no compaction and a valid stamp is OK: nothing has replaced
the corpus the session loaded.

Matching is on parsed structured fields, never on prose text: a tool result or
message quoting a marker string, or a Claude `type == "summary"` title line, is
not a compaction. Exit 0 on OK, 1 on OWED, 2 on a usage error.
"""

from __future__ import annotations

import argparse
import io
import importlib.util
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

MARKER = "compact_boundary"
LINE_MARKERS = ("compact", "checkpoint")
COMPACTION_MARKERS = frozenset({
    "compact_boundary",
    "compaction",
    "compaction_boundary",
    "compaction_checkpoint",
    "compaction_summary",
    "context_compaction",
    "context_compact",
    "checkpoint",
    "cortex_step_type_checkpoint",
    "cortex_step_type_compaction",
    "cortex_step_type_compact",
})
TIME_KEYS = ("timestamp", "createdAt", "created_at", "completedAt", "time", "at")


def parse_instant(text: str) -> datetime | None:
    """One ISO-8601 instant with a zone, as an aware UTC datetime; None if it does not parse."""
    t = text.strip()
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        return None
    if d.tzinfo is None:
        return None
    return d.astimezone(timezone.utc)


def _nodes(obj: dict) -> list[dict]:
    nodes = [obj]
    step = obj.get("step")
    if isinstance(step, dict):
        nodes.append(step)
    return nodes


def is_compaction(obj: object) -> bool:
    """True iff `obj` is a parsed Claude or Antigravity compaction/checkpoint record."""
    if not isinstance(obj, dict):
        return False
    for n in _nodes(obj):
        for k in ("subtype", "type", "stepType", "step_type", "kind", "event"):
            v = n.get(k)
            if isinstance(v, str) and v.strip().lower() in COMPACTION_MARKERS:
                return True
        if any(n.get(k) is True for k in ("isCompaction", "is_compaction", "compacted")):
            return True
        if any(isinstance(n.get(k), dict) and n.get(k) for k in ("checkpoint", "compaction", "compactionSummary", "compactionMetadata")):
            return True
    return False


def _sources(n: dict) -> list[dict]:
    sources = [n]
    for sub in ("metadata", "checkpoint", "compaction", "compactionMetadata", "compactionSummary"):
        v = n.get(sub)
        if isinstance(v, dict):
            sources.append(v)
            if isinstance(v.get("metadata"), dict):
                sources.append(v["metadata"])
    return sources


def compaction_instant(obj: dict) -> datetime | None:
    """Extract the compaction instant from Claude or Antigravity timestamp fields."""
    val = next(
        (v for n in _nodes(obj)
         for src in _sources(n)
         for k in TIME_KEYS
         if isinstance((v := src.get(k)), str) and v.strip()),
        None,
    )
    return parse_instant(val) if val is not None else None


def last_compaction(transcript: Path) -> tuple[datetime | None, str | None]:
    """(newest compaction instant or None, refusal reason or None)."""
    try:
        lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as e:
        return None, f"transcript unreadable: {e.__class__.__name__}"
    newest = None
    for n, line in enumerate(lines, 1):
        low = line.lower()
        if not any(m in low for m in LINE_MARKERS):
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            return None, f"transcript line {n} names compaction marker and is not JSON"
        if not is_compaction(obj):
            continue
        at = compaction_instant(obj)
        if at is None:
            return None, f"transcript line {n} is a compaction with no readable timestamp"
        if newest is None or at > newest:
            newest = at
    return newest, None


def verdict(transcript: Path, stamp: Path, now: datetime | None = None) -> tuple[bool, str]:
    """(ok, line). The line starts with OK or OWED."""
    now = now or datetime.now(timezone.utc)
    last, why = last_compaction(transcript)
    if why:
        return False, f"OWED ({why})"
    shown = last.isoformat(timespec="milliseconds").replace("+00:00", "Z") if last else "none"
    try:
        raw = stamp.read_text(encoding="utf-8")
    except OSError:
        return False, f"OWED (no stamp; last compaction {shown})"
    read_at = parse_instant(raw)
    if read_at is None:
        return False, f"OWED (stamp does not parse; last compaction {shown})"
    if read_at > now:
        return False, f"OWED (stamp {raw.strip()} is ahead of this clock; its age is unknowable)"
    if last is None:
        return True, f"OK (read {raw.strip()}; no compaction in the transcript)"
    if read_at > last:
        return True, f"OK (read {raw.strip()} > compaction {shown})"
    return False, f"OWED (read {raw.strip()} <= compaction {shown})"


def write_stamp(stamp: Path, now: datetime | None = None) -> str:
    at = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(at + "\n", encoding="utf-8")
    return at


def self_test(mutants: bool = True) -> int:
    passed = failed = 0

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + cond, failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    def boundary(ts: str) -> str:
        return json.dumps({"type": "system", "subtype": MARKER, "content": "Conversation compacted", "timestamp": ts})

    now = parse_instant("2026-10-18T16:00:00Z")
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        tr, st = root / "t.jsonl", root / "s.stamp"

        def run(lines, stamp_text):
            tr.write_text("\n".join(lines) + "\n", encoding="utf-8")
            if stamp_text is None:
                st.unlink(missing_ok=True)
            else:
                st.write_text(stamp_text, encoding="utf-8")
            return verdict(tr, st, now)

        msg = json.dumps({"type": "user", "message": {"content": "hello"}, "timestamp": "2026-10-18T15:00:00Z"})
        two = [msg, boundary("2026-10-18T14:00:00.100Z"), msg, boundary("2026-10-18T15:23:48.517Z")]
        ok, line = run(two, "2026-10-18T15:46:25Z\n")
        check("a stamp after the newest compaction is OK", ok and line.startswith("OK "))
        ok, line = run(two, "2026-10-18T15:00:00Z\n")
        check("a stamp between two compactions is OWED: the newest one binds (null control for OK)",
              not ok and line.startswith("OWED "))
        ok, _ = run(two, "2026-10-18T15:23:48Z\n")
        check("a stamp in the same second but before the compaction's fraction is OWED", not ok)
        ok, _ = run(two, None)
        check("no stamp is OWED", not ok)
        ok, _ = run(two, "")
        check("an empty stamp is OWED", not ok)
        ok, _ = run(two, "yesterday\n")
        check("an unparseable stamp is OWED", not ok)
        ok, _ = run(two, "2026-10-18T15:46:25\n")
        check("a stamp with no zone is OWED", not ok)
        ok, _ = run(two, "2026-10-18T17:00:00Z\n")
        check("a stamp ahead of the clock is OWED", not ok)
        ok, line = run([msg], "2026-10-18T15:46:25Z\n")
        check("no compaction and a valid stamp is OK", ok and line.startswith("OK "))
        ok, _ = run([msg], None)
        check("no compaction and no stamp is OWED", not ok)
        quoted = json.dumps({"type": "user", "message": {"content": '{"subtype":"compact_boundary","timestamp":"2026-10-18T15:59:00Z"}'}})
        ok, _ = run(two + [quoted], "2026-10-18T15:46:25Z\n")
        check("a quoted compact_boundary inside a message is not a compaction", ok)
        ok, line = run(two + ['{"subtype":"compact_boundary", truncated'], "2026-10-18T15:46:25Z\n")
        check("a non-JSON line naming compact_boundary is OWED",
              not ok and "names compaction marker and is not JSON" in line)
        ok, _ = run([boundary("not a time")], "2026-10-18T15:46:25Z\n")
        check("a compaction with an unreadable timestamp is OWED", not ok)
        ok, line = verdict(root / "absent.jsonl", st, now)
        check("an unreadable transcript is OWED", not ok and "unreadable" in line)
        tr.write_text("\n".join(two) + "\n", encoding="utf-8")
        at = write_stamp(root / "sub" / "w.stamp", now - timedelta(minutes=1))
        ok, _ = verdict(tr, root / "sub" / "w.stamp", now)
        check("--write-stamp writes a stamp this check reads as OK", ok and at == "2026-10-18T15:59:00Z")

        agy_ckpt = json.dumps({"stepType": "CORTEX_STEP_TYPE_CHECKPOINT", "createdAt": "2026-10-18T15:23:48.517123456Z"})
        agy_payload = json.dumps({"checkpoint": {"summary": "resumed"}, "metadata": {"createdAt": "2026-10-18T15:32:00Z"}})
        agy_nested = json.dumps({"checkpoint": {"summary": "resumed", "metadata": {"createdAt": "2026-10-18T15:33:00Z"}}})
        agy_tz = json.dumps({"type": "compaction_summary", "metadata": {"createdAt": "2026-10-18T13:30:00-02:00"}})
        agy_step = json.dumps({"step": {"type": "CORTEX_STEP_TYPE_COMPACTION", "isCompaction": True,
                                        "metadata": {"timestamp": "2026-10-18T15:40:00Z"}}})
        agy_bool = json.dumps({"step": {"type": "step", "isCompaction": True,
                                        "metadata": {"timestamp": "2026-10-18T15:41:00Z"}}})
        agy_bool_false = json.dumps({"step": {"type": "step", "isCompaction": False,
                                              "metadata": {"timestamp": "2026-10-18T15:59:00Z"}}})
        ok, _ = run([msg, agy_ckpt], "2026-10-18T15:46:25Z\n")
        check("antigravity checkpoint: stamp after createdAt is OK", ok)
        ok, line = run([msg, agy_ckpt], "2026-10-18T15:23:48Z\n")
        check("antigravity checkpoint: stamp before createdAt fraction is OWED", not ok and "<= compaction" in line)
        ok_b, line_b = run([msg, agy_payload], "2026-10-18T15:30:00Z\n")
        ok_a, _ = run([msg, agy_payload], "2026-10-18T15:35:00Z\n")
        check("antigravity checkpoint payload: binds against earlier stamp",
              not ok_b and "<= compaction" in line_b and ok_a)
        ok_nb, line_nb = run([msg, agy_nested], "2026-10-18T15:30:00Z\n")
        ok_na, _ = run([msg, agy_nested], "2026-10-18T15:35:00Z\n")
        check("antigravity nested checkpoint.metadata.createdAt binds against earlier stamp",
              not ok_nb and "<= compaction" in line_nb and ok_na)
        ok_tb, line_tb = run([msg, agy_tz], "2026-10-18T15:25:00Z\n")
        ok_ta, _ = run([msg, agy_tz], "2026-10-18T15:35:00Z\n")
        check("antigravity compaction_summary with tz offset binds against earlier UTC stamp",
              not ok_tb and "<= compaction" in line_tb and ok_ta)
        ok_sb, line_sb = run([msg, agy_step], "2026-10-18T15:35:00Z\n")
        ok_sa, _ = run([msg, agy_step], "2026-10-18T15:45:00Z\n")
        check("antigravity transcript_full step compaction is OWED when earlier stamp held",
              not ok_sb and "<= compaction" in line_sb and ok_sa)
        ok_bb, line_bb = run([msg, agy_bool], "2026-10-18T15:35:00Z\n")
        ok_ba, _ = run([msg, agy_bool], "2026-10-18T15:45:00Z\n")
        check("antigravity isCompaction boolean alone is OWED before and OK after",
              not ok_bb and "<= compaction" in line_bb and ok_ba)
        claude_title = json.dumps({"type": "summary", "summary": "Title discussing compaction", "leafUuid": "u1"})
        agy_quoted = json.dumps({"role": "model", "parts": [{"text": '{"stepType":"CORTEX_STEP_TYPE_CHECKPOINT","createdAt":"2026-10-18T15:59:00Z"}'}]})
        ok, _ = run([msg, agy_ckpt, claude_title, agy_quoted], "2026-10-18T15:46:25Z\n")
        check("antigravity null: Claude summary and quoted checkpoint text are not compactions", ok)
        ok_n, _ = run([msg, agy_ckpt, agy_bool_false, json.dumps("compact_boundary"),
                       json.dumps(["checkpoint"]), "", "plain non-json status line"],
                      "2026-10-18T15:46:25Z\n")
        check("antigravity null: isCompaction=False, JSON non-dicts, blank/non-marker lines are not compactions",
              ok_n and is_compaction("compact_boundary") is False and is_compaction(json.loads(claude_title)) is False)
        ok, line = run([msg, '{"stepType":"CORTEX_STEP_TYPE_CHECKPOINT", truncated'], "2026-10-18T15:46:25Z\n")
        check("antigravity: non-JSON line naming checkpoint is OWED",
              not ok and "names compaction marker and is not JSON" in line)
        ok, _ = run([json.dumps({"stepType": "CORTEX_STEP_TYPE_CHECKPOINT", "createdAt": "bad-time"})],
                    "2026-10-18T15:46:25Z\n")
        check("antigravity: checkpoint with unreadable createdAt is OWED", not ok)
    if mutants and not __import__("os").environ.get("_PRC_SELFTEST_CHILD"):
        import subprocess
        r_nm = subprocess.run([sys.executable, "-I", __file__, "--self-test", "--no-mutants"],
                              env={**__import__("os").environ, "_PRC_SELFTEST_CHILD": "1"},
                              capture_output=True, text=True)
        check("--self-test --no-mutants skips in-process mutants",
              r_nm.returncode == 0
              and not any(ln.lstrip().startswith(("ok   mutant ", "FAIL mutant ")) for ln in r_nm.stdout.splitlines()))
    if mutants:
        code, mark, rest = Path(__file__).read_text().partition("#: (old, new, the check")
        table, sep, tail = rest.partition("\n\ndef main(")
        for mid, (old, new, case) in MUTANTS.items():
            n = code.count(old) + tail.count(old)
            if n != 1:
                check(f"mutant {mid} applies (old string x{n})", False)
                continue
            with tempfile.TemporaryDirectory() as md:
                mp = Path(md) / "policy_reread_check.py"
                mp.write_text(code.replace(old, new) + mark + table + sep + tail.replace(old, new))
                spec = importlib.util.spec_from_file_location(f"prc_mutant_{mid}", mp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                out = io.StringIO()
                saved, sys.stdout = sys.stdout, out
                try:
                    mod.self_test(mutants=False)
                finally:
                    sys.stdout = saved
            check(f"mutant {mid} killed by: {case}", f"FAIL {case}" in out.getvalue())
    print(f"policy_reread_check self-test: {passed} checks, {failed} failed")
    return 1 if failed else 0


#: (old, new, the check that must fail)
MUTANTS = {
    "claude_boundary_ignored": ('    "compact_boundary",\n', "",
                                "a stamp between two compactions is OWED: the newest one binds (null control for OK)"),
    "antigravity_checkpoint_marker": ('    "cortex_step_type_checkpoint",\n', "",
                                      "antigravity checkpoint: stamp before createdAt fraction is OWED"),
    "antigravity_created_at": ('TIME_KEYS = ("timestamp", "createdAt", "created_at", "completedAt", "time", "at")',
                               'TIME_KEYS = ("timestamp", "created_at", "completedAt", "time", "at")',
                               "antigravity checkpoint: stamp after createdAt is OK"),
    "step_wrapper_ignored": ('    step = obj.get("step")', '    step = None',
                             "antigravity transcript_full step compaction is OWED when earlier stamp held"),
    "is_compaction_bool_ignored": ('        if any(n.get(k) is True for k in ("isCompaction", "is_compaction", "compacted")):',
                                   '        if False:',
                                   "antigravity isCompaction boolean alone is OWED before and OK after"),
    "claude_summary_false_positive": ('    "compact_boundary",\n', '    "compact_boundary",\n    "summary",\n',
                                      "antigravity null: Claude summary and quoted checkpoint text are not compactions"),
}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--transcript", type=Path, help="the session transcript (.jsonl)")
    ap.add_argument("--stamp", type=Path, help="the policy re-read stamp file")
    ap.add_argument("--write-stamp", action="store_true", help="record that the re-read finished now")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--no-mutants", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test(mutants=not a.no_mutants)
    if a.stamp is None:
        ap.error("--stamp is required")
    if a.write_stamp:
        print(f"STAMPED {write_stamp(a.stamp)}")
        return 0
    if a.transcript is None:
        ap.error("--transcript is required")
    ok, line = verdict(a.transcript, a.stamp)
    print(line)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
