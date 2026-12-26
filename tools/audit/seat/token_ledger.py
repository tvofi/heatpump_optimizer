#!/usr/bin/env python3
"""token_ledger.py -- decision 0018's token ledger: usage per seat, every field apart.

    python3 -I tools/audit/seat/token_ledger.py header --role R [--group G] [--model M] [--dimension D] [--seat S]
    python3 -I tools/audit/seat/token_ledger.py collect [--projects DIR ...] [--agy-brain DIR ...]
                                                        [--cloud-repo DIR [--cloud-ref REF] [--cloud-yield-out FILE]]
                                                        --out FILE [--seat-class cloud]
    python3 -I tools/audit/seat/token_ledger.py publish-cloud [--projects DIR ...] [--agy-brain DIR ...]
                                                              [--session-id ID] [--repo DIR] [--ref REF]
                                                              [--since ISO] [--until ISO]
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
Agent tool, whose first message the spawning session writes and no rule keys.
Its row is `seat=-`, and check_scopes --round prints its refusal unread while
the graded window holds one (`ledger_unread`).

THE SOURCE. A Claude project directory holds `<session>.jsonl` (the session's
own transcript) and `<session>/subagents/agent-<id>.jsonl` (each spawned seat's);
`sessions()` yields both per session, importable by any reader. Every assistant
line carries `message.usage`; one API response is written once per content
block, so usage is counted once per (message id, request id) over the whole
session. The four fields are kept apart (FIELDS); `tokens` is their sum.

THE CLASS (round_metrics.SEAT_CLASSES): a session's own transcript with no seat
key is the orchestrator's; with one, a local seat run as its own session; every
subagent transcript is a local seat. `--seat-class cloud` labels every row cloud.
A cloud seat's transcript lives only in its own container (the client's project
directory for this checkout, `<$CLAUDE_CODE_SESSION_ID>.jsonl`). `publish-cloud`
publishes at exit only that session's validated usage rows (`tokens.tsv`, no
free text) and `session_yield.py`'s count-only `yield.json` to
`refs/heads/cloud-telemetry` via `cloud_dispatch.publish_tree_updates`
(R12-EVAL-CLOUD-TRANSCRIPTS). `collect --cloud-repo DIR` reads that ref from a
scratch repo without touching DIR's refs and merges valid cloud rows into `--out`
(plus optional `--cloud-yield-out`); until a cloud row lands in the window,
round_metrics' `tokens` line prints unread, never a partial.

THE LEDGER `--out` (the beat's `<state>/scorecard/tokens.tsv`, round_metrics'
input): one row per (session, agent, UTC day), columns COLUMNS, `t` the day's
last usage stamp. A pass replaces the rows of every transcript it read and keeps
the rest, so a transcript the client has since pruned keeps its rows.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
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
_SIBLING_DIR = HERE
_TESTS_DIR = HERE.parents[2] / "tests"
FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
KEYS = ("group", "role", "dimension", "model", "seat")
COLUMNS = ("t", "seat_class", "tokens", *FIELDS, "session", "agent", *KEYS, "telemetry")
HEADER = re.compile(r"(?:^|(?<= ))(?:Seat key: |HPO_SEAT_KEY(?::[ \t]*|=(?:[\"'])?))(.*)$", re.M)
VALUE = re.compile(r"[A-Za-z0-9._/@+-]+")
CLOUD_TELEMETRY_REF = "cloud-telemetry"
#: The only form of a session id that is published: a session link is the raw id and a fixed address.
SESSION_KEY_RE = re.compile(r"^h-[0-9a-f]{16}$")
SESSION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/@+-]{0,191}$")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})?)?$")
DIGITS_RE = re.compile(r"^\d+$")
_FIELD_ALT = "|".join(FIELDS)
TELEMETRY_RE = re.compile(rf"^(?:recorded|partial:absent=(?:{_FIELD_ALT})(?:,(?:{_FIELD_ALT}))*)$")
CLOUD_PATH_RE = re.compile(r"^sessions/(h-[0-9a-f]{16})/(tokens\.tsv|yield\.json)$")
_ANY_HOME_RE = re.compile(r"/(?:Users|home)/")
#: Any `@` but a model name's version suffix (`model@20251101`, `model@latest`).
_MAIL_RE = re.compile(r"@(?!(?:\d+|default|latest)$)")


def _sibling(name: str):
    spec = importlib.util.spec_from_file_location(name, _SIBLING_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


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


def _session_rows(sid: str, main: Path, subs: list[Path], seat_class: str | None = None) -> list[dict]:
    rows: list[dict] = []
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


def rows_of(project: Path, seat_class: str | None = None) -> list[dict]:
    return [r for sid, main, subs in sessions(project) for r in _session_rows(sid, main, subs, seat_class)]


def _rows_to_tsv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLUMNS, delimiter="\t", extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def _write_atomic(out: Path, text: str, prefix: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, prefix=prefix)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, out)


def session_key(sid: str) -> str:
    """The hashed key a session is published under, never the id; refuses host paths or traversal."""
    if not isinstance(sid, str) or not SESSION_ID_RE.fullmatch(sid) or ".." in sid.split("/"):
        raise Refusal(f"invalid session id: {sid!r}")
    if _ANY_HOME_RE.search(sid):
        raise Refusal("session id contains a host path")
    ref_privacy = _sibling("ref_privacy")
    why = ref_privacy.refusal(f"{CLOUD_TELEMETRY_REF}/s", (("session", sid),))
    if why:
        raise Refusal(f"session id refused by ref_privacy: {why}")
    return "h-" + hashlib.sha256(sid.encode("utf-8")).hexdigest()[:16]


def validate_cloud_tsv(text: str) -> list[dict]:
    """Validate a cloud seat's published tokens.tsv strictly; refuse any non-count or leaking field."""
    if not text:
        raise Refusal("empty tokens.tsv")
    reader = csv.reader(io.StringIO(text), delimiter="\t")
    try:
        hdr = next(reader)
    except StopIteration:
        raise Refusal("empty tokens.tsv")
    if hdr != list(COLUMNS):
        raise Refusal("tokens.tsv header mismatch")
    ref_privacy = _sibling("ref_privacy")
    rows: list[dict] = []
    for raw in reader:
        if len(raw) != len(COLUMNS):
            raise Refusal("tokens.tsv row column count mismatch")
        r = dict(zip(COLUMNS, raw))
        if not ISO_RE.fullmatch(r["t"]):
            raise Refusal(f"invalid timestamp: {r['t']!r}")
        if r["seat_class"] != "cloud":
            raise Refusal(f"cloud tokens.tsv row has seat_class={r['seat_class']!r}")
        if not all(DIGITS_RE.fullmatch(r[k]) for k in ("tokens", *FIELDS)):
            raise Refusal("tokens.tsv count field is not a non-negative integer")
        if int(r["tokens"]) != sum(int(r[k]) for k in FIELDS):
            raise Refusal("tokens.tsv tokens total does not match sum of fields")
        if not TELEMETRY_RE.fullmatch(r["telemetry"]):
            raise Refusal(f"invalid telemetry field: {r['telemetry']!r}")
        for k in ("session", "agent", *KEYS):
            if not VALUE.fullmatch(r[k]) or _ANY_HOME_RE.search(r[k]):
                raise Refusal(f"invalid or host-path value in column {k}")
            if _MAIL_RE.search(r[k]):
                raise Refusal(f"mail-shaped value in column {k}")
        if not SESSION_KEY_RE.fullmatch(r["session"]):
            raise Refusal("tokens.tsv session is not a hashed session key")
        why = ref_privacy.refusal(CLOUD_TELEMETRY_REF, tuple((k, r[k]) for k in ("session", "agent", *KEYS)))
        if why:
            raise Refusal(f"tokens.tsv row refused by ref_privacy: {why}")
        rows.append(r)
    return rows


def select_sessions(sources: list[Path], session_id: str) -> tuple[str, Path, list[Path]]:
    """Return the one (sid, main, subs) matching session_id across sources, refusing 0 or ambiguity."""
    session_key(session_id)
    found = [(sid, main, subs) for p in sources for sid, main, subs in sessions(p) if sid == session_id]
    if not found:
        raise Refusal(f"session {session_id!r} not found")
    if len({m.resolve() for _, m, _ in found}) > 1:
        raise Refusal(f"session {session_id!r} matched multiple transcripts")
    return found[0]


def project_dir(repo: Path) -> Path:
    """The client's project directory for `repo`: every char outside [A-Za-z0-9] becomes `-`."""
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(repo.resolve()))


def _default_cloud_projects(repo: Path, session_id: str) -> list[Path]:
    root = Path.home() / ".claude" / "projects"
    if not root.is_dir():
        return []
    preferred = project_dir(repo)
    if (preferred / f"{session_id}.jsonl").is_file():
        return [preferred]
    return sorted(d for d in root.iterdir() if d.is_dir() and (d / f"{session_id}.jsonl").is_file())


def publish_cloud(projects: list[Path], repo: Path, *, session_id: str = "",
                  agy_brains: list[Path] | None = None, ref: str = CLOUD_TELEMETRY_REF,
                  since: str = "", until: str = "", yield_fn=None) -> tuple[str, str, int]:
    """Publish one cloud seat's usage rows and count-only yield JSON to `refs/heads/<ref>`."""
    sid_raw = session_id or os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    key = session_key(sid_raw)
    explicit = list(projects) + [p for p in (agy_brains or ()) if Path(p).is_dir()]
    sources = explicit if explicit else _default_cloud_projects(repo, sid_raw)
    if not sources:
        raise Refusal(f"no transcript directory found for session {sid_raw!r}")
    sid, main, subs = select_sessions(sources, sid_raw)
    rows = _session_rows(key, main, subs, seat_class="cloud")
    tokens_text = _rows_to_tsv(rows)
    validate_cloud_tsv(tokens_text)
    if yield_fn is None:
        sy = _sibling("session_yield")
        y_doc = sy.cloud_counts(sources, repo, session_id=sid, since=since, until=until, sessions_fn=sessions)
        y_doc = sy.validate_cloud_yield(y_doc, files=sy.tracked(repo))
    else:
        y_doc = yield_fn(sources, repo, sid, since, until)
    yield_text = json.dumps(y_doc, sort_keys=True, indent=2) + "\n"
    updates = {
        f"sessions/{key}/tokens.tsv": tokens_text,
        f"sessions/{key}/yield.json": yield_text,
    }
    message = f"cloud-telemetry: {key}"
    if any(sid in text for text in (ref, message, *updates, *updates.values())):
        raise Refusal("the raw session id would be published")
    cd = _sibling("cloud_dispatch")
    try:
        commit = cd.publish_tree_updates(repo, ref, updates, message, attempts=5)
    except cd.Refusal as e:
        raise Refusal(str(e))
    return commit, key, len(rows)


def fetch_cloud_telemetry(repo_dir: Path, ref: str = CLOUD_TELEMETRY_REF) -> tuple[dict[str, dict[str, str]], str]:
    """Read `sessions/<key>/{tokens.tsv,yield.json}` from origin's `refs/heads/<ref>` via a scratch repo.

    Returns `(docs_by_key, status)` where status is `ok`, `absent`, or `unread`. Never writes to `repo_dir`.
    """
    ref_privacy = _sibling("ref_privacy")
    why = ref_privacy.refusal(ref, ())
    if why:
        raise Refusal(f"cloud telemetry ref refused: {why}")
    rem = subprocess.run(["git", "-C", str(repo_dir), "remote", "get-url", "origin"],
                         capture_output=True, text=True)
    if rem.returncode != 0 or not rem.stdout.strip():
        raise Refusal(f"no git origin remote at {repo_dir}")
    remote_url = rem.stdout.strip()
    if str(_TESTS_DIR) not in sys.path:
        sys.path.insert(0, str(_TESTS_DIR))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory() as td:
        scratch = Path(td) / "repo"
        throwaway_git_init(scratch, "-q")
        subprocess.run(["git", "-C", str(scratch), "remote", "add", "origin", remote_url],
                       capture_output=True, text=True, check=True)
        ls = subprocess.run(["git", "-C", str(scratch), "ls-remote", "origin", f"refs/heads/{ref}"],
                            capture_output=True, text=True)
        if ls.returncode != 0:
            print(f"token_ledger: cloud-telemetry unread: {(ls.stderr or ls.stdout).strip()[:160]}", file=sys.stderr)
            return {}, "unread"
        tip = ls.stdout.split()[0] if ls.stdout.strip() else ""
        if not tip:
            return {}, "absent"
        ft = subprocess.run(["git", "-C", str(scratch), "fetch", "-q", "--no-tags", "--depth=1",
                             "origin", f"refs/heads/{ref}"], capture_output=True, text=True)
        if ft.returncode != 0:
            print(f"token_ledger: cloud-telemetry fetch failed: {(ft.stderr or ft.stdout).strip()[:160]}",
                  file=sys.stderr)
            return {}, "unread"
        tree = subprocess.run(["git", "-C", str(scratch), "ls-tree", "-r", "--name-only", tip],
                              capture_output=True, text=True)
        if tree.returncode != 0:
            return {}, "unread"
        docs: dict[str, dict[str, str]] = {}
        for rel in tree.stdout.splitlines():
            m = CLOUD_PATH_RE.fullmatch(rel)
            if not m:
                continue
            show = subprocess.run(["git", "-C", str(scratch), "show", f"{tip}:{rel}"],
                                  capture_output=True, text=True)
            if show.returncode == 0:
                docs.setdefault(m.group(1), {})[m.group(2)] = show.stdout
        return docs, "ok"


def read_ledger(path: Path) -> list[dict]:
    try:
        return list(csv.DictReader(io.StringIO(Path(path).read_text()), delimiter="\t"))
    except OSError:
        return []


def collect_with_status(projects: list[Path], out: Path, seat_class: str | None = None,
                        agy_brains: list[Path] | None = None, *,
                        cloud_repo: Path | None = None, cloud_ref: str = CLOUD_TELEMETRY_REF,
                        cloud_yield_out: Path | None = None) -> tuple[int, int, str]:
    """Rewrite `out` with fresh local/agy rows, optional fetched cloud-telemetry rows, and kept rows.
    Returns `(rows written, transcripts read, cloud_status)`."""
    sources = list(projects) + [p for p in (agy_brains or ()) if Path(p).is_dir()]
    fresh = [r for p in sources for r in rows_of(p, seat_class)]
    read = {(sid, "-" if path == main else path.stem.removeprefix("agent-"))
            for p in sources for sid, main, subs in sessions(p) for path in [main, *subs]}
    cloud_status = ""
    if cloud_repo is not None:
        docs, cloud_status = fetch_cloud_telemetry(cloud_repo, ref=cloud_ref)
        if cloud_status == "ok":
            sy = _sibling("session_yield")
            yield_records: list[dict] = []
            for key in sorted(docs):
                files = docs[key]
                if "tokens.tsv" in files:
                    try:
                        crows = validate_cloud_tsv(files["tokens.tsv"])
                        fresh.extend(crows)
                        read.update((r["session"], r["agent"]) for r in crows)
                    except Refusal as e:
                        print(f"token_ledger: skipped invalid cloud tokens.tsv for {key}: {e}", file=sys.stderr)
                if "yield.json" in files:
                    try:
                        raw_y = json.loads(files["yield.json"])
                        yield_records.append(sy.validate_cloud_yield(raw_y))
                    except (ValueError, sy.Refusal) as e:
                        print(f"token_ledger: skipped invalid cloud yield.json for {key}: {e}", file=sys.stderr)
            if cloud_yield_out is not None:
                _write_atomic(cloud_yield_out, json.dumps(yield_records, sort_keys=True, indent=2) + "\n",
                              ".cloud-yield.")
    kept = [r for r in read_ledger(out) if (r.get("session"), r.get("agent")) not in read]
    rows = sorted(kept + fresh, key=lambda r: (r["t"], r["session"], r["agent"]))
    _write_atomic(out, _rows_to_tsv(rows), ".tokens.")
    return len(rows), len(read), cloud_status


def collect(projects: list[Path], out: Path, seat_class: str | None = None,
            agy_brains: list[Path] | None = None, *,
            cloud_repo: Path | None = None, cloud_ref: str = CLOUD_TELEMETRY_REF,
            cloud_yield_out: Path | None = None) -> tuple[int, int]:
    """Rewrite `out`: the rows of every transcript read now, plus kept rows of transcripts not read.
    Returns (rows written, transcripts read)."""
    n, read, _ = collect_with_status(projects, out, seat_class, agy_brains,
                                     cloud_repo=cloud_repo, cloud_ref=cloud_ref,
                                     cloud_yield_out=cloud_yield_out)
    return n, read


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

        # R12-EVAL-CLOUD-TRANSCRIPTS: publish-cloud, validation, privacy, and collect --cloud-repo
        tests_dir = _TESTS_DIR
        if str(tests_dir) not in sys.path:
            sys.path.insert(0, str(tests_dir))
        from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init
        with throwaway_git_environ():
            bare = Path(tmp) / "cloud_origin.git"
            cloud_wt = Path(tmp) / "cloud_wt"
            host_wt = Path(tmp) / "host_wt"
            throwaway_git_init(bare, "-q", "--bare")
            throwaway_git_init(cloud_wt, "-q", "-b", "main")
            (cloud_wt / ".claude" / "rules").mkdir(parents=True)
            (cloud_wt / ".claude" / "rules" / "gate-scoping.md").write_text("rule\n")
            (cloud_wt / "tools" / "pr").mkdir(parents=True)
            (cloud_wt / "tools" / "pr" / "prepr.sh").write_text("#!/bin/sh\n")
            subprocess.run(["git", "-C", str(cloud_wt), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(cloud_wt), "commit", "-qm", "first"], check=True)
            subprocess.run(["git", "-C", str(cloud_wt), "remote", "add", "origin", str(bare)], check=True)
            subprocess.run(["git", "-C", str(cloud_wt), "push", "-q", "origin", "main"], check=True)
            throwaway_git_clone(bare, host_wt, "-q")

            cloud_proj = Path(tmp) / "cloud_proj"
            (cloud_proj / "cs-1" / "subagents").mkdir(parents=True)
            secret_msg = "PRIVATE_OPINION_TEXT_DO_NOT_PUBLISH"
            secret_out = "REFUSE: secret host output " + "/" + "Users/alice/private"
            (cloud_proj / "cs-1.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:00:00Z", text=key + "\n" + secret_msg)
                + _line("assistant", "cm1", "cr1", "2026-11-01T09:01:00Z", u)
                + json.dumps({"type": "attachment", "timestamp": "2026-11-01T09:01:05Z", "attachment": {
                    "type": "nested_memory", "path": "checkout/.claude/rules/gate-scoping.md",
                    "displayPath": ".claude/rules/gate-scoping.md", "content": secret_msg}}) + "\n"
                + json.dumps({"type": "assistant", "timestamp": "2026-11-01T09:01:10Z", "message": {
                    "role": "assistant", "content": [{"type": "tool_use", "id": "bu1", "name": "Bash",
                                                      "input": {"command": "bash tools/pr/prepr.sh"}}]}} ) + "\n"
                + json.dumps({"type": "user", "timestamp": "2026-11-01T09:01:11Z", "message": {
                    "role": "user", "content": [{"type": "tool_result", "tool_use_id": "bu1", "is_error": True,
                                                 "content": f"Exit code 2\n{secret_out}"}]}}) + "\n"
                + json.dumps({"type": "assistant", "timestamp": "2026-11-01T09:01:20Z", "message": {
                    "role": "assistant", "content": [{"type": "tool_use", "id": "wf1", "name": "Workflow",
                                                      "input": {"name": "SECRET_FLOW_NAME"}}]}} ) + "\n"
                + json.dumps({"type": "user", "timestamp": "2026-11-01T09:01:21Z", "message": {
                    "role": "user", "content": [{"type": "tool_result", "tool_use_id": "wf1", "content": "started"}]}}) + "\n"
            )
            (cloud_proj / "cs-1" / "subagents" / "agent-sub1.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:02:00Z", text=key)
                + _line("assistant", "cm2", "cr2", "2026-11-01T09:02:01Z", u)
            )
            (cloud_proj / "cs-other.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:03:00Z", text="OTHER_SESSION_SECRET")
                + _line("assistant", "cm3", "cr3", "2026-11-01T09:03:01Z", u)
            )
            (cloud_proj / "cs-zero.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:04:00Z", text="zero usage session")
            )

            # Null control before publish: collect --cloud-repo leaves cloud unread in round_metrics
            ct_dir = Path(tmp) / "ct_rm"
            ct_dir.mkdir()
            ct_out = ct_dir / "tokens.tsv"
            ct_yield = ct_dir / "cloud-yield.json"
            n_pre, r_pre, st_pre = collect_with_status([proj], ct_out, cloud_repo=host_wt, cloud_yield_out=ct_yield)
            check("before publish: cloud-telemetry is absent and round_metrics prints cloud unread (null control)",
                  st_pre == "absent" and not ct_yield.exists()
                  and "seat classes with no ledger row: cloud;" in rm.token_line(ct_dir, merges, a, b))

            # Publish refuses missing/unknown session-id and pushes nothing (even with a single transcript)
            solo_proj = Path(tmp) / "solo_proj"
            solo_proj.mkdir()
            (solo_proj / "solo.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:00:00Z", text=key)
                + _line("assistant", "sm1", "sr1", "2026-11-01T09:01:00Z", u)
            )
            def _pub_refuses(**kw) -> bool:
                try:
                    publish_cloud(**kw)
                except Refusal:
                    return True
                return False
            check("publish_cloud refuses empty or unknown session_id and pushes nothing",
                  _pub_refuses(projects=[solo_proj], repo=cloud_wt, session_id="")
                  and _pub_refuses(projects=[solo_proj], repo=cloud_wt, session_id="no-such-sid")
                  and _pub_refuses(projects=[cloud_proj], repo=cloud_wt, session_id="../escape")
                  and not subprocess.run(["git", "-C", str(bare), "show-ref"], capture_output=True, text=True).stdout.count(CLOUD_TELEMETRY_REF))

            hashed = session_key("cs-1")
            raw_ids = ["cs-1", "00000000-1111-4222-8333-444444444444", "session_" + "01AbCdEfGh", "cse_" + "01AbCdEfGh",
                       "A" * 64, "v1/default/conv-2", hashed.upper(), hashed + "0", hashed[2:]]
            check("session_key hashes every id shape, never returning the id",
                  all(SESSION_KEY_RE.fullmatch(session_key(s)) and s not in session_key(s) for s in raw_ids)
                  and len({session_key(s) for s in raw_ids}) == len(raw_ids) and session_key("cs-1") == session_key("cs-1"))

            # Publish cs-1
            try:
                csha, ckey, nrows = publish_cloud([cloud_proj], cloud_wt, session_id="cs-1")
            except Refusal:
                csha, ckey, nrows = "", "", -1
            check("publish_cloud pushes cs-1 usage rows and yield.json to refs/heads/cloud-telemetry",
                  len(csha) == 40 and ckey == session_key("cs-1") and nrows == 2)
            kdir = f"sessions/{ckey}"
            pub_ls = subprocess.run(["git", "-C", str(bare), "ls-tree", "-r", "--name-only", f"refs/heads/{CLOUD_TELEMETRY_REF}"],
                                    capture_output=True, text=True, check=True).stdout.splitlines()
            check("only cs-1 is published, never sibling cs-other",
                  pub_ls == [f"{kdir}/tokens.tsv", f"{kdir}/yield.json"])
            pub_tok = subprocess.run(["git", "-C", str(bare), "show", f"refs/heads/{CLOUD_TELEMETRY_REF}:{kdir}/tokens.tsv"],
                                     capture_output=True, text=True, check=True).stdout
            pub_yld = subprocess.run(["git", "-C", str(bare), "show", f"refs/heads/{CLOUD_TELEMETRY_REF}:{kdir}/yield.json"],
                                     capture_output=True, text=True, check=True).stdout
            pub_msg = subprocess.run(["git", "-C", str(bare), "log", "-1", "--format=%B", f"refs/heads/{CLOUD_TELEMETRY_REF}"],
                                     capture_output=True, text=True, check=True).stdout
            blob_all = pub_tok + pub_yld + pub_msg
            check("no transcript content, refusal line, workflow name, host path, or sibling id is published",
                  secret_msg not in blob_all and secret_out not in blob_all and "SECRET_FLOW_NAME" not in blob_all
                  and "OTHER_SESSION_SECRET" not in blob_all and "cs-other" not in blob_all
                  and "PRIVATE_OPINION" not in blob_all)

            # Publish zero-usage session cs-zero: header-only tokens.tsv + yield.json
            _, zkey, znrows = publish_cloud([cloud_proj], cloud_wt, session_id="cs-zero")
            z_tok = subprocess.run(["git", "-C", str(bare), "show", f"refs/heads/{CLOUD_TELEMETRY_REF}:sessions/{zkey}/tokens.tsv"],
                                   capture_output=True, text=True, check=True).stdout
            check("zero-usage cloud session retains cs-1, emits header-only tokens.tsv (no fake 0 row)",
                  zkey == session_key("cs-zero") and znrows == 0 and validate_cloud_tsv(z_tok) == []
                  and f"{kdir}/tokens.tsv" in subprocess.run(
                      ["git", "-C", str(bare), "ls-tree", "-r", "--name-only", f"refs/heads/{CLOUD_TELEMETRY_REF}"],
                      capture_output=True, text=True, check=True).stdout)

            # Every byte the two publishes put on the remote: ref names, paths, blobs and commits of all history
            def _bare(*argv: str) -> str:
                return subprocess.run(["git", "-C", str(bare), *argv], capture_output=True, text=True, check=True).stdout
            tele = f"refs/heads/{CLOUD_TELEMETRY_REF}"
            published = _bare("show-ref") + _bare("log", "-p", "--root", "--format=raw", tele)
            check("no raw session id reaches a published file, path, commit or ref name; the hashed key is there instead",
                  "cs-1" not in published and "cs-zero" not in published
                  and published.count(ckey) > 2 and zkey in published)
            tip_before = _bare("rev-parse", tele)
            (cloud_proj / "cs-leak.jsonl").write_text(
                _line("user", "", "", "2026-11-01T09:05:00Z", text=key.replace("fixer-g-1", "fixer-cs-leak"))
                + _line("assistant", "cm5", "cr5", "2026-11-01T09:05:01Z", u))
            check("publish_cloud refuses a label or ref name carrying the raw session id and pushes nothing",
                  "fixer-cs-leak" in (cloud_proj / "cs-leak.jsonl").read_text()
                  and _pub_refuses(projects=[cloud_proj], repo=cloud_wt, session_id="cs-leak")
                  and _pub_refuses(projects=[cloud_proj], repo=cloud_wt, session_id="cs-1", ref="tele-cs-1")
                  and _bare("rev-parse", tele) == tip_before and "tele-cs-1" not in _bare("show-ref"))
            (cloud_proj / "cs-leak.jsonl").unlink()

            # The push itself is read, not only what this file validates: with that validator off, a home path in a row
            # still stops there, on `cloud_dispatch`'s two readers together and on content_guard.py alone.
            def _pushed_row(agent: str, content_only: bool = False) -> str:
                """What publishing cs-1 with `agent` in its rows ends in: the refusal, or `landed`."""
                real = {k: globals()[k] for k in ("validate_cloud_tsv", "_session_rows", "_sibling")}
                def _load(name: str):
                    mod = real["_sibling"](name)
                    if content_only and name == "cloud_dispatch":
                        mod.ref_privacy.refusal = lambda *x, **kw: None
                    return mod
                globals().update(validate_cloud_tsv=lambda text: [], _sibling=_load, _session_rows=lambda *x, **kw: [
                    {**r, "agent": agent} for r in real["_session_rows"](*x, **kw)])
                try:
                    publish_cloud([cloud_proj], cloud_wt, session_id="cs-1")
                    return "landed"
                except Refusal as e:
                    return str(e)
                finally:
                    globals().update(real)
            home = "/" + "Users/alice/checkout"
            leaks = [_pushed_row(home), _pushed_row(home, content_only=True)]
            tip_leak = _bare("rev-parse", tele)
            clean = _pushed_row("clean-agent", content_only=True)
            check("the push refuses a row holding a home path, on the content read alone too, and lands a clean one",
                  all(x.startswith(f"publish refused ({CLOUD_TELEMETRY_REF})") and home not in x for x in leaks)
                  and tip_leak == tip_before and clean == "landed" and _bare("rev-parse", tele) != tip_before
                  and "clean-agent" in _bare("show", f"{tele}:{kdir}/tokens.tsv"))
            publish_cloud([cloud_proj], cloud_wt, session_id="cs-1")  # the real rows again, for the checks below

            # Host collects from cloud-telemetry without modifying host_wt refs
            host_refs_before = subprocess.run(["git", "-C", str(host_wt), "show-ref"], capture_output=True, text=True).stdout
            n_post, r_post, st_post = collect_with_status([proj], ct_out, cloud_repo=host_wt, cloud_yield_out=ct_yield)
            host_refs_after = subprocess.run(["git", "-C", str(host_wt), "show-ref"], capture_output=True, text=True).stdout
            ct_rows = read_ledger(ct_out)
            ct_line = rm.token_line(ct_dir, merges, a, b)
            check("collect --cloud-repo fetches cloud rows so round_metrics reads tokens_per_change and leaves host_wt refs untouched",
                  st_post == "ok" and host_refs_before == host_refs_after
                  and ct_line.startswith("tokens 5555 per production merge")
                  and sum(1 for r in ct_rows if r["seat_class"] == "cloud") == 2
                  and json.loads(ct_yield.read_text()) and len(json.loads(ct_yield.read_text())) == 2)
            # Re-collecting replaces rather than duplicates
            n_re, _, st_re = collect_with_status([proj], ct_out, cloud_repo=host_wt, cloud_yield_out=ct_yield)
            check("re-collecting cloud-telemetry replaces rows instead of double-counting",
                  st_re == "ok" and n_re == n_post)

            # Invalid/tampered remote blob is skipped without corrupting valid rows
            def _val_refuses(txt: str) -> bool:
                try:
                    validate_cloud_tsv(txt)
                except Refusal:
                    return True
                return False
            hdr = "\t".join(COLUMNS) + "\n"
            good_row = f"2026-11-01T09:01:00Z\tcloud\t1111\t1\t10\t100\t1000\t{ckey}\t-\tG-1\tfixer\t-\topus\tfixer-g-1\trecorded\n"
            bad_cases = {
                "empty": "",
                "wrong_header": "t\tseat_class\ttokens\n",
                "bad_col_count": hdr + "2026-11-01T09:01:00Z\tcloud\t1\n",
                "wrong_class": hdr + good_row.replace("\tcloud\t", "\tlocal\t"),
                "bad_stamp": hdr + good_row.replace("2026-11-01T09:01:00Z", "yesterday"),
                "sum_mismatch": hdr + good_row.replace("\t1111\t", "\t9999\t"),
                "neg_tokens": hdr + good_row.replace("\t1\t", "\t-1\t"),
                "space_in_model": hdr + good_row.replace("\topus\t", "\topus opinion\t"),
                "host_path_session": hdr + good_row.replace(f"\t{ckey}\t", "\t" + "/" + "Users/alice/s1\t"),
                "public_home_session": hdr + good_row.replace(f"\t{ckey}\t", "\t" + "/" + "home/user/s1\t"),
                "host_path_label": hdr + good_row.replace("\tG-1\t", "\tx/" + "home/user/s1\t"),
                **{f"raw_session_{i}": hdr + good_row.replace(f"\t{ckey}\t", f"\t{s}\t") for i, s in enumerate(raw_ids)},
                **{f"mail_label_{i}": hdr + good_row.replace("\tfixer-g-1\t", f"\t{s}\t")
                   for i, s in enumerate(("a.b" + "@example.com", "a" + "@host", "a+b" + "@example.com-1", "@a"))},
                "bad_telemetry": hdr + good_row.replace("\trecorded\n", "\tfree_text\n"),
                "partial_bad_field": hdr + good_row.replace("\trecorded\n", "\tpartial:absent=secret\n"),
            }
            check("validate_cloud_tsv accepts valid row and refuses full invalid domain corpus",
                  len(validate_cloud_tsv(hdr + good_row)) == 1
                  and all(_val_refuses(v) for v in bad_cases.values())
                  and len(validate_cloud_tsv(hdr + good_row.replace("\topus\t", "\topus@20251101\t"))) == 1)

            # Tampered blob on remote ref is ignored while valid cs-1 row stays read
            bad_dir = Path(tmp) / "bad_pub"
            throwaway_git_clone(bare, bad_dir, "-q", "-b", CLOUD_TELEMETRY_REF)
            (bad_dir / "sessions" / session_key("tampered")).mkdir(parents=True)
            (bad_dir / "sessions" / session_key("tampered") / "tokens.tsv").write_text(bad_cases["space_in_model"])
            (bad_dir / "sessions" / session_key("tampered") / "yield.json").write_text('{"schema":1,"bad":true}\n')
            (bad_dir / "sessions" / "cs-raw").mkdir(parents=True)
            (bad_dir / "sessions" / "cs-raw" / "tokens.tsv").write_text(hdr + good_row)
            subprocess.run(["git", "-C", str(bad_dir), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(bad_dir), "commit", "-qm", "tamper"], check=True)
            subprocess.run(["git", "-C", str(bad_dir), "push", "-q", "origin", CLOUD_TELEMETRY_REF], check=True)
            try:
                n_t, _, st_t = collect_with_status([proj], ct_out, cloud_repo=host_wt, cloud_yield_out=ct_yield)
            except Refusal:
                n_t, st_t = -1, "raised"
            check("tampered cloud-telemetry entries are skipped without corrupting valid rows",
                  st_t == "ok" and n_t == n_post and len(json.loads(ct_yield.read_text())) == 2)

            check("a remote entry filed under a raw session id is not read, a hashed one is",
                  set(fetch_cloud_telemetry(host_wt)[0]) == {ckey, zkey, session_key("tampered")})

            # Offline/unreadable remote keeps previously collected cloud rows and cloud-yield.json
            off_wt = Path(tmp) / "off_wt"
            throwaway_git_init(off_wt, "-q", "-b", "main")
            subprocess.run(["git", "-C", str(off_wt), "remote", "add", "origin", str(Path(tmp) / "missing.git")], check=True)
            prev_yield = ct_yield.read_text()
            n_off, _, st_off = collect_with_status([proj], ct_out, cloud_repo=off_wt, cloud_yield_out=ct_yield)
            check("unreadable cloud-repo reports unread and keeps prior cloud rows and yield cache",
                  st_off == "unread" and n_off == n_post and ct_yield.read_text() == prev_yield)

            check("publish_cloud to an unreachable origin is a Refusal, not a traceback",
                  _pub_refuses(projects=[cloud_proj], repo=off_wt, session_id="cs-1"))

            # CLI publish-cloud and collect --cloud-repo
            r_pub_cli = subprocess.run([sys.executable, "-I", str(HERE / "token_ledger.py"), "publish-cloud",
                                        "--projects", str(cloud_proj), "--session-id", "cs-1", "--repo", str(cloud_wt)],
                                       capture_output=True, text=True)
            cli_out = Path(tmp) / "cli_cloud.tsv"
            r_col_cli = subprocess.run([sys.executable, "-I", str(HERE / "token_ledger.py"), "collect",
                                        "--cloud-repo", str(host_wt), "--out", str(cli_out)],
                                       capture_output=True, text=True)
            check("CLI publish-cloud and collect --cloud-repo work end to end",
                  r_pub_cli.returncode == 0 and "cloud-telemetry" in r_pub_cli.stdout
                  and r_col_cli.returncode == 0 and "cloud-telemetry=" in r_col_cli.stdout
                  and sum(1 for r in read_ledger(cli_out) if r["seat_class"] == "cloud") == 2)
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
                src = code.replace(old, new) + mark + table + sep + tail.replace(old, new)
                src = src.replace("_SIBLING_DIR = HERE", f"_SIBLING_DIR = Path({str(HERE)!r})", 1)
                src = src.replace('_TESTS_DIR = HERE.parents[2] / "tests"',
                                  f"_TESTS_DIR = Path({str(_TESTS_DIR)!r})", 1)
                mp.write_text(src)
                spec = importlib.util.spec_from_file_location(f"tl_mutant_{mid}", mp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                out_s = io.StringIO()
                saved, sys.stdout = sys.stdout, out_s
                try:
                    mod.self_test(mutants=False)
                except Exception as exc:
                    out_s.write(f"\nEXC {exc.__class__.__name__}: {exc}\n")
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
        '            tel = "partial:absent=" + ",".join(absent) if absent else "recorded"',
        '            tel = "recorded"',
        "antigravity usageMetadata counts non-cached input, output+thoughts, cached read once per id and marks absent cache_creation"),
    "absent_brain_refused": (
        '            absent_brains = [p for p in a.agy_brain if not p.is_dir()]',
        '            absent_brains = [p for p in a.agy_brain if not p.is_dir()]\n            if absent_brains:\n                raise Refusal("absent")',
        "collect with absent --agy-brain leaves brain unread without failing Claude projects"),
    "cloud_class_check_dropped": (
        '        if r["seat_class"] != "cloud":',
        '        if False:',
        "validate_cloud_tsv accepts valid row and refuses full invalid domain corpus"),
    "cloud_sum_check_dropped": (
        '        if int(r["tokens"]) != sum(int(r[k]) for k in FIELDS):',
        '        if False:',
        "validate_cloud_tsv accepts valid row and refuses full invalid domain corpus"),
    "cloud_host_path_check_dropped": (
        '            if not VALUE.fullmatch(r[k]) or _ANY_HOME_RE.search(r[k]):',
        '            if not VALUE.fullmatch(r[k]):',
        "validate_cloud_tsv accepts valid row and refuses full invalid domain corpus"),
    "cloud_raw_session_row": (
        '    rows = _session_rows(key, main, subs, seat_class="cloud")',
        '    rows = _session_rows(sid, main, subs, seat_class="cloud")',
        "publish_cloud pushes cs-1 usage rows and yield.json to refs/heads/cloud-telemetry"),
    "cloud_raw_key_returned": (
        '    return "h-" + hashlib.sha256(sid.encode("utf-8")).hexdigest()[:16]',
        '    return sid',
        "session_key hashes every id shape, never returning the id"),
    "cloud_session_shape_dropped": (
        '        if not SESSION_KEY_RE.fullmatch(r["session"]):',
        '        if False:',
        "validate_cloud_tsv accepts valid row and refuses full invalid domain corpus"),
    "cloud_mail_label_allowed": (
        '            if _MAIL_RE.search(r[k]):',
        '            if False:',
        "validate_cloud_tsv accepts valid row and refuses full invalid domain corpus"),
    "cloud_raw_id_scan_dropped": (
        '    if any(sid in text for text in (ref, message, *updates, *updates.values())):',
        '    if False:',
        "publish_cloud refuses a label or ref name carrying the raw session id and pushes nothing"),
    "cloud_session_filter_dropped": (
        '    found = [(sid, main, subs) for p in sources for sid, main, subs in sessions(p) if sid == session_id]',
        '    found = [(sid, main, subs) for p in sources for sid, main, subs in sessions(p)]',
        "publish_cloud refuses empty or unknown session_id and pushes nothing"),
    "cloud_tampered_not_skipped": (
        '                        print(f"token_ledger: skipped invalid cloud tokens.tsv for {key}: {e}", file=sys.stderr)',
        '                        raise',
        "tampered cloud-telemetry entries are skipped without corrupting valid rows"),
    "cloud_yield_overwritten_on_unread": (
        '        if cloud_status == "ok":',
        '        if True:',
        "unreadable cloud-repo reports unread and keeps prior cloud rows and yield cache"),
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
    c.add_argument("--cloud-repo", type=Path)
    c.add_argument("--cloud-ref", default=CLOUD_TELEMETRY_REF)
    c.add_argument("--cloud-yield-out", type=Path)
    c.add_argument("--out", required=True, type=Path)
    c.add_argument("--seat-class", choices=("cloud",))
    p = sub.add_parser("publish-cloud")
    p.add_argument("--projects", action="append", default=[], type=Path)
    p.add_argument("--agy-brain", action="append", default=[], type=Path)
    p.add_argument("--session-id", default="")
    p.add_argument("--repo", type=Path, default=HERE.parents[2])
    p.add_argument("--ref", default=CLOUD_TELEMETRY_REF)
    p.add_argument("--since", default="")
    p.add_argument("--until", default="")
    s = sub.add_parser("summary")
    s.add_argument("--ledger", required=True, type=Path)
    s.add_argument("--since", default="")
    s.add_argument("--until", default="")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "header":
            print(header(**{k: getattr(a, k) for k in KEYS}))
        elif a.cmd == "collect":
            if not a.projects and not a.agy_brain and not a.cloud_repo:
                ap.error("one of --projects, --agy-brain, or --cloud-repo is required")
            missing = [str(p) for p in a.projects if not p.is_dir()]
            if missing:
                raise Refusal(f"no project directory: {', '.join(missing)}")
            absent_brains = [p for p in a.agy_brain if not p.is_dir()]
            n, read, cloud_status = collect_with_status(
                a.projects, a.out, a.seat_class, a.agy_brain,
                cloud_repo=a.cloud_repo, cloud_ref=a.cloud_ref,
                cloud_yield_out=a.cloud_yield_out)
            suffix = ", agy-brain=unread" if absent_brains else ""
            if cloud_status:
                suffix += f", cloud-telemetry={cloud_status}"
            print(f"token_ledger: {n} rows from {read} transcripts into {a.out}{suffix}")
        elif a.cmd == "publish-cloud":
            missing = [str(d) for d in a.projects if not d.is_dir()]
            if missing:
                raise Refusal(f"no project directory: {', '.join(missing)}")
            commit, key, nrows = publish_cloud(
                a.projects, a.repo, session_id=a.session_id, agy_brains=a.agy_brain,
                ref=a.ref, since=a.since, until=a.until)
            print(f"token_ledger: published {nrows} cloud row(s) and yield counts for {key} to refs/heads/{a.ref} {commit}")
        else:
            print("\n".join(summary(read_ledger(a.ledger), a.since, a.until)))
    except Refusal as e:
        print(f"token_ledger: refused: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
