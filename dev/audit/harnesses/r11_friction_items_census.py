#!/usr/bin/env python3
"""R11-CARRY-PREDICT-P2: carry_audit's `## Friction` items against policy_lint's entries.

`policy_lint.mjs frictionEntries` owns the Friction grammar (its "THE ONE
FRICTION GRAMMAR" comment); `tools/audit/carry_audit.py items` reads the same
section to require one `Carry:` per entry. Where carry_audit opens fewer items
than policy_lint opens entries, an entry folds into the one above it and owes
no marker of its own: a recorded friction with no destination passes both.

For every merged body of the round-11 D13 window (`window.json` beside the
D13 s2 harnesses), this counts the flagged Friction items `items` returns at
the checkout and at <base> (that commit's carry_audit.py, read by `git show`).
It also counts the entries `frictionEntries` returns for the same section:

  CHANGED  pr=<n> base_items=<n> head_items=<n> policy_lint_entries=<n> unmarked_delta=<n>

  DISAGREE pr=<n> head_items=<n> policy_lint_entries=<n>

  RESULT bodies=<n> with_friction=<n> count_agrees_base=<n> count_agrees_head=<n> changed=<n> newly_unmarked=<n>

Null control: `--probe` appends one body with an entry indented under a
routed one. It must print CHANGED for it (base 1 item, head 2, policy_lint 2)
and raise count_agrees_head by one over count_agrees_base.

    python3 dev/audit/harnesses/r11_friction_items_census.py <base> [--probe]
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path



def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
WINDOW = ROOT / "dev/audit/rounds/round11/D13/s2/window.json"
PROBE = ("## Friction\n\n- prepr.sh: cost: slow step. Carry: dismissed: measured once only\n"
         "  body_push.sh: stale: wrong help text\n")
JS = r'''
const pl = await import(process.argv[1] + "/tools/policy/policy_lint.mjs")
const fs = await import("fs")
const bodies = JSON.parse(fs.readFileSync(0, "utf8"))
const sec = (b) => { const m = /^## Friction\s*$([\s\S]*?)(?=^## |(?![\s\S]))/m.exec(b); return m ? m[1] : "" }
console.log(JSON.stringify(bodies.map((b) => pl.frictionEntries(sec(b)).length)))
'''


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def friction(mod, body: str) -> list[dict]:
    return [i for i in mod.items(body, False) if i["section"].lower() == "friction" and i["flagged"]]


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    sys.path[:0] = [str(ROOT / "tools/audit"), str(ROOT / "tools/audit/seat")]
    head = load("carry_audit_head", ROOT / "tools/audit/carry_audit.py")
    src = subprocess.run(["git", "-C", str(ROOT), "show", f"{argv[0]}:tools/audit/carry_audit.py"],
                         capture_output=True, text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as d:
        Path(d, "carry_audit_base.py").write_text(src)
        base = load("carry_audit_base", Path(d, "carry_audit_base.py"))
    bodies = [(e["pr"], e["body"].replace("\r\n", "\n"))
              for e in json.loads(WINDOW.read_text())["merges"] if e.get("body")]
    if "--probe" in argv:
        bodies.append(("probe", PROBE))
    js = subprocess.run(["node", "--input-type=module", "-e", JS, str(ROOT)],
                        input=json.dumps([b for _, b in bodies]), capture_output=True, text=True)
    if js.returncode or not js.stdout.strip():
        print(f"policy_lint frictionEntries did not answer: {js.stderr.strip()[:300]}")
        return 2
    entries = json.loads(js.stdout)
    has = agree_b = agree_h = changed = newly = 0
    for (pr, b), n in zip(bodies, entries, strict=True):
        fb, fh = friction(base, b), friction(head, b)
        has += bool(n or fb or fh)
        agree_b += len(fb) == n
        agree_h += len(fh) == n
        if len(fh) != n:
            print(f"DISAGREE pr={pr} head_items={len(fh)} policy_lint_entries={n}")
        if len(fh) != len(fb):
            changed += 1
            delta = (sum(not head.carry_segments(i["text"]) for i in fh)
                     - sum(not base.carry_segments(i["text"]) for i in fb))
            newly += delta > 0
            print(f"CHANGED pr={pr} base_items={len(fb)} head_items={len(fh)} "
                  f"policy_lint_entries={n} unmarked_delta={delta}")
    print(f"RESULT bodies={len(bodies)} with_friction={has} count_agrees_base={agree_b} "
          f"count_agrees_head={agree_h} changed={changed} newly_unmarked={newly}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
