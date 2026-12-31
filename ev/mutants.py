"""Each removal, one at a time, against its file's self-test. Arguments: a clean detached worktree per worker."""
import concurrent.futures as cf, queue, subprocess, sys
from pathlib import Path
L, E, S = "tools/audit/seat/roster_lib.py", "tools/audit/seat/roster_edit.py", "tools/audit/seat/"
M = [
 ("B1 discharged ignores the rule", L, L, "            and UNPROVEN not in group\n", ""),
 ("B2 closeout reads raw", S+"closeout.py", L, "roster_lib.load_roster_file(a.roster_file)", "json.load(open(a.roster_file))"),
 ("B2 tick reads raw", S+"orchestrator_tick.py", L, "rl.parse_roster(o, str(self.checkout), path)", "json.loads(o)"),
 ("B2 beat_jobs reads raw", S+"beat_jobs.py", L, "roster_lib.parse_roster(out, str(ctx.repo), path)", "json.loads(out)"),
 ("B2 sweep_gantt reads raw", S+"sweep_gantt.py", L, "roster_lib.load_roster_file(a.roster)", "json.load(open(a.roster))"),
 ("B2 group_costs reads raw", "tools/plan/group_costs.py", L, "_roster_lib().load_roster_file(args.roster)", "json.load(open(args.roster))"),
 ("B2 replan file reads raw", "tools/plan/replan.py", L, "roster_lib.load_roster_file(file)", "json.load(open(file))"),
 ("B2 round_metrics reads raw", S+"round_metrics.py", L, 'roster_lib.parse_roster(git(repo, "show", f"{ref}:{f}"), str(repo), f)', 'json.loads(git(repo, "show", f"{ref}:{f}"))'),
 ("B2 prune_refs reads raw", S+"prune_refs.py", L, "roster_lib.open_groups(roster_lib.load_roster_file(roster_path))", "roster_lib.open_groups(json.load(open(roster_path)))"),
 ("B2 brief_lint reads raw", "tools/policy/brief_lint.mjs", L, "data = readRoster(f)", "data = JSON.parse(fs.readFileSync(f, 'utf8'))"),
 ("B2 a copy has no round", L, L, "return max(set(named), key=named.count, default=0)", "return 0"),
 ("B3 off_main never consulted", E, E, " or not off_main(old[1])", ""),
 ("B3 no replacement", E, E, 'if old and (old[0] != kind or kind != "implemented" or old[1] == arg or not off_main(old[1])):', "if old:"),
 ("B3 the same mark again", E, E, " or old[1] == arg", ""),
 ("B3 record-commit beside an implemented carry", E, E, '    if any((roster_lib.carry_mark(c) or ("",))[0] == "implemented" for c in carry):', "    if False:"),
 ("B3 record-commit does not close", E, E, 'closed = a.op in ("mark-carry", "record-commit")', 'closed = a.op == "mark-carry"'),
 ("B4 one ask per group", L, L, "groups=groups, touched=touched)", "groups=groups)"),
 ("B5 show_roster does not derive", L, L, "return parse_roster(r.stdout, repo, path)", "return json.loads(r.stdout)"),
 ("B5 stage test", L, L, 'if isinstance(g, dict)\n              and (g.get("resume") or {}).get("stage") in DONE_STAGES + ("carries-open",)]', 'if isinstance(g, dict)]'),
 ("B5 stage test at the rewrite", L, L, 'if g["resume"]["stage"] in DONE_STAGES:', "if True:"),
 ("B5 shallow refusal at the write", E, E, "if reopened and (why := roster_lib.no_history(str(checkout))):", "if False:"),
 ("B5 directory clause", L, L, 'n == f or n.startswith(f.rstrip("/") + "/")', "n == f"),
 ("B5 first-parent test", L, L, '" ".join([c, *parents[c][:1]]) if c in line else c', '" ".join([c, *parents[c][:1]])'),
 ("B5 -c to -m", L, L, '"--root", "-c"', '"--root", "-m"'),
 ("rca-done left out", L, L, "DONE_STAGES = tuple(w for w, k in STAGE_KIND if k == \"done\")", "DONE_STAGES = (\"done\",)"),
 ("5 dismissed alone", L, L, 'return None if proven else "no carry names a commit"', "return None if group.get('carry') else 'x'"),
 ("5 moved without its text", L, L, "carry_text(c) in str(d)", "True"),
 ("6 no line in a shallow clone", L, L, "if shas and (why := no_history(repo)):", "if False:"),

 ("the stored key", E, E, "            g.pop(roster_lib.UNPROVEN, None)\n", "            pass\n"),
]
M = [m for m in M if m[3] != m[4]] + [("7 the round is not asked", L, L, "or _derived_round(roster, path) < DERIVED_DONE_ROUND:", "or False:")]
pool = queue.Queue()
for w in sys.argv[1:]: pool.put(w)
def one(m):
    name, f, test, a, b = m; w = pool.get(); p = Path(w, f); s = p.read_text()
    try:
        assert s.count(a) == 1, (name, s.count(a))
        p.write_text(s.replace(a, b))
        try: r = subprocess.run([sys.executable, test, "--self-test"], cwd=w, capture_output=True, text=True, timeout=150)
        except subprocess.TimeoutExpired: return name, "TIMEOUT", ""
        fail = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith("FAIL")] or (r.stdout + r.stderr).splitlines()[-1:]
        return name, "killed" if r.returncode else "SURVIVED", fail[0][:120]
    finally: p.write_text(s); pool.put(w)
with cf.ThreadPoolExecutor(len(sys.argv) - 1) as ex: rows = list(ex.map(one, M))
for r in rows: print(" | ".join(r))
print(sum(r[1] == "killed" for r in rows), "killed of", len(rows))
