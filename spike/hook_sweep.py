"""Single-site mutation of pre-edit.sh and stop-selfcheck.sh against their own self-tests.

Run from the root of the checkout to measure: python3 spike/hook_sweep.py [hook name]. Each worker
mutates its own throwaway clone, which takes this checkout's copies of the two hooks.
"""
import os
import queue
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PE, SC = Path(".claude/hooks/pre-edit.sh"), Path(".claude/hooks/stop-selfcheck.sh")
STAMP = 'if rel in STAMPED and branch != "main":'
NOTES = 'if rel == "RELEASE_NOTES.md" and branch != "main":'
PRE = r"""POLICY_PREFIXES='^("""
MUTANTS = [
    # (file, label, old, new)
    (PE, 'key "new_string"', '("new_string", "content"', '("content"'),
    (PE, 'key "content"', '"new_string", "content", ', '"new_string", '),
    (PE, 'key "new_source"', '"content", "new_source")', '"content")'),
    (PE, "edits[*] text", 'parts += [str(e.get', 'parts += [][:0] and [str(e.get'),
    (PE, "edits: list guard", "if isinstance(edits, list):", "if edits:"),
    (PE, "edits: dict filter", " for e in edits if isinstance(e, dict)]", " for e in edits]"),
    (PE, "one value per line", r'"\n".join(parts)', '" ".join(parts)'),
    (PE, "heading lstrip", "l.lstrip().startswith", "l.startswith"),
    (PE, "STAMPED VERSION", '("VERSION", "custom', '("custom'),
    (PE, "STAMPED manifest", '("VERSION", "custom_components/heatpump_optimizer/manifest.json")', '("VERSION",)'),
    (PE, "STAMPED main exemption", STAMP, "if rel in STAMPED:"),
    (PE, "NOTES main exemption", NOTES, 'if rel == "RELEASE_NOTES.md":'),
    (PE, "notebook_path", ' or ti.get("notebook_path")', ""),
    (PE, "prefix .claude/rules/", '(".claude/rules/", ".cursor/rules/")', '(".cursor/rules/",)'),
    (PE, "prefix .cursor/rules/", '(".claude/rules/", ".cursor/rules/")', '(".claude/rules/",)'),
    (PE, "prefix .agents/skills/", 'rel.startswith(".agents/skills/") or ', ""),
    (PE, ".agents/hooks.json", ' or rel == ".agents/hooks.json"', ""),
    (PE, "realpath of the file", "os.path.realpath(p)", "p"),
    (PE, "CLAUDE_PROJECT_DIR in decide", 'os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()', "os.getcwd()"),
    (PE, "DETACHED default", "BRANCH=${BRANCH:-DETACHED}", "BRANCH=${BRANCH:-main}"),
    (PE, "no git fails open", "else\n  exit 0\nfi\nPAYLOAD", "else\n  BRANCH=none\nfi\nPAYLOAD"),
    (PE, "final exit 2", "\"$MSG\" >&2\n  exit 2", "\"$MSG\" >&2\n  exit 0"),
    *[(SC, f"prefix {m}", *p) for m, p in {
        "CLAUDE.md": (PRE + r"CLAUDE\.md|", PRE), "AGENTS.md": (r"|AGENTS\.md|", "|"),
        ".claude/": (r"|\.claude/|\.cursor", r"|\.cursor"), ".cursor/": (r"|\.cursor/|", "|"),
        "tools/audit/": ("|tools/audit/|", "|"), "dev/audit/README.md": (r"|dev/audit/README\.md|", "|"),
        "tests/README.md": (r"|tests/README\.md|", "|"), "docs/HANDOVER.md": (r"|docs/HANDOVER\.md|", "|"),
        ".github/": (r"|\.github/|", "|"), "dev/governance/": ("|dev/governance/|", "|"),
        "dev/programme/": ("|dev/programme/)", ")")}.items()],
    (SC, "stop_hook_active exit", '[ "$(active "$PAYLOAD")" = yes ] && exit 0', ":"),
    (SC, "active: except arm", 'except Exception:\n    print("no")', 'except Exception:\n    print("yes")'),
    (SC, "dirty: ' M'", "'^( M|M |MM)'", "'^(M |MM)'"),
    (SC, "dirty: 'M '", "'^( M|M |MM)'", "'^( M|MM)'"),
    (SC, "dirty: 'MM'", "'^( M|M |MM)'", "'^( M|M )'"),
    (SC, "source committed", '$(git diff --no-renames --name-only "$BASE"...HEAD 2>/dev/null; ', "$("),
    (SC, "source worktree", "; git diff --no-renames --name-only 2>/dev/null\n", "\n"),
    (SC, "source index", "git diff --no-renames --cached --name-only 2>/dev/null; ", ""),
    (SC, "source untracked", "; git ls-files --others --exclude-standard 2>/dev/null)", ")"),
    (SC, "--no-renames committed", '--no-renames --name-only "$BASE"', '--name-only "$BASE"'),
    (SC, "--no-renames worktree", "git diff --no-renames --name-only 2>/dev/null\n", "git diff --name-only 2>/dev/null\n"),
    (SC, "--no-renames index", "--no-renames --cached", "--cached"),
    (SC, "touches_policy gate", 'touches_policy "$CHANGED" || exit 0', ":"),
    (SC, "no merge base fails open", "HEAD 2>/dev/null) || exit 0", "HEAD 2>/dev/null) || exit 2"),
    (SC, "no node fails open", "command -v node >/dev/null 2>&1 || exit 0\nOUT", "OUT"),
    (SC, "tools/policy linter path", "else node tools/policy/policy_lint.mjs 2>&1; fi", "fi"),
    (SC, "green linter exits 0", '[ "$RC" -eq 0 ] && exit 0', ":"),
    (SC, "final exit 2", "head -20)\" >&2\nexit 2", "head -20)\" >&2\nexit 0"),
]

HOOKS = [h for h in (PE, SC) if len(sys.argv) < 2 or h.name == sys.argv[1]]
MUTANTS = [m for m in MUTANTS if m[0] in HOOKS]


def self_test(tree, hook):
    r = subprocess.run(["bash", str(hook), "--self-test"], cwd=tree, capture_output=True, text=True, timeout=300)
    fails = sum(line.startswith("  FAIL") for line in r.stdout.splitlines())
    return r.returncode, fails, r.stdout.strip().splitlines()[-1:]


def drive(mutant):
    hook, label, old, new = mutant
    src = hook.read_text()
    if src.count(old) != 1:
        return hook, label, f"ANCHOR matched {src.count(old)} time(s)", 0
    tree = trees.get()
    try:
        (tree / hook).write_text(src.replace(old, new))
        rc, fails, _ = self_test(tree, hook)
        (tree / hook).write_text(src)
    finally:
        trees.put(tree)
    return hook, label, rc, fails


trees = queue.Queue()
with tempfile.TemporaryDirectory() as tmp:
    n = os.cpu_count() or 1
    for i in range(n):
        tree = Path(tmp) / str(i)
        subprocess.run(["git", "clone", "-q", "-c", "advice.detachedHead=false", "--shared", ".", str(tree)], check=True)
        for hook in HOOKS:
            shutil.copy(hook, tree / hook)
        trees.put(tree)
    for hook in HOOKS:
        clean = self_test(Path(tmp) / "0", hook)
        print(f"{hook.name} unmutated: {clean}")
        if clean[0]:
            raise SystemExit("the unmutated self-test is red, so a killed mutant proves nothing")
    with ThreadPoolExecutor(n) as pool:
        rows = list(pool.map(drive, MUTANTS))
for hook, label, rc, fails in rows:
    print(f"{'SURVIVES' if rc == 0 else 'killed  '} {hook.name:18} {label} (rc {rc}, {fails} failed)")
for hook in HOOKS:
    mine = [r for r in rows if r[0] is hook]
    print(f"{hook.name}: {len(mine)} mutants, {sum(r[2] == 0 for r in mine)} survive")
