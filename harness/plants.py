"""One planted fault at a time in a roster reader or in roster_lib_readers.py; roster_lib.py --self-test must fail.
usage: plants.py <worktree at the head>... (one mutant at a time per worktree; each is restored)"""
import queue, re, subprocess, sys, threading
from pathlib import Path
S = "tools/audit/seat/"; N = S + "roster_lib_readers.py"
raw_file = lambda m: f'__import__("json").loads(open({m[1]}).read())'
def lit(a, b): return lambda t: (t.replace(a, b, 1), t.count(a))
def rx(p, r): return lambda t: re.subn(p, r, t)
PARSE = r"roster_lib\.parse_roster\((\w+), str\(ctx\.repo\), path\)"
M = [
 ("control: nothing changed", N, lambda t: (t, 1), 0),
 ("beat_jobs reads the stage as written", S + "beat_jobs.py", rx(PARSE, r"json.loads(\1)"), 1),
 ("closeout reads the file raw", S + "closeout.py", rx(r"roster_lib\.load_roster_file\((a\.roster_file)\)", raw_file), 1),
 ("loop_ledger reads the ref raw", S + "loop_ledger.py", lit("roster_lib.parse_roster(", "(lambda t, *_: json.loads(t))("), 1),
 ("the tick reads the ref raw", S + "orchestrator_tick.py", lit("rl.parse_roster(o, str(self.checkout), path)", "json.loads(o)"), 1),
 ("prune_refs reads the file raw", S + "prune_refs.py", lit("roster_lib.open_groups(roster_lib.load_roster_file(roster_path))", 'roster_lib.open_groups(__import__("json").loads(open(roster_path).read()))'), 1),
 ("round_metrics reads the ref raw", S + "round_metrics.py", rx(r"roster_lib\.parse_roster\((git\(repo, \"show\", f\"\{ref\}:\{f\}\"\)), str\(repo\), f\)", r"json.loads(\1)"), 1),
 ("sweep_gantt reads the file raw", S + "sweep_gantt.py", rx(r"roster_lib\.load_roster_file\((a\.roster)\)", raw_file), 1),
 ("replan reads a file raw", "tools/plan/replan.py", rx(r"roster_lib\.load_roster_file\((file)\)", raw_file), 1),
 ("group_costs reads the file raw", "tools/plan/group_costs.py", rx(r"_roster_lib\(\)\.load_roster_file\((args\.roster)\)", raw_file), 1),
 ("brief_lint finds no issues", "tools/policy/brief_lint.mjs", rx(r"(export (?:async )?function rosterIssues\([^)]*\) \{)", r"\1 return new Map();"), 1),
 ("new file: exits 3 before it answers", N, lit("def answers(", "sys.exit(3)\ndef answers("), 1),
 ("new file: an import that does not resolve", N, lit("import closeout\n", "import closeout_gone\n"), 1),
 ("new file: prints nothing", N, lit("    print(json.dumps(answers(", "    (json.dumps(answers("), 1),
 ("new file: closeout answers nothing", N, lit('out["closeout"] = seen', 'out["closeout"] = []'), 1),
 ("new file: closeout is left out", N, lit('    out["closeout"] = seen\n', ''), 1),
 ("new file: answers with no reader at all", N, lit("    return out\n", "    return {}\n"), 1),
]
q, lock, res = queue.Queue(), threading.Lock(), {}
for i, m in enumerate(M): q.put((i, m))
def work(w):
    w = Path(w)
    while True:
        try: i, (name, f, edit, want) = q.get_nowait()
        except queue.Empty: return
        p = w / f; old = p.read_text(); new, n = edit(old)
        try:
            if not n: r = "NO SITE"
            else:
                p.write_text(new); c = subprocess.run([sys.executable, S + "roster_lib.py", "--self-test"], cwd=w, capture_output=True, text=True)
                fails = [l.strip()[:150] for l in (c.stdout + c.stderr).splitlines() if re.match(r"\s*(FAIL|\w*Error)", l)]
                r = f"{'ok      ' if bool(c.returncode) == bool(want) else 'SURVIVED'} rc={c.returncode} {fails[0] if fails else ''}"
        finally: p.write_text(old)
        res[i] = f"{r} | {name}"
ts = [threading.Thread(target=work, args=(w,)) for w in sys.argv[1:]]
[t.start() for t in ts]; [t.join() for t in ts]
print(*[res[i] for i in sorted(res)], sep="\n")
