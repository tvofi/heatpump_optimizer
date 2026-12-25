#!/usr/bin/env python3
"""whole.py: the one script of a cloud test. It checks out, merges, checks the box, runs the plan in a fixed order and publishes the record.

    python3 whole.py run --ref ciproxy/<name> --head <sha40> --from <branch of the head> --plan plan.txt [--no-merge]
    python3 whole.py order plan.txt          the order the lines would run in
    python3 whole.py list [--part k/n]       the scripts tests/run.sh of the checkout runs: the only source of a list of test scripts
    python3 whole.py --self-test

plan.txt: one command a line, in any order; `<name> :: <command>` gives the line its own name in the record. These words stand for CI's own steps: @gate (or @gate k/n, one part of n), every command tests/run.sh runs at that head, read from it;
@wave (every run step of governance.yml's wave-script job, in a second checkout, because its first step puts files of main over the tree, and
the fold_ledger check of the tested tree before it), @coverage (the measuring step of tests.yml's coverage job) and @selftests (the steps of the
instrument-self-tests job that tools/ci/selftest_scope.py selects for this diff). A line whose name starts with @ and is none of these is refused. Every line runs in the
checkout under `bash -eo pipefail` (a wave step under `bash -e`, as CI's), with PYTHONPATH=tests/hastub as CI's (custom_components beside it puts that folder on
the path twice and features.py's `_bootstrap` check then fails, on the box alone), RUNNER_TEMP (an empty folder) and PINNED (main's commit).

THE BOX comes first. Every distribution of tests/requirements-ci.txt must be there at its pinned version, for a coverage line those of
tests/requirements-coverage.txt too, for a closures line strace, for a node line node. What lacks is installed as CI installs it (pip with the
hashes; strace by apt-get). What still lacks is written as `BOX: missing <name>`; its lines do not run, and the record ends INCOMPLETE.
A command that dies of a pinned module or a program the box lacks, of a full disk or of signal 9 is a BOX line too, never a FAIL of the pull
request, unless its log holds a FAIL line: then it judged something. `No module named 'homeassistant.x'` is the pull request's (the stub lacks x).
THE ORDER: the short required steps (fold_ledger, wave, lints, no-copies, claims, structure, class_ratchet), then the suite, closures, coverage,
stress, mutation, self-tests, finite_boundary.
THE VERDICT is one line, the last: INCOMPLETE until every line has run; FAIL as soon as all have run or the script is ended and one failed, with the
reason in the line above; PASS only when every line ran with rc 0 AND the plan holds every step a whole test owes (REQUIRED; on a -cl ref the two
closures lines). A green plan that lacks one says PART-PASS and names what it lacks. The trap on a kill publishes and never writes PASS.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ORDER = [("ledger", r"fold_ledger"), ("wave", r"@wave|^wave-script"), ("lint", r"policy_lint\.mjs(?!.*--self-test)|brief_lint\.mjs(?!.*--self-test)|no-copies"),
         ("claims", r"--claims-only"), ("selftest", r"self-?test"), ("structure", r"tests/structure\.py|class_ratchet\.py"), ("closures", r"derive_closures|closure\.py check"),
         ("coverage", r"@coverage|coverage_tree|coverage_ratchet"), ("stress", r"tests/stress\.py"), ("mutation", r"mutation_table"), ("last", r"finite_boundary")]
RANK = {k: i for i, k in enumerate(["ledger", "wave", "lint", "claims", "structure", "suite", "closures", "coverage", "stress", "mutation", "selftest", "last"])}
REQUIRED = {"run.sh": r"tests/run\.sh|^@gate$", "structure": r"tests/structure\.py", "class_ratchet": r"class_ratchet\.py", "policy_lint": r"policy_lint\.mjs",
            "no-copies": r"closure\.py no-copies", "fold_ledger": r"fold_ledger\.py check", "@wave": r"^@wave$", "@selftests": r"^@selftests$"}
CLOSURES = {"derive_closures": r"derive_closures\.sh", "closure-check": r"closure\.py check"}
#: The words the readers of a record look for (required.py, full_pass.sh), one line for all steps of a kind.
SAY = {"wave": "wave-script", "selftest": "instrument self-tests", "mutation": "mutation", "coverage": "coverage"}
ALIAS = {"yaml": "pyyaml"}  # import name -> distribution, where they differ
#: As the coverage job does it: the folder is W5P_WORK for every later line, and the ratchet's copy lies where its own job puts it.
COVERAGE = ('mkdir -p "$W5P_WORK" "$RUNNER_TEMP/coverage"; if test -f tools/audit/w5-partition/coverage_tree.sh; then tools/audit/w5-partition/coverage_tree.sh fast; '
            'else tools/coverage/coverage_tree.sh fast; fi || true; test -s "$W5P_WORK/out/coverage.json" || { echo "the instrument produced no coverage.json"; '
            'tail -n 5 "$W5P_WORK"/out/logs/*.log 2>/dev/null | tail -n 60; exit 1; }; '
            'cp "$W5P_WORK/out/coverage.json" "$RUNNER_TEMP/coverage/coverage.json"')


def kind(cmd: str) -> str:
    return next((k for k, rx in ORDER if re.search(rx, cmd)), "suite")


def gate(run_sh: str, part: str = "") -> list:
    """Every command tests/run.sh runs at that head, run-always lines included, as CI's drift lane runs them. Never typed by hand: a `run` line of a
    form not known here is refused, not skipped. part "k/n": the k-th of n parts; plan_view and the card scripts, which read its payload, stay in one."""
    out = []
    for l in run_sh.splitlines():
        if not re.match(r"\s*run(_always)?\s", l):
            continue
        m = re.match(r'\s*run(?:_always)?\s+("\$PYTHON"|node)\s+(tests/\S+)(.*?)\s*$', l)
        if not m:
            if re.match(r'\s*run_always\s+"\$[1@]"', l):
                continue  # the body of run(): what it hands through is listed from its own `run` line
            raise SystemExit(f"tests/run.sh has a run line of a form the list does not know: {l.strip()}")
        cmd = f'{"node" if m[1] == "node" else "python3"} {m[2]}{m[3]}'.replace('"$GOLDEN_REF"', '"$PINNED"')
        if cmd in ("python3 tests/golden.py", 'python3 tests/env_drift.py "$PINNED"'):
            continue  # drift mode runs `env_drift.py --all` in their place
        out.append(f'GOLDEN_MODE=drift GOLDEN_REF="$PINNED" {cmd}')
    if not out:
        raise SystemExit("tests/run.sh names no script: nothing to derive a list from")
    if part:
        k, n = map(int, part.split("/"))
        if not 1 <= k <= n:
            raise SystemExit(f"part {part}: k is 1..n")
        cards = [c for c in out if re.search(r"tests/(plan_view|card|card_drift|setup_qa_render)\.", c)]
        rest = [c for c in out if c not in cards]
        out = [c for i, c in enumerate(rest) if i % n == k - 1] + (cards if k == n else [])
    return out


def parse(text: str) -> list:
    """[(name, command, kind)] in the order they run; equal kinds keep the order of the file."""
    out = []
    for l in text.splitlines():
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        name, sep, cmd = l.partition(" :: ")
        name, cmd = (name.strip(), cmd.strip()) if sep else (l, l)
        if cmd.startswith("@") and cmd not in ("@wave", "@coverage", "@selftests") and not re.fullmatch(r"@gate( \d+/\d+)?", cmd):
            raise SystemExit(f"{cmd} is not a word of the plan: @gate, @gate k/n, @wave, @coverage or @selftests")
        out.append((name, cmd, kind(cmd)))
    if any(c == "@wave" for _, c, _ in out) and not any(k == "ledger" for _, _, k in out):
        out.insert(0, ("fold_ledger check", "python3 -I tools/audit/fold_ledger.py check", "ledger"))
    return sorted(out, key=lambda x: RANK[x[2]])


def pins(f: Path) -> dict:
    return {m[1].lower(): m[2] for m in re.finditer(r"(?m)^([A-Za-z0-9._-]+)==([^\s\\;]+)", f.read_text())} if f.exists() else {}


def failing(log: str) -> tuple[list[str], list[list[str]]]:
    """The lines that name a red script, and each FAIL line with the 3 lines after it. Where tests/run.sh names its red scripts (`>>> FAILED: <label>`,
    `>>> ENDED BEFORE ITS SUMMARY: <label> (exit ...`), the FAIL lines are those between the script's own header and that line, so what a passing
    script plants stays out. Any other log gives every FAIL line; those after the last `ALL n ... PASSED` come first."""
    lines = [l.rstrip() for l in log.splitlines()]
    fails = [i for i, l in enumerate(lines) if re.match(r"\s*(FAIL|UNDER-SCOPED|::error::)", l)]
    reds, mine = [], set()
    for i, l in enumerate(lines):
        m = re.match(r">>> (?:FAILED|ENDED BEFORE ITS SUMMARY): (.*?)(?: \(exit \d+; .*)?$", l)
        if m or l.startswith("TEST NEVER RAN"):
            reds.append(l)
        if m:
            start = next((j for j in range(i, -1, -1) if lines[j] == f"########## {m[1]} ##########"), 0)
            mine |= {j for j in fails if start <= j < i}
    if not reds:
        passed = max((i for i, l in enumerate(lines) if re.match(r"\s*ALL \d+ .*PASSED", l)), default=-1)
        mine = sorted(fails, key=lambda j: j < passed)
    return reds, [[l.strip() for l in lines[j:j + 4]] for j in (mine if not reds else sorted(mine))]


def tails(log: str, most: int = 40) -> list[list[str]]:
    """The last lines of every red script: of its own part of a tests/run.sh log, or of the whole log where no script is named."""
    lines = [l.rstrip() for l in log.splitlines()]
    out = []
    for i, l in enumerate(lines):
        if m := re.match(r">>> (?:FAILED|ENDED BEFORE ITS SUMMARY): (.*?)(?: \(exit \d+; .*)?$", l):
            start = next((j for j in range(i, -1, -1) if lines[j] == f"########## {m[1]} ##########"), 0)
            out.append([f"the last lines of {m[1]}:", *lines[max(start, i - most):i]])
    return out or [["the last lines:", *lines[-most:]]]


def shown(log: str, name: str, most: int = 300) -> list[str]:
    """For the record: every red script's line, every FAIL line with the 3 after it, and the last 40 lines of each red script, set off by a bar so that
    no reader takes them for lines of the record. What is cut is counted."""
    reds, blocks = failing(log)
    out = reds + [l for b in blocks[:most] for l in b]
    out += [f"and {len(blocks) - most} more FAIL lines, all in {name}"] if len(blocks) > most else []
    return [l[:300] for l in out] + [l[:300] for t in tails(log) for l in (t[0], *(f"| {x}" for x in t[1:]))]


class Test:
    def __init__(self, repo: Path, ref: str, head: str, plan: str, pip: list | None = None, remote: str = "origin", every: float = 60):
        self.repo, self.ref, self.head, self.remote, self.every = repo, ref, head, remote, every
        self.pip = pip or [shutil.which("python3") or "python3", "-m", "pip"]
        self.tmp = Path(tempfile.mkdtemp(prefix="whole-"))
        self.plan, self.rc, self.logs, self.box, self.why = parse(plan), {}, {}, {}, []
        owes = CLOSURES if re.search(r"-cl\d*$", ref) else REQUIRED
        self.lacking = [n for n, rx in owes.items() if not any(re.search(rx, c) and "self-test" not in c for _, c, _ in self.plan)]
        self.none_selected = False
        self.main = self.tree = self.stop = ""
        self.pushed, self.wait = 0.0, 2.0
        self.beat, self.now = 180.0, {}  # a line that runs is reported every `beat` seconds: {its index: (seconds so far, its last line)}
        self.limit = {"ls-remote": 120, "push": 300, "fetch": 1800}  # seconds: a call to the remote that hangs must not stop the test
        self.child = None
        self.ran: dict = {}  # {"python3 tests/<s>.py": (seconds, its line, its log)}: what tests/run.sh ran and passed in this same tree
        self.inner: dict = {}  # {index of a line: [(script, rc, its log's name)]}: scripts a line ran whose output it keeps in files
        self.env = {**os.environ, "PYTHONPATH": "tests/hastub", "RUNNER_TEMP": str(self.tmp / "rt"), "W5P_WORK": str(self.tmp / "rt/w5p"), "GIT_TERMINAL_PROMPT": "0"}
        for k in ("FRUGAL_ALLOW_INLINE", "FRUGAL_ALLOW_EXPENSIVE"):
            self.env.pop(k, None)
        (self.tmp / "rt").mkdir()

    def sh(self, *a, **k):
        return subprocess.run(a, cwd=k.pop("cwd", self.repo), env=k.pop("env", self.env), capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, **k)

    def git(self, *a) -> str:
        try:
            r = self.sh("git", *a, timeout=self.limit.get(a[0]))
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"git {a[0]}: no answer in {self.limit[a[0]]} s") from None
        if r.returncode:
            raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-300:]}")
        return r.stdout.strip()

    # ---- checkout ---------------------------------------------------------------------------------
    def checkout(self, source: str, merge: bool) -> bool:
        if self.git("rev-parse", "--is-shallow-repository") == "true":
            self.git("fetch", "-q", "--unshallow", "--tags", self.remote)
        self.git("fetch", "-q", "--tags", self.remote, "+refs/heads/main:refs/remotes/origin/main")
        self.git("fetch", "-q", self.remote, source)
        self.git("checkout", "-q", "--detach", self.head)
        self.main = self.git("rev-parse", "origin/main")
        if (self.repo / "tests/env_drift.py").exists():
            self.sh("python3", "tests/env_drift.py", "--install-merge-driver")
        if merge and self.sh("git", "merge-base", "--is-ancestor", self.main, "HEAD").returncode:
            r = self.sh("git", "-c", "user.name=hpo-fixer", "-c", "user.email=70032254+tvofi@users.noreply.github.com", "merge", "--no-edit", self.main)
            if r.returncode:
                self.stop = "CONFLICT with main in: " + ", ".join(self.git("diff", "--name-only", "--diff-filter=U").split() or [r.stderr.strip()[-200:]])
                return False
        self.tree = self.git("rev-parse", "HEAD^{tree}")
        self.env["PINNED"] = self.main
        return True

    # ---- the box ----------------------------------------------------------------------------------
    def lacks(self, f: str) -> list:
        want = pins(self.repo / f)
        code = ("import json,sys\nfrom importlib.metadata import version, PackageNotFoundError\nout={}\nfor n in json.loads(sys.argv[1]):\n"
                "    try: out[n]=version(n)\n    except PackageNotFoundError: out[n]=''\nprint(json.dumps(out))")
        r = self.sh("python3", "-c", code, json.dumps(list(want)))
        have = json.loads(r.stdout) if r.returncode == 0 else {}
        return sorted(n for n, v in want.items() if have.get(n) != v)

    def ensure(self) -> None:
        """Install what a planned kind needs and the box lacks; what still lacks goes to self.box: {kind or '*': [names]}."""
        need = [("*", "tests/requirements-ci.txt")] + ([("coverage", "tests/requirements-coverage.txt")] if any(k == "coverage" for *_, k in self.plan) else [])
        for who, f in need:
            if self.lacks(f):
                r = self.sh(*self.pip, "install", "-q", "--require-hashes", "--build-constraint", "tests/requirements-build.txt", "-r", f)
                self.logs[f"install {Path(f).name}"] = r.stdout + r.stderr
                left = self.lacks(f)
                if left:
                    self.box[who] = left
        progs = {k: "node" for _, c, k in self.plan if k == "wave" or c == "@selftests" or re.search(r"\bnode ", c)}
        for k, p in {**progs, **({"closures": "strace"} if any(k == "closures" for *_, k in self.plan) else {})}.items():
            if shutil.which(p, path=self.env.get("PATH")) is None:
                if p == "strace" and shutil.which("apt-get"):
                    pre = [] if os.geteuid() == 0 else ["sudo", "-n"]
                    self.sh(*pre, "apt-get", "update", "-q")
                    self.sh(*pre, "apt-get", "install", "-y", "-q", p)
                if shutil.which(p, path=self.env.get("PATH")) is None:
                    self.box.setdefault(k, []).append(p)

    def blamed(self, log: str, rc: int) -> str:
        """The name the box lacks when that is what ended the command, else ''."""
        if re.search(r"(?m)^\s*(FAIL|::error::)", log):
            return ""  # it judged something: that is the pull request's
        tail = "\n".join(log.splitlines()[-40:])
        if "No space left on device" in tail:
            return "disk space"
        if rc in (-15, 143):
            return "a quiet machine (a command was ended by signal 15 twice)"
        if rc in (-9, 137):
            return "memory (a command was killed with signal 9)"
        known = {**pins(self.repo / "tests/requirements-ci.txt"), **pins(self.repo / "tests/requirements-coverage.txt")}
        for m in re.finditer(r"No module named '([A-Za-z0-9_]+)'", tail):
            if ALIAS.get(m[1], m[1]).lower().replace("_", "-") in known or m[1] == "homeassistant":
                return m[1]
        if "coverage not importable" in tail:
            return "coverage"
        m = re.search(r"(?m)(?:^|: )(node|strace|git|bash|python3|gh|jq): (?:command )?not found", tail)
        return m[1] if m and rc else ""

    # ---- the parts --------------------------------------------------------------------------------
    def wave(self) -> list:
        import yaml
        f = self.repo / ".github/workflows/governance.yml"
        steps = [s for s in yaml.safe_load(f.read_text())["jobs"]["wave-script"]["steps"] if "run" in s]
        for s in steps:
            if "${{" in s["run"] or set(s.get("env") or {}) - {"PINNED"}:
                raise RuntimeError(f"wave-script step {s.get('name')!r} needs a value whole.py does not know")
        return [(f"wave-script: {s.get('name')}", s["run"], "wave") for s in steps]

    def selftests(self) -> list:
        """The selected steps, each under the job's own shell; the launch step first (it starts the slow ones the later steps wait for)."""
        import yaml
        r = self.sh("python3", "-I", "tools/ci/selftest_scope.py", "select", "--base", self.main)
        if r.returncode or not r.stdout.startswith("MODE: "):
            raise RuntimeError(f"selftest_scope.py select: rc {r.returncode} {(r.stdout + r.stderr).strip()[-200:]}")
        ids = [l.split()[1] for l in r.stdout.splitlines()[1:] if l.startswith("  run ")]
        n = re.match(r"MODE: SCOPED -- (\d+) step", r.stdout)
        if n and int(n[1]) != len(ids) or not n and not ids:
            raise RuntimeError(f"selftest_scope.py select names {len(ids)} steps under {r.stdout.splitlines()[0]!r}")
        self.none_selected = not ids
        rt = Path(self.env["RUNNER_TEMP"])
        (rt / "selftest-scope.txt").write_text("".join(f"{i}\n" for i in ids))
        steps = {s["id"]: s for s in yaml.safe_load((self.repo / ".github/workflows/governance.yml").read_text())["jobs"]["instrument-self-tests"]["steps"] if "run" in s and "id" in s}
        lost = [i for i in ids if i not in steps]
        if lost:
            raise RuntimeError(f"selected self-tests without a step: {lost}")
        out = []
        for i in (["launch", *ids, "unread"] if ids else []):
            if i not in steps:
                continue
            if "${{" in steps[i]["run"] or set(steps[i].get("env") or {}) - {"PY"}:  # PY: its step falls back to python3 by itself
                raise RuntimeError(f"self-test step {i} needs a value whole.py does not know")
            (rt / f"step-{i}.sh").write_text(steps[i]["run"])
            out.append((f"self-test {i}", f'bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-{i}.sh"', "selftest"))
        return out

    def expand(self) -> None:
        out = []
        for name, cmd, k in self.plan:
            if cmd == "@selftests":
                out += self.selftests() if not self.box.get("*") else [(name, cmd, k)]
                continue
            if cmd.startswith("@gate"):
                out += [(c, c, kind(c)) for c in gate((self.repo / "tests/run.sh").read_text(), cmd[6:])]
            elif cmd == "@wave":
                out += self.wave() if not self.box.get("*") else [(name, cmd, k)]
            elif cmd == "@coverage":
                out.append(("coverage (the coverage job's measuring step)", COVERAGE, k))
            else:
                out.append((name, cmd, k))
        self.plan = sorted(out, key=lambda x: (RANK[x[2]], x[2] == "suite" and "tests/run.sh" not in x[1]))  # run.sh first of its kind: see `ran`

    def nested(self, i: int, k: str) -> None:
        """coverage_tree.sh prints only each script's exit code and may end with 0 all the same: its red scripts' logs come into the record too."""
        out = Path(self.env["W5P_WORK"]) / "out"
        if k != "coverage" or not (out / "scripts.tsv").exists():
            return
        self.inner[i] = []
        for l in (out / "scripts.tsv").read_text(errors="replace").splitlines():
            script, rc, *_ = [*l.split("\t"), "", ""]
            if rc.lstrip("-").isdigit() and int(rc):
                f = out / "logs" / f"{script}.log"
                name = f"{i:03d}-{re.sub(r'[^A-Za-z0-9.]+', '-', script)}"
                self.logs[name] = f.read_text(errors="replace") if f.exists() else "the script left no log"
                self.inner[i].append((script, rc, name))

    def part(self, i: int, again: bool = False) -> None:
        name, cmd, k = self.plan[i]
        if cmd in self.ran:  # run.sh ran this very command to a pass a moment ago: a second run costs minutes and shows nothing new
            took, said, log = self.ran[cmd]
            self.logs[f"{i:03d}"], self.rc[i] = f"run by tests/run.sh, {log}: {said}", (0, took)
            return
        cwd = self.repo
        if k == "wave":
            cwd = self.tmp / "wave"
            if not cwd.exists():
                self.git("worktree", "add", "-q", "--detach", str(cwd), "HEAD")
        t = time.time()
        with open(self.tmp / "log", "w+", errors="replace") as f:
            self.child = subprocess.Popen(["bash", *(["-e"] if k == "wave" else ["-eo", "pipefail"]), "-c", cmd], cwd=cwd, env=self.env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            while True:
                try:
                    rc = self.child.wait(timeout=self.beat)
                    break
                except subprocess.TimeoutExpired:  # read through a handle of its own: the command writes at f's position
                    so_far = (self.tmp / "log").read_text(errors="replace")
                    so_far = so_far[:so_far.rfind("\n") + 1]  # a line that is not ended may hold half an address, which `clean` does not know
                    last = next((l.strip() for l in reversed(so_far.splitlines()) if l.strip()), "no output yet")
                    self.logs[f"{i:03d}"], self.now = so_far, {i: (int(time.time() - t), self.last(last))}
                    self.nested(i, k)
                    self.publish()
            self.child, self.now = None, {}
            f.seek(0)
            log = f.read()
        self.logs[f"{i:03d}"] = log
        self.nested(i, k)
        self.rc[i] = (rc, int(time.time() - t))
        if "tests/run.sh" in cmd:
            self.ran = {m[1]: (int(m[2]), l.strip(), f"logs/{i:03d}.log") for l in log.splitlines()
                        if (m := re.match(r"\s*\[\d\d:\d\d:\d\d\] ok +(python3 tests/\w+\.py) \((\d+)s\)$", l))}
        if rc in (-15, 143) and not again and not re.search(r"(?m)^\s*(FAIL|::error::)", log):
            print(f"{name}: ended by signal 15 without a word on what it judged; once more", flush=True)
            return self.part(i, again=True)
        if rc:
            lacks = self.blamed(log, rc)
            if lacks:
                del self.rc[i]
                self.box.setdefault(f"line {i}", []).append(lacks)
            else:
                lines = [l.strip() for l in log.splitlines() if l.strip()] or ["no output"]
                reds, blocks = failing(log)
                hit = [b[0] for b in blocks] or [l for l in lines if re.match(r"[A-Za-z.]*(Error|Exception)\b", l)][-1:] or reds
                self.why.append(f"{name} rc={rc}: {(hit or lines[-1:])[0]}"[:300])

    # ---- the record -------------------------------------------------------------------------------
    def verdict(self, ended: bool) -> str:
        if ended and self.why:
            return "FAIL"
        if not (ended and self.rc and len(self.rc) == len(self.plan) and not self.box and not self.stop):
            return "INCOMPLETE"
        return f"PART-PASS {self.ref.split('/', 1)[-1]}, the plan lacks {', '.join(self.lacking)}" if self.lacking else "PASS"

    def clean(self, s: str) -> str:
        for a, b in ((str(self.tmp), "$TMP"), (str(self.repo), "."), (str(Path.home()), "~")):
            s = s.replace(a, b)
        s = re.sub(r"(\b[a-z][a-z0-9+.-]*://)[^/\s@]+@", r"\1", s)
        s = re.sub(r"\b(?:gh[a-z]_[A-Za-z0-9]{8,}|github_pat_\w{8,}|sk-[A-Za-z0-9_-]{16,}|eyJ[\w-]{8,}\.[\w-]+\.[\w-]+)|(?i:(?<=basic )|(?<=bearer )|(?<=x-access-token:))[\w+/=.-]{12,}", "<secret>", s)
        s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}", "<mail>", s)
        return re.sub(r"/(?:home|Users)/[A-Za-z0-9._-]+|/root(?=/)", "~", s)

    def last(self, line: str) -> str:
        return self.clean(line)[:160]  # cleaned first: half an address is no address to `clean`

    def record(self, ended: bool) -> str:
        L = [f"# RESULT: {self.ref.split('/', 1)[-1]}", "", f"head={self.head}", f"target={self.head}", f"main={self.main}", f"tree={self.tree}", ""]
        for i, (name, _, k) in enumerate(self.plan):
            by = "inside tests/run.sh, " if self.logs.get(f"{i:03d}", "").startswith("run by tests/run.sh, ") else ""
            L.append(f"{name} rc={self.rc[i][0]} ({self.rc[i][1]} s, {by}logs/{i:03d}.log)" if i in self.rc else
                     f"{name}: NOT RUN" + (f" to its end yet: running for {self.now[i][0] // 60} min, last line: {self.now[i][1]}" if i in self.now and not ended else ""))
        for k, word in SAY.items():
            mine = [i for i, x in enumerate(self.plan) if x[2] == k]
            if mine and all(i in self.rc for i in mine):
                L.append(f"{word} rc={max((self.rc[i][0] for i in mine), key=abs)} ({len(mine)} of {len(mine)} steps)")
        if self.none_selected:
            L.append("instrument self-tests rc=0 (the diff selects none)")
        L.append("")
        for i in self.rc:
            if self.rc[i][0]:
                L += [f"    {l}" for l in shown(self.logs[f"{i:03d}"], f"logs/{i:03d}.log")]
        for i, scripts in self.inner.items():
            for script, rc, name in scripts:
                L += [f"tests/{script}.py exit={rc} inside {self.plan[i][0]}, logs/{name}.log", *(f"    {l}" for l in shown(self.logs[name], f"logs/{name}.log"))]
        absent = [k for k in ("closures", "coverage", "stress", "mutation") if not any(x[2] == k for x in self.plan)]
        if absent and not re.search(r"-cl\d*$", self.ref):
            L.append(f"NOTE the plan names no {', no '.join(absent)}: ask another record or GitHub for these")
        if self.stop:
            L.append(self.stop)
        L += [f"BOX: missing {n}" for n in sorted({n for v in self.box.values() for n in v})]
        v = self.verdict(ended)
        L += [f"REASON: {w}" for w in self.why]
        return self.clean("\n".join(L)) + f"\nVERDICT: {v}\n"

    def publish(self, ended: bool = False, force: bool = True, tries: int = 1) -> None:
        """Never raises: a publication that fails is made up for after the next line; the last one (tries=6) goes on for about two minutes."""
        if not force and time.time() - self.pushed < self.every:
            return
        for n in range(tries):
            if n:
                time.sleep(min(self.wait * 2 ** n, 60))
            try:
                self.push(ended)
                self.pushed = time.time()
                return
            except Exception as e:  # noqa: BLE001
                print(f"whole.py: publication {n + 1} of {tries} failed: {self.clean(str(e))[:200]}", file=sys.stderr, flush=True)

    def push(self, ended: bool) -> None:
        d = Path(tempfile.mkdtemp(dir=self.tmp))
        (d / "logs").mkdir()
        (d / "RESULT.md").write_text(self.record(ended))
        for n, l in self.logs.items():
            (d / "logs" / (re.sub(r"[^A-Za-z0-9.]+", "-", n) + ".log")).write_text(self.clean("\n".join(l.splitlines()[-400:])) + "\n")
        env = {**self.env, "GIT_INDEX_FILE": str(d / ".idx"), "GIT_WORK_TREE": str(d), "GIT_DIR": self.git("rev-parse", "--absolute-git-dir"),
               **{f"GIT_{w}_{x}": v for w in ("AUTHOR", "COMMITTER") for x, v in (("NAME", "hpo-fixer"), ("EMAIL", "70032254+tvofi@users.noreply.github.com"))}}
        try:
            tip = self.git("ls-remote", self.remote, f"refs/heads/{self.ref}").split("\t")[0]
            if tip:
                self.git("fetch", "-q", "--no-write-fetch-head", self.remote, tip)  # a line of the plan may be running in this checkout
            out = ""
            for a in (["add", "-f", "RESULT.md", "logs"], ["write-tree"]):
                q = self.sh("git", *a, cwd=d, env=env)
                if q.returncode:
                    raise RuntimeError(f"git {a[0]}: {q.stderr.strip()[-200:]}")
                out = q.stdout.strip()
            q = self.sh("git", "commit-tree", out, *(["-p", tip] if tip else []), "-m", f"cloud test {self.head[:8]}: {self.verdict(ended)}", cwd=d, env=env)
            if q.returncode:
                raise RuntimeError(f"git commit-tree: {q.stderr.strip()[-200:]}")
            self.git("push", "-q", self.remote, f"{q.stdout.strip()}:refs/heads/{self.ref}")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def killed(self, *_) -> None:
        if self.child:
            try:
                os.killpg(self.child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.stop = self.stop or "The script was ended from outside; what is marked NOT RUN did not run."
        self.publish(ended=bool(self.why), tries=3)
        os._exit(3)

    def run(self, source: str, merge: bool = True) -> int:
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, self.killed)
        try:
            if self.checkout(source, merge):
                self.ensure()
                self.expand()
                self.publish()
                for i, (_, _, k) in enumerate(self.plan):
                    if self.box.get("*") or self.box.get(k):
                        continue
                    self.part(i)
                    print(f"{self.plan[i][0][:100]} rc={self.rc.get(i, ('BOX',))[0]}", flush=True)
                    self.publish(force=bool(self.why), ended=False)
        except Exception as e:  # noqa: BLE001  a fault of this script is not the pull request's
            self.stop = f"SCRIPT: {type(e).__name__}: {str(e)[:300]}"
        self.publish(ended=True, tries=6)
        v = self.verdict(True)
        print(f"VERDICT: {v}")
        return {"PASS": 0, "FAIL": 1}.get(v, 0 if v.startswith("PART-PASS") else 3)


# ---- self-test ------------------------------------------------------------------------------------
def self_test() -> int:
    bad = 0

    def check(name, ok, more=""):
        nonlocal bad
        bad += not ok
        print("PASS" if ok else "FAIL", name, "" if ok else more)
    got = [k for *_, k in parse("python3 tests/finite_boundary.py\npython3 -I x.py --self-test\npython3 tests/mutation_table.py --max 0\n@coverage\n"
                                "derive_closures :: ./tests/derive_closures.sh\nGATE_SCOPE=auto ./tests/run.sh\nnode tools/policy/brief_lint.mjs\n"
                                "node tools/policy/policy_lint.mjs --self-test\npython3 tests/closure.py no-copies\n@wave\n# a remark\n")]
    check("the short required steps come first, self-tests and finite_boundary last",
          got == ["ledger", "wave", "lint", "lint", "suite", "closures", "coverage", "mutation", "selftest", "selftest", "last"], str(got))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d).resolve()
        g = lambda *a, c=d / "work": subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=c, check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
        (d / "work/tests").mkdir(parents=True)
        (d / "work/.github/workflows").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", "--bare", str(d / "origin.git")], check=True)
        g("init", "-q", "-b", "main")
        (d / "work/tests/requirements-ci.txt").write_text("")
        (d / "work/tests/requirements-build.txt").write_text("")
        (d / "work/tests/requirements-coverage.txt").write_text("hpoplanted==1.0 \\\n    --hash=sha256:00\n")
        (d / "work/kept").write_text("tested tree\n")
        (d / "work/.github/workflows/governance.yml").write_text(
            "jobs:\n  wave-script:\n    steps:\n      - uses: x\n      - name: Restore\n        env: {PINNED: '${{ x }}'}\n        run: 'test -n \"$PINNED\" && echo main > kept'\n"
            "      - name: Drive\n        run: grep -q main kept\n")
        g("add", "-A")
        g("commit", "-qm", "one")
        g("remote", "add", "origin", str(d / "origin.git"))
        g("push", "-q", "origin", "main", "main:refs/heads/handoff/x")
        head = g("rev-parse", "HEAD")
        site = d / "site"
        # an installer that cannot reach anything, and one that installs
        (d / "none.sh").write_text("echo 'no matching distribution' >&2; exit 1\n")
        (d / "pip.sh").write_text(f"mkdir -p {site}/hpoplanted-1.0.dist-info && echo > {site}/hpoplanted.py && printf 'Metadata-Version: 2.1\\nName: hpoplanted\\nVersion: 1.0\\n' "
                                  f"> {site}/hpoplanted-1.0.dist-info/METADATA && echo \"$@\" > {d}/pip.args\n")
        global COVERAGE
        measuring, COVERAGE = COVERAGE, "python3 -c 'import hpoplanted'"
        n = 0

        def go(plan, pip="none.sh"):
            nonlocal n
            n += 1
            t = Test(d / "work", f"ciproxy/t{n}", head, plan, ["bash", str(d / pip)])
            t.env.update(ENVPP=t.env["PYTHONPATH"], PYTHONPATH=f"{site}:tests")
            rc = t.run("refs/heads/handoff/x")
            g("worktree", "prune")
            return rc, g("show", f"ciproxy/t{n}:RESULT.md", c=d / "origin.git")
        rc, r = go("@coverage\nsuite :: grep -q tested kept")
        check("PLANTED a box without coverage: INCOMPLETE, named, never FAIL",
              rc == 3 and "BOX: missing hpoplanted" in r and r.endswith("VERDICT: INCOMPLETE") and "FAIL" not in r and "step): NOT RUN" in r, r)
        check("the other lines still run", "suite rc=0" in r, r)
        rc, r = go("@coverage\nsuite :: true\nbad :: echo FAIL something; exit 1")
        check("a real failure beside it stays FAIL, with its reason above the verdict",
              rc == 1 and re.search(r"REASON: bad rc=1: FAIL something\nVERDICT: FAIL$", r) and "BOX: missing hpoplanted" in r, r)
        rc, r = go("@coverage\nsuite :: true", "pip.sh")
        check("the same box where the install works: installed with hashes from the pins, green",
              rc == 0 and "\nVERDICT: PART-PASS t3, the plan lacks run.sh, structure" in r and "--require-hashes" in (d / "pip.args").read_text() and "tests/requirements-coverage.txt" in (d / "pip.args").read_text(), r)
        rc, r = go("late :: python3 -I -c 'import hpoplanted'\nsuite :: true", "pip.sh")
        check("a pinned module missing only while the command runs is the box's too", rc == 3 and "BOX: missing hpoplanted" in r and "VERDICT: FAIL" not in r, r)
        rc, r = go("new :: python3 -c 'import notpinnedanywhere'", "pip.sh")
        check("a module nobody pinned is the pull request's FAIL", rc == 1 and "notpinnedanywhere" in r and "BOX" not in r, r)
        rc, r = go("@wave\nsuite :: grep -q tested kept", "pip.sh")
        body = "\n".join(l for l in r.splitlines())
        ledger = "fold_ledger check rc="
        check("the wave steps run first, in a checkout of their own: the tested tree keeps its files",
              "wave-script: Restore rc=0" in r and "wave-script: Drive rc=0" in r and "suite rc=0" in r and body.index(ledger) < body.index("wave-script: Restore") < body.index("suite rc"), r)
        whole = {"run.sh": "GATE_SCOPE=auto ./tests/run.sh", "structure": "python3 tests/structure.py", "class_ratchet": "python3 tests/class_ratchet.py",
                 "policy_lint": "node tools/policy/policy_lint.mjs", "no-copies": "python3 tests/closure.py no-copies", "@wave": "@wave", "@selftests": "@selftests"}
        # the plan's own commands stand for themselves: every one is a stub that says it ran
        for f in ("tests/run.sh", "tests/structure.py", "tests/class_ratchet.py", "tests/closure.py", "tools/audit/fold_ledger.py", "tools/ci/selftest_scope.py", "tools/ci/selftest_step.sh"):
            (d / "work" / f).parent.mkdir(parents=True, exist_ok=True)
            (d / "work" / f).write_text('exec bash -eo pipefail "$1"\n' if f.endswith("step.sh") else "#!/bin/bash\necho ran\n" if f.endswith(".sh") else "print('MODE: SCOPED -- 1 step(s) run\\n  run one')\n")
            (d / "work" / f).chmod(0o755)
        (d / "work/tools/policy").mkdir()
        (d / "work/tools/policy/policy_lint.mjs").write_text("console.log('ran')\n")
        w = d / "work/.github/workflows/governance.yml"
        w.write_text(w.read_text() + "  instrument-self-tests:\n    steps:\n      - id: launch\n        run: grep -qx one $RUNNER_TEMP/selftest-scope.txt\n"
                     "      - id: one\n        if: x\n        run: echo one ran\n      - id: two\n        if: x\n        run: exit 7\n")
        g("add", "-A")
        g("commit", "-qm", "a whole tree")
        g("push", "-q", "origin", "HEAD:main", "HEAD:refs/heads/handoff/x")
        head = g("rev-parse", "HEAD")
        rc, r = go("\n".join(whole.values()), "pip.sh")
        check("a whole plan, all green: one bare PASS", rc == 0 and r.count("VERDICT") == 1 and r.endswith("\nVERDICT: PASS"), r)
        check("only the selected self-tests run, after the launch step, and are summed up", "self-test one rc=0" in r and "self-test two" not in r and "instrument self-tests rc=0 (2 of 2 steps)" in r, r)
        (d / "full.md").write_text(r)
        if os.environ.get("WHOLE_KEEP"):
            shutil.copy(d / "full.md", os.environ["WHOLE_KEEP"])
        for k in whole:
            rc, r = go("\n".join(v for n, v in whole.items() if n != k), "pip.sh")
            check(f"the plan without {k}: never a bare PASS, and it is named", r.splitlines()[-1].startswith("VERDICT: PART-PASS ") and k in r.splitlines()[-1], r)
        rc, r = go("suite :: echo $PWD $HOME; false", "pip.sh")
        check("no path of the box in the record", str(d) not in r and str(Path.home()) not in r and "VERDICT: FAIL" in r, r)
        rc, r = go("\n".join(v if n != "structure" else "python3 tests/structure.py; python3 -c 'raise SystemExit(4)' | tail -1" for n, v in whole.items()), "pip.sh")
        check("a failing command before a pipe fails its line", rc == 1 and "| tail -1 rc=4" in r and r.splitlines()[-1] == "VERDICT: FAIL", r)
        w.write_text(w.read_text().replace("run: grep -q main kept", "run: |\n          false\n          echo went on"))
        g("commit", "-qam", "a wave step whose first line fails")
        keep, head = head, g("rev-parse", "HEAD")
        g("push", "-q", "origin", "HEAD:refs/heads/handoff/x")
        rc, r = go("@wave", "pip.sh")
        check("a wave step whose first line fails is red", rc == 1 and "wave-script: Drive rc=1" in r, r)
        head = keep
        rc, r = go("stub :: echo \"ModuleNotFoundError: No module named 'homeassistant.helpers.newthing'\"; exit 1", "pip.sh")
        check("a part of homeassistant the stub lacks is the pull request's FAIL", rc == 1 and "BOX" not in r and "newthing" in r, r)
        rc, r = go("big :: kill -9 $$", "pip.sh")
        check("killed with signal 9: BOX, not FAIL", rc == 3 and "BOX: missing memory" in r and r.endswith("VERDICT: INCOMPLETE"), r)
        rc, r = go("big :: bash -c 'kill -9 $$'; true", "pip.sh")
        check("the same one shell further down (137)", rc == 3 and "BOX: missing memory" in r, r)
        rc, r = go("big :: echo 'FAIL a check'; exit 137", "pip.sh")
        check("signal 9 after a FAIL line stays FAIL", rc == 1 and r.endswith("VERDICT: FAIL"), r)
        rc, r = go("full :: echo 'OSError: [Errno 28] No space left on device'; exit 1", "pip.sh")
        check("a full disk: BOX, not FAIL", rc == 3 and "BOX: missing disk space" in r, r)
        t = Test(d / "work", "ciproxy/net", head, "a :: true\nb :: true\nc :: true", ["true"], every=0)
        t.wait, real_git, calls = 0.01, t.git, []

        def flaky(*a):
            if a[0] == "ls-remote":
                calls.append(1)
                if len(calls) in (2, 5, 6):  # once between two lines, twice at the last publication
                    raise RuntimeError("could not resolve host")
            return real_git(*a)
        t.git = flaky
        rc = t.run("refs/heads/handoff/x")
        r = g("show", "ciproxy/net:RESULT.md", c=d / "origin.git")
        check("a network fault between two lines, and at the end: every line ran and the last record landed",
              rc == 0 and len(calls) == 7 and all(f"{x} rc=0" in r for x in "abc") and "SCRIPT" not in r and r.splitlines()[-1].startswith("VERDICT: PART-PASS"), f"{len(calls)} {r}")
        t = Test(d / "work", "ciproxy/beat", head, f"long :: echo half way; for i in $(seq 100); do git -C {d / 'origin.git'} show ciproxy/beat:RESULT.md > {d / 'seen'} 2>/dev/null && "
                 f"grep -q 'half way' {d / 'seen'} && git -C {d / 'origin.git'} show ciproxy/beat:logs/000.log | grep -q 'half way' && echo end && exit 0; sleep 0.1; done; exit 1", ["true"])
        t.beat = 0.3
        rc = t.run("refs/heads/handoff/x")
        r, seen = g("show", "ciproxy/beat:RESULT.md", c=d / "origin.git"), (d / "seen").read_text()
        check("a line that runs is reported while it runs, with its time, last line and log so far, and never as a verdict",
              rc == 0 and "long: NOT RUN to its end yet: running for 0 min, last line: half way" in seen and seen.endswith("VERDICT: INCOMPLETE\n"), seen)
        check("... its end replaces that, and its log is whole", "long rc=0" in r and "running for" not in r
              and g("show", "ciproxy/beat:logs/000.log", c=d / "origin.git").splitlines() == ["half way", "end"], r)
        # what a running line says last: cleaned before it is cut, and gone once the test has ended
        cut = ["x" * n + " " + s for s in ("https://user:" + "passwordlong@host.example/x", "someone.name" + "@example-host.com", "gh" + "s_0123456789abcdefABCD") for n in range(120, 161)]
        t = Test(d / "work", "ciproxy/cut", head, "long :: true", ["true"])
        told = []
        t.beat, t.publish = 0.1, lambda **k: told.append(t.record(False))
        for l in cut[::9]:
            t.plan = [("long", f"echo '{l}'; sleep 0.4", "suite")]
            t.part(0)
            t.rc = {}
        for l in cut:
            t.now = {0: (1, t.last(l))}
            told.append(t.record(False))
        t.plan, half = [("long", "echo whole; printf 'half https://user:" + "passwordlo'; sleep 0.4; echo 'ng@host.example/x'", "suite")], []
        t.publish = lambda **k: half.append(t.record(False) + t.logs["000"])
        t.part(0)
        check("a last line that is not ended yet is not published", half and all("last line: whole" in x and "half" not in x for x in half) and "half" in t.logs["000"], str(half[:1]))
        leaks = [r for r in told if re.search(r"user:p|name@|s_0123", r)]
        check("an address or a login cut in two by the end of the line is still taken out", sum("xxx" in r for r in told) > len(cut) and not leaks, str(leaks[:1]))
        k = d / "k2.py"
        k.write_text(f"import sys; sys.path.insert(0, {str(Path(__file__).resolve().parent)!r}); import whole; from pathlib import Path\n"
                     f"w = whole.Test(Path({str(d / 'work')!r}), 'ciproxy/killred', {head!r}, 'red :: echo FAIL x; exit 1\\nclosures :: echo rc=0 mutation rc=0; sleep 60', ['true'], every=0)\n"
                     f"w.beat = 0.3\nw.run('refs/heads/handoff/x')\n")
        p = subprocess.Popen([sys.executable, str(k)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(200):
            q = subprocess.run(["git", "show", "ciproxy/killred:RESULT.md"], cwd=d / "origin.git", capture_output=True, text=True).stdout
            if "mutation rc=0" in q:
                break
            time.sleep(0.1)
        p.terminate()
        p.wait(timeout=60)
        r = g("show", "ciproxy/killred:RESULT.md", c=d / "origin.git")
        check("ended from outside with a red before it: the running line is a plain NOT RUN, its words answer for no step",
              "mutation rc=0" in q and r.endswith("VERDICT: FAIL") and "closures: NOT RUN\n" in r and "mutation rc=0" not in r, r)
        (d / "slow").mkdir()
        (d / "slow/git").write_text(f'#!/bin/bash\nif [ "$1" = ls-remote ] && [ ! -e {d}/hung ]; then touch {d}/hung; exec sleep 77; fi\nexec {shutil.which("git")} "$@"\n')
        (d / "slow/git").chmod(0o755)
        t = Test(d / "work", "ciproxy/hang", head, "a :: true\nb :: true", ["true"], every=0)
        t.limit, t.env["PATH"] = {**t.limit, "ls-remote": 10}, f"{d / 'slow'}:{t.env['PATH']}"
        path, os.environ["PATH"], at = os.environ["PATH"], t.env["PATH"], time.time()
        rc = t.run("refs/heads/handoff/x")
        os.environ["PATH"] = path
        r = g("show", "ciproxy/hang:RESULT.md", c=d / "origin.git")
        check("a call to the remote that hangs is given up, and the test goes on", (d / "hung").exists() and time.time() - at < 70 and rc == 0 and "a rc=0" in r and "b rc=0" in r and "SCRIPT" not in r, r)
        plain = ("someone" + "@example.org", "gh" + "s_0123456789abcdefABCD", "https://user:" + "hunter2secret@example.org/x", "Authorization: Basic " + "dXNlcjpodW50ZXIyc2VjcmV0")
        def suite(*parts):
            (d / "suite.log").write_text("\n".join(parts) + "\n")
            return go(f"suite :: cat {d / 'suite.log'}; exit 1", "pip.sh")
        head_ = "########## python3 tests/{}.py ##########".format
        red = ">>> FAILED: python3 tests/{}.py".format
        passing = [head_("p"), "  FAIL (planted by a passing script)", "ALL 3 OTHER CHECKS PASSED"]
        real = [head_("x"), "  FAIL the real one  [got 1]", "  ok   a", "  ok   b", "  ok   c", "  ok   d", "1 of 9 FEATURE CHECKS FAILED", red("x")]
        rc, r = suite(*passing, *real)
        check("the failing check of a suite is printed with the 3 lines after it, a passing script's planted FAIL is not",
              rc == 1 and red("x") in r and re.search(r"    FAIL the real one  \[got 1\]\n    ok   a\n    ok   b\n    ok   c\n    the last lines of python3 tests/x\.py:\n", r) and "    |   ok   d\n" in r
              and "planted by a passing" not in r and "REASON: suite rc=1: FAIL the real one" in r, r)
        ended = ">>> ENDED BEFORE ITS SUMMARY: python3 tests/e.py (exit 3; last line reached:   ok   early)"
        rc, r = suite(*passing, *real, head_("e"), "  FAIL the early one", "  ok   early", ended)
        check("a script that ended before its summary stands beside another red one", "FAIL the early one" in r and ended in r and "FAIL the real one" in r, r)
        rc, r = suite(*real, head_("v"), "Traceback (most recent call last):", red("v"), "TEST NEVER RAN: tests/n.py is wired")
        check("a red script without a FAIL line, and one that never ran, are named", red("v") in r and "TEST NEVER RAN: tests/n.py" in r and "FAIL the real one" in r, r)
        rc, r = suite(*passing, head_("i"), "  FAIL before the inner summary", "ALL 3 pins PASSED", head_("inner"), "  ok   later", red("i"))
        check("a FAIL line before a red script's own inner summary or header stays", "FAIL before the inner summary" in r and "planted by a passing" not in r, r)
        rc, r = suite("  FAIL first", "ALL 3 pins PASSED", "  FAIL last", "2 of 9 CHECKS FAILED")
        check("without run.sh's lines every FAIL line stays, the last script's first", "FAIL first" in r and "REASON: suite rc=1: FAIL last" in r, r)
        rc, r = suite(head_("m"), *(x for k in range(52) for x in (f"  FAIL no {k}.", "  ok   between")), red("m"))
        check("many failures: each with the lines after it", all(re.search(rf"    FAIL no {k}\.\n    ok   between\n", r) for k in range(52)) and red("m") in r, r)
        rc, r = suite(head_("m"), *(f"  FAIL no {k}." for k in range(312)), red("m"))
        check("what is cut is counted", "and 12 more FAIL lines, all in logs/000.log" in r, r)
        rc, r = suite(*(f"  ok   {k}." for k in range(60)), "VERDICT: PASS", "it just stopped")
        check("a red script without any FAIL line: its last 40 lines, and none reads as a line of the record",
              "    | it just stopped\n" in r and "|   ok   22.\n" in r and "ok   21." not in r and len(re.findall(r"(?m)^\s*VERDICT:", r)) == 1, r)
        was, COVERAGE = COVERAGE, measuring
        (d / "work/tools/coverage").mkdir(parents=True, exist_ok=True)
        (d / "work/tools/coverage/coverage_tree.sh").write_text(
            "#!/bin/bash\nmkdir -p $W5P_WORK/out/logs; cd $W5P_WORK/out\nprintf '  FAIL the hidden one\\n  got 7\\n1 of 2 CHECKS FAILED\\n' > logs/bad.log; echo fine > logs/good.log\n"
            "printf 'bad\\t1\\t3\\ngood\\t0\\t3\\n' > scripts.tsv; echo 'ran tests/bad.py exit=1 wall=3s'; echo '{\"n\": 1}' > coverage.json\n")
        (d / "work/tools/coverage/coverage_tree.sh").chmod(0o755)
        t = Test(d / "work", "ciproxy/cov", head, '@coverage\ncoverage-ratchet :: : tests/coverage_ratchet.py; grep -q n "$RUNNER_TEMP/coverage/coverage.json" && grep -q n "$W5P_WORK/out/coverage.json"', ["true"])
        t.checkout, t.ensure = lambda *a: True, lambda: None  # the stub is no part of the tested commit
        rc = t.run("refs/heads/handoff/x")
        r = g("show", "ciproxy/cov:RESULT.md", c=d / "origin.git")
        log = g("show", "ciproxy/cov:logs/001-bad.log", c=d / "origin.git")
        check("a script that is red inside the coverage step is named with its FAIL line, its last lines and its log, the green one is not",
              "tests/bad.py exit=1 inside coverage" in r and "    FAIL the hidden one\n    got 7\n" in r and "    | 1 of 2 CHECKS FAILED" in r and "tests/good.py" not in r and "got 7" in log, r)
        check("the ratchet finds the coverage the step before it measured", re.search(r"(?m)^coverage-ratchet rc=0 ", r), r)
        COVERAGE = was
        (d / "work/tests").mkdir(exist_ok=True)
        stub = d / "stub"
        stub.mkdir()
        (stub / "run.sh").write_text(f"echo '  [10:12:07] ok     python3 tests/good.py (1210s)'; echo '  [10:12:08] FAILED python3 tests/bad.py (3s)'; echo \"note [10:12:09] ok     python3 tests/said.py (4s)\"\n")
        def runsh(plan):
            nonlocal n
            n += 1
            t = Test(d / "work", f"ciproxy/t{n}", head, plan, ["true"])
            t.env["PATH"] = f"{d / 'fakebin'}:{t.env['PATH']}"
            t.checkout, t.ensure = lambda *a: True, lambda: None
            rc = t.run("refs/heads/handoff/x")
            return rc, g("show", f"ciproxy/t{n}:RESULT.md", c=d / "origin.git")
        (d / "fakebin").mkdir()
        (d / "fakebin/python3").write_text(f"#!/bin/bash\necho \"$*\" >> {d / 'ran.txt'}\n")
        (d / "fakebin/python3").chmod(0o755)
        rc, r = runsh(f"good :: python3 tests/good.py\nbad :: python3 tests/bad.py\nsaid :: python3 tests/said.py\nother :: X=1 python3 tests/good.py\nrun.sh :: bash {stub}/run.sh # tests/run.sh")
        ran = (d / "ran.txt").read_text().split("\n")
        check("what run.sh ran to a pass is not run again and says so; what failed, was only quoted, or is another command runs",
              re.search(r"(?m)^good rc=0 \(1210 s, inside tests/run\.sh, logs/", r) and sorted(x for x in ran if x) == ["tests/bad.py", "tests/good.py", "tests/said.py"]
              and r.count("inside tests/run.sh") == 1 and r.index("run.sh rc=0") < r.index("good rc=0"), r + str(ran))
        rc, r = runsh(f"once :: test -f {d / 'sig'} || {{ touch {d / 'sig'}; kill -TERM $$; sleep 5; }}\ntwice :: kill -TERM $$; sleep 5")
        check("ended by signal 15: once more; twice is the box's, never a FAIL", re.search(r"(?m)^once rc=0 ", r) and "BOX: missing a quiet machine" in r and r.endswith("VERDICT: INCOMPLETE"), r)
        rc, r = runsh("judged :: echo 'FAIL it judged'; kill -TERM $$; sleep 5")
        check("... but what named a failure first is a FAIL", r.endswith("VERDICT: FAIL"), r)
        rc, r = go("env :: test \"$ENVPP\" = tests/hastub", "pip.sh")
        check("PYTHONPATH is CI's tests/hastub alone", re.search(r"(?m)^env rc=0 ", r), r)
        rc, r = go("mail :: echo 'FAIL " + " ".join(plain) + "'; exit 1", "pip.sh")
        log = g("show", f"ciproxy/t{n}:logs/000.log", c=d / "origin.git")
        check("a mail address, a token and a password reach neither the record nor the log",
              all(x not in r + log for x in ("someone@", "0123456789abcdef", "hunter2", "dXNlcjpod")) and "https://example.org/x" in log, r + log)
        rc, r = go("suite :: true", "pip.sh")
        check("the record names what the plan leaves to others", "NOTE the plan names no closures, no coverage, no stress, no mutation" in r, r)
        # killed half way
        t = d / "k.py"
        t.write_text(f"import sys; sys.path.insert(0, {str(Path(__file__).resolve().parent)!r}); import whole; from pathlib import Path\n"
                     f"w = whole.Test(Path({str(d / 'work')!r}), 'ciproxy/kill', {head!r}, 'a :: true\\nb :: sleep 60', ['true'], every=0)\nw.run('refs/heads/handoff/x')\n")
        p = subprocess.Popen([sys.executable, str(t)], stdout=subprocess.PIPE, text=True)
        p.stdout.readline()
        time.sleep(1)
        p.terminate()
        p.wait(timeout=60)
        r = g("show", "ciproxy/kill:RESULT.md", c=d / "origin.git")
        check("ended from outside: what ran is published, INCOMPLETE", "a rc=0" in r and "b: NOT RUN" in r and r.endswith("VERDICT: INCOMPLETE"), r)
        # a conflict
        (d / "work/kept").write_text("theirs\n")
        g("checkout", "-q", "-B", "side", head)
        (d / "work/kept").write_text("theirs\n")
        g("commit", "-qam", "side")
        side = g("rev-parse", "HEAD")
        g("push", "-q", "origin", "side:refs/heads/handoff/y")
        g("checkout", "-q", "-B", "main", head)
        (d / "work/kept").write_text("ours\n")
        g("commit", "-qam", "main moves")
        g("push", "-q", "origin", "main")
        t = Test(d / "work", "ciproxy/c", side, "suite :: true", ["true"], every=0)
        rc = t.run("refs/heads/handoff/y")
        r = g("show", "ciproxy/c:RESULT.md", c=d / "origin.git")
        check("a conflict with main names the files, INCOMPLETE", rc == 3 and "CONFLICT with main in: kept" in r and r.endswith("VERDICT: INCOMPLETE"), r)
        g("checkout", "-q", "-f", "-B", "main", "origin/main")
        run_sh = ('run() {\n    run_always "$@"\n}\n  run_always "$PYTHON" tests/closure.py selftest\n  run "$PYTHON" tests/a.py\n'
                  '    run "$PYTHON" tests/golden.py\n    run "$PYTHON" tests/env_drift.py --all "$GOLDEN_REF"\n  run node tests/card.mjs\n')
        (d / "work/tests/run.sh").write_text(run_sh)
        (d / "work/tests/a.py").write_text("")
        (d / "work/tests/card.mjs").write_text("")
        (d / "work/tests/env_drift.py").write_text("")
        (d / "work/tests/closure.py").write_text("raise SystemExit('FAIL the run-always line')\n")
        g("add", "-A")
        g("commit", "-qm", "a suite")
        g("push", "-q", "origin", "main", "main:refs/heads/handoff/z")
        head = g("rev-parse", "HEAD")
        got = [c.split('"$PINNED" ', 1)[1] for c in gate(run_sh)]
        check("the list is read from tests/run.sh: run-always lines in, golden.py's drift twin in its place",
              got == ["python3 tests/closure.py selftest", "python3 tests/a.py", 'python3 tests/env_drift.py --all "$PINNED"', "node tests/card.mjs"], str(got))
        check("the parts cover the list once", sorted(gate(run_sh, "1/2") + gate(run_sh, "2/2")) == sorted(gate(run_sh)))
        try:
            gate("  run bash tests/new.sh\n")
            check("a run line of an unknown form is refused", False)
        except SystemExit as e:
            check("a run line of an unknown form is refused", "does not know" in str(e))
        rc, r = go("python3 tests/a.py", "pip.sh")
        check("PLANTED a list of script names typed by hand: it never names closure.py selftest, and is no PASS",
              rc == 0 and "closure.py" not in r and "\nVERDICT: PART-PASS" in r and "run.sh" in r, r)
        n_t = Test(d / "work", "ciproxy/g", head, "@gate", ["bash", str(d / "pip.sh")])
        rc = n_t.run("refs/heads/handoff/z")
        r = g("show", "ciproxy/g:RESULT.md", c=d / "origin.git")
        check("@gate on the same head is red on the run-always line, and every expected script has its rc",
              rc == 1 and re.search(r"tests/closure\.py selftest rc=1", r) and all(f"{c} rc=" in r for c in gate(run_sh)) and r.endswith("VERDICT: FAIL"), r)
        COVERAGE = measuring
    print("SELF-TEST", "FAIL" if bad else "PASS")
    return 1 if bad else 0


def main() -> int:
    if sys.argv[1:2] == ["--self-test"]:
        return self_test()
    if sys.argv[1:2] == ["list"]:
        a = argparse.ArgumentParser()
        a.add_argument("--part", default="")
        a.add_argument("--repo", default=".")
        a = a.parse_args(sys.argv[2:])
        print("\n".join(gate((Path(a.repo) / "tests/run.sh").read_text(), a.part)))
        return 0
    if sys.argv[1:2] == ["order"]:
        print("\n".join(f"{k:9} {n}" for n, _, k in parse(Path(sys.argv[2]).read_text())))
        return 0
    p = argparse.ArgumentParser()
    p.add_argument("verb", choices=["run"])
    for a in ("--ref", "--head", "--from", "--plan"):
        p.add_argument(a, required=True, dest=a.strip("-") if a != "--from" else "source")
    p.add_argument("--repo", default=".")
    p.add_argument("--no-merge", action="store_true")
    a = p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", a.head):
        sys.exit("--head takes the full 40 characters")
    text = Path(a.plan).read_text()
    if not parse(text):
        sys.exit("the plan is empty")
    source = a.source if a.source.startswith("refs/") else f"refs/heads/{a.source}"
    return Test(Path(a.repo).resolve(), a.ref.removeprefix("refs/heads/"), a.head, text).run(source, not a.no_merge)


if __name__ == "__main__":
    sys.exit(main())
