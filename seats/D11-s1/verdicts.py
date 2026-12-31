#!/usr/bin/env python3
"""Metric: verdict lines (the statement that turns a computed red into a refusal) that can be removed so a red
input is ACCEPTED while the instrument's own CI control stays green; one count per instrument.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/verdicts.py [--with-controls] [CASE ...]
Hooks: tests/coverage_ratchet.py:main, tests/ci_ratchet.py:main, tests/cycle_lane.py:main,
  tools/ci/codescan_wait.py:run, tools/ci/prelude.py:main, tools/ci/ruleset_cutover.py:disable -- each driven with a red input.
Perturbation: replace the verdict's `if` test by a false one (refusals.py) -> outcome moves refused -> ACCEPTED;
  add a control that asserts the refusal -> `control` moves 0 -> 1 and accepted_and_green falls by one (down).
Null control: a green input through the unmodified instrument is accepted (null column).
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
`control` is this file's re-run of the instrument's own control with the verdict removed (--with-controls);
the wider drivers (tests/entities.py and others) are gate_controls.py's.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import contextlib, importlib.util, io, subprocess, sys
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C, refusals as R


def load(root, rel, name):
    for p in (root / rel).parent, root / "tests", root / "tests/hastub":
        sys.path.insert(0, str(p))
    sp = importlib.util.spec_from_file_location(name, root / rel); m = importlib.util.module_from_spec(sp); sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


def coverage(m, red):
    v = 1.0 if red else 100.0
    with mock.patch.object(m, "read_coverage", lambda p: (v, 1000, 990 if red else 0)), mock.patch.object(m, "read_module_percent", lambda p, n: v), \
         mock.patch.object(m, "module_percentages", lambda p: {"x.py": v}), mock.patch.object(sys, "argv", ["x", "--coverage", "x"]), \
         mock.patch.object(m, "load_budgets", lambda: dict(package_percent_floor=100.0, package_percent_ceiling=100.0, config_flow_percent_floor=100.0, module_percent_floor=95.0, pragmas=m.count_pragmas()[0])):
        return m.main()


def ci_ratchet(m, red):
    import json
    b = json.loads(m.BUDGETS.read_text())
    with mock.patch.object(m, "derive", lambda *a, **k: dict(b)), mock.patch.object(m, "compare", lambda b, d: (["  planted"], 1 if red else 0)):
        return m.main(["--metrics-dir", str(C.WORK)])


def cycle(m, red):
    with mock.patch.object(m, "run", lambda arm, rec: (10, 3 if red else 0, [])), mock.patch.object(sys, "argv", ["x"]):
        return m.main()


def codescan(m, red):
    with mock.patch.object(m, "source", lambda *a, **k: (dict(id=1, display_title="t", event="pull_request", head_branch="b"), [])), \
         mock.patch.object(m, "legs_uploaded", lambda *a: {}), mock.patch.object(m, "title_sha", lambda t: "a" * 40), mock.patch.object(m, "wait", lambda *a, **k: None), \
         mock.patch.object(m.alert_list, "bind", lambda *a: None), \
         mock.patch.object(m.alert_list, "reds", lambda *a: (False, "1 new alert at this head") if red else (True, "clean")):
        m.run(None, "o/r", 1, "5", "main", {}); return 0


def cutover(m, red):
    live = dict(name="main-protect-checks", enforcement="active", rules=[dict(type="required_status_checks")])
    state = dict(live=live)

    def gh(args, body=None):
        if not red: state["live"] = "OFF"      # the server applied the PUT; red: it answered 200 and changed nothing
        return 0, "{}"
    with mock.patch.multiple(m, save_rollback=lambda g, f: live, call=lambda g, a: state["live"], six=lambda x: x, same=lambda a, b: a == b, diff=lambda *a: "",
                             window_off=lambda r: "OFF", preconditions=lambda *a: [("x", True, "")], reds_at_head=lambda *a: (True, ""), main_ratchet_green=lambda g: (True, "")):
        return m.disable(gh, "/x", {}, "h", 1)


def prelude(m, red):
    ev = C.WORK / "event.json"; ev.write_text("{}")
    with mock.patch.object(m, "outputs", lambda *a, **k: ({"workset": ""}, "planted refusal" if red else "")), mock.patch.object(m, "context", lambda *a: {}), \
         mock.patch.object(m, "report", lambda *a: None):
        return m.main([], get=lambda *a, **k: None, env={"GITHUB_EVENT_PATH": str(ev), "GITHUB_EVENT_NAME": "pull_request"})


CASES = {  # instrument: (file, driver, predicate on the verdict's site, its own control)
    "coverage_ratchet": ("tests/coverage_ratchet.py", coverage, lambda s: s[2] == "failures", None),
    "ci_ratchet": ("tests/ci_ratchet.py", ci_ratchet, lambda s: s[2] == "grew", C.command("tests/ci_ratchet.py")),
    "cycle_lane": ("tests/cycle_lane.py", cycle, lambda s: s[2] == "bad", ["python3", "-B", "tests/cycle_lane.py", "--self-check"]),
    "prelude": ("tools/ci/prelude.py", prelude, lambda s: s[2] == "why", C.command("tools/ci/prelude.py")),
    "codescan_wait": ("tools/ci/codescan_wait.py", codescan, lambda s: s[2] == "not ok", C.command("tools/ci/codescan_wait.py")),
    "ruleset_cutover": ("tools/ci/ruleset_cutover.py", cutover, lambda s: s[2] == "not same(after, want)" and "DISABLE" in s[3], C.command("tools/ci/ruleset_cutover.py")),
}


def outcome(f, m, red):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = f(m, red)
        return "ACCEPTED" if not rc else "refused"
    except Exception as e:
        return "refused" if type(e).__name__ in ("Fail", "Refuse", "ApiError") else f"CRASH {type(e).__name__}: {e}"


def main():
    only = [a for a in sys.argv[1:] if a in CASES]; d = C.clone("v_" + "_".join(only or ["all"])); n = 0
    for k, (rel, drv, pick, ctl) in CASES.items():
        if only and k not in only:
            continue
        os.chdir(d); src = (d / rel).read_text(); s = [x for x in R.py_sites(src) if pick(x)]
        assert len(s) == 1, (k, len(s))
        m = load(d, rel, k + "_ok"); null, base = outcome(drv, m, False), outcome(drv, m, True)
        (d / rel).write_text(s[0][4])
        try:
            got = outcome(drv, load(d, rel, k + "_cut"), True); c = "none"
            if ctl and "--with-controls" in sys.argv:
                c = f"rc={C.run(d, ctl)[0]}"
        finally:
            (d / rel).write_text(src)
        hit = null == "ACCEPTED" and base == "refused" and got == "ACCEPTED" and c in ("none", "rc=0"); n += hit
        print(f"{k} {rel}:{s[0][0]} null={null} red={base} red,verdict-removed={got} control={c}")
    print(f"RESULT accepted_and_green={n} count\nRESULT verdicts={len(only or CASES)} count")
    print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])


if __name__ == "__main__":
    main()
