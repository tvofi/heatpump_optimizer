#!/usr/bin/env python3
"""#817: a harness header's EXPECTED RESULT lines must match what it prints.

The headers are hand-maintained. Round 3's judge discarded sound instruments
because a header disagreed with the run. This script executes the cheap
harnesses that issue named and compares each EXPECTED RESULT to the printed
RESULT. Playwright and stress harnesses are not run here.

    PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py
"""
from __future__ import annotations

import ast
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "tests")

# Bound in main(), not at import: harness imports the Home Assistant stub,
# which needs voluptuous, and prepr.sh's step 6g imports this module for
# expected_from / printed_from alone, on the governance job's python3, which
# has none (#2853's instrument-self-tests red).
R = None

ROOT = Path(__file__).resolve().parents[1]
RESULT = re.compile(r"RESULT\s+([A-Za-z0-9_]+)=(\S+)")
SKIP = {"thread_factor", "load1", "swapins", "concurrent_stress_procs"}

# `_discover()` executes the three listed round-3 harnesses plus any harness
# carrying the `live-header` marker. Their printed numbers are compared
# against their EXPECTED RESULT lines. Frozen evidence headers without
# `live-header` are not executed. #951's qs_rules.py joins via that marker;
# its declared_mismatch line is the quality-scale register's drift alarm, and
# its two coverage-bearing rows are pinned by tests/entities.py against
# tests/coverage_budgets.json instead (they need a coverage payload).


def header_lines(path: Path) -> list[str]:
    """The harness header: every line before the first import / from that is
    not inside the opening docstring or comment block. The one reader of the
    header's extent; ``tools/audit/judge_batch.py`` takes its JUDGE-* lines
    from it rather than parsing the header a second way."""
    text = path.read_text()
    head = []
    in_doc = False
    for line in text.splitlines():
        if line.startswith('"""') or line.startswith("'''"):
            in_doc = not in_doc or line.count('"""') == 1 or line.count("'''") == 1
            if line.strip() in ('"""', "'''") and head:
                in_doc = False
            head.append(line)
            continue
        if in_doc or line.startswith("#") or line.startswith("//"):
            head.append(line)
            continue
        if line.startswith("import ") or line.startswith("from "):
            break
        head.append(line)
    return head


def expected_from(path: Path) -> dict[str, str]:
    found = {}
    for line in header_lines(path):
        for m in RESULT.finditer(line):
            if m.group(1) not in SKIP:
                found[m.group(1)] = m.group(2)
    return found


LIVE_HEADER_RE = re.compile(r"^(?:#\s*)?live-header:", re.MULTILINE)


def _live_candidates() -> list[Path]:
    return sorted(
        list((ROOT / "dev" / "audit" / "rounds").glob("round*/D*/*.py"))
        + list((ROOT / "dev" / "audit" / "harnesses").glob("*.py"))
    )


def _discover() -> tuple[str, ...]:
    # A harness header is executed only when the harness declares itself a
    # live instrument: a `live-header:` line in the header. The corpus holds
    # two kinds of harness and executing both was measured wrong (#987's
    # review found the drift; extending execution to every header found
    # 30-of-145 red on round 4 alone): finder harnesses are FROZEN EVIDENCE
    # -- their headers record the finding's baseline, so on a fixed main
    # they print the fixed numbers and a forced comparison reds on success
    # -- while a few instruments are MAINTAINED (their keepers re-record
    # the header as the tree moves: claims.py, the D6-03 doc probe). The
    # marker makes that convention executable: a seat that re-records a
    # header as part of a fix marks the harness live, and from then on the
    # gate notices the next drift itself.
    #
    # THE WHOLE FILE, NOT A WINDOW (#1148). This read used to be
    # `p.read_text()[:4000]`, and the marker is the LAST line of a header
    # that grows: claims.py -- the harness this comment names first --
    # declared `live-header` at byte 3501 on 2026-09-15's merge and at 5224
    # on 2026-09-17's, so the check silently stopped executing the one
    # instrument it was written for, on a commit that never touched the
    # marker. It went unnoticed for the same reason it is a defect: the
    # gate stayed GREEN, and a register drifted from its generator behind
    # it (nine rows at #1148's measurement). The window was also measured
    # to buy nothing -- 7.1 ms median reading whole files against 8.2 ms
    # capped, over the 214-file corpus, because the read dominates and the
    # slice only adds work.
    live = {
        "dev/audit/rounds/round3/D2/dst_window_factors.py",
        "dev/audit/rounds/round3/D2/window_size_sweep.py",
        "dev/audit/rounds/round3/D5/option_doc_coverage.py",
    }
    marked = tuple(
        sorted(
            str(p.relative_to(ROOT))
            for p in _live_candidates()
            if p.name != "__init__.py"
            and LIVE_HEADER_RE.search(p.read_text())
            and p.relative_to(ROOT).as_posix() not in live
        )
    )
    return tuple(sorted(live)) + marked


# The directories the executed harnesses WRITE into. A generator whose output
# disagrees with what is committed is a stale register BY CONSTRUCTION, and this
# is the arm that catches it (#1148): regenerating the D6 register moves nine
# rows, and C125's `36 selects` moves NO header aggregate, so the header
# comparison in main() cannot see it -- the RCA that proposed this arm measured
# exactly that instance. One `git status` over the generators' own output is
# the whole check; no per-generator wiring, no threshold.
#
# NOT the whole tree. This script is `run_always`, so it runs in a seat's
# worktree, where uncommitted work is the ordinary state; a check that reds on
# every dirty tree is one a seat learns to route around -- and a seat that
# routes around this one loses the header comparison with it.
REGISTER_DIRS = ("dev/audit/rounds/round4/D6",)


def dirty_registers() -> tuple[bool, str]:
    """``(clean, detail)`` for the committed output of the executed harnesses."""
    p = subprocess.run(
        ["git", "status", "--porcelain", "--", *REGISTER_DIRS],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        # FAIL CLOSED. An unreadable status is not a pass: "I could not ask"
        # and "nothing here is dirty" leave the same empty stdout behind.
        return False, f"git status failed rc={p.returncode}: {p.stderr.strip()[-200:]}"
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    return (not lines), "clean" if not lines else "uncommitted: " + "; ".join(lines)


def declared_live() -> list[str]:
    """Every harness in the corpus that declares ``live-header:`` on its own line.

    Written as an independent re-derivation of the corpus, deliberately not by
    calling the predicate ``_discover()`` uses: the discovery carried a 4000-byte
    window, and a file whose header grew past it left the executed set with the
    marker still in place and nothing reporting it (#1148 -- measured: the
    marker sat at byte 3501 on 2026-09-15's merge and at 5224 on 2026-09-17's,
    so the check silently stopped executing claims.py between the two, on a
    commit that never touched the marker).
    """
    pat = re.compile(r"^(?:#\s*)?live-header:", re.MULTILINE)
    paths = list((ROOT / "dev" / "audit" / "rounds").glob("round*/D*/*.py")) + list(
        (ROOT / "dev" / "audit" / "harnesses").glob("*.py")
    )
    return sorted(
        str(p.relative_to(ROOT))
        for p in paths
        if p.name != "__init__.py" and pat.search(p.read_text())
    )


def printed_from(stdout: str) -> dict[str, str]:
    found = {}
    for line in stdout.splitlines():
        m = RESULT.search(line)
        if m and m.group(1) not in SKIP:
            found[m.group(1)] = m.group(2)
    return found


# The hang bound is CPU seconds, not wall seconds (F10.11): the mutation lane's
# parallel pool stretched the frontier harness past a 240 s WALL bound without it
# doing any more work, and the TimeoutExpired "killed" the comment-only null
# control on #1808 twice. A harness blocked on I/O spends no CPU, so the wall cap
# bounds that one, below mutation_table.py's 1200 s per-driver timeout.
#
# A CPU second is not load-independent either: dev/audit/rounds/round4/D7/
# sysid_estimator_frontier.py costs 96.8 CPU-s serially on the CI runner (`slow`,
# run 37130986490) and was SIGXCPU'd at 240 inside mutation_table.py's --jobs 3
# pool (mutation-ledger, run 37108891698, BLAS pins in place) -- the same work
# billed at least 2.48x. So this script is EXCLUSIVE in that pool and is billed
# what run.sh's serial lane bills it, and each bound below is sized from that
# serial cost: about 5x the runner's figure for the frontier (whose cost is
# production sysid's), and a far lower cap for the children that cost seconds,
# so a spinning cheap harness dies in a minute, not in eight. Every bound stays
# under the wall cap, so a spinning child dies on CPU first. CPU_HEADROOM reds,
# with the figure, a harness whose ordinary work costs more than half its bound
# -- for the frontier 240 s, 2.48x its runner cost -- on the pull request that
# grows it, before the kernel kills one that prints nothing.
CPU_LIMIT_S = 60
CPU_LIMIT_OVERRIDES_S = {
    "dev/audit/rounds/round4/D7/sysid_estimator_frontier.py": 480,
}
WALL_LIMIT_S = 900
CPU_HEADROOM = 0.5
# The headroom is a cost on the reference host, so the runner's own probe (HPO_PROBE_S,
# tests/host_probe.py) scales it, as it scales gate_lock.py's wait. The cap is the slowest
# runner measured, 41.879 s against 3.14's 22.40 s (run 52749029538: 1.87). Under
# 1 / CPU_HEADROOM the kill bound, which never scales, still lies above the grade.
PROBE_FACTOR_CAP = 1.9
# closure.py's record() sets this to "1": the run is recorded, not graded (stress.py
# keys its timing verdicts on it too; closure.py's selftest pins both spellings).
RECORDING_ENV = "HPO_CLOSURE_RECORDING"


def headroom_s(bound: int, env, py: str | None = None) -> float:
    """CPU_HEADROOM of ``bound``, in this runner's CPU seconds. A missing or invalid
    probe, or one past host_probe's own maximum (no runner is that slow), widens nothing."""
    import host_probe
    factor = host_probe.runner_speed_factor(
        host_probe.env_probe_s(env), py, max_factor=float("inf"))
    if factor > host_probe.DEFAULT_MAX_SPEED_FACTOR:
        factor = 1.0
    return bound * CPU_HEADROOM * min(factor, PROBE_FACTOR_CAP)


def headroom_verdict(cpu: float, bound: int, env, py: str | None = None) -> tuple[bool, bool]:
    """``(graded, ok)`` for a harness's CPU cost against CPU_HEADROOM of its bound.

    A closure recording runs the harnesses under strace, which bills their CPU at a
    runner-dependent multiple (the frontier: 166 to 310 CPU-s on one head), and it
    grades nothing: it needs the run to finish so the closure is complete. So under
    RECORDING_ENV the headroom is not graded. The fast lane runs this script without
    the flag on every pull request and grades it there; the exit check and every
    RESULT comparison still run under the flag.
    """
    if env.get(RECORDING_ENV) == "1":
        return False, True
    return True, cpu <= headroom_s(bound, env, py)


# RLIMIT_CPU sums the CPU of every thread, so a BLAS pool of N threads spends the
# limit N times as fast as the work it does (#1872, after mutation-nightly run
# 37050037132 SIGXCPU'd the frontier). Every child runs single-threaded, here,
# whatever its caller's env or the workflow step says, so one place owns the pin.
# The pin alone did not hold the 240 s bound in the pool: see CPU_LIMIT_S.
BLAS_THREAD_PINS = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
}


def _children_cpu_s() -> float:
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return ru.ru_utime + ru.ru_stime


def run_bounded(cmd: list[str], env: dict[str, str], cpu_s: int, wall_s: int):
    """``(returncode, stdout, stderr, cpu_used_s)``; rc -9/-24 is the kernel's
    SIGKILL/SIGXCPU on the CPU limit, and a wall overrun returns rc 124 and says
    so on stderr. ``cpu_used_s`` is the reaped child's own CPU, killed or not."""
    env = {**env, **BLAS_THREAD_PINS}

    def limit() -> None:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 5))

    before = _children_cpu_s()
    try:
        p = subprocess.run(
            cmd, cwd=ROOT, env=env, shell=False, capture_output=True, text=True,
            timeout=wall_s, preexec_fn=limit,
        )
    except subprocess.TimeoutExpired:
        return 124, "", f"wall limit {wall_s}s exceeded", _children_cpu_s() - before
    return p.returncode, p.stdout, p.stderr, _children_cpu_s() - before


def run_harness(rel: str) -> str:
    env = dict(os.environ)
    env["PYTHONPATH"] = "tests/hastub:custom_components:tests"
    bound = CPU_LIMIT_OVERRIDES_S.get(rel, CPU_LIMIT_S)
    rc, stdout, stderr, cpu = run_bounded(
        [sys.executable, rel], env, bound, WALL_LIMIT_S
    )
    # A child the kernel kills on RLIMIT_CPU prints nothing of its own (run
    # 37108891698: `rc=-24 stderr=`), so the bound names itself and the CPU the
    # child had spent; every child's cost is printed, killed or not.
    print(f"  {rel}: cpu={cpu:.1f}s of the {bound}s bound")
    why = {-24: f"SIGXCPU: the {bound} CPU-s bound was spent",
           -9: f"SIGKILL: past the {bound} CPU-s bound's hard limit"}
    R.check(
        f"{rel} exits 0",
        rc == 0,
        f"rc={rc} {why.get(rc, '')} cpu={cpu:.1f}s stderr={stderr[-300:]}",
    )
    # The bound is a hang detector, so a harness doing its ordinary work must
    # sit far below it; this reds on the cost, with the number, before the
    # kernel kills on it without one.
    graded, ok = headroom_verdict(cpu, bound, os.environ)
    if not graded:
        print(f"  {rel}: headroom not graded under {RECORDING_ENV}=1 (a recording); "
              "the fast lane grades it")
    else:
        R.check(
            f"{rel} costs at most {CPU_HEADROOM:.0%} of its CPU bound",
            ok,
            f"cpu={cpu:.1f}s against {headroom_s(bound, os.environ):.0f}s ({CPU_HEADROOM:.0%} of its "
            f"{bound}s bound at this runner's speed, HPO_PROBE_S={os.environ.get('HPO_PROBE_S')})",
        )
    return stdout


def _fn_text(text: str, name: str) -> str | None:
    """The source of a top-level ``def name`` or of a JS/sh function, or None."""
    if name == "repo_root" and "def repo_root(start):" in text:
        import ast
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(text)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "repo_root":
                return ast.get_source_segment(text, node)
    if name == "repoRoot" and "async function repoRoot(start)" in text:
        lines = text[text.index("async function repoRoot(start)"):].splitlines()
        out = []
        for line in lines:
            out.append(line)
            if line == "}":
                break
        return "\n".join(out)
    if name == "repo_root_sh" and "repo_root() {" in text:
        lines = text[text.index("repo_root() {"):].splitlines()
        out, depth = [], 0
        for line in lines:
            out.append(line)
            depth += line.count("{") - line.count("}")
            if depth == 0 and len(out) > 1:
                break
        return "\n".join(out)
    return None


def _scope_paths() -> list[Path]:
    """The RO-7 root-finder corpus, at the paths R9-RO-8 moved it to.

    ``judge_batch.py`` stayed under ``tools/audit/``. A scan of only the old
    homes returns no javascript or shell copy, and the check then passes on
    an empty set if the zero-count arm is dropped.
    """
    homes = []
    rounds = ROOT / "dev" / "audit" / "rounds"
    if rounds.is_dir():
        homes.extend(p for p in rounds.iterdir() if p.is_dir() and p.name.startswith("round"))
    homes.append(ROOT / "dev" / "audit" / "harnesses")
    homes.append(ROOT / "dev" / "audit" / "waves" / "w5-g5-195-coverage")
    found = []
    for p in homes:
        if not p.is_dir():
            continue
        found.extend(
            f for f in p.rglob("*")
            if f.is_file() and f.suffix in {".py", ".mjs", ".js", ".sh"}
            and "__pycache__" not in f.parts
        )
    found.append(ROOT / "tools" / "audit" / "judge_batch.py")
    return found


def depth_root_seams() -> list[str]:
    """Depth-counted repository roots still in the RO-7 scope.

    A seam is a fixed parent count from the script itself: ``parents[N]``,
    two or more ``dirname`` around ``__file__``, a ``dirname`` repeated in
    a ``range`` loop, an ``os.pardir`` repeat, or a ``join``/``resolve``
    whose arguments after the base are only ``..``. A join that then names
    a sibling directory is not a repository root and is not returned.
    """
    import re
    root_name = re.compile(
        r"^(?:ROOT|REPO|_REPO|_ROOT|REPO_ROOT|OWN_ROOT|root|repo)\s*=")
    seams = []
    for path in _scope_paths():
        rel = path.relative_to(ROOT).as_posix()
        try:
            lines = path.read_text().splitlines()
        except UnicodeError:
            continue
        for n, line in enumerate(lines, 1):
            s = line.strip()
            if not s or s.startswith(("#", "//", "*", "/*")):
                continue
            hit = False
            if ".parents[" in s and (
                root_name.match(s)
                or re.search(r"\b(?:HERE|SEAT|_HERE)\.parents\[", s)):
                hit = True
            if re.search(r"(?:os\.path\.dirname\(\s*){2,}os\.path\.abspath\(\s*__file__", s):
                hit = True
            if "*[os.pardir]" in s or re.search(r"os\.pardir\s*\*\s*[2-9]", s):
                hit = True
            if n < len(lines) and re.match(
                    r"for\s+\w+\s+in\s+range\(([2-9]|\d{2,})\)\s*:", s):
                nxt = lines[n].strip()
                if re.match(r"(\w+)\s*=\s*os\.path\.dirname\(\s*\1\s*\)", nxt):
                    hit = True
            if 'dirname "$0")/..' in s:
                hit = True
            m = re.search(r"(?:resolve|join)\((.*)\)", s)
            if m:
                args = [a.strip().strip(",").strip() for a in m.group(1).split(",")]
                dots = {'".."', "'..'"}
                if len(args) >= 3 and all(a in dots for a in args[1:]):
                    hit = True
            if hit:
                seams.append(f"{rel}:{n}: {s[:160]}")
    return seams


def inline_scan() -> int:
    """Compare every inlined walk to the canonical copy, and list depth seams.

    Run as a child of ``check_repo_roots``. The audit hook does not follow
    children. The closures job's ``strace -f`` does, and files those opens
    under ``inert_reads``: the corpus stays INERT, and a Darwin re-record
    cannot see the child's opens, so that list is not rebuilt here.
    ``harness_headers`` is ``run_always``, so the child still runs on every gate.
    """
    import ast

    helper = ROOT / "tools" / "audit" / "repo_root.py"
    canon_py = _fn_text(helper.read_text(), "repo_root")
    canon_js = _fn_text((ROOT / "tools/audit/repo_root.mjs").read_text(), "repoRoot")
    canon_sh = _fn_text((ROOT / "tools/audit/repo_root.sh").read_text(), "repo_root_sh")
    py_bad, js_bad, sh_bad = [], [], []
    py_n = js_n = sh_n = 0
    for path in _scope_paths():
        text = path.read_text(errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix == ".py" and "def repo_root(start):" in text:
            py_n += 1
            if _fn_text(text, "repo_root") != canon_py:
                py_bad.append(rel)
        if "async function repoRoot(start)" in text:
            js_n += 1
            if _fn_text(text, "repoRoot") != canon_js:
                js_bad.append(rel)
        if "repo_root() {" in text:
            sh_n += 1
            if _fn_text(text, "repo_root_sh") != canon_sh:
                sh_bad.append(rel)
    for path in _scope_paths():
        if path.suffix != ".sh":
            continue
        text = path.read_text(errors="replace")
        if "<<'PY'" not in text or "def repo_root(start):" not in text:
            continue
        heredoc_py = text.split("<<'PY'", 1)[1].split("\nPY", 1)[0]
        if _fn_text(heredoc_py, "repo_root") != canon_py:
            py_bad.append(path.relative_to(ROOT).as_posix() + ":heredoc")
    failed = False
    if py_bad or py_n == 0:
        print(f"FAIL python copies={py_n} differ={py_bad[:8]}")
        failed = True
    if js_bad or js_n == 0:
        print(f"FAIL javascript copies={js_n} differ={js_bad[:8]}")
        failed = True
    if sh_bad or sh_n == 0:
        print(f"FAIL shell copies={sh_n} differ={sh_bad[:8]}")
        failed = True
    seams = depth_root_seams()
    if seams:
        print("FAIL depth seams: " + "; ".join(seams[:12]))
        failed = True
    c_bad = contract_scan()
    if c_bad:
        print("FAIL harness contract: " + "; ".join(c_bad[:12]))
        failed = True
    tree = ast.parse(helper.read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "repo_root")
    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
    if len(returns) != 1:
        print(f"FAIL repo_root returns={len(returns)}")
        failed = True
    return 1 if failed else 0


# #4634 (dev/audit/README.md "The harness contract"): every Python harness under
# dev/audit/harnesses/ and dev/audit/rounds/round*/ sets all five BLAS/thread
# pins to "1" via setdefault before any numeric or production import, and every
# script measuring CPU time or memory emits RESULT lines including thread_factor.
# Frozen baseline files that predated this check are grandfathered per exact
# defect key in LEGACY_CONTRACT_EXEMPT. Fixing or removing a file without
# dropping its entry fails (stale exemption refusal), and no new file or new
# defect class on an old file is exempted.
THREAD_PINS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
)
NUMERIC_MODULES = frozenset({
    "numpy", "scipy", "heatpump_optimizer", "custom_components",
    "harness", "golden", "stress", "optimality", "profiles",
    "backtest", "rolling",
})
TIMING_ATTRS = frozenset({
    "process_time", "perf_counter", "tracemalloc", "ru_maxrss",
    "process_time_ns", "perf_counter_ns",
})
_CONTRACT_PREFILTER = re.compile(
    r"\b(?:" + "|".join(sorted(NUMERIC_MODULES | TIMING_ATTRS)) + r")\b"
)
LEGACY_CONTRACT_EXEMPT: dict[str, tuple[str, ...]] = {
    'dev/audit/harnesses/boost_freeze_fold_walk.py': ('pin',),
    'dev/audit/harnesses/boost_press_tail_walk.py': ('pin',),
    'dev/audit/harnesses/ceiling_probe.py': ('pin',),
    'dev/audit/harnesses/climate_native_alias_realcore.py': ('pin',),
    'dev/audit/harnesses/codescan_1217_regex.py': ('thread_factor',),
    'dev/audit/harnesses/cop_dither_fabric.py': ('pin',),
    'dev/audit/harnesses/cop_duty_floor.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/d15_bundle_reads.py': ('pin',),
    'dev/audit/harnesses/d15_restart_gaps.py': ('pin',),
    'dev/audit/harnesses/d15_trace_budget.py': ('pin',),
    'dev/audit/harnesses/d1_s3_02_queued_apply.py': ('pin',),
    'dev/audit/harnesses/d907_kernel_band.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/dhw_approach_learned.py': ('pin',),
    'dev/audit/harnesses/dhw_duty_entity.py': ('pin',),
    'dev/audit/harnesses/dhw_echoed_mode.py': ('pin',),
    'dev/audit/harnesses/dhw_entry_from_stop.py': ('pin',),
    'dev/audit/harnesses/dhw_short_charge.py': ('pin',),
    'dev/audit/harnesses/draw_map_linearity.py': ('pin',),
    'dev/audit/harnesses/draw_map_rows.py': ('pin',),
    'dev/audit/harnesses/draw_map_sweep.py': ('pin',),
    'dev/audit/harnesses/draw_range_evidence.py': ('pin',),
    'dev/audit/harnesses/early_cutoff_closed_loop.py': ('pin',),
    'dev/audit/harnesses/ghcp_offset_record.py': ('pin',),
    'dev/audit/harnesses/j5_gil.py': ('thread_factor',),
    'dev/audit/harnesses/learner_inputs_swap.py': ('pin',),
    'dev/audit/harnesses/mode_legs.py': ('pin',),
    'dev/audit/harnesses/r10_2205_replay_cost_arms.py': ('pin',),
    'dev/audit/harnesses/r10_advisor_degree.py': ('pin',),
    'dev/audit/harnesses/r10_advisor_residue.py': ('pin',),
    'dev/audit/harnesses/r10_advisor_steady_bracket.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r10_advisor_steady_carrier.py': ('pin',),
    'dev/audit/harnesses/r10_advisor_steady_seams.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r10_away_presence_listener.py': ('pin',),
    'dev/audit/harnesses/r10_band_census.py': ('pin',),
    'dev/audit/harnesses/r10_buffer_store.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r10_channel_running_rule.py': ('pin',),
    'dev/audit/harnesses/r10_combi_tank.py': ('pin',),
    'dev/audit/harnesses/r10_configflow_pages.py': ('pin',),
    'dev/audit/harnesses/r10_cop_gate.py': ('pin',),
    'dev/audit/harnesses/r10_cop_gate_band.py': ('pin',),
    'dev/audit/harnesses/r10_cop_gate_slab.py': ('pin',),
    'dev/audit/harnesses/r10_cop_gate_top.py': ('pin',),
    'dev/audit/harnesses/r10_cop_gate_vent.py': ('pin',),
    'dev/audit/harnesses/r10_cop_partload.py': ('pin',),
    'dev/audit/harnesses/r10_cop_partload_equiv.py': ('pin',),
    'dev/audit/harnesses/r10_dead_rate_limit.py': ('pin',),
    'dev/audit/harnesses/r10_demand_overbook.py': ('pin',),
    'dev/audit/harnesses/r10_dhw_charge_settle_p90.py': ('pin',),
    'dev/audit/harnesses/r10_dhw_lift_law_grid.py': ('pin',),
    'dev/audit/harnesses/r10_dhw_start_hysteresis.py': ('pin',),
    'dev/audit/harnesses/r10_diag_ages_export.py': ('pin',),
    'dev/audit/harnesses/r10_disinfection_setpoint.py': ('pin',),
    'dev/audit/harnesses/r10_fahrenheit_setpoints.py': ('pin',),
    'dev/audit/harnesses/r10_i1_action_guards.py': ('pin',),
    'dev/audit/harnesses/r10_i1_solve_cpu_2x.py': ('thread_factor',),
    'dev/audit/harnesses/r10_learner_eta.py': ('pin',),
    'dev/audit/harnesses/r10_legionella_completion.py': ('pin',),
    'dev/audit/harnesses/r10_live_away_heating.py': ('pin',),
    'dev/audit/harnesses/r10_livestate_manual_plan_load.py': ('pin',),
    'dev/audit/harnesses/r10_livestate_restore_race.py': ('pin',),
    'dev/audit/harnesses/r10_min_power_floor.py': ('pin',),
    'dev/audit/harnesses/r10_month_last_window_billed.py': ('pin',),
    'dev/audit/harnesses/r10_night_folds_alternatives.py': ('pin',),
    'dev/audit/harnesses/r10_night_folds_learners.py': ('pin',),
    'dev/audit/harnesses/r10_partload_pricing.py': ('pin',),
    'dev/audit/harnesses/r10_partload_residue.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r10_ratio_anchor.py': ('pin',),
    'dev/audit/harnesses/r10_rca_cop_unmeasured.py': ('pin',),
    'dev/audit/harnesses/r10_rca_sav_estimate.py': ('pin',),
    'dev/audit/harnesses/r10_rca_setpoint_latch.py': ('pin',),
    'dev/audit/harnesses/r10_run_owner_probes.py': ('pin',),
    'dev/audit/harnesses/r10_sav_actuation_phase.py': ('pin',),
    'dev/audit/harnesses/r10_sav_baseline.py': ('pin',),
    'dev/audit/harnesses/r10_sav_held_capacity_census.py': ('pin',),
    'dev/audit/harnesses/r10_sav_held_install.py': ('pin',),
    'dev/audit/harnesses/r10_sav_null_settled.py': ('pin',),
    'dev/audit/harnesses/r10_sav_null_terms.py': ('pin',),
    'dev/audit/harnesses/r10_sav_residual_attribution.py': ('pin',),
    'dev/audit/harnesses/r10_sav_valuation_residue.py': ('pin',),
    'dev/audit/harnesses/r10_sav_volume.py': ('pin',),
    'dev/audit/harnesses/r10_sav_wood_reference.py': ('pin',),
    'dev/audit/harnesses/r10_savings_upgrade_month.py': ('pin',),
    'dev/audit/harnesses/r10_setpoint_boost.py': ('pin',),
    'dev/audit/harnesses/r10_setpoint_power.py': ('pin',),
    'dev/audit/harnesses/r10_solver_seed_or_stop.py': ('pin',),
    'dev/audit/harnesses/r10_store_load_leads.py': ('pin',),
    'dev/audit/harnesses/r10_store_races_census.py': ('pin',),
    'dev/audit/harnesses/r10_stress_intern_fill.py': ('thread_factor',),
    'dev/audit/harnesses/r10_trust_relative_bundle.py': ('pin',),
    'dev/audit/harnesses/r10_two_zone_hhl_inert.py': ('pin',),
    'dev/audit/harnesses/r10_vent_probe_companion.py': ('pin',),
    'dev/audit/harnesses/r10_vent_sun_transient.py': ('pin',),
    'dev/audit/harnesses/r10_water_setpoint_feedback.py': ('pin',),
    'dev/audit/harnesses/r10_weekday_range_twins.py': ('pin',),
    'dev/audit/harnesses/r11_actuation_lost_writes.py': ('pin',),
    'dev/audit/harnesses/r11_actuation_ported.py': ('pin',),
    'dev/audit/harnesses/r11_advisor_measures.py': ('pin',),
    'dev/audit/harnesses/r11_carry_d0_continuation_sweep.py': ('pin',),
    'dev/audit/harnesses/r11_cop_map.py': ('pin',),
    'dev/audit/harnesses/r11_cop_source.py': ('pin',),
    'dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py': ('pin',),
    'dev/audit/harnesses/r11_d0_solver_basins.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_d12_clamped_floor.py': ('pin',),
    'dev/audit/harnesses/r11_d12_idle_floor.py': ('pin',),
    'dev/audit/harnesses/r11_dhw_seeds_sweep.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py': ('pin',),
    'dev/audit/harnesses/r11_fabric_alpha_tie.py': ('pin',),
    'dev/audit/harnesses/r11_flow_meter_house_nsub.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_full_draw_lift.py': ('pin',),
    'dev/audit/harnesses/r11_honest_dhw_runs.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_honest_starts_runs.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py': ('pin',),
    'dev/audit/harnesses/r11_kernel_step_agree.py': ('pin',),
    'dev/audit/harnesses/r11_monthly_savings_sensor.py': ('pin',),
    'dev/audit/harnesses/r11_nightly_cold_rank_p2.py': ('pin',),
    'dev/audit/harnesses/r11_no_indoor_learners.py': ('pin',),
    'dev/audit/harnesses/r11_outside_3849_unlatched_price.py': ('pin',),
    'dev/audit/harnesses/r11_outside_hybrid_source.py': ('pin',),
    'dev/audit/harnesses/r11_outside_runs_residue.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/r11_owner_fault_latch.py': ('pin',),
    'dev/audit/harnesses/r11_owner_flow_meter_house.py': ('pin',),
    'dev/audit/harnesses/r11_owner_scenario_savings.py': ('pin',),
    'dev/audit/harnesses/r11_owner_step_kick.py': ('pin',),
    'dev/audit/harnesses/r11_owner_wood_cost_saving.py': ('pin',),
    'dev/audit/harnesses/r11_pickers_p3_slots.py': ('pin',),
    'dev/audit/harnesses/r11_recut_dhw_step0_residual.py': ('pin',),
    'dev/audit/harnesses/r11_seam_config_silent_prefill.py': ('pin',),
    'dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py': ('pin',),
    'dev/audit/harnesses/r11_seam_docs/d5s1_texts.py': ('pin',),
    'dev/audit/harnesses/r11_solve_cost_sweep.py': ('pin',),
    'dev/audit/harnesses/r11_sysid_measured_heat.py': ('pin',),
    'dev/audit/harnesses/r11_two_descent_arm_scan.py': ('pin',),
    'dev/audit/harnesses/r11_two_zone_slab.py': ('pin',),
    'dev/audit/harnesses/r11_wallclock_dst.py': ('pin',),
    'dev/audit/harnesses/r9_dbg2_selftest_price.py': ('pin',),
    'dev/audit/harnesses/r9_rc_blas_kernel_red_f21_p3.py': ('pin',),
    'dev/audit/harnesses/room_lift_solve.py': ('pin',),
    'dev/audit/harnesses/room_source_learned_coeff.py': ('pin',),
    'dev/audit/harnesses/sav_reasons_booking.py': ('pin',),
    'dev/audit/harnesses/scale_writer_seams.py': ('pin',),
    'dev/audit/harnesses/silent_peer_waits.py': ('pin',),
    'dev/audit/harnesses/solve_inputs_parity.py': ('pin',),
    'dev/audit/harnesses/start_counter_edges.py': ('pin',),
    'dev/audit/harnesses/sysid_told_keep.py': ('pin',),
    'dev/audit/harnesses/twozone_lower_carry.py': ('pin', 'thread_factor'),
    'dev/audit/harnesses/ux5_idle_codes.py': ('pin',),
    'dev/audit/harnesses/ux5_idle_codes_sites.py': ('pin',),
    'dev/audit/harnesses/wood_hp_tank_level.py': ('pin',),
    'dev/audit/harnesses/wood_plant.py': ('pin',),
    'dev/audit/rounds/round10/D1/v_m1_own.py': ('pin',),
    'dev/audit/rounds/round10/D1/v_s2_bound_own.py': ('pin',),
    'dev/audit/rounds/round10/D1/v_s2_price_own.py': ('pin',),
    'dev/audit/rounds/round10/D1/v_s2_weather_own.py': ('pin',),
    'dev/audit/rounds/round10/D1/v_s3_tibber_own.py': ('pin',),
    'dev/audit/rounds/round10/D12/verify-harness/s3_climate_sweep.py': ('pin',),
    'dev/audit/rounds/round10/D14/N-registry-leak/registry_leak.py': ('pin',),
    'dev/audit/rounds/round10/D14/log_flood/probe.py': ('pin',),
    'dev/audit/rounds/round10/D14/probe_n_no_expiry.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep/future_clamp_seams.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-N-confounded-learner/enumerate.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-N-shared-config/probe_away_restore.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-N-silent-zero/weather_probe.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-N-staleness/probe.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-P1/probe_spot_head.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-P2/probes_p2.py': ('pin',),
    'dev/audit/rounds/round10/D14/sweep-P8/p8_valve_probe.py': ('pin',),
    'dev/audit/rounds/round10/D14/verify/v2_p10.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round10/D15/s2/m6_monitor.py': ('pin',),
    'dev/audit/rounds/round10/D15/verify/cov.py': ('pin',),
    'dev/audit/rounds/round10/D15/verify/mine.py': ('pin',),
    'dev/audit/rounds/round10/D7/arch2-s5/wizard_widgets.py': ('pin',),
    'dev/audit/rounds/round10/D8/verify_indep_active_now.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-b/v2_s4_fabric.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-b/v2_s4_notifier_realha.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-s2/probe_coercion_reach.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-s2/probe_rerender.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-s2/probe_scrub_mixin.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-s6/cross.py': ('pin',),
    'dev/audit/rounds/round10/catchup/arch-s6/realha_climate.py': ('pin',),
    'dev/audit/rounds/round10/catchup/leads/l1_valve_unit.py': ('pin',),
    'dev/audit/rounds/round10/catchup/leads/l2_bounded_climate.py': ('pin',),
    'dev/audit/rounds/round10/catchup/leads/l3_restore_race.py': ('pin',),
    'dev/audit/rounds/round10/catchup/leads/l4_legionella_config.py': ('pin',),
    'dev/audit/rounds/round10/study-ident/collect_q1.py': ('pin',),
    'dev/audit/rounds/round11/D0/s2/analyse.py': ('pin',),
    'dev/audit/rounds/round11/D0/s3/d0s3_lib.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D1/s1/m1_lifecycle.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s1/m1_notready.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s1/m1_stop_midsolve.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s1/m4_race.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s2/boost_settle.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/clock_save.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/config_fuzz.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/consumers.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/d1s2_lib.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s2/hold_restore.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/off_restore_race.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/presence_dst.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/pv_stale.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/scratch/probe_cycle.py': ('thread_factor',),
    'dev/audit/rounds/round11/D1/s2/staleness_unread.py': ('pin',),
    'dev/audit/rounds/round11/D1/s2/upgrade_fuzz.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/axes_probe.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py': ('pin',),
    'dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py': ('pin',),
    'dev/audit/rounds/round11/D14/s3/name_sort.py': ('pin',),
    'dev/audit/rounds/round11/D14/s3/p8_currency.py': ('pin',),
    'dev/audit/rounds/round11/D14/s3/p8_surfaces.py': ('pin',),
    'dev/audit/rounds/round11/D14/s3/registry_reload.py': ('pin',),
    'dev/audit/rounds/round11/D14/s3/staleness_quiet.py': ('pin',),
    'dev/audit/rounds/round11/D15/s2/m5_enumerate.py': ('pin',),
    'dev/audit/rounds/round11/D17/s1/rig.py': ('thread_factor',),
    'dev/audit/rounds/round11/D17/s3/blueprints_e2e.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D17/s3/entities_e2e.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D17/s3/f01_run_optimization.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D17/s3/f02_two_zone_inert.py': ('thread_factor',),
    'dev/audit/rounds/round11/D17/s3/f03_restore_unevidenced.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D17/s3/services_e2e.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/D2/s1/_common.py': ('pin',),
    'dev/audit/rounds/round11/D2/s2/m2_capacity_envelope.py': ('pin',),
    'dev/audit/rounds/round11/D2/s2/m2_cop_laws.py': ('pin',),
    'dev/audit/rounds/round11/D2/s2/m2_priced_surface.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m3_objective.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m3_risk.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m3_savings.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m3_terminal.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m4_tariff.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_covariate.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_crosscov.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_drawrange.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_learners.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_powerest.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_sysid.py': ('pin',),
    'dev/audit/rounds/round11/D2/s3/m5_tankfall.py': ('pin',),
    'dev/audit/rounds/round11/D3/pins-actuation/port_probes.py': ('pin',),
    'dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/v2_worker.py': ('pin',),
    'dev/audit/rounds/round11/D6/s6/checks.py': ('pin',),
    'dev/audit/rounds/round11/D7/s2/enum_m2.py': ('pin',),
    'dev/audit/rounds/round11/D7/s2/enum_m3.py': ('pin',),
    'dev/audit/rounds/round11/D9/s1/d9s1lib.py': ('pin',),
    'dev/audit/rounds/round11/D9/s1/h_diagnose_refresh.py': ('thread_factor',),
    'dev/audit/rounds/round11/D9/s1/h_gil_hold.py': ('thread_factor',),
    'dev/audit/rounds/round11/D9/s1/h_sse_per_gradient.py': ('thread_factor',),
    'dev/audit/rounds/round11/D9/s1/h_whatif_backlog.py': ('thread_factor',),
    'dev/audit/rounds/round11/D9/s1/h_whatif_loop_block.py': ('thread_factor',),
    'dev/audit/rounds/round11/sweep/N-solve-recompute/harness/probe.py': ('pin',),
    'dev/audit/rounds/round11/sweep/N-staleness/harness/enumerate.py': ('pin',),
    'dev/audit/rounds/round11/sweep/N-staleness/harness/probe.py': ('pin',),
    # Split: fold_ledger.py reads a class id anywhere in a tests/ script as that class's
    # barrier arm, and this entry only exempts a file in the class's sweep directory.
    'dev/audit/rounds/round11/sweep/N-unbounded' '-retention/D14/retention/probe_price_days.py': ('pin',),
    'dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/probe_burst.py': ('thread_factor',),
    'dev/audit/rounds/round11/sweep/P1/D14/sweep-P1/p1_probes.py': ('pin',),
    'dev/audit/rounds/round11/sweep/P11/D14/sweep-P11/p11_probes.py': ('pin',),
    'dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py': ('pin',),
    'dev/audit/rounds/round11/sweep/P4/D14/sweep-P4/enumerate.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/sweep/P4/D14/sweep-P4/probe_offstart_sites.py': ('pin',),
    'dev/audit/rounds/round11/sweep/P5/D14/sweep-P5/enumerate.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round11/sweep/P5/D14/sweep-P5/probe_told.py': ('pin',),
    'dev/audit/rounds/round3/D0/arms_decomposition.py': ('pin',),
    'dev/audit/rounds/round3/D0/budget_slack.py': ('pin',),
    'dev/audit/rounds/round3/D0/coopt_gate.py': ('pin',),
    'dev/audit/rounds/round3/D0/dhw_relocate.py': ('pin',),
    'dev/audit/rounds/round3/D0/mpc_realised.py': ('pin',),
    'dev/audit/rounds/round3/D0/polish_race.py': ('pin',),
    'dev/audit/rounds/round3/D0/price_seed_race.py': ('pin',),
    'dev/audit/rounds/round3/D0/seed_race.py': ('pin',),
    'dev/audit/rounds/round3/D1/lifecycle_realloop.py': ('pin',),
    'dev/audit/rounds/round3/D1/stale_clock.py': ('pin',),
    'dev/audit/rounds/round3/D1/store_fuzz.py': ('pin',),
    'dev/audit/rounds/round3/D2/batch_parity.py': ('pin',),
    'dev/audit/rounds/round3/D2/cop_monotonicity.py': ('pin',),
    'dev/audit/rounds/round3/D2/cost_identity.py': ('pin',),
    'dev/audit/rounds/round3/D2/dst_window_factors.py': ('pin',),
    'dev/audit/rounds/round3/D2/sysid_bias.py': ('pin',),
    'dev/audit/rounds/round3/D2/thermal_identities.py': ('pin',),
    'dev/audit/rounds/round3/D2/window_size_sweep.py': ('pin',),
    'dev/audit/rounds/round3/D9/h1_solve_work.py': ('pin',),
    'dev/audit/rounds/round3/D9/h2_payload_bytes.py': ('pin',),
    'dev/audit/rounds/round3/D9/h3_memory.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round3/D9/h4_loop_thread.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round3/D9/h5_multistart_grid.py': ('pin',),
    'dev/audit/rounds/round4/D0/budget_knobs.py': ('pin',),
    'dev/audit/rounds/round4/D0/ftol_gap.py': ('pin',),
    'dev/audit/rounds/round4/D0/mpc_realised.py': ('pin',),
    'dev/audit/rounds/round4/D0/nonfindings.py': ('pin',),
    'dev/audit/rounds/round4/D0/outer_bound.py': ('pin',),
    'dev/audit/rounds/round4/D12/cells.py': ('pin',),
    'dev/audit/rounds/round4/D12/d12_own_01.py': ('pin',),
    'dev/audit/rounds/round4/D12/d12lib.py': ('thread_factor',),
    'dev/audit/rounds/round4/D12/services_cells.py': ('pin',),
    'dev/audit/rounds/round4/D12/units.py': ('pin',),
    'dev/audit/rounds/round4/D3/d3_own_common.py': ('thread_factor',),
    'dev/audit/rounds/round4/D7/_sentinel_run.py': ('pin',),
    'dev/audit/rounds/round4/D9/d9common.py': ('pin',),
    'dev/audit/rounds/round4/D9/h1_grad_cost.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/h2_cycle.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/h4_retained.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/h5_worker_footprint.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/h8_leak_attrib.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/h9_batch_cost_loop.py': ('thread_factor',),
    'dev/audit/rounds/round4/D9/verify3_h9_profile.py': ('thread_factor',),
    'dev/audit/rounds/round5/D1/seat-a/nonfinite_drill.py': ('pin',),
    'dev/audit/rounds/round5/D1/seat-a/store_fuzz.py': ('pin',),
    'dev/audit/rounds/round5/D2/seat-a/bounds_monotone.py': ('pin',),
    'dev/audit/rounds/round5/D2/seat-a/conservation.py': ('pin',),
    'dev/audit/rounds/round8/evidence/D1/s1_realloop.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/cycle_fence.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/gains_nan_probe.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/indoor_silence.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/manual_plan_expiry.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/runtime_params_restart.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/sentinel_temps.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/startup_clobber.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/stub_naive_clock.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/stub_store_codec.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/unload_coroutines.py': ('pin',),
    'dev/audit/rounds/round9/D1/leads/worker_spawn.py': ('pin',),
    'dev/audit/rounds/round9/D2/leads/dhw_sweep_outdoor.py': ('pin',),
    'dev/audit/rounds/round9/D5/leads/dataflow_comments.py': ('pin',),
    'dev/audit/rounds/round9/D8/s1/minpower.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/comfort_rowloop.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/dhw_loops.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/dhw_min_run.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/gil_hold.py': ('pin', 'thread_factor'),
    'dev/audit/rounds/round9/D9/s1/grad_steps.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/learner_payload.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/loop_action.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/scalar_objective.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/solves_per_cycle.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/sysid_loop.py': ('pin',),
    'dev/audit/rounds/round9/D9/s1/worker_rss.py': ('pin',),
    'dev/audit/rounds/round9/D9/s2/loop_work.py': ('thread_factor',),
    'dev/audit/rounds/round9/D9/s2/payload.py': ('thread_factor',),
    'dev/audit/rounds/round9/D9/s2/retained.py': ('thread_factor',),
    'dev/audit/rounds/round9/D9/s2/solves_per_cycle.py': ('thread_factor',),
    'dev/audit/rounds/round9/EG-B5/census_reach_planner.py': ('pin',),
    'dev/audit/rounds/round9/EG-B5/golden_hashes.py': ('pin',),
    'dev/audit/rounds/round9/F10/calls_allowance.py': ('pin',),
    'dev/audit/rounds/round9/F10/f10_6/equiv_probe.py': ('pin',),
    'dev/audit/rounds/round9/SW1/forced_off_equiv.py': ('pin',),
    'dev/audit/rounds/round9/SW1/quiet_survivor_equiv.py': ('pin',),
    'dev/audit/rounds/round9/rca/1747/b8_replan_blocked.py': ('pin',),
    'dev/audit/rounds/round9/rca/1747/rca_census_reach.py': ('pin',),
    'dev/audit/rounds/round9/rca/1747/rca_coil_trigger.py': ('pin',),
    'dev/audit/rounds/round9/rca/1747/rca_suite_reach.py': ('pin',),
}


def _contract_paths(base: Path) -> list[Path]:
    found: list[Path] = []
    harnesses = base / "dev" / "audit" / "harnesses"
    if harnesses.is_dir():
        found.extend(harnesses.rglob("*.py"))
    rounds = base / "dev" / "audit" / "rounds"
    if rounds.is_dir():
        for rnd in rounds.iterdir():
            if rnd.is_dir() and rnd.name.startswith("round"):
                found.extend(rnd.rglob("*.py"))
    return sorted(
        p for p in found
        if p.is_file() and "__pycache__" not in p.parts and p.name != "__init__.py"
    )


def _docstring_ids(tree) -> set[int]:
    import ast
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                ids.add(id(node.body[0].value))
    return ids


def _seq_strings(node, const_seqs: dict[str, list[str]]) -> list[str]:
    import ast
    if isinstance(node, (ast.Tuple, ast.List)):
        return [e.value for e in node.elts
                if isinstance(e, ast.Constant) and isinstance(e.value, str)]
    if isinstance(node, ast.Name) and node.id in const_seqs:
        return const_seqs[node.id]
    return []


def _scan_pin_stmt(stmt, pinned: set[str], const_seqs: dict[str, list[str]]) -> None:
    import ast
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
        ss = _seq_strings(stmt.value, const_seqs)
        if ss:
            const_seqs[stmt.targets[0].id] = ss
    elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
        fn = stmt.value.func
        args = stmt.value.args
        if (isinstance(fn, ast.Attribute) and fn.attr == "setdefault"
                and len(args) >= 2
                and isinstance(args[0], ast.Constant) and args[0].value in THREAD_PINS
                and isinstance(args[1], ast.Constant) and str(args[1].value) == "1"):
            pinned.add(args[0].value)
    elif isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name):
        ss = [s for s in _seq_strings(stmt.iter, const_seqs) if s in THREAD_PINS]
        if ss:
            for inner in stmt.body:
                if isinstance(inner, ast.Expr) and isinstance(inner.value, ast.Call):
                    fn = inner.value.func
                    args = inner.value.args
                    if (isinstance(fn, ast.Attribute) and fn.attr == "setdefault"
                            and len(args) >= 2
                            and isinstance(args[0], ast.Name) and args[0].id == stmt.target.id
                            and isinstance(args[1], ast.Constant) and str(args[1].value) == "1"):
                        pinned.update(ss)


def _numeric_mod_hits(node) -> list[str]:
    import ast
    if isinstance(node, ast.Import):
        return [a.name.split(".")[0] for a in node.names
                if a.name.split(".")[0] in NUMERIC_MODULES]
    if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
        head = node.module.split(".")[0]
        return [head] if head in NUMERIC_MODULES else []
    if isinstance(node, ast.Call):
        fn = node.func
        is_dyn = (
            (isinstance(fn, ast.Name) and fn.id in ("__import__", "import_module"))
            or (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
        )
        if is_dyn:
            arg0 = node.args[0] if node.args else next((kw.value for kw in node.keywords if kw.arg == "name"), None)
            if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                head = arg0.value.split(".")[0]
                if head in NUMERIC_MODULES:
                    return [head]
    return []


def _first_num_in_node(node) -> bool:
    import ast
    for sub in ast.walk(node):
        if _numeric_mod_hits(sub):
            return True
    return False


def _scan_stmts(stmts, pinned: set[str], const_seqs: dict[str, list[str]]) -> tuple[bool, bool]:
    import ast
    try_types: tuple[type, ...] = (ast.Try, ast.TryStar) if hasattr(ast, "TryStar") else (ast.Try,)
    for stmt in stmts:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(stmt, try_types):
            body_pinned, body_seqs = set(pinned), dict(const_seqs)
            found, bad = _scan_stmts(stmt.body, body_pinned, body_seqs)
            if bad:
                return True, True
            if not found:
                e_found, e_bad = _scan_stmts(stmt.orelse, body_pinned, body_seqs)
                if e_bad:
                    return True, True
                found = found or e_found
            for h in stmt.handlers:
                h_found, h_bad = _scan_stmts(h.body, set(pinned), dict(const_seqs))
                if h_bad:
                    return True, True
                found = found or h_found
            if stmt.finalbody:
                f_found, f_bad = _scan_stmts(stmt.finalbody, set(pinned), dict(const_seqs))
                if f_bad:
                    return True, True
                found = found or f_found
            if found:
                return True, False
            continue
        if isinstance(stmt, ast.If):
            if _first_num_in_node(stmt.test):
                return True, not (set(THREAD_PINS) <= pinned)
            t_found, t_bad = _scan_stmts(stmt.body, set(pinned), dict(const_seqs))
            if t_bad:
                return True, True
            e_found, e_bad = _scan_stmts(stmt.orelse, set(pinned), dict(const_seqs))
            if e_bad:
                return True, True
            if t_found or e_found:
                return True, False
            continue
        if isinstance(stmt, (ast.With, ast.AsyncWith)):
            if any(_first_num_in_node(item.context_expr) for item in stmt.items):
                return True, not (set(THREAD_PINS) <= pinned)
            w_found, w_bad = _scan_stmts(stmt.body, set(pinned), dict(const_seqs))
            if w_found or w_bad:
                return True, w_bad
            continue
        if isinstance(stmt, (ast.For, ast.AsyncFor)):
            if _first_num_in_node(stmt.iter):
                return True, not (set(THREAD_PINS) <= pinned)
            f_found, f_bad = _scan_stmts(stmt.body, set(pinned), dict(const_seqs))
            if f_bad:
                return True, True
            e_found, e_bad = _scan_stmts(stmt.orelse, set(pinned), dict(const_seqs))
            if e_bad:
                return True, True
            if f_found or e_found:
                return True, False
            _scan_pin_stmt(stmt, pinned, const_seqs)
            continue
        if isinstance(stmt, ast.While):
            if _first_num_in_node(stmt.test):
                return True, not (set(THREAD_PINS) <= pinned)
            w_found, w_bad = _scan_stmts(stmt.body, set(pinned), dict(const_seqs))
            if w_bad:
                return True, True
            e_found, e_bad = _scan_stmts(stmt.orelse, set(pinned), dict(const_seqs))
            if e_bad:
                return True, True
            if w_found or e_found:
                return True, False
            continue
        if hasattr(ast, "Match") and isinstance(stmt, ast.Match):
            if _first_num_in_node(stmt.subject):
                return True, not (set(THREAD_PINS) <= pinned)
            m_found = False
            for case in stmt.cases:
                if case.guard and _first_num_in_node(case.guard):
                    return True, not (set(THREAD_PINS) <= pinned)
                c_found, c_bad = _scan_stmts(case.body, set(pinned), dict(const_seqs))
                if c_bad:
                    return True, True
                m_found = m_found or c_found
            if m_found:
                return True, False
            continue
        if _first_num_in_node(stmt):
            return True, not (set(THREAD_PINS) <= pinned)
        _scan_pin_stmt(stmt, pinned, const_seqs)
    return False, False


def contract_defects(text: str) -> tuple[str, ...]:
    """Return sorted subset of ('pin', 'thread_factor', 'syntax') violated by Python harness source."""
    if not _CONTRACT_PREFILTER.search(text):
        return ()
    import ast
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(text)
    except SyntaxError:
        return ("syntax",)
    pinned: set[str] = set()
    const_seqs: dict[str, list[str]] = {}
    has_num, pin_bad = _scan_stmts(tree.body, pinned, const_seqs)
    if not has_num:
        for node in ast.walk(tree):
            if _numeric_mod_hits(node):
                if not set(THREAD_PINS) <= pinned:
                    pin_bad = True
                break
    has_timing = False
    for node in ast.walk(tree):
        if ((isinstance(node, ast.Name) and node.id in TIMING_ATTRS)
                or (isinstance(node, ast.Attribute) and node.attr in TIMING_ATTRS)
                or (isinstance(node, ast.Import)
                    and any(a.name.split(".")[0] == "tracemalloc" for a in node.names))
                or (isinstance(node, ast.ImportFrom)
                    and node.module and node.module.split(".")[0] == "tracemalloc")):
            has_timing = True
            break
    tf_bad = False
    if has_timing:
        docs = _docstring_ids(tree)
        strs = [
            n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
        ]
        if not (any("thread_factor" in s for s in strs)
                and any(re.search(r"RESULT\s", s) for s in strs)):
            tf_bad = True
    out = []
    if pin_bad:
        out.append("pin")
    if tf_bad:
        out.append("thread_factor")
    return tuple(out)


def contract_scan(paths: list[Path] | None = None,
                  exempt: dict[str, tuple[str, ...]] | None = None,
                  root: Path | None = None) -> list[str]:
    """Check thread-pin and timing thread_factor/RESULT obligations across Python harnesses."""
    base = root if root is not None else ROOT
    targets = _contract_paths(base) if paths is None else paths
    # A copy with no git holds only part of the corpus, so a file it lacks is not stale there.
    whole = paths is not None or (base / ".git").exists()
    allow = LEGACY_CONTRACT_EXEMPT if exempt is None else exempt
    bad: list[str] = []
    seen: set[str] = set()
    for path in targets:
        rel = path.relative_to(base).as_posix()
        seen.add(rel)
        text = path.read_text(encoding="utf-8", errors="replace")
        cur = set(contract_defects(text))
        allowed = set(allow.get(rel, ()))
        extra = sorted(cur - allowed)
        stale = sorted(allowed - cur)
        if extra:
            bad.append(f"{rel}: unexempted {extra}")
        if stale:
            bad.append(f"{rel}: stale exemption {stale}")
    if whole:
        for rel in sorted(set(allow) - seen):
            bad.append(f"{rel}: stale exemption (file missing)")
        if not targets:
            bad.append("empty corpus: no harness under dev/audit/harnesses or dev/audit/rounds")
    return bad


def check_repo_roots() -> None:
    """The production walk, imported.

    Called from ``main`` only. Importing this module (judge_batch does) must
    not open the helper, or that read would land in the importer's closure.
    The inline comparison opens the evidence corpus, so it runs in a child.
    """
    import importlib.util
    import tempfile

    helper = ROOT / "tools" / "audit" / "repo_root.py"
    spec = importlib.util.spec_from_file_location("hpo_repo_root", helper)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    try:
        found = mod.repo_root(Path(__file__))
    except RuntimeError as exc:
        found = exc
    R.check("repo_root finds the checkout that holds the manifest",
            found == ROOT, str(found))
    deeper = ROOT / "tools" / "audit" / "nested" / "round3" / "D5" / "x.py"
    try:
        deeper_found = mod.repo_root(deeper)
    except RuntimeError as exc:
        deeper_found = exc
    R.check("repo_root finds the checkout from one segment deeper",
            deeper_found == ROOT, str(deeper_found))
    with tempfile.TemporaryDirectory() as tmp:
        try:
            mod.repo_root(Path(tmp) / "a.py")
            refused = False
        except RuntimeError:
            refused = True
        R.check("repo_root refuses a directory with no manifest", refused, tmp)
    # run.sh exports PYTHONPATH=$PWD/tests/hastub and nothing else. This file
    # inserts "tests" itself before importing harness; a child does not inherit
    # that insertion, so the scan has to make the same insertion. Without it
    # the child raises ModuleNotFoundError: No module named 'harness_headers'
    # (fast 3.14 on 95880c58).
    proc = subprocess.run(
        [sys.executable, "-c",
         "import sys; sys.path.insert(0, 'tests'); "
         "import harness_headers; raise SystemExit(harness_headers.inline_scan())"],
        cwd=ROOT, env=os.environ, capture_output=True, text=True,
    )
    R.check("every inlined walk matches the canonical helper and no depth root remains",
            proc.returncode == 0, (proc.stdout + proc.stderr)[-400:])


def call_misfits(harness: str, functions: dict[str, dict[str, ast.arguments]]) -> list[str]:
    """The calls ``<module>.<function>(...)`` of a harness whose arguments the function no longer takes, or leaves one
    it needs out (#5419). ``functions`` is each module's top-level functions; a call with * or ** is not read."""
    tree = ast.parse(harness)
    names = {a.asname or a.name: a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names if a.name in functions}
    out = []
    for c in ast.walk(tree):
        if not (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and isinstance(c.func.value, ast.Name)
                and c.func.value.id in names) or any(isinstance(a, ast.Starred) for a in c.args) or any(k.arg is None for k in c.keywords):
            continue
        spec = functions[names[c.func.value.id]].get(c.func.attr)
        if spec is None:
            continue
        plain = [a.arg for a in (*spec.posonlyargs, *spec.args)]
        given = {*plain[:len(c.args)], *(k.arg for k in c.keywords)}
        owed = {*plain[:len(plain) - len(spec.defaults)], *(a.arg for a, d in zip(spec.kwonlyargs, spec.kw_defaults) if d is None)}
        taken = {*plain, *(a.arg for a in spec.kwonlyargs)}
        if owed - given or (len(c.args) > len(plain) and not spec.vararg) or (given - taken and not spec.kwarg):
            out.append(f"{c.lineno}: {names[c.func.value.id]}.{c.func.attr}")
    return out


def check_harness_calls() -> None:
    """Every harness's calls into tests/ against the functions as they stand."""
    texts = {p.name: p.read_text() for p in sorted((ROOT / "dev/audit/harnesses").glob("*.py"))}
    called = {m for s in texts.values() for m in re.findall(r"\b(\w+)\.\w+\(", s) + re.findall(r"^\s*import (\w+) as ", s, re.M)}
    functions = {p.stem: {f.name: f.args for f in ast.parse(p.read_text()).body if isinstance(f, ast.FunctionDef)}
                 for p in sorted((ROOT / "tests").glob("*.py")) if p.stem in called}
    found = {n: bad for n, s in texts.items() if any(f"import {m}" in s for m in functions) and (bad := call_misfits(s, functions))}
    R.check("every call a harness makes into a tests/ module fits that function's signature", not found, f"{found}")
    f = {"m": {"f": ast.parse("def f(a, b, c=1, *, d): pass").body[0].args}}
    plants = {"m.f(1, 2, d=3)": 0, "m.f(1, b=2, c=3, d=4)": 0, "m.f(*x)": 0, "m.g(1)": 0, "f(1)": 0,
              "m.f(1, d=3)": 1, "m.f(1, 2)": 1, "m.f(1, 2, 3, 4, d=5)": 1, "m.f(1, 2, d=3, e=4)": 1}
    got = {call: len(call_misfits(f"import m\n{call}\n", f)) for call in plants}
    R.check("a call that leaves an argument out, or hands one the function does not take, is named (null: the five that fit)",
            got == plants, f"{got}")


def main() -> int:
    global R
    from harness import Results

    R = Results("harness header EXPECTED vs RESULT (#817)")
    # Discovered here, not at import: tools/audit/judge_batch.py imports this
    # module for header_lines/expected_from, and a discovery at import would
    # put the whole harness corpus in every importer's measured closure.
    check_repo_roots()
    check_harness_calls()
    EXECUTE = _discover()
    declared = declared_live()
    R.check(
        "every harness declaring live-header anywhere in its file is executed",
        set(declared) <= set(EXECUTE),
        "declares the marker and is not executed: "
        + ", ".join(sorted(set(declared) - set(EXECUTE))),
    )
    R.check(
        "every per-harness CPU bound names an executed harness, under the wall cap",
        set(CPU_LIMIT_OVERRIDES_S) <= set(EXECUTE)
        and max([CPU_LIMIT_S, *CPU_LIMIT_OVERRIDES_S.values()]) < WALL_LIMIT_S,
        f"bounds={CPU_LIMIT_OVERRIDES_S!r} not executed: "
        f"{sorted(set(CPU_LIMIT_OVERRIDES_S) - set(EXECUTE))!r}",
    )
    for rel in EXECUTE:
        path = ROOT / rel
        R.check(f"{rel} exists", path.is_file(), rel)
        exp = expected_from(path)
        R.check(
            f"{rel} header names at least one EXPECTED RESULT",
            bool(exp),
            "header has no RESULT name=value the checker can execute",
        )
        out = run_harness(rel)
        got = printed_from(out)
        for name, want in exp.items():
            R.check(
                f"{rel} RESULT {name} matches header",
                got.get(name) == want,
                f"header={want!r} printed={got.get(name)!r}",
            )
    # The bound's own controls, seconds each: a child that idles past the CPU
    # limit is NOT killed (load cannot kill a harness that does no work), a
    # spinning child is, and an idle child past the wall cap reports 124.
    env = dict(os.environ)
    idle = [sys.executable, "-c", "import time; time.sleep(3)"]
    spin = [sys.executable, "-c", "while True: pass"]
    R.check("an idle child past the CPU limit is not killed by it",
            run_bounded(idle, env, 1, 30)[0] == 0, "load-independence lost")
    R.check("a spinning child is killed at the CPU limit",
            run_bounded(spin, env, 1, 30)[0] < 0, "hang detection lost")
    R.check("an idle child past the wall cap reports 124",
            run_bounded(idle, env, 30, 1)[0] == 124, "wall cap lost")
    # The children carry the BLAS thread pins whatever the caller's env says:
    # RLIMIT_CPU sums every thread, so an unpinned BLAS pool bills N threads'
    # CPU against the one limit (rc=-24 on the frontier harness, run 37050037132).
    names = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
    echo = [sys.executable, "-c",
            f"import os;print(*(os.environ.get(k, '') for k in {names!r}))"]
    rc, out, _, _ = run_bounded(echo, {**env, **dict.fromkeys(names, "8")}, 30, 30)
    R.check("a bounded child runs with every BLAS pool pinned to one thread",
            rc == 0 and out.split() == ["1", "1", "1"],
            f"rc={rc} OMP/OPENBLAS/MKL={out.split()!r}")
    import host_probe

    # The headroom is a GRADE, and a closure recording grades nothing (R10-FLY-SUITE-ENV-FLAKES):
    # under strace on a slow runner the frontier's CPU-s ran 260-310 against a 240 s headroom
    # (probe #2656 and #2657's closures jobs; 166 s on the same head's re-run), the recording
    # exited 1 and closures-autofix refused its repair. The fast lane grades it on every PR.
    rec = {RECORDING_ENV: "1"}
    R.check("a recorded run does not grade the CPU headroom (closure.py's flag)",
            headroom_verdict(300.0, 480, rec) == (False, True), str(headroom_verdict(300.0, 480, rec)))
    R.check("an unrecorded run past half its bound still fails the headroom (null control)",
            headroom_verdict(300.0, 480, {}) == (True, False), str(headroom_verdict(300.0, 480, {})))
    R.check("and an unrecorded run within it passes",
            headroom_verdict(100.0, 480, {}) == (True, True), str(headroom_verdict(100.0, 480, {})))
    # The grade reads the runner's speed, here under 3.14's reference whatever interpreter runs this.
    def probed(factor: float) -> dict[str, str]:
        return {host_probe.ENV_PROBE_S: str(factor * host_probe._probe_reference_s()["3.14"])}

    def on(factor: float, ref_cost: float) -> bool:
        """The verdict on a harness of ``ref_cost`` reference seconds, billed on a host ``factor`` slow."""
        return headroom_verdict(ref_cost * factor, 480, probed(factor), "3.14")[1]

    # 190 s: the frontier's reference cost on the fleet's dearest host class (run 52971666786).
    got = [(f, on(f, 190.0), on(f, 190.0 * 1.5)) for f in (1.0, 1.32, 1.84)]
    R.check("one harness passes on a fast and a slow runner, and at 1.5 times its cost fails on both",
            all(ok and not dear for _, ok, dear in got), str(got))
    odd = {raw: headroom_s(480, {host_probe.ENV_PROBE_S: raw}, "3.14")
           for raw in ("", "0", "-41", "nan", "inf", "fast", "1", "1000")}
    R.check("a missing, zero or absurd probe widens nothing",
            set(odd.values()) | {headroom_s(480, {})} == {240.0}, str(odd))
    most = headroom_s(480, probed(2.4), "3.14")
    R.check("the widening stops at the cap, under the bound the kernel kills at",
            most == 240.0 * PROBE_FACTOR_CAP < 480, f"{most}")
    clean, detail = dirty_registers()
    R.check(
        "the executed harnesses leave their committed output byte-identical",
        clean,
        detail,
    )
    # tests/harness.py anchors its sys.path and its translations read to its
    # own tree: imported from a foreign cwd it must still import and name the
    # catalogues (before the anchor it raised FileNotFoundError there).
    with tempfile.TemporaryDirectory() as decoy:
        # A decoy tree at the cwd holding a module of each name the harness's
        # importers take from either insert: a cwd-relative insert of either
        # half resolves the decoy's module instead of this tree's
        # (dev/audit/harnesses/learner_inputs_swap.py imports `profiles`
        # straight after `harness`).
        os.makedirs(os.path.join(decoy, "custom_components", "heatpump_optimizer"))
        os.makedirs(os.path.join(decoy, "tests"))
        for stub in (("custom_components", "heatpump_optimizer", "__init__.py"),
                     ("tests", "profiles.py")):
            with open(os.path.join(decoy, *stub), "w"):
                pass
        foreign = subprocess.run(
            [sys.executable, "-c",
             "import json, sys; sys.path.insert(0, sys.argv[1]); before = list(sys.path); "
             "import harness, heatpump_optimizer, profiles; "
             "added = sys.path[:len(sys.path) - len(before)]; "
             "print(json.dumps({'langs': len(harness.SHIPPED_LANGS), "
             "'package': heatpump_optimizer.__file__, 'profiles': profiles.__file__, "
             "'added': added, 'kept': sys.path[len(added):] == before}))",
             str(ROOT / "tests")],
            cwd=decoy, capture_output=True, text=True,
            env={**os.environ, "PYTHONPATH": str(ROOT / "tests" / "hastub")},
        )
    try:
        got = json.loads(foreign.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        got = {}
    detail = (foreign.stderr or foreign.stdout)[-200:]

    def own(path: object, sub: str) -> bool:
        return isinstance(path, str) and os.path.isabs(path) and \
            Path(path).resolve().is_relative_to(ROOT / sub)

    R.check("tests/harness.py from a foreign cwd finds its catalogues and its own tree's package",
            foreign.returncode == 0 and isinstance(got.get("langs"), int) and got["langs"] > 0
            and own(got.get("package"), "custom_components"), detail)
    R.check("tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds "
            "to its own tests/", own(got.get("profiles"), "tests"), detail)
    # Each insert pinned alone: exactly the two anchored paths, absolute, in
    # this tree, so neither half can go back to cwd-relative unnoticed.
    R.check("tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute",
            got.get("kept") is True
            and sorted(got.get("added") or []) == sorted([str(ROOT / "custom_components"), str(ROOT / "tests")])
            and all(os.path.isabs(a) for a in got.get("added") or []),
            f"added={got.get('added')!r} {detail}")
    # #4634 contract controls: planted defect, near-misses, valid forms, stale exemption.
    plant_src = "import time, numpy as np\nt0 = time.process_time()\nnp.linalg.svd([[1.0]])\n"
    miss_one = (
        "import os\n"
        + "".join(f'os.environ.setdefault("{k}", "1")\n' for k in THREAD_PINS[:-1])
        + "import numpy as np\n"
    )
    late_pin = (
        "import os, numpy as np\n"
        + "".join(f'os.environ.setdefault("{k}", "1")\n' for k in THREAD_PINS)
    )
    comment_tf = (
        "import os, time\n"
        "# RESULT thread_factor=1.0\n"
        "t = time.process_time()\n"
    )
    good_loop = (
        "import os\n"
        f"for _k in {THREAD_PINS!r}:\n"
        '    os.environ.setdefault(_k, "1")\n'
        "import time, numpy as np\n"
        "t = time.process_time()\n"
        'print(f"RESULT thread_factor=1.000 elapsed={t:.3f} s")\n'
    )
    good_ind = (
        "import os\n"
        + "".join(f'os.environ.setdefault("{k}", "1")\n' for k in THREAD_PINS)
        + "import numpy as np\n"
    )
    pure_helper = "import json\ndef load(p):\n    return json.load(open(p))\n"
    R.check("harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor",
            contract_defects(plant_src) == ("pin", "thread_factor"), repr(contract_defects(plant_src)))
    try_late = "try:\n    import numpy as np\nexcept ImportError:\n    pass\n" + good_ind
    try_pins_first = (
        "try:\n"
        "    import os\n"
        + "".join(f'    os.environ.setdefault("{k}", "1")\n' for k in THREAD_PINS)
        + "    import numpy as np\n"
        "except ImportError:\n"
        "    pass\n"
    )
    try_deferred = "try:\n    def _helper():\n        import numpy as np\n        return np\nexcept Exception:\n    pass\n" + good_ind.replace("import numpy as np\n", "")
    imp_late = "import importlib\nnp = importlib.import_module('numpy')\n" + good_ind
    imp_kw_late = "import importlib\nnp = importlib.import_module(name='numpy')\n" + good_ind
    dunder_kw_late = "np = __import__(name='numpy')\n" + good_ind
    loop_imp_before = f"import os\nfor _k in {THREAD_PINS!r}:\n    import numpy\n    os.environ.setdefault(_k, '1')\n"
    loop_partial_pin = f"import os\nfor _k in {THREAD_PINS!r}:\n    os.environ.setdefault(_k, '1')\n    import numpy\n"
    imp_good = good_loop.replace("import numpy as np", "import importlib\nnp = importlib.import_module('numpy')")
    imp_kw_good = good_loop.replace("import numpy as np", "import importlib\nnp = importlib.import_module(name='numpy')")
    R.check("harness contract refuses a harness missing one pin or importing numpy before pins",
            contract_defects(miss_one) == ("pin",)
            and contract_defects(late_pin) == ("pin",)
            and contract_defects(try_late) == ("pin",)
            and contract_defects(imp_late) == ("pin",)
            and contract_defects(imp_kw_late) == ("pin",)
            and contract_defects(dunder_kw_late) == ("pin",)
            and contract_defects(loop_imp_before) == ("pin",)
            and contract_defects(loop_partial_pin) == ("pin",)
            and contract_defects(imp_good) == ()
            and contract_defects(imp_kw_good) == ()
            and contract_defects(try_pins_first) == ()
            and contract_defects(try_deferred) == (),
            f"{contract_defects(miss_one)!r} / {contract_defects(late_pin)!r} / {contract_defects(try_late)!r} / "
            f"{contract_defects(imp_late)!r} / {contract_defects(imp_kw_late)!r} / {contract_defects(dunder_kw_late)!r} / "
            f"{contract_defects(loop_imp_before)!r} / {contract_defects(loop_partial_pin)!r} / "
            f"{contract_defects(imp_good)!r} / {contract_defects(imp_kw_good)!r} / "
            f"{contract_defects(try_pins_first)!r} / {contract_defects(try_deferred)!r}")
    R.check("live-header regex matches line-anchored markers and ignores prose",
            bool(LIVE_HEADER_RE.search("live-header: maintained\n"))
            and bool(LIVE_HEADER_RE.search("# live-header: maintained\n"))
            and not LIVE_HEADER_RE.search("Not a live-header harness\n"),
            "LIVE_HEADER_RE")
    R.check("harness contract refuses comment-only thread_factor/RESULT",
            contract_defects(comment_tf) == ("thread_factor",), repr(contract_defects(comment_tf)))
    R.check("harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)",
            contract_defects(good_loop) == ()
            and contract_defects(good_ind) == ()
            and contract_defects(pure_helper) == (),
            f"{contract_defects(good_loop)!r} / {contract_defects(good_ind)!r} / {contract_defects(pure_helper)!r}")
    with tempfile.TemporaryDirectory() as td:
        p_ok = Path(td) / "ok.py"
        p_ok.write_text(good_loop)
        p_bad = Path(td) / "bad.py"
        p_bad.write_text(plant_src)
        stale = contract_scan([p_ok], {"ok.py": ("pin",), "gone.py": ("pin",)}, Path(td))
        caught = contract_scan([p_bad], {"bad.py": ("pin",)}, Path(td))
    R.check("harness contract refuses stale exemptions and new defect keys on grandfathered files",
            any("stale exemption ['pin']" in x for x in stale)
            and any("file missing" in x for x in stale)
            and caught == ["bad.py: unexempted ['thread_factor']"],
            f"stale={stale!r} caught={caught!r}")
    with tempfile.TemporaryDirectory() as td:
        part, empty = Path(td) / "part", Path(td) / "empty"
        (part / "dev" / "audit" / "harnesses").mkdir(parents=True)
        (part / "dev" / "audit" / "harnesses" / "ok.py").write_text(good_loop)
        empty.mkdir()
        (empty / ".git").mkdir()
        copied = contract_scan(None, {"gone.py": ("pin",)}, part)
        (part / ".git").mkdir()
        checkout = contract_scan(None, {"gone.py": ("pin",)}, part)
        bare = contract_scan(None, {}, empty)
    R.check("harness contract passes a partial copy with no git that lacks an exempted file",
            copied == [], repr(copied))
    R.check("harness contract refuses a missing exempted file, and an empty corpus, in a checkout",
            checkout == ["gone.py: stale exemption (file missing)"]
            and len(bare) == 1 and bare[0].startswith("empty corpus"),
            f"checkout={checkout!r} empty={bare!r}")
    return R.close("HARNESS HEADER CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
