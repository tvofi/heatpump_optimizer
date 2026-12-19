#!/usr/bin/env python3
"""token_ledger.py -- decision 0018's token ledger: usage per seat, every field apart.

    python3 -I tools/audit/seat/token_ledger.py header --role R [--group G] [--model M] [--dimension D] [--seat S]
    python3 -I tools/audit/seat/token_ledger.py collect --projects DIR [--projects DIR ...] --out FILE;
                                                        [--seat-class cloud]
    python3 -I tools/audit/seat/token_ledger.py summary --ledger FILE [--since ISO] [--until ISO]
    python3 -I tools/audit/seat/token_ledger.py --self-test

WHY (owner ruling 2026-11-13, card P4; the round-10 process convergence audit
d5d7ff81, section 1 T and section 6 row a4; decision 0018 section 2,
`tokens_per_change`): no record of token use existed, so T could not be a
controlled variable.

THE KEY. Every dispatch writes one line `Seat key: group=G role=R dimension=D
model=M seat=S` (`header`; `-` for a field that does not apply) into the seat's
first message, at a line's start or after a space. `collect` reads it from the
first user message of each transcript, and from no later one. The paths that
write it: every cloud seat is fired with a `cloud_dispatch.render` event, and
`render` ends that event's seat line, the first after cloud_dispatch.SEAT_MARKER
(the role's constant block comes first, R11-PROMPT-CACHE), with the key, the stub
`publish_seat` fires included. Residue, by category: a local seat spawned by a host session's
Agent tool, whose first message the spawning session writes and no rule keys;
its row is `seat=-`, and check_scopes --round prints its refusal unread while
the graded window holds one (`ledger_unread`).

THE SOURCE. A Claude project directory holds `<session>.jsonl` (the session's
own transcript) and `<session>/subagents/agent-<id>.jsonl` (each spawned seat's);
`sessions()` yields both per session, importable by any reader. Every assistant
line carries `message.usage`; one API response is written once per content
block, so usage is counted once per (message id, request id) over the whole
session. The four fields are kept apart (FIELDS); `tokens` is their sum.

THE CLASS (round_metrics.SEAT_CLASSES): a session's own transcript with no seat
key is the orchestrator's; with one, a local seat run as its own session; every
subagent transcript is a local seat. `--seat-class cloud` labels every row cloud:
a cloud seat's transcript lives only in its own container (measured: the seat
reads it at `~/.claude/projects/<cwd slug>/$CLAUDE_CODE_SESSION_ID.jsonl`), and
no tracked path brings it to the host this job runs on, so the cloud class has
no row and round_metrics' `tokens` line prints unread, never a partial.

THE LEDGER `--out` (the beat's `<state>/scorecard/tokens.tsv`, round_metrics'
input): one row per (session, agent, UTC day), columns COLUMNS, `t` the day's
last usage stamp. A pass replaces the rows of every transcript it read and keeps
the rest, so a transcript the client has since pruned keeps its rows.
"""
from __future__ import annotations

import argparse
import collections
import csv
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
KEYS = ("group", "role", "dimension", "model", "seat")
COLUMNS = ("t", "seat_class", "tokens", *FIELDS, "session", "agent", *KEYS, "telemetry")
HEADER = re.compile(r"(?:^|(?<= ))(?:Seat key: |HPO_SEAT_KEY(?::[ \t]*|=(?:[\"'])?))(.*)$", re.M)
VALUE = re.compile(r"[A-Za-z0-9._/@+-]+")


class Refusal(Exception):
    pass


def header(**kw: str) -> str:
    """The seat-key line; a value outside VALUE (a space, an `=`) would split the key, so it refuses."""
    if set(kw) - set(KEYS):
        raise Refusal(f"unknown key {sorted(set(kw) - set(KEYS))}")
    vals = {k: (kw.get(k) or "-") for k in KEYS}
    bad = [k for k, v in vals.items() if not VALUE.fullmatch(v)]
    if bad or vals["role"] == "-":
        raise Refusal(f"seat key {', '.join(bad) or 'role'} is empty or not one token: {vals}")
    return "Seat key: " + " ".join(f"{k}={vals[k]}" for k in KEYS)


def parse_header(text: str) -> dict | None:
    m = HEADER.search(text or "")
    if not m:
        return None
    got = dict(p.strip("\"'").split("=", 1) for p in m.group(1).split() if "=" in p)
    if not (set(got) & set(KEYS)):
        return None
    return {k: got.get(k, "-") for k in KEYS}


def sessions(project: Path):
    """(session id, its own transcript, [its subagent transcripts]) per session of one project dir or Antigravity brain."""
    root = Path(project)
    logs_self = root / ".system_generated" / "logs"
    is_logs_dir = root.name == "logs" and root.parent.name == ".system_generated"
    for main in ([] if is_logs_dir else sorted(root.glob("*.jsonl"))):
        subs = sorted((main.parent / main.stem / "subagents").glob("*.jsonl"))
        yield main.stem, main, subs
    log_dirs = ([root] if is_logs_dir else
                ([logs_self] if logs_self.is_dir() else sorted(root.rglob(".system_generated/logs"))))
    for ld in log_dirs:
        full, compact = ld / "transcript_full.jsonl", ld / "transcript.jsonl"
        main = full if full.is_file() else (compact if compact.is_file() else None)
        if main is None:
            continue
        cid_dir = ld.parent.parent
        sid = str(cid_dir.relative_to(root)) if cid_dir != root and root in cid_dir.parents else cid_dir.name
        subs = sorted(set(
            list((cid_dir / "subagents").glob("*.jsonl"))
            + list((cid_dir / ".system_generated" / "subagents").glob("*.jsonl"))
        ))
        yield sid, main, subs


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict))


def _user_text(o: dict) -> str | None:
    nodes = [o, o["step"]] if isinstance(o.get("step"), dict) else [o]
    out: str | None = None
    for n in nodes:
        m = n.get("message")
        if n.get("type") == "user" and isinstance(m, dict):
            out = _text(m.get("content"))
            break
        if n.get("role") == "user":
            out = _text(n.get("parts") if "parts" in n else n.get("content"))
            break
        if n.get("stepType") == "CORTEX_STEP_TYPE_USER_INPUT" or n.get("type") == "CORTEX_STEP_TYPE_USER_INPUT":
            ui = n.get("userInput")
            if isinstance(ui, dict):
                out = _text(ui.get("items")) or str(ui.get("userResponse") or "")
                break
    return out


def _stamp_of(o: dict) -> str:
    nodes = [o, o["step"]] if isinstance(o.get("step"), dict) else [o]
    for n in nodes:
        for src in (n, n.get("metadata")):
            if isinstance(src, dict):
                for k in ("timestamp", "createdAt", "created_at"):
                    v = src.get(k)
                    if isinstance(v, str) and len(v) >= 10:
                        return v
    return ""


def _um_val(um: dict, camel: str, snake: str) -> int | None:
    v = um.get(camel) if um.get(camel) is not None else um.get(snake)
    return int(v) if v is not None else None


def _extract_usage(o: dict) -> tuple[dict[str, int], tuple, str] | None:
    nodes = [o, o["step"]] if isinstance(o.get("step"), dict) else [o]
    res: tuple[dict[str, int], tuple, str] | None = None
    for n in nodes:
        m = n.get("message") if isinstance(n.get("message"), dict) else {}
        meta = n.get("metadata") if isinstance(n.get("metadata"), dict) else {}
        pr = n.get("plannerResponse") if isinstance(n.get("plannerResponse"), dict) else {}
        model = str(m.get("model") or pr.get("model") or meta.get("model") or n.get("model") or n.get("modelVersion") or "")
        ident = (m.get("id") or n.get("id") or n.get("stepId"),
                 n.get("requestId") or meta.get("requestId"))
        u = m.get("usage") or n.get("usage")
        if isinstance(u, dict):
            got = {k: int(u[k]) for k in FIELDS if u.get(k) is not None}
            if got:
                res = (got, ident, model)
                break
        um = (n.get("usageMetadata") or n.get("usage_metadata")
              or meta.get("usageMetadata") or meta.get("usage_metadata")
              or m.get("usageMetadata") or m.get("usage_metadata")
              or pr.get("usageMetadata") or pr.get("usage_metadata"))
        if isinstance(um, dict):
            got: dict[str, int] = {}
            prompt = _um_val(um, "promptTokenCount", "prompt_token_count")
            cached = _um_val(um, "cachedContentTokenCount", "cached_content_token_count")
            if prompt is not None:
                got["input_tokens"] = max(0, prompt - (cached or 0))
            cand = _um_val(um, "candidatesTokenCount", "candidates_token_count")
            thoughts = _um_val(um, "thoughtsTokenCount", "thoughts_token_count")
            if cand is not None or thoughts is not None:
                got["output_tokens"] = (cand or 0) + (thoughts or 0)
            cache_create = _um_val(um, "cacheCreationInputTokens", "cache_creation_input_tokens")
            if cache_create is not None:
                got["cache_creation_input_tokens"] = cache_create
            if cached is not None:
                got["cache_read_input_tokens"] = cached
            if got:
                res = (got, ident, model)
                break
    return res


def read_transcript(path: Path, seen: set) -> tuple[dict | None, dict]:
    """Return (first user seat key or None,
    {day: {field: n, "t": last stamp, "model": m, "recorded": set}})."""
    key, first, days = None, True, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(o, dict):
                continue
            if first:
                txt = _user_text(o)
                if txt is not None:
                    first, key = False, parse_header(txt)
            stamp = _stamp_of(o)
            ex = _extract_usage(o) if stamp else None
            if ex is None:
                continue
            got, ident, model = ex
            if ident in seen and ident != (None, None):
                continue
            seen.add(ident)
            d = days.setdefault(stamp[:10], dict.fromkeys(FIELDS, 0) | {"t": "", "model": "-", "recorded": set()})
            for k, v in got.items():
                d[k] += v
                d["recorded"].add(k)
            d["t"] = max(d["t"], stamp)
            d["model"] = model or d["model"]
    return key, days


def rows_of(project: Path, seat_class: str | None = None) -> list[dict]:
    rows = []
    for sid, main, subs in sessions(project):
        seen: set = set()
        for path in [main, *subs]:
            key, days = read_transcript(path, seen)
            own = path == main
            cls = seat_class or ("local" if not own or key else "orchestrator")
            if key is None:
                key = dict.fromkeys(KEYS, "-") | ({"role": "orchestrator"} if cls == "orchestrator" else {})
            for day in sorted(days):
                d = days[day]
                absent = [k for k in FIELDS if k not in d["recorded"]]
                tel = "partial:absent=" + ",".join(absent) if absent else "recorded"
                rows.append({"t": d["t"], "seat_class": cls, "tokens": sum(d[k] for k in FIELDS),
                             **{k: d[k] for k in FIELDS}, "session": sid,
                             "agent": "-" if own else path.stem.removeprefix("agent-"),
                             **key, "model": key["model"] if key["model"] != "-" else d["model"],
                             "telemetry": tel})
    return rows


def read_ledger(path: Path) -> list[dict]:
    try:
        return list(csv.DictReader(io.StringIO(Path(path).read_text()), delimiter="\t"))
    except OSError:
        return []


def collect(projects: list[Path], out: Path, seat_class: str | None = None,
            agy_brains: list[Path] | None = None) -> tuple[int, int]:
    """Rewrite `out`: the rows of every transcript read now, plus kept rows of transcripts not read.
    Returns (rows written, transcripts read)."""
    sources = list(projects) + [p for p in (agy_brains or ()) if Path(p).is_dir()]
    fresh = [r for p in sources for r in rows_of(p, seat_class)]
    read = {(sid, "-" if path == main else path.stem.removeprefix("agent-"))
            for p in sources for sid, main, subs in sessions(p) for path in [main, *subs]}
    kept = [r for r in read_ledger(out) if (r.get("session"), r.get("agent")) not in read]
    rows = sorted(kept + fresh, key=lambda r: (r["t"], r["session"], r["agent"]))
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLUMNS, delimiter="\t", extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, prefix=".tokens.")
    with os.fdopen(fd, "w") as f:
        f.write(buf.getvalue())
    os.replace(tmp, out)
    return len(rows), len(read)


def summary(rows: list[dict], since: str = "", until: str = "") -> list[str]:
    """Per seat class and role, each field apart and the total, over rows with since <= t < until."""
    acc: dict = collections.defaultdict(lambda: collections.Counter())
    absents: dict = collections.defaultdict(set)
    for r in rows:
        if since <= r["t"] and (not until or r["t"] < until):
            k2 = (r["seat_class"], r["role"])
            acc[k2].update({k: int(r[k]) for k in (*FIELDS, "tokens")})
            tel = r.get("telemetry") or ""
            if tel.startswith("partial:absent="):
                absents[k2].update(tel.removeprefix("partial:absent=").split(","))
    out = []
    for k2, n in sorted(acc.items()):
        c, role = k2
        line = f"{c}\t{role}\t" + "\t".join(f"{k}={n[k]}" for k in (*FIELDS, "tokens"))
        if absents[k2]:
            line += "\ttelemetry=absent:" + ",".join(k for k in FIELDS if k in absents[k2])
        out.append(line)
    return out


# ---------------------------------------------------------------- self-test

def _line(kind: str, mid: str, req: str, t: str, usage: dict | None = None, text: str = "") -> str:
    msg = {"role": kind, "content": text} if kind == "user" else {"id": mid, "model": "m-x", "usage": usage}
    return json.dumps({"type": kind, "requestId": req, "timestamp": t, "message": msg}) + "\n"


def self_test(mutants: bool = True) -> int:
    passed = failed = 0

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + bool(cond), failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    u = {"input_tokens": 1, "output_tokens": 10, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 1000}
    key = header(group="G-1", role="fixer", model="opus", seat="fixer-g-1")
    check("header renders every key, `-` where unset",
          key == "Seat key: group=G-1 role=fixer dimension=- model=opus seat=fixer-g-1")
    check("parse_header reads it back from inside a longer message",
          parse_header("CLOUD FIXER seat.\n" + key + "\nmore") == parse_header("CLOUD FIXER seat. " + key) ==
          {"group": "G-1", "role": "fixer", "dimension": "-", "model": "opus", "seat": "fixer-g-1"})
    check("no seat key, or one glued to a word, parses as None (null control)",
          parse_header("CLOUD FIXER seat.") is None and parse_header("xSeat key: role=r") is None)

    def refuses(**kw) -> bool:
        try:
            header(**kw)
        except Refusal:
            return True
        return False
    check("a value with a space, an `=`, an empty role or an unknown key refuses; a plain one does not",
          refuses(role="fix er") and refuses(role="fixer", group="a=b") and refuses(group="G")
          and refuses(role="x", colour="red") and not refuses(role="x"))

    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "proj"
        (proj / "s1" / "subagents").mkdir(parents=True)
        (proj / "s1.jsonl").write_text(
            _line("user", "", "", "2026-11-01T00:00:00Z", text="hello")
            + _line("assistant", "m1", "r1", "2026-11-01T01:00:00Z", u)
            + _line("assistant", "m1", "r1", "2026-11-01T01:00:01Z", u)  # a second content block of m1
            + _line("assistant", "m2", "r2", "2026-11-02T01:00:00Z", u) + "not json\n")
        (proj / "s1" / "subagents" / "agent-a1.jsonl").write_text(
            _line("user", "", "", "2026-11-01T02:00:00Z", text=key + "\nbrief")
            + _line("assistant", "m3", "r3", "2026-11-01T02:00:00Z", u))
        (proj / "s1" / "subagents" / "agent-a2.jsonl").write_text(
            _line("user", "", "", "2026-11-01T03:00:00Z", text="no key")
            + _line("assistant", "m4", "r4", "2026-11-01T03:00:00Z", u))
        got = list(sessions(proj))
        check("sessions() yields the session's own transcript and each subagent transcript",
              [(s, m.name, [p.name for p in subs]) for s, m, subs in got]
              == [("s1", "s1.jsonl", ["agent-a1.jsonl", "agent-a2.jsonl"])])
        out = Path(tmp) / "state" / "scorecard" / "tokens.tsv"
        n, read = collect([proj], out)
        rows = read_ledger(out)
        by = {(r["agent"], r["t"][:10]): r for r in rows}
        check("one row per transcript and day: 2 orchestrator days, 2 subagents", n == 4 and read == 3)
        o1 = by[("-", "2026-11-01")]
        check("a response written once per content block counts once (m1 twice is 1111, not 2222)",
              o1["tokens"] == "1111")
        check("every usage field is kept apart and `tokens` is their sum",
              [o1[k] for k in FIELDS] == ["1", "10", "100", "1000"])
        check("a session's own transcript with no key is the orchestrator's",
              o1["seat_class"] == "orchestrator" and o1["role"] == "orchestrator")
        a1, a2 = by[("a1", "2026-11-01")], by[("a2", "2026-11-01")]
        check("a keyed subagent is a local seat keyed by group, role, dimension, model and seat",
              (a1["seat_class"], a1["group"], a1["role"], a1["dimension"], a1["model"], a1["seat"])
              == ("local", "G-1", "fixer", "-", "opus", "fixer-g-1"))
        check("an unkeyed subagent is still a local seat, its model read from the response",
              (a2["seat_class"], a2["group"], a2["role"], a2["model"]) == ("local", "-", "-", "m-x"))
        (proj / "s1" / "subagents" / "agent-a2.jsonl").unlink()
        collect([proj], out)
        check("a transcript pruned since keeps its rows; the rest are replaced, not appended",
              len(read_ledger(out)) == 4)
        n2, _ = collect([proj], Path(tmp) / "cloud.tsv", seat_class="cloud")
        check("--seat-class cloud labels every row cloud",
              {r["seat_class"] for r in read_ledger(Path(tmp) / "cloud.tsv")} == {"cloud"} and n2 == 3)
        check("summary keeps each field apart per seat class and role",
              "local\tfixer\tinput_tokens=1\toutput_tokens=10\tcache_creation_input_tokens=100"
              "\tcache_read_input_tokens=1000\ttokens=1111" in summary(rows))
        # review/3898 M4, M5: a real transcript's later user lines (each tool_result) never rekey
        # it, and a day's `t` is its last stamp whatever order the lines were written in
        proj2 = Path(tmp) / "proj2"
        proj2.mkdir()
        tool_result = json.dumps({"type": "user", "timestamp": "2026-11-01T02:00:01Z", "message": {
            "role": "user", "content": [{"type": "tool_result", "tool_use_id": "x", "content": "done"}]}}) + "\n"
        (proj2 / "s2.jsonl").write_text(
            _line("user", "", "", "2026-11-01T01:00:00Z", text=key)
            + _line("assistant", "m5", "r5", "2026-11-01T02:00:00Z", u) + tool_result
            + _line("user", "", "", "2026-11-01T02:00:02Z", text="Seat key: role=reviewer seat=other")
            + _line("assistant", "m6", "r6", "2026-11-01T01:30:00Z", u))
        collect([proj2], Path(tmp) / "two.tsv")
        two = read_ledger(Path(tmp) / "two.tsv")
        check("a keyed transcript stays keyed by its first user message through later user lines (a tool_result, "
              "another key): one local fixer row",
              [(r["seat_class"], r["role"], r["seat"]) for r in two] == [("local", "fixer", "fixer-g-1")])
        check("a day's `t` is its latest stamp, not its last-written one", two[0]["t"] == "2026-11-01T02:00:00Z")
        # the reader this ledger feeds: round_metrics.token_line, unchanged
        spec = importlib.util.spec_from_file_location("round_metrics", HERE / "round_metrics.py")
        rm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rm)
        merges = [{"class": "production", "ct": rm.epoch("2026-11-01T12:00:00Z")}]
        a, b = rm.epoch("2026-11-01T00:00:00Z"), rm.epoch("2026-11-03T00:00:00Z")
        line = rm.token_line(out.parent, merges, a, b)
        check("round_metrics reads the ledger and prints unread while the cloud class has no row",
              "seat classes with no ledger row: cloud;" in line)
        with open(out, "a") as f:
            f.write("2026-11-01T05:00:00Z\tcloud\t5\n")
        check("one cloud row makes it read, summing `tokens` (null control for the unread arm)",
              rm.token_line(out.parent, merges, a, b).startswith("tokens 4449 per production merge"))

        check("HPO_SEAT_KEY parses seat header and glued/keyless null controls return None",
              parse_header("HEADER\nHPO_SEAT_KEY: role=fixer group=G-AGY model=pro\nbody")
              == {"group": "G-AGY", "role": "fixer", "dimension": "-", "model": "pro", "seat": "-"}
              and parse_header('HPO_SEAT_KEY="role=fixer group=G-AGY" extra=a=b')
              == {"group": "G-AGY", "role": "fixer", "dimension": "-", "model": "-", "seat": "-"}
              and parse_header("xHPO_SEAT_KEY: role=fixer") is None
              and parse_header("HPO_SEAT_KEY: see docs") is None)

        brain = Path(tmp) / "agy_brain"
        logs1 = brain / "conv-1" / ".system_generated" / "logs"
        logs2 = brain / "v1" / "default" / "conv-2" / ".system_generated" / "logs"
        logs3 = brain / "conv-3" / ".system_generated" / "logs"
        logs_empty = brain / "conv-empty" / ".system_generated" / "logs"
        logs1.mkdir(parents=True)
        logs2.mkdir(parents=True)
        logs3.mkdir(parents=True)
        logs_empty.mkdir(parents=True)
        (logs1 / "transcript.jsonl").write_text(json.dumps({
            "role": "model", "createdAt": "2026-11-01T04:00:00Z",
            "usageMetadata": {"promptTokenCount": 999, "candidatesTokenCount": 999},
        }) + "\n")
        (logs1 / "transcript_full.jsonl").write_text(
            json.dumps({"role": "user", "createdAt": "2026-11-01T04:00:00Z",
                        "parts": [{"text": "Task\nHPO_SEAT_KEY: role=fixer group=G-AGY model=pro"}]}) + "\n"
            + json.dumps({"role": "model", "id": "am1", "requestId": "ar1", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01T04:01:00Z",
                          "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 30,
                                            "thoughtsTokenCount": 10, "cachedContentTokenCount": 50}}) + "\n"
            + json.dumps({"role": "model", "id": "am1", "requestId": "ar1", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01T04:01:01Z",
                          "usageMetadata": {"promptTokenCount": 120, "candidatesTokenCount": 30,
                                            "thoughtsTokenCount": 10, "cachedContentTokenCount": 50}}) + "\n"
        )
        (logs2 / "transcript.jsonl").write_text(
            json.dumps({"stepType": "CORTEX_STEP_TYPE_USER_INPUT", "createdAt": "2026-11-01T04:10:00Z",
                        "userInput": {"items": [{"text": "orchestrator sweep"}]}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_PLANNER_RESPONSE",
                                   "metadata": {"createdAt": "2026-11-01T04:11:00Z", "model": "gemini-flash"},
                                   "plannerResponse": {"usageMetadata": {"promptTokenCount": 80, "candidatesTokenCount": 20}}}}) + "\n"
        )
        (logs3 / "transcript.jsonl").write_text(
            json.dumps({"role": "user", "createdAt": "2026-11-01T04:20:00Z", "content": "no telemetry session"}) + "\n"
        )
        agy_found = list(sessions(brain))
        check("sessions() finds Antigravity brain conversations, preferring transcript_full over transcript",
              len(agy_found) == 3 and dict((s, m.name) for s, m, _ in agy_found).get("conv-1") == "transcript_full.jsonl"
              and dict((s, m.name) for s, m, _ in agy_found).get("v1/default/conv-2") == "transcript.jsonl"
              and [(s, m.name) for s, m, _ in sessions(logs1)] == [("conv-1", "transcript_full.jsonl")]
              and [(s, m.name) for s, m, _ in sessions(brain / "conv-1")] == [("conv-1", "transcript_full.jsonl")])
        agy_rm = Path(tmp) / "agy_rm"
        agy_rm.mkdir()
        agy_out = agy_rm / "tokens.tsv"
        n_agy, r_agy = collect([proj2], agy_out, agy_brains=[brain])
        agy_rows = read_ledger(agy_out)
        by_sess = {r["session"]: r for r in agy_rows}
        c1 = by_sess.get("conv-1", {})
        c2 = by_sess.get("v1/default/conv-2", {})
        check("antigravity usageMetadata counts non-cached input, output+thoughts, cached read once per id and marks absent cache_creation",
              n_agy == 3 and r_agy == 4
              and [c1.get(k) for k in ("seat_class", "group", "role", "model", *FIELDS, "tokens")]
              == ["local", "G-AGY", "fixer", "pro", "70", "40", "0", "50", "160"]
              and c1.get("telemetry") == "partial:absent=cache_creation_input_tokens")
        check("antigravity session without seat key is orchestrator and absent cache fields stay numeric 0 + marked",
              [c2.get(k) for k in ("seat_class", "role", "model", *FIELDS, "tokens")]
              == ["orchestrator", "orchestrator", "gemini-flash", "80", "20", "0", "0", "100"]
              and c2.get("telemetry") == "partial:absent=cache_creation_input_tokens,cache_read_input_tokens")
        check("antigravity session with no usage telemetry emits no fake 0-token row (null control)",
              "conv-3" not in by_sess)
        with open(agy_out, "a") as f:
            f.write("2026-11-01T05:00:00Z\tcloud\t8\n")
        check("round_metrics parses mixed Claude + Antigravity tokens.tsv cleanly",
              rm.token_line(agy_rm, merges, a, b).startswith("tokens 2490 per production merge")
              and any("telemetry=absent:" in s for s in summary(agy_rows)))

        # Snake_case usage_metadata, cached subtraction + clamp, zero-cache null control, CORTEX userInput seat keys, stamps
        brain2 = Path(tmp) / "agy_brain2"
        snk = brain2 / "conv-snake" / ".system_generated" / "logs"
        snk_sub = brain2 / "conv-snake" / ".system_generated" / "subagents"
        zcache = brain2 / "conv-zcache" / ".system_generated" / "logs"
        fcache = brain2 / "conv-fcache" / ".system_generated" / "logs"
        for d in (snk, snk_sub, zcache, fcache):
            d.mkdir(parents=True)
        (snk / "transcript.jsonl").write_text(
            "[]\n"
            + json.dumps({"stepType": "CORTEX_STEP_TYPE_USER_INPUT", "createdAt": "2026-11-01",
                          "userInput": {"items": [{"text": "HPO_SEAT_KEY: role=reviewer group=G-SNK model=flash"}]}}) + "\n"
            + json.dumps({"role": "model", "usageMetadata": {"promptTokenCount": 50}}) + "\n"
            + json.dumps({"role": "model", "createdAt": "2026", "usageMetadata": {"promptTokenCount": 50}}) + "\n"
            + json.dumps({"role": "model", "id": "sm1", "requestId": "sr1", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01",
                          "usage_metadata": {"prompt_token_count": 1000, "cached_content_token_count": 800,
                                             "candidates_token_count": 50, "thoughts_token_count": 20,
                                             "cache_creation_input_tokens": 15, "total_token_count": 1070}}) + "\n"
        )
        (snk_sub / "agent-sub1.jsonl").write_text(
            json.dumps({"step": {"type": "CORTEX_STEP_TYPE_USER_INPUT", "createdAt": "2026-11-01T06:00:00Z",
                                 "userInput": {"userResponse": "HPO_SEAT_KEY: role=verifier group=G-SNK"}}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_USER_INPUT", "createdAt": "2026-11-01T06:00:01Z",
                                   "userInput": "bad"}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_PLANNER_RESPONSE",
                                   "metadata": {"createdAt": "2026-11-01T06:01:00Z", "model": "gemini-flash"},
                                   "plannerResponse": {"usage_metadata": {"prompt_token_count": 60, "candidates_token_count": 10}}}}) + "\n"
        )
        (zcache / "transcript.jsonl").write_text(
            json.dumps({"role": "user", "createdAt": "2026-11-01T07:00:00Z", "content": "HPO_SEAT_KEY: role=designer group=G-ZC"}) + "\n"
            + json.dumps({"role": "model", "id": "zm1", "requestId": "zr1", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01T07:01:00Z",
                          "usage_metadata": {"prompt_token_count": 200, "cached_content_token_count": 0,
                                             "candidates_token_count": 50, "thoughts_token_count": 20}}) + "\n"
        )
        (fcache / "transcript.jsonl").write_text(
            json.dumps({"role": "model", "id": "fm0", "requestId": "fr0", "model": "gemini-3-pro",
                        "createdAt": "2026-11-01T08:00:00Z",
                        "usageMetadata": {"thoughtsTokenCount": 20}}) + "\n"
            + json.dumps({"role": "user", "createdAt": "2026-11-01T08:00:05Z", "content": "HPO_SEAT_KEY: role=fixer group=G-FC"}) + "\n"
            + json.dumps({"role": "model", "id": "fm1", "requestId": "fr1", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01T08:01:00Z",
                          "usageMetadata": {"promptTokenCount": 100, "cachedContentTokenCount": 100,
                                            "candidatesTokenCount": 10}}) + "\n"
            + json.dumps({"role": "model", "id": "fm2", "requestId": "fr2", "model": "gemini-3-pro",
                          "createdAt": "2026-11-01T08:02:00Z",
                          "usageMetadata": {"promptTokenCount": 50, "cachedContentTokenCount": 80,
                                            "candidatesTokenCount": 5}}) + "\n"
        )
        b2_out = Path(tmp) / "b2.tsv"
        collect([], b2_out, agy_brains=[brain2])
        b2_rows = read_ledger(b2_out)
        b2_by = {(r["session"], r["agent"]): r for r in b2_rows}
        rsnk = b2_by.get(("conv-snake", "-"), {})
        rsub = b2_by.get(("conv-snake", "sub1"), {})
        rzc = b2_by.get(("conv-zcache", "-"), {})
        rfc = b2_by.get(("conv-fcache", "-"), {})
        check("snake_case usage_metadata subtracts cached tokens, counts cache_creation, and marks recorded",
              [rsnk.get(k) for k in ("seat_class", "group", "role", *FIELDS, "tokens", "telemetry")]
              == ["local", "G-SNK", "reviewer", "200", "70", "15", "800", "1085", "recorded"]
              and not any("telemetry=absent:" in s for s in summary([rsnk])))
        check("CORTEX userResponse attributes subagent key and ignores non-dict userInput",
              (rsub.get("seat_class"), rsub.get("group"), rsub.get("role"), rsub.get("tokens"))
              == ("local", "G-SNK", "verifier", "70"))
        check("zero-cache usage_metadata null control preserves prompt_token_count intact",
              [rzc.get(k) for k in (*FIELDS, "tokens")] == ["200", "70", "0", "0", "270"])
        check("100% cached or over-cached Gemini prompt clamps non-cached input_tokens at 0",
              [rfc.get(k) for k in (*FIELDS, "tokens")] == ["0", "35", "0", "180", "215"])
        _, rt_days = read_transcript(logs2 / "transcript.jsonl", set())
        check("read_transcript keys days by YYYY-MM-DD and _stamp_of returns '' when absent",
              "2026-11-01" in rt_days and _stamp_of({}) == "")

        r_abs = subprocess.run([sys.executable, "-I", str(HERE / "token_ledger.py"), "collect",
                                "--projects", str(proj2), "--agy-brain", str(Path(tmp) / "absent_brain"),
                                "--out", str(Path(tmp) / "abs.tsv")], capture_output=True, text=True)
        check("collect with absent --agy-brain leaves brain unread without failing Claude projects",
              r_abs.returncode == 0 and "agy-brain=unread" in r_abs.stdout and len(read_ledger(Path(tmp) / "abs.tsv")) == 1)
        r_only = subprocess.run([sys.executable, "-I", str(HERE / "token_ledger.py"), "collect",
                                 "--agy-brain", str(brain), "--out", str(Path(tmp) / "only_agy.tsv")],
                                capture_output=True, text=True)
        check("collect with --agy-brain alone reads Antigravity brain into tokens.tsv",
              r_only.returncode == 0 and len(read_ledger(Path(tmp) / "only_agy.tsv")) == 2)
        r_none = subprocess.run([sys.executable, "-I", str(HERE / "token_ledger.py"), "collect",
                                 "--out", str(Path(tmp) / "none.tsv")], capture_output=True, text=True)
        check("collect without --projects or --agy-brain refuses rc 2", r_none.returncode == 2)
    if mutants and not os.environ.get("_TL_SELFTEST_CHILD"):
        r_nm = subprocess.run([sys.executable, "-I", __file__, "--self-test", "--no-mutants"],
                              env={**os.environ, "_TL_SELFTEST_CHILD": "1"}, capture_output=True, text=True)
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
                mp = Path(md) / "token_ledger.py"
                (Path(md) / "round_metrics.py").write_text((HERE / "round_metrics.py").read_text())
                mp.write_text(code.replace(old, new) + mark + table + sep + tail.replace(old, new))
                spec = importlib.util.spec_from_file_location(f"tl_mutant_{mid}", mp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                out_s = io.StringIO()
                saved, sys.stdout = sys.stdout, out_s
                try:
                    mod.self_test(mutants=False)
                finally:
                    sys.stdout = saved
            check(f"mutant {mid} killed by: {case}", f"FAIL {case}" in out_s.getvalue())
    print(f"token_ledger self-test: {passed} passed, {failed} failed")
    return 1 if failed else 0


#: (old, new, the check that must fail)
MUTANTS = {
    "hpo_seat_key_ignored": (
        'HEADER = re.compile(r"(?:^|(?<= ))(?:Seat key: |HPO_SEAT_KEY(?::[ \\t]*|=(?:[\\"\'])?))(.*)$", re.M)',
        'HEADER = re.compile(r"(?:^|(?<= ))Seat key: (.*)$", re.M)',
        "HPO_SEAT_KEY parses seat header and glued/keyless null controls return None"),
    "transcript_full_pref": (
        '        full, compact = ld / "transcript_full.jsonl", ld / "transcript.jsonl"',
        '        full, compact = ld / "__nope__", ld / "transcript.jsonl"',
        "sessions() finds Antigravity brain conversations, preferring transcript_full over transcript"),
    "usage_metadata_ignored": (
        '        um = (n.get("usageMetadata") or n.get("usage_metadata")',
        '        um = (None',
        "antigravity usageMetadata counts non-cached input, output+thoughts, cached read once per id and marks absent cache_creation"),
    "cached_double_counted": (
        '                got["input_tokens"] = max(0, prompt - (cached or 0))',
        '                got["input_tokens"] = prompt',
        "antigravity usageMetadata counts non-cached input, output+thoughts, cached read once per id and marks absent cache_creation"),
    "snake_case_ignored": (
        '    v = um.get(camel) if um.get(camel) is not None else um.get(snake)',
        '    v = um.get(camel)',
        "snake_case usage_metadata subtracts cached tokens, counts cache_creation, and marks recorded"),
    "absent_marking_dropped": (
        '                tel = "partial:absent=" + ",".join(absent) if absent else "recorded"',
        '                tel = "recorded"',
        "antigravity usageMetadata counts non-cached input, output+thoughts, cached read once per id and marks absent cache_creation"),
    "absent_brain_refused": (
        '            absent_brains = [p for p in a.agy_brain if not p.is_dir()]',
        '            absent_brains = [p for p in a.agy_brain if not p.is_dir()]\n            if absent_brains:\n                raise Refusal("absent")',
        "collect with absent --agy-brain leaves brain unread without failing Claude projects"),
}


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test(mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(prog="token_ledger.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("header")
    for k in KEYS:
        h.add_argument(f"--{k}", default="")
    c = sub.add_parser("collect")
    c.add_argument("--projects", action="append", default=[], type=Path)
    c.add_argument("--agy-brain", action="append", default=[], type=Path)
    c.add_argument("--out", required=True, type=Path)
    c.add_argument("--seat-class", choices=("cloud",))
    s = sub.add_parser("summary")
    s.add_argument("--ledger", required=True, type=Path)
    s.add_argument("--since", default="")
    s.add_argument("--until", default="")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "header":
            print(header(**{k: getattr(a, k) for k in KEYS}))
        elif a.cmd == "collect":
            if not a.projects and not a.agy_brain:
                ap.error("one of --projects or --agy-brain is required")
            missing = [str(p) for p in a.projects if not p.is_dir()]
            if missing:
                raise Refusal(f"no project directory: {', '.join(missing)}")
            absent_brains = [p for p in a.agy_brain if not p.is_dir()]
            n, read = collect(a.projects, a.out, a.seat_class, a.agy_brain)
            suffix = ", agy-brain=unread" if absent_brains else ""
            print(f"token_ledger: {n} rows from {read} transcripts into {a.out}{suffix}")
        else:
            print("\n".join(summary(read_ledger(a.ledger), a.since, a.until)))
    except Refusal as e:
        print(f"token_ledger: refused: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
