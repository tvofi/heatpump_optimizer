#!/usr/bin/env python3
"""Metric: known open findings D11-s3-01 and D11-s3-03 that still reproduce at the baseline (1 = it does).

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/known_open.py
Hooks .claude/hooks/pre-edit.sh and tools/policy/policy_lint.mjs:cmdHooks.
Perturbation: make the hook read MultiEdit's edits[] / make --hooks require the self-test's tally -> 0 (down).
Null control: the same heading edit as a plain Edit is refused (rc 2); the unmodified hooks pass --hooks (rc 0).
Expected: s3_01=0 (the hook now reads edits[], pre-edit.sh:77-88), s3_03=1. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C
d = C.clone("ko"); subprocess.run(["git", "checkout", "-q", "."], cwd=d); subprocess.run(["git", "checkout", "-q", "-B", "fix/x"], cwd=d)
head = next(l for l in (d / "RELEASE_NOTES.md").read_text().splitlines() if l.startswith("## "))


def hook(tool, inp):
    e = C.env(); e["CLAUDE_PROJECT_DIR"] = str(d)
    return subprocess.run(["bash", ".claude/hooks/pre-edit.sh"], cwd=d, env=e, input=json.dumps(dict(tool_name=tool, tool_input=inp)), text=True, capture_output=True).returncode


p = str(d / "RELEASE_NOTES.md"); ed = dict(old_string=head, new_string="## v99.0.0")
one, multi = hook("Edit", dict(file_path=p, **ed)), hook("MultiEdit", dict(file_path=p, edits=[ed]))
print(f"heading {head!r}: Edit rc={one} MultiEdit rc={multi}")
h = d / ".claude/hooks/pre-bash.sh"; ok = C.run(d, ["node", "tools/policy/policy_lint.mjs", "--hooks"])[0]
h.write_text("#!/usr/bin/env bash\nexit 0\n"); cut = C.run(d, ["node", "tools/policy/policy_lint.mjs", "--hooks"])[0]
subprocess.run(["git", "checkout", "-q", "."], cwd=d)
print(f"--hooks as is rc={ok}; pre-bash.sh neutered to exit 0 rc={cut}")
print(f"RESULT s3_01_reproduces={int(one == 2 and multi == 0)} count\nRESULT s3_03_reproduces={int(ok == 0 and cut == 0)} count"); C.footer()
