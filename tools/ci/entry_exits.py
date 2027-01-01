#!/usr/bin/env python3
"""One table of refusals, each driven through the program's own command line.

    python3 -I tools/ci/entry_exits.py --self-test [NAME ...]

WHY. A self-test calls a program's checking functions in-process, so nobody
drove the line that turns their verdict into an exit status: 11 entry exits and
16 rules of ten programs could be emptied with every control green (#5359,
#5360). One table holds them here, in place of a control per program.

A ROW is a name, the edit that breaks one rule in a scratch clone of this tree,
the command, and the words the refusal must print. The row holds when the
command exits nonzero AND prints them: a nonzero exit for another reason (an
unreadable file, a crash) is no refusal of this rule. A row with a green
command also runs it before the edit, where it must exit 0.

WHAT CI READS. The rows read their programs in a scratch clone, which no trace
follows, so this step's entry in tools/ci/selftest_closures.json names those
directories by hand: a row over a program outside them widens it.

WHAT IT DOES NOT COVER. A program that needs GitHub, and every refusal without
a row: tools/ci/refusal_sites.py counts those.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = "tools/policy"
ROT = f"{P}/fixtures/policy-rot/prepr"
ZERO = "0" * 40
Edit = Callable[[Path], None]
# What the rows' programs read.
HOLDS = ("tools", ".claude", ".cursor", ".agents", ".github", "dev/governance", "dev/programme/rosters", "dev/programme/carries", "dev/programme/*.*",
         "dev/audit/config", "dev/audit/rounds/round6/D11/fix/codeowners_gap.py", "tests/layout.*", "tests/structure_budgets.json",
         "tests/run.sh", "custom_components/heatpump_optimizer/manifest.json", "CLAUDE.md", "AGENTS.md", "VERSION")


class Row(NamedTuple):
    name: str
    edit: Edit
    red: list[str]
    says: str | tuple[str, ...]
    green: list[str] | None = None


def swap(rel: str, old: str, new: str) -> Edit:
    def go(tree: Path) -> None:
        text = (tree / rel).read_text()
        if old not in text:
            raise LookupError(f"{rel} no longer holds {old!r}: give the row a new anchor")
        (tree / rel).write_text(text.replace(old, new, 1))
    return go


def both(*edits: Edit) -> Edit:
    def go(tree: Path) -> None:
        for e in edits:
            e(tree)
    return go


def add(rel: str, text: str) -> Edit:
    """`text` at the end of `rel`, which it makes if it is not there."""
    def go(tree: Path) -> None:
        with (tree / rel).open("a") as f:
            f.write(text)
    return go


def fragments(pattern: str, new: str) -> Edit:
    """The same edit in the canonical block and in every copy, so that the copies still agree."""
    def go(tree: Path) -> None:
        home = tree / ".claude/workflows"
        hits = 0
        for f in [home / "web-fragments.md", *sorted(home.glob("*.js"))]:
            text, n = re.subn(pattern, new, f.read_text())
            hits += n
            f.write_text(text)
        if not hits:
            raise LookupError(f"no workflow script holds {pattern!r}: give the row a new anchor")
    return go


def probe(rel: str, to: str, change: Callable[[dict], None]) -> Edit:
    def go(tree: Path) -> None:
        data = json.loads((tree / P / "fixtures" / rel).read_text())
        change(data)
        (tree / to).write_text(json.dumps(data))
    return go


def no_edit(tree: Path) -> None:
    """The command line alone is the violation."""


def node(tool: str, *args: str) -> list[str]:
    return ["node", f"{P}/{tool}", *args]


def python(tool: str, *args: str) -> list[str]:
    return [sys.executable, "-I", tool, *args]


def plan(call: str) -> list[str]:
    return [sys.executable, "-c", "import sys; sys.path[:0] = ['tools/plan', 'tools/audit/seat', 'tools/policy']; "
            f"import replan as m; {call}"]


def windows(*w: dict) -> Edit:
    return add("cap.json", json.dumps({"windows": list(w)}))


def body(*args: str) -> list[str]:
    return node("policy_lint.mjs", "--pr-body", f"{ROT}/good.md", "--head", ZERO, *args)


JUDGE = "dev/governance/roles/judge.md"
STAMP_JS = ".claude/workflows/web-stamp.js"
CAPACITY = plan("m.load_capacity('cap.json')")
ROSTER = f"{P}/fixtures/roster-probe/wave-probe-groups.json"


def at(hour: int) -> str:
    return f"2026-01-01T0{hour}:00:00Z"


def graph(after: list[str]) -> list[str]:
    return plan(f"m.dependency_graph({{'A': {{'group': 'A', 'after': {after!r}, 'resume': {{'stage': 'not-started'}}}}}})")


# Put together here: a checker that searches the tree would find the whole word in this file.
NO_SYMBOL = "no_such_" + "symbol_zz"
FRAGMENTS = node("fragments_sync.mjs")
RULES = node("rules_sync.mjs", "--check")
GRANT = "write-grant split failed"
ROWS = (
    # Two violations in one run each: these two programs walk the whole tree, and CI runs both on the tree itself (the green side).
    Row("agreement: a grammar written twice, and an excuse naming no pair",
        both(add(f"{P}/counts.mjs", "\nconst zz_dup = /^Fix review: (merge|blocked) ([0-9a-f]{40})/\n"),
             swap(f"{P}/agreement.mjs", "'pair:merge-subject-pr'", "'pair:no-such-pair'")),
        node("agreement.mjs", "--only", "discovery"), ("UNREGISTERED", "names pair no-such-pair, which is not registered")),
    Row("field_coverage: a registered reader gone, and an exemption with no reason",
        both(swap("tools/release/stamp.py", "def rule4_problem(", "def rule4_gone("),
             swap(f"{P}/field_coverage.mjs", "{ none: 'a vendored parser, not a check' }", "{ none: '' }")),
        node("field_coverage.mjs", "--only", "registry"), ("defines no rule4_problem", "declares neither an arm nor a reason")),
    Row("agreement: an arm that does not exist", no_edit, node("agreement.mjs", "--only", "pair"), "usage: agreement.mjs"),
    Row("agreement_py: an unknown mode", no_edit, python(f"{P}/agreement_py.py", "--no-such-mode"), "--restore",
        python(f"{P}/agreement_py.py", "--restore")),
    Row("budget_raise_gate: a raise that names no payment", no_edit,
        python(f"{P}/budget_raise_gate.py", "--check-body", f"{ROT}/raise/bare-payments.md"), "Payments tried:",
        python(f"{P}/budget_raise_gate.py", "--check-body", f"{ROT}/raise/good.md")),
    Row("role_pack: a pack that is none", add("p.md", "not a pack\n"), python(f"{P}/role_pack.py", "check", "fixer", "--pack", "p.md"),
        "absent from the pack", python(f"{P}/role_pack.py", "check", "fixer")),
    Row("rules_sync: a generated rule edited by hand", add(".claude/rules/claim-files.md", "drift\n"), RULES, "out of date", RULES),
    Row("fragments_sync: a copy that differs", swap(STAMP_JS, "const GH_READ = ", "const GH_READ  = "), FRAGMENTS, "differ from", FRAGMENTS),
    Row("fragments_sync: a stamp push without the key",
        add(STAMP_JS, "// run tools/release/stamp.py --bump patch, then the same command with --" + "push. Done\n"), FRAGMENTS, "without the deploy key"),
    Row("fragments_sync: no merge grant", fragments(r"const GH_MERGE = ", "const GH_MRG = "), FRAGMENTS, GRANT),
    Row("fragments_sync: a read in the write grant", fragments(r"(const GH_WRITE = [`'\"])", r"\1issue_read "), FRAGMENTS, GRANT),
    Row("figure_lint: a git subcommand that does not exist", add("b.md", "## Figures\n\n- 3 commits: `git frobnicate --count HEAD`\n"),
        node("figure_lint.mjs", "--pr-body", "b.md"), "frobnicate"),
    Row("friction_issues: no histogram to read", no_edit,
        node("friction_issues.mjs", "--stats-file", "nosuch", "--since", "HEAD", "--dry-run"), "the stats output is unreadable"),
    Row("brief_lint: a symbol no module has",
        probe("roster-probe/wave-probe-groups.json", "r.json",
              lambda d: d["groups"][0].update(brief=d["groups"][0]["brief"] + f" Edit `optimizer.{NO_SYMBOL}` first.")),
        node("brief_lint.mjs", "r.json"), NO_SYMBOL, node("brief_lint.mjs", ROSTER)),
    Row("brief_lint: groups that are no list", add("r.json", '{"groups": "none"}'), node("brief_lint.mjs", "r.json"), "groups"),
    Row("brief_lint: carries that are no list",
        probe("carry-990001.json", "carry-990001.json", lambda d: d.update(carries="none")), node("brief_lint.mjs", "carry-990001.json"), "carries"),
    Row("policy_lint: a budget figure quoted", add(JUDGE, "\nThe seat re-measures at coordinator_attrs 176 <= 176 before it starts.\n"),
        node("policy_lint.mjs", JUDGE), "metric literal", node("policy_lint.mjs", JUDGE)),
    Row("policy_lint: a symbol nothing defines", add(JUDGE, f"\nCall `{NO_SYMBOL}` first.\n"),
        node("policy_lint.mjs", JUDGE), NO_SYMBOL),
    Row("policy_lint: no commits file", no_edit, body("--commits-file", "nosuch"), "--commits-file nosuch: unreadable", body()),
    Row("policy_lint: no paths file", no_edit, body("--paths-file", "nosuch"), "--paths-file nosuch: unreadable"),
    Row("policy_lint: no existing file", no_edit, body("--existing-file", "nosuch"), "--existing-file nosuch: unreadable"),
    Row("replan: an after-edge to no group", no_edit, graph(["TYPO"]), "after-edge names no group: TYPO", graph([])),
    Row("replan: a window of no known kind", windows({"kind": "puase", "from": at(1), "to": at(2)}), CAPACITY, "is not run or pause"),
    Row("replan: a pause that ends before it starts", windows({"kind": "pause", "from": at(2), "to": at(1)}), CAPACITY, "a pause needs from < to"),
    Row("replan: two pauses that overlap",
        windows({"kind": "pause", "from": at(1), "to": at(3)}, {"kind": "pause", "from": at(2), "to": at(4)}), CAPACITY, "two pause windows overlap"),
)


def copied(dst: Path) -> Path:
    """The files of HOLDS, as a repository of its own. Not a clone: that reads ROOT's objects, and a step
    that does is started for every diff."""
    ls = subprocess.run(["git", "ls-files", "-z", "-c", "-o", "--exclude-standard", "--", *HOLDS], cwd=ROOT, capture_output=True,
                        text=True, check=True).stdout
    for rel in filter(None, ls.split("\0")):
        if (ROOT / rel).is_file():
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dst / rel)
    for cmd in (["init", "-q"], ["add", "-Af"], ["-c", "user.name=x", "-c", "user.email=x@x", "-c", "commit.gpgsign=false", "commit", "-q",
                                                "--no-verify", "-m", "the tree under test"]):
        subprocess.run(["git", *cmd], cwd=dst, check=True)
    return dst


def clean(tree: Path) -> None:
    for cmd in (["checkout", "-q", "--", "."], ["clean", "-qfd"]):
        subprocess.run(["git", *cmd], cwd=tree, check=True)


def run(cmd: list[str], tree: Path) -> tuple[int, str]:
    # no token: a row is offline, and the body lint then skips its one GitHub read
    env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    return r.returncode, r.stdout + r.stderr


def drive(row: Row, tree: Path) -> str:
    """'' when the row holds, else what did not."""
    if row.green:
        rc, out = run(row.green, tree)
        if rc:
            return f"the green command exited {rc}: {out.strip()[-900:]}"
    try:
        row.edit(tree)
        rc, out = run(row.red, tree)
    except LookupError as e:
        return str(e)
    finally:
        clean(tree)
    if rc == 0:
        return "the violation was accepted (exit 0)"
    gone = [s for s in ([row.says] if isinstance(row.says, str) else row.says) if s not in out]
    return f"exit {rc} without {gone}: {out.strip()[-900:]}" if gone else ""


def planted(tree: Path) -> list[tuple[str, bool]]:
    """The driver's own refusals, each beside the row that holds (null control)."""
    def py(code: str) -> list[str]:
        return [sys.executable, "-c", code]
    no = "import sys; print('REFUSED: x'); sys.exit(1)"
    cases = (
        ("a refusal that exits 1 and says so holds (null control)", no_edit, py(no), None, ""),
        ("a violation that is accepted is named", no_edit, py("print('REFUSED: x')"), None, "accepted"),
        ("an exit 1 for another reason is named", no_edit, py("raise SystemExit('crash')"), None, "without"),
        ("a green command that refuses is named", no_edit, py(no), py(no), "green command"),
        ("an anchor that is gone is named", swap("VERSION", "no such text", ""), py(no), None, "new anchor"),
        ("and one that no workflow script holds", fragments("no such" + " text", ""), py(no), None, "new anchor"),
    )
    got = [(name, (want in why) if want else not why) for name, edit, red, green, want in cases
           for why in [drive(Row(name, edit, red, "REFUSED: x", green), tree)]]
    add("VERSION", "x")(tree)
    drive(Row("", add("zz_new", "x"), py(no), "REFUSED: x"), tree)
    left = subprocess.run(["git", "status", "--porcelain"], cwd=tree, capture_output=True, text=True, check=True).stdout
    with contextlib.redirect_stderr(io.StringIO()):
        bare = main([])
    return [*got, ("each row leaves the tree as it found it", left == ""), ("a call with no mode is refused", bare == 2)]


def self_test(only: list[str]) -> int:
    bad = n = 0
    with tempfile.TemporaryDirectory() as d:
        tree = copied(Path(d) / "t")
        found = planted(tree) if not only else []
        found += [(r.name, drive(r, tree)) for r in ROWS if not only or any(o in r.name for o in only)]
        for name, why in found:
            ok = why is True or why == ""
            n, bad = n + 1, bad + (not ok)
            print(f"  {'ok  ' if ok else 'FAIL'} {name}{'' if ok or why is False else f': {why}'}")
    print(f"entry_exits self-test: {n} checks, {bad} failed")
    return 1 if bad or not n else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test(argv[1:])
    print("usage: entry_exits.py --self-test [NAME ...]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
