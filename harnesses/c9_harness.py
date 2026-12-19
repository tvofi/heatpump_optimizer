#!/usr/bin/env python3
"""D5-k3-c9-1 harness: comment units of tests/entities.py (units 1021..2041) whose claim the
tree contradicts (C1) or whose named path/quote does not resolve (C2).

Run from the worktree root:  python3 <this> [--entities PATH] [--null] [--list]
Prints one integer: the number of stale claims found (count key: comment phrase present in
tests/entities.py AND the tree fact it states is false at this root).
--entities PATH reads the comment text from PATH instead (perturbation on a copy).
--null runs the same rule over sibling units whose claim is true; it must print 0.
"""
import re, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
ent = Path(args[args.index("--entities") + 1]) if "--entities" in args else Path("tests/entities.py")
raw = ent.read_text()
# comment text joined across '#' line breaks, whitespace collapsed
txt = " ".join(re.sub(r"\n[ \t]*#:?[ \t]?", " ", raw).split())
tracked = set(subprocess.check_output(["git", "ls-files"], text=True).split())
wf = lambda n: Path(".github/workflows/" + n).read_text()
row_dir = re.search(r'^ROW_DIR = "([^"]+)"', Path("tests/delivery_status.py").read_text(), re.M).group(1)


def jobs_of_edited_files():
    import yaml
    out = {}
    for p in sorted(Path(".github/workflows").glob("*.y*ml")):
        d = yaml.safe_load(p.read_text()) or {}
        on = d.get(True, d.get("on")) or {}
        pr = on.get("pull_request") if isinstance(on, dict) else None
        if isinstance(pr, dict) and "edited" in (pr.get("types") or []):
            out[p.name] = sorted(d.get("jobs") or {})
    return out


ed = jobs_of_edited_files()
CHECKS = [
    # (unit line, phrase in the comment, tree fact that makes it stale)
    (22846, "tools/audit/preflight.sh refuses a closing keyword", "tools/audit/preflight.sh" not in tracked),
    (25461, "docs/HANDOVER.md records a probe", "docs/HANDOVER.md" not in tracked),
    (25461, "only `pr-contract.yml` lists `edited`", "pr-contract.yml" not in ed and bool(ed)),
    (25461, "Validate and CodeQL are dispatched from the push step",
     '"dispatch from the push step": _jt.replace(' in raw),
    (28760, "this ~7000-line script", len(raw.splitlines()) > 14000),
    (32409, "`docs/delivery/<N>.md` rows <N>", row_dir != "docs/delivery"),
    (32867, "so the set is three", '_DS_OVERRIDES == ["pr-contract", "record"]' in raw),
    (33446, "`record-autofix` job (tests.yml) runs", "\n  record-autofix:" not in wf("tests.yml")),
    (33610, "write surface is `docs/delivery/<N>.md`", row_dir != "docs/delivery"),
    (33755, "the guarded `git add docs/delivery` write set", "git add docs/delivery" not in wf("nightly.yml")),
    (35453, "already one of the three overrides", '_DS_OVERRIDES == ["pr-contract", "record"]' in raw),
    (35624, "defines exactly one job, `pr-contract`", any(len(j) > 1 for j in ed.values())),
    (37975, "`.claude/workflows/cfr_exclusions.json` removes", ".claude/workflows/cfr_exclusions.json" not in tracked),
    (38893, "`dev/programme/carries/carry-201.json`", "dev/programme/carries/carry-201.json" not in tracked),
    (43737, '"every other script runs unleased"',
     "every other script runs unleased" not in Path("dev/governance/rules/gate-scoping.md").read_text()),
    (46322, "`tools/audit/briefs/judge.md`", "tools/audit/briefs/judge.md" not in tracked),
    (46322, "`.claude/workflows/check-wave-script.mjs`", ".claude/workflows/check-wave-script.mjs" not in tracked),
    (46322, "('the round-9 verification pass')",
     "the round-9 verification pass" not in Path("tools/policy/check-wave-script.mjs").read_text()),
    (49641, "r11_confounded_learner_census.py execs this block",
     "dev/audit/harnesses/r11_confounded_learner_census.py" not in tracked),
]
NULL = [  # sibling units whose claim holds: same rule, must count 0
    (33755, "the job staged `docs/delivery` after the rows moved to `dev/programme/delivery`",
     row_dir != "dev/programme/delivery"),
    (33446, "is `tools/audit/seat/record_row.py`", "tools/audit/seat/record_row.py" not in tracked),
    (37796, "lives at the path the brief names", "dev/governance/config/cfr_exclusions.json" not in tracked),
    (24542, "SECURITY.md keeps the third slot", "SECURITY.md" not in tracked),
    (35624, "every workflow file that lists `edited`", not ed),
]
rows = NULL if "--null" in args else CHECKS
hits = [(l, p) for l, p, stale in rows if p in txt and stale]
if "--list" in args:
    for l, p in hits:
        print(f"tests/entities.py:{l}\t{p}")
print(len(hits))
