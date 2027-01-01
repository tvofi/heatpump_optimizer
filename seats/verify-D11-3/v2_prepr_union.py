"""V1/V2, D11-s7-02, tools/pr/prepr.sh. Run from $HOME/audit-r13-D11-s7:  python3 v2_prepr_union.py [null]
Metric: self-test sections with a red row once every site the finder calls free (survived or no-row, 78) is neutralised at the same time.
0 red sections confirms all 78 at once, and more strictly than one at a time. Null: the unedited script, same sections.
Uses prepr_sections.py's section runner and site editor; the union is mine."""
import sys, os, importlib.util, concurrent.futures as cf, subprocess, shutil, time
H = "dev/audit/rounds/round13/D11/s7"; sys.path.insert(0, H); arg = sys.argv[1:]; sys.argv = ["x"]
import prepr_sections as Q
free = {l.split("\t")[0] for l in open(H + "/prepr_sites.tsv") if l.split("\t")[2] in ("survived", "no-row")}
S = [s for s in Q.S if f"{Q.P}:{s[0]}:{s[1]}" in free]; src = Q.SRC if arg == ["null"] else Q.edit(S)
print("sites neutralised:", 0 if arg == ["null"] else len(S), "of", len(Q.S), "| step statuses among them:", sum(s[4] == "step" for s in S), "of", sum(s[4] == "step" for s in Q.S), flush=True)
made = [Q.tree() for _ in range(4)]; [Q.T.put(t) for t in made]
def one(sec):
    t = time.time(); rc, o = Q.run(src, sec); print(sec, "rc", rc, o.count("  ok "), "ok", [l.strip()[:150] for l in o.splitlines() if l.startswith("  FAIL ")][:5], f"{time.time()-t:.0f}s", flush=True); return rc
try:
    with cf.ThreadPoolExecutor(4) as ex: r = list(ex.map(one, Q.SECT))
finally:
    for t in made: subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)
print(f"RESULT red_sections={sum(map(bool, r))} of {len(r)} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}")
