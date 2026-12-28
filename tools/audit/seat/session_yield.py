#!/usr/bin/env python3
"""session_yield.py -- what the seats' transcripts say about rules, instruments and workflows.

    python3 -I tools/audit/seat/session_yield.py --projects DIR [--projects DIR ...]
                                                  [--cloud-projects DIR ...] [--agy-brain DIR ...]
                                                  [--cloud-telemetry PATH ...] [--cloud-repo DIR [--cloud-ref REF]]
                                                  [--since ISO] [--until ISO] [--repo DIR]
    python3 -I tools/audit/seat/session_yield.py --self-test [--no-mutants]

WHY (R11-NO-READ-BUILDERS-C: part C of the approved R11-PRE-NO-READ-BUILDERS
design, note 9edf64948f section C; decision 0018 section 3): three objects
were NO-READ because nothing counted them. Card E11-N-RULE-YIELD: a rule's
loads. Card E11-N-INSTRUMENT-YIELD: an instrument's refusals with what
followed. Card E11-N-GATE-CAUSE: a run line per `.claude/workflows/` script.
All three are in the transcripts the token ledger already walks, so this reads
them through `token_ledger.sessions()` (Claude sessions/subagents and
Antigravity `.system_generated/logs/transcript[_full].jsonl`) and writes nothing.

THE SHAPES, measured in a seat transcript (the measurement is the self-test's
fixture lines):
  a rule load      an `attachment` line of type `nested_memory` or a successful
                   `Read`/`view_file` call whose path is `.claude/rules/<rule>.md`
                   (a `Bash`/`run_command` `sed` of it writes none);
  a shell exit     the `tool_result`/`functionResponse` of a `Bash` or
                   `run_command` call (`Exit code N` or `The command exited with
                   code N.`), or a `CORTEX_STEP_TYPE_RUN_COMMAND` step's `exitCode`;
  a hook denial    a tool error whose text begins `PreToolUse:` or `BeforeTool:` /
                   `agy_hook_bridge:` naming `hook error`/`refused`, then `<name>:`.

LOADS. `load <rule> <n>` for every tracked `.claude/rules/*.md`, 0 included,
so a rule nothing loaded prints 0 rather than vanishing.

REFUSALS, by exit status, never by wording (note [P1]: the wording is not
uniform enough to be the predicate). An instrument is a tracked file under
`tools/` or `.claude/hooks/` named as a word of a shell call's simple command.
A call is attributed only when its LAST simple command names the instrument;
any other call naming one prints `masked` (`| tail`, `; echo`, `|| true`),
never a refusal or a zero. A refusal is an attributed non-zero exit, or a hook
denial, less these structural rows, each counted and never dropped:
  not-run   126, 127;
  killed    124, above 128;
  deferred  75 (EX_TEMPFAIL), and each wait code its instrument declares
            (WAIT_CODES, note [c-deferred]);
  crash     the output holds `Traceback (most recent call last):`;
  usage     exit 2 whose first output line begins `usage:` (argparse's form),
            so exit 2 is a refusal unless it is that form.
A call whose exit cannot be read (a background run, an error with no exit
line) is the scope row `unread`. A marker line is one whose first token,
after an optional prefix up to its first colon, is `REFUSE[DS]?`. Exit 0 with one
is no refusal, since the instrument let the run pass. It is the scope row
`marked at exit 0`, so a report-only instrument shows rather than reads 0. No instrument is
classified by its text, and none is edited by this reader.

OUTCOME, from the next attributed run of the same instrument in the same
transcript file (a subagent's refusal is read within its own file):
  override  that run, or a `git push` after the refusal and before it, carries
            an OVERRIDES token;
  fix       that run exits 0 and an edit (`Edit`, `Write`, `replace_file_content`,
            `write_to_file`, etc.) or `git commit` came between;
  nothing   otherwise, the instrument never run again included.

WORKFLOWS. `workflow <script> <UTC> <status>` per Workflow tool call: the
script is the call's `name`, its `scriptPath`'s file name, or its inline
script's `meta` name. The status is the `<status>` of a `<task-notification>`
whose `<tool-use-id>` is the call's (measured: it lands as a `queued_command`
attachment), `error` for a refused call, or `unnotified`.

THE CLASSES. `--projects` dirs are the host's (local), `--cloud-projects` a
cloud seat's own, `--agy-brain` an Antigravity conversation brain root;
`--cloud-telemetry` / `--cloud-repo` load count-only `yield.json` records
published by `token_ledger.py publish-cloud` (R12-EVAL-CLOUD-TRANSCRIPTS: no
refusal line text, commands, or workflow names). A class given no dir (or an
absent `--agy-brain` / `cloud-telemetry` ref) prints NO-READ beside its counts,
never 0.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import io
import json
import re
import shlex
import subprocess
import sys
import tempfile
from itertools import dropwhile
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("token_ledger", HERE / "token_ledger.py")
token_ledger = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(token_ledger)

CLASSES = ("local", "cloud")
INSTRUMENT_DIRS = ("tools/", ".claude/hooks/")
RULES_DIR = ".claude/rules/"
# Each instrument's own declared wait code, enumerated by
# `git grep -n -E "WAIT|return 75|exit 75" -- tools .claude/hooks` at a59a1b0d9a and
# read against each instrument's page. These are merge_pr.sh's WAIT-EXHAUSTED (exit 3), merge_train
# classify's WAIT (rc 3), record_row --automerge-check's "required check not yet" (exit 3),
# toolchain promote's PROMOTE-HELD (exit 3). 75 is every instrument's (DEFERRED_ALL).
DEFERRED_ALL = frozenset({75})
WAIT_CODES = {
    "tools/audit/seat/merge_pr.sh": frozenset({3}),
    "tools/audit/seat/merge_train.py": frozenset({3}),
    "tools/audit/seat/record_row.py": frozenset({3}),
    "tools/audit/seat/toolchain.py": frozenset({3}),
}
# Seeded by `git grep -n -E "ALLOW_|--force|--no-verify" -- .claude/hooks tools/pr` (it prints
# only worktree-cleanup `--force`s at a59a1b0d9a), so the list is the seed's three forms:
# an `ALLOW_` word (HPO_ALLOW_STALE_TOOLS, FRUGAL_ALLOW_INLINE), `--force*`, `--no-verify`.
OVERRIDES = re.compile(r"(?:^|[^\w-])(?:\w*ALLOW_\w+|--force[\w-]*|--no-verify)(?![\w-])")
ASSIGN = re.compile(r"\A[A-Za-z_]\w*=")
WRAPPERS = {"env", "timeout", "nice", "exec", "time", "command", "nohup", "stdbuf"}
INTERPRETERS = r"(?:python[\d.]*|bash|sh|zsh|node)"
EXIT = re.compile(r"\AExit code (-?\d+)\s*\n?")
AGY_EXIT = re.compile(r"\A(?:Created At:[^\n]*\n(?:Completed At:[^\n]*\n)*\s*)?The command exited with code (-?\d+)\.\s*(?:\nOutput:\n?)?")
HOOK = re.compile(r"\APreToolUse:(\S+) hook error: (?:\[[^\]]*\]: )?([\w.-]+):")
AGY_HOOK = re.compile(r"\A(?:PreToolUse|BeforeTool|agy_hook_bridge)[: ]+(?:\S+ )?hook (?:error|refused|denied): (?:\[[^\]]*\]: )?([\w.-]+):", re.I)
MARKER = re.compile(r"^\s*(?:[^:\n]*:\s*)?REFUSE[DS]?\b", re.M)
REFUS = re.compile(r"(?i)refus")
TRACEBACK = "Traceback (most recent call last):"
SEPARATORS = {";", "&&", "||", "|", "&", "\n", "|&", ";;"}
BASH_TOOLS = {"Bash", "run_command", "run_shell_command", "execute_command"}
EDITS = {"Edit", "Write", "MultiEdit", "NotebookEdit",
         "edit_file", "write_file", "write_to_file", "replace_file_content", "multi_replace_file_content"}
READ_TOOLS = {"Read", "view_file", "read_file"}
STRUCTURAL = ("usage", "crash", "not-run", "killed", "deferred", "unread", "masked", "marked at exit 0")
OUTCOMES = ("fix", "override", "nothing")
YIELD_KEYS = frozenset({"schema", "seat_class", "session_key", "t", "sessions", "subagents",
                        "loads", "refusals", "refusal_instruments", "scope", "workflows"})
RULE_KEY_RE = re.compile(r"^\.claude/rules/[A-Za-z0-9._-]+\.md$")
INST_KEY_RE = re.compile(r"^(?:(?:tools/|\.claude/hooks/)[A-Za-z0-9._/-]+|hook:[A-Za-z0-9._-]+)$")
RC_KEY_RE = re.compile(r"^(?:hook|-?\d+)$")
NOTIFIED = re.compile(r"<task-notification>(?:(?!</task-notification>).)*?<tool-use-id>([\w-]+)</tool-use-id>"
                      r"(?:(?!</task-notification>).)*?<status>([\w-]+)</status>", re.S)


class Refusal(Exception):
    pass


def tracked(repo: Path) -> set[str]:
    p = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--", "tools", ".claude/hooks", ".claude/rules"],
                       capture_output=True, text=True, check=False)
    if p.returncode != 0:
        raise Refusal(f"{repo} is no git checkout: {p.stderr.strip()[:200]}")
    return set(filter(None, p.stdout.split("\0")))


def simple_commands(cmd: str) -> list[list[str]]:
    """The words of each simple command of a Bash call, in order; `2>&1`'s `&` is no separator."""
    try:
        lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|\n")
        lex.whitespace, lex.whitespace_split = " \t\r", True
        toks = list(lex)
    except ValueError:  # an unbalanced quote or a heredoc body: split on the separators alone
        toks = [t for t in re.split(r"(;|&&|\|\||\||\n)|\s+", cmd) if t]
    out, cur, prev = [], [], ""
    for t in toks:
        if t in SEPARATORS and not (t == "&" and prev.endswith((">", "<"))):
            if cur:
                out.append(cur)
            cur = []
        elif not t.startswith("&") or not prev.endswith((">", "<")):
            cur.append(t)
        prev = t
    if cur:
        out.append(cur)
    return out


def instrument_of(words: list[str], files: set[str]) -> str | None:
    """The tracked file a simple command EXECUTES: its command word, or an interpreter's script
    argument, past leading assignments and wrappers; a path read as an argument (`sed`, `cat`,
    `grep`) is no run of it."""
    w = list(dropwhile(ASSIGN.match, words))
    while w and Path(w[0]).name in WRAPPERS:
        w = w[1:]
        while w and (w[0].startswith("-") or w[0].replace(".", "").isdigit()):
            w = w[1:]
    if w and re.fullmatch(INTERPRETERS, Path(w[0]).name):
        args = list(dropwhile(lambda x: x.startswith("-") and x not in ("-", "-c", "-m"), w[1:]))
        w = [] if not args or args[0] in ("-", "-c", "-m") else args[:1]
    if not w:
        return None
    x = "/" + w[0].removeprefix("./")
    for d in INSTRUMENT_DIRS:
        i = x.rfind("/" + d)
        if i >= 0 and x[i + 1:] in files:
            return x[i + 1:]


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        for k in ("output", "combinedOutput", "stdout", "text", "content", "stderr", "error"):
            v = content.get(k)
            if isinstance(v, str) and v:
                return v
    if isinstance(content, list):
        return "\n".join(_text(b) if isinstance(b, dict) else str(b) for b in content)
    return ""


def _stamp_of(o: dict) -> str:
    nodes = [o, o["step"]] if isinstance(o.get("step"), dict) else [o]
    for n in nodes:
        for src in (n, n.get("metadata")):
            if isinstance(src, dict):
                for k in ("timestamp", "createdAt", "created_at"):
                    v = src.get(k)
                    if isinstance(v, str) and v:
                        return v
    return ""


def _parse_exit(text: str, err: bool, explicit_rc=None) -> tuple[int | None, str]:
    if "Tool is running as a background task" in text:
        return None, text
    em = EXIT.match(text) or AGY_EXIT.match(text)
    if isinstance(explicit_rc, int) and not isinstance(explicit_rc, bool):
        return explicit_rc, text[em.end():] if em else text
    if em:
        return int(em.group(1)), text[em.end():]
    if err:
        return None, text
    return 0, text


def classify(rc: int, out: str, instrument: str) -> str:
    """The structural row of a non-zero attributed exit, or `refusal`."""
    if rc in (126, 127):
        return "not-run"
    if rc == 124 or rc > 128 or rc < 0:
        return "killed"
    if rc in DEFERRED_ALL or rc in WAIT_CODES.get(instrument, ()):
        return "deferred"
    if TRACEBACK in out:
        return "crash"
    if rc == 2 and out.lstrip().startswith("usage:"):
        return "usage"
    return "refusal"


def read_file(path: Path, files: set[str], since: str = "", until: str = "") -> dict:
    """One transcript file's loads, calls (in order), and workflow runs."""
    loads: collections.Counter = collections.Counter()
    uses: dict = {}
    named_uses: dict[str, collections.deque] = collections.defaultdict(collections.deque)
    events: list[dict] = []  # each: kind run|edit|push, with its fields, in file order
    workflows: list[dict] = []
    notified: dict = {}
    t_last = ""

    def record_rule(p: str, t: str) -> None:
        i = p.rfind(RULES_DIR)
        if i >= 0 and p[i:] in files and (since <= t or not t) and (not until or t < until):
            loads[p[i:]] += 1

    def record_hook(t: str, text: str) -> bool:
        hook = HOOK.match(text) or AGY_HOOK.match(text)
        if not hook:
            return False
        grp = hook.group(hook.re.groups)
        h = f".claude/hooks/{grp}.sh"
        events.append({"kind": "run", "instrument": h if h in files else f"hook:{grp}",
                       "row": "refusal", "rc": "hook", "t": t, "cmd": "", "out": text})
        return True

    def record_cmd(cmd: str, t: str, text: str, err: bool, explicit_rc=None, bg: bool = False) -> None:
        if err and record_hook(t, text):
            return
        cmds = simple_commands(cmd)
        bare = [list(dropwhile(ASSIGN.match, w)) for w in cmds]
        if any(w[:1] == ["git"] and "commit" in w[1:3] for w in bare):
            events.append({"kind": "edit"})
        if any(w[:1] == ["git"] and "push" in w[1:4] for w in bare):
            events.append({"kind": "push", "cmd": cmd})
        named = [instrument_of(w, files) for w in cmds]
        if not any(named):
            return
        last = named[-1]
        ev = {"kind": "run", "instrument": last or next(n for n in named if n), "t": t, "cmd": cmd}
        if not last:
            ev["row"] = "masked"
        elif bg:
            ev["row"] = "unread"
        else:
            rc, out = _parse_exit(text, err, explicit_rc)
            if rc is None:
                ev["row"] = "unread"
            else:
                ev |= {"rc": rc, "out": out}
                ev["row"] = (classify(rc, out, last) if rc else
                             ("marked at exit 0" if MARKER.search(out) else "pass"))
        events.append(ev)

    def handle_result(uid: str, name: str, inp: dict, t: str, text: str, err: bool, explicit_rc=None) -> None:
        if not (since <= t and (not until or t < until)):
            return
        if name == "Workflow":
            script = (inp.get("name") or Path(str(inp.get("scriptPath") or "")).name
                      or (re.search(r"""\bname:\s*['"]([^'"]+)""", str(inp.get("script") or "")) or [None, "-"])[1])
            workflows.append({"script": script or "-", "t": t, "id": uid, "status": "error" if err else "unnotified"})
        elif name in BASH_TOOLS:
            cmd = str(inp.get("command") or inp.get("CommandLine") or inp.get("commandLine") or inp.get("cmd") or "")
            bg = bool(inp.get("run_in_background") or inp.get("IsDaemon"))
            record_cmd(cmd, t, text, err, explicit_rc, bg)
        elif err and record_hook(t, text):
            pass
        elif name in READ_TOOLS and not err:
            record_rule(str(inp.get("AbsolutePath") or inp.get("file_path") or inp.get("path") or inp.get("TargetFile") or ""), t)
        elif name in EDITS:
            events.append({"kind": "edit"})

    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(o, dict):
                continue
            notified.update(NOTIFIED.findall(ln))
            stamp = _stamp_of(o)
            if stamp and (since <= stamp and (not until or stamp < until)) and stamp > t_last:
                t_last = stamp
            a = o.get("attachment")
            if o.get("type") == "attachment" and isinstance(a, dict) and a.get("type") == "nested_memory":
                record_rule(str(a.get("displayPath") or a.get("path") or ""), stamp)
                continue
            step = o.get("step") if isinstance(o.get("step"), dict) else o
            if isinstance(step.get("runCommand"), dict) and (since <= stamp and (not until or stamp < until)):
                rcmd = step["runCommand"]
                rc_val = rcmd.get("exitCode")
                record_cmd(str(rcmd.get("commandLine") or rcmd.get("CommandLine") or rcmd.get("command") or ""),
                           stamp, _text(rcmd), bool(rc_val), rc_val,
                           bool(rcmd.get("background") or rcmd.get("isDaemon")))
                continue
            if step.get("type") in ("CORTEX_STEP_TYPE_WRITE_TO_FILE", "CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT",
                                    "CORTEX_STEP_TYPE_MULTI_REPLACE_FILE_CONTENT", "CORTEX_STEP_TYPE_EDIT_FILE"):
                if since <= stamp and (not until or stamp < until):
                    events.append({"kind": "edit"})
                continue
            blocks = []
            m = o.get("message")
            if isinstance(m, dict) and isinstance(m.get("content"), list):
                blocks.extend(m["content"])
            for plist in (o.get("parts"), (o.get("candidate") or {}).get("content", {}).get("parts") if isinstance(o.get("candidate"), dict) else None):
                if isinstance(plist, list):
                    blocks.extend(plist)
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use":
                    uses[b.get("id")] = (b, stamp)
                elif isinstance(b.get("functionCall"), dict):
                    fc = b["functionCall"]
                    fc_id, fc_name = fc.get("id"), fc.get("name")
                    entry = ({"id": fc_id or fc_name, "name": fc_name, "input": fc.get("args") or {}}, stamp)
                    if fc_id:
                        uses[fc_id] = entry
                    else:
                        named_uses[fc_name].append(entry)
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in uses:
                    use, t = uses.pop(b["tool_use_id"])
                    handle_result(b["tool_use_id"], str(use.get("name") or ""), use.get("input") or {},
                                  t, _text(b.get("content")), bool(b.get("is_error")))
                elif isinstance(b.get("functionResponse"), dict):
                    fr = b["functionResponse"]
                    fr_id, fr_name = fr.get("id"), fr.get("name")
                    popped = uses.pop(fr_id, None) if fr_id else (named_uses[fr_name].popleft() if named_uses.get(fr_name) else None)
                    if popped is not None:
                        use, t = popped
                        resp = fr.get("response")
                        explicit_rc = resp.get("exitCode") if isinstance(resp, dict) else None
                        err = bool(fr.get("is_error") or (isinstance(resp, dict) and resp.get("is_error")))
                        handle_result(str(fr_id or fr_name or ""), str(use.get("name") or ""), use.get("input") or {},
                                      t, _text(resp), err, explicit_rc)
    for w in workflows:
        if w["status"] != "error":
            w["status"] = notified.get(w["id"], w["status"])
    return {"loads": loads, "events": events, "workflows": workflows, "t_last": t_last}


def outcomes(events: list[dict]) -> list[dict]:
    """Each refusal row with its outcome, read from the next attributed run of its instrument."""
    rows = []
    for i, ev in enumerate(events):
        if ev["kind"] != "run" or ev["row"] != "refusal":
            continue
        edited, pushes, nxt = False, [], None
        for later in events[i + 1:]:
            if later["kind"] == "edit":
                edited = True
            elif later["kind"] == "push":
                pushes.append(later["cmd"])
            elif later["instrument"] == ev["instrument"] and later["row"] != "masked":
                nxt = later
                break
        if (nxt and OVERRIDES.search(nxt["cmd"])) or any(OVERRIDES.search(c) for c in pushes):
            outcome = "override"
        elif nxt and nxt.get("rc") == 0 and edited:
            outcome = "fix"
        else:
            outcome = "nothing"
        first = next((x for x in ev["out"].splitlines() if REFUS.search(x)), "-")
        rows.append(ev | {"outcome": outcome, "line": first.strip()[:160]})
    return rows


def _nonneg_int(val) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def validate_cloud_yield(doc: object, files: set[str] | None = None) -> dict:
    """Validate a count-only cloud yield.json record strictly; refuse free text or bad sums."""
    if not isinstance(doc, dict) or frozenset(doc.keys()) != YIELD_KEYS:
        raise Refusal("cloud yield.json keys mismatch")
    if isinstance(doc["schema"], bool) or doc["schema"] != 1:
        raise Refusal("cloud yield.json schema must be 1")
    if doc["seat_class"] != "cloud":
        raise Refusal("cloud yield.json seat_class must be 'cloud'")
    sk = doc["session_key"]
    if not isinstance(sk, str) or not token_ledger.SESSION_KEY_RE.fullmatch(sk):
        raise Refusal("cloud yield.json invalid session_key")
    t = doc["t"]
    if not isinstance(t, str) or (t and not token_ledger.ISO_RE.fullmatch(t)):
        raise Refusal("cloud yield.json invalid timestamp")
    for k in ("sessions", "subagents", "workflows"):
        if not _nonneg_int(doc[k]):
            raise Refusal(f"cloud yield.json {k} must be a non-negative integer")
    loads = doc["loads"]
    if not isinstance(loads, dict):
        raise Refusal("cloud yield.json loads must be an object")
    for r, n in loads.items():
        if not isinstance(r, str) or not RULE_KEY_RE.fullmatch(r) or not _nonneg_int(n):
            raise Refusal(f"cloud yield.json invalid load entry {r!r}")
        if files is not None and r not in files:
            raise Refusal(f"cloud yield.json untracked rule {r!r}")
    scope = doc["scope"]
    if not isinstance(scope, dict) or set(scope.keys()) != set(STRUCTURAL):
        raise Refusal("cloud yield.json scope keys mismatch")
    if not all(_nonneg_int(scope[k]) for k in STRUCTURAL):
        raise Refusal("cloud yield.json scope counts must be non-negative integers")
    refs = doc["refusals"]
    if not isinstance(refs, dict) or set(refs.keys()) != {"total", *OUTCOMES}:
        raise Refusal("cloud yield.json refusals keys mismatch")
    if not all(_nonneg_int(refs[k]) for k in ("total", *OUTCOMES)):
        raise Refusal("cloud yield.json refusals counts must be non-negative integers")
    if refs["total"] != sum(refs[k] for k in OUTCOMES):
        raise Refusal("cloud yield.json refusals total mismatch")
    insts = doc["refusal_instruments"]
    if not isinstance(insts, dict):
        raise Refusal("cloud yield.json refusal_instruments must be an object")
    summed = collections.Counter()
    for inst, by_rc in insts.items():
        if not isinstance(inst, str) or not INST_KEY_RE.fullmatch(inst) or ".." in inst.split("/"):
            raise Refusal(f"cloud yield.json invalid instrument {inst!r}")
        if files is not None and not inst.startswith("hook:") and inst not in files:
            raise Refusal(f"cloud yield.json untracked instrument {inst!r}")
        if not isinstance(by_rc, dict):
            raise Refusal("cloud yield.json instrument entry must be an object")
        for rc_k, by_out in by_rc.items():
            if not isinstance(rc_k, str) or not RC_KEY_RE.fullmatch(rc_k) or not isinstance(by_out, dict):
                raise Refusal(f"cloud yield.json invalid rc key {rc_k!r}")
            for oc_k, cnt in by_out.items():
                if oc_k not in OUTCOMES or not _nonneg_int(cnt):
                    raise Refusal(f"cloud yield.json invalid outcome entry {oc_k!r}")
                summed[oc_k] += cnt
    if any(summed[k] != refs[k] for k in OUTCOMES):
        raise Refusal("cloud yield.json refusal_instruments counts do not match refusals totals")
    return doc


def cloud_counts(projects: list[Path], repo: Path, session_id: str = "",
                 since: str = "", until: str = "", sessions_fn=None) -> dict:
    """Extract count-only yield JSON for one cloud session (and its subagents), omitting all text."""
    files = tracked(repo)
    rules = sorted(f for f in files if f.startswith(RULES_DIR) and f.endswith(".md"))
    loads: collections.Counter = collections.Counter(dict.fromkeys(rules, 0))
    scope: collections.Counter = collections.Counter()
    oc: collections.Counter = collections.Counter()
    insts: dict[str, dict[str, dict[str, int]]] = {}
    workflows_n = 0
    subagents_n = 0
    t_last = ""
    sess_iter = sessions_fn or token_ledger.sessions
    if session_id:
        key = token_ledger.session_key(session_id)
        found = [(sid, main, subs) for p in projects for sid, main, subs in sess_iter(p) if sid == session_id]
        if not found:
            raise Refusal(f"session {session_id!r} not found")
        if len({m.resolve() for _, m, _ in found}) > 1:
            raise Refusal(f"session {session_id!r} matched multiple transcripts")
    else:
        found = [(sid, main, subs) for p in projects for sid, main, subs in sess_iter(p)]
        key = token_ledger.session_key(found[0][0] if len(found) == 1 else "cloud-batch")
    for _, main, subs in found:
        subagents_n += len(subs)
        for path in [main, *subs]:
            got = read_file(path, files, since, until)
            loads.update(got["loads"])
            if got["t_last"] > t_last:
                t_last = got["t_last"]
            for ev in got["events"]:
                if ev["kind"] == "run" and ev["row"] in STRUCTURAL:
                    scope[ev["row"]] += 1
            for r in outcomes(got["events"]):
                if not INST_KEY_RE.fullmatch(r["instrument"]):
                    continue
                oc[r["outcome"]] += 1
                rc_k = str(r["rc"])
                bucket = insts.setdefault(r["instrument"], {}).setdefault(rc_k, {})
                bucket[r["outcome"]] = bucket.get(r["outcome"], 0) + 1
            workflows_n += len(got["workflows"])
    doc = {
        "schema": 1,
        "seat_class": "cloud",
        "session_key": key,
        "t": t_last,
        "sessions": len(found),
        "subagents": subagents_n,
        "loads": {r: int(loads[r]) for r in rules},
        "refusals": {"total": sum(oc[k] for k in OUTCOMES), **{k: int(oc[k]) for k in OUTCOMES}},
        "refusal_instruments": insts,
        "scope": {k: int(scope[k]) for k in STRUCTURAL},
        "workflows": workflows_n,
    }
    return validate_cloud_yield(doc, files=files)


def load_cloud_yield(paths: list[Path], repo: Path | None = None,
                     cloud_repo: Path | None = None,
                     cloud_ref: str = token_ledger.CLOUD_TELEMETRY_REF) -> tuple[list[dict] | None, bool]:
    """Load validated cloud yield records from JSON files/dirs and/or origin's cloud-telemetry ref."""
    files = tracked(repo) if repo is not None and (paths or cloud_repo) else None
    records: dict[str, dict] = {}
    was_read = False
    for p in paths:
        if p.is_dir():
            cands = sorted(p.rglob("yield.json"))
        elif p.is_file():
            cands = [p]
        else:
            raise Refusal(f"no cloud telemetry path: {p}")
        was_read = True
        for fp in cands:
            try:
                raw = json.loads(fp.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise Refusal(f"unreadable cloud telemetry {fp}: {e}")
            items = raw if isinstance(raw, list) else [raw]
            for item in items:
                v = validate_cloud_yield(item, files=files)
                records[v["session_key"]] = v
    if cloud_repo is not None:
        try:
            docs, status = token_ledger.fetch_cloud_telemetry(cloud_repo, ref=cloud_ref)
        except token_ledger.Refusal as e:
            raise Refusal(str(e))
        if status == "ok":
            was_read = True
            for key in sorted(docs):
                if "yield.json" not in docs[key]:
                    continue
                try:
                    v = validate_cloud_yield(json.loads(docs[key]["yield.json"]), files=files)
                    records[v["session_key"]] = v
                except (ValueError, Refusal) as e:
                    print(f"session_yield: skipped invalid cloud yield.json for {key}: {e}", file=sys.stderr)
    if not was_read:
        return None, False
    return list(records.values()), True


def report(projects: dict[str, list[Path]], repo: Path, since: str = "", until: str = "",
           *, cloud_yield: list[dict] | None = None) -> list[str]:
    files = tracked(repo)
    rules = sorted(f for f in files if f.startswith(RULES_DIR) and f.endswith(".md"))
    loads: collections.Counter = collections.Counter(dict.fromkeys(rules, 0))
    counts = {c: {"sessions": 0, "subagents": 0} for c in (*CLASSES, "agy")}
    scope: collections.Counter = collections.Counter()
    refusals, workflows = [], []
    cloud_oc: collections.Counter = collections.Counter()
    cloud_rc_counts: collections.Counter = collections.Counter()
    cloud_workflows = 0
    for cls in (*CLASSES, "agy"):
        for proj in projects.get(cls) or ():
            for sid, main, subs in token_ledger.sessions(proj):
                counts[cls]["sessions"] += 1
                counts[cls]["subagents"] += len(subs)
                for path in [main, *subs]:
                    got = read_file(path, files, since, until)
                    loads.update(got["loads"])
                    where = sid if path == main else f"{sid}/{path.stem}"
                    for ev in got["events"]:
                        if ev["kind"] == "run" and ev["row"] in STRUCTURAL:
                            scope[ev["row"]] += 1
                    refusals += [r | {"cls": cls, "file": where} for r in outcomes(got["events"])]
                    workflows += [w | {"cls": cls} for w in got["workflows"]]
    if cloud_yield is not None:
        for rec in cloud_yield:
            if (since or until) and not (rec["t"] and since <= rec["t"] and (not until or rec["t"] < until)):
                continue
            counts["cloud"]["sessions"] += rec["sessions"]
            counts["cloud"]["subagents"] += rec["subagents"]
            loads.update(rec["loads"])
            scope.update(rec["scope"])
            cloud_oc.update({k: rec["refusals"][k] for k in OUTCOMES})
            cloud_workflows += rec["workflows"]
            for inst, by_rc in rec["refusal_instruments"].items():
                for rc_k, by_out in by_rc.items():
                    for oc_k, cnt in by_out.items():
                        cloud_rc_counts[(inst, rc_k, oc_k)] += cnt
    read = {c: (any(Path(p).is_dir() for p in (projects.get("agy") or ())) if c == "agy"
                else bool(projects.get(c)) or (c == "cloud" and cloud_yield is not None))
            for c in (*CLASSES, "agy")}

    def per(k: str) -> str:
        return ", ".join(f"{c} {counts[c][k] if read[c] else 'NO-READ'}" for c in CLASSES)
    agy_s = counts["agy"]["sessions"] if read["agy"] else "NO-READ"
    agy_sub = counts["agy"]["subagents"] if read["agy"] else "NO-READ"
    lines = [
        f"sessions read {per('sessions')}",
        f"subagent files read {per('subagents')}",
        f"agy-brain sessions read {agy_s}, subagents {agy_sub}",
    ]
    lines += [f"load {r} {n}" for r, n in sorted(loads.items())]
    oc = collections.Counter(r["outcome"] for r in refusals)
    oc.update(cloud_oc)
    total_refusals = len(refusals) + sum(cloud_oc.values())
    lines.append(f"refusals {total_refusals} (fix {oc['fix']}, override {oc['override']}, nothing {oc['nothing']})")
    lines += [f"refusal {r['instrument']} rc={r['rc']} outcome={r['outcome']} {r['cls']} {r['file']} {r['t']} {r['line']}"
              for r in refusals]
    lines += [f"refusal-count {inst} rc={rc_k} outcome={oc_k} cloud {n}"
              for (inst, rc_k, oc_k), n in sorted(cloud_rc_counts.items()) if n]
    lines += [f"scope {k} {scope[k]}" for k in STRUCTURAL]
    lines.append(f"workflows {len(workflows) + cloud_workflows}")
    lines += [f"workflow {w['script']} {w['t']} {w['status']} {w['cls']}" for w in workflows]
    return lines


# ---------------------------------------------------------------- self-test

def _use(uid: str, tool: str, t: str, **inp) -> str:
    return json.dumps({"type": "assistant", "timestamp": t, "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": uid, "name": tool, "input": inp}]}}) + "\n"


def _res(uid: str, t: str, text, err: bool = False) -> str:
    return json.dumps({"type": "user", "timestamp": t, "message": {"role": "user", "content": [
        {"type": "tool_result", "content": text, "is_error": err, "tool_use_id": uid}]}}) + "\n"


def _bash(uid: str, t: str, cmd: str, rc: int, out: str, **kw) -> str:
    text = f"Exit code {rc}\n{out}" if rc else out
    return _use(uid, "Bash", t, command=cmd, **kw) + _res(uid, t, text, err=bool(rc))


def _load(t: str, rule: str) -> str:
    return json.dumps({"type": "attachment", "timestamp": t, "attachment": {
        "type": "nested_memory", "path": str(Path("checkout") / RULES_DIR / rule),
        "displayPath": f".claude/rules/{rule}", "content": "..."}}) + "\n"


def self_test(mutants: bool = True) -> int:
    tests_dir = HERE.parents[2] / "tests" if len(HERE.parents) > 2 else Path("__none__")
    if tests_dir.is_dir() and str(tests_dir) not in sys.path:
        sys.path.insert(0, str(tests_dir))
    from throwaway_git import throwaway_git_init
    passed = failed = 0

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + bool(cond), failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    T = "2026-11-28T10:00:{:02d}Z".format
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        for f in ("tools/pr/prepr.sh", "tools/pr/app_push.sh", "tools/pr/push.sh", "tools/audit/seat/bus.sh",
                  "tools/audit/seat/merge_pr.sh", "tools/audit/seat/x.py", ".claude/hooks/pre-bash.sh",
                  ".claude/rules/gate-scoping.md", ".claude/rules/claim-files.md"):
            (repo / f).parent.mkdir(parents=True, exist_ok=True)
            (repo / f).write_text("x\n")
        env = throwaway_git_init(repo, "-q")
        subprocess.run(["git", "add", "-A"], cwd=repo, env=env, check=True)
        files = tracked(repo)

        check("simple commands: `2>&1` is no separator, `|`, `&&`, `;` and a newline are",
              [w[0] for w in simple_commands("cd /x && bash tools/pr/prepr.sh 2>&1 | tail -3\necho ok; ls")]
              == ["cd", "bash", "tail", "echo", "ls"])
        check("an instrument is a tracked file, by relative, ./ or absolute path; an untracked one is none",
              instrument_of(["python3", "-I", str(repo / "tools/audit/seat/x.py")], files) == "tools/audit/seat/x.py"
              and instrument_of(["./tools/pr/push.sh"], files) == "tools/pr/push.sh"
              and instrument_of(["python3", "tools/audit/seat/nope.py"], files) is None)
        check("a run is the command word or an interpreter's script, past assignments and wrappers; a file "
              "read as an argument is no run of it",
              instrument_of(["A=1", "timeout", "5", "bash", "-e", "tools/pr/push.sh"], files) == "tools/pr/push.sh"
              and instrument_of(["sed", "-n", "1,5p", "tools/pr/push.sh"], files) is None
              and instrument_of(["python3", "-", "tools/pr/push.sh"], files) is None
              and instrument_of(["nohup", "tools/pr/push.sh"], files) == "tools/pr/push.sh")
        check("a quoted instrument path is the path; an unbalanced quote falls back to the separators",
              [instrument_of(w, files) for w in simple_commands('bash "tools/pr/push.sh" && echo')]
              == ["tools/pr/push.sh", None]
              and [w[:2] for w in simple_commands("bash tools/pr/push.sh 'x; ls")] == [["bash", "tools/pr/push.sh"], ["ls"]])
        check("every instrument's declared wait code is deferred, and only there",
              all(classify(3, "", f) == "deferred" for f in ("tools/audit/seat/merge_pr.sh",
                  "tools/audit/seat/merge_train.py", "tools/audit/seat/record_row.py", "tools/audit/seat/toolchain.py")))

        proj = Path(tmp) / "proj"
        (proj / "s1" / "subagents").mkdir(parents=True)
        (proj / "s1.jsonl").write_text(
            _load(T(0), "gate-scoping.md") + _load(T(0), "gate-scoping.md")
            # prepr --body-check exit 2 with `REFUSE pr-body`, an edit, then exit 0: fix
            + _bash("b1", T(1), "bash tools/pr/prepr.sh --body-check b.md", 2, "  REFUSE pr-body: no ## Figures\n")
            + _use("e1", "Edit", T(2), file_path="b.md") + _res("e1", T(2), "ok")
            + _bash("b2", T(3), "bash tools/pr/prepr.sh --body-check b.md", 0, "  ok pr-body\n")
            # [P1] app_push's die (exit 1), then a git push carrying an override token: override
            + _bash("b3", T(4), "bash tools/pr/app_push.sh", 1, "app_push: REFUSE: no pr_args.sh beside this script\n")
            + _bash("b4", T(5), "HPO_ALLOW_STALE_TOOLS=1 git push origin x", 0, "")
            # push.sh exit 2 with its column line (not argparse's form): a refusal, never re-run: nothing
            + _bash("b5", T(6), "tools/pr/push.sh", 2, "  REFUSE   no body at b.md\n")
            # bus.sh exit 1 whose wording has `refused` mid-line
            + _bash("b6", T(7), "bash tools/audit/seat/bus.sh post x", 1, "BUS refused post x: already posted\n")
            # ... re-run with nothing changed between and passing: a retry, not a fix
            + _bash("b6b", T(7), "bash tools/audit/seat/bus.sh post x", 0, "BUS posted x\n")
            # structural rows
            + _bash("b7", T(8), "python3 -I tools/audit/seat/x.py --bad", 2, "usage: x.py [-h]\nx.py: error: bad\n")
            + _bash("b8", T(9), "python3 -I tools/audit/seat/x.py", 1, "Traceback (most recent call last):\n  ...\n")
            + _bash("b9", T(10), "tools/audit/seat/x.py", 127, "not found\n")
            + _bash("b10", T(11), "timeout 5 python3 tools/audit/seat/x.py", 124, "")
            + _bash("b11", T(12), "python3 tools/audit/seat/x.py", 75, "x: BUSY\n")
            + _bash("b12", T(13), "bash tools/audit/seat/merge_pr.sh 5", 3, "WAIT-EXHAUSTED: classify still reads WAIT\n")
            + _bash("b13", T(14), "bash tools/pr/push.sh | tail -3", 1, "REFUSE x\n")
            + _use("b14", "Bash", T(15), command="python3 tools/audit/seat/x.py")
            + _res("b14", T(15), [{"type": "text", "text": "x: REFUSED 2 rows (report only)\n"}])
            + _bash("b15", T(16), "python3 tools/audit/seat/x.py", 0, "x: NOT REFUSED\n")
            + _bash("b16", T(17), "python3 tools/audit/seat/x.py", 0, "", run_in_background=True)
            # a hook denial is a refusal of the hook
            + _use("h1", "Bash", T(18), command="pkill -f x")
            + _res("h1", T(18), "PreToolUse:Bash hook error: [command hook 2]: pre-bash: `pkill` kills ...\n", True)
            # a Workflow call, its run id and its notification
            + _use("w1", "Workflow", T(19), script="export const meta = { name: 'review-changes', phases: [] }")
            + _res("w1", T(19), "Workflow started; a task-notification arrives when done")
            + json.dumps({"type": "attachment", "timestamp": T(30), "attachment": {
                "type": "queued_command", "prompt": "<task-notification>\n<task-id>t1</task-id>\n"
                "<tool-use-id>w1</tool-use-id>\n<status>completed</status>\n</task-notification>"}}) + "\n"
            + _use("w2", "Workflow", T(31), name="saved-flow") + _res("w2", T(31), "started")
            + "not json\n")
        (proj / "s1" / "subagents" / "agent-a1.jsonl").write_text(
            _load(T(20), "claim-files.md")
            + _bash("c1", T(21), "python3 -I tools/audit/seat/x.py --check", 1, "x: REFUSE: stale\n")
            + _bash("c2", T(22), "git commit -qam fix", 0, "")
            + _bash("c3", T(23), "python3 -I tools/audit/seat/x.py --check", 0, "x: ok\n"))
        lines = report({"local": [proj]}, repo)
        row = {ln.split(" rc=")[0].removeprefix("refusal "): ln for ln in lines if ln.startswith("refusal ")}
        check("sessions and subagent files read per class; the class given no dir prints NO-READ, never 0",
              lines[:2] == ["sessions read local 1, cloud NO-READ", "subagent files read local 1, cloud NO-READ"])
        check("loads per rule from nested_memory lines, subagent files included, a rule never loaded at 0",
              "load .claude/rules/gate-scoping.md 2" in lines and "load .claude/rules/claim-files.md 1" in lines)
        check("refusals by exit status: prepr exit 2, app_push 1, push.sh 2, bus.sh 1, the hook, the subagent's x.py",
              "refusals 6 (fix 2, override 1, nothing 3)" in lines)
        check("prepr's REFUSE pr-body, an Edit, then exit 0 reads fix",
              "outcome=fix" in row.get("tools/pr/prepr.sh", "") and "REFUSE pr-body" in row["tools/pr/prepr.sh"])
        check("app_push's REFUSE then a git push carrying an ALLOW_ token reads override",
              "outcome=override" in row.get("tools/pr/app_push.sh", ""))
        check("push.sh exit 2 in its column form is a refusal (not argparse's usage), never re-run: nothing",
              "rc=2 outcome=nothing" in row.get("tools/pr/push.sh", ""))
        check("bus.sh's `BUS refused` (no leading REFUSE) is a refusal by its exit, its line carried; re-run "
              "passing with no edit between, it reads nothing, not fix",
              "BUS refused post x" in row.get("tools/audit/seat/bus.sh", "")
              and "outcome=nothing" in row["tools/audit/seat/bus.sh"])
        check("a hook denial is the hook's refusal", "rc=hook" in row.get(".claude/hooks/pre-bash.sh", ""))
        check("a subagent's refusal is its own row, its outcome read in its own file (a git commit between: fix)",
              "outcome=fix local s1/agent-a1" in row.get("tools/audit/seat/x.py", ""))
        check("structural rows: usage, crash, not-run, killed, deferred (75 and merge_pr's declared 3), masked, "
              "marked at exit 0, unread (a background run)",
              all(f"scope {k} {n}" in lines for k, n in (("usage", 1), ("crash", 1), ("not-run", 1), ("killed", 1),
                                                          ("deferred", 2), ("masked", 1), ("marked at exit 0", 1),
                                                          ("unread", 1))))
        check("a Workflow call prints its script, time and notified status",
              f"workflow review-changes {T(19)} completed local" in lines and "workflows 2" in lines
              and f"workflow saved-flow {T(31)} unnotified local" in lines)
        check("--since past every event reads 0 refusals and 0 loads (the window's null control)",
              "refusals 0 (fix 0, override 0, nothing 0)" in report({"local": [proj]}, repo, since=T(59))
              and "load .claude/rules/gate-scoping.md 0" in report({"local": [proj]}, repo, since=T(59)))
        check("--until is exclusive at the boundary (T(1) excludes T(1) events)",
              "refusals 0 (fix 0, override 0, nothing 0)" in report({"local": [proj]}, repo, until=T(1)))
        check("exit 3 is deferred only where the instrument declares it: from x.py it is a refusal",
              classify(3, "", "tools/audit/seat/x.py") == "refusal"
              and classify(3, "", "tools/audit/seat/merge_pr.sh") == "deferred")
        check("exit 2 is usage only in argparse's form, even after leading blank lines",
              classify(2, "\n  usage: x\n", "t") == "usage"
              and classify(2, "  REFUSE pr-body\n", "t") == "refusal")
        check("_text unwraps nested dicts/strings in lists and _stamp_of returns '' when absent",
              _text([{"output": "o1"}, "s2"]) == "o1\ns2" and _stamp_of({}) == "")

        # the null control: a session whose instruments refused nothing logs nothing
        quiet = Path(tmp) / "quiet"
        quiet.mkdir()
        (quiet / "q.jsonl").write_text(
            _bash("q1", T(1), "python3 -I tools/audit/seat/x.py --self-test", 0, "x self-test: 3 passed, 0 failed\n")
            + _bash("q2", T(2), "echo REFUSE: not an instrument", 1, "REFUSE: not an instrument\n")
            + _bash("q3", T(3), "grep -n REFUSE tools/pr/push.sh", 0, "634: push.sh: REFUSE   no body\n")
            + _bash("q4", T(4), "sed -n 1p tools/pr/push.sh | false", 1, ""))
        ql = report({"local": [quiet], "cloud": [quiet]}, repo)
        check("null control: an instrument that passed and an untracked command's non-zero exit log 0 refusals",
              "refusals 0 (fix 0, override 0, nothing 0)" in ql and "scope masked 0" in ql and "scope marked at exit 0 0" in ql
              and ql[0] == "sessions read local 1, cloud 1")
        check("no stray refusal row in the quiet report", not any(x.startswith("refusal ") for x in ql))
        try:
            tracked(Path(tmp) / "nowhere")
            check("a --repo that is no checkout refuses", False)
        except Refusal:
            check("a --repo that is no checkout refuses", True)

        brain = Path(tmp) / "agy_brain"
        logs = brain / "agy-1" / ".system_generated" / "logs"
        logs.mkdir(parents=True)
        (logs / "transcript_full.jsonl").write_text(
            json.dumps({"role": "model", "parts": []}) + "\n"
            + json.dumps({"role": "model", "createdAt": T(1), "parts": [
                {"functionCall": {"id": "vf1", "name": "view_file",
                                  "args": {"AbsolutePath": str(repo / ".claude/rules/gate-scoping.md")}}},
                {"functionCall": {"id": "sed1", "name": "run_command",
                                  "args": {"CommandLine": "sed -n 1p .claude/rules/claim-files.md"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(2), "parts": [
                {"functionResponse": {"id": "vf1", "name": "view_file", "response": {"ok": True}}},
                {"functionResponse": {"id": "sed1", "name": "run_command",
                                      "response": {"output": "The command exited with code 0.\nOutput:\nx"}}},
            ]}) + "\n"
            + json.dumps({"role": "model", "createdAt": T(3), "parts": [
                {"functionCall": {"id": "rc1", "name": "run_command",
                                  "args": {"CommandLine": "bash tools/pr/prepr.sh --body-check b.md"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(4), "parts": [
                {"functionResponse": {"id": "rc1", "name": "run_command", "is_error": True,
                                      "response": {"output": "Created At: x\n\nThe command exited with code 2.\nOutput:\nREFUSE: missing\n"}}},
            ]}) + "\n"
            + json.dumps({"role": "model", "createdAt": T(5), "parts": [
                {"functionCall": {"id": "ed1", "name": "replace_file_content",
                                  "args": {"TargetFile": "b.md"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(6), "parts": [
                {"functionResponse": {"id": "ed1", "name": "replace_file_content", "response": {"ok": True}}},
            ]}) + "\n"
            + json.dumps({"role": "model", "createdAt": T(7), "parts": [
                {"functionCall": {"id": "rc2", "name": "run_command",
                                  "args": {"CommandLine": "bash tools/pr/prepr.sh --body-check b.md"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(8), "parts": [
                {"functionResponse": {"id": "rc2", "name": "run_command",
                                      "response": {"output": "The command exited with code 0.\nOutput:\n  ok\n"}}},
            ]}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_RUN_COMMAND", "metadata": {"createdAt": T(9)},
                                   "runCommand": {"commandLine": "bash tools/pr/push.sh", "exitCode": 2,
                                                  "combinedOutput": "REFUSE no body\n"}}}) + "\n"
            + json.dumps({"role": "model", "createdAt": T(10), "parts": [
                {"functionCall": {"id": "hk1", "name": "run_command", "args": {"CommandLine": "bash tools/pr/app_push.sh"}}},
                {"functionCall": {"id": "bg1", "name": "run_command",
                                  "args": {"CommandLine": "python3 -I tools/audit/seat/x.py", "IsDaemon": True}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(11), "parts": [
                {"functionResponse": {"id": "hk1", "name": "run_command", "is_error": True,
                                      "response": {"output": "BeforeTool:run_command hook error: [hook]: pre-bash: `app_push` refused\n"}}},
                {"functionResponse": {"id": "bg1", "name": "run_command",
                                      "response": {"output": "Tool is running as a background task"}}},
            ]}) + "\n"
        )
        alines = report({"local": [proj], "agy": [brain]}, repo)
        arow = {ln.split(" rc=")[0].removeprefix("refusal "): ln for ln in alines if ln.startswith("refusal ") and " agy " in ln}
        check("antigravity report preserves lines[:2] and prints agy-brain session count",
              alines[:3] == ["sessions read local 1, cloud NO-READ",
                            "subagent files read local 1, cloud NO-READ",
                            "agy-brain sessions read 1, subagents 0"])
        check("antigravity absent --agy-brain prints NO-READ without zeroing (null control)",
              lines[2:3] == ["agy-brain sessions read NO-READ, subagents NO-READ"])
        check("antigravity view_file loads rule while run_command sed does not",
              "load .claude/rules/gate-scoping.md 3" in alines
              and "load .claude/rules/claim-files.md 1" in alines)
        check("antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread",
              f"outcome=fix agy agy-1 {T(3)}" in arow.get("tools/pr/prepr.sh", "")
              and f"rc=2 outcome=nothing agy agy-1 {T(9)}" in arow.get("tools/pr/push.sh", "")
              and f"rc=hook outcome=nothing agy agy-1 {T(10)}" in arow.get(".claude/hooks/pre-bash.sh", "")
              and "tools/pr/app_push.sh" not in arow
              and "scope unread 2" in alines)

        brain2 = Path(tmp) / "agy_brain2"
        logs2 = brain2 / "agy-2" / ".system_generated" / "logs"
        logs2.mkdir(parents=True)
        (logs2 / "transcript.jsonl").write_text(
            # Parallel id-less functionCall parts sharing a tool name must not overwrite each other
            json.dumps({"role": "model", "createdAt": T(1), "parts": [
                {"functionCall": {"name": "view_file", "args": {"AbsolutePath": str(repo / ".claude/rules/gate-scoping.md")}}},
                {"functionCall": {"name": "view_file", "args": {"AbsolutePath": str(repo / ".claude/rules/claim-files.md")}}},
                {"functionCall": {"name": "run_command", "args": {"CommandLine": "bash tools/pr/prepr.sh"}}},
                {"functionCall": {"name": "run_command", "args": {"CommandLine": "bash tools/pr/app_push.sh"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(2), "parts": [
                {"functionResponse": {"name": "view_file", "response": {"ok": True}}},
                {"functionResponse": {"name": "view_file", "response": {"ok": True}}},
                {"functionResponse": {"name": "run_command", "is_error": True,
                                      "response": {"output": "The command exited with code 2.\nOutput:\nREFUSE: body\n"}}},
                {"functionResponse": {"name": "run_command", "is_error": True,
                                      "response": {"output": "The command exited with code 1.\nOutput:\nREFUSE: args\n"}}},
            ]}) + "\n"
            # Cortex step refusal -> CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT -> Cortex pass = outcome=fix
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_RUN_COMMAND", "metadata": {"createdAt": T(3)},
                                   "runCommand": {"commandLine": "bash tools/pr/push.sh", "exitCode": 2,
                                                  "combinedOutput": "REFUSE: push\n"}}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT", "metadata": {"createdAt": T(4)}}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_RUN_COMMAND", "metadata": {"createdAt": T(5)},
                                   "runCommand": {"commandLine": "bash tools/pr/push.sh", "exitCode": 0,
                                                  "combinedOutput": "ok\n"}}}) + "\n"
            # Non-daemon background text, error without exit banner, and non-bash hook refusal on edit
            + json.dumps({"role": "model", "createdAt": T(6), "parts": [
                {"functionCall": {"id": "nd1", "name": "run_command", "args": {"CommandLine": "python3 -I tools/audit/seat/x.py"}}},
                {"functionCall": {"id": "er1", "name": "run_command", "args": {"CommandLine": "python3 -I tools/audit/seat/x.py"}}},
                {"functionCall": {"id": "eh1", "name": "replace_file_content", "args": {"TargetFile": "b.md"}}},
            ]}) + "\n"
            + json.dumps({"role": "user", "createdAt": T(7), "parts": [
                {"functionResponse": {"id": "nd1", "name": "run_command",
                                      "response": {"output": "Tool is running as a background task"}}},
                {"functionResponse": {"id": "er1", "name": "run_command", "is_error": True,
                                      "response": {"output": "command timed out"}}},
                {"functionResponse": {"id": "eh1", "name": "replace_file_content", "is_error": True,
                                      "response": {"output": "BeforeTool:replace_file_content hook error: [hook]: pre-edit: refused\n"}}},
            ]}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_RUN_COMMAND", "metadata": {"createdAt": T(8)},
                                   "runCommand": {"commandLine": "bash tools/audit/seat/bus.sh", "exitCode": 1,
                                                  "combinedOutput": "BUS refused\n"}}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT", "metadata": {"createdAt": T(8)}}}) + "\n"
            + json.dumps({"step": {"type": "CORTEX_STEP_TYPE_RUN_COMMAND", "metadata": {"createdAt": T(9)},
                                   "runCommand": {"commandLine": "bash tools/audit/seat/bus.sh", "exitCode": 0,
                                                  "combinedOutput": "ok\n"}}}) + "\n"
        )
        a2lines = report({"agy": [brain2]}, repo)
        a2row = {ln.split(" rc=")[0].removeprefix("refusal "): ln for ln in a2lines if ln.startswith("refusal ")}
        check("parallel id-less functionCall parts keep every rule load and refusal",
              "load .claude/rules/gate-scoping.md 1" in a2lines
              and "load .claude/rules/claim-files.md 1" in a2lines
              and "tools/pr/prepr.sh" in a2row and "tools/pr/app_push.sh" in a2row)
        check("CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT resolves Cortex refusal to outcome=fix",
              f"outcome=fix agy agy-2 {T(3)}" in a2row.get("tools/pr/push.sh", ""))
        check("non-daemon background task and exitless error read unread while non-bash hook denial records hook refusal",
              "scope unread 2" in a2lines and "hook:pre-edit" in a2row)
        check("antigravity --until excludes Cortex steps at or after cutoff and --since is inclusive across arms",
              "tools/pr/push.sh" not in "\n".join(report({"agy": [brain2]}, repo, until=T(3)))
              and "outcome=fix" not in "\n".join(report({"agy": [brain2]}, repo, until=T(4)))
              and "refusal tools/pr/prepr.sh " in "\n".join(report({"agy": [brain2]}, repo, since=T(1)))
              and "refusal tools/pr/push.sh " in "\n".join(report({"agy": [brain2]}, repo, since=T(3)))
              and "outcome=fix" in next((ln for ln in report({"agy": [brain2]}, repo, since=T(8))
                                          if ln.startswith("refusal tools/audit/seat/bus.sh ")), ""))

        r_abs = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"), "--projects", str(proj),
                                "--agy-brain", str(Path(tmp) / "absent_brain"), "--repo", str(repo)],
                               capture_output=True, text=True)
        check("CLI accepts absent --agy-brain leaving it NO-READ while keeping local reads",
              r_abs.returncode == 0 and "agy-brain sessions read NO-READ, subagents NO-READ" in r_abs.stdout)
        r_only = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"), "--agy-brain", str(brain),
                                 "--repo", str(repo)], capture_output=True, text=True)
        check("CLI accepts --agy-brain alone without --projects",
              r_only.returncode == 0 and "agy-brain sessions read 1, subagents 0" in r_only.stdout)
        r_miss = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"),
                                 "--projects", str(Path(tmp) / "missing_proj"), "--repo", str(repo)],
                                capture_output=True, text=True)
        check("CLI still refuses absent --projects rc 2", r_miss.returncode == 2 and "REFUSED" in r_miss.stderr)
        r_none = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"), "--repo", str(repo)],
                                capture_output=True, text=True)
        check("CLI refuses absent --projects and --agy-brain rc 2",
              r_none.returncode == 2 and "REFUSED" in r_none.stderr)

        # R12-EVAL-CLOUD-TRANSCRIPTS: count-only cloud_counts, validate_cloud_yield, load_cloud_yield, report merge
        cproj = Path(tmp) / "cproj"
        (cproj / "c1" / "subagents").mkdir(parents=True)
        leak_line = "REFUSE: private text " + "/" + "Users/alice/secret"
        (cproj / "c1.jsonl").write_text(
            _load(T(10), "gate-scoping.md")
            + _bash("cb1", T(11), "bash tools/pr/prepr.sh", 2, leak_line + "\n")
            + _use("ce1", "Edit", T(12), file_path="x.py") + _res("ce1", T(12), "ok")
            + _bash("cb2", T(13), "bash tools/pr/prepr.sh", 0, "ok\n")
            + _use("cw1", "Workflow", T(14), name="PRIVATE_WORKFLOW_NAME") + _res("cw1", T(14), "started")
            + _bash("cb3", T(15), "python3 -I tools/audit/seat/x.py", 127, "not found\n")
        )
        (cproj / "c1" / "subagents" / "agent-sa1.jsonl").write_text(
            _load(T(16), "claim-files.md")
            + _bash("cs1", T(17), "bash tools/audit/seat/bus.sh post y", 1, "BUS refused private\n")
        )
        (cproj / "c2.jsonl").write_text(
            _load(T(18), "gate-scoping.md")
            + _bash("cb4", T(19), "bash tools/pr/push.sh", 2, "REFUSE other\n")
        )
        cc = cloud_counts([cproj], repo, session_id="c1")
        cc_json = json.dumps(cc, sort_keys=True)
        check("cloud_counts extracts only c1 (+ subagent) counts and omits transcript text, refusal lines, and workflow names",
              cc["schema"] == 1 and cc["seat_class"] == "cloud" and cc["session_key"] == token_ledger.session_key("c1")
              and cc["sessions"] == 1 and cc["subagents"] == 1 and cc["t"] == T(17)
              and cc["loads"][".claude/rules/gate-scoping.md"] == 1
              and cc["loads"][".claude/rules/claim-files.md"] == 1
              and cc["refusals"] == {"total": 2, "fix": 1, "override": 0, "nothing": 1}
              and cc["refusal_instruments"]["tools/pr/prepr.sh"] == {"2": {"fix": 1}}
              and cc["refusal_instruments"]["tools/audit/seat/bus.sh"] == {"1": {"nothing": 1}}
              and cc["scope"]["not-run"] == 1 and cc["workflows"] == 1
              and leak_line not in cc_json and "BUS refused private" not in cc_json
              and "PRIVATE_WORKFLOW_NAME" not in cc_json and "REFUSE other" not in cc_json)

        def _cc_refuses(fn, *a, **kw) -> bool:
            try:
                fn(*a, **kw)
            except Refusal:
                return True
            return False

        batch = cloud_counts([cproj], repo)
        check("cloud_counts over several sessions carries a hashed batch key, naming none of them",
              batch["sessions"] == 2 and batch["session_key"] == token_ledger.session_key("cloud-batch"))
        lone = Path(tmp) / "lone"
        lone.mkdir()
        (lone / "c3.jsonl").write_text(_load(T(20), "gate-scoping.md"))
        check("cloud_counts over one unnamed session carries that session's own hashed key",
              cloud_counts([lone], repo)["session_key"] == token_ledger.session_key("c3"))
        check("cloud_counts refuses unknown session_id",
              _cc_refuses(cloud_counts, [cproj], repo, session_id="missing-id"))
        bad_yields = [
            {**cc, "extra": 1},
            {k: v for k, v in cc.items() if k != "scope"},
            {**cc, "schema": 2},
            {**cc, "seat_class": "local"},
            {**cc, "sessions": True},
            {**cc, "sessions": -1},
            {**cc, "t": "not-a-timestamp"},
            {**cc, "loads": {".claude/rules/unknown.md": 1}},
            {**cc, "refusals": {"total": 9, "fix": 1, "override": 0, "nothing": 1}},
            {**cc, "refusal_instruments": {"tools/pr/prepr.sh": {"2": {"override": 1}}}},
            {**cc, "refusal_instruments": {"not/an/instrument.sh": {"1": {"nothing": 1}}}},
            {**cc, "scope": {**cc["scope"], "usage": -1}},
            {**cc, "session_key": "../bad"},
            {**cc, "session_key": "c1"},
            {**cc, "session_key": "00000000-1111-4222-8333-444444444444"},
        ]
        check("validate_cloud_yield accepts valid doc and refuses full invalid domain corpus",
              validate_cloud_yield(cc, files=files) == cc
              and all(_cc_refuses(validate_cloud_yield, d, files=files) for d in bad_yields))

        cy_file = Path(tmp) / "cloud-yield.json"
        cy_file.write_text(json.dumps([cc]))
        loaded, was_read = load_cloud_yield([cy_file], repo=repo)
        merged = report({"local": [proj]}, repo, cloud_yield=loaded)
        check("report merges cloud_yield counts into cloud class, loads, refusals, scope, and workflows",
              was_read and merged[:2] == ["sessions read local 1, cloud 1", "subagent files read local 1, cloud 1"]
              and "load .claude/rules/gate-scoping.md 3" in merged
              and "load .claude/rules/claim-files.md 2" in merged
              and "refusals 8 (fix 3, override 1, nothing 4)" in merged
              and "refusal-count tools/pr/prepr.sh rc=2 outcome=fix cloud 1" in merged
              and "refusal-count tools/audit/seat/bus.sh rc=1 outcome=nothing cloud 1" in merged
              and "scope not-run 2" in merged and "workflows 3" in merged
              and leak_line not in "\n".join(merged))
        check("null control: report with cloud_yield=None stays NO-READ and emits no refusal-count line",
              lines[:2] == ["sessions read local 1, cloud NO-READ", "subagent files read local 1, cloud NO-READ"]
              and not any(ln.startswith("refusal-count ") for ln in lines))
        check("--since past cloud record t and --until equal to t exclude cloud record",
              "sessions read local 1, cloud 0" in report({"local": [proj]}, repo, since=T(59), cloud_yield=loaded)
              and "refusals 0 (fix 0, override 0, nothing 0)" in report({"local": [proj]}, repo, since=T(59), cloud_yield=loaded)
              and "load .claude/rules/gate-scoping.md 0" in report({"local": [proj]}, repo, since=T(59), cloud_yield=loaded)
              and "sessions read local 1, cloud 0" in report({"local": [proj]}, repo, until=T(17), cloud_yield=loaded))
        r_cy_cli = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"),
                                   "--projects", str(proj), "--cloud-telemetry", str(cy_file), "--repo", str(repo)],
                                  capture_output=True, text=True)
        check("CLI --cloud-telemetry reads cloud yield JSON and reports cloud counts",
              r_cy_cli.returncode == 0 and "sessions read local 1, cloud 1" in r_cy_cli.stdout
              and "refusal-count tools/pr/prepr.sh rc=2 outcome=fix cloud 1" in r_cy_cli.stdout)
        # Empty cloud-telemetry directory/file still reports cloud 0 (read), while invalid JSON refuses rc 2
        cy_empty = Path(tmp) / "cy_empty.json"
        cy_empty.write_text("[]")
        r_cy_emp = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"),
                                   "--cloud-telemetry", str(cy_empty), "--repo", str(repo)],
                                  capture_output=True, text=True)
        cy_bad = Path(tmp) / "cy_bad.json"
        cy_bad.write_text("{not json")
        r_cy_bad = subprocess.run([sys.executable, "-I", str(HERE / "session_yield.py"),
                                   "--cloud-telemetry", str(cy_bad), "--repo", str(repo)],
                                  capture_output=True, text=True)
        check("CLI --cloud-telemetry empty list prints cloud 0 and invalid JSON refuses rc 2",
              r_cy_emp.returncode == 0 and "sessions read local NO-READ, cloud 0" in r_cy_emp.stdout
              and r_cy_bad.returncode == 2 and "REFUSED" in r_cy_bad.stderr)
    if mutants and not __import__("os").environ.get("_SY_SELFTEST_CHILD"):
        r_nm = subprocess.run([sys.executable, "-I", __file__, "--self-test", "--no-mutants"],
                              env={**__import__("os").environ, "_SY_SELFTEST_CHILD": "1"},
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
                mp = Path(md) / "session_yield.py"
                tl_src = (HERE / "token_ledger.py").read_text()
                tl_src = tl_src.replace("_SIBLING_DIR = HERE", f"_SIBLING_DIR = Path({str(HERE)!r})", 1)
                tl_src = tl_src.replace('_TESTS_DIR = HERE.parents[2] / "tests"',
                                        f"_TESTS_DIR = Path({str(HERE.parents[2] / 'tests')!r})", 1)
                (Path(md) / "token_ledger.py").write_text(tl_src)
                mp.write_text(code.replace(old, new) + mark + table + sep + tail.replace(old, new))
                spec = importlib.util.spec_from_file_location(f"sy_mutant_{mid}", mp)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                out_s = io.StringIO()
                saved, sys.stdout = sys.stdout, out_s
                try:
                    mod.self_test(mutants=False)
                finally:
                    sys.stdout = saved
            check(f"mutant {mid} killed by: {case}", f"FAIL {case}" in out_s.getvalue())
    print(f"session_yield self-test: {passed} passed, {failed} failed")
    return 1 if failed else 0


#: (old, new, the check that must fail)
MUTANTS = {
    "agy_exit_banner_ignored": (
        '    em = EXIT.match(text) or AGY_EXIT.match(text)',
        '    em = EXIT.match(text)',
        "antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread"),
    "replace_file_content_not_edit": (
        '         "edit_file", "write_file", "write_to_file", "replace_file_content", "multi_replace_file_content"}',
        '         "edit_file", "write_file", "write_to_file", "multi_replace_file_content"}',
        "antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread"),
    "view_file_not_read": (
        'READ_TOOLS = {"Read", "view_file", "read_file"}',
        'READ_TOOLS = {"Read"}',
        "antigravity view_file loads rule while run_command sed does not"),
    "absent_agy_brain_zeroed": (
        '    agy_s = counts["agy"]["sessions"] if read["agy"] else "NO-READ"',
        '    agy_s = counts["agy"]["sessions"]',
        "antigravity absent --agy-brain prints NO-READ without zeroing (null control)"),
    "cortex_run_command_ignored": (
        '            if isinstance(step.get("runCommand"), dict) and (since <= stamp and (not until or stamp < until)):',
        '            if False:',
        "antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread"),
    "parallel_function_call_overwrite": (
        '                    else:\n                        named_uses[fc_name].append(entry)',
        '                    else:\n                        named_uses[fc_name].clear(); named_uses[fc_name].append(entry)',
        "parallel id-less functionCall parts keep every rule load and refusal"),
    "cloud_yield_sum_check_dropped": (
        '    if any(summed[k] != refs[k] for k in OUTCOMES):',
        '    if False:',
        "validate_cloud_yield accepts valid doc and refuses full invalid domain corpus"),
    "cloud_yield_raw_session_key": (
        '    if not isinstance(sk, str) or not token_ledger.SESSION_KEY_RE.fullmatch(sk):',
        '    if not isinstance(sk, str):',
        "validate_cloud_yield accepts valid doc and refuses full invalid domain corpus"),
    "cloud_yield_bool_allowed": (
        '    return isinstance(val, int) and not isinstance(val, bool) and val >= 0',
        '    return isinstance(val, int) and val >= 0',
        "validate_cloud_yield accepts valid doc and refuses full invalid domain corpus"),
    "cloud_yield_window_ignored": (
        '            if (since or until) and not (rec["t"] and since <= rec["t"] and (not until or rec["t"] < until)):',
        '            if False:',
        "--since past cloud record t and --until equal to t exclude cloud record"),
    "cloud_yield_merge_dropped": (
        '    if cloud_yield is not None:',
        '    if False:',
        "report merges cloud_yield counts into cloud class, loads, refusals, scope, and workflows"),
    "cloud_yield_noread_zeroed": (
        '                else bool(projects.get(c)) or (c == "cloud" and cloud_yield is not None))',
        '                else bool(projects.get(c)) or c == "cloud")',
        "null control: report with cloud_yield=None stays NO-READ and emits no refusal-count line"),
}


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test(mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(prog="session_yield.py")
    ap.add_argument("--projects", action="append", default=[], type=Path)
    ap.add_argument("--cloud-projects", action="append", default=[], type=Path)
    ap.add_argument("--agy-brain", action="append", default=[], type=Path)
    ap.add_argument("--cloud-telemetry", action="append", default=[], type=Path)
    ap.add_argument("--cloud-repo", type=Path)
    ap.add_argument("--cloud-ref", default=token_ledger.CLOUD_TELEMETRY_REF)
    ap.add_argument("--since", default="")
    ap.add_argument("--until", default="")
    ap.add_argument("--repo", type=Path, default=HERE.parents[2])
    a = ap.parse_args(argv)
    try:
        if not (a.projects or a.cloud_projects or a.agy_brain or a.cloud_telemetry or a.cloud_repo):
            raise Refusal("no --projects, --cloud-projects, --agy-brain, --cloud-telemetry, or --cloud-repo given")
        missing = [str(p) for p in a.projects + a.cloud_projects if not p.is_dir()]
        if missing:
            raise Refusal(f"no project directory: {', '.join(missing)}")
        cloud_yield, _ = load_cloud_yield(a.cloud_telemetry, repo=a.repo,
                                          cloud_repo=a.cloud_repo, cloud_ref=a.cloud_ref)
        print("\n".join(report({"local": a.projects, "cloud": a.cloud_projects, "agy": a.agy_brain},
                               a.repo, a.since, a.until, cloud_yield=cloud_yield)))
    except Refusal as e:
        print(f"session_yield: REFUSED {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
