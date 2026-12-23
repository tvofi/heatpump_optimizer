#!/usr/bin/env python3
"""Independent verification, D6-s7-24 (213 plan rows). Run from a tree root:
  HPO_GIT=<checkout> python3 <this file> <flagged_plan.tsv> [--tsv OUT]
Metric: ledger sentences present verbatim in the plan AND (false when written, or a standing
rule/pointer/instruction that my executed check finds false now). Every other row is a dated record
(NOT): its evidence is the blame date of the line and which of its paths existed at that commit.
"""
import json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append("tools/audit"); sys.path.append("tests")
import text_ledger
P = "dev/programme/plan-2026-09-open-issues.md"
G = os.environ.get("HPO_GIT", ".")
def rd(p): return Path(p).read_text()
def fl(p): return " ".join(rd(p).split())
def git(*a): return subprocess.run(["git", "-C", G, *a], capture_output=True, text=True).stdout
def gone(p): return (not Path(p).exists(), f"{p} exists={Path(p).exists()}")
def has(p, s): return (" ".join(s.split()) in fl(p), f"{p} says {s!r}: {' '.join(s.split()) in fl(p)}")
def lacks(p, s):
    r = has(p, s); return (not r[0], r[1])
text = rd(P)

def principles():
    sec = text.split("## Why this order")[1].split("\n## ")[0]
    n = len(re.findall(r"^\d\. \*\*", sec, re.M)); return n != 5, f"numbered principles={n}"
def rows_name_release():
    sec = text.split("## Delivery status")[1].split("\n## ")[0]
    r = [l for l in sec.splitlines() if l.startswith("- [#")]
    n = sum(not re.search(r"v\d+\.\d+\.\d+", l) for l in r); return n > 0, f"{n} of {len(r)} bullet rows name no release"
def g10():
    t = git("show", "3b7bae2f:tools/policy/fixtures/wave-1b-931dffe.json")
    m = re.search(r'"group": "W1-G10",\s*"issues": \[([^\]]*)\]', t)
    iss = re.findall(r"\d+", m.group(1)); return "251" not in iss and "#251 #252 (W1-G10)" in text, f"roster W1-G10={iss}"
def recordjob():
    return has("tools/policy/policy_lint.mjs", "speaksFor")
def rows769():
    s = git("show", "a6d7a145e9", "--format=%s", "--", "tests/structure_budgets.json")
    return ('+  "max_cc": 50' in s or re.search(r'\+\s*"max_cc": 50', s) is not None) and "to zero" in s, "PR 769 as merged: 'optimizer.py to zero', max_cc 48->50 in the same commit"
def roster770(c="4da4ccec36"):
    d = json.loads(git("show", f"{c}:.claude/workflows/wave-5-groups.json"))["groups"]
    return {g.get("group") or g.get("id"): (g.get("resume") or {}).get("stage") for g in d}
def census0():
    s = git("log", "-1", "--format=%s", "4da4ccec36"); return "census reads 0" in s, f"PR 770 merge subject: {s.strip()[:70]}"
def flip770():
    r = roster770(); return r.get("W5-G4") != "done", f"roster at 770: G3={r.get('W5-G3')} G4={r.get('W5-G4')}"
def closes772():
    r = roster770("5472bceb25"); o = [k for k, v in r.items() if v != "done"]; return "W5-G4" in o, f"not done at 772: {o}"
def dup771():
    r = {n: re.search(rf"^- \[#{n}\]\([^)]*\) — (.*)$", text, re.M).group(1) for n in (770, 771)}
    s = git("log", "-1", "--format=%s", "ec263d8216"); return r[770] == r[771] and "legionella" in s, f"rows identical={r[770]==r[771]}; PR 771 = {s.strip()[:60]}"
def dry():
    return has("tools/audit/worktree_gc.sh", "--dry-run")
def hacs():
    k = list(json.loads(rd("hacs.json"))); return "render_readme" not in k, f"hacs.json keys={k}"
def lookahead():
    src = re.search(r'^_HACS_LINK = _re\.compile\(r"(.*)"\)$', rd("tests/entities.py"), re.M).group(1)
    rx = re.compile(src); m = rx.search("https://x.org [a](b.png)")
    return bool(m), f"absolute URL earlier on the line, link still rewritten: {bool(m)}"
def span():
    src = re.search(r'^_HACS_LINK = _re\.compile\(r"(.*)"\)$', rd("tests/entities.py"), re.M).group(1)
    s = "[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)"
    m = re.compile(src).search(s); return m.group(0).endswith("](LICENSE)"), f"matched span ends at the LINK target: {m.group(0)[-12:]!r}"
def pin3():
    return has("tests/entities.py", "_HACS_LINK.finditer")
def sec5():
    t = rd("dev/governance/rules/delivery-status-tracking.md")
    item = re.search(r"^5\. .*$", t, re.M).group(0); return "grep" not in item and "re-check" not in item, "item 5 has no re-check or grep"
def numbers():
    h = rd("dev/programme/HANDOVER.md")
    top = max(int(x) for x in re.findall(r"^(\d+)\. ", h, re.M))
    d = json.loads(rd("dev/governance/config/policy_budgets.json"))
    cap = [k for t in ("files", "files_tokens") for k in d[t] if "HANDOVER" in k]
    return top < 25 and not cap, f"handover: highest list number {top} (no 25-trap list), per-file caps {cap}"
def silent():
    return has(".claude/workflows/web-fix-wave.js", "verdict unreadable")
def handover_split():
    import closure
    return (not closure.is_handover("docs/traps.md"), f"is_handover('docs/traps.md')={closure.is_handover('docs/traps.md')}")
def restoring():
    c = git("log", "-1", "--format=%H", "ac423c839a")
    t = git("show", f"{c.strip()}:.claude/rules/ci-autofix.md")
    return "hand-empty" in t and "restor" not in t, "ci-autofix at the line's commit forbids hand-EMPTYING, nothing about restoring"
def proofs():
    n = len(list(Path("tests/mutation_ledger/killed_by").glob("*"))); return n > 0, f"mutation kill files in tree: {n}"
def caps():
    d = json.loads(rd("dev/governance/config/policy_budgets.json"))["files"]
    out = {}
    for n in ("fix-review", "fixer"):
        c = d[f"tools/audit/briefs/{n}.md"]; c = c["cap"] if isinstance(c, dict) else c
        out[n] = (rd(f"dev/governance/roles/{n}.md").count("\n"), c)
    return all(a < b for a, b in out.values()), f"(lines, cap)={out}"
def raise_rule(): return has("CLAUDE.md", "an agent may approve a raise once no payment improving the architecture exists")
def workers():
    return has(".claude/workflows/audit-find.js", "const BOXES")
def fable():
    r = re.search(r"const RANK = \{[^}]*\}", rd(".claude/workflows/web-fix-wave.js")).group(0)
    n = sum(p.read_text().count('"fixerModel": "fable"') for p in Path("dev/programme/rosters").glob("*.json"))
    return n > 0, f"rosters carry {n} fable tokens"
def tokens():
    a = fable(); r = re.search(r"const RANK = \{[^}]*\}", rd(".claude/workflows/web-fix-wave.js")).group(0)
    return a[0] and "fable" not in r, f"{a[1]}; web-fix-wave {r}"
def slots(): return has("dev/governance/rules/gate-scoping.md", "`$HPO_HEAVY_SLOTS` (four)")
def relative():
    r = re.search(r"_relative_src = _re\.findall\(r'(.*)', readme\)", rd("tests/entities.py")).group(1)
    return not re.findall(r, '<img src="./a.png">'), "README <img src='./a.png'> (relative) passes the pin: relative images are not forbidden"
def figgen():
    n = rd("tests/closures.json").count("docs/img/model/make_model_figures.py"); return n > 0, f"make_model_figures.py appears in {n} closures"
def toolsinert(): return has("tests/closure.py", '"tools/audit/",')
def reg(): return gone("docs/audit-2026-09.md")

H = {
 2: reg, 3: lambda: has(P, "since 2026-09-06 it is also literally the runner"), 4: principles,
 6: rows_name_release, 7: lambda: gone("docs/delivery"), 8: lambda: gone("docs/delivery"), 9: g10,
 10: lambda: gone(".claude/workflows/wave-ux-groups.json"),
 16: lambda: gone("docs/superpowers"), 17: lambda: gone("docs/superpowers"), 18: lambda: gone("docs/superpowers"),
 19: lambda: gone(".claude/workflows/wave-4-groups.json"), 20: lambda: gone(".claude/workflows/wave-5-groups.json"),
 23: lambda: gone("tools/audit/round4/RESUME.md"), 25: lambda: gone("docs/plan-2026-09-open-issues.md"),
 26: lambda: has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
 27: lambda: has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
 41: lambda: gone(".claude/workflows/figure_census.mjs"),
 70: lambda: has("tools/policy/policy_lint.mjs", "dev/programme/delivery"),
 71: lambda: has("tools/policy/policy_lint.mjs", "dev/programme/delivery"),
 72: recordjob, 73: lambda: has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
 88: recordjob, 89: lambda: has("tools/policy/policy_lint.mjs", "dev/programme/delivery"),
 90: lambda: has("tools/policy/policy_lint.mjs", "dev/programme/delivery"),
 91: lambda: has("tools/policy/policy_lint.mjs", "dev/programme/delivery"),
 92: lambda: has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
 93: lambda: has("dev/governance/rules/delivery-status-tracking.md", "No seat writes a per-PR"),
 103: rows769, 104: rows769,
 106: census0, 107: flip770, 108: census0,
 109: dup771, 110: dup771, 111: dup771, 112: dup771, 113: dup771, 114: closes772,
 133: hacs, 134: lookahead, 136: pin3,
 140: lambda: gone("docs/delivery"), 141: sec5, 142: lambda: gone("docs/delivery"), 143: lambda: gone("docs/HANDOVER.md"),
 153: lambda: has(P, "**B, C, D, E and F are all on"),
 154: lambda: gone(".claude/workflows/policy_lint.mjs"), 155: numbers,
 166: silent, 169: numbers, 170: numbers, 171: numbers, 172: lambda: (Path("tools/policy/policy_lint_envmatrix.mjs").exists(), "policy_lint_envmatrix.mjs exists"),
 173: lambda: gone("tools/audit/preflight.sh"), 174: handover_split, 177: restoring,
 184: proofs, 185: caps,
 186: raise_rule, 187: lambda: gone("docs/HANDOVER.md"), 188: numbers, 189: numbers,
 190: lambda: has("CLAUDE.md", "dev/programme/HANDOVER.md"), 191: lambda: gone("tools/audit/briefs/fixer.md"),
 192: raise_rule, 193: lambda: has("dev/programme/RULINGS.md", "#3394"),
 194: workers, 195: lambda: has("CLAUDE.md", "`hpo-author` App"), 196: lambda: has("dev/governance/roles/orchestrator.md", "standing-merge.md"),
 197: workers, 198: lambda: has(".claude/workflows/web-stamp.js", "model: 'opus', effort: 'high', label: 'stamp'"),
 199: fable, 200: tokens, 201: lambda: gone("tools/audit/briefs/fix-review.md"), 202: slots,
 204: lambda: has("dev/governance/roles/orchestrator.md", "`--allow-red` only when"),
 205: reg, 206: lambda: gone("docs/HANDOVER.md"), 207: lambda: has("dev/programme/RULINGS.md", "#3394"),
 208: lambda: gone("docs/HANDOVER.md"), 209: lambda: gone(".claude/workflows/wave-4-groups.json"),
 210: relative, 211: figgen, 212: toolsinert, 213: span,
}

def main():
    rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
    units = {u[0]: u for u in text_ledger.enumerate_units(Path("."), [P], "D6")}
    blame = git("blame", "--date=short", "-l", "3b7bae2f", "--", P).splitlines()
    out = []
    for i, r in enumerate(rows, 1):
        uid, line = r[0], int(r[1])
        if uid not in units:
            out.append(("24", f"{uid} L{line} #{i}", "GONE", "unit not in the file")); continue
        t = units[uid][3]
        if i in H:
            bad, ev = H[i](); v = "HOLDS" if bad else "NOT"
        else:
            b = blame[line-1]; sha = b.split()[0]; date = re.search(r"\d{4}-\d\d-\d\d", b).group(0)
            paths = [w for w in re.findall(r"`([\w./-]+\.(?:md|py|mjs|js|json|sh|yml))`", t) if "/" in w][:3]
            then = {p: bool(git("ls-tree", "-r", "--name-only", sha, "--", p)) for p in paths}
            v, ev = "NOT", f"dated record, line written {date}" + (f"; paths at that commit {then}" if then else "")
        out.append(("24", f"{uid.split('#')[1]} L{line} #{i} {' '.join(t.split())[:90]}", v, ev))
    for o in out:
        if o[2] == "HOLDS" or (int(re.search(r"#(\d+) ", o[1] + " ").group(1)) in H): print(o[2], o[1][:60], "|", o[3][:130])
    print("RESULT rows=%d" % len(out), dict(Counter(o[2] for o in out)))
    if "--tsv" in sys.argv:
        Path(sys.argv[sys.argv.index("--tsv")+1]).write_text("".join("\t".join(o)+"\n" for o in out))
main()
