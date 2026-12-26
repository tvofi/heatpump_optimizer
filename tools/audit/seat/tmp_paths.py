#!/usr/bin/env python3
"""Refuse a tracked script, workflow or decision record that depends on a temp or machine path.

    python3 -I tools/audit/seat/tmp_paths.py --check [--ref <commit>]
    python3 -I tools/audit/seat/tmp_paths.py --self-test

WHY THIS EXISTS. On 2026-10-03 a temp cleanup deleted /private/tmp/audit-7. Three
tracked seat scripts kept their state there (ci-watch.sh, handoff_push.sh,
merge_pr.sh), decision 0012 cited a design note there, and the seat interpreter
the ~/hpo-seats shims ran lived there with no recipe anywhere. The owner's
ruling the same day: a tool the programme reruns is a tracked file, and a
session-local copy is a defect. This is the mechanical half of that ruling.

WHAT IT SCANS, at <ref> (default HEAD) through `git grep`, so a ref can be
graded without a checkout: `.github/workflows/*.yml`, `dev/governance/decisions/*.md`
(and `docs/decisions/*.md`, their home before the lift),
`.claude/settings.json` (its hooks run commands). It also scans every `.sh .py .mjs .js
.cjs` under `tools/`, `tests/`, `.claude/` and `dev/audit/harnesses/` plus the
seat shims. It skips the write-once round evidence under `dev/audit/rounds/`
and `dev/audit/waves/`, and under their homes before the move (the pattern in
`scope` below), which records where things were. Policy prose (briefs,
rules, skills) is not scanned: it names paths to explain them. The mutation
ledger's JSON (`tests/mutation_ledger/`) is scanned too, but only the lines
added since the merge base with origin/main (the first parent on main), and
for any temp, home or seat-directory path: see `ledger_refusals`. Pull-request
bodies are not scanned: fixer.md step 3 cites the finder's out-of-tree harness
by its path on purpose.

WHAT IT REFUSES, one line per hit (`path:line: [class] text`); every match is
judged on its own, never excused by something else on its line:
  private-tmp      `/private/tmp` -- macOS-only and wiped by a cleanup;
  tmp              `/tmp` with a fixed name: a path under it (an f-string's
                   `{name}` included), or the bare root joined, concatenated,
                   pathlib-`/`-ed or `${X ?? '/tmp'}/`-suffixed with a literal,
                   or assigned to a variable;
  tmpdir-fixed     `$TMPDIR`, `${TMPDIR:-...}`, `os.environ["TMPDIR"]`,
                   `os.environ.get("TMPDIR"...)` or `tempfile.gettempdir()`
                   followed by a fixed name: a path component, `+ "..."`,
                   `, "..."` (a join) or `) / "..."` (pathlib);
  home-abs         `/Users/<name>/` or `/home/<name>/` -- one machine's home;
  home-instrument  `~/`, `$HOME/` or `${HOME}/` reaching a script or a bin/ dir:
                   an instrument run from outside the tree.

WHAT IT ALLOWS, each by a stated rule, never silently:
  bare root        `/tmp` or `/private/tmp` named alone (prose, a list of temp
                   roots, a fallback default) with no fixed name attached;
  ephemeral        a per-process name (`$$`, `XXXXXX`, `$BASHPID`, `$RANDOM`)
                   inside the same path word as the match;
  runner           a temp path in `.github/workflows/`: a runner is a fresh VM
                   per job, so its /tmp dies with the job by construction;
  lease            exactly `/tmp/hpo-gate.lock`, the shared gate lease
                   `.claude/rules/gate-scoping.md` defines, with nothing appended;
  state            `$HOME/.local/state/hpo`, the documented state root the seat
                   tools default to (seat_venv.sh), outside every temp dir;
  cloud            `/home/user/heatpump_optimizer` and `/home/user/wt/`, the
                   fixed roots of the cloud seat image (cloud-setup.sh);
  ALLOW below      an exact (file, text) pair with its reason. An entry that
                   matches no hit is itself refused, so the list cannot rot into
                   a blanket exemption.

WHAT IT DOES NOT CATCH, so a green run is not read as more than it is. It
misses a path assembled across lines (a root in one variable, its name added
later), and one built from pieces that never spell a root (`"/" + "tmp"`,
`chr()`, a `printf` format). It misses a temp root reached through a variable
not named TMPDIR, one read from a config file or the environment at run time,
and any path in a file outside the scope above. It detects the literal shapes that broke on 2026-10-03 and the
gaming shapes #1879's two review rounds measured. It is not a proof, and review
owns the rest (`fix-review.md` step 9).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SELF = "tools/audit/seat/tmp_paths.py"
# What spells a home directory is ref_privacy.py's (its one owner, #2310).
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_privacy  # noqa: E402

CLASSES = (
    ("private-tmp", re.compile(r"/private/tmp(?![\w-])")),
    ("tmp", re.compile(r"(?<![\w}\-:./])/tmp(?![\w-])")),
    # The temp dir by its variable or its API, followed by a FIXED name: a path
    # component, a concatenation or an os.path.join argument.
    ("tmpdir-fixed", re.compile(
        r"(?:\$\{TMPDIR(?::-[^}]*)?\}|\$TMPDIR\b|tempfile\.gettempdir\(\)|os\.environ(?:\.get)?\(\s*[\"']TMPDIR[\"'][^)]*\)"
        r"|os\.environ\[\s*[\"']TMPDIR[\"']\s*\])"
        r"(?=\s*(?:/|\+\s*[\"']|,\s*[\"']|\)\s*/\s*[\"']))")),
    ("home-abs", re.compile(ref_privacy.HOME_DIR + "/")),
    ("home-instrument", re.compile(r"(?:~|\$HOME|\$\{HOME\})/[^\s'\"`)]*(?:\.(?:sh|py|mjs|js)\b|/bin\b)")),
)
TEMP_CLASSES = ("private-tmp", "tmp", "tmpdir-fixed")
EPHEMERAL = ("$$", "XXXXXX", "$BASHPID", "$RANDOM")
TOKEN_END = re.compile(r"[\s\"'`;,()\[\]]")

# (file, text the line must contain, reason). Exact and per file.
ALLOW = (
    ("tools/pr/ci_predict.py", 'PR_BODY = "/tmp/pr-body.md"', "the runner-side file CI's pr-contract job writes and the predictor stands in for (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", '"/tmp/pr-commits.tsv": "empty"', "the runner-side file CI's pr-contract job writes and the predictor stands in for (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", '/tmp/pr-author.txt', "the runner-side file CI's pr-contract job writes and the predictor stands in for (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", '"/tmp/pr-commits.tsv": ""', "the runner-side file CI's pr-contract job writes and the predictor stands in for (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", '"/tmp/pr-existing.txt": paths(', "the runner-side file CI's pr-contract job writes and the predictor stands in for (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", 'bash p/pre.sh $INTENDED < /tmp/pr-body.md', "the runner-side file CI's pr-contract job writes, planted in the graders self-test's pr-contract-shaped workflow (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/ci_predict.py", 'p/lint.py --pr-body /tmp/pr-body.md', "the runner-side file CI's pr-contract job writes, planted in the graders self-test's pr-contract-shaped workflow (R10-FLY-CIPREDICT-RESTORING)"),
    ("tools/pr/gh_comment.py", "/private/tmp/claude-501/heatpump-optimizer-orchestrator/out/sync-201.md",
     "the literal body path of the #541 defect, kept as the fixture the poster must refuse"),
    ("tools/pr/gh_comment.py", '"/private/tmp/x/out/body.md"', "a fixture path the poster's self-test feeds it"),
    ("tools/pr/gh_comment.py", 'in_shared_root("/tmp/body.md")', "the self-test arm refusing a body directly in /tmp"),
    ("tools/pr/app_comment.sh", "evidence: /private/tmp/x/review-", "a self-test fixture verdict's evidence line"),
    ("tools/pr/app_approve.sh", "evidence: /tmp/", "self-test fixtures of the evidence gate's path refusals"),
    ("tools/pr/app_approve.sh", "`/tmp/../`", "a comment on the dot-segment refusal"),
    ("tools/pr/app_approve.sh", "REFUSE: /tmp/../", "a self-test arm's name"),
    ("tools/pr/prepr.sh", "shared_root /tmp/body.md", "the self-test arm refusing a body directly in /tmp"),
    ("tools/audit/worktree_gc.sh", "/tmp/hpo-orch", "the seats' scratch root: worktrees that are meant to die, which this tool collects"),
    ("tests/card.mjs", "/tmp/plandata.json", "the legacy payload path the card accepts only as a loud last resort"),
    ("tests/entities.py", "> /tmp/pr-reds.txt", "pins pr-contract.yml's runner-side derivation by its text"),
    ("tests/entities.py", '"> /tmp/pr-alerts.txt" in _PC_WAIT', "pins pr-contract.yml's runner-side code-scanning wait output by its text (R10-CI-LAYOUT P2b, U6)"),
    ("tests/entities.py", "/tmp/pr-reds.txt` fail-closed", "the docstring of that pin"),
    ("tests/entities.py", "`gh api ... | jq ... > /tmp/pr-reds.txt`", "the comment over that pin"),
    ("tests/entities.py", '"HPO_PLANDATA": "/tmp/plandata"', "a fixture environment for the plan-data path check"),
    ("tests/stress.py", "> /tmp/memory-half.json", "a comment showing a one-off command's output file"),
    ("tests/doc_claims.py", 'pathlib.Path(tempfile.gettempdir()) / "no-such-build.mjs"',
     "a fixture path that must NOT exist: the check drives a missing site builder"),
    ("tests/ha_floor.py", 'default=Path(tempfile.gettempdir()) / "ha-floor-cache"',
     "a disposable download cache, overridable by --cache; losing it costs a re-download, not state"),
    ("tools/policy/friction_issues.mjs", "process.env.RUNNER_TEMP ?? '/tmp'}/friction-issue-body.md",
     "a workflow program: RUNNER_TEMP is set on the runner; /tmp is a one-shot body's local fallback"),
    ("tests/plan_view.py", '"/tmp", "plandata-%s.json" % hashlib.sha256',
     "the plan payload named per checkout by a hash, overridable by HPO_PLANDATA (dev/audit/README.md)"),
    ("tools/audit/seat/ci_probe.py", '"see /tmp/" + "claude-1000/x"',
     "a self-test fixture: the dismissal message whose session scratch path ci_probe must refuse"),
    ("dev/audit/harnesses/ci3885_queue.py", "(default $TMPDIR/ci3885_queue)",
     "the docstring of the cache default below"),
    ("dev/audit/harnesses/ci3885_queue.py", 'os.path.join(os.environ.get("TMPDIR", "/tmp"), "ci3885_queue")',
     "a disposable API-response cache, overridable by --cache; losing it costs a re-fetch, not state"),
    ("dev/audit/harnesses/r10_card_evidence_kinds.py", 'CIT = re.compile(r"((?:/home/user/[^/\\s]+/)?',
     "a citation pattern matching the cloud checkout prefix, which resolve() strips; no path is opened"),
    ("dev/audit/harnesses/r10_card_evidence_kinds.py", 'p = re.sub(r"^/home/user/[^/]+/", "", p)',
     "strips that prefix from a citation; no path is opened"),
    ("dev/audit/harnesses/r10_fly_nightly_hb.py", "c=/tmp/hpo-spy-calls;",
     "a wrapper script run inside the throwaway HA container, whose /tmp dies with it (as a runner's)"),
    ("dev/audit/harnesses/r10_fly_nightly_hb.py", "c=/tmp/hpo-side-calls;",
     "a wrapper script run inside the throwaway HA container, whose /tmp dies with it (as a runner's)"),
    ("dev/audit/harnesses/r10_nightly_pyspy_retry.py", "c=/tmp/hpo-pyspy-calls",
     "a wrapper script run inside the throwaway HA container, whose /tmp dies with it (as a runner's)"),
    ("dev/audit/harnesses/r10_raise_paths.sh", "pr-contract's blocks write /tmp/pr-*, as on a runner.",
     "the comment over the two lines below"),
    ("dev/audit/harnesses/r10_raise_paths.sh", "cp \"$body\" /tmp/pr-body.md && printf 'hpo-author[bot]' > /tmp/pr-author.txt && : > /tmp/pr-reds.txt",
     "the inputs pr-contract.yml's extracted run blocks read at their runner-fixed names"),
    ("dev/audit/harnesses/r10_raise_paths.sh", "rm -f /tmp/pr-title.txt",
     "the input pr-contract.yml's extracted run blocks read at its runner-fixed name"),
    ("dev/audit/harnesses/r11_why_hover_fit.mjs", 'path.join("/tmp", `plandata-${createHash("sha256")',
     "the plan payload tests/plan_view.py writes, named per checkout by a hash, overridable by HPO_PLANDATA"),
    (SELF, "", "this file names every class in its own patterns, docstring and fixtures"),
)


def scope(path: str) -> bool:
    if re.match(r"tools/audit/(?:round\d+|handoff|w5-[^/]*)/|dev/audit/(?:rounds|waves)/", path):
        return False
    return bool(re.match(r"\.github/workflows/[^/]+\.ya?ml$", path)
                or re.match(r"(?:docs|dev/governance)/decisions/[^/]+\.md$", path)
                or re.match(r"(?:tools|tests|\.claude|dev/audit/harnesses)/.*\.(?:sh|py|mjs|js|cjs)$", path)
                or re.match(r"tools/audit/seat/shims/", path)
                or path == ".claude/settings.json")


def token(text: str, m: re.Match) -> str:
    """The match through the end of its path word: what a per-process marker must be IN."""
    end = TOKEN_END.search(text, m.end())
    return text[m.start(): end.start() if end else len(text)]


def bare_root_used(text: str, m: re.Match) -> bool:
    """A bare /tmp or /private/tmp that a fixed name is attached to on the same line.
    That is one joined with a literal that is not itself a root, concatenated, closing a
    `${X ?? '/tmp'}/name` fallback, or assigned to a variable for later use."""
    rest = text[m.end():]
    return bool(re.match(r"/?[\"'`]?\s*(?:\+\s*[\"'`]|,\s*[\"'`](?!/))", rest)
                or re.match(r"[\"'`]\s*\}\s*/[\w.-]", rest)
                or re.match(r"[\"'`]\s*\)\s*/\s*[\"'`]", rest)
                or re.search(r"[\w}]=\s*[\"'`]?$", text[:m.start()]))


def allowed_by_rule(path: str, cls: str, text: str, m: re.Match) -> bool:
    """Each match is judged on its own, never by what else its line carries."""
    tok = token(text, m)
    if cls in ("tmp", "private-tmp") and not re.match(r"/[\w.${-]", text[m.end():]) and not bare_root_used(text, m):
        return True  # the root itself, named in prose or a list of roots, gets no fixed name here
    if cls in TEMP_CLASSES and any(e in tok for e in EPHEMERAL):
        return True
    if cls in TEMP_CLASSES and path.startswith(".github/workflows/"):
        return True
    if cls == "tmp" and tok.rstrip(".:") == "/tmp/hpo-gate.lock" and not re.match(r"[\"'`]?\s*\+", text[m.start() + len(tok):]):
        return True
    if cls == "home-instrument" and ".local/state/hpo" in m.group(0):
        return True
    if cls == "home-abs" and re.match(ref_privacy.CLOUD_ROOTS, text[m.start():]):
        return True
    return False


def classify(lines: list[tuple[str, int, str]], allow=ALLOW) -> tuple[list[str], list[str]]:
    """(refusals, stale allow entries) for (path, line, text) hits."""
    used = set()
    bad = []
    for path, n, text in lines:
        if not scope(path):
            continue
        for cls, rx in CLASSES:
            if all(allowed_by_rule(path, cls, text, m) for m in rx.finditer(text)):
                continue  # no match, or every match excused by a rule
            hit = [i for i, (f, t, _) in enumerate(allow) if f == path and t in text]
            if hit:
                used.update(hit)
                continue
            bad.append(f"{path}:{n}: [{cls}] {text.strip()[:140]}")
    stale = [f"{f}: {t!r} ({why})" for i, (f, t, why) in enumerate(allow) if i not in used]
    return bad, stale


def hits(root: Path, *args: str) -> list[tuple[str, int, str]]:
    """`git grep -n` as (path, line, text). Its records end at "\\n" alone: a form
    feed or U+2028 is part of the line, and bytes that are no UTF-8 are replaced."""
    r = subprocess.run(["git", "grep", "-n", "-I", "-E", *args], cwd=root, capture_output=True)
    if r.returncode not in (0, 1):
        raise SystemExit(f"tmp_paths: git grep failed: {r.stderr.decode(errors='replace').strip()}")
    out = []
    for line in r.stdout.decode(errors="replace").split("\n"):
        if line:
            _, path, n, text = line.split(":", 3)  # "<ref>:<path>:<n>:<text>"
            out.append((path, int(n), text.rstrip("\r")))
    return out


def grep(ref: str, root: Path = ROOT) -> list[tuple[str, int, str]]:
    """Every candidate line in the tree at <ref>. No pathspec: scope() is the one
    owner of what is scanned, so a root it admits cannot go unread (#4598)."""
    return hits(root, r"/tmp|/Users/|/home/|~/|\$HOME/|\$\{HOME\}/|TMPDIR|gettempdir", ref)


# The mutation ledger's rows are data, not scripts, and their `reason` is the
# one free-text field: a disposition's provenance. A machine path there names
# a probe no other seat can run, which is fixer.md step 18's defect in the one
# tracked place the script scope above never reads (#2025, #2010). Any path
# under a temp root, a home or a seat directory is refused. Only the lines a
# diff adds are judged, by their text, so main's stock is not charged to every
# branch and a row the ledger re-keys keeps its line.
LEDGER = "tests/mutation_ledger"
MACHINE = re.compile(r"/private/tmp/|(?<![\w.~-])/tmp/|(?!" + ref_privacy.CLOUD_ROOTS + ")" + ref_privacy.HOME_DIR + "/"
                     r"|(?<![\w/])~/|\$\{?HOME\}?/|(?<![\w.-])hpo-seats/")


def ledger_refusals(lines: list[tuple[str, int, str]], was: set[str]) -> list[str]:
    """A refusal per ledger line naming a machine path, unless the base had that line."""
    out = []
    for path, n, text in lines:
        m = MACHINE.search(text)
        if m and text.strip() not in was:
            out.append(f"{path}:{n}: [ledger-machine-path] {token(text, m)}")
    return out


def ledger_lines(ref: str, root: Path = ROOT) -> list[tuple[str, int, str]]:
    return hits(root, r"/tmp/|/Users/|/home/|~/|\$\{?HOME|hpo-seats/", ref, "--", LEDGER)


def ledger_base(ref: str, root: Path = ROOT) -> str | None:
    """The merge base with origin/main; on main itself (a push) the first parent."""
    def rev(*a: str) -> str | None:
        p = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
        return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else None
    base = rev("merge-base", "origin/main", ref)
    if base and base == rev("rev-parse", ref):
        base = rev("rev-parse", "--verify", "--quiet", f"{ref}^1")
    return base


def self_test() -> int:
    passed = failed = 0

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + cond, failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    def one(path: str, text: str, allow=()) -> list[str]:
        return classify([(path, 1, text)], allow)[0]

    s = "tools/audit/seat/x.sh"
    check("a state dir under /private/tmp is refused", one(s, "S=/private/tmp/audit-7/ci-watch-state") != [])
    check("a fixed /tmp state name is refused", one(s, "KEEP=/tmp/hpo-ev") != [])
    check("a home path is refused", one(s, "cd /Users/someone/heatpump_optimizer") != [])
    check("an instrument run from ~ is refused", one(s, "bash ~/hpo-seats/bin/mergewhen.sh 1 2") != [])
    check("an instrument run from $HOME is refused", one(s, 'export PATH=$HOME/hpo-seats/bin:$PATH') != [])
    check("a decision record citing /private/tmp is refused",
          one("docs/decisions/0012-x.md", "(`/private/tmp/audit-7/r8prog/design.md`)") != [])
    # The governance lift moved the decisions under dev/governance/ and the
    # scope kept only the old directory, so every decision went unscanned and
    # the check above, on the old path, stayed green (#1990's RCA, round 3).
    check("a decision record at its lifted home citing /private/tmp is refused",
          one("dev/governance/decisions/0012-x.md", "(`/private/tmp/audit-7/r8prog/design.md`)") != [])
    check("a workflow invoking a ~/ instrument is refused", one(".github/workflows/x.yml", "run: bash ~/tools/x.sh") != [])
    check("a repo-relative path passes (null control)", one(s, "bash tools/audit/seat/remerge_main.sh") == [])
    check("a $TMPDIR default passes", one(s, 'f="${TMPDIR:-/tmp}/body_push.$$"') == [])
    check("a per-process temp name passes", one(s, "x >/tmp/prepr-policy.$$ 2>&1") == [])
    check("a runner's /tmp in a workflow passes", one(".github/workflows/x.yml", "> /tmp/pr-body.md") == [])
    check("the gate lease passes", one("tests/x.py", 'LOCK = "/tmp/hpo-gate.lock"') == [])
    check("the lease does not excuse another /tmp name on its line",
          one("tests/x.py", "/tmp/hpo-gate.lock and /tmp/state") != [])
    check("the state root passes", one(s, 'exec "${HPO_STATE_DIR:-$HOME/.local/state/hpo}/venv-ci/bin/python3"') == [])
    check("the cloud checkout root passes", one(s, "REPO=${HPO_REPO:-/home/user/heatpump_optimizer}") == [])
    check("round evidence is out of scope", one("dev/audit/rounds/round9/D1/x.py", "/private/tmp/audit-7/x") == [])
    check("a harness under dev/audit/harnesses is scanned and a wave record is not",
          one("dev/audit/harnesses/x.py", "/private/tmp/audit-7/x") != []
          and one("dev/audit/waves/w5/x.sh", "/private/tmp/audit-7/x") == [])
    # #4598: the check above drives classify() alone, so it stayed green while
    # grep()'s pathspec never read dev/audit/harnesses/. This arm drives --check
    # itself over a committed tree, so the scan and the exit code are both
    # pinned (#4615). There is one commit per branch of scope(), each holding one planted
    # path it must refuse, then what it must pass.
    import contextlib  # noqa: PLC0415 - the self-test's alone
    import io  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init  # noqa: PLC0415 - tests/, on sys.path above
    plant = 'S = "/private/tmp/audit-7/x"\nrun: bash ~/hpo-seats/bin/x.sh\n'  # the second line for a workflow (runner rule)
    scanned = (".github/workflows/x.yml", "docs/decisions/0001-x.md", "dev/governance/decisions/0001-x.md",
               "tools/x.py", "tests/x.sh", ".claude/x.mjs", "dev/audit/harnesses/x.py",
               "tools/audit/seat/shims/x", ".claude/settings.json")
    with tempfile.TemporaryDirectory() as repo:
        env = throwaway_git_init(repo, "-q")

        def git(*a: str) -> None:
            subprocess.run(["git", *a], cwd=repo, env=env, check=True, capture_output=True)

        def cli(f: str, body: str | bytes, allow=()) -> tuple[int, str]:
            """--check of a commit adding only <f> to the clean one."""
            git("checkout", "-q", "--detach", "origin/main")
            (Path(repo) / f).parent.mkdir(parents=True, exist_ok=True)
            (Path(repo) / f).write_bytes(body.encode() if isinstance(body, str) else body)
            git("add", "-A")
            git("commit", "-qm", "plant")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main(["--check", "--ref", "HEAD"], Path(repo), allow)
            return rc, out.getvalue()

        git("commit", "-qm", "clean", "--allow-empty")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        for f in scanned:
            rc, out = cli(f, plant)
            check(f"--check refuses a plant in {f}, rc 1", rc == 1 and f"REFUSE {f}:" in out)
        # git grep prints a hit line's own bytes: a form feed or U+2028 is not a
        # line end there, and a byte that is no UTF-8 must not stop the scan.
        odd = 'A = "/private/tmp/audit-7/a\f\u2028b"\n'.encode() + b'B = "/private/tmp/audit-7/\xff"\n'
        try:
            rc, out = cli("tools/x.py", odd)
        except (ValueError, UnicodeError) as err:
            rc, out = 0, type(err).__name__
        check("--check refuses both lines holding a form feed, U+2028 or a non-UTF-8 byte",
              rc == 1 and "REFUSE tools/x.py:1:" in out and "REFUSE tools/x.py:2:" in out)
        try:
            hits(Path(repo), "x", "no-such-ref")
            refusal = ""
        except SystemExit as err:
            refusal = str(err)
        check("a git grep that fails is refused with git's own words, never read as no hit",
              refusal.startswith("tmp_paths: git grep failed: fatal:"))
        rc, out = cli("dev/audit/waves/w5/x.sh", plant)
        check("--check does not refuse a wave record, rc 0 (null control)", rc == 0 and "REFUSE" not in out)
        rc, out = cli("tools/x.py", "S = 1\n")
        check("--check passes a clean commit, rc 0 (null control)", rc == 0)
        rc, out = cli(LEDGER + "/x.json", plant)
        check("--check refuses a machine path a commit adds to the ledger, rc 1", rc == 1 and "ledger-machine-path" in out)
        rc, out = cli("tools/x.py", "S = 1\n", (("tools/x.py", "nowhere", "why"),))
        check("--check refuses a stale allow entry, rc 1", rc == 1 and "STALE ALLOW" in out)
    allow = ((s, "/tmp/fixture", "why"),)
    check("an allow entry excuses only its own file", one(s, "/tmp/fixture", allow) == []
          and one("tools/audit/seat/y.sh", "/tmp/fixture", allow) != [])
    check("an allow entry that matches nothing is reported stale",
          classify([(s, 1, "nothing here")], allow)[1] != [] and classify([(s, 1, "/tmp/fixture")], allow)[1] == [])
    # The gaming shapes of #1879's round-1 review (attack/tpgame.py), each a refusal.
    for name, f, t in (
            ("an env default to /tmp with a fixed name", s, "S=${TMPDIR:-/tmp}/audit-7/ci-watch-state"),
            ("$TMPDIR with a fixed name", s, "S=$TMPDIR/audit-7"),
            ("a variable holding /private/tmp", s, "T=/private/tmp; S=$T/audit-7/state"),
            ("os.path.join over /tmp", "tools/x.py", 'S = os.path.join("/tmp", "audit-7", "state")'),
            ("tempfile.gettempdir() plus a fixed name", "tools/x.py", 'S = tempfile.gettempdir() + "/audit-7"'),
            ("os.path.join over gettempdir()", "tools/x.py", 'S = os.path.join(tempfile.gettempdir(), "audit-7")'),
            ("a concatenation", "tools/x.py", 'S = "/private" + "/tmp/" + "audit-7"'),
            ("$$ elsewhere on the line", s, "S=/private/tmp/audit-7/state; L=/tmp/lock.$$"),
            ("$$ in a comment", s, "S=/private/tmp/audit-7/state  # not $$"),
            ("the lease name with a suffix concatenated", "tests/x.py", 'LOCK = "/tmp/hpo-gate.lock" + "/../audit-7"'),
            ("/home/user outside the cloud checkout", s, "S=/home/user/state-that-dies"),
            ("pathlib's / over Path(\"/tmp\")", "tools/x.py", 'S = Path("/tmp") / "audit-7"'),
            ("an f-string under /tmp", "tools/x.py", 'S = f"/tmp/{name}"'),
            ("os.environ[\"TMPDIR\"] plus a fixed name", "tools/x.py", 'S = os.environ["TMPDIR"] + "/audit-7"'),
            ("pathlib's / over gettempdir()", "tools/x.py", 'S = Path(tempfile.gettempdir()) / "audit-7"'),
            ("a hook command in settings.json", ".claude/settings.json", '"command": "bash /tmp/hook.sh"')):
        check(f"refused: {name}", one(f, t) != [])
    check("an env default with a per-process name passes", one(s, 'mktemp -d "${TMPDIR:-/tmp}/app_approve.XXXXXX"') == [])
    check("a bare $TMPDIR handed to mktemp passes", one(s, 'mktemp -p "${TMPDIR:-/tmp}"') == [])
    check("a list of temp roots passes", one("tools/x.py", 'ROOTS = ("/tmp", "/private/tmp", "/var/tmp")') == [])
    check("prose naming /tmp passes", one("tests/x.py", "# it used to sit in /tmp and vanish on reboot.") == [])
    check("a TMPDIR fallback to the bare root passes", one("tests/x.py", 'tmp = Path(os.environ.get("TMPDIR", "/tmp"))') == [])
    check("refused: a fixed name after a `?? '/tmp'` fallback", one("tools/x.mjs", "f(`${process.env.X ?? '/tmp'}/body.md`)") != [])
    check("the cloud worktree root passes", one(s, "git worktree add /home/user/wt/${branch}") == [])
    # R9-RO-9a: a mutation-ledger `reason` naming a machine path (#2025, #2010:
    # a triage citing a probe under one seat's scratch, which no reader can
    # run). The ledger is judged on the lines a diff ADDS, by content, so the
    # stock main already carries is not charged to every branch.
    led = "tests/mutation_ledger/killed_by/x.py/f.GUARD_OFF.0.json"
    ledger_new = globals().get("ledger_refusals", lambda lines, was: [])
    for name, t in (("a seat scratch driver", '"reason": "driver /Users/me/hpo-seats/s1/drive.py"'),
                    ("a /private/tmp probe", '"reason": "probe /private/tmp/x/probe.py"'),
                    ("a fixed /tmp name", '"reason": "log in /tmp/drive.log"'),
                    ("a seat dir without a root", '"reason": "see ~/hpo-seats/r9/drive.py"')):
        check(f"a ledger reason citing {name} is refused", ledger_new([(led, 5, t)], set()) != [])
    check("a ledger reason citing a tracked path passes (null control)",
          ledger_new([(led, 5, '"reason": "killed by tests/features.py at 04805baa"')], set()) == [])
    check("a ledger line main already carries is not charged to the diff (stock)",
          ledger_new([(led, 5, '"reason": "driver /Users/me/hpo-seats/s1/drive.py"')],
                     {'"reason": "driver /Users/me/hpo-seats/s1/drive.py"'}) == [])
    check("the same line under another ledger file is still stock (a re-key moves it)",
          ledger_new([(led.replace("f.", "g."), 9, '  "reason": "driver /Users/me/hpo-seats/s1/drive.py"')],
                     {'"reason": "driver /Users/me/hpo-seats/s1/drive.py"'}) == [])
    print(f"tmp_paths self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str], root: Path = ROOT, allow=ALLOW) -> int:
    """`root` and `allow` are the self-test's: a throwaway repository holds no allow-listed line."""
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] != ["--check"]:
        print(__doc__)
        return 2
    ref = argv[argv.index("--ref") + 1] if "--ref" in argv else "HEAD"
    bad, stale = classify(grep(ref, root), allow)
    base = ledger_base(ref, root)
    if base is None:
        print(f"tmp_paths: ledger SKIP -- no merge base with origin/main and no parent of {ref}")
    else:
        bad += ledger_refusals(ledger_lines(ref, root), {t.strip() for _, _, t in ledger_lines(base, root)})
    for b in bad:
        print("REFUSE", b)
    for s in stale:
        print("STALE ALLOW", s)
    print(f"tmp_paths: {len(bad)} refused, {len(stale)} stale allow entr{'y' if len(stale) == 1 else 'ies'} at {ref}"
          + (f", ledger lines added since {base[:12]}" if base else ""))
    return 1 if bad or stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
