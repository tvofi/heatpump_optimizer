"""mutants.py <repo>: each production line removed or bent, in a copy of tools/ and tests/, against the docs-line arms of
bus.sh --self-test (its set-up and that block, the arms between cut out) and review_packet.py --self-test."""
import re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO = Path(sys.argv[1]); BUS, RP = "tools/audit/seat/bus.sh", "tools/audit/seat/review_packet.py"
M = {"null (no mutant)": None,
 "the gate call": (BUS, r'  why=\$\(docs_gate .*\n', ''),
 "the in-flight exemption": (BUS, r'  \[ -n "\$rh" \] \|\| return 0  # mut:docsinflight\n', ''),
 "the mint note in dispatch": (BUS, r'docs_mint "\$n" "\$v"', 'true'),
 "the delta scope": (BUS, r'&& v=\$rh \|\| v=', '|| : ; v='),
 "the files of the reviewed head": (RP, r'    if rh:\n        files \|= .*\n', ''),
 "the pure-move test": (RP, r'return \[\] if pure_move\(at\(old\), at\(new\)\) else diff', 'return diff'),
 "the import origins": (RP, r'            if had\.get\(name\) != origin.*\n                return False\n', ''),
 "the order of statements": (RP, r"        if \[c for c, d in pieces if not d and before.*\n            return False\n", ''),
 "comments and layout": (RP, r"old\[p\] != new\[p\] and _code\(p, old\[p\]\) != _code\(p, new\[p\]\)", "old[p] != new[p]"),
 "the empty-field test": (RP, r'len\(fields\) < 3 or not all\(.*\)', 'len(fields) < 1'),
 "the words-searched test": (RP, r'    if NOTHING\.fullmatch\(words\).*\n.*\n', ''),
 "the placeholder test": (RP, r'    if any\(re\.fullmatch.*\n.*\n', ''),
 "the one-line test": (RP, r'    if len\(lines\) > 1:\n.*\n', ''),
}
def trim(s):
    a, b = s.index("  # -x: the whole default line, so this pin"), s.index("  # THE DOCS LINE (fix-review.md step 19), in a repository")
    gh = re.search(r'''  cat > "\$W/ghstub" <<'(\w+)'\n.*?\n\1\n''', s, re.S)
    return s[:a] + (gh.group(0) if gh else '  printf "exit 1\\n" > "$W/ghstub"\n') + s[b:]
def run(item):
    name, m = item
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)/"t"; subprocess.run(["git", "clone", "-q", "--shared", str(REPO), str(t)], check=True)
        if m:
            p = t/m[0]; s, n = re.subn(m[1], lambda _: m[2], p.read_text()); assert n == 1, (name, n); p.write_text(s)
        p = t/BUS; p.write_text(trim(p.read_text()))
        red = []
        for c in (["bash", BUS, "--self-test"], [sys.executable, "-I", RP, "--self-test"]):
            r = subprocess.run(c, cwd=t, capture_output=True, text=True); o = r.stdout + r.stderr
            red += [l.strip()[5:] for l in o.splitlines() if l.startswith("  FAIL")] + ([] if r.returncode < 2 and "self-test:" in o else [f"no result line, rc={r.returncode}: {o[-200:]}"])
            tail = [l for l in o.splitlines() if "self-test:" in l][-1:]
            red += [] if m else [f"({x})" for x in tail]
        return name, red
with ThreadPoolExecutor(4) as ex:
    for name, red in ex.map(run, M.items()):
        print(f"{'SURVIVED' if M[name] and not red else 'red' if M[name] else 'null'} {len(red)}  {name}"); [print("     ", r[:170]) for r in red]
