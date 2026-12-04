import subprocess, sys, pathlib
wt = pathlib.Path("/root/wt")
M = [
 ("cd", "PART_LINE revert", 'PART_LINE = re.compile(r"^Part \\d+ of \\d+(?: \\([^()\\n]*\\))?: build carries [0-9]+(?:[+ -][0-9]+)*;.*$", re.M)', 'PART_LINE = re.compile(r"^Part \\d+ of \\d+: build carries [0-9+-]+;.*$", re.M)'),
 ("rp", "part_carries split on + only", 'for run in re.split(r"[+ ]", gen.group(1)):', 'for run in gen.group(1).split("+"):'),
 ("cd", "order check off", 'if int(row.group(1)) != len(out["parts"]) + 1:', 'if False:'),
 ("cd", "part range check off", 'if not 1 <= part <= n:', 'if False:'),
 ("cd", "empty-block refusal off", '    if not out["parts"]:\n        raise Refusal', '    if False:\n        raise Refusal'),
 ("cd", "design_line block branch off", 'if part and block:', 'if False:'),
 ("cd", "design_request role guard off", 'if design_request and (role not in DESIGN_ROLES or roster_lib.needs_design(group)):', 'if False:'),
 ("cd", "CLI design_request not forwarded", 'design_request=args.design_requested))', 'design_request=""))'),
 ("cd", "CLI --design-requested without --group refusal off", '        if args.design_requested:\n            raise Refusal', '        if False:\n            raise Refusal'),
 ("cd", "sets overwrite instead of append", 'out[kept.group(1)] += [', 'out[kept.group(1)] = ['),
 ("cd", "owner set not placed", '| set(block["dismissed"]) | set(block["owner"])', '| set(block["dismissed"])'),
 ("cd", "block passed False to design_line", 'bool(pline), block is not None)', 'bool(pline), False)'),
 ("cd", "block ignored when returncode!=0 check off", 'if note.returncode == 0 else None', ''),
 ("cd", "design_requested fetch removed", '    _git(repo_dir, "fetch", "-q", "origin", f"refs/heads/{name}")\n', ''),
 ("cd", "design_requested returncode ignored", 'if r.returncode or not DEPARTURE.search', 'if not DEPARTURE.search'),
 ("cd", "PARTS_ROW label allows colon", 'p([1-9][0-9]*) ([^:()\\s][^:()]*?):', 'p([0-9]*) ([^:()\\s][^:()]*?):'),
]
files = {"cd": wt/"tools/audit/seat/cloud_dispatch.py", "rp": wt/"tools/audit/seat/review_packet.py"}
for f, name, old, new in M:
    p = files[f]; src = p.read_text()
    n = src.count(old)
    if n != 1:
        print(f"SKIP {name}: matches {n}"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "-I", "tools/audit/seat/cloud_dispatch.py", "--self-test"], cwd=wt, capture_output=True, text=True, timeout=600)
        out = (r.stdout + r.stderr).strip().splitlines()
        last = out[-1] if out else ""
        if f == "rp":
            r2 = subprocess.run([sys.executable, "-I", "tools/audit/seat/review_packet.py", "--self-test"], cwd=wt, capture_output=True, text=True, timeout=600)
            last += " | rp: " + ((r2.stdout+r2.stderr).strip().splitlines() or [""])[-1]
        fails = [l.strip() for l in out if l.strip().startswith("FAIL")][:3]
        killed = r.returncode != 0 or " 0 failed" not in last
        print(f"{'KILLED' if killed else 'SURVIVED'} {name}: rc={r.returncode} {last} {fails}")
    finally:
        p.write_text(src)
