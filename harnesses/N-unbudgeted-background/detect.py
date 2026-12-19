#!/usr/bin/env python3
"""D14 detector, class N-unbudgeted-background (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-unbudgeted-background/detect.py --repo .

Property: every site in custom_components/ that submits a SOLVE to the
worker (a call of _await_optimize; a call of _await_off_loop/_await_process
whose job names optimize/solve/scratch; a call of
async_simulate with limited=False, which bypasses async_simulate's own
user_slot/limited_answer guard) is reached only through an in-flight guard
or a per-cycle budget. The main solve (an _await_optimize in the function
that calls solve_gate.begin_solve) is guarded by that in-flight guard; every
other (background) site needs a background guard on its path, and the main
solve's begin_solve upstream does NOT count for it (it bounds the main solve,
not how many background solves ride on it): admit_background (one background what-if per main solve),
user_slot (one user what-if in flight, newest wins), an `async with <..lock..>` or a `.locked()` test. A rate limit
(whatif.limited_answer) is not an in-flight guard: it bounds starts per
interval, not jobs in flight (R11 D9-s1-03).

A site is GUARDED when its enclosing function holds a guard, or when that
function has callers in the package and every caller is (recursively)
guarded. A site whose path reaches an entry point (no caller in the package:
a service handler, a button press, a listener, a background task) with no
guard is an INSTANCE: a burst of that entry stacks one worker job per call
behind/onto the scheduled solve with nothing bounding the count.
Every other _await_off_loop/_await_process site (model work: replays,
sysid, recovery estimate, sensor advisor, interval diagnosis,
reference_days) is a seam too; unguarded it prints `lead(model-work)` and is
not counted as an instance (the class is about solves).
Plain async_simulate(...) calls (limited left True) are guarded by
async_simulate's own guard and listed as `guarded(wrapper)`.
A submitter in LATCHED (named, with the reason) is `guarded(latch)`.
Calls inside nested functions/lambdas count for the enclosing function too.

Count's key: SEAM = each such submission call site (file:line); the call
graph is resolved by bare/attribute name over the package AST.
Static: RESULT thread_factor printed 1.0.
"""
import argparse
import ast
import os
import re
import sys

DIRECT = {"_await_optimize"}
OFFLOAD = {"_await_off_loop", "_await_process"}
SOLVE_JOB = re.compile(r"optimi|solve|scratch", re.I)
MAIN_GUARD = {"begin_solve", "absorb_request"}
BG_GUARD = {"admit_background", "user_slot"}
# A submitter bounded by a once-per-session latch the AST walk cannot see
# (entity availability, a latch tested by every caller): each entry names why.
LATCHED = {
    "_solver_smoke": "debug self-tests run once per collection: finalize's callers are gated on "
                     "collector.final (button available, debug_collect stop, the listener's early return)",
}
INFRA = {"_await_optimize", "_await_off_loop", "_await_process"}  # the sinks' own bodies are not seams


def callee_name(call):
    f = call.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def has_guard(fn, names=BG_GUARD):
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            name = callee_name(n)
            if name in names or name == "locked":
                return True
        if isinstance(n, ast.AsyncWith):
            for item in n.items:
                if "lock" in ast.unparse(item.context_expr).lower():
                    return True
    return False


def submission(call):
    """The kind of solve submission `call` is, or None."""
    name = callee_name(call)
    if name in DIRECT:
        return "optimize"
    if name in OFFLOAD and len(call.args) >= 2:
        job = ast.unparse(call.args[1])
        return ("solve:" if SOLVE_JOB.search(job) else "model:") + job
    if name == "async_simulate":
        lim = next((k.value for k in call.keywords if k.arg == "limited"), None)
        if isinstance(lim, ast.Constant) and lim.value is False:
            return "simulate(limited=False)"
        return "simulate(wrapper)"
    return None


def _entries_note(entries):
    """Name resolution over-approximates callers; print the count and the
    service/button/switch entries first (the user-burstable ones)."""
    es = sorted(set(entries))
    user = [e for e in es if any(t in e for t in ("services.py", "button.py", "switch.py"))]
    shown = (user + [e for e in es if e not in user])[:4]
    return f"unguarded entries={len(es)} e.g. " + ", ".join(shown)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, "custom_components")
    funcs = []
    for dp, _dn, fns in sorted(os.walk(root)):
        for f in sorted(fns):
            if f.endswith(".py"):
                p = os.path.join(dp, f)
                try:
                    tree = ast.parse(open(p, encoding="utf-8").read(), p)
                except SyntaxError as e:
                    print(f"PARSE-ERROR {p}: {e}", file=sys.stderr)
                    continue
                for n in ast.walk(tree):
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        funcs.append((os.path.relpath(p, args.repo), n))
    calls = {id(fn): {c for n in ast.walk(fn) if isinstance(n, ast.Call) and (c := callee_name(n))}
             for _r, fn in funcs}
    byid = {id(fn): (rel, fn) for rel, fn in funcs}
    callers = {}
    for c, names in calls.items():
        for nm in names:
            callers.setdefault(nm, set()).add(c)
    guard_of = {k: has_guard(fn) for k, (_r, fn) in byid.items()}

    def guarded(k):
        """BFS up the caller graph, stopping at guarded functions: (no unguarded
        entry reachable, the unguarded entry points reached)."""
        seen, todo, entries = {k}, [k], []
        while todo:
            cur = todo.pop()
            if guard_of[cur]:
                continue
            rel, fn = byid[cur]
            cs = [c for c in callers.get(fn.name, ()) if c != cur]
            if not cs:
                entries.append(f"{rel}:{fn.lineno} {fn.name}")
            for c in cs:
                if c not in seen:
                    seen.add(c)
                    todo.append(c)
        return (not entries, entries)

    seen_sites = set()
    rows = []
    for rel, fn in funcs:
        if fn.name in INFRA:
            continue
        for n in ast.walk(fn):
            if not isinstance(n, ast.Call):
                continue
            kind = submission(n)
            if kind is None or (rel, n.lineno, kind) in seen_sites:
                continue
            seen_sites.add((rel, n.lineno, kind))
            if kind == "simulate(wrapper)":
                rows.append((rel, n.lineno, fn.name, kind, "guarded(wrapper)", ""))
                continue
            if fn.name in LATCHED:
                rows.append((rel, n.lineno, fn.name, kind, "guarded(latch)", LATCHED[fn.name]))
                continue
            if has_guard(fn, MAIN_GUARD) and kind == "optimize":
                rows.append((rel, n.lineno, fn.name, kind, "guarded(main)", "the main solve, begin_solve in-flight guard"))
                continue
            ok, entries = guarded(id(fn))
            status = "guarded" if ok else ("instance" if not kind.startswith("model:") else "lead(model-work)")
            rows.append((rel, n.lineno, fn.name, kind, status,
                         "" if ok else _entries_note(entries)))
    seams = inst = 0
    for rel, line, name, kind, status, note in sorted(rows):
        seams += 1
        inst += status == "instance"
        print(f"SEAM {rel}:{line} {name} {kind} {status} {note}".rstrip())
    print("RESULT thread_factor=1.0")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
