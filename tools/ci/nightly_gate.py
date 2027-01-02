#!/usr/bin/env python3
"""Which nightly lanes run tonight (owner order, tvofi 2026-12-05).

    python3 tools/ci/nightly_gate.py decide --record PATH --sha SHA \
        --ha VERSION [--forced] [--github-output PATH]
    python3 tools/ci/nightly_gate.py record --record PATH --out PATH \
        --sha SHA --ha VERSION --run RUN_ID --decided true|false --ran LANE...

The nightly runs a lane only when something it can break on has moved since
the last green run of that lane. Two keys describe a night: origin/main's sha
and the Home Assistant release the `nightly-ha (stable)` arm's image resolves
to (`.github/actions/nightly-ha`, the one resolver). `decide` reads the last
green night's record and answers, per lane, run or skip:

* no record, an unreadable one, or `--forced` (a hand dispatch, or the gate
  switched off): every lane runs;
* the main sha AND the HA version both equal the record's: every lane skips
  (`NIGHTLY UNCHANGED`);
* otherwise a lane runs when `git diff --name-only <its last sha>..<sha>`
  meets its inputs (`all_paths`: the measured closures `lane_paths` reads,
  plus what the lane's own jobs read, derived by `job_reads`), or its last sha
  is unreadable or not an ancestor of this one. `nightly-ha (stable)` also runs when the HA
  version moved or could not be resolved. A path outside every closure runs
  no lane.

Fails open to running, never to skipping. `record` is called only by a run
whose lanes all concluded green or were skipped by this gate. It writes the
lanes that ran at this sha and run, and carries each skipped lane's last
green run forward, so a red night is never recorded and the next night
reruns what it did not prove.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANES_FILE = "tools/ci/nightly_lanes.json"
WORKFLOW = ".github/workflows/nightly.yml"

# The gate lanes, named as the jobs `tests/nightly_status.py` reads; the
# ledger's plan and push follow `mutation-ledger`.
LANES = ("mutation-nightly", "mutation-ledger", "slow", "setup-outcomes",
         "nightly-ha (stable)", "nightly-ha (floor)")
FOLLOWERS = {"mutation-ledger-plan": "mutation-ledger",
             "mutation-ledger-push": "mutation-ledger"}
HA_LANE = "nightly-ha (stable)"


def lane_paths(lane: str, closures: dict, case_closures: dict,
               declared: dict) -> tuple[set[str], list[str]]:
    """(exact paths, globs) a lane's run depends on.

    Measured where a closure exists: every script `declared` names for the
    lane contributes its tests/closures.json closure and every file its
    tests/case_closures.json header and cases index; a `drivers_of` glob takes
    every recorded script whose closure reaches it (the mutation drivers).
    The declared globs cover what has no measured closure, and `common` --
    this gate and the workflow -- reaches every lane.
    """
    spec = declared["lanes"][lane]
    table = closures.get("closures", {})
    scripts = set(spec.get("scripts", []))
    for pattern in spec.get("drivers_of", []):
        scripts |= {s for s, files in table.items()
                    if any(fnmatch.fnmatch(f, pattern) for f in files)}
    exact: set[str] = set()
    files = case_closures.get("files", [])
    for s in scripts:
        exact.add(s)
        exact.update(table.get(s, []))
        case = case_closures.get("scripts", {}).get(s)
        if case:
            idx = set(case.get("header", []))
            for span in case.get("spans", {}).values():
                idx.update(span if isinstance(span, list) else [])
            exact.update(files[i] for i in idx if isinstance(i, int)
                         and 0 <= i < len(files))
    return exact, [*declared.get("common", []), *spec.get("paths", [])]


# What a lane's own jobs read, derived (R11-CI-MUTATION-BUDGET review,
# 2026-12-06). A script a job runs with no measured closure (tests/replay.py,
# tests/rolling.py, tests/nightly_ha.py, tests/ha_floor.py,
# tests/mutation_table.py) read paths no declared glob named, such as
# tools/replay/export.py, so a move there ran no lane. The job's text names the
# scripts; each is followed through its imports, resolved on every directory a
# scanned file names (the way it extends sys.path), and its path literals, `/`
# chains folded. A literal naming a directory that holds only files
# (tests/replay, tools/replay) is read whole, as a glob, so a file added there
# runs the lane too. Over-reach runs a lane for nothing; under-reach is the
# defect, so every resolution errs wide.

_PATH_TOKEN = re.compile(r"[\w./*-]+")
_SYS_PATH = re.compile(r"sys\.path\.(?:append|insert)\((?:\s*0\s*,)?\s*[\"']([\w./-]+)[\"']")
_IMPORT = re.compile(r"\b(?:from|import)\s+([\w.]+)")
_PATH_CALLS = frozenset({"Path", "PurePath", "PurePosixPath", "open", "joinpath"})


def lane_jobs(lane: str) -> list[str]:
    """The workflow jobs a gate lane decides: its own (an HA arm's matrix
    job) and its followers."""
    return [lane.split(" (")[0], *(f for f, lead in FOLLOWERS.items() if lead == lane)]


def job_text(workflow: str, job: str) -> str:
    """One job's block of `workflow`, comment lines dropped."""
    m = re.search(rf"^  {re.escape(job)}:[ \t]*$", workflow, re.M)
    if not m:
        raise ValueError(f"{WORKFLOW} has no job {job!r}")
    end = re.search(r"^  [\w-]+:[ \t]*$", workflow[m.end():], re.M)
    return _uncommented(workflow[m.end(): m.end() + end.start() if end else len(workflow)])


def _uncommented(yml: str) -> str:
    return "\n".join(ln for ln in yml.splitlines() if not ln.lstrip().startswith("#"))


def tracked_files(root: Path = ROOT) -> set[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True,
                         text=True, check=True)
    return set(filter(None, out.stdout.split("\0")))


def _chain(node) -> list[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return _chain(node.left) + _chain(node.right)
    return []


def _literals(tree) -> tuple[list[str], list[tuple[str, int, list[str]]]]:
    """A module's path literals and imports. A path literal is a `/` chain
    (folded to one, `ROOT / "tests" / "x.json"` -> tests/x.json) or a constant
    handed to a path constructor or `open`; a constant handed to
    `import_module` or `__import__` is an import. A bare string elsewhere (a
    list of names, a message) is no read. One walk of the tree: the walk, not
    the parse, was most of the cost."""
    divs, lits, mods = [], [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            divs.append(n)
        elif isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) \
                and isinstance(n.args[0].value, str):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            if name in _PATH_CALLS:
                lits.append(n.args[0].value.strip().removeprefix("./").strip("/"))
            elif name in ("import_module", "__import__"):
                mods.append((n.args[0].value, 0, []))
        elif isinstance(n, ast.Import):
            mods += [(a.name, 0, []) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods.append((n.module or "", n.level, [a.name for a in n.names]))
    inner = {id(side) for n in divs for side in (n.left, n.right)}
    lits += ["/".join(x for x in (p.strip().strip("/") for p in _chain(n)) if x)
             for n in divs if id(n) not in inner]
    return [x for x in lits if x], mods


class TreeIndex:
    """One tree's derivation state, built once and shared by every lane: the
    tracked paths, every directory, the leaf directories, the files by base
    name, and each module's scan. The five lanes share most of their modules
    (custom_components, tests/hastub); scanning them once per lane was 654
    reads and parses of 151 files per `all_paths`."""

    def __init__(self, tracked: set[str], root: Path = ROOT):
        self.tracked, self.root = tracked, root
        self.scanned: dict[str, tuple[list, list]] = {}
        self.every_dir = {a for p in tracked for a in _ancestry(posixpath.dirname(p))}
        self.leaf = self.every_dir - {posixpath.dirname(d) for d in self.every_dir}
        self.by_name: dict[str, list[str]] = {}
        for p in tracked:
            self.by_name.setdefault(posixpath.basename(p), []).append(p)

    def scan(self, rel: str) -> tuple[list, list]:
        if rel not in self.scanned:
            self.scanned[rel] = _literals(ast.parse((self.root / rel).read_bytes()))
        return self.scanned[rel]


def _ancestry(d: str) -> list[str]:
    out = []
    while d:
        out.append(d)
        d = posixpath.dirname(d)
    return out


def _resolve(rel: str, scanned, roots: set[str], tracked: set[str]) -> list[str]:
    """The tracked modules `rel`'s imports reach."""
    out = []
    for name, level, names in scanned[1]:
        if level:
            base = posixpath.dirname(rel)
            for _ in range(level - 1):
                base = posixpath.dirname(base)
            bases = [base]
        else:
            bases = sorted(roots | {""})
        stem_parts = [x for x in name.split(".") if x]
        for base in bases:
            stem = "/".join(x for x in [base, *stem_parts] if x)
            out += [c for c in (f"{stem}.py", f"{stem}/__init__.py",
                                *(f"{stem}/{n}.py" for n in names)) if c in tracked]
    return out


def static_reads(starts, index: TreeIndex, measured: dict,
                 search=("tests/hastub",)) -> tuple[set[str], set[str]]:
    """(files, leaf directories) the scripts `starts` read, transitively.

    A script `measured` (tests/closures.json's table) records is its
    measured closure and is not scanned. Imports resolve on every directory any scanned file names (the script
    directories, `search`, and a literal naming a tracked directory), so a
    `sys.path` insert is followed whatever form it takes. A literal is read
    when it is a tracked path, the tail of one, or a file name in a
    directory the scanned files name."""
    tracked, every_dir, leaf, by_name = index.tracked, index.every_dir, index.leaf, index.by_name
    roots, parsed, files = set(search), {}, set()
    todo = {s for s in starts if s.endswith(".py") and s in tracked}
    while todo:  # to a fixpoint: a new root can resolve an earlier import
        for rel in todo & set(measured):
            files |= {rel, *measured[rel]}
            parsed[rel] = ([], [])
        for rel in todo - set(measured):
            parsed[rel] = index.scan(rel)
            roots.add(posixpath.dirname(rel))
            roots.update(lit for lit in parsed[rel][0] if lit in every_dir)
        todo = {m for rel, scanned in parsed.items()
                for m in _resolve(rel, scanned, roots, tracked)} - set(parsed)
    files, leaves = files | set(parsed), set()
    for lits, _ in parsed.values():
        for lit in lits:
            if lit in tracked:
                files.add(lit)
            elif lit in every_dir:
                leaves.update({lit} & leaf)
            elif "/" in lit:
                files.update(p for p in by_name.get(posixpath.basename(lit), ())
                             if p.endswith("/" + lit))
            else:
                files.update(p for p in (f"{d}/{lit}" if d else lit for d in roots | {""})
                             if p in tracked)
    return files, leaves


def job_reads(lane: str, index: TreeIndex, workflow: str | None = None,
              measured: dict | None = None) -> tuple[set[str], list[str]]:
    """(files, globs) the jobs `lane` decides read. That is every tracked path their
    text names, each local composite action they use, and every script among
    them (or imported from a directory an inline `sys.path` names) followed
    by `static_reads`, a measured script by its closure."""
    root, tracked = index.root, index.tracked
    if measured is None:
        measured = (read_json(root / "tests/closures.json") or {}).get("closures", {})
    flow = (root / WORKFLOW).read_text() if workflow is None else workflow
    text = "\n".join(job_text(flow, job) for job in lane_jobs(lane))
    for action in re.findall(r"uses:\s*\./(\.github/actions/[\w./-]+)", text):
        text += "\n" + _uncommented((root / action.rstrip("/") / "action.yml").read_text())
    named = {t.removeprefix("./").rstrip(".") for t in _PATH_TOKEN.findall(text)} & tracked
    for d in _SYS_PATH.findall(text):
        named |= {f"{d.strip('/')}/{m.replace('.', '/')}.py"
                  for m in _IMPORT.findall(text)} & tracked
    files, leaves = static_reads(sorted(named), index, measured)
    return named | files, sorted(f"{d}/*" for d in leaves)


def touches(changed: list[str], paths: tuple[set[str], list[str]]) -> list[str]:
    exact, globs = paths
    return [f for f in changed
            if f in exact or any(fnmatch.fnmatch(f, g) for g in globs)]


def valid_record(record) -> bool:
    return (isinstance(record, dict) and isinstance(record.get("sha"), str)
            and isinstance(record.get("lanes"), dict))


def decide(record: dict | None, sha: str, ha: str, changed, paths: dict,
           forced: bool = False) -> tuple[dict[str, tuple[bool, str]], bool]:
    """({lane: (run, reason)}, unchanged) for every gate lane.

    `changed(base)` is the paths main changed from `base` to `sha`, or None
    when `base` is no ancestor of `sha` or unreadable. `paths[lane]` is
    `lane_paths`' answer. Pure, so the null controls drive it directly.
    """
    if forced:
        return {lane: (True, "forced") for lane in LANES}, False
    if not valid_record(record):
        return {lane: (True, "no readable last-run record") for lane in LANES}, False
    if sha == record["sha"] and ha and ha == record.get("ha"):
        return {lane: (False, "unchanged") for lane in LANES}, True
    out: dict[str, tuple[bool, str]] = {}
    for lane in LANES:
        if lane == HA_LANE and (not ha or ha != record.get("ha")):
            out[lane] = (True, f"Home Assistant {record.get('ha') or '?'} -> "
                               f"{ha or 'unresolved'}")
            continue
        last = record["lanes"].get(lane)
        base = last.get("sha") if isinstance(last, dict) else None
        moved = changed(base) if isinstance(base, str) else None
        if moved is None:
            out[lane] = (True, "no green run recorded at an ancestor of this sha")
            continue
        hit = touches(moved, paths[lane])
        out[lane] = ((True, f"{len(hit)} input(s) changed, e.g. {hit[0]}")
                     if hit else (False, f"no input changed since {base[:10]}"))
    return out, False


def git_changed(base: str, sha: str, cwd: Path = ROOT):
    """`changed` for `decide`, from git; None off the ancestry line."""
    ok = subprocess.run(["git", "merge-base", "--is-ancestor", base, sha],
                        cwd=cwd, capture_output=True)
    if ok.returncode != 0:
        return None
    out = subprocess.run(["git", "diff", "--name-only", f"{base}..{sha}"],
                         cwd=cwd, capture_output=True, text=True)
    return out.stdout.split() if out.returncode == 0 else None


def read_json(path) -> dict | None:
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def all_paths(root: Path = ROOT, cases: dict | None = None) -> dict:
    """Every lane's paths from the tree's tables. `cases` replaces the
    tests/case_closures.json read: that table is on tests/closure.py's INERT
    list, so a gate script may not open it (#357's refusal)."""
    declared = json.loads((root / LANES_FILE).read_text())
    closures = read_json(root / "tests/closures.json") or {}
    if cases is None:
        cases = read_json(root / "tests/case_closures.json") or {}
    flow = (root / WORKFLOW).read_text()
    index = TreeIndex(tracked_files(root), root)
    out = {}
    for lane in LANES:
        exact, globs = lane_paths(lane, closures, cases, declared)
        files, leaves = job_reads(lane, index, flow, closures.get("closures", {}))
        out[lane] = (exact | files, [*globs, *leaves])
    return out


def outputs(decision: dict, record: dict | None, unchanged: bool,
            sha: str, ha: str) -> dict[str, str]:
    """The workflow's step outputs, and the skipped lanes' satisfying runs
    `tests/nightly_status.py` reads from the gate's notice."""
    run = {lane: decision[lane][0] for lane in LANES}
    run.update((f, run[lead]) for f, lead in FOLLOWERS.items())
    lanes = record.get("lanes", {}) if valid_record(record) else {}
    satisfied = {lane: lanes.get(lane if lane not in FOLLOWERS
                                 else FOLLOWERS[lane]) | {"job": lane}
                 for lane, go in run.items()
                 if not go and isinstance(lanes.get(
                     lane if lane not in FOLLOWERS else FOLLOWERS[lane]), dict)}
    images = [a for a, lane in (("floor", "nightly-ha (floor)"),
                                ("stable", HA_LANE)) if run[lane]]
    return {"mutation_nightly": str(run["mutation-nightly"]).lower(),
            "mutation_ledger": str(run["mutation-ledger"]).lower(),
            "slow": str(run["slow"]).lower(),
            "setup_outcomes": str(run["setup-outcomes"]).lower(),
            "ha": str(bool(images)).lower(),
            "ha_images": json.dumps(images),
            "unchanged": str(unchanged).lower(),
            "summary": (f"NIGHTLY UNCHANGED sha={sha} ha={ha}" if unchanged
                        else "NIGHTLY GATE " + " ".join(
                            f"{lane}={'run' if go else 'skip'}"
                            for lane, go in run.items())),
            "satisfied": json.dumps(satisfied, sort_keys=True)}


def new_record(old: dict | None, sha: str, ha: str, run_id: str,
               ran: list[str]) -> dict:
    """The record after a green night: every lane that ran now rests on this
    run; a skipped lane keeps its last green run. `ha` is recorded only when
    the stable arm ran, or was skipped as unchanged."""
    lanes = dict(old.get("lanes", {})) if valid_record(old) else {}
    for lane in ran:
        if lane in LANES:
            lanes[lane] = {"sha": sha, "run": str(run_id)}
    keep_ha = HA_LANE in ran or (valid_record(old) and old.get("ha") == ha)
    return {"sha": sha, "ha": ha if keep_ha else "", "lanes": lanes}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("decide")
    d.add_argument("--record", required=True)
    d.add_argument("--sha", required=True)
    d.add_argument("--ha", default="")
    d.add_argument("--forced", action="store_true")
    d.add_argument("--github-output")
    r = sub.add_parser("record")
    r.add_argument("--record", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--sha", required=True)
    r.add_argument("--ha", default="")
    r.add_argument("--run", required=True)
    r.add_argument("--decided", required=True, help="one lane's decision, as the gate job published it")
    r.add_argument("--ran", nargs="*", default=[])
    args = ap.parse_args(argv)
    record = read_json(args.record)
    if args.cmd == "record":
        # skipped lanes prove nothing unless this gate skipped them: with no decision, no lane's `if:` held (#5339)
        if args.decided not in ("true", "false"):
            print("NIGHTLY RECORD REFUSED: the gate published no decision, so its skipped lanes prove nothing", file=sys.stderr)
            return 1
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(new_record(
            record, args.sha, args.ha, args.run, args.ran),
            indent=1, sort_keys=True) + "\n")
        print(f"NIGHTLY RECORD sha={args.sha} ha={args.ha or '-'} "
              f"ran={' '.join(args.ran) or '-'}")
        return 0
    # A forced night runs every lane, so it reads no lane table. The
    # entities check runs this entry point forced, and the case table it
    # would open is INERT (tests/closure.py), which would put all of tests/
    # in that script's measured reach.
    decision, unchanged = decide(record, args.sha, args.ha,
                                 lambda base: git_changed(base, args.sha),
                                 {} if args.forced else all_paths(), args.forced)
    for lane, (go, why) in decision.items():
        print(f"  {lane}: {'RUN' if go else 'skip'} -- {why}")
    out = outputs(decision, record, unchanged, args.sha, args.ha)
    print(out["summary"])
    if args.github_output:
        with open(args.github_output, "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={v}\n" for k, v in out.items())
    return 0


if __name__ == "__main__":
    sys.exit(main())
