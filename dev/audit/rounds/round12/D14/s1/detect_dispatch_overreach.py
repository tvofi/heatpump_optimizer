#!/usr/bin/env python3
"""D14-s1 detector for N-dispatch-overreach (C11, C33, C53).

Metric: count of workflow_dispatch callers whose target workflow starts more
jobs than the caller's intended job(s) under the caller's dispatch inputs.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_dispatch_overreach.py
Expected: integer count (0 on clean fixture; increases under --perturb).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import re
import yaml


def _eval_if(expr: str | None, *, inputs: dict[str, str], ref: str = "refs/heads/main") -> bool:
    """Conservatively evaluate a GitHub Actions job `if:` under workflow_dispatch.

    Returns True when the job can run on workflow_dispatch with the given inputs
    (if an expression cannot be proven false, returns True to avoid false negatives).
    """
    if expr is None:
        return True
    s = str(expr).strip()
    if s.startswith("${{") and s.endswith("}}"):
        s = s[3:-2].strip()
    if s.lower() == "false":
        return False
    if s.lower() == "true":
        return True
    # Substitute common workflow_dispatch facts.
    s = re.sub(r"github\.event_name\s*==\s*'workflow_dispatch'", "True", s)
    s = re.sub(r"github\.event_name\s*!=\s*'workflow_dispatch'", "False", s)
    s = re.sub(r"github\.event_name\s*==\s*'[^']+'", "False", s)
    s = re.sub(r"github\.event_name\s*!=\s*'[^']+'", "True", s)
    s = re.sub(r"github\.ref\s*==\s*'refs/heads/main'", str(ref == "refs/heads/main"), s)
    s = re.sub(r"github\.ref\s*!=\s*'refs/heads/main'", str(ref != "refs/heads/main"), s)
    s = re.sub(r"always\(\)", "True", s)
    s = re.sub(r"success\(\)", "True", s)
    s = re.sub(r"!cancelled\(\)", "True", s)

    def _repl_input_eq(m: re.Match[str]) -> str:
        key, val = m.group(1), m.group(2)
        return str(inputs.get(key, "") == val)

    def _repl_input_ne(m: re.Match[str]) -> str:
        key, val = m.group(1), m.group(2)
        return str(inputs.get(key, "") != val)

    def _repl_contains(m: re.Match[str]) -> str:
        key, val = m.group(1), m.group(2)
        cur = inputs.get(key, "")
        return str(val in [x.strip() for x in cur.split(",") if x.strip()] or val in cur)

    s = re.sub(r"contains\((?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+),\s*'([^']*)'\)", _repl_contains, s)
    s = re.sub(r"(?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+)\s*==\s*'([^']*)'", _repl_input_eq, s)
    s = re.sub(r"(?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+)\s*!=\s*'([^']*)'", _repl_input_ne, s)
    s = re.sub(r"(?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+)\s*==\s*''", lambda m: str(inputs.get(m.group(1), "") == ""), s)
    s = re.sub(r"!\s*(?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+)", lambda m: str(not bool(inputs.get(m.group(1), ""))), s)
    s = re.sub(r"(?:github\.event\.)?inputs\.([a-zA-Z0-9_-]+)", lambda m: str(bool(inputs.get(m.group(1), ""))), s)
    # Normalize boolean operators only if safe.
    py_expr = s.replace("&&", " and ").replace("||", " or ")
    py_expr = re.sub(r"!(?!=)", " not ", py_expr)
    if re.fullmatch(r"[\s()TrueFalseandornot]+", py_expr):
        try:
            return bool(eval(py_expr, {"__builtins__": {}}, {}))  # noqa: S307
        except Exception:
            return True
    # Conservative fallback: if a sub-clause explicitly requires another event, handle top-level `and`.
    if " and " in py_expr:
        parts = py_expr.split(" and ")
        for p in parts:
            if p.strip() == "False":
                return False
    return True


def _workflow_jobs_on_dispatch(doc: dict, *, inputs: dict[str, str], ref: str = "refs/heads/main") -> tuple[list[str], list[str]]:
    """Return (all_jobs, started_jobs) under workflow_dispatch with inputs."""
    on = doc.get("on") or doc.get(True) or {}
    if isinstance(on, str):
        has_wd = on == "workflow_dispatch"
    elif isinstance(on, list):
        has_wd = "workflow_dispatch" in on
    elif isinstance(on, dict):
        has_wd = "workflow_dispatch" in on
    else:
        has_wd = False
    jobs = doc.get("jobs") or {}
    if not has_wd or not isinstance(jobs, dict):
        return (list(jobs.keys()) if isinstance(jobs, dict) else []), []
    # Merge workflow_dispatch default inputs when caller omits them.
    eff_inputs: dict[str, str] = {}
    if isinstance(on, dict) and isinstance(on.get("workflow_dispatch"), dict):
        wd_inputs = on["workflow_dispatch"].get("inputs") or {}
        if isinstance(wd_inputs, dict):
            for k, spec in wd_inputs.items():
                if isinstance(spec, dict) and "default" in spec and spec["default"] is not None:
                    eff_inputs[k] = str(spec["default"])
    eff_inputs.update(inputs)
    started = []
    for name, body in jobs.items():
        if not isinstance(body, dict):
            continue
        if _eval_if(body.get("if"), inputs=eff_inputs, ref=ref):
            started.append(name)
    return list(jobs.keys()), started


def _discover_callers(root: Path) -> list[dict]:
    """Enumerate production workflow_dispatch callers in tools/ (excluding selftests)."""
    callers: list[dict] = []
    # Explicit scan for POST .../actions/workflows/<file>/dispatches and gh workflow run.
    pat_api = re.compile(r"actions/workflows/([^\s'\"/]+\.yml|\{[^}]+\})/dispatches")
    pat_gh = re.compile(r"workflow[\"']?\s*,\s*[\"']?run[\"']?\s*,\s*[\"']([^\"']+\.yml)[\"']")
    for p in sorted((root / "tools").rglob("*")):
        if not p.is_file() or p.suffix not in (".py", ".sh"):
            continue
        if "selftest" in p.name:
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in pat_api.finditer(txt):
            ln = txt.count("\n", 0, m.start()) + 1
            wf = m.group(1)
            inputs: dict[str, str] = {}
            intended: str = "single_or_declared"
            if p.as_posix().endswith("tools/release/stamp.py"):
                wf = "nightly.yml"
                m_pay = re.search(r"RECORD_BEAT_PAYLOAD\s*=\s*(\{[^}]+\})", txt)
                if m_pay:
                    for km in re.finditer(r"\"([^\"]+)\"\s*:\s*\"([^\"]+)\"", m_pay.group(1)):
                        inputs[km.group(1)] = km.group(2)
                intended = "record-autofix"
            elif p.as_posix().endswith("tools/ci/sweep.py"):
                wf = "ci.yml"
                intended = "declared"
            callers.append({
                "file": p.relative_to(root).as_posix(),
                "line": ln,
                "workflow": wf,
                "inputs": inputs,
                "intended": intended,
            })
        for m in pat_gh.finditer(txt):
            ln = txt.count("\n", 0, m.start()) + 1
            callers.append({
                "file": p.relative_to(root).as_posix(),
                "line": ln,
                "workflow": m.group(1),
                "inputs": {},
                "intended": "declared",
            })
    # Also check known beat_jobs/merge_train/ci_probe dispatch sites.
    for rel, needle, wf in [
        ("tools/audit/seat/beat_jobs.py", "pages.yml", "pages.yml"),
        ("tools/audit/seat/merge_train.py", "workflow_dispatch", "ci.yml"),
        ("tools/pr/ci_probe.py", "dispatches", "ci.yml"),
    ]:
        fp = root / rel
        if fp.is_file():
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if needle in txt and not any(c["file"] == rel and c["workflow"] == wf for c in callers):
                ln = next((i for i, l in enumerate(txt.splitlines(), 1) if needle in l), 1)
                callers.append({
                    "file": rel,
                    "line": ln,
                    "workflow": wf,
                    "inputs": {},
                    "intended": "declared",
                    "note": "reference-check",
                })
    return callers


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", action="store_true", help="Run against clean synthetic fixture")
    ap.add_argument("--perturb", action="store_true", help="Drop job if: guard in memory to prove sensitivity")
    ap.add_argument("--w-file", help="Optional W.txt path to tag IN_W vs OUTSIDE_W")
    args = ap.parse_args()

    meter = _common.Meter()
    root = Path.cwd()
    w_set = _common.load_w_set(args.w_file)

    if args.clean:
        doc = {
            "on": {"workflow_dispatch": {"inputs": {"lanes": {"default": "beat"}}}},
            "jobs": {
                "record-autofix": {"if": "${{ github.event_name == 'workflow_dispatch' && inputs.lanes == 'beat' }}"},
                "mutation-nightly": {"if": "${{ github.event_name == 'schedule' || inputs.lanes == 'all' }}"},
            },
        }
        if args.perturb:
            doc["jobs"]["mutation-nightly"].pop("if")
        _, started = _workflow_jobs_on_dispatch(doc, inputs={"lanes": "beat"})
        overreach = max(0, len(started) - 1)
        m = meter.finish()
        _common.emit_results([
            ("callers_scanned", 1, "count"),
            ("overreach_count", overreach, "count"),
            ("started_jobs", len(started), "count"),
        ], m)
        return 0

    wf_dir = root / ".github" / "workflows"
    workflows: dict[str, dict] = {}
    for p in sorted(wf_dir.glob("*.yml")):
        workflows[p.name] = yaml.safe_load(p.read_text(encoding="utf-8")) or {}

    # Hook workflow loading with optional perturbation dropping guards on nightly.yml.
    if args.perturb and "nightly.yml" in workflows:
        jobs = workflows["nightly.yml"].get("jobs") or {}
        for jbody in jobs.values():
            if isinstance(jbody, dict) and "if" in jbody:
                jbody["if"] = "true"

    # Evaluate every workflow with default/empty workflow_dispatch inputs.
    wf_multi_job: list[str] = []
    for name, doc in sorted(workflows.items()):
        all_j, started = _workflow_jobs_on_dispatch(doc, inputs={})
        if len(started) > 1:
            wf_multi_job.append(f"{name}:{len(started)}/{len(all_j)}")
            rel = f".github/workflows/{name}"
            tag = ("IN_W" if rel in w_set else "OUTSIDE_W") if w_set is not None else "ALL"
            print(f"WORKFLOW {tag} {rel} default_dispatch_starts={len(started)}/{len(all_j)} jobs={','.join(started)}")

    callers = _discover_callers(root)
    overreach_callers = 0
    in_w_overreach = 0
    for c in callers:
        wf = c["workflow"]
        doc = workflows.get(wf)
        if not doc:
            print(f"CALLER {c['file']}:{c['line']} -> {wf} (missing/dynamic)")
            continue
        all_j, started = _workflow_jobs_on_dispatch(doc, inputs=c["inputs"])
        extra = [j for j in started if c["intended"] != "declared" and c["intended"] != "single_or_declared" and j != c["intended"]]
        if extra or (c["intended"] == "single_or_declared" and len(started) > 1):
            overreach_callers += 1
            wf_rel = f".github/workflows/{wf}"
            in_w = (c["file"] in w_set or wf_rel in w_set) if w_set is not None else False
            if in_w:
                in_w_overreach += 1
            tag = ("IN_W" if in_w else "OUTSIDE_W") if w_set is not None else "ALL"
            print(f"OVERREACH {tag} {c['file']}:{c['line']} -> {wf} inputs={c['inputs']} started={len(started)}/{len(all_j)} jobs={','.join(started)}")
        else:
            print(f"OK {c['file']}:{c['line']} -> {wf} inputs={c['inputs']} started={len(started)}/{len(all_j)} jobs={','.join(started)}")

    # Count total jobs started by callers (moves reliably when nightly.yml guards are dropped).
    total_started = 0
    for c in callers:
        doc = workflows.get(c["workflow"])
        if doc:
            _, st = _workflow_jobs_on_dispatch(doc, inputs=c["inputs"])
            total_started += len(st)

    m = meter.finish()
    metrics = [
        ("workflows_scanned", len(workflows), "count"),
        ("workflows_multi_job_default_dispatch", len(wf_multi_job), "count"),
        ("callers_scanned", len(callers), "count"),
        ("overreach_callers", overreach_callers, "count"),
        ("total_started_jobs_across_callers", total_started, "count"),
    ]
    if w_set is not None:
        metrics.append(("in_w_overreach_callers", in_w_overreach, "count"))
    _common.emit_results(metrics, m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
