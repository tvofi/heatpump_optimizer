#!/usr/bin/env python3
"""A13 harness: pre-edit.sh names the source of .cursor/rules/*.mdc; does that source regenerate it?

Run from the repo root:  python3 <this> --root .
Drives .claude/hooks/pre-edit.sh end to end (bash, CLAUDE_PROJECT_DIR=a temp copy) on a
.cursor/rules path, reads the directory its refusal names as "GENERATED from <dir>", then
in the same temp copy edits <dir>/gate-scoping.md (or the canonical dev/governance/rules/
copy) and runs `node tools/policy/rules_sync.mjs` to see whether .cursor/rules/gate-scoping.mdc
changes. Key: the regeneration rules_sync.mjs actually performs, not the comment text.
RESULT wrong_source=1 when editing the named source does NOT regenerate the .mdc (and the
canonical dev/governance/rules/ edit does); 0 when the named source is the real one.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
td = tempfile.mkdtemp(prefix="a13-pe-")
try:
    for d in ("dev/governance/rules", ".claude", ".cursor", ".agents", "tools/policy"):
        shutil.copytree(os.path.join(root, d), os.path.join(td, d), symlinks=True)
    hook = os.path.join(td, ".claude/hooks/pre-edit.sh")
    subprocess.run(["git", "init", "-q", td], check=True)
    payload = '{"tool_input":{"file_path":"%s/.cursor/rules/gate-scoping.mdc"}}' % td
    r = subprocess.run(["bash", hook], input=payload, capture_output=True, text=True,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=td))
    m = re.search(r"GENERATED from (\S+?)/? by", r.stderr)
    named = m.group(1).rstrip("/") if m else None
    print(f"hook rc={r.returncode} names source: {named}")
    mdc = os.path.join(td, ".cursor/rules/gate-scoping.mdc")
    def regen_after_edit(srcdir):
        before = open(mdc).read()
        p = os.path.join(td, srcdir, "gate-scoping.md")
        with open(p, "a") as f: f.write("\nA13 SENTINEL LINE\n")
        subprocess.run(["node", "tools/policy/rules_sync.mjs"], cwd=td, capture_output=True, text=True)
        after = open(mdc).read()
        return "A13 SENTINEL LINE" in after and after != before
    moved_named = regen_after_edit(named) if named else False
    print(f"editing {named}/gate-scoping.md regenerates the .mdc: {moved_named}")
    # reset copy and try the canonical directory as null control
    shutil.rmtree(td); os.makedirs(td)
    for d in ("dev/governance/rules", ".claude", ".cursor", ".agents", "tools/policy"):
        shutil.copytree(os.path.join(root, d), os.path.join(td, d), symlinks=True)
    moved_canon = regen_after_edit("dev/governance/rules")
    print(f"null control: editing dev/governance/rules/gate-scoping.md regenerates the .mdc: {moved_canon}")
    print(f"RESULT wrong_source={int(bool(named) and not moved_named)}")
    print(f"RESULT canonical_regenerates={int(moved_canon)}")
finally:
    shutil.rmtree(td, ignore_errors=True)
