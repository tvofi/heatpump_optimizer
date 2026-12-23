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
ranks riskier sites (guards, branches, boundaries, clamps) first, and emits
at most `--top` (default 5) surviving mutants per owning module.

Exit codes:
  0  routed cleanly (including empty/clean input with 0 briefs)
  2  unreadable input, invalid arguments, or malformed line/JSON (fail closed)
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
import survivor_list  # noqa: E402  shared triaged-equivalent line grammar

DEFAULT_TOP = 5

# Severity/risk ordering: guards and branches first, then boundaries/clamps,
# control-flow deletions, constants, and any unknown operator last.
KIND_RISK: dict[str, tuple[int, str]] = {
    "GUARD_OFF": (100, "guard"),
    "EXCEPT_OFF": (95, "branch"),
    "WHILE_OFF": (92, "branch"),
    "BOOLOP": (90, "branch"),
    "CMP_BOUND": (85, "boundary"),
    "CLAMP_DROP": (80, "boundary"),
    "RAISE_DEL": (70, "control"),
    "RETURN_DEL": (60, "control"),
    "CALL_DEL": (55, "control"),
    "CONST": (40, "constant"),
}
UNKNOWN_RISK = (10, "other")

# Accepted input grammars (reusing mutation_table / survivor_list shapes).
_SURVIVOR_TXT_RE = re.compile(r"^([^\s:]+):(\d+) ([A-Z_]+)$")
_LIVES_RE = re.compile(r"^  LIVES ([^\s:]+):(\d+) ([A-Z_]+)(?:\s.*)?$")
_UNPINNED_LIVES_RE = re.compile(r"^  UNPINNED ([^\s:]+):(\d+) ([A-Z_]+) -- lives$")
_SURVIVED_DIFF_RE = re.compile(r"^SURVIVED ([^\s:]+):(\d+) ([A-Z_]+)(?:\s+(.*))?$")
_TRIAGED_DETAIL_RE = re.compile(r"^    ([^\s:]+):(\d+) ([A-Z_]+): .*\[triaged equivalent\]$")
_ANCHOR_KEY_RE = re.compile(
    r"^([^\s:]+\.py):([\w.<>]+) ([A-Z_]+) ([0-9a-f]{8}(?:#\d+)?)$"
)
_KNOWN_SKIP_RES = (
    re.compile(r"^  ok\s+\S+:\d+ \S+\s+-- killed\b"),
    re.compile(r"^  pinned\s+\S+:\d+ \S+\s+-- killed by "),
    re.compile(r"^  UNPINNED \S+:\d+ \S+\s+-- (?!lives$).+"),
    re.compile(r"^  \d+ survivor\(s\) of \d+ evaluated\b"),
    re.compile(r"^    \S+:\d+ [A-Z_]+: "),
    re.compile(r"^PIN KILLED: "),
    re.compile(r"^KILLED \S+"),
    re.compile(r"^SURVIVED NULL$"),
)


@dataclass
class MutantRecord:
    module: str
    kind: str
    key: str
    line: int | None = None
    anchor: str | None = None
    old: str | None = None
    owner: str | None = None
    since: str | None = None
    run: str | None = None
    head: str | None = None
    equivalent: bool = False
    sources: list[str] = field(default_factory=list)

    @property
    def risk(self) -> int:
        return KIND_RISK.get(self.kind, UNKNOWN_RISK)[0]

    @property
    def tier(self) -> str:
        return KIND_RISK.get(self.kind, UNKNOWN_RISK)[1]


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


def _add_source(rec: MutantRecord, source: str) -> None:
    if source and source not in rec.sources:
        rec.sources.append(source)


def parse_text(text: str, source: str) -> tuple[list[MutantRecord], set[str], list[str]]:
    """Parse survivors.txt, mutation_table text, or mutant_run --diff output.

    Returns (records, triaged_keys, malformed_messages).
    """
    records: list[MutantRecord] = []
    triaged_keys: set[str] = set()
    malformed: list[str] = []

    # Collect triaged equivalent site keys via survivor_list's shared regex.
    for site in survivor_list.TRIAGED.findall(text):
        triaged_keys.add(_norm_path(site))
    # Collect --pin-killed survivors via mutation_table's owner parser.
    pin_lives = {
        _norm_path(item.split(" ", 1)[0]) + " " + item.split(" ", 1)[1]
        for item in mutation_table.survivor_sites(text)
    }

    for lineno, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if m := _TRIAGED_DETAIL_RE.match(raw):
            mod, ln, kind = _norm_path(m.group(1)), int(m.group(2)), m.group(3)
            key = f"{mod}:{ln} {kind}"
            triaged_keys.add(f"{mod}:{ln}")
            records.append(MutantRecord(
                module=mod, kind=kind, key=key, line=ln, equivalent=True,
                sources=[source],
            ))
            continue
        if m := _SURVIVOR_TXT_RE.match(raw):
            mod, ln, kind = _norm_path(m.group(1)), int(m.group(2)), m.group(3)
            records.append(MutantRecord(
                module=mod, kind=kind, key=f"{mod}:{ln} {kind}", line=ln,
                sources=[source],
            ))
            continue
        if m := _UNPINNED_LIVES_RE.match(raw):
            mod, ln, kind = _norm_path(m.group(1)), int(m.group(2)), m.group(3)
            key = f"{mod}:{ln} {kind}"
            if key in pin_lives:
                records.append(MutantRecord(
                    module=mod, kind=kind, key=key, line=ln, sources=[source],
                ))
            continue
        if m := _LIVES_RE.match(raw):
            mod, ln, kind = _norm_path(m.group(1)), int(m.group(2)), m.group(3)
            records.append(MutantRecord(
                module=mod, kind=kind, key=f"{mod}:{ln} {kind}", line=ln,
                sources=[source],
            ))
            continue
        if m := _SURVIVED_DIFF_RE.match(raw):
            mod, ln, kind = _norm_path(m.group(1)), int(m.group(2)), m.group(3)
            old = m.group(4).strip() if m.group(4) else None
            records.append(MutantRecord(
                module=mod, kind=kind, key=f"{mod}:{ln} {kind}", line=ln,
                old=old, sources=[source],
            ))
            continue
        if parsed := _parse_anchor(raw.strip()):
            mod, kind, anchor = parsed
            records.append(MutantRecord(
                module=mod, kind=kind, key=anchor, anchor=anchor,
                sources=[source],
            ))
            continue
        if any(rx.match(raw) for rx in _KNOWN_SKIP_RES):
            continue
        malformed.append(f"MALFORMED {source}:{lineno}: {raw}")

    return records, triaged_keys, malformed


def parse_json(text: str, source: str) -> tuple[list[MutantRecord], list[str]]:
    """Parse mutation_table survived.json or mutation_survivors.json."""
    try:
        data = json.loads(text)
    except ValueError as exc:
        return [], [f"MALFORMED {source}: invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return [], [f"MALFORMED {source}: expected JSON object keyed by anchor"]

    records: list[MutantRecord] = []
    malformed: list[str] = []
    for anchor, val in sorted(data.items()):
        parsed = _parse_anchor(str(anchor))
        if parsed is None:
            malformed.append(f"MALFORMED {source}: bad anchor key {anchor!r}")
            continue
        mod, kind, clean_anchor = parsed
        if isinstance(val, str):
            records.append(MutantRecord(
                module=mod, kind=kind, key=clean_anchor, anchor=clean_anchor,
                old=val, sources=[source],
            ))
        elif isinstance(val, dict):
            old = val.get("old")
            if old is not None and not isinstance(old, str):
                malformed.append(f"MALFORMED {source}: {anchor} has non-string 'old'")
                continue
            verdict = val.get("verdict")
            records.append(MutantRecord(
                module=mod, kind=kind, key=clean_anchor, anchor=clean_anchor,
                old=old,
                owner=val.get("owner") if isinstance(val.get("owner"), str) else None,
                since=val.get("since") if isinstance(val.get("since"), str) else None,
                run=str(val["run"]) if val.get("run") is not None else None,
                head=val.get("head") if isinstance(val.get("head"), str) else None,
                equivalent=(verdict == "equivalent"),
                sources=[source],
            ))
        else:
            malformed.append(f"MALFORMED {source}: {anchor} value must be string or object")
    return records, malformed


def load_ledger(ledger_dir: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    """Load (killed_by, survivor_triage) rows from ledger_dir."""
    out: dict[str, dict[str, dict]] = {"killed_by": {}, "survivor_triage": {}}
    if not ledger_dir.is_dir():
        return out["killed_by"], out["survivor_triage"]
    for name in ("killed_by", "survivor_triage"):
        sub = ledger_dir / name
        if not sub.is_dir():
            continue
        for p in sorted(sub.rglob("*.json")):
            try:
                entry = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(entry, dict) and isinstance(entry.get("anchor"), str):
                out[name][entry["anchor"]] = entry
    return out["killed_by"], out["survivor_triage"]


def _file_sites(path: Path, cache: dict[Path, tuple[list[str], dict[tuple[int, str], dict], dict[str, list[dict]]] | None]):
    if path in cache:
        return cache[path]
    if not path.is_file():
        cache[path] = None
        return None
    try:
        src = path.read_text(encoding="utf-8")
        lines = src.splitlines()
        sites = mutation_table.anchor_sites(
            src, list(mutation_table.candidates(path, mutation_table.LISTED, src))
        )
    except (OSError, UnicodeDecodeError, SyntaxError):
        cache[path] = None
        return None
    by_line_kind: dict[tuple[int, str], dict] = {}
    by_anchor: dict[str, list[dict]] = {}
    for s in sites:
        by_line_kind.setdefault((s["line"], s["kind"]), s)
        by_anchor.setdefault(s["anchor"], []).append(s)
    cache[path] = (lines, by_line_kind, by_anchor)
    return cache[path]


def _entry_matches(ledger_entry: dict | None, old: str | None) -> bool:
    if not isinstance(ledger_entry, dict):
        return False
    if old is None:
        return True
    return ledger_entry.get("old") == old


def _enrich_and_classify(
    rec: MutantRecord,
    repo_root: Path,
    killed_by: dict[str, dict],
    triage: dict[str, dict],
    triaged_sites: set[str],
    cache: dict,
    check_stale: bool,
) -> str:
    """Return 'keep', 'equivalent', or 'stale', enriching rec in place."""
    if rec.equivalent:
        return "equivalent"
    if rec.line is not None and f"{rec.module}:{rec.line}" in triaged_sites:
        return "equivalent"

    if check_stale:
        info = _file_sites(repo_root / rec.module, cache)
        if info is None:
            return "stale"
        lines, by_line_kind, by_anchor = info
        if rec.anchor is not None:
            matched = by_anchor.get(rec.anchor)
            if not matched:
                return "stale"
            if rec.old is not None and not any(s["old"] == rec.old for s in matched):
                return "stale"
            if rec.old is None:
                rec.old = matched[0]["old"]
            if rec.line is None:
                rec.line = matched[0]["line"]
        elif rec.line is not None:
            if not (1 <= rec.line <= len(lines)):
                return "stale"
            site = by_line_kind.get((rec.line, rec.kind))
            if site is not None:
                rec.anchor = site["anchor"]
                if rec.old is None:
                    rec.old = site["old"]
                elif rec.old != site["old"] and site["old"].strip() != rec.old.strip():
                    # diff-mode records carry the mutated line, not old; keep only
                    # when old line wasn't contradicted by JSON.
                    pass

    if rec.anchor is not None:
        t_entry = triage.get(rec.anchor)
        if t_entry and t_entry.get("verdict") == "equivalent" and _entry_matches(t_entry, rec.old):
            return "equivalent"
        if _entry_matches(killed_by.get(rec.anchor), rec.old):
            return "stale"
    return "keep"


def _merge_record(dst: MutantRecord, src: MutantRecord) -> None:
    if dst.line is None and src.line is not None:
        dst.line = src.line
    if dst.anchor is None and src.anchor is not None:
        dst.anchor = src.anchor
    if dst.old is None and src.old is not None:
        dst.old = src.old
    if dst.owner is None and src.owner is not None:
        dst.owner = src.owner
    if dst.since is None and src.since is not None:
        dst.since = src.since
    elif dst.since and src.since and src.since < dst.since:
        dst.since = src.since
    if dst.run is None and src.run is not None:
        dst.run = src.run
    if dst.head is None and src.head is not None:
        dst.head = src.head
    for s in src.sources:
        _add_source(dst, s)


def route(
    records: list[MutantRecord],
    triaged_sites: set[str],
    *,
    changed_files: set[str] | None = None,
    top: int = DEFAULT_TOP,
    repo_root: Path = ROOT,
    ledger_dir: Path | None = None,
    check_stale: bool = True,
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    """Deduplicate, filter, rank, and emit top-N briefs per owning module."""
    if top < 1:
        raise ValueError("--top must be >= 1")
    norm_changed = (
        {_norm_path(f) for f in changed_files if _norm_path(f)}
        if changed_files is not None else None
    )
    killed_by, triage = load_ledger(
        ledger_dir if ledger_dir is not None else repo_root / "tests" / "mutation_ledger"
    )
    cache: dict = {}
    counts = {
        "deduped": 0,
        "equivalent": 0,
        "stale": 0,
        "filtered_out": 0,
    }
    kept: dict[str, MutantRecord] = {}
    for rec in records:
        status = _enrich_and_classify(
            rec, repo_root, killed_by, triage, triaged_sites, cache, check_stale
        )
        if status == "equivalent":
            counts["equivalent"] += 1
            continue
        if status == "stale":
            counts["stale"] += 1
            continue
        if norm_changed is not None and rec.module not in norm_changed:
            counts["filtered_out"] += 1
            continue
        dedup_key = rec.anchor if rec.anchor is not None else rec.key
        if dedup_key in kept:
            _merge_record(kept[dedup_key], rec)
            counts["deduped"] += 1
        else:
            kept[dedup_key] = rec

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
                r.line if r.line is not None else 10**9,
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
                    "owner": r.owner,
                    "since": r.since,
                    "sources": list(r.sources),
                }
                for r in chosen
            ],
        })
    briefs.sort(key=lambda b: (-b["max_risk"], -b["total_survivors"], b["module"]))
    warn_list = list(warnings or [])
    return {
        "summary": {
            "modules": len(briefs),
            "active_survivors": len(kept),
            "emitted_survivors": emitted,
            "deduped": counts["deduped"],
            "equivalent": counts["equivalent"],
            "stale": counts["stale"],
            "filtered_out": counts["filtered_out"],
            "malformed": len(warn_list),
            "top_per_module": top,
        },
        "warnings": warn_list,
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
        f"{k}={s[k]}" for k in ("deduped", "equivalent", "stale", "filtered_out", "malformed")
        if s[k]
    ]
    if notes:
        lines.append("Counts: " + ", ".join(notes))
    if not result["briefs"]:
        return "\n".join(lines) + "\n"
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
            if item["old"]:
                snippet = item["old"].strip().replace("`", "'")
                if len(snippet) > 80:
                    snippet = snippet[:77] + "..."
                parts.append(f"`{snippet}`")
            lines.append(" | ".join(parts))
        if brief["omitted_survivors"]:
            lines.append(f"- ... {brief['omitted_survivors']} lower-ranked survivor(s) omitted")
    return "\n".join(lines) + "\n"


def _read_inputs(paths: list[str]) -> tuple[list[MutantRecord], set[str], list[str], str | None]:
    records: list[MutantRecord] = []
    triaged_sites: set[str] = set()
    malformed: list[str] = []
    for p in paths:
        try:
            if p == "-":
                text = sys.stdin.read()
                src_name = "<stdin>"
            else:
                path = Path(p)
                text = path.read_text(encoding="utf-8")
                src_name = p
        except (OSError, UnicodeDecodeError) as exc:
            return [], set(), [], f"mutant_router: unreadable input {p}: {exc}"
        stripped = text.lstrip()
        if p.endswith(".json") or stripped.startswith("{") or stripped.startswith("["):
            recs, bad = parse_json(text, src_name)
            records.extend(recs)
            malformed.extend(bad)
        else:
            recs, triaged, bad = parse_text(text, src_name)
            records.extend(recs)
            triaged_sites.update(triaged)
            malformed.extend(bad)
    return records, triaged_sites, malformed, None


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
    p = argparse.ArgumentParser(description=__doc__, add_help=True)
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
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2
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
    records, triaged, malformed, err = _read_inputs(args.inputs)
    if err:
        print(err, file=sys.stderr)
        return 2
    for msg in malformed:
        print(msg, file=sys.stderr)
    if malformed and not args.warn_malformed:
        print(
            f"mutant_router: refused {len(malformed)} malformed line(s) "
            "(pass --warn-malformed to emit briefs for valid rows anyway)",
            file=sys.stderr,
        )
        return 2
    repo_root = Path(args.repo_root)
    ledger_dir = Path(args.ledger_dir) if args.ledger_dir else None
    result = route(
        records,
        triaged,
        changed_files=changed,
        top=args.top,
        repo_root=repo_root,
        ledger_dir=ledger_dir,
        check_stale=not args.no_stale_check,
        warnings=malformed,
    )
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(render_markdown(result), end="")
    return 0


def _capture(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    try:
        sys.stdout, sys.stderr = out, err
        rc = _run_cli(argv)
    finally:
        sys.stdout, sys.stderr = old_out, old_err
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
                alpha_src, list(mutation_table.candidates(repo / mod_a, mutation_table.LISTED, alpha_src))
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
                  "new": "if False:", "verdict": "killed by x"}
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

        # (k) A line record whose operator has no such site on that line is stale.
        for name, text in (("a table operator", f"{mod_a}:4 GUARD_OFF\n"),
                           ("a --diff row of another text", f"SURVIVED {mod_a}:8 CMP_BOUND  if x <= OTHER:\n"),
                           ("a line past the end", f"SURVIVED {mod_a}:11 STMT_DEL  pass\n")):
            _, summ, got = routed(text)
            t(f"stale: {name}", got == [] and summ.get("stale") == 1)
        t("null control: --no-stale-check keeps it", len(routed(f"{mod_a}:4 GUARD_OFF\n", "--no-stale-check")[2]) == 1)
        t("a spec-mode survivor names no site, so it is refused", routed("SURVIVED ret_hi\n")[0] == 2)
        t("every operator either producer draws has a rank",
          set(mutation_table.LISTED) | set(mutant_run.OPERATORS) <= set(KIND_RISK))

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
