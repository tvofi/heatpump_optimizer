"""V2 (own) harness for D11-s6-03, -04, -05, -06, one process per row.
03: metric = hook verdict words whose exemption from cmdHooks' `bad` filter (one line) leaves the 12 fixture statuses, the
    acceptance, the mutants lane and field_coverage's hooks arm as shipped, while the repository's own settings plus one defect of that word pass.
04: metric = rows of prepr.sh's two refusal loops, run from prepr.sh's own text with every fixture renamed to an absent name, that still say ok.
05: metric = policy-rot fixture lines drawing the `metric literal` refusal as shipped; and controls red when that refusal is dead.
06: metric = of 6 mistyped --only values per tool, those that exit 0.
Run from $HOME/audit-r13-D11-s6:  python3 v2_hooks_rot.py
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
SRC = pathlib.Path.cwd(); B = pathlib.Path(tempfile.mkdtemp(prefix="v2hk-")); PL = "tools/policy/policy_lint.mjs"
ENV = dict(os.environ, PYTHONPATH="tests/hastub", GITHUB_TOKEN="", GH_TOKEN="")
def clone(n):
    t = B/n; subprocess.run(["git", "clone", "-q", "--shared", str(SRC), str(t)], check=True); return t
def sh(t, *c):
    p = subprocess.run(c, cwd=t, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
HK = "tools/policy/fixtures/policy-rot/hooks"
DEF = {"BAD TYPE": ("Stop", {"type": "prompt", "command": "bash .claude/hooks/stop-selfcheck.sh"}), "UNREADABLE": ("Stop", {"type": "command", "command": "true"}),
 "MATCHER BLIND": ("PreToolUse", {"type": "command", "command": "bash .claude/hooks/pre-edit.sh"}), "MISSING": ("Stop", {"type": "command", "command": "bash .claude/hooks/gone.sh"}),
 "SELF-TEST FAILED": ("Stop", {"type": "command", "command": "bash .claude/hooks/always-fails.sh"})}
def settings(t, word):
    d = json.loads((SRC/".claude/settings.json").read_text()); ev, h = DEF[word]; d["hooks"][ev].append({"matcher": "Glob", "hooks": [h]}); (t/"s.json").write_text(json.dumps(d))
def fixtures(t): return {f.name: sh(t, "node", PL, "--hooks", f"{HK}/{f.name}")[0] for f in sorted((SRC/HK).glob("*.json"))}
def hook(word):
    t = clone(word.replace(" ", "_")); base = fixtures(t); settings(t, word); b, o = sh(t, "node", PL, "--hooks", "s.json")
    s = (t/PL).read_text(); a = "rows.filter((r) => r.verdict !== 'ok')"; assert s.count(a) == 1
    (t/PL).write_text(s.replace(a, f"rows.filter((r) => r.verdict !== 'ok' && r.verdict !== '{word}')")); m = sh(t, "node", PL, "--hooks", "s.json")[0]; (t/"s.json").unlink()
    moved = [k for k, v in fixtures(t).items() if v != base[k]]
    ctl = [sh(t, "node", PL)[0], sh(t, "node", "tools/policy/field_coverage.mjs", "--only", "hooks")[0], sh(t, "node", "tools/policy/policy_lint_mutants.mjs")[0]]
    un = b == 1 and m == 0 and not moved and not any(ctl)
    return f"03 {'UNHELD' if un else 'held  '} {word}: planted {b}->{m} fixtures_moved={moved} acceptance/field_coverage/mutants={ctl}", un
def rot():
    t = clone("rot"); s = (t/"tools/pr/prepr.sh").read_text(); loops = re.findall(r"  for f in missing-section.*?\n  done|  for f in missing empty.*?\n  done", s, re.S); assert len(loops) == 2
    out = []
    for tag, rn in (("present", lambda x: x), ("absent", lambda x: re.sub(r"for f in (.*?);", lambda m: "for f in " + " ".join("zz_" + y for y in m[1].split()) + ";", x))):
        sc = f"D=tools/policy/fixtures/policy-rot/prepr; ZERO={'0'*40}\nst() {{ if [ \"$1\" = \"$2\" ]; then echo ok; else echo FAIL $3; fi; }}\n" + "\n".join(map(rn, loops))
        o = sh(t, "bash", "-c", sc)[1].split("\n"); out.append(f"04 {tag}: ok={o.count('ok')} fail={sum(x.startswith('FAIL') for x in o)}")
    return out
def metric():
    t = clone("met"); hits = {}
    for f in sorted(p for p in (SRC/"tools/policy/fixtures").rglob("*.md")):
        r = str(f.relative_to(SRC)); n = sh(t, "node", PL, r)[1].count("metric literal"); hits[r] = n
    s = (t/PL).read_text(); a = "if (!resolveMetricName(m[1])) continue"; assert s.count(a) == 1; (t/PL).write_text(s.replace(a, "if (true) continue"))
    k = [sh(t, "node", PL)[0], sh(t, "node", "tools/policy/policy_lint_mutants.mjs")[0], sh(t, "node", "tools/policy/field_coverage.mjs", "--self-test")[0]]
    return [f"05 fixtures drawing the metric refusal: {sum(v > 0 for v in hits.values())} of {len(hits)}; refusal deleted, acceptance/mutants/field_coverage rc={k}"]
def only():
    t = clone("only"); out = []
    for tool in ("agreement.mjs", "field_coverage.mjs"):
        r = {v: sh(t, "node", "tools/policy/" + tool, "--only", v) for v in ("pair", "Pairs", "discover", "all", "pairs,discovery", "zz")}
        out.append(f"06 {tool}: exit0={sum(x[0] == 0 for x in r.values())} of 6 {[x[0] for x in r.values()]} last={r['zz'][1].strip().splitlines()[-1][:80]!r}")
    u = subprocess.run("grep -rnE 'agreement\\.mjs[^|]*--only' .github .claude/workflows tools dev/governance tests --include=* | grep -v 'usage:' | grep -v audit/rounds | head", shell=True, cwd=SRC, capture_output=True, text=True).stdout
    return out + [f"06 callers passing --only: {u.strip() or 'none'}"]
with ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
    hs = [ex.submit(hook, w) for w in DEF]; rest = [ex.submit(f) for f in (rot, metric, only)]
    n = 0
    for h in hs: s, u = h.result(); print(s, flush=True); n += u
    for r in rest: print("\n".join(r.result()), flush=True)
shutil.rmtree(B); print(f"RESULT unheld_hook_verdicts={n} of 5 count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
