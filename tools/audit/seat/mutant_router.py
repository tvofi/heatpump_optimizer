#!/usr/bin/env python3
"""Route surviving mutants from survivors.txt / mutation_table outputs into top-N module briefs.

    python3 -I tools/audit/seat/mutant_router.py INPUT [INPUT ...]
        [--changed-files FILE] [--format md|json] [--top 5]
        [--repo-root DIR] [--ledger-dir DIR]
        [--no-stale-check] [--warn-malformed]
    python3 -I tools/audit/seat/mutant_router.py --self-test

Closes the orphan `survivors.txt` consumer gap (R11-RCA-CLASS-I1) without
automating survivor triage (`ci-autofix.md`): it reads the driver outputs
(`survivors.txt`, `mutation_table.py` text/JSON, `mutant_run.py --diff`),
drops equivalents, already-pinned rows and stale entries, deduplicates twins,
counts the sites a run left unmeasured (budget, timeout, fork cap, hand-owed),
ranks riskier sites (guards, branches, boundaries, clamps) first, and emits
at most `--top` (default 5) surviving mutants per owning module.

Exit codes:
  0  routed cleanly (including empty/clean input with 0 briefs)
  2  unreadable input, invalid arguments, malformed line/JSON, or a run that
     reached no verdict (REFUSED, INCONCLUSIVE, BASELINE FAILS) (fail closed)
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import io
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

import mutant_run  # noqa: E402  the --diff operators' owner
import mutation_table  # noqa: E402  shared survivor/anchor grammar owner
import survivor_list  # noqa: E402  the triaged-equivalent line's owner

DEFAULT_TOP = 5

# Severity/risk ordering: the fix's own revert, then guards and branches first, then boundaries/clamps,
# control-flow deletions, constants, and any unknown operator last.
KIND_RISK: dict[str, tuple[int, str]] = {
    "LINE_REVERT": (110, "revert"),  # the fix itself, undone, and nothing noticed
    "GUARD_OFF": (100, "guard"),
    "EXCEPT_OFF": (95, "branch"),
    "WHILE_OFF": (92, "branch"),
    "BOOLOP": (90, "branch"),
    "CMP_BOUND": (85, "boundary"),
    "CLAMP_DROP": (80, "boundary"),
    "RAISE_DEL": (70, "control"),
    "RETURN_DEL": (60, "control"),
    "CALL_DEL": (55, "control"),
    "STMT_DEL": (50, "control"),
    "CONST": (40, "constant"),
    "CONST_SWAP": (40, "constant"),
}
UNKNOWN_RISK = (10, "other")

# Accepted input grammars. A row names one site; every other line is the producer's own prose.
_SITE = r"(?P<file>[^\s:]+):(?P<line>\d+) (?P<kind>[A-Z_]+)"
_SURVIVOR_RES = (
    re.compile(rf"^{_SITE}$"),                          # survivors.txt
    re.compile(rf"^  LIVES {_SITE}$"),                  # mutation_table.py
    re.compile(rf"^  UNPINNED {_SITE} -- lives$"),      # --pin-killed, --drain
    re.compile(rf"^SURVIVED {_SITE}  (?P<new>.*)$"),    # mutant_run.py --diff
)
# A site the run judged neither way: counted, so a cut run never reads as a clean one.
_UNMEASURED_RES = (
    re.compile(rf"^  SKIP  {_SITE}  -- "),
    re.compile(rf"^  UNPINNED {_SITE} -- skip-"),
    re.compile(rf"^  (?:NOT RUN|TAIL CUT) {_SITE} -- "),
    re.compile(rf"^(?:FORKCAP|HAND-OWED) {_SITE}  "),
)
_NOT_REPRODUCED_RE = re.compile(r"^  PIN NOT REPRODUCED (.+?): pinned to ")
_ANCHOR_KEY_RE = re.compile(
    r"^([^\s:]+\.py):([\w.<>]+) ([A-Z_]+) ([0-9a-f]{8}(?:#\d+)?)$"
)
_PROSE_RE = re.compile("|".join((
    # verdict lines and the survivor list's detail rows
    r"  ok    \S+:\d+ [A-Z_]+  -- killed\b", r"  (?:pinned  |UNPINNED) \S+:\d+ [A-Z_]+ -- killed by ",
    r"    \S+:\d+ [A-Z_]+: ", r"  \S+ survivor\(s\) of ", r"  - \S+ of mutants survived against a cap of ",
    r"MUTATION TABLE (?:-- scope |PASSED\b|BREACHED$)", r"PIN KILLED(?: --|:) ", r"PIN SHARD ", r"pin drivers: ",
    r"PIN RE-VERIFICATION: ", r"  pin not re-verified ", r"DRAIN\b", r"  plan: ",
    r"REFUSED to record: ", r"RECORDED max_survivor_fraction", r"  for the commit message: ",
    r"KILLED \S+$", r"SURVIVED NULL$",
    # scope, pool and driver preamble
    r"  \S+ unpinned site\(s\) of ", r"  \S+ mutant\(s\) (?:over|rewrite) ", r"  \S+ drawn site\(s\) hold ",
    r"  no production file in scope;", r"  no mutant is both ", r"  no recorded closure reaches ",
    r"  \S+:\d+ [A-Z_]+: passed over, pinned to ", r"  ref-driven drivers compare against ",
    r"  GENERATOR FAULT ", r"  SKIP \S+ \(", r"  baseline \S+: rc=", r"  null control\b", r"  REACH SKIP: ", r"  pool_seconds: ",
    r"  \S+: (?:baseline and null control deferred|LAZY AND NEVER RUN|DEFERRED AND NEVER RUN) ",
)))
_NO_VERDICT_RE = re.compile(
    r"(?:MUTATION TABLE|PIN KILLED|ANCHOR) (?:REFUSED|INCONCLUSIVE)|BASELINE FAILS")


@dataclass
class MutantRecord:
    module: str
    kind: str
    line: int | None = None
    anchor: str | None = None
    old: str | None = None       # the source line, never the mutated one
    mutated: str | None = None   # what mutant_run.py --diff put there, stripped
    owner: str | None = None
    since: str | None = None
    equivalent: bool = False
    sources: list[str] = field(default_factory=list)

    @property
    def site(self) -> str:
        """The producers' display key, `mutation_table.triage_key`'s."""
        return mutation_table.triage_key({"file": self.module, "line": self.line, "kind": self.kind})

    @property
    def key(self) -> str:
        return self.anchor or self.site

    @property
    def risk(self) -> int:
        return KIND_RISK.get(self.kind, UNKNOWN_RISK)[0]

    @property
    def tier(self) -> str:
        return KIND_RISK.get(self.kind, UNKNOWN_RISK)[1]


@dataclass
class Inputs:
    """What the input files say, before the tree and the ledger are read."""
    records: list[MutantRecord] = field(default_factory=list)
    triaged: set[str] = field(default_factory=set)          # sites a run marked equivalent
    not_reproduced: set[str] = field(default_factory=set)   # anchors whose pin a run did not reproduce
    unmeasured: set[str] = field(default_factory=set)       # sites a run left unjudged
    malformed: list[str] = field(default_factory=list)


def _norm_path(raw: str) -> str:
    p = raw.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


def _parse_anchor(anchor: str) -> tuple[str, str, str] | None:
    m = _ANCHOR_KEY_RE.match(anchor)
    if not m:
        return None
    return _norm_path(m.group(1)), m.group(3), m.group(0)


def _site(m: re.Match) -> str:
    return f"{_norm_path(m['file'])}:{int(m['line'])} {m['kind']}"


def parse_text(text: str, source: str, into: Inputs) -> None:
    """Read survivors.txt, mutation_table text, or mutant_run --diff output."""
    into.triaged.update(
        f"{_norm_path(site)} {kind}" for site, kind in survivor_list.TRIAGED.findall(text))
    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.startswith("#"):
            continue
        if m := next((m for rx in _SURVIVOR_RES if (m := rx.match(raw))), None):
            into.records.append(MutantRecord(
                module=_norm_path(m["file"]), kind=m["kind"], line=int(m["line"]),
                mutated=m.groupdict().get("new"), sources=[source]))
        elif m := next((m for rx in _UNMEASURED_RES if (m := rx.match(raw))), None):
            into.unmeasured.add(_site(m))
        elif m := _NOT_REPRODUCED_RE.match(raw):
            into.not_reproduced.add(m[1])
        elif parsed := _parse_anchor(raw):
            mod, kind, anchor = parsed
            into.records.append(MutantRecord(module=mod, kind=kind, anchor=anchor, sources=[source]))
        elif not _PROSE_RE.match(raw):
            what = "NO VERDICT" if _NO_VERDICT_RE.match(raw) else "MALFORMED"
            into.malformed.append(f"{what} {source}:{lineno}: {raw}")


def parse_json(text: str, source: str, into: Inputs) -> None:
    """Read mutation_table survived.json or mutation_survivors.json."""
    try:
        data = json.loads(text)
    except ValueError as exc:
        into.malformed.append(f"MALFORMED {source}: invalid JSON: {exc}")
        return
    if not isinstance(data, dict):
        into.malformed.append(f"MALFORMED {source}: expected JSON object keyed by anchor")
        return
    for key, val in sorted(data.items()):
        entry = {"old": val} if isinstance(val, str) else val
        parsed = _parse_anchor(key)
        if parsed is None:
            into.malformed.append(f"MALFORMED {source}: bad anchor key {key!r}")
        elif not isinstance(entry, dict) or any(
                not isinstance(entry.get(k, ""), str) for k in ("old", "owner", "since")):
            into.malformed.append(
                f"MALFORMED {source}: {key} value must be a string, or an object "
                "whose old, owner and since are strings")
        else:
            mod, kind, anchor = parsed
            into.records.append(MutantRecord(
                module=mod, kind=kind, anchor=anchor, old=entry.get("old"),
                owner=entry.get("owner"), since=entry.get("since"),
                equivalent=entry.get("verdict") == "equivalent", sources=[source]))


class Sources:
    """The checkout's own lines and mutation sites, each file read once."""

    def __init__(self, root: Path):
        self.root = root
        self._files: dict[str, tuple[list[str], list[dict]]] = {}

    def _read(self, module: str) -> tuple[list[str], list[dict]]:
        if module not in self._files:
            try:
                src = (self.root / module).read_text(encoding="utf-8")
                # `src` is what is parsed; the path only names the sites, and the ledger's
                # anchors are relative to the table's own root whichever checkout is read.
                sites = mutation_table.anchor_sites(src, list(mutation_table.candidates(
                    mutation_table.ROOT / module, mutation_table.LISTED, src)))
                self._files[module] = (src.splitlines(), sites)
            except (OSError, UnicodeDecodeError, SyntaxError):
                self._files[module] = ([], [])
        return self._files[module]

    def locate(self, rec: MutantRecord) -> bool:
        """Fill `rec`'s line, source text and anchor from the tree; False where the tree no longer has it."""
        lines, sites = self._read(rec.module)
        if rec.line is not None and not 1 <= rec.line <= len(lines):
            return False
        if rec.mutated is not None:
            # mutant_run draws from the text, the table from the AST: a mutant is one of the
            # table's sites only where both make the same edit, and only then does its row bind.
            rec.old = lines[rec.line - 1]
            drawn = [(k, new.strip()) for k, new in mutant_run.mutate_line(rec.old)]
            if rec.kind in {k for k, _ in drawn} | set(mutation_table.LISTED) \
                    and (rec.kind, rec.mutated) not in drawn:
                return False
            sites = [s for s in sites if mutant_run._code(s["new"]) == mutant_run._code(rec.mutated)]
        site = next((s for s in sites if s["kind"] == rec.kind
                     and rec.anchor in (None, s["anchor"]) and rec.line in (None, s["line"])), None)
        if site is not None:
            rec.line, rec.old, rec.anchor = site["line"], site["old"], site["anchor"]
            return True
        if rec.anchor is not None or (rec.mutated is None and rec.kind in mutation_table.LISTED):
            return False
        rec.old = lines[rec.line - 1]
        return True


def _classify(rec: MutantRecord, inputs: Inputs, ledger: dict[str, dict]) -> str:
    """'keep', 'equivalent', or 'stale' (pinned since), by the runs' marks and the ledger's rows."""
    # A --diff mutant with no anchor is not the edit the table's mark speaks of.
    marked = rec.site in inputs.triaged and (rec.mutated is None or rec.anchor is not None)
    if rec.equivalent or marked:
        return "equivalent"
    mut = {"anchor": rec.anchor, "old": rec.old}
    if mutation_table.triaged_equivalent(ledger["survivor_triage"], mut):
        return "equivalent"
    if rec.anchor not in inputs.not_reproduced and mutation_table.disposition_matches(
            ledger["killed_by"].get(rec.anchor), mut):
        return "stale"
    return "keep"


def _merge_record(dst: MutantRecord, src: MutantRecord) -> None:
    for name in ("line", "old", "mutated", "owner"):
        if getattr(dst, name) is None:
            setattr(dst, name, getattr(src, name))
    dst.since = min(filter(None, (dst.since, src.since)), default=None)
    dst.sources += [s for s in src.sources if s not in dst.sources]


def route(
    inputs: Inputs,
    *,
    changed_files: set[str] | None,
    top: int,
    repo_root: Path,
    ledger_dir: Path | None,
    check_stale: bool,
) -> dict[str, Any]:
    """Deduplicate, filter, rank, and emit top-N briefs per owning module."""
    norm_changed = (
        {_norm_path(f) for f in changed_files if _norm_path(f)}
        if changed_files is not None else None
    )
    ledger = mutation_table.read_rows(
        ledger_dir if ledger_dir is not None else repo_root / "tests" / "mutation_ledger"
    )
    sources = Sources(repo_root)
    counts = dict.fromkeys(("deduped", "equivalent", "stale", "filtered_out"), 0)
    kept: dict[str, MutantRecord] = {}
    for rec in inputs.records:
        status = ("stale" if check_stale and not sources.locate(rec)
                  else _classify(rec, inputs, ledger))
        if status != "keep":
            counts[status] += 1
        elif norm_changed is not None and rec.module not in norm_changed:
            counts["filtered_out"] += 1
        elif rec.key in kept:
            _merge_record(kept[rec.key], rec)
            counts["deduped"] += 1
        else:
            kept[rec.key] = rec

    by_module: dict[str, list[MutantRecord]] = {}
    for rec in kept.values():
        by_module.setdefault(rec.module, []).append(rec)

    briefs: list[dict[str, Any]] = []
    emitted = 0
    for mod, items in by_module.items():
        ranked = sorted(
            items,
            key=lambda r: (
                -r.risk,
                r.since or "9999-99-99",
                r.line or 0,
                r.kind,
                r.key,
            ),
        )
        chosen = ranked[:top]
        emitted += len(chosen)
        briefs.append({
            "module": mod,
            "total_survivors": len(ranked),
            "omitted_survivors": len(ranked) - len(chosen),
            "max_risk": ranked[0].risk,
            "survivors": [
                {
                    "key": r.key,
                    "anchor": r.anchor,
                    "file": r.module,
                    "line": r.line,
                    "kind": r.kind,
                    "tier": r.tier,
                    "risk": r.risk,
                    "old": r.old,
                    "mutated": r.mutated,
                    "owner": r.owner,
                    "since": r.since,
                    "sources": list(r.sources),
                }
                for r in chosen
            ],
        })
    briefs.sort(key=lambda b: (-b["max_risk"], -b["total_survivors"], b["module"]))
    return {
        "summary": {
            "modules": len(briefs),
            "active_survivors": len(kept),
            "emitted_survivors": emitted,
            "deduped": counts["deduped"],
            "equivalent": counts["equivalent"],
            "stale": counts["stale"],
            "filtered_out": counts["filtered_out"],
            "unmeasured": len(inputs.unmeasured),
            "malformed": len(inputs.malformed),
            "top_per_module": top,
        },
        "warnings": list(inputs.malformed),
        "briefs": briefs,
    }


def render_markdown(result: dict[str, Any]) -> str:
    """Render routed briefs as compact fixer-facing Markdown."""
    s = result["summary"]
    lines = [
        f"# Mutant Survivor Briefs ({s['modules']} module(s), "
        f"{s['emitted_survivors']}/{s['active_survivors']} survivor(s) shown)",
    ]
    notes = [
        f"{k}={s[k]}" for k in ("deduped", "equivalent", "stale", "filtered_out", "unmeasured", "malformed")
        if s[k]
    ]
    if notes:
        lines.append("Counts: " + ", ".join(notes))
    for brief in result["briefs"]:
        lines.append("")
        shown = len(brief["survivors"])
        lines.append(f"## `{brief['module']}` ({shown}/{brief['total_survivors']} shown)")
        for item in brief["survivors"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] is not None else item["key"]
            parts = [f"- [P{item['risk']} {item['tier']}] `{loc}` `{item['kind']}`"]
            if item["owner"]:
                parts.append(f"owner=`{item['owner']}`")
            if item["since"]:
                parts.append(f"since={item['since']}")
            for label, text in (("", item["old"]), ("mutated to ", item["mutated"])):
                if text:
                    snippet = text.strip().replace("`", "'")
                    if len(snippet) > 80:
                        snippet = snippet[:77] + "..."
                    parts.append(f"{label}`{snippet}`")
            lines.append(" | ".join(parts))
        if brief["omitted_survivors"]:
            lines.append(f"- ... {brief['omitted_survivors']} lower-ranked survivor(s) omitted")
    return "\n".join(lines) + "\n"


def _read_inputs(paths: list[str]) -> tuple[Inputs, str | None]:
    inputs = Inputs()
    for p in paths:
        try:
            text = sys.stdin.read() if p == "-" else Path(p).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return inputs, f"mutant_router: unreadable input {p}: {exc}"
        is_json = p.endswith(".json") or text.lstrip().startswith(("{", "["))
        (parse_json if is_json else parse_text)(text, "<stdin>" if p == "-" else p, inputs)
    return inputs, None


def _read_changed_files(path: str) -> tuple[set[str] | None, str | None]:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"mutant_router: unreadable --changed-files {path}: {exc}"
    files = {
        _norm_path(line) for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    return files, None


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", nargs="*", help="survivors.txt, JSON, or driver log files ('-' for stdin)")
    p.add_argument("--changed-files", help="newline-delimited list of touched repo paths")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--top", type=int, default=DEFAULT_TOP)
    p.add_argument("--repo-root", default=str(ROOT))
    p.add_argument("--ledger-dir", default=None)
    p.add_argument("--no-stale-check", action="store_true")
    p.add_argument("--warn-malformed", action="store_true")
    p.add_argument("--self-test", action="store_true")
    return p


def _run_cli(argv: list[str]) -> int:
    args = _build_parser().parse_args(argv)
    if args.self_test:
        return _self_test()
    if not args.inputs:
        print("mutant_router: provide at least one INPUT file (or '-')", file=sys.stderr)
        return 2
    if args.top < 1:
        print("mutant_router: --top must be >= 1", file=sys.stderr)
        return 2
    changed: set[str] | None = None
    if args.changed_files:
        changed, err = _read_changed_files(args.changed_files)
        if err:
            print(err, file=sys.stderr)
            return 2
    inputs, err = _read_inputs(args.inputs)
    if err:
        print(err, file=sys.stderr)
        return 2
    for msg in inputs.malformed:
        print(msg, file=sys.stderr)
    if inputs.malformed and not args.warn_malformed:
        print(
            f"mutant_router: refused {len(inputs.malformed)} malformed line(s) "
            "(pass --warn-malformed to emit briefs for valid rows anyway)",
            file=sys.stderr,
        )
        return 2
    repo_root = Path(args.repo_root)
    ledger_dir = Path(args.ledger_dir) if args.ledger_dir else None
    result = route(
        inputs,
        changed_files=changed,
        top=args.top,
        repo_root=repo_root,
        ledger_dir=ledger_dir,
        check_stale=not args.no_stale_check,
    )
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(render_markdown(result), end="")
    return 0


def _capture(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = _run_cli(argv)
    return rc, out.getvalue(), err.getvalue()


def _render(node: ast.expr, values: dict[str, str]) -> str:
    """One print argument with every field filled: from `values` by its source text, else `1`."""
    if isinstance(node, ast.JoinedStr):
        return "".join(_render(v, values) for v in node.values)
    if isinstance(node, ast.FormattedValue):
        return _render(node.value, values)
    if isinstance(node, ast.BinOp):
        return _render(node.left, values) + _render(node.right, values)
    if isinstance(node, ast.IfExp):
        return _render(node.body, values)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return values.get(ast.unparse(node), "1")


def _printed_lines(src: str, funcs: tuple[str, ...], start: str, values: dict[str, str]) -> list[str]:
    """Every line `funcs` print from literal text, `main`'s from the one holding `start` on."""
    out: list[str] = []
    for fn in ast.parse(src).body:
        if not isinstance(fn, ast.FunctionDef) or fn.name not in funcs:
            continue
        prints = sorted((n for n in ast.walk(fn) if isinstance(n, ast.Call) and n.args
                         and isinstance(n.func, ast.Name) and n.func.id == "print"
                         and isinstance(n.args[0], (ast.JoinedStr, ast.Constant, ast.BinOp))),
                        key=lambda n: n.lineno)
        texts = [_render(n.args[0], values) for n in prints]
        if fn.name == "main":
            texts = texts[next(i for i, t in enumerate(texts) if start in t):]
        out += [ln for t in texts for ln in t.splitlines() if ln.strip()]
    return out


def _self_test() -> int:
    fails: list[str] = []
    ran: list[str] = []

    def t(name: str, cond: bool) -> None:
        ran.append(name)
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        repo = tmp / "repo"
        mod_a = "custom_components/heatpump_optimizer/alpha.py"
        mod_b = "custom_components/heatpump_optimizer/beta.py"
        mod_c = "custom_components/heatpump_optimizer/gone.py"
        (repo / mod_a).parent.mkdir(parents=True)
        alpha_src = "\n".join([
            "LIMIT = 10",                  # 1 CONST
            "def f(x, y):",                # 2
            "    if x is None:",           # 3 GUARD_OFF
            "        y = 0",               # 4
            "        raise ValueError(x)", # 5 RAISE_DEL
            "    if x and y:",             # 6 GUARD_OFF / BOOLOP
            "        return min(x, y)",    # 7 RETURN_DEL / CLAMP_DROP
            "    if x < LIMIT:",           # 8 GUARD_OFF / CMP_BOUND
            "        return x",            # 9 RETURN_DEL
            "    return y",                # 10
            "",
        ])
        beta_src = "\n".join([
            "FACTOR = 2",                  # 1 CONST
            "def g(v):",                   # 2
            "    if v > 0:",               # 3 GUARD_OFF / CMP_BOUND
            "        return max(v, 1)",    # 4 RETURN_DEL / CLAMP_DROP
            "    return 0",                # 5
            "",
        ])
        (repo / mod_a).write_text(alpha_src, encoding="utf-8")
        (repo / mod_b).write_text(beta_src, encoding="utf-8")

        # (a) Empty and clean inputs yield 0 briefs and rc 0.
        empty_f = tmp / "empty.txt"
        empty_f.write_text("# comment only\n\n", encoding="utf-8")
        rc, out, err = _capture([str(empty_f), "--repo-root", str(repo), "--format", "json"])
        data = json.loads(out) if rc == 0 else {}
        t("empty input yields 0 briefs (json, rc=0)",
          rc == 0 and err == "" and data.get("briefs") == [] and data["summary"]["active_survivors"] == 0)

        clean_f = tmp / "clean.txt"
        clean_f.write_text(
            f"  ok    {mod_a}:3 GUARD_OFF  -- killed\n"
            f"  UNPINNED {mod_a}:8 CMP_BOUND -- skip-budget\n"
            f"  LIVES {mod_a}:1 CONST\n"
            f"    {mod_a}:1 CONST: LIMIT = 10  [triaged equivalent]\n"
            "PIN KILLED: 1 pinned, 1 left unpinned\n"
            "SURVIVED NULL\n"
            "KILLED spec_one\n",
            encoding="utf-8",
        )
        rc, out, err = _capture([str(clean_f), "--repo-root", str(repo), "--format", "json"])
        data = json.loads(out) if rc == 0 else {}
        t("clean killed/equivalent-only log yields 0 briefs",
          rc == 0 and err == "" and data.get("briefs") == [] and data["summary"]["equivalent"] >= 1)

        rc_md, out_md, _ = _capture([str(empty_f), "--repo-root", str(repo), "--format", "md"])
        t("empty input renders 0-module markdown header",
          rc_md == 0 and "0 module(s), 0/0 survivor(s) shown" in out_md)

        # (b) Multi-module ranking: top-5 per module, guards/branches/boundaries first.
        multi_f = tmp / "multi.txt"
        multi_f.write_text(
            "\n".join([
                f"{mod_a}:1 CONST",
                f"{mod_a}:10 RETURN_DEL",
                f"{mod_a}:5 RAISE_DEL",
                f"{mod_a}:7 CLAMP_DROP",
                f"{mod_a}:8 CMP_BOUND",
                f"{mod_a}:6 BOOLOP",
                f"{mod_a}:3 GUARD_OFF",
                f"{mod_b}:1 CONST",
                f"{mod_b}:4 CLAMP_DROP",
                f"{mod_b}:3 GUARD_OFF",
                "",
            ]),
            encoding="utf-8",
        )
        rc, out, err = _capture([str(multi_f), "--repo-root", str(repo), "--format", "json"])
        data = json.loads(out) if rc == 0 else {}
        by_mod = {b["module"]: b for b in data.get("briefs", [])}
        a_kinds = [x["kind"] for x in by_mod.get(mod_a, {}).get("survivors", [])]
        b_kinds = [x["kind"] for x in by_mod.get(mod_b, {}).get("survivors", [])]
        t("multi-module alpha keeps top-5 ranked guard/branch/boundary/clamp first",
          rc == 0 and err == "" and a_kinds == ["GUARD_OFF", "BOOLOP", "CMP_BOUND", "CLAMP_DROP", "RAISE_DEL"]
          and by_mod[mod_a]["omitted_survivors"] == 2)
        t("multi-module beta keeps all 3 ranked correctly",
          b_kinds == ["GUARD_OFF", "CLAMP_DROP", "CONST"] and by_mod[mod_b]["omitted_survivors"] == 0)

        rc_m, out_m, _ = _capture([str(multi_f), "--repo-root", str(repo), "--format", "md"])
        t("markdown brief emits top-5 header and omitted count",
          rc_m == 0 and "(5/7 shown)" in out_m and "2 lower-ranked survivor(s) omitted" in out_m)

        # (c) --changed-files filters cleanly to touched modules (and null control).
        cf_b = tmp / "changed_b.txt"
        cf_b.write_text(f"./{mod_b}\n# ignored comment\n", encoding="utf-8")
        rc, out, _ = _capture([
            str(multi_f), "--repo-root", str(repo), "--changed-files", str(cf_b), "--format", "json"
        ])
        data = json.loads(out) if rc == 0 else {}
        t("--changed-files filters cleanly to beta only",
          rc == 0 and [b["module"] for b in data.get("briefs", [])] == [mod_b]
          and data["summary"]["filtered_out"] == 7)

        cf_empty = tmp / "changed_empty.txt"
        cf_empty.write_text("", encoding="utf-8")
        rc, out, _ = _capture([
            str(multi_f), "--repo-root", str(repo), "--changed-files", str(cf_empty), "--format", "json"
        ])
        data = json.loads(out) if rc == 0 else {}
        t("--changed-files null control (empty list) yields 0 briefs",
          rc == 0 and data.get("briefs") == [] and data["summary"]["filtered_out"] == 10)

        # (d) Malformed lines fail closed (rc 2) and --warn-malformed warns explicitly.
        bad_f = tmp / "bad.txt"
        bad_f.write_text(f"{mod_a}:3 GUARD_OFF\ngarbage line here\n", encoding="utf-8")
        rc, out, err = _capture([str(bad_f), "--repo-root", str(repo), "--format", "json"])
        t("malformed text line fails closed (rc=2, no silent zero)",
          rc == 2 and out == "" and "MALFORMED" in err and "garbage line here" in err)

        rc_w, out_w, err_w = _capture([
            str(bad_f), "--repo-root", str(repo), "--warn-malformed", "--format", "json"
        ])
        data_w = json.loads(out_w) if rc_w == 0 else {}
        t("--warn-malformed warns on stderr and keeps valid rows",
          rc_w == 0 and "MALFORMED" in err_w and data_w["summary"]["malformed"] == 1
          and data_w["summary"]["active_survivors"] == 1)

        bad_json = tmp / "bad.json"
        bad_json.write_text('["not", "an", "object"]', encoding="utf-8")
        rc, out, err = _capture([str(bad_json), "--repo-root", str(repo)])
        t("malformed JSON shape fails closed (rc=2)",
          rc == 2 and out == "" and "MALFORMED" in err)

        # (e) Deduplication, ledger equivalent/killed_by, and stale file/line removal.
        a_sites = {
            (s["line"], s["kind"]): s
            for s in mutation_table.anchor_sites(
                alpha_src, list(mutation_table.candidates(ROOT / mod_a, mutation_table.LISTED, alpha_src))
            )
        }
        g_anchor = a_sites[(3, "GUARD_OFF")]["anchor"]
        g_old = a_sites[(3, "GUARD_OFF")]["old"]
        k_anchor = a_sites[(5, "RAISE_DEL")]["anchor"]
        k_old = a_sites[(5, "RAISE_DEL")]["old"]
        e_anchor = a_sites[(1, "CONST")]["anchor"]
        e_old = a_sites[(1, "CONST")]["old"]
        v_anchor = a_sites[(6, "BOOLOP")]["anchor"]
        v_old = a_sites[(6, "BOOLOP")]["old"]

        ledger = repo / "tests" / "mutation_ledger"
        (ledger / "killed_by").mkdir(parents=True)
        (ledger / "survivor_triage").mkdir(parents=True)
        (ledger / "killed_by" / "k.json").write_text(
            json.dumps({"anchor": k_anchor, "killed_by": "tests/features.py", "old": k_old}),
            encoding="utf-8",
        )
        (ledger / "survivor_triage" / "e.json").write_text(
            json.dumps({"anchor": e_anchor, "verdict": "equivalent", "old": e_old, "reason": "test"}),
            encoding="utf-8",
        )
        surv_json = tmp / "survived.json"
        surv_json.write_text(json.dumps({
            g_anchor: {"old": g_old, "owner": "debt:D3-s1", "since": "2026-12-10"},
            k_anchor: k_old,
            e_anchor: e_old,
            v_anchor: {"old": v_old, "verdict": "equivalent"},
            f"{mod_c}:f GUARD_OFF deadbeef": "    if True:",
        }), encoding="utf-8")
        dup_txt = tmp / "dup.txt"
        dup_txt.write_text(
            f"  UNPINNED {mod_a}:3 GUARD_OFF -- lives\n"
            f"{mod_a}:99 GUARD_OFF\n",
            encoding="utf-8",
        )
        rc, out, err = _capture([
            str(dup_txt), str(surv_json), "--repo-root", str(repo), "--format", "json"
        ])
        data = json.loads(out) if rc == 0 else {}
        surv = data.get("briefs", [{}])[0].get("survivors", []) if data.get("briefs") else []
        t("dedups twin txt+json, drops ledger killed_by/equivalent and stale entries",
          rc == 0 and err == "" and len(surv) == 1 and surv[0]["anchor"] == g_anchor
          and surv[0]["owner"] == "debt:D3-s1" and data["summary"]["deduped"] == 1
          and data["summary"]["equivalent"] == 2 and data["summary"]["stale"] == 3)

        # (g) One line, two operators: a triage of one hides only that one.
        def routed(text: str, *extra: str) -> tuple[int, dict, list[tuple]]:
            f = tmp / "case.txt"
            f.write_text(text, encoding="utf-8")
            rc, out, _ = _capture([str(f), "--repo-root", str(repo), "--format", "json", *extra])
            got = json.loads(out) if rc == 0 else {}
            return rc, got.get("summary", {}), [
                (x["line"], x["kind"], x["old"]) for b in got.get("briefs", []) for x in b["survivors"]]

        two = (f"  LIVES {mod_a}:8 GUARD_OFF\n  LIVES {mod_a}:8 CMP_BOUND\n"
               f"    {mod_a}:8 GUARD_OFF: if x < LIMIT:\n"
               f"    {mod_a}:8 CMP_BOUND: if x < LIMIT:")
        line8 = alpha_src.splitlines()[7]
        _, summ, got = routed(two + "\n")
        t("null control: two untriaged operators on one line are both active",
          got == [(8, "GUARD_OFF", line8), (8, "CMP_BOUND", line8)] and summ["equivalent"] == 0)
        _, summ, got = routed(two + "  [triaged equivalent]\n")
        t("a triaged CMP_BOUND leaves GUARD_OFF on the same line active",
          got == [(8, "GUARD_OFF", line8)] and summ["equivalent"] == 1)

        # (h) The producers' own stdout. This block is CI mutation job 158269738454's, verbatim.
        rc, summ, got = routed(
            "MUTATION TABLE -- scope changed: no production code line added or modified against the base\n"
            "  no production file in scope; nothing to mutate\n\n"
            "MUTATION TABLE PASSED (empty scope)\n")
        t("mutation_table.py's captured empty-scope stdout routes to 0 briefs", rc == 0 and got == [])

        values = {"mut['file']": mod_a, "mut['line']": "8", "mut['kind']": "GUARD_OFF",
                  "mark": "LIVES", "note": "", "rel": mod_a, "n": "8", "op": "GUARD_OFF",
                  "new": "if False:", "verdict": "killed by x", "partial_note(results)": ""}
        values |= {f"triage_key({m})": f"{mod_a}:8 GUARD_OFF" for m in ("mut", "m", "null", "site")}
        mt_src = (ROOT / "tests" / "mutation_table.py").read_text(encoding="utf-8")
        mr_src = (HERE / "mutant_run.py").read_text(encoding="utf-8")
        table_lines = _printed_lines(mt_src, ("main", "sampled_pool", "budget_refusal"),
                                     "MUTATION TABLE -- scope", values)
        diff_lines = _printed_lines(mr_src, ("run_diff",), "", values)
        # A run that reached no verdict, or whose mode prints no site rows, stays refused.
        no_verdict = {"MUTATION TABLE REFUSED": 0, "PIN KILLED REFUSED": 0, "ANCHOR REFUSED": 0,
                      "ANCHOR -- ": 0, "    - ": 0, "  killed by x: ": 0, "BASELINE FAILS": 0, "MUTANT ": 0}
        wrong = []
        for text in table_lines + diff_lines:
            head = next((h for h in no_verdict if text.startswith(h)), None)
            if head is not None:
                no_verdict[head] += 1
            if (routed(text + "\n")[0] == 0) != (head is None):
                wrong.append(text)
        t(f"every line the table and --diff modes print is read, a run without a verdict refused {wrong[:3]}",
          wrong == [] and len(table_lines) > 40 and len(diff_lines) >= 4 and all(no_verdict.values()))

        # The report lines the pin and budget helpers build, from the helpers themselves.
        g8 = a_sites[(8, "GUARD_OFF")]
        verdicts = [(g8, "LIVES"), (a_sites[(8, "CMP_BOUND")], "SKIP-BUDGET"),
                    (a_sites[(6, "GUARD_OFF")], "SKIP-BUDGET-TAIL"),
                    (a_sites[(3, "GUARD_OFF")], "SKIP-TIMED-OUT in tests/x.py")]
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            mutation_table.budget_refusal(verdicts)
        pins = {m["anchor"]: {"killed_by": "tests/x.py", "old": m["old"]} for m, _ in verdicts}
        reports = (said.getvalue() + "\n".join(mutation_table.pin_results(verdicts, {}, {}, list(a_sites.values()))[1])
                   + "\nMUTATION TABLE PASSED" + mutation_table.partial_note(verdicts) + "\n")
        rc, summ, got = routed(reports)
        t("the helpers' pin and budget report is read, its three unmeasured sites counted",
          rc == 0 and got == [(8, "GUARD_OFF", line8)] and summ.get("unmeasured") == 3)

        # (i) A pin this very run did not reproduce does not hide its survivor.
        pin_f = ledger / "killed_by" / "g8.json"
        pin_f.write_text(json.dumps({"anchor": g8["anchor"], **pins[g8["anchor"]]}), encoding="utf-8")
        live = f"  LIVES {mod_a}:8 GUARD_OFF\n"
        t("null control: a pinned site is not a survivor", routed(live)[2] == [])
        rc, _, got = routed("\n".join(mutation_table.pin_reverification(verdicts, {}, pins)) + "\n" + live)
        t("a pinned site the run reports PIN NOT REPRODUCED stays active",
          rc == 0 and got == [(8, "GUARD_OFF", line8)])
        pin_f.unlink()

        # (j) mutant_run --diff prints the mutated line: read as that, never as the source line.
        mutated = dict(mutant_run.mutate_line(line8))
        diff8 = "".join(f"SURVIVED {mod_a}:8 {k}  {mutated[k].strip()}\n" for k in ("GUARD_OFF", "CMP_BOUND"))
        _, summ, got = routed(diff8)
        t("--diff rows show the source line", got == [(8, "GUARD_OFF", line8), (8, "CMP_BOUND", line8)])
        _, _, got = routed(diff8 + live)
        t("a --diff row and its table twin are one survivor", len(got) == 2)
        tri_f = ledger / "survivor_triage" / "g8.json"
        tri_f.write_text(json.dumps({"anchor": g8["anchor"], "verdict": "equivalent", "old": g8["old"]}),
                         encoding="utf-8")
        _, summ, got = routed(diff8)
        t("a ledger-equivalent site is excluded from --diff input too",
          got == [(8, "CMP_BOUND", line8)] and summ["equivalent"] == 1)
        tri_f.write_text(json.dumps({"anchor": g8["anchor"], "verdict": "gap", "old": g8["old"]}), encoding="utf-8")
        t("null control: a `gap` triage excludes nothing", len(routed(diff8)[2]) == 2)
        tri_f.unlink()
        ret = f"SURVIVED {mod_a}:4 CONST_SWAP  y = 1\n"
        t("an operator only mutant_run draws keeps its source line", routed(ret)[2] == [(4, "CONST_SWAP", "        y = 0")])

        # The text's first `<` ends a comparison begun a line up; the table draws only the second.
        mod_e = "custom_components/heatpump_optimizer/epsilon.py"
        eps = "def k(a, b, c, d):\n    return (a\n            < b and c < d)\n"
        (repo / mod_e).write_text(eps, encoding="utf-8")
        site = next(s for s in mutation_table.anchor_sites(eps, list(mutation_table.candidates(
            ROOT / mod_e, mutation_table.LISTED, eps))) if s["kind"] == "CMP_BOUND")
        tri_f.write_text(json.dumps({"anchor": site["anchor"], "verdict": "equivalent", "old": site["old"]}),
                         encoding="utf-8")
        t("null control: the table's own row there is equivalent", routed(f"  LIVES {mod_e}:3 CMP_BOUND\n")[2] == [])
        t("a --diff edit the table does not make is not excused by the table's triage",
          routed(f"SURVIVED {mod_e}:3 CMP_BOUND  <= b and c < d)\n")[2]
          == [(3, "CMP_BOUND", "            < b and c < d)")])
        tri_f.unlink()

        # (k) A line record whose operator has no such site on that line is stale.
        for name, text in (("a table operator", f"{mod_a}:4 GUARD_OFF\n"),
                           ("a --diff row of another text", f"SURVIVED {mod_a}:8 CMP_BOUND  if x <= OTHER:\n"),
                           ("a line past the end", f"SURVIVED {mod_a}:11 STMT_DEL  pass\n")):
            _, summ, got = routed(text)
            t(f"stale: {name}", got == [] and summ.get("stale") == 1)
        t("null control: --no-stale-check keeps it", len(routed(f"{mod_a}:4 GUARD_OFF\n", "--no-stale-check")[2]) == 1)
        t("null control: an operator no producer here draws cannot be judged stale",
          routed(f"{mod_a}:4 OTHER_OP\n")[2] == [(4, "OTHER_OP", "        y = 0")])
        t("a spec-mode survivor names no site, so it is refused", routed("SURVIVED ret_hi\n")[0] == 2)
        t("every operator either producer draws has a rank",
          set(mutation_table.LISTED) | set(mutant_run.OPERATORS) <= set(KIND_RISK))

        # (l) The rendered brief, whole: rank, tie-breaks, merged fields, cut text and counts.
        long_src = "def h(v):\n    if v == " + "1" * 72 + ":\n        v = 0\n    if v == " + "1" * 71 + ":\n        v = 1\n    return v\n"
        mod_d = "custom_components/heatpump_optimizer/delta.py"
        (repo / mod_d).write_text(long_src, encoding="utf-8")
        (tmp / "old.json").write_text(json.dumps({
            g8["anchor"]: {"old": g8["old"], "owner": "debt:D3-s2", "since": "2026-12-12"},
            a_sites[(6, "GUARD_OFF")]["anchor"]: a_sites[(6, "GUARD_OFF")]["old"]}), encoding="utf-8")
        (tmp / "new.json").write_text(json.dumps({
            g8["anchor"]: {"old": g8["old"], "since": "2026-12-11"}}), encoding="utf-8")
        brief_f = tmp / "brief.txt"
        brief_f.write_text(f"  LIVES {mod_d}:4 GUARD_OFF\n  LIVES {mod_d}:2 GUARD_OFF\n" + diff8
                           + f"  LIVES {mod_a}:3 GUARD_OFF\n"
                           f"  SKIP  {mod_a}:10 RETURN_DEL  -- skip-budget\n", encoding="utf-8")
        rc, out, _ = _capture([str(brief_f), str(tmp / "old.json"), str(tmp / "new.json"), "--repo-root", str(repo)])
        want = f"""# Mutant Survivor Briefs (2 module(s), 6/6 survivor(s) shown)
Counts: deduped=2, unmeasured=1

## `{mod_a}` (4/4 shown)
- [P100 guard] `{mod_a}:8` `GUARD_OFF` | owner=`debt:D3-s2` | since=2026-12-11 | `if x < LIMIT:` | mutated to `if False:`
- [P100 guard] `{mod_a}:3` `GUARD_OFF` | `if x is None:`
- [P100 guard] `{mod_a}:6` `GUARD_OFF` | `if x and y:`
- [P85 boundary] `{mod_a}:8` `CMP_BOUND` | `if x < LIMIT:` | mutated to `if x <= LIMIT:`

## `{mod_d}` (2/2 shown)
- [P100 guard] `{mod_d}:2` `GUARD_OFF` | `if v == {"1" * 69}...`
- [P100 guard] `{mod_d}:4` `GUARD_OFF` | `if v == {"1" * 71}:`
"""
        t("the markdown brief is exactly this", rc == 0 and out == want)
        _, out, _ = _capture([str(brief_f), str(tmp / "old.json"), "--repo-root", str(repo), "--format", "json"])
        t("a merged survivor names each source once",
          json.loads(out)["briefs"][0]["survivors"][0]["sources"] == [str(brief_f), str(tmp / "old.json")])
        t("a text line holding an anchor is a survivor", routed(g8["anchor"] + "\n")[2] == [(8, "GUARD_OFF", line8)])
        t("KIND_RISK's order", sorted(KIND_RISK, key=lambda k: -KIND_RISK[k][0]) == [
            "LINE_REVERT", "GUARD_OFF", "EXCEPT_OFF", "WHILE_OFF", "BOOLOP", "CMP_BOUND", "CLAMP_DROP",
            "RAISE_DEL", "RETURN_DEL", "CALL_DEL", "STMT_DEL", "CONST", "CONST_SWAP"]
          and UNKNOWN_RISK[0] < KIND_RISK["CONST"][0])

        # (m) Every refusal: rc 2, nothing on stdout, and the reason named.
        def refused(argv: list[str], why: str) -> bool:
            rc, out, err = _capture([*argv, "--repo-root", str(repo)])
            return rc == 2 and out == "" and why in err

        t("a malformed line is named by file and line", refused([str(bad_f)], f"MALFORMED {bad_f}:2: garbage line here"))
        for name, text, why in (
                ("invalid JSON", "{", "invalid JSON"),
                ("a bad anchor key", '{"x": "y"}', "bad anchor key 'x'"),
                ("a non-object value", json.dumps({g8["anchor"]: 3}), "value must be a string, or an object"),
                ("a non-string owner", json.dumps({g8["anchor"]: {"owner": 3}}), "value must be a string, or an object")):
            bad_json.write_text(text, encoding="utf-8")
            t(f"refused: {name}", refused([str(bad_json)], why))
        for name, argv, why in (
                ("no input", [], "at least one INPUT"),
                ("--top 0", [str(empty_f), "--top", "0"], "--top must be >= 1"),
                ("an unreadable input", [str(tmp / "none")], "unreadable input"),
                ("an unreadable --changed-files", [str(empty_f), "--changed-files", str(tmp / "none")],
                 "unreadable --changed-files")):
            t(f"refused: {name}", refused(argv, why))
        t("null control: --top 1 is accepted, and cuts to one",
          len(routed(diff8, "--top", "1")[2]) == 1)

    # (f) Anchor producer contracts so silent format drift turns this self-test red.
    mt_src = (ROOT / "tests" / "mutation_table.py").read_text(encoding="utf-8")
    sl_src = (ROOT / "tools" / "audit" / "seat" / "survivor_list.py").read_text(encoding="utf-8")
    for label, cond in (
        ("mutation_table.py defines SURVIVOR_LINE", "SURVIVOR_LINE = re.compile(" in mt_src),
        ("mutation_table.py writes survivors.txt and survived.json",
         'survivors.txt' in mt_src and 'survived.json' in mt_src),
        ("survivor_list.py defines TRIAGED", "TRIAGED = re.compile(" in sl_src),
    ):
        t(label, cond)

    print(f"mutant_router self-test: {len(ran)} checks, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    return _run_cli(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
