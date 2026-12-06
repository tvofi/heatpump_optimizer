#!/usr/bin/env python3
"""Which nightly lanes run tonight (owner order, tvofi 2026-12-05).

    python3 tools/ci/nightly_gate.py decide --record PATH --sha SHA \
        --ha VERSION [--forced] [--github-output PATH]
    python3 tools/ci/nightly_gate.py record --record PATH --out PATH \
        --sha SHA --ha VERSION --run RUN_ID --ran LANE...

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
  meets its input closure (`lane_paths`), or its last sha is unreadable or
  not an ancestor of this one; `nightly-ha (stable)` also runs when the HA
  version moved or could not be resolved. A path outside every closure runs
  no lane.

Fails open to running, never to skipping. `record` is called only by a run
whose lanes all concluded green or were skipped by this gate; it writes the
lanes that ran at this sha and run, and carries each skipped lane's last
green run forward, so a red night is never recorded and the next night
reruns what it did not prove.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANES_FILE = "tools/ci/nightly_lanes.json"

# The gate lanes, named as the jobs `tests/nightly_status.py` reads; the
# ledger's plan and push follow `mutation-ledger`.
LANES = ("mutation-nightly", "mutation-ledger", "slow",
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
    return {lane: lane_paths(lane, closures, cases, declared) for lane in LANES}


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
    r.add_argument("--ran", nargs="*", default=[])
    args = ap.parse_args(argv)
    record = read_json(args.record)
    if args.cmd == "record":
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(new_record(
            record, args.sha, args.ha, args.run, args.ran),
            indent=1, sort_keys=True) + "\n")
        print(f"NIGHTLY RECORD sha={args.sha} ha={args.ha or '-'} "
              f"ran={' '.join(args.ran) or '-'}")
        return 0
    # A forced night runs every lane, so it reads no lane table: the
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
